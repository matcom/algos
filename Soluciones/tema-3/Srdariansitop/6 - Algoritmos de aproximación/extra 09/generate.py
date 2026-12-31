"""Ejercicio 9 (tema 3, clase 6): k-center sin desigualdad triangular.

- Versiones con matriz de distancias de mas_lejano, radio y radio_optimo (las del capítulo usan math.dist).
- Comprobación de la parte que sigue valiendo: los k centros y el punto que realiza el radio están a distancia
  >= r dos a dos (sin usar la desigualdad triangular), en matrices simétricas al azar.
- Reducción desde conjunto dominante con d = 1 en aristas y d = D en no aristas, D > alpha:
  OPT = 1 si hay dominante de tamaño <= k, OPT = D si no. Se comprueba por fuerza bruta en grafos al azar.
- El más lejano sobre esas entradas: razón D (sin cota), p. ej. en el camino a - b - c con k = 1.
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
# Paleta: rojo = centro del más lejano, verde = centro óptimo, gris = aristas de distancia 1, naranja = distancia D.
ROJO, VERDE, GRIS, NARANJA, AZUL = "#d64545", "#2e9e5b", "#9aa5b1", "#e08a1e", "#2f6fdd"


def mas_lejano(d, k):
    n = len(d)
    C = [0]
    while len(C) < k:
        C.append(max(range(n), key=lambda j: min(d[j][c] for c in C)))
    return C


def radio(d, C):
    return max(min(d[p][c] for c in C) for p in range(len(d)))


def radio_optimo(d, k):
    return min(radio(d, S) for S in itertools.combinations(range(len(d)), k))


def hay_dominante(n, A, k):
    vec = [{v} for v in range(n)]
    for u, v in A:
        vec[u].add(v)
        vec[v].add(u)
    return any(set().union(*(vec[v] for v in S)) == set(range(n)) for S in itertools.combinations(range(n), k))


def matriz(n, A, D):
    E = set(A) | {(v, u) for u, v in A}
    return [[0 if u == v else (1 if (u, v) in E else D) for v in range(n)] for u in range(n)]


def parte_que_vale():
    rng = random.Random(9)
    viola = casos = 0
    for _ in range(1000):
        n = rng.randint(3, 9)
        k = rng.randint(1, n - 1)
        d = [[0] * n for _ in range(n)]
        for u in range(n):
            for v in range(u + 1, n):
                d[u][v] = d[v][u] = rng.randint(1, 100)
        C = mas_lejano(d, k)
        r = radio(d, C)
        q = max(range(n), key=lambda j: min(d[j][c] for c in C))
        puntos = C + [q]
        assert all(d[a][b] >= r for a, b in itertools.combinations(puntos, 2))
        o = radio_optimo(d, k)
        viola += r > 2 * o
        tri = any(d[a][c] > d[a][b] + d[b][c] for a, b, c in itertools.permutations(range(n), 3))
        casos += tri
    print("1000 matrices simétricas al azar (pesos 1..100): k + 1 puntos a distancia >= r dos a dos en todas;")
    print("  %d sin desigualdad triangular; el más lejano pasa de 2 OPT en %d" % (casos, viola))


def reduccion():
    rng = random.Random(21)
    print("Reducción desde conjunto dominante (d = 1 en aristas, D en no aristas):")
    for D in (3, 10, 100):
        si = no = malos = 0
        peor = Fraction(1)
        for _ in range(300):
            n = rng.randint(3, 8)
            A = [(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < 0.35]
            k = rng.randint(1, n - 1)
            d = matriz(n, A, D)
            o = radio_optimo(d, k)
            dom = hay_dominante(n, A, k)
            malos += o != (1 if dom else D)
            si += dom
            no += not dom
            if dom:
                peor = max(peor, Fraction(radio(d, mas_lejano(d, k)), o))
        print("  D = %3d: %d con dominante (OPT = 1), %d sin (OPT = D); fallos de 'OPT in {1, D}': %d; "
              "peor razón del más lejano en las 'sí': %s" % (D, si, no, malos, peor))


def camino():
    for D in (3, 10, 100):
        d = matriz(3, [(0, 1), (1, 2)], D)
        C = mas_lejano(d, 1)
        print("Camino a - b - c, k = 1, D = %d: el más lejano elige %s con radio %d; óptimo %d (centro b); razón %d" % (
            D, ["abc"[c] for c in C], radio(d, C), radio_optimo(d, 1), radio(d, C) // radio_optimo(d, 1)))


def fig1():
    pos = {0: (0, 0), 1: (1, 0.6), 2: (2, 0)}
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.2))
    for ax, centro, col, tit in [(axs[0], 0, ROJO, "más lejano (empieza en a): radio D"),
                                 (axs[1], 1, VERDE, "óptimo (centro b): radio 1")]:
        ax.plot(*zip(pos[0], pos[1]), color=GRIS, lw=2)
        ax.plot(*zip(pos[1], pos[2]), color=GRIS, lw=2)
        ax.plot(*zip(pos[0], pos[2]), color=NARANJA, lw=2, ls="--")
        ax.text(0.5, 0.38, "1", color="#555")
        ax.text(1.45, 0.38, "1", color="#555")
        ax.text(1, -0.15, "D (sin desigualdad triangular: D > 1 + 1)", color=NARANJA, ha="center", fontsize=9)
        for v, p in pos.items():
            ax.scatter(*p, s=650, fc="white", ec=col if v == centro else GRIS, lw=3 if v == centro else 1, zorder=3,
                       marker="s" if v == centro else "o")
            ax.text(*p, "abc"[v], ha="center", va="center", zorder=4)
        ax.set_xlim(-0.4, 2.4)
        ax.set_ylim(-0.35, 0.95)
        ax.axis("off")
        ax.set_title(tit, fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_camino.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    parte_que_vale()
    reduccion()
    camino()
    fig1()
    guardar_salida()
