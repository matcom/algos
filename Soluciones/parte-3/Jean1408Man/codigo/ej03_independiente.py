"""Ejercicio 3: un conjunto independiente a partir del cubrimiento por emparejamiento.

El algoritmo calcula C con cubrimiento_emparejamiento y devuelve S = V - C.

* (a) S es independiente (lema 5).
* (b) en n/2 aristas disjuntas, o en un camino con las aristas en orden, devuelve vacío
  y el máximo vale n/2.
* (c) con tau <= n/3, |S| >= alfa/2; la comprobación exhaustiva usa el PEOR emparejamiento
  maximal de cada grafo, no una sola orden de las aristas.

Uso:  python3 ej03_independiente.py        (tarda alrededor de un minuto)
"""
import itertools
import json
import os
import random
from fractions import Fraction

CARPETA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figuras")


def cubrimiento_emparejamiento(aristas):
    C, M = set(), []
    for u, v in aristas:
        if u not in C and v not in C:
            C |= {u, v}
            M.append((u, v))
    return C, M


def independiente_por_cubrimiento(n, aristas):
    C, _ = cubrimiento_emparejamiento(aristas)
    return set(range(n)) - C


def es_independiente(S, aristas):
    return all(not (u in S and v in S) for u, v in aristas)


def alfa_tau(n, aristas):
    """(alfa, tau) por fuerza bruta con máscaras: alfa = n - tau."""
    masc = [(1 << u) | (1 << v) for u, v in aristas]
    alfa = 0
    for S in range(1 << n):
        if all(S & m != m for m in masc):
            alfa = max(alfa, bin(S).count("1"))
    return alfa, n - alfa


def peor_emparejamiento_maximal(n, aristas):
    """Tamaño del mayor emparejamiento maximal: es el peor caso del algoritmo, porque
    el orden de las aristas puede producir cualquier emparejamiento maximal."""
    memo = {}

    def mejor(libres):
        if libres in memo:
            return memo[libres]
        r = 0
        for u, v in aristas:
            if libres >> u & 1 and libres >> v & 1:
                r = max(r, 1 + mejor(libres & ~(1 << u) & ~(1 << v)))
        memo[libres] = r
        return r

    return mejor((1 << n) - 1)


def todos_los_grafos(n):
    pares = list(itertools.combinations(range(n), 2))
    for m in range(1 << len(pares)):
        yield [p for i, p in enumerate(pares) if m >> i & 1]


def familia_emparejamiento(n):
    """n/2 aristas disjuntas."""
    return [(2 * i, 2 * i + 1) for i in range(n // 2)]


def familia_camino(n):
    """Camino 0-1-...-(n-1) con las aristas en orden."""
    return [(i, i + 1) for i in range(n - 1)]


if __name__ == "__main__":
    rng = random.Random(3)

    # (a) siempre independiente
    for _ in range(3000):
        n = rng.randint(1, 12)
        E = [p for p in itertools.combinations(range(n), 2) if rng.random() < rng.choice([.1, .3, .6])]
        rng.shuffle(E)
        assert es_independiente(independiente_por_cubrimiento(n, E), E)
    print("(a) 3000 grafos al azar con n <= 12 y orden al azar: siempre independiente\n")

    # (b)
    print("(b) familias donde devuelve el vacío")
    print(f"{'n':>4} {'emparejamiento':>26} {'camino':>26}")
    for n in range(2, 21, 2):
        fila = []
        for fam in (familia_emparejamiento, familia_camino):
            E = fam(n)
            S = independiente_por_cubrimiento(n, E)
            alfa = alfa_tau(n, E)[0] if n <= 16 else n // 2
            assert S == set() and alfa == n // 2 and es_independiente(S, E)
            fila.append(f"S = {len(S)}, alfa = {alfa}")
        print(f"{n:>4} {fila[0]:>26} {fila[1]:>26}")

    # (c) exhaustivo hasta n = 6 con el peor emparejamiento maximal
    print("\n(c) todos los grafos con n <= 6; peor caso = emparejamiento maximal de mayor tamaño")
    print(f"{'n':>2} {'tau':>4} {'grafos':>7} {'peor |S|/alfa':>14} {'cota (n-2tau)/(n-tau)':>22}")
    datos = []
    for n in range(2, 7):
        peor = {}                              # tau -> (razón mínima, cantidad de grafos)
        for E in todos_los_grafos(n):
            if not E:
                continue
            alfa, tau = alfa_tau(n, E)
            Cmax = 2 * peor_emparejamiento_maximal(n, E)
            S_peor = n - Cmax
            assert S_peor >= n - 2 * tau
            if 3 * tau <= n:                   # el enunciado (c)
                assert 2 * S_peor >= alfa, (n, E)
            r = Fraction(max(S_peor, 0), alfa)
            ant = peor.get(tau, (Fraction(10), 0))
            peor[tau] = (min(ant[0], r), ant[1] + 1)
        for tau in sorted(peor):
            cota = Fraction(max(n - 2 * tau, 0), n - tau)
            r, c = peor[tau]
            assert r >= cota
            marca = "  <- tau <= n/3" if 3 * tau <= n else ""
            print(f"{n:>2} {tau:>4} {c:>7} {float(r):>14.3f} {float(cota):>22.3f}{marca}")
            datos.append(dict(n=n, tau=tau, grafos=c, peor=float(r), cota=float(cota)))
    # las condiciones de (c) con grafos más grandes y órdenes al azar
    for _ in range(400):
        n = rng.randint(7, 11)
        E = [p for p in itertools.combinations(range(n), 2) if rng.random() < rng.choice([.1, .2, .3])]
        if not E:
            continue
        rng.shuffle(E)
        alfa, tau = alfa_tau(n, E)
        if 3 * tau <= n:
            assert 2 * len(independiente_por_cubrimiento(n, E)) >= alfa
    print("\n400 grafos al azar con 7 <= n <= 11: con tau <= n/3, |S| >= alfa/2 (cuando aplica)")

    # el caso ajustado: P3 repetidos
    for k in range(1, 6):
        n = 3 * k
        E = [e for i in range(k) for e in ((3 * i, 3 * i + 1), (3 * i + 1, 3 * i + 2))]
        S = independiente_por_cubrimiento(n, E)
        alfa, tau = alfa_tau(n, E)
        assert (len(S), alfa, tau) == (k, 2 * k, k)
    print("k copias de un camino de 3 vértices (n = 3k, tau = k = n/3): |S| = k, alfa = 2k, razón 1/2")

    os.makedirs(CARPETA, exist_ok=True)
    with open(os.path.join(CARPETA, "ej03_datos.json"), "w") as f:
        json.dump(datos, f)
