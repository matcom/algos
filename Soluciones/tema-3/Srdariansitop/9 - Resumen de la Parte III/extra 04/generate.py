"""Ejercicio 4 (tema 3, clase 9): conjunto dominante mínimo como set cover; el argumento falso vía k-center.

- (a) Universo V, un conjunto N[v] = {v} u N(v) de costo 1 por vértice. set_cover_goloso del capítulo 21, §10.
  Se comprueba que las soluciones se corresponden con el mismo costo, y la razón contra el óptimo y H_n.
- (b) Métrica 1/2 del teorema 7 del capítulo 21. Con k = gamma(G), el óptimo de k-center es 1; el más lejano
  devuelve radio <= 2 = 2 OPT, que vale para cualquier k centros, y no dice nada del tamaño del dominante.
"""
import builtins
import itertools
import os
import random
from fractions import Fraction

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

_SALIDA = []


def print(*a, **k):
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


def guardar_salida():
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")


OUT = os.path.dirname(os.path.abspath(__file__))
# Paleta: azul = goloso, gris = cota H, rojo = casos del argumento falso.
AZUL, GRIS, ROJO = "#2f6fdd", "#555555", "#d64545"


def set_cover_goloso(U, conjuntos, costo):  # capítulo 21, §10
    falta, elegidos, precio = set(U), [], {}
    while falta:
        j = min((j for j in range(len(conjuntos)) if conjuntos[j] & falta),
                key=lambda j: Fraction(costo[j], len(conjuntos[j] & falta)))
        nuevos = conjuntos[j] & falta
        for e in nuevos:
            precio[e] = Fraction(costo[j], len(nuevos))
        falta -= nuevos
        elegidos.append(j)
    return elegidos, precio


def H(d):
    return sum(Fraction(1, i) for i in range(1, d + 1))


def vecindades(n, E):
    N = [{v} for v in range(n)]
    for u, v in E:
        N[u].add(v)
        N[v].add(u)
    return N


def es_dominante(D, N, n):
    return set().union(*(N[v] for v in D)) == set(range(n)) if D else n == 0


def dominante_optimo(n, N):
    for k in range(1, n + 1):
        for D in itertools.combinations(range(n), k):
            if es_dominante(D, N, n):
                return k, D


def mas_lejano_d(d, k):  # el más lejano del capítulo 21, §8, sobre una matriz de distancias
    C = [0]
    while len(C) < k:
        C.append(max(range(len(d)), key=lambda j: min(d[j][c] for c in C)))
    return C


def radio_d(d, C):
    return max(min(d[p][c] for c in C) for p in range(len(d)))


if __name__ == "__main__":
    rng = random.Random(4)
    razones = []
    corresp_mal = 0
    for _ in range(400):
        n = rng.randint(4, 12)
        p = rng.choice([0.15, 0.25, 0.4])
        E = [(u, v) for u, v in itertools.combinations(range(n), 2) if rng.random() < p]
        N = vecindades(n, E)
        elegidos, precio = set_cover_goloso(set(range(n)), N, [1] * n)
        # correspondencia: los conjuntos elegidos son las vecindades de un dominante del mismo costo
        corresp_mal += not es_dominante(elegidos, N, n)
        g, _ = dominante_optimo(n, N)
        razones.append((n, len(elegidos), g, max(len(x) for x in N)))
    print("(a) 400 grafos (n de 4 a 12): los vértices elegidos por el goloso no son dominantes en %d" % corresp_mal)
    print("    razón goloso/óptimo: máxima %.3f, media %.3f; veces > 1: %d" % (
        max(a / g for _, a, g, _ in razones), sum(a / g for _, a, g, _ in razones) / len(razones),
        sum(a > g for _, a, g, _ in razones)))
    print("    cota H_n violada en %d; cota H_(Delta+1) violada en %d" % (
        sum(a > H(n) * g for n, a, g, _ in razones), sum(a > H(dm) * g for _, a, g, dm in razones)))
    # correspondencia en los dos sentidos en un ejemplo
    n, E = 6, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5)]
    N = vecindades(n, E)
    print("    camino de 6 vértices: N[v] = %s; dominante óptimo %s" % ([sorted(x) for x in N],
                                                                    dominante_optimo(n, N)))

    # (b)
    casos = radio2 = 0
    ejemplo = None
    for _ in range(400):
        n = rng.randint(5, 11)
        E = [(u, v) for u, v in itertools.combinations(range(n), 2) if rng.random() < 0.3]
        N = vecindades(n, E)
        g, D = dominante_optimo(n, N)
        if g == n:
            continue
        d = [[0 if u == v else (1 if v in N[u] else 2) for v in range(n)] for u in range(n)]
        C = mas_lejano_d(d, g)
        r = radio_d(d, C)
        casos += 1
        if r == 2:
            radio2 += 1
            if ejemplo is None:
                ejemplo = (n, E, g, D, C)
    print("(b) %d grafos, con k = gamma(G): el óptimo de k-center es 1; el más lejano devolvió radio 2 en %d "
          "(sus k centros no dominan)" % (casos, radio2))
    print("    ejemplo: n = %d, aristas %s; gamma = %d, dominante óptimo %s; el más lejano elige %s, radio 2" % ejemplo)
    # con radio 2 el algoritmo cumple la garantía 2·OPT y aun así no da un dominante de tamaño c·gamma
    print("    cualquier conjunto de k >= 1 centros tiene radio <= 2 en esta métrica: la garantía 2 OPT = 2 se "
          "cumple sin hacer nada")

    fig, ax = plt.subplots(figsize=(6.6, 4.2))
    ns = sorted({n for n, _, _, _ in razones})
    peor = [max(a / g for m, a, g, _ in razones if m == n) for n in ns]
    media = [sum(a / g for m, a, g, _ in razones if m == n) / sum(1 for m, *_ in razones if m == n) for n in ns]
    ax.plot(ns, peor, "o-", color=AZUL, label="peor razón del goloso")
    ax.plot(ns, media, "s--", color=AZUL, alpha=0.6, label="razón media")
    ax.plot(ns, [float(H(n)) for n in ns], color=GRIS, label="H_n (teorema 9 del cap. 21)")
    ax.set_xlabel("n")
    ax.set_ylabel("vértices del goloso / γ(G)")
    ax.set_title("Dominante por set cover goloso: razón medida contra H_n", fontsize=10)
    ax.legend(fontsize=9)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_goloso_dominante.png"), dpi=130)
    plt.close(fig)
    guardar_salida()
