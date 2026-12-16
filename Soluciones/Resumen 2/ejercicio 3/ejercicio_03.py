"""Ejercicio 3 del resumen de la Parte II: de Monte Carlo a Las Vegas.

Un algoritmo Monte Carlo M corre en tiempo T (cota de PEOR caso, para toda entrada y toda
sucesión de monedas) y devuelve un objeto correcto con probabilidad >= p para toda entrada.
Un verificador determinista V decide en tiempo T' si un objeto es correcto.  El Las Vegas es

    repetir:  y <- M(x) con monedas nuevas;  si V(x, y) acepta, devolver y.

Aquí se programa esa conversión con costos CONTADOS (no cronometrados), y se aplica a
Freivalds (capítulo 15, §2-§7), a la contracción de Karger con el verificador por flujos
(capítulo 15, §8-§11; capítulo 13, §4) y al algoritmo del ejercicio 7 del capítulo 8.
Se corre con `python ejercicio_03.py` y escribe el informe de las cuentas.
"""
from __future__ import annotations

import itertools
import math
import random
from fractions import Fraction
from functools import lru_cache

# --------------------------------------------------------------------------- #
# (a) La conversión genérica
# --------------------------------------------------------------------------- #
def las_vegas(M, V, x, rng, max_iter=None):
    """La construcción de (a).  M(x, rng) -> (objeto, costo); V(x, objeto) -> (acepta, costo).

    Devuelve (objeto, iteraciones, costo_total).  Con `max_iter` se corta (y devuelve objeto None)
    para poder medir cosas que, de otro modo, no terminan."""
    costo = 0
    it = 0
    while max_iter is None or it < max_iter:
        it += 1
        y, cm = M(x, rng)                 # monedas nuevas: el mismo rng sigue avanzando
        ok, cv = V(x, y)
        costo += cm + cv
        if ok:
            return y, it, costo
    return None, it, costo


def las_vegas_misma_semilla(M, V, x, semilla, max_iter):
    """El error plantado de (a): las monedas de cada corrida vuelven a empezar de la misma semilla."""
    costo = 0
    for it in range(1, max_iter + 1):
        rng = random.Random(semilla)      # las MISMAS monedas en cada corrida
        y, cm = M(x, rng)
        ok, cv = V(x, y)
        costo += cm + cv
        if ok:
            return y, it, costo
    return None, max_iter, costo


def cota_las_vegas(T, Tp, p):
    """(T + T') / p, la cota de (a)."""
    return (T + Tp) / p


def esperado_exacto_geometrico(T, Tp, p):
    """Cuando cada corrida cuesta exactamente T + T' y acierta con probabilidad exactamente p,
    las iteraciones son geométricas y el tiempo esperado es EXACTAMENTE (T + T') / p."""
    return (T + Tp) / p


def cola_iteraciones(p, k):
    """Pr[N > k] = (1 - p)^k para iteraciones independientes con éxito p."""
    return (1 - p) ** k


def iteraciones_para_error(p, delta):
    """Menor k con (1-p)^k <= delta, calculado con la cota ceil(ln(1/delta) / p) y comprobado."""
    return math.ceil(math.log(1 / delta) / p)


def M_moneda(p, T):
    """Un Monte Carlo de juguete: acierta con probabilidad p, siempre cuesta T."""
    def M(x, rng):
        return ("bien" if rng.random() < p else "mal"), T
    return M


def V_moneda(Tp):
    def V(x, y):
        return y == "bien", Tp
    return V


# --------------------------------------------------------------------------- #
# (b) Freivalds, con multiplicaciones contadas
# --------------------------------------------------------------------------- #
def matriz(n, rng, M=9):
    return [[rng.randint(-M, M) for _ in range(n)] for _ in range(n)]


def producto_escolar(A, B):
    """AB con n^3 multiplicaciones (las que se cuentan)."""
    n = len(A)
    columnas = list(zip(*B))
    return [[sum(a * b for a, b in zip(fila, col)) for col in columnas] for fila in A], n ** 3


def por_vector(A, x):
    return [sum(a * b for a, b in zip(fila, x)) for fila in A]


def ronda_freivalds(A, B, C, r):
    """Una ronda con el vector r ya sorteado: True si A(Br) = Cr.  Cuesta 3n^2 multiplicaciones."""
    return por_vector(A, por_vector(B, r)) == por_vector(C, r)


def M_freivalds(x, rng):
    """Un Monte Carlo de decisión: devuelve "sí" o "no" y cuesta 3n^2.  Correcto con prob. >= 1/2."""
    A, B, C = x
    n = len(A)
    r = [rng.randrange(2) for _ in range(n)]
    return ("sí" if ronda_freivalds(A, B, C, r) else "no"), 3 * n * n


def V_producto(x, y):
    """El único verificador determinista conocido para la respuesta de Freivalds: calcular AB."""
    A, B, C = x
    AB, costo = producto_escolar(A, B)
    return y == ("sí" if AB == C else "no"), costo


def testigo_valido(A, B, C, r):
    """Verifica un "no" CON testigo: r demuestra AB != C en 3n^2 multiplicaciones, sin calcular AB."""
    n = len(A)
    return por_vector(A, por_vector(B, r)) != por_vector(C, r), 3 * n * n


def prob_no_exacta(A, B, C):
    """Pr[la ronda dice "no"], enumerando los 2^n vectores r."""
    n = len(A)
    malos = sum(not ronda_freivalds(A, B, C, list(r)) for r in itertools.product((0, 1), repeat=n))
    return Fraction(malos, 2 ** n)


def instancia_freivalds(n, rng, verdadera):
    """(A, B, C) con AB = C (verdadera) o con UNA sola entrada mala (el peor caso, error 1/2)."""
    A, B = matriz(n, rng), matriz(n, rng)
    C, _ = producto_escolar(A, B)
    if not verdadera:
        C[0][0] -= 1
    return A, B, C


def las_vegas_con_testigo(x, rng, max_iter):
    """La mitad de Las Vegas que SÍ se puede hacer con Freivalds: parar solo con un testigo de "no".
    Devuelve (testigo, iteraciones, costo); testigo None si se llegó a max_iter sin certificar nada."""
    A, B, C = x
    n = len(A)
    costo = 0
    for it in range(1, max_iter + 1):
        r = [rng.randrange(2) for _ in range(n)]
        ok, c = testigo_valido(A, B, C, r)
        costo += c
        if ok:
            return r, it, costo
    return None, max_iter, costo


# --------------------------------------------------------------------------- #
# (c) Karger con el verificador por flujos
# --------------------------------------------------------------------------- #
def karger(n, aristas, rng):
    """La contracción del capítulo 15, §9.  Devuelve (corte, operaciones sobre aristas).

    Las operaciones cuentan: barajar (m), cada arista examinada en el recorrido, y la pasada final (m).
    Los pasos extra de union-find (el log* n del libro) no se cuentan: la cuenta es una cota inferior de T."""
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
    ops = len(orden)
    vertices = n
    for u, v in orden:
        if vertices == 2:
            break
        ops += 1
        a, b = raiz(u), raiz(v)
        if a == b:
            continue
        if rango[a] < rango[b]:
            a, b = b, a
        padre[b] = a
        rango[a] += rango[a] == rango[b]
        vertices -= 1
    corte = [(u, v) for u, v in aristas if raiz(u) != raiz(v)]
    ops += len(aristas)
    return corte, ops


def corte_por_orden(n, aristas, orden):
    """La contracción con un orden DADO de las aristas (índices): sirve de oráculo para la distribución exacta,
    enumerando todos los órdenes.  Las aristas paralelas son índices distintos."""
    padre = list(range(n))

    def raiz(x):
        while padre[x] != x:
            x = padre[x]
        return x

    vertices = n
    for i in orden:
        if vertices == 2:
            break
        u, v = aristas[i]
        a, b = raiz(u), raiz(v)
        if a != b:
            padre[b] = a
            vertices -= 1
    return sum(raiz(u) != raiz(v) for u, v in aristas)


def M_karger(x, rng):
    n, aristas = x
    return karger(n, aristas, rng)


def corte_bruto(n, aristas):
    """El oráculo del capítulo 15, §8: los 2^(n-1) - 1 cortes."""
    return min(sum(((S >> u) & 1) != ((S >> v) & 1) for u, v in aristas) for S in range(1, 2 ** (n - 1)))


def lambda_por_flujos(n, aristas, omitir=None):
    """El verificador de §8: un vértice s de grado mínimo y n-1 flujos máximos s-t (Ford-Fulkerson con
    búsquedas en anchura, capacidad 1 por arista no dirigida).  Devuelve (lambda, arcos examinados).
    Con `omitir = t0` se salta el flujo s-t0 (para comprobar que uno de los n-1 flujos sobra)."""
    grado = [0] * n
    for u, v in aristas:
        grado[u] += 1
        grado[v] += 1
    s = min(range(n), key=lambda v: grado[v])
    hacia, cap0, ady = [], [], [[] for _ in range(n)]
    for u, v in aristas:                       # cada arista no dirigida: dos arcos, cada uno inverso del otro
        ady[u].append(len(hacia)); hacia.append(v); cap0.append(1)
        ady[v].append(len(hacia)); hacia.append(u); cap0.append(1)
    ops, mejor = 0, None
    for t in range(n):
        if t == s or t == omitir:
            continue
        cap = cap0[:]
        flujo = 0
        while True:
            padre_arco = [-1] * n
            visto = [False] * n
            visto[s] = True
            cola = [s]
            for u in cola:
                if visto[t]:
                    break
                for e in ady[u]:
                    ops += 1
                    w = hacia[e]
                    if cap[e] > 0 and not visto[w]:
                        visto[w] = True
                        padre_arco[w] = e
                        cola.append(w)
            if not visto[t]:
                break
            w = t
            while w != s:
                e = padre_arco[w]
                cap[e] -= 1
                cap[e ^ 1] += 1
                w = hacia[e ^ 1]
            flujo += 1
        mejor = flujo if mejor is None else min(mejor, flujo)
    return mejor, ops


def cota_ops_verificador(n, aristas):
    """(n-1)(delta+1)·2m: n-1 flujos, cada uno a lo sumo delta aumentos más una búsqueda fallida, cada
    búsqueda examina a lo sumo los 2m arcos."""
    grado = [0] * n
    for u, v in aristas:
        grado[u] += 1
        grado[v] += 1
    return (n - 1) * (min(grado) + 1) * 2 * len(aristas)


_CACHE_V = {}


def V_flujos(x, y):
    """V de (c): ¿es y un corte mínimo?  Calcula lambda con flujos y compara con el valor de y.

    El costo es una función DETERMINISTA del grafo, así que se calcula una vez y se cobra en cada llamada
    (no se vuelve a ejecutar lo mismo miles de veces en las simulaciones)."""
    n, aristas = x
    clave = (n, tuple(aristas))
    if clave not in _CACHE_V:
        _CACHE_V[clave] = lambda_por_flujos(n, aristas)
    lam, ops = _CACHE_V[clave]
    return len(y) == lam, ops


@lru_cache(maxsize=None)
def _distribucion(n, aristas, grupos):
    if len(set(grupos)) == 2:
        return ((sum(grupos[u] != grupos[v] for u, v in aristas), Fraction(1)),)
    libres = [(u, v) for u, v in aristas if grupos[u] != grupos[v]]
    L = len(libres)
    out = {}
    for u, v in libres:
        a, b = grupos[u], grupos[v]
        nuevo, vistos = [], {}
        for g in (a if h == b else h for h in grupos):          # fundir el grupo b en el a
            vistos.setdefault(g, len(vistos))
            nuevo.append(vistos[g])
        for valor, pr in _distribucion(n, aristas, tuple(nuevo)):
            out[valor] = out.get(valor, 0) + pr / L
    return tuple(sorted(out.items()))


def distribucion_karger(n, aristas):
    """Distribución EXACTA del valor que devuelve la contracción: {valor: probabilidad}, como fracciones.

    Se calcula sobre las particiones alcanzables: cada paso elige uniformemente entre las aristas que no
    son lazos (con multiplicidad), que es lo que hace el barajar-y-recorrer del libro."""
    return dict(_distribucion(n, tuple(aristas), tuple(range(n))))


def p_exito_exacta(n, aristas):
    """Pr[una corrida devuelve un corte mínimo], exacta."""
    dist = distribucion_karger(n, aristas)
    return dist[min(dist)]


def costo_medio_M(n, aristas, rng, corridas=2000):
    return sum(karger(n, aristas, rng)[1] for _ in range(corridas)) / corridas


# Familias de grafos (capítulo 15, §9-§10)
def ciclo(n):
    return [(i, (i + 1) % n) for i in range(n)]


def ciclo_doble(n):
    return [e for i, e in enumerate(ciclo(n)) for _ in range(1 if i in (0, n // 2) else 2)]


def dos_cliques(n):
    h = n // 2
    return ([(u, v) for u in range(h) for v in range(u + 1, h)]
            + [(u, v) for u in range(h, n) for v in range(u + 1, n)] + [(0, h)])


def grafo_g8():
    return ([(u, v) for u in range(4) for v in range(u + 1, 4)]
            + [(u, v) for u in range(4, 8) for v in range(u + 1, 8)] + [(0, 4), (3, 7)])


def multigrafo_conexo(n, extra, rng):
    E = [(v, rng.randrange(v)) for v in range(1, n)]
    E += [tuple(rng.sample(range(n), 2)) for _ in range(extra)]
    return E


# --------------------------------------------------------------------------- #
# (d) El ejercicio 7 del capítulo 8: Las Vegas -> Monte Carlo, y de vuelta
# --------------------------------------------------------------------------- #
def exito_y_costo_con_corte(dist, corte):
    """Un Las Vegas cuyo tiempo X tiene distribución `dist` ({tiempo: probabilidad}) se corta a `corte` pasos.
    Devuelve (q, c): q = Pr[X <= corte] y c = E[min(X, corte)]."""
    q = sum(pr for x, pr in dist.items() if x <= corte)
    c = sum(pr * min(x, corte) for x, pr in dist.items())
    return q, c


def tiempo_reiniciado_exacto(dist, T, verificacion=1):
    """Tiempo esperado EXACTO de aplicar (a) a A_1 (cortar a 2T): (E[costo de una iteración]) / q.
    Se obtiene de E = c + (1 - q) E, que vale porque E es finito por (a)."""
    q, c = exito_y_costo_con_corte(dist, 2 * T)
    return (c + verificacion) / q


def cota_a_para_A1(T, verificacion=1):
    """Lo que dice (a) tal cual: A_1 cuesta a lo sumo 2T, acierta con p = 1/2: (2T + T') / (1/2)."""
    return (2 * T + verificacion) * 2


def cota_refinada_para_A1(T, verificacion=1):
    """Con la esperanza de la iteración (c <= E[X] <= T) en vez de su máximo (2T): (T + T') / (1/2)."""
    return (T + verificacion) * 2


def cota_con_corte_c(c):
    """Si se corta a c·T (c > 1), (a) con Markov da c·T / (1 - 1/c) = c^2 / (c - 1) · T."""
    return c * c / (c - 1)


def ak_cota(k):
    """(a) aplicado a A_k (tiempo 2kT, éxito >= 1 - 2^-k): 2k / (1 - 2^-k) · T."""
    return 2 * k / (1 - 2.0 ** -k)


def simular_reiniciado(dist, T, rng, verificacion=1):
    """Una corrida de (a) aplicado a A_1: cada iteración sortea X de `dist`, gasta min(X, 2T) + verificación
    y termina si X <= 2T.  Devuelve el costo total (con fracciones de `dist` convertidas a float)."""
    valores = list(dist)
    pesos = [float(dist[v]) for v in valores]
    total = 0
    while True:
        x = rng.choices(valores, pesos)[0]
        total += min(x, 2 * T) + verificacion
        if x <= 2 * T:
            return total


def dist_geometrica(p, c, tope):
    """X = c·G con G geométrica de parámetro p (Fracciones), truncada en `tope` rondas con el resto
    de la masa acumulada en tope+1.  Solo para cuentas exactas aproximadas por el lado seguro."""
    dist = {}
    for j in range(1, tope + 1):
        dist[c * j] = p * (1 - p) ** (j - 1)
    dist[c * (tope + 1)] = (1 - p) ** tope
    return dist


def dist_dos_puntos(T):
    """X = 0 con probabilidad 1 - s y X = 2T + 1 con probabilidad s = T/(2T+1): E[X] = T exacta.
    Es el caso en que el refinamiento 2T de (d) casi se alcanza."""
    s = Fraction(T, 2 * T + 1)
    return {0: 1 - s, 2 * T + 1: s}


# --------------------------------------------------------------------------- #
# Informe
# --------------------------------------------------------------------------- #
def informe():
    rng = random.Random(3)

    print("== (a) La cota es exacta cuando la corrida cuesta siempre T + T' y acierta con prob. p exacta ==")
    for p, T, Tp in ((Fraction(1, 2), 10, 5), (Fraction(1, 28), 100, 400), (Fraction(1, 10), 7, 3)):
        suma = sum(k * p * (1 - p) ** (k - 1) * (T + Tp) for k in range(1, 4000))
        print(f"p = {p}, T = {T}, T' = {Tp}: (T+T')/p = {float(esperado_exacto_geometrico(T, Tp, p)):.4f}; "
              f"suma de la serie hasta k = 4000: {float(suma):.4f}")

    print("\n== (a) Error plantado: monedas repetidas en el Karger de G8 ==")
    n8, g8 = 8, grafo_g8()
    pex = p_exito_exacta(n8, g8)
    print(f"p exacta (todas las particiones) = {pex} = {float(pex):.5f};  cota del teorema 2/(n(n-1)) = {2 / 56:.5f}")
    x = (n8, g8)
    semillas = range(4000)
    terminan = sum(las_vegas_misma_semilla(M_karger, V_flujos, x, s, 30)[0] is not None for s in semillas)
    print(f"con la misma semilla: terminan en 30 iteraciones {terminan} de {len(semillas)} "
          f"({terminan / len(semillas):.4f}); el resto no termina nunca")

    print("\n== (b) Freivalds ==")
    print(f"{'n':>4} {'T=3n²':>7} {'T´=n³':>8} {'sí: costo':>10} {'no: E[costo]':>13} {'n³ solo':>8}  testigo (no): 2·3n²")
    for n in (4, 8, 16, 32, 64):
        T, Tp = 3 * n * n, n ** 3
        print(f"{n:>4} {T:>7} {Tp:>8} {T + Tp:>10} {2 * (T + Tp):>13} {Tp:>8}  {2 * T:>6}")

    print("\n== (c) Karger con el verificador por flujos ==")
    print(f"{'grafo':<16} {'n':>3} {'m':>3} {'λ':>2} {'p exacta':>9} {'T medido':>9} {'T´ medido':>10} {'cota T´':>8} "
          f"{'(T+T´)/p':>10} {'T´ solo':>8} {'cociente':>9}")
    for nombre, n, E in (("G8", 8, grafo_g8()), ("ciclo doble", 8, ciclo_doble(8)), ("2 cliques", 8, dos_cliques(8)),
                         ("ciclo", 8, ciclo(8)), ("2 cliques", 9, dos_cliques(9))):
        lam, tp = lambda_por_flujos(n, E)
        p = p_exito_exacta(n, E)
        T = costo_medio_M(n, E, rng, 1500)
        total = (T + tp) / float(p)
        print(f"{nombre:<16} {n:>3} {len(E):>3} {lam:>2} {float(p):>9.4f} {T:>9.1f} {tp:>10} {cota_ops_verificador(n, E):>8} "
              f"{total:>10.0f} {tp:>8} {total / tp:>9.2f}")
    print("cota del teorema: (T+T')/p con p = 2/(n(n-1)):  n(n-1)/2 veces (T+T')")

    print("\n== (d) Las Vegas -> Monte Carlo -> Las Vegas ==")
    print("distribución de dos puntos (E[X] = T exacta): tiempo esperado de A_1 + (a), contra las dos cotas")
    print(f"{'T':>6} {'q':>8} {'exacto':>9} {'refinada 2(T+1)':>16} {'(a): 2(2T+1)':>13}  exacto/T")
    for T in (1, 10, 100, 1000, 10 ** 5):
        d = dist_dos_puntos(T)
        q, _ = exito_y_costo_con_corte(d, 2 * T)
        ex = tiempo_reiniciado_exacto(d, T)
        print(f"{T:>6} {float(q):>8.5f} {float(ex):>9.2f} {cota_refinada_para_A1(T):>16} {cota_a_para_A1(T):>13}  {float(ex) / T:.4f}")
    print("cortando a c·T: c²/(c-1) =", {c: round(cota_con_corte_c(c), 3) for c in (1.5, 2, 3, 4)})
    print("A_k con (a): 2k/(1-2^-k) =", {k: round(ak_cota(k), 3) for k in (1, 2, 3, 4, 8)})


if __name__ == "__main__":
    informe()
