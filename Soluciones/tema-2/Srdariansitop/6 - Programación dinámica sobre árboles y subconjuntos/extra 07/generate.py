"""Ejercicio 7 (tema 2, clase 6): tabla completa de Held-Karp para 4 ciudades.

Calcula g(S, j) con el predecesor que realiza cada mínimo, reconstruye la gira y la
compara con las seis giras posibles. Usa `held_karp` y `gira_fuerza_bruta` del capítulo
para confirmar.
"""
import builtins
import itertools
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

_SALIDA = []


def print(*a, **k):                      # imprime y guarda en salida.txt
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: verde = gira óptima / predecesor elegido, gris = resto, naranja = otras giras.
VERDE, GRIS, NARANJA, AZUL = "#2e9e5b", "#9aa5b1", "#e08a1e", "#2f6fdd"

D = [[0, 3, 9, 5],
     [4, 0, 2, 8],
     [7, 6, 0, 3],
     [2, 9, 4, 0]]


# --- código del capítulo -----------------------------------------------------------
def gira_fuerza_bruta(d):
    n = len(d)
    return min(sum(d[a][b] for a, b in zip((0,) + orden, orden + (0,)))
               for orden in itertools.permutations(range(1, n)))


def held_karp(d):
    n, INF = len(d), math.inf
    todas = (1 << (n - 1)) - 1
    g = [[INF] * n for _ in range(todas + 1)]
    estados = transiciones = 0
    for j in range(1, n):
        g[1 << (j - 1)][j] = d[0][j]
    for S in range(1, todas + 1):
        for j in range(1, n):
            bit = 1 << (j - 1)
            if not S & bit:
                continue
            estados += 1
            resto = S ^ bit
            if resto == 0:
                continue
            mejor = INF
            for i in range(1, n):
                if resto >> (i - 1) & 1:
                    transiciones += 1
                    mejor = min(mejor, g[resto][i] + d[i][j])
            g[S][j] = mejor
    costo = min(g[todas][j] + d[j][0] for j in range(1, n))
    return costo, estados, transiciones


# --- tabla con predecesores, en notación de conjuntos ---------------------------------
def tabla(d):
    n = len(d)
    ciudades = list(range(1, n))
    g, pred, candidatos = {}, {}, {}
    for k in range(1, n):
        for S in itertools.combinations(ciudades, k):
            S = frozenset(S)
            for j in sorted(S):
                if k == 1:
                    g[(S, j)], pred[(S, j)] = d[0][j], 0
                    candidatos[(S, j)] = [(0, d[0][j])]
                    continue
                R = S - {j}
                cands = [(i, g[(R, i)] + d[i][j]) for i in sorted(R)]
                candidatos[(S, j)] = cands
                i_mejor, val = min(cands, key=lambda t: t[1])
                g[(S, j)], pred[(S, j)] = val, i_mejor
    todas = frozenset(ciudades)
    cierres = [(j, g[(todas, j)] + d[j][0]) for j in ciudades]
    j_fin, costo = min(cierres, key=lambda t: t[1])
    gira, S, j = [0], todas, j_fin
    camino = []
    while j != 0:
        camino.append(j)
        S, j = S - {j}, pred[(S, j)]
    gira += list(reversed(camino)) + [0]
    return g, pred, candidatos, cierres, costo, gira


def nombre(S):
    return "{" + ", ".join(str(x) for x in sorted(S)) + "}"


def costo_gira(d, g):
    return sum(d[a][b] for a, b in zip(g, g[1:]))


# --- figuras -------------------------------------------------------------------------
POS = {0: (0, 1), 1: (1.6, 2), 2: (3.2, 1), 3: (1.6, 0)}


def dibujar_gira(ax, gira, color, titulo):
    for v, (x, y) in POS.items():
        ax.add_patch(plt.Circle((x, y), .22, color="#333", zorder=3))
        ax.text(x, y, str(v), color="white", ha="center", va="center", zorder=4)
    for a, b in zip(gira, gira[1:]):
        ax.annotate("", xy=POS[b], xytext=POS[a],
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=2.2, shrinkA=13,
                                    shrinkB=13, connectionstyle="arc3,rad=.12"))
        mx = .7 * POS[a][0] + .3 * POS[b][0]       # cerca de la salida: no se pisan
        my = .7 * POS[a][1] + .3 * POS[b][1]
        ax.text(mx, my, str(D[a][b]), fontsize=8, ha="center", va="center",
                bbox=dict(fc="white", ec="none", pad=.5))
    ax.set_xlim(-.4, 3.6)
    ax.set_ylim(-.4, 2.4)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(titulo, fontsize=9)


def fig1(g, pred, candidatos):
    filas = []
    for (S, j), v in sorted(g.items(), key=lambda t: (len(t[0][0]), sorted(t[0][0]), t[0][1])):
        cands = "  ".join(f"{i}: {c}" for i, c in candidatos[(S, j)])
        filas.append([nombre(S), str(j), cands, str(v), str(pred[(S, j)])])
    fig, ax = plt.subplots(figsize=(9, 5.4))
    ax.axis("off")
    t = ax.table(cellText=filas, colLabels=["S", "j", "candidatos  i: g(S−j, i) + d(i, j)",
                                            "g(S, j)", "pred"],
                 loc="center", colWidths=[.14, .07, .5, .12, .1])
    t.auto_set_font_size(False)
    t.set_fontsize(9)
    t.scale(1, 1.35)
    ax.set_title("Tabla de Held-Karp: 12 estados", fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_tabla.png"), dpi=130)
    plt.close(fig)


def fig2(gira, costo):
    fig, ax = plt.subplots(figsize=(4.5, 3.4))
    dibujar_gira(ax, gira, VERDE, f"gira óptima {' → '.join(map(str, gira))}, costo {costo}")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_gira_optima.png"), dpi=130)
    plt.close(fig)


def fig3(giras, costo):
    fig, axs = plt.subplots(2, 3, figsize=(11, 5.6))
    for ax, (g, c) in zip(axs.flat, giras):
        dibujar_gira(ax, g, VERDE if c == costo else NARANJA,
                     f"{' → '.join(map(str, g))}: {c}")
    fig.suptitle("Las seis giras que salen de 0", fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_seis_giras.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    g, pred, candidatos, cierres, costo, gira = tabla(D)
    for (S, j), v in sorted(g.items(), key=lambda t: (len(t[0][0]), sorted(t[0][0]), t[0][1])):
        cands = ", ".join(f"i={i}: {c}" for i, c in candidatos[(S, j)])
        print(f"g({nombre(S)}, {j}) = {v}   pred {pred[(S, j)]}   [{cands}]")
    print("cierres g({1,2,3}, j) + d(j, 0):", cierres)
    print("costo:", costo, " gira:", gira)
    giras = []
    for orden in itertools.permutations([1, 2, 3]):
        gg = [0] + list(orden) + [0]
        giras.append((gg, costo_gira(D, gg)))
        print("  gira", gg, "costo", costo_gira(D, gg))
    hk = held_karp(D)
    print("held_karp del capítulo:", hk, " fuerza bruta:", gira_fuerza_bruta(D))
    fig1(g, pred, candidatos); fig2(gira, costo); fig3(giras, costo)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
