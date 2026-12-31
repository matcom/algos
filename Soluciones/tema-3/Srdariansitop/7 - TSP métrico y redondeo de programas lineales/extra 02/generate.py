"""Ejercicio 2 (tema 3, clase 7): los atajos no alargan (con métrica) y sí alargan sin ella.

- atajos(W): primeras apariciones, como en el capítulo.
- Paseos cerrados al azar que pasan por todas las ciudades, sobre puntos del plano: costo(R) <= costo(W) siempre;
  además se comprueba tramo por tramo la desigualdad d(r_j, r_{j+1}) <= costo del tramo de W entre ellos, y que
  los tramos parten W.
- Matrices simétricas al azar sin desigualdad triangular: cuántas veces los atajos alargan.
- Ejemplo de cuatro ciudades: estrella con centro a (distancias 1) y distancias 10 entre las hojas.
"""
import builtins
import math
import os
import random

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
# Paleta: verde = paseo W, rojo = recorrido R (atajos), gris = ciudades.
VERDE, ROJO, AZUL = "#2e9e5b", "#d64545", "#2f6fdd"


def atajos(circuito):
    visto, gira = set(), []
    for v in circuito:
        if v not in visto:
            visto.add(v)
            gira.append(v)
    return gira


def costo_paseo(d, W):
    return sum(d[a][b] for a, b in zip(W, W[1:]))


def costo(d, gira):
    return sum(d[a][b] for a, b in zip(gira, gira[1:] + gira[:1]))


def paseo_al_azar(rng, n):
    """Paseo cerrado que pasa por todas: un orden al azar con repeticiones intercaladas, que vuelve al inicio."""
    orden = list(range(n))
    rng.shuffle(orden)
    W = [orden[0]]
    for v in orden[1:]:
        for _ in range(rng.randint(0, 2)):
            W.append(rng.randrange(n))
        W.append(v)
    for _ in range(rng.randint(0, 3)):
        W.append(rng.randrange(n))
    W.append(W[0])
    return W


def tramos(W):
    """Índices de primeras apariciones i_1 < ... < i_n, y m: los tramos son [i_j, i_{j+1}] y [i_n, m]."""
    vistos, idx = set(), []
    for t, v in enumerate(W):
        if v not in vistos:
            vistos.add(v)
            idx.append(t)
    return idx + [len(W) - 1]


def metrico():
    rng = random.Random(2)
    fallos_total = fallos_tramo = 0
    casos = aplic = 0
    for _ in range(3000):
        n = rng.randint(2, 9)
        P = [(rng.random(), rng.random()) for _ in range(n)]
        d = [[math.dist(p, q) for q in P] for p in P]
        W = paseo_al_azar(rng, n)
        R = atajos(W)
        assert sorted(R) == list(range(n))
        fallos_total += costo(d, R) > costo_paseo(d, W) + 1e-12
        idx = tramos(W)
        cubre = []
        for a, b in zip(idx, idx[1:]):
            seg = W[a:b + 1]
            fallos_tramo += d[seg[0]][seg[-1]] > costo_paseo(d, seg) + 1e-12
            cubre += list(range(a, b))
            aplic += max(0, len(seg) - 2)
        assert cubre == list(range(len(W) - 1))
        casos += 1
    print("%d paseos cerrados al azar sobre puntos del plano: costo(R) > costo(W) en %d; algún tramo más caro que "
          "su atajo en %d; los tramos parten W en todos" % (casos, fallos_total, fallos_tramo))
    print("  usos de la desigualdad triangular en total: %d (uno por ciudad saltada, m - n por paseo)" % aplic)


def no_metrico():
    rng = random.Random(3)
    alarga = sin_tri = 0
    for _ in range(3000):
        n = rng.randint(3, 8)
        d = [[0] * n for _ in range(n)]
        for u in range(n):
            for v in range(u + 1, n):
                d[u][v] = d[v][u] = rng.randint(1, 20)
        W = paseo_al_azar(rng, n)
        alarga += costo(d, atajos(W)) > costo_paseo(d, W)
    print("3000 paseos sobre matrices simétricas al azar (pesos 1..20, sin exigir la desigualdad triangular): "
          "los atajos alargan en %d" % alarga)


def ejemplo():
    nom = "abcd"
    d = [[0, 1, 1, 1], [1, 0, 10, 10], [1, 10, 0, 10], [1, 10, 10, 0]]
    W = [0, 1, 0, 2, 0, 3, 0]
    R = atajos(W)
    tri = [(nom[x], nom[y], nom[z]) for x in range(4) for y in range(4) for z in range(4)
           if len({x, y, z}) == 3 and d[x][z] > d[x][y] + d[y][z]]
    print("Ejemplo: d(a, ·) = 1, d entre b, c, d = 10. W = %s cuesta %d; R = %s cuesta %d" % (
        "".join(nom[v] for v in W), costo_paseo(d, W), "".join(nom[v] for v in R), costo(d, R)))
    print("  ternas (x, y, z) con d(x,z) > d(x,y) + d(y,z): %s" % tri[:4], "...", len(tri), "en total")
    print("  todo recorrido de las 4 ciudades cuesta 22 (usa dos tramos entre hojas): %s" % sorted({
        costo(d, [0] + list(p)) for p in __import__("itertools").permutations([1, 2, 3])}))
    return d


def fig1():
    pos = {0: (0, 0), 1: (0, 2), 2: (-1.8, -1.1), 3: (1.8, -1.1)}
    nom = "abcd"
    fig, axs = plt.subplots(1, 2, figsize=(9, 4.8))
    for ax in axs:
        for v, p in pos.items():
            ax.scatter(*p, s=500, color=AZUL, zorder=3)
            ax.text(*p, nom[v], color="white", ha="center", va="center", weight="bold", zorder=4)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_xlim(-2.6, 2.6)
        ax.set_ylim(-1.8, 2.6)
    for v in (1, 2, 3):
        axs[0].annotate("", xy=pos[v], xytext=pos[0], arrowprops=dict(arrowstyle="<|-|>", color=VERDE, lw=2,
                                                                      shrinkA=14, shrinkB=14))
        mx, my = (pos[0][0] + pos[v][0]) / 2, (pos[0][1] + pos[v][1]) / 2
        axs[0].text(mx + 0.12, my + 0.05, "1", color=VERDE)
    axs[0].set_title("W = a b a c a d a: cada tramo cuesta 1\ncosto(W) = 6", fontsize=10)
    R = [0, 1, 2, 3]
    for a, b in zip(R, R[1:] + R[:1]):
        hoja = a != 0 and b != 0
        axs[1].annotate("", xy=pos[b], xytext=pos[a], arrowprops=dict(arrowstyle="-|>", color=ROJO if hoja else VERDE,
                                                                      lw=2.2, shrinkA=14, shrinkB=14))
        mx, my = (pos[a][0] + pos[b][0]) / 2, (pos[a][1] + pos[b][1]) / 2
        axs[1].text(mx + 0.12, my + 0.05, "10" if hoja else "1", color=ROJO if hoja else VERDE)
    axs[1].set_title("R = a b c d: los atajos b→c y c→d cuestan 10\ncada uno, contra b→a→c de 2; costo(R) = 22",
                     fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    fig.savefig(os.path.join(OUT, "fig1_atajos_sin_metrica.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    metrico()
    no_metrico()
    ejemplo()
    fig1()
    guardar_salida()
