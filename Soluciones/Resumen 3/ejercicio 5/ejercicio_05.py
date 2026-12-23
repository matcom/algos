"""
Ejercicio 5 del Resumen de la Parte III: diez resultados hipotéticos, ¿qué refutarían?

Este ejercicio es de demostración, no de cálculo, pero casi cada paso de las demostraciones
se puede *ejecutar* sobre instancias chicas. Este módulo reúne esas comprobaciones:

  * TSP (cap. 22, teorema 1, y su extensión a α(n) del cap. 23, §12)     -> caso (h)
  * k-center métrico desde conjunto dominante (cap. 21, teorema 7)      -> caso (f)
  * 3-PARTICIÓN -> makespan y «un FPTAS resuelve exacto» (cap. 23)      -> caso (e)
  * suma de subconjuntos: la tabla O(nT) y la reducción 3-SAT (cap. 19) -> caso (g)
  * umbrales de vertex cover con aritmética exacta (cap. 21, 23)        -> casos (i), (j)
  * exponentes de ETH/SETH y división de cláusulas (cap. 20, 18)        -> casos (a)-(d)
  * la tabla de veredictos y su coherencia con la escalera P=NP ⇒ ¬ETH ⇒ ¬SETH

Solo biblioteca estándar. Todo lo que se compara con un umbral usa enteros o Fraction.
"""
import itertools
import math
import random
from fractions import Fraction


# ====================================================================================
# 0. La tabla de veredictos (única fuente de verdad: la usan los tests y las figuras)
# ====================================================================================
# (refuta P≠NP, refuta ETH, refuta SETH). La escalera P=NP ⇒ ¬ETH ⇒ ¬SETH obliga a que
# la tupla sea monótona: si refuta P≠NP, refuta las otras dos, etc.
VEREDICTOS = {
    "a": dict(texto="vertex cover en O(1,1^k (n+m))",
              pne=False, eth=False, seth=False, grupo="nada"),
    "b": dict(texto="conjunto independiente en O(2^√N)",
              pne=False, eth=True, seth=True, grupo="eth"),
    "c": dict(texto="3-SAT en O(1,3^n)",
              pne=False, eth=False, seth=False, grupo="nada"),
    "d": dict(texto="∀k, k-SAT en O(1,99^n)",
              pne=False, eth=False, seth=True, grupo="seth"),
    "e": dict(texto="FPTAS para makespan con m libre",
              pne=True, eth=True, seth=True, grupo="pne"),
    "f": dict(texto="1,9-aproximación de k-center métrico",
              pne=True, eth=True, seth=True, grupo="pne"),
    "g": dict(texto="suma de subconjuntos polinomial si T ≤ n^5",
              pne=False, eth=False, seth=False, grupo="nada"),
    "h": dict(texto="aproximación de razón n para TSP general",
              pne=True, eth=True, seth=True, grupo="pne"),
    "i": dict(texto="1,5-aproximación de vertex cover",
              pne=False, eth=False, seth=False, grupo="nada"),
    "j": dict(texto="1,4-aproximación de vertex cover",
              pne=True, eth=True, seth=True, grupo="pne"),
}


def escalera_coherente(v):
    """P≠NP refutada ⇒ ETH refutada ⇒ SETH refutada."""
    return all((not x["pne"] or x["eth"]) and (not x["eth"] or x["seth"]) for x in v.values())


# ====================================================================================
# 1. Caso (h): TSP sin razón. Cap. 22, teorema 1, con α(n) del cap. 23, §12
# ====================================================================================
ALFAS = {
    "1,5": lambda n: Fraction(3, 2),
    "2": lambda n: Fraction(2),
    "10": lambda n: Fraction(10),
    "n": lambda n: Fraction(n),            # el caso (h)
    "n²": lambda n: Fraction(n * n),
    "2ⁿ": lambda n: Fraction(2 ** n),
}


def costo_no_arista(n, alfa):
    """c = ⌈(α(n) − 1) n⌉ + 2  (cap. 23, §12; para α entero es el (α − 1)n + 2 del teorema 1)."""
    x = (alfa - 1) * n
    return -((-x.numerator) // x.denominator) + 2


def entrada_tsp(n, aristas, alfa):
    c = costo_no_arista(n, alfa)
    E = {frozenset(e) for e in aristas}
    return [[0 if i == j else 1 if frozenset((i, j)) in E else c for j in range(n)] for i in range(n)]


def tsp_optimo(d):
    """Fuerza bruta: fija la ciudad 0 y prueba las (n−1)! permutaciones."""
    n = len(d)
    mejor = None
    for p in itertools.permutations(range(1, n)):
        ruta = (0,) + p
        costo = sum(d[ruta[i]][ruta[(i + 1) % n]] for i in range(n))
        if mejor is None or costo < mejor:
            mejor = costo
    return mejor


def hamiltoniano(n, aristas):
    """Ciclo hamiltoniano por programación dinámica sobre subconjuntos (independiente de tsp_optimo)."""
    if n < 3:
        return False
    adj = [0] * n
    for u, v in aristas:
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    dp = [0] * (1 << n)                    # dp[S] = vértices donde puede terminar un camino 0→…⊆S
    dp[1] = 1
    for S in range(1, 1 << n):
        if not S & 1 or not dp[S]:
            continue
        for v in range(n):
            if dp[S] >> v & 1:
                libres = adj[v] & ~S
                while libres:
                    w = (libres & -libres).bit_length() - 1
                    dp[S | 1 << w] |= 1 << w
                    libres &= libres - 1
    todos = (1 << n) - 1
    return any(dp[todos] >> v & 1 and adj[v] & 1 for v in range(1, n))


def todos_los_grafos(n):
    pares = list(itertools.combinations(range(n), 2))
    for m in range(1 << len(pares)):
        yield [p for i, p in enumerate(pares) if m >> i & 1]


def bits(x):
    return int(x).bit_length()


# ====================================================================================
# 2. Caso (f): k-center métrico desde conjunto dominante. Cap. 21, teorema 7
# ====================================================================================
def distancias_kcenter(n, aristas):
    E = {frozenset(e) for e in aristas}
    return [[0 if i == j else 1 if frozenset((i, j)) in E else 2 for j in range(n)] for i in range(n)]


def es_metrica(d):
    n = len(d)
    return all(d[x][z] <= d[x][y] + d[y][z] for x in range(n) for y in range(n) for z in range(n))


def kcenter_optimo(d, k):
    n = len(d)
    return min(max(min(d[v][c] for c in C) for v in range(n))
               for C in itertools.combinations(range(n), k))


def dominante_minimo(n, aristas):
    N = [{v} for v in range(n)]
    for u, v in aristas:
        N[u].add(v); N[v].add(u)
    for k in range(1, n + 1):
        for D in itertools.combinations(range(n), k):
            if set().union(*(N[v] for v in D)) == set(range(n)):
                return k


# ====================================================================================
# 3. Caso (e): 3-PARTICIÓN -> makespan, y «un FPTAS resuelve exacto» (cap. 23, §8-§9)
# ====================================================================================
def tres_particion(a, B):
    """¿Se pueden repartir los 3q números en q grupos que sumen B? (fuerza bruta)."""
    a = sorted(a, reverse=True)

    def rec(resto):
        if not resto:
            return True
        x = resto[0]
        for i, j in itertools.combinations(range(1, len(resto)), 2):
            if x + resto[i] + resto[j] == B:
                nuevo = [resto[t] for t in range(1, len(resto)) if t not in (i, j)]
                if rec(nuevo):
                    return True
        return False
    return sum(a) == len(a) // 3 * B and rec(a)


def makespan_optimo(t, m):
    """Makespan mínimo exacto (ramificación con simetría y poda)."""
    t = sorted(t, reverse=True)
    mejor = [sum(t)]

    def rec(i, cargas):
        if max(cargas) >= mejor[0]:
            return
        if i == len(t):
            mejor[0] = max(cargas)
            return
        vistas = set()
        for j in range(m):
            if cargas[j] in vistas:
                continue
            vistas.add(cargas[j])
            cargas[j] += t[i]
            rec(i + 1, cargas)
            cargas[j] -= t[i]
    rec(0, [0] * m)
    return mejor[0]


def instancia_3p(q, B, rng, si=True):
    """Genera 3q números con B/4 < a_i < B/2 y suma qB. Si si=True, con 3-partición por construcción;
    si no, se perturba (+1, −1) hasta que la fuerza bruta diga que no hay."""
    lo, hi = B // 4 + 1, (B - 1) // 2 if B % 2 else B // 2 - 1
    for _ in range(10_000):
        a = []
        for _ in range(q):
            while True:
                x, y = rng.randint(lo, hi), rng.randint(lo, hi)
                z = B - x - y
                if lo <= z <= hi:
                    a += [x, y, z]; break
        if si:
            return a
        i, j = rng.sample(range(3 * q), 2)
        a[i] += 1; a[j] -= 1
        if all(lo <= x <= hi for x in a) and not tres_particion(a, B):
            return a
    return None


def fptas_exacto_aritmetica(r):
    """Teorema 5, el paso de enteros: con ε = 1/(r+1), todo entero c con OPT ≤ c ≤ (1+ε)·OPT y OPT ≤ r
    es igual a OPT. Devuelve True si se cumple para todo OPT en 1..r."""
    eps = Fraction(1, r + 1)
    for opt in range(1, r + 1):
        for c in range(opt, int((1 + eps) * opt) + 2):
            if c <= (1 + eps) * opt and c != opt:
                return False
    return True


# ====================================================================================
# 4. Caso (g): suma de subconjuntos. Tabla O(nT) y la reducción de 3-SAT (cap. 19, §8)
# ====================================================================================
def suma_tabla(a, T):
    """Tabla de booleanos de la suma de subconjuntos. Devuelve (¿hay subconjunto con suma T?, nº de
    celdas visitadas). Los números mayores que T no sirven y se ignoran: da igual cuántos bits tengan."""
    ok = [False] * (T + 1)
    ok[0] = True
    celdas = 0
    for x in a:
        if x > T:
            continue
        for s in range(T, x - 1, -1):
            celdas += 1
            if ok[s - x]:
                ok[s] = True
    return ok[T], celdas


def suma_fuerza_bruta(a, T):
    return any(sum(S) == T for r in range(len(a) + 1) for S in itertools.combinations(a, r))


def a_suma(clausulas, n, base=10, meta_clausula=4):
    """3-SAT -> suma de subconjuntos (la del cap. 19, §8). Devuelve (números, meta)."""
    k = len(clausulas)
    filas = []
    for i in range(1, n + 1):
        for l in (i, -i):
            filas.append([int(c == i - 1) for c in range(n)] + [int(l in cl) for cl in clausulas])
    for j in range(k):
        for h in (1, 2):
            filas.append([0] * n + [h * (c == j) for c in range(k)])
    meta = [1] * n + [meta_clausula] * k
    valor = lambda ds: sum(d * base ** e for e, d in enumerate(reversed(ds)))
    return [valor(f) for f in filas], valor(meta)


def formula_al_azar(n, k, rng):
    return [tuple(v * rng.choice((-1, 1)) for v in rng.sample(range(1, n + 1), 3)) for _ in range(k)]


def satisfacible(clausulas, n):
    return any(all(any((l > 0) == bool(m >> (abs(l) - 1) & 1) for l in cl) for cl in clausulas)
               for m in range(1 << n))


# ====================================================================================
# 5. Casos (i), (j): umbrales de vertex cover, con aritmética exacta
# ====================================================================================
def menor_que_raiz2(x):
    """x < √2  ⇔  x² < 2 (x > 0), exacto con Fraction."""
    x = Fraction(x)
    return x * x < 2


def mayor_que_raiz2(x):
    x = Fraction(x)
    return x * x > 2


def dinur_safra_mayor_que_1_3606():
    """El valor exacto del umbral de Dinur-Safra, 10√5 − 21, comparado con 1,3606: (1,3606 + 21)² < 500."""
    return Fraction(223606, 10000) ** 2 < 500


# ====================================================================================
# 6. Casos (a)-(d): exponentes, o(·) contra Θ(·), y división de cláusulas
# ====================================================================================
def exponente(base):
    """δ tal que base^n = 2^(δ n)."""
    return math.log2(base)


def n0_raiz(eps):
    """Menor N tal que √N ≤ ε N para todo N' ≥ N: N ≥ 1/ε² (g(N) = √N cumple g(N)/N → 0)."""
    return math.ceil(1 / (eps * eps))


def a_3cnf(clausulas, n):
    """Cada cláusula de j > 3 literales se parte en j − 2 de 3 con j − 3 variables nuevas (equisatisfacible).
    Las de menos de 3 se completan repitiendo un literal. Devuelve (cláusulas, n_nuevo)."""
    nuevas, sig = [], n + 1
    for cl in clausulas:
        cl = list(cl)
        if len(cl) <= 3:
            nuevas.append(tuple(cl + [cl[-1]] * (3 - len(cl))))
        else:
            y = sig; sig += 1
            nuevas.append((cl[0], cl[1], y))
            for l in cl[2:-2]:
                y2 = sig; sig += 1
                nuevas.append((-y, l, y2)); y = y2
            nuevas.append((-y, cl[-2], cl[-1]))
    return nuevas, sig - 1


def formula_k_al_azar(n, m, k, rng):
    return [tuple(v * rng.choice((-1, 1)) for v in rng.sample(range(1, n + 1), rng.randint(1, k)))
            for _ in range(m)]


if __name__ == "__main__":
    print("escalera coherente:", escalera_coherente(VEREDICTOS))
    for letra, v in VEREDICTOS.items():
        print(letra, v["texto"], "→", "P≠NP" if v["pne"] else "ETH" if v["eth"] else "SETH" if v["seth"] else "ninguna")
