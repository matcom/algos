"""Ejercicio 5: diez resultados hipotéticos y qué refutarían.

El script comprueba, sobre instancias chicas, los pasos concretos de las cadenas de teoremas
que se usan, y calcula las cotas numéricas:

* exponentes: log2 de las bases de (a), (c), (d), y el reparto del lema de esparcimiento en (b);
* (e) 3-PARTICIÓN -> makespan con m libre (teorema 4 del capítulo 23);
* (f) dominante -> k-center con distancias 1 y 2 (teorema 7 del capítulo 21);
* (g) la tabla de suma de subconjuntos con T <= n^5;
* (h) ciclo hamiltoniano -> TSP con razón alpha(n) = n (teorema 1 del capítulo 22).

Uso:  python3 ej05_hipoteticos.py
"""
import itertools
import math
import random


# ---------------- números ----------------
def exponentes():
    print("log2 de cada base (exponente de la forma 2^(c k) o 2^(c n)):")
    for nombre, b in (("(a) 1,1^k", 1.1), ("(c) 1,3^n", 1.3), ("(d) 1,99^n", 1.99)):
        print(f"  {nombre:<12} c = {math.log2(b):.4f}")
    # (d): SETH dice s_inf = 1; la hipótesis da s_k <= log2(1,99) para todo k
    assert math.log2(1.99) < 1
    # umbrales de vertex cover y k-center
    print("\numbrales de aproximación:")
    for nombre, v in (("Dinur–Safra (NP-duro por debajo de)", 1.3606), ("sqrt(2) (Khot–Minzer–Safra)", math.sqrt(2)),
                      ("garantía conocida (Gavril)", 2.0)):
        print(f"  {nombre:<40} {v:.4f}")
    for ratio in (1.4, 1.5):
        print(f"  vertex cover con razón {ratio}: debajo de sqrt(2)? {ratio < math.sqrt(2)}; "
              f"debajo de 1,3606? {ratio < 1.3606}")
    assert 1.4 < math.sqrt(2) < 1.5 and 1.3606 < 1.4


def esparcimiento(c=10):
    """(b): un algoritmo 2^(sqrt N) para independiente da 3-SAT en 2^((2 eps + o(1)) n)."""
    print("\n(b) tiempo de 3-SAT con la reducción: 2^(eps n) formulas, cada una un grafo de N <= 3 c n vértices")
    print(f"    c = {c}; exponente total / n = 2 eps + sqrt(3 c n)/n  (eps = 0,01)")
    previo = None
    for n in (10 ** 3, 10 ** 4, 10 ** 5, 10 ** 6, 10 ** 8):
        e = 0.01
        total = e + e + math.sqrt(3 * c * n) / n          # eps (partir) + eps (independiente) + raíz
        print(f"    n = {n:>9}: exponente / n = {total:.4f}")
        assert previo is None or total < previo
        previo = total
    assert previo < 0.03


# ---------------- (e) 3-PARTICIÓN -> makespan ----------------
def tres_particion(a, B):
    n = len(a)
    q = n // 3

    def rec(libres, grupos):
        if not libres:
            return True
        i = libres[0]
        for j, k in itertools.combinations(libres[1:], 2):
            if a[i] + a[j] + a[k] == B and rec([x for x in libres if x not in (i, j, k)], grupos + 1):
                return True
        return False

    return sum(a) == q * B and rec(list(range(n)), 0)


def makespan_optimo(t, m):
    mejor = math.inf
    for asig in itertools.product(range(m), repeat=len(t)):
        cargas = [0] * m
        for x, j in zip(t, asig):
            cargas[j] += x
        mejor = min(mejor, max(cargas))
    return mejor


def prueba_makespan(rng):
    repetidas = {True: 0, False: 0}
    for _ in range(300):
        q = rng.choice([2, 3])
        B = rng.randint(12, 24)
        # B/4 < a < B/2 con enteros
        lo, hi = B // 4 + 1, (B - 1) // 2
        a = [rng.randint(lo, hi) for _ in range(3 * q)]
        # forzar suma q*B a veces: ajustar un elemento cuando se pueda
        if rng.random() < 0.6:
            for _ in range(60):
                s = sum(a)
                if s == q * B:
                    break
                i = rng.randrange(3 * q)
                a[i] = min(hi, max(lo, a[i] + (1 if s < q * B else -1)))
        if sum(a) != q * B:
            continue
        si = tres_particion(a, B)
        opt = makespan_optimo(a, q)
        assert si == (opt <= B)
        repetidas[si] += 1
    print(f"\n(e) 3-PARTICIÓN -> makespan con m = q máquinas y meta B: equivalentes en "
          f"{sum(repetidas.values())} instancias ({repetidas[True]} de sí, {repetidas[False]} de no)")
    # el número más grande no crece: Max(I') = max(max a_i, q)
    print("    la construcción copia los números: Max(I') = max(max a_i, q) <= Max(I) + q")


# ---------------- (f) dominante -> k-center ----------------
def k_center_optimo(n, aristas, k):
    ad = [{v} for v in range(n)]
    for u, v in aristas:
        ad[u].add(v)
        ad[v].add(u)
    mejor = 3
    for C in itertools.combinations(range(n), k):
        r = max(min(0 if p == c else (1 if c in ad[p] else 2) for c in C) for p in range(n))
        mejor = min(mejor, r)
    return mejor


def gamma(n, aristas):
    for k in range(1, n + 1):
        if k_center_optimo(n, aristas, k) <= 1:
            return k


def prueba_kcenter(rng):
    casos = 0
    for _ in range(200):
        n = rng.randint(2, 9)
        E = [e for e in itertools.combinations(range(n), 2) if rng.random() < rng.choice([.15, .3, .5])]
        g = gamma(n, E)
        for k in range(1, n + 1):
            opt = k_center_optimo(n, E, k)
            assert opt in (0, 1, 2) and (opt <= 1) == (g <= k)   # opt = 0 solo si k = n
            # una 1,9-aproximación (peor caso permitido) devuelve radio <= 1,9 * opt; los radios son enteros
            devuelto = math.floor(1.9 * opt)
            assert (devuelto <= 1) == (opt <= 1)               # decide el dominante
            casos += 1
    print(f"\n(f) dominante -> k-center: opt ∈ {{0, 1, 2}} y opt <= 1 si y solo si gamma <= k; "
          f"una 1,9-aproximación (radio entero <= 1,9·opt) lo decide: {casos} pares (grafo, k)")


# ---------------- (g) suma de subconjuntos con T <= n^5 ----------------
def suma_tabla(a, T):
    alcanzable = [False] * (T + 1)
    alcanzable[0] = True
    celdas = 0
    for x in a:
        for s in range(T, x - 1, -1):
            celdas += 1
            if alcanzable[s - x]:
                alcanzable[s] = True
    return alcanzable[T], celdas


def prueba_suma(rng):
    for _ in range(300):
        n = rng.randint(1, 10)
        a = [rng.randint(1, 15) for _ in range(n)]
        T = rng.randint(1, sum(a))
        brute = any(sum(S) == T for r in range(n + 1) for S in itertools.combinations(a, r))
        assert suma_tabla(a, T)[0] == brute
    print("\n(g) suma de subconjuntos con T <= n^5: la tabla O(nT) = O(n^6)")
    print(f"    {'n':>3} {'T = n^5':>10} {'celdas':>12} {'n^6':>12}")
    for n in (3, 5, 8, 12):
        T = n ** 5
        a = [rng.randint(1, T // n + 1) for _ in range(n)]
        _, celdas = suma_tabla(a, T)
        assert celdas <= n * T
        print(f"    {n:>3} {T:>10} {celdas:>12} {n ** 6:>12}")


# ---------------- (h) ciclo hamiltoniano -> TSP ----------------
def tsp_optimo(n, w):
    return min(sum(w[p[i]][p[(i + 1) % n]] for i in range(n)) for p in itertools.permutations(range(1, n)) for p in [(0,) + p])


def prueba_tsp(rng):
    filas = []
    for n in (4, 5, 6, 7):
        alpha = n                                         # razón n, que se calcula en tiempo polinomial
        c = math.ceil((alpha - 1) * n) + 2
        sies = nos = 0
        for _ in range(60):
            E = {e for e in itertools.combinations(range(n), 2) if rng.random() < rng.choice([.3, .5, .7])}
            w = [[0 if i == j else (1 if (min(i, j), max(i, j)) in E else c) for j in range(n)] for i in range(n)]
            ham = any(all((min(p[i], p[(i + 1) % n]), max(p[i], p[(i + 1) % n])) in E for i in range(n))
                      for p in ((0,) + q for q in itertools.permutations(range(1, n))))
            opt = tsp_optimo(n, w)
            if ham:
                assert opt == n
                sies += 1
            else:
                assert opt >= (n - 1) + c > alpha * n        # una alpha-aproximación no puede devolver eso
                nos += 1
        filas.append((n, c, sies, nos))
    print("\n(h) ciclo hamiltoniano -> TSP con razón alpha(n) = n (c = (alpha - 1) n + 2)")
    print(f"    {'n':>3} {'c':>5} {'hamiltonianos':>14} {'no':>4}   si es 'no': costo >= n - 1 + c > alpha n = n^2")
    for n, c, s, no in filas:
        print(f"    {n:>3} {c:>5} {s:>14} {no:>4}   {n - 1 + c} > {n * n}")


if __name__ == "__main__":
    rng = random.Random(5)
    exponentes()
    esparcimiento()
    prueba_makespan(rng)
    prueba_kcenter(rng)
    prueba_suma(rng)
    prueba_tsp(rng)
