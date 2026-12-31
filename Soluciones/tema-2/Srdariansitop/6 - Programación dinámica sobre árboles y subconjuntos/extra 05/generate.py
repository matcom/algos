"""Ejercicio 5 (tema 2, clase 6): suma de distancias desde cada vértice, en O(n).

Sube por cada arista (tam(c), abajo(c)); baja (n − tam(c), arriba(c)). Se compara con
un BFS desde cada vértice y se miden las dos versiones.
"""
import builtins
import gc
import math
import os
import random
import time
from collections import deque

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker

_SALIDA = []


def print(*a, **k):                      # imprime y guarda en salida.txt
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: azul = lo que sube, ocre = lo que baja (como en la figura de §7),
# naranja = BFS desde cada vértice, gris = resto.
AZUL, OCRE, NARANJA, GRIS = "#2f6fdd", "#b8860b", "#e08a1e", "#9aa5b1"


# --- código del capítulo -----------------------------------------------------------
def hijos_de(padre):
    hijos = [[] for _ in padre]
    for v in range(1, len(padre)):
        hijos[padre[v]].append(v)
    return hijos


def segundos(f, *args, veces=1):
    mejor = math.inf
    gc.disable()
    for _ in range(veces):
        inicio = time.perf_counter()
        f(*args)
        mejor = min(mejor, time.perf_counter() - inicio)
    gc.enable()
    return mejor


# --- suma de distancias -------------------------------------------------------------
def suma_distancias(padre):
    n = len(padre)
    hijos = hijos_de(padre)
    tam, abajo = [1] * n, [0] * n
    for v in reversed(range(n)):                  # sube: (tam, abajo)
        for c in hijos[v]:
            tam[v] += tam[c]
            abajo[v] += abajo[c] + tam[c]
    total, arriba = [0] * n, [0] * n
    total[0] = abajo[0]
    for v in range(n):                            # baja: (n - tam(c), arriba(c))
        for c in hijos[v]:
            arriba[c] = total[v] - (abajo[c] + tam[c])
            total[c] = abajo[c] + arriba[c] + (n - tam[c])
            assert total[c] == total[v] + n - 2 * tam[c]
    return total, tam, abajo, arriba


def bfs_desde_cada_uno(padre):
    n = len(padre)
    vec = [[] for _ in range(n)]
    for v in range(1, n):
        vec[v].append(padre[v])
        vec[padre[v]].append(v)
    res = []
    for r in range(n):
        dist = [-1] * n
        dist[r] = 0
        cola = deque([r])
        while cola:
            u = cola.popleft()
            for x in vec[u]:
                if dist[x] < 0:
                    dist[x] = dist[u] + 1
                    cola.append(x)
        res.append(sum(dist))
    return res


def comprobar(semilla=5):
    rng = random.Random(semilla)
    for _ in range(300):
        n = rng.randint(1, 60)
        padre = [-1] + [rng.randrange(i) for i in range(1, n)]
        assert suma_distancias(padre)[0] == bfs_desde_cada_uno(padre)
    camino = [-1] + list(range(9))
    estrella = [-1] + [0] * 9
    return 300, suma_distancias(camino)[0], suma_distancias(estrella)[0]


def medir(semilla=6):
    rng = random.Random(semilla)
    filas = []
    for n in [500, 1000, 2000, 4000]:
        padre = [-1] + [rng.randrange(i) for i in range(1, n)]
        filas.append((n, segundos(bfs_desde_cada_uno, padre, veces=1),
                      segundos(suma_distancias, padre, veces=5)))
    return filas


# --- figuras -------------------------------------------------------------------------
PADRE = [-1, 0, 0, 1, 1, 3, 4, 5, 7]     # el árbol del ejercicio 1


def posiciones(padre):
    hijos = hijos_de(padre)
    pos, sig = {}, [0]

    def ubicar(v, prof):
        if not hijos[v]:
            pos[v] = (1.7 * sig[0], -prof)
            sig[0] += 1
        else:
            for c in hijos[v]:
                ubicar(c, prof + 1)
            xs = [pos[c][0] for c in hijos[v]]
            pos[v] = (sum(xs) / len(xs), -prof)
    ubicar(0, 0)
    return pos


def fig1(total, tam, abajo):
    pos = posiciones(PADRE)
    fig, ax = plt.subplots(figsize=(6.5, 6.5))
    for v in range(1, len(PADRE)):
        (x1, y1), (x2, y2) = pos[v], pos[PADRE[v]]
        ax.plot([x1, x2], [y1, y2], color="#bbb", lw=1.5, zorder=1)
    for v, (x, y) in pos.items():
        ax.add_patch(plt.Circle((x, y), .26, color="#333", zorder=2))
        ax.text(x, y, str(v), ha="center", va="center", color="white", zorder=3)
        ax.text(x + .33, y + .1, f"suma {total[v]}", fontsize=8, va="center")
        ax.text(x + .33, y - .15, f"tam {tam[v]}, abajo {abajo[v]}", fontsize=7,
                va="center", color=AZUL)
    ax.set_xlim(-.6, 7.6)
    ax.set_ylim(-5.6, .6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Suma de distancias desde cada vértice (negro), y lo que sube\n"
                 "de cada subárbol (azul): tamaño y suma hacia abajo", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_sumas.png"), dpi=130)
    plt.close(fig)


def fig2(total, tam, abajo, arriba):
    v, c = 1, 3
    n = len(PADRE)
    fig, ax = plt.subplots(figsize=(8.5, 4))
    ax.axis("off")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 5)
    ax.add_patch(plt.Circle((5, 3.8), .35, color="#333"))
    ax.text(5, 3.8, f"v={v}", color="white", ha="center", va="center", fontsize=9)
    ax.add_patch(plt.Circle((5, 1.2), .35, color="#333"))
    ax.text(5, 1.2, f"c={c}", color="white", ha="center", va="center", fontsize=9)
    ax.plot([5, 5], [1.55, 3.45], color="#555", lw=2)
    ax.annotate("", xy=(4.6, 3.3), xytext=(4.6, 1.7),
                arrowprops=dict(arrowstyle="->", color=AZUL, lw=2.5))
    ax.text(4.4, 2.5, f"sube:\ntam(c) = {tam[c]}\nabajo(c) = {abajo[c]}", ha="right",
            va="center", color=AZUL)
    ax.annotate("", xy=(5.4, 1.7), xytext=(5.4, 3.3),
                arrowprops=dict(arrowstyle="->", color=OCRE, lw=2.5))
    ax.text(5.6, 2.5, f"baja:\nn − tam(c) = {n - tam[c]}\narriba(c) = {arriba[c]}",
            ha="left", va="center", color=OCRE)
    ax.text(5, .35, f"suma(c) = abajo(c) + arriba(c) + (n − tam(c)) = {abajo[c]} + "
            f"{arriba[c]} + {n - tam[c]} = {total[c]}", ha="center")
    ax.text(5, 4.6, f"arriba(c) = suma(v) − (abajo(c) + tam(c)) = {total[v]} − "
            f"({abajo[c]} + {tam[c]}) = {arriba[c]}", ha="center")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_sube_y_baja.png"), dpi=130)
    plt.close(fig)


def fig3(filas):
    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    ns = [n for n, _, _ in filas]
    ax.loglog(ns, [a for _, a, _ in filas], "o-", color=NARANJA, label="BFS desde cada uno")
    ax.loglog(ns, [b for _, _, b in filas], "s-", color=AZUL, label="re-enraizado")
    ax.set_xticks(ns)
    ax.set_xticklabels([str(n) for n in ns])
    ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    ax.set_xlabel("n")
    ax.set_ylabel("segundos (escala log)")
    ax.legend(fontsize=8)
    ax.set_title("Al duplicar n: ×4 el BFS desde cada uno, ×2 el re-enraizado", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_tiempos.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    total, tam, abajo, arriba = suma_distancias(PADRE)
    print("árbol del ejercicio 1 (padres", PADRE, ")")
    print("  tam:   ", tam)
    print("  abajo: ", abajo)
    print("  arriba:", arriba)
    print("  suma:  ", total)
    print("  BFS:   ", bfs_desde_cada_uno(PADRE))
    N, cam, est = comprobar()
    print("árboles al azar donde coincide con el BFS:", N, "de", N)
    print("camino de 10:", cam, " estrella de 10:", est)
    filas = medir()
    previo = None
    for n, a, b in filas:
        extra = "" if previo is None else f"   al duplicar: x{a/previo[0]:.1f} y x{b/previo[1]:.1f}"
        print(f"n = {n}: BFS desde cada uno {a:.3f} s, re-enraizado {b:.5f} s{extra}")
        previo = (a, b)
    fig1(total, tam, abajo); fig2(total, tam, abajo, arriba); fig3(filas)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
