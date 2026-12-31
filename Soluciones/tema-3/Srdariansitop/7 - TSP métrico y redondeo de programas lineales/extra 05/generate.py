"""Ejercicio 5 (tema 3, clase 7): el número de vértices de grado impar es par.

- Multigrafos al azar (con aristas repetidas y lazos, cada lazo suma 2 al grado): suma de grados = 2|E| y número de
  impares par, siempre.
- Christofides: tamaño de I en árboles mínimos de puntos al azar (n de 3 a 40); siempre par.
- Qué pasa si I fuera impar: emparejamiento_minimo del capítulo sobre 3 vértices no encuentra ningún emparejamiento
  perfecto (min de una lista vacía), y sin emparejar uno de ellos T + M tiene dos vértices impares: no hay circuito.
"""
import builtins
import math
import os
import random
from collections import Counter
from functools import lru_cache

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
# Paleta: azul = número de impares (siempre par), gris = valores impares (nunca aparecen).
AZUL, GRIS = "#2f6fdd", "#9aa5b1"


def prim(d):
    n = len(d)
    dentro, mejor, padre = [False] * n, [math.inf] * n, [None] * n
    mejor[0], arbol = 0, []
    for _ in range(n):
        u = min((v for v in range(n) if not dentro[v]), key=lambda v: mejor[v])
        dentro[u] = True
        if padre[u] is not None:
            arbol.append((padre[u], u))
        for v in range(n):
            if not dentro[v] and d[u][v] < mejor[v]:
                mejor[v], padre[v] = d[u][v], u
    return arbol


def emparejamiento_minimo(d, impares):
    @lru_cache(maxsize=None)
    def mejor(libres):
        if libres == 0:
            return 0.0, ()
        i = (libres & -libres).bit_length() - 1
        opciones = []
        for j in range(i + 1, len(impares)):
            if libres >> j & 1:
                c, M = mejor(libres & ~(1 << i) & ~(1 << j))
                opciones.append((c + d[impares[i]][impares[j]], M + ((impares[i], impares[j]),)))
        return min(opciones)
    return mejor((1 << len(impares)) - 1)[1]


def grados(n, aristas):
    g = [0] * n
    for u, v in aristas:
        g[u] += 1
        g[v] += 1          # un lazo (u, u) suma 2 a u
    return g


if __name__ == "__main__":
    rng = random.Random(5)
    malos = 0
    for _ in range(5000):
        n = rng.randint(1, 12)
        A = [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 30))]
        g = grados(n, A)
        impares = sum(x % 2 for x in g)
        malos += sum(g) != 2 * len(A) or impares % 2
    print("5000 multigrafos al azar (aristas repetidas y lazos): suma de grados != 2|E| o impares en número impar: %d" % malos)

    cuenta = Counter()
    for _ in range(3000):
        n = rng.randint(3, 40)
        P = [(rng.random(), rng.random()) for _ in range(n)]
        d = [[math.dist(p, q) for q in P] for p in P]
        g = grados(n, prim(d))
        cuenta[sum(x % 2 for x in g)] += 1
    print("3000 árboles mínimos de puntos al azar (n de 3 a 40): |I| tomó los valores", dict(sorted(cuenta.items())))
    assert all(k % 2 == 0 for k in cuenta)

    d = [[0, 1, 2], [1, 0, 1], [2, 1, 0]]
    try:
        emparejamiento_minimo(d, [0, 1, 2])
        print("I = 3 vértices: ¿emparejamiento?")
    except ValueError as e:
        print("emparejamiento_minimo con |I| = 3: ValueError (%s)" % e)
    T = [(0, 1), (0, 2), (0, 3)]
    M = [(1, 2)]
    g = grados(4, T + M)
    print("estrella con centro 0 y hojas 1, 2, 3 (I = {0, 1, 2, 3}); si 0 y 3 quedaran sin pareja (M = {12}), "
          "T + M tendría grados %s: %d vértices impares, sin circuito euleriano" % (g, sum(x % 2 for x in g)))

    fig, ax = plt.subplots(figsize=(8, 3.8))
    ks = list(range(0, max(cuenta) + 2))
    ax.bar(ks, [cuenta.get(k, 0) for k in ks], color=[AZUL if k % 2 == 0 else GRIS for k in ks])
    for k in ks:
        if k % 2:
            ax.text(k, 3, "0", ha="center", color="#666", fontsize=7)
    ax.set_xlabel("|I| = vértices de grado impar del árbol mínimo")
    ax.set_ylabel("árboles")
    ax.set_title("3000 árboles mínimos de puntos al azar: |I| es siempre par", fontsize=10)
    ax.set_xticks(ks)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_impares.png"), dpi=130)
    plt.close(fig)
    guardar_salida()
