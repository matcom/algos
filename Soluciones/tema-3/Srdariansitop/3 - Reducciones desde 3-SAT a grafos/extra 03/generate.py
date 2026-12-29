"""Ejercicio 3 (tema 3, clase 3): 3-COLORACIÓN ≤p 4-COLORACIÓN, y k-COLORACIÓN NP-completo para k >= 3.

- Reducción: G -> G + u, con u un vértice nuevo unido a todos los de G (vértice universal).
- G es k-coloreable si y solo si G + u es (k+1)-coloreable.
- Comprobación: grafos al azar, número cromático por vuelta atrás, para k = 3, 4, 5 (agregando 1, 2, 3 vértices).
- Tamaño: de (n, m) a (n + 1, m + n); con k - 3 vértices universales, a (n + k - 3, ...).
"""
import builtins
import itertools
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
# Paleta de colores de vértice (4 colores) y gris para referencias.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"
COLORES = [AZUL, NARANJA, VERDE, ROJO]


def colorear(n, E, k):
    """Un k-coloreo (lista) o None, por vuelta atrás en orden de grado decreciente."""
    ady = [set() for _ in range(n)]
    for u, v in E:
        ady[u].add(v); ady[v].add(u)
    orden = sorted(range(n), key=lambda v: -len(ady[v]))
    col = [-1] * n

    def ir(i):
        if i == n:
            return True
        v = orden[i]
        usados = {col[w] for w in ady[v]}
        for c in range(k):
            if c not in usados:
                col[v] = c
                if ir(i + 1):
                    return True
        col[v] = -1
        return False
    return list(col) if ir(0) else None


def universal(n, E):
    return n + 1, E + [(n, v) for v in range(n)]


def cromatico(n, E):
    for k in range(0, n + 1):
        if colorear(n, E, k) is not None:
            return k


def al_azar(n, p, rng):
    return [(u, v) for u, v in itertools.combinations(range(n), 2) if rng.random() < p]


def fig1(n, E, col, col4):
    fig, axs = plt.subplots(1, 2, figsize=(10, 4.4))
    pos = {v: (math.cos(2 * math.pi * v / n), math.sin(2 * math.pi * v / n)) for v in range(n)}
    pos[n] = (0, 0)
    for ax, nn, EE, cc, tit in ((axs[0], n, E, col, "G, 3-coloreado"),
                                (axs[1], n + 1, E + [(n, v) for v in range(n)], col4, "G + u, 4-coloreado")):
        for u, v in EE:
            ax.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]],
                    color=GRIS if n in (u, v) else "black", lw=1 if n in (u, v) else 1.5, zorder=1,
                    ls="--" if n in (u, v) else "-")
        for v in range(nn):
            ax.scatter(*pos[v], s=420, color=COLORES[cc[v]], edgecolor="black", zorder=2)
            ax.text(*pos[v], "u" if v == n else str(v), ha="center", va="center", color="white", fontsize=9, zorder=3)
        ax.set_aspect("equal"); ax.axis("off"); ax.set_title(tit, fontsize=10)
    fig.suptitle("u es vecino de todos: su color no lo usa nadie más, y G queda con los otros 3", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_universal.png"), dpi=130)
    plt.close(fig)


def fig2(cuentas):
    fig, ax = plt.subplots(figsize=(7.6, 3.6))
    ks = list(cuentas)
    si = [cuentas[k][0] for k in ks]
    no = [cuentas[k][1] for k in ks]
    et = [f"{k}-COL → {k + 1}-COL" for k in ks]
    ax.bar(et, si, color=VERDE, label="G es k-coloreable")
    ax.bar(et, no, bottom=si, color=GRIS, label="G no lo es")
    for i, k in enumerate(ks):
        ax.text(i, si[i] + no[i] + 8, f"{cuentas[k][2]} fallos", ha="center", fontsize=8)
    ax.set_ylabel("grafos"); ax.set_ylim(0, max(a + b for a, b in zip(si, no)) * 1.2)
    ax.set_title("G k-coloreable contra G + u (k+1)-coloreable, en grafos al azar", fontsize=10)
    ax.legend(fontsize=8, loc="lower left", framealpha=1); ax.grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_comprobacion.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    rng = random.Random(3)
    cuentas = {}
    for k in (3, 4, 5):
        si = no = fallos = 0
        for _ in range(400):
            n = rng.randint(1, 9)
            E = al_azar(n, rng.choice([0.3, 0.5, 0.7, 0.9]), rng)
            a = colorear(n, E, k) is not None
            n2, E2 = universal(n, E)
            b = colorear(n2, E2, k + 1) is not None
            fallos += a != b
            si += a; no += not a
        cuentas[k] = (si, no, fallos)
        print(f"{k}-COL -> {k + 1}-COL: 400 grafos ({si} sí, {no} no); respuesta distinta en {fallos}")
    # número cromático: χ(G + u) = χ(G) + 1
    dif = 0
    for _ in range(300):
        n = rng.randint(1, 8)
        E = al_azar(n, rng.random(), rng)
        dif += cromatico(*universal(n, E)) != cromatico(n, E) + 1
    print(f"χ(G + u) = χ(G) + 1 falla en {dif} de 300 grafos al azar")
    # el apilamiento: 3-COL -> k-COL agregando k - 3 universales
    dif = 0
    for _ in range(150):
        n = rng.randint(1, 7)
        E = al_azar(n, rng.choice([0.4, 0.6, 0.8]), rng)
        a = colorear(n, E, 3) is not None
        nn, EE = n, E
        for k in range(4, 8):
            nn, EE = universal(nn, EE)
            dif += (colorear(nn, EE, k) is not None) != a
    print(f"3-COL -> k-COL con k - 3 universales (k = 4..7): respuesta distinta en {dif} de 600")
    # ejemplo: la rueda impar W5 = C5 + centro no es 3-coloreable; C5 sí
    n = 5
    C5 = [(i, (i + 1) % 5) for i in range(5)]
    print(f"C5: χ = {cromatico(n, C5)}; C5 + u (rueda de 6 vértices): χ = {cromatico(*universal(n, C5))}")
    E = [(0, 1), (1, 2), (2, 0), (2, 3), (3, 4), (4, 0), (1, 5), (5, 3)]
    n = 6
    col = colorear(n, E, 3)
    col4 = col + [3]
    n2, E2 = universal(n, E)
    print(f"ejemplo de la figura: {n} vértices, {len(E)} aristas; G + u: {n2} vértices, {len(E2)} aristas; "
          f"3-coloreo de G {col}; G + u es 4-coloreable: {colorear(n2, E2, 4) is not None}, "
          f"3-coloreable: {colorear(n2, E2, 3) is not None}")
    fig1(n, E, col, col4)
    fig2(cuentas)
    guardar_salida()
