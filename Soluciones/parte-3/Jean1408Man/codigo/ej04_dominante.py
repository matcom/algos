"""Ejercicio 4: conjunto dominante, set cover y k-center.

* (a) dominante -> set cover (universo V, conjunto N[v] de costo 1) y goloso: razón H_(Delta+1).
* (b) el compañero: "k-center tiene 2-aproximación, así que el dominante tiene razón constante".
  - toda elección de k centros tiene radio <= 2 (la garantía no dice nada);
  - el recorrido del más lejano (Gonzalez), repetido hasta radio 1, en una estrella;
  - y la reducción inversa set cover -> dominante, que conserva el óptimo.

Uso:  python3 ej04_dominante.py
"""
import itertools
import json
import math
import os
import random
from fractions import Fraction

CARPETA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figuras")


def vecindarios(n, aristas):
    N = [{v} for v in range(n)]
    for u, v in aristas:
        N[u].add(v)
        N[v].add(u)
    return N


def es_dominante(D, N):
    return set().union(*(N[v] for v in D)) >= set(range(len(N))) if D else len(N) == 0


def gamma(n, aristas):
    N = vecindarios(n, aristas)
    for k in range(1, n + 1):
        for D in itertools.combinations(range(n), k):
            if es_dominante(D, N):
                return k, set(D)


def H(d):
    return sum(Fraction(1, i) for i in range(1, d + 1))


# ---------- (a) dominante como set cover ----------
def a_set_cover(n, aristas):
    """Universo V, un conjunto N[v] por vértice, todos de costo 1. El conjunto j es N[j]."""
    return set(range(n)), vecindarios(n, aristas), [1] * n


def set_cover_goloso(U, conjuntos, costo):
    falta, elegidos = set(U), []
    while falta:
        j = min((j for j in range(len(conjuntos)) if conjuntos[j] & falta),
                key=lambda j: Fraction(costo[j], len(conjuntos[j] & falta)))
        falta -= conjuntos[j]
        elegidos.append(j)
    return elegidos


def dominante_goloso(n, aristas):
    U, S, c = a_set_cover(n, aristas)
    D = set_cover_goloso(U, S, c)         # el conjunto j corresponde al vértice j
    return set(D)


# ---------- (b) k-center con distancias 1 y 2 ----------
def distancia(N):
    return lambda u, v: 0 if u == v else (1 if v in N[u] else 2)


def radio(C, N):
    d = distancia(N)
    return max(min(d(p, c) for c in C) for p in range(len(N)))


def mas_lejano(n, aristas, inicio):
    """Gonzalez: empieza en `inicio`, agrega siempre el punto más lejano de los centros
    (el de menor índice si hay empate). Devuelve los centros en el orden en que los toma,
    hasta que el radio es <= 1 (todo vértice dominado)."""
    N = vecindarios(n, aristas)
    d = distancia(N)
    centros = [inicio]
    while radio(centros, N) > 1:
        lejos = {p: min(d(p, c) for c in centros) for p in range(n)}
        centros.append(max(range(n), key=lambda p: (lejos[p], -p)))
    return centros


def peor_inicio(n, aristas):
    return max((mas_lejano(n, aristas, s) for s in range(n)), key=len)


def estrella(n_hojas):
    return n_hojas + 1, [(0, i) for i in range(1, n_hojas + 1)]


# ---------- set cover -> dominante (reducción inversa) ----------
def sc_a_dominante(U, conjuntos):
    """Vértices: los conjuntos s_0..s_{m-1} (un clique) y los elementos m + i.
    El elemento i es vecino de cada conjunto que lo contiene."""
    m, elems = len(conjuntos), sorted(U)
    idx = {e: m + i for i, e in enumerate(elems)}
    aristas = list(itertools.combinations(range(m), 2))
    aristas += [(j, idx[e]) for j, S in enumerate(conjuntos) for e in S]
    return m + len(elems), aristas


def sc_optimo(U, conjuntos):
    for k in range(1, len(conjuntos) + 1):
        for T in itertools.combinations(range(len(conjuntos)), k):
            if set().union(*(conjuntos[j] for j in T)) >= U:
                return k


def grafo_al_azar(n, p, rng):
    return [e for e in itertools.combinations(range(n), 2) if rng.random() < p]


if __name__ == "__main__":
    rng = random.Random(4)

    # (a)
    peor, peor_cota, casos = Fraction(0), Fraction(0), 0
    for _ in range(600):
        n = rng.randint(2, 12)
        E = grafo_al_azar(n, rng.choice([0.15, 0.3, 0.5]), rng)
        N = vecindarios(n, E)
        D = dominante_goloso(n, E)
        assert es_dominante(D, N)
        g, _ = gamma(n, E)
        delta1 = max(len(x) for x in N)                   # Delta + 1
        razon = Fraction(len(D), g)
        assert razon <= H(delta1) <= H(n)
        peor = max(peor, razon)
        casos += 1
    print(f"(a) {casos} grafos con n <= 12: el goloso siempre domina; peor razón {float(peor):.2f}; "
          f"nunca supera H_(Delta+1) ni H_n\n")

    # (b1) con distancias 1 y 2, cualquier elección de k centros tiene radio <= 2
    for _ in range(300):
        n = rng.randint(2, 12)
        E = grafo_al_azar(n, rng.choice([0.1, 0.3, 0.6]), rng)
        N = vecindarios(n, E)
        for k in range(1, n + 1):
            C = rng.sample(range(n), k)
            assert radio(C, N) <= 2
    print("(b) 300 grafos: toda elección de k centros tiene radio <= 2 (la garantía 2 no excluye nada)")

    # (b2) la estrella
    print("\nestrella K_{1,m}: gamma = 1 (el centro)")
    print(f"{'m':>5} {'k=1 desde una hoja: radio':>26} {'centros hasta radio 1 (hoja)':>30} "
          f"{'(desde el centro)':>18}")
    datos_estrella = []
    for m in (2, 4, 8, 16, 32, 64):
        n, E = estrella(m)
        N = vecindarios(n, E)
        assert gamma(n, E)[0] == 1 if m <= 12 else True
        r1 = radio([1], N)
        desde_hoja = mas_lejano(n, E, 1)
        desde_centro = mas_lejano(n, E, 0)
        assert es_dominante(desde_hoja, N) and len(desde_hoja) == m and len(desde_centro) == 1
        print(f"{m:>5} {r1:>26} {len(desde_hoja):>30} {len(desde_centro):>18}")
        datos_estrella.append((m, len(desde_hoja)))

    # (b3) grafos al azar: Gonzalez con el peor inicio contra gamma
    print("\ngrafos al azar: tamaño del dominante que sale de Gonzalez (peor inicio) / gamma")
    print(f"{'n':>4} {'grafos':>7} {'razón media':>12} {'razón máxima':>13} {'k=gamma tiene radio 2':>23}")
    datos_azar = []
    for n in (6, 8, 10, 12, 14):
        razones, radio2, total = [], 0, 0
        for _ in range(120):
            E = grafo_al_azar(n, rng.choice([0.15, 0.25, 0.4]), rng)
            if not E:
                continue
            g, _ = gamma(n, E)
            N = vecindarios(n, E)
            D = peor_inicio(n, E)
            assert es_dominante(D, N)
            razones.append(len(D) / g)
            # con k = gamma centros, Gonzalez desde el peor inicio: ¿radio 2 aunque OPT = 1?
            ini = max(range(n), key=lambda s: radio(mas_lejano(n, E, s)[:g], N))
            radio2 += radio(mas_lejano(n, E, ini)[:g], N) == 2
            total += 1
        print(f"{n:>4} {total:>7} {sum(razones) / len(razones):>12.2f} {max(razones):>13.2f} "
              f"{radio2:>17} de {total}")
        datos_azar.append((n, max(razones)))

    # reducción inversa
    for _ in range(300):
        m = rng.randint(2, 6)
        U = set(range(rng.randint(2, 7)))
        conjuntos = [set(e for e in U if rng.random() < 0.4) for _ in range(m)]
        for e in U:
            if not any(e in S for S in conjuntos):
                conjuntos[rng.randrange(m)].add(e)
        n, E = sc_a_dominante(U, conjuntos)
        assert gamma(n, E)[0] == sc_optimo(U, conjuntos)
    print("\nset cover -> dominante: en 300 instancias, gamma(G) = óptimo de set cover")

    os.makedirs(CARPETA, exist_ok=True)
    json.dump(dict(estrella=datos_estrella, azar=datos_azar),
              open(os.path.join(CARPETA, "ej04_datos.json"), "w"))
