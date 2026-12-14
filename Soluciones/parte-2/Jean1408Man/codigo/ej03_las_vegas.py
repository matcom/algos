"""Ejercicio 3: de Monte Carlo a Las Vegas con un verificador.

* las_vegas(M, V, rng): repite M con monedas nuevas hasta que V acepta.
* Karger + verificador por flujos (n - 1 flujos máximos desde un vértice de grado
  mínimo, con Ford-Fulkerson y búsqueda en anchura): se mide el costo esperado del
  envoltorio contra la cota (T + T')/p.
* Error plantado: reutilizar las monedas en cada intento.
* Inciso (d): quickselect truncado (Las Vegas -> Monte Carlo con "no sé") y vuelta a
  Las Vegas con el envoltorio.

El costo se cuenta en operaciones elementales: aristas visitadas en Karger, arcos
examinados en los flujos, comparaciones en quickselect.

Uso:  python3 ej03_las_vegas.py
"""
import math
import random
from collections import deque

NO_SE = None


class Cuenta:
    def __init__(self):
        self.c = 0


# ---------------------------------------------------------------- el envoltorio

def las_vegas(M, V, rng, max_intentos=None):
    """Corre M con monedas nuevas hasta que V acepte. Devuelve (objeto, intentos).
    Con max_intentos, se rinde y devuelve (NO_SE, intentos) (solo para el error plantado)."""
    intentos = 0
    while max_intentos is None or intentos < max_intentos:
        intentos += 1
        x = M(rng)
        if V(x):
            return x, intentos
    return NO_SE, intentos


# ---------------------------------------------------------------- Karger

def karger(n, aristas, rng, cuenta):
    """Una corrida de la contracción (union-find). Devuelve las aristas del corte."""
    padre, rango = list(range(n)), [0] * n

    def raiz(x):
        r = x
        while padre[r] != r:
            r = padre[r]
        while padre[x] != r:
            padre[x], x = r, padre[x]
        return r

    orden = aristas[:]
    rng.shuffle(orden)
    cuenta.c += len(aristas)                   # barajar
    vertices = n
    for u, v in orden:
        if vertices == 2:
            break
        cuenta.c += 1
        a, b = raiz(u), raiz(v)
        if a == b:
            continue
        if rango[a] < rango[b]:
            a, b = b, a
        padre[b] = a
        rango[a] += rango[a] == rango[b]
        vertices -= 1
    cuenta.c += len(aristas)                   # pasada final
    return [(u, v) for u, v in aristas if raiz(u) != raiz(v)]


def corte_bruto(n, aristas):
    return min(sum(((S >> u) & 1) != ((S >> v) & 1) for u, v in aristas)
               for S in range(1, 2 ** (n - 1)))


def flujo_max(n, aristas, s, t, cuenta):
    """Ford-Fulkerson con búsqueda en anchura sobre la red de capacidades unitarias
    (dos arcos por arista). Cuenta los arcos examinados."""
    cap = [dict() for _ in range(n)]
    for u, v in aristas:
        cap[u][v] = cap[u].get(v, 0) + 1
        cap[v][u] = cap[v].get(u, 0) + 1
    flujo = 0
    while True:
        previo = [-1] * n
        previo[s] = s
        cola = deque([s])
        while cola and previo[t] < 0:
            u = cola.popleft()
            for v, c in cap[u].items():
                cuenta.c += 1
                if c > 0 and previo[v] < 0:
                    previo[v] = u
                    cola.append(v)
        if previo[t] < 0:
            return flujo
        v = t
        while v != s:
            u = previo[v]
            cap[u][v] -= 1
            cap[v][u] += 1
            v = u
        flujo += 1


def lambda_por_flujos(n, aristas, cuenta):
    """Corte mínimo global: n - 1 flujos desde un vértice de grado mínimo."""
    grado = [0] * n
    for u, v in aristas:
        grado[u] += 1
        grado[v] += 1
    s = min(range(n), key=grado.__getitem__)
    return min(flujo_max(n, aristas, s, t, cuenta) for t in range(n) if t != s)


# ---------------------------------------------------------------- grafos de prueba

def dos_cliques(k, puentes):
    A = [(u, v) for u in range(k) for v in range(u + 1, k)]
    B = [(u + k, v + k) for u, v in A]
    return 2 * k, A + B + puentes


def multigrafo_azar(n, extra, rng):
    E = [(v, rng.randrange(v)) for v in range(1, n)]
    E += [tuple(rng.sample(range(n), 2)) for _ in range(extra)]
    return n, E


def experimento_karger(nombre, n, E, rng, R=2000):
    """Mide el envoltorio con el verificador dentro del ciclo (como dice el enunciado)."""
    lam = corte_bruto(n, E)
    cf = Cuenta()
    assert lambda_por_flujos(n, E, cf) == lam
    T_prima = cf.c                              # el verificador es determinista
    T = 3 * len(E)                              # cota de una corrida de Karger
    p_cota = 2 / (n * (n - 1))
    intentos_tot, costo_tot, costo_una_vez = 0, 0, 0
    exitos = sum(len(karger(n, E, rng, Cuenta())) == lam for _ in range(5000))
    p_med = exitos / 5000
    for _ in range(R):
        ck = Cuenta()

        def M(r):
            return karger(n, E, r, ck)

        def V(corte):
            ck.c += len(corte)                  # contar el valor del corte
            return len(corte) == lambda_por_flujos(n, E, ck)

        corte, intentos = las_vegas(M, V, rng)
        assert len(corte) == lam                # siempre correcto
        intentos_tot += intentos
        costo_tot += ck.c
        costo_una_vez += T_prima + (ck.c - intentos * T_prima)  # λ calculado una sola vez
    return dict(nombre=nombre, n=n, m=len(E), lam=lam, T=T, Tp=T_prima, p_cota=p_cota,
                p_med=p_med, intentos=intentos_tot / R, costo=costo_tot / R,
                cota=(T + T_prima) / p_cota, cota_med=(T + T_prima) / p_med,
                una_vez=costo_una_vez / R)


def error_plantado(n, E, R, rng):
    """Mismas monedas en cada intento: si la primera corrida falla, fallan todas."""
    lam = corte_bruto(n, E)
    colgados = 0
    for _ in range(R):
        semilla = rng.randrange(10 ** 9)

        def M(_r):
            return karger(n, E, random.Random(semilla), Cuenta())   # siempre la misma

        corte, _ = las_vegas(M, lambda c: len(c) == lam, rng, max_intentos=1000)
        colgados += corte is NO_SE
    return colgados / R


# ---------------------------------------------------------------- inciso (d)

def quickselect_pasos(A, k, rng, tope=math.inf):
    """Quickselect con pivote al azar. Devuelve (respuesta o NO_SE, comparaciones).
    Con tope, se detiene en cuanto gastaría más de tope comparaciones."""
    c = 0
    while True:
        if c + len(A) - 1 > tope:
            return NO_SE, c
        x = A[rng.randrange(len(A))]
        c += len(A) - 1
        menores = [a for a in A if a < x]
        if k < len(menores):
            A = menores
        elif k == len(menores):
            return x, c
        else:
            k -= len(menores) + 1
            A = [a for a in A if a > x]


def ida_y_vuelta(n, factor, R, rng):
    """Corta quickselect en factor*T comparaciones (T = la media medida) y lo vuelve
    Las Vegas con el envoltorio (verificador: "no es NO_SE", costo O(1))."""
    A = rng.sample(range(10 ** 7), n)
    k = n // 2
    correcta = sorted(A)[k]
    medidas = [quickselect_pasos(A, k, rng)[1] for _ in range(R)]
    T = sum(medidas) / R
    tope = factor * T
    q = sum(m <= tope for m in medidas) / R            # fracción que termina a tiempo
    total, intentos = 0, 0
    for _ in range(R):
        gasto = [0]

        def M(r):
            x, c = quickselect_pasos(A, k, r, tope)
            gasto[0] += c
            return x

        x, i = las_vegas(M, lambda x: x is not NO_SE, rng)
        assert x == correcta
        total += gasto[0]
        intentos += i
    return dict(factor=factor, T=T / n, q=q, intentos=intentos / R, total=total / R / n,
                cota_a=factor * T / q / n, cota_fina=T / q / n)


# ---------------------------------------------------------------- pruebas

def probar(rng):
    # el envoltorio nunca devuelve algo que el verificador rechaza
    for _ in range(200):
        n, E = multigrafo_azar(rng.randrange(4, 9), rng.randrange(8), rng)
        lam = corte_bruto(n, E)
        assert lambda_por_flujos(n, E, Cuenta()) == lam
        corte, _ = las_vegas(lambda r: karger(n, E, r, Cuenta()),
                             lambda c: len(c) == lam, rng)
        assert len(corte) == lam
    # la cota de intentos: E[N] <= 1/p con un M sintético de éxito exactamente p
    for p in (0.5, 0.1, 0.02):
        N = [las_vegas(lambda r: r.random() < p, bool, rng)[1] for _ in range(20000)]
        media = sum(N) / len(N)
        assert abs(media - 1 / p) < 0.05 / p, (p, media)
        for i in (2, 5, 10):                     # la cola: Pr[N > i] = (1-p)^i
            cola = sum(x > i for x in N) / len(N)
            assert abs(cola - (1 - p) ** i) < 0.02


if __name__ == "__main__":
    rng = random.Random(3)
    probar(rng)
    print("pruebas: todas pasan (200 multigrafos; E[N] y la cola geométrica con p = 0,5, 0,1, 0,02)\n")

    grafos = [("dos K4 + 2 puentes", *dos_cliques(4, [(0, 4), (3, 7)])),
              ("dos K5 + 1 puente", *dos_cliques(5, [(0, 5)])),
              ("dos K6 + 3 puentes", *dos_cliques(6, [(0, 6), (1, 7), (2, 8)])),
              ("multigrafo n = 10", *multigrafo_azar(10, 25, random.Random(10))),
              ("multigrafo n = 12", *multigrafo_azar(12, 30, random.Random(12)))]
    filas = [experimento_karger(g, n, E, rng) for g, n, E in grafos]
    print("Karger + verificador por flujos (2000 corridas del envoltorio por grafo)")
    print(f"{'grafo':<20}{'n':>3}{'m':>4}{'λ':>3}{'T':>5}{'T′':>6}{'p cota':>8}{'p medida':>9}"
          f"{'intentos':>9}{'1/p med':>8}{'costo medio':>12}{'(T+T′)/p':>10}{'λ una vez':>10}")
    for f in filas:
        print(f"{f['nombre']:<20}{f['n']:>3}{f['m']:>4}{f['lam']:>3}{f['T']:>5}{f['Tp']:>6}"
              f"{f['p_cota']:>8.4f}{f['p_med']:>9.3f}{f['intentos']:>9.2f}{1 / f['p_med']:>8.2f}"
              f"{f['costo']:>12.0f}{f['cota']:>10.0f}{f['una_vez']:>10.0f}")
        assert f["costo"] <= f["cota"]
        assert abs(f["intentos"] - 1 / f["p_med"]) < 0.15 / f["p_med"]
    print()

    n, E = dos_cliques(4, [(0, 4), (3, 7)])
    print(f"error plantado (mismas monedas en cada intento), dos K4 + 2 puentes:")
    print(f"  no termina en 1000 intentos en {error_plantado(n, E, 2000, rng):.3f} de los casos;"
          f" 1 - p medida = {1 - filas[0]['p_med']:.3f}\n")

    print("Inciso (d): quickselect de la mediana, n = 2000, cortado en factor·T y vuelto a Las Vegas")
    print(f"{'factor':>7}{'T/n':>7}{'q':>8}{'intentos':>10}{'total/n':>9}{'factor·T/q':>12}{'T/q':>7}")
    for factor in (0.6, 0.8, 1.0, 1.5, 2.0):
        d = ida_y_vuelta(2000, factor, 2000, rng)
        print(f"{d['factor']:>7.1f}{d['T']:>7.2f}{d['q']:>8.3f}{d['intentos']:>10.2f}"
              f"{d['total']:>9.2f}{d['cota_a']:>12.2f}{d['cota_fina']:>7.2f}")
        assert d["total"] <= d["cota_a"] * 1.05
