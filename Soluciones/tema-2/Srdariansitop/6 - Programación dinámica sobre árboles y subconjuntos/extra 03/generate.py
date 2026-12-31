"""Ejercicio 3 (tema 2, clase 6): sin pesos, la regla de las hojas es óptima en bosques.

Comprueba, para TODAS las elecciones de hojas, que la regla obtiene el tamaño máximo en
todos los árboles de hasta 7 vértices y en bosques al azar; e ilustra el intercambio.
"""
import builtins
import itertools
import os
import random
from functools import lru_cache

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

_SALIDA = []


def print(*a, **k):                      # imprime y guarda en salida.txt
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: verde = en S, naranja = la hoja l, morado = su vecino u, gris = resto,
# rojo = borrado.
VERDE, NARANJA, MORADO, GRIS, ROJO = "#2e9e5b", "#e08a1e", "#8e44ad", "#9aa5b1", "#d64545"


def alfa(n, aristas):
    """Tamaño del mayor independiente, por fuerza bruta."""
    mejor = 0
    for m in range(1 << n):
        if any(m >> u & 1 and m >> v & 1 for u, v in aristas):
            continue
        mejor = max(mejor, bin(m).count("1"))
    return mejor


def resultados_regla(n, aristas):
    vecinos = [set() for _ in range(n)]
    for u, v in aristas:
        vecinos[u].add(v)
        vecinos[v].add(u)

    @lru_cache(maxsize=None)
    def rec(vivos):
        if not vivos:
            return frozenset([0])
        res = set()
        for h in vivos:
            nb = vecinos[h] & vivos
            if len(nb) <= 1:
                res |= {1 + x for x in rec(vivos - {h} - nb)}
        return frozenset(res)
    return rec(frozenset(range(n)))


def exhaustivo(nmax=7):
    total = 0
    for n in range(1, nmax + 1):
        for elec in itertools.product(*[range(i) for i in range(1, n)]):
            aristas = [(i + 1, p) for i, p in enumerate(elec)]
            assert resultados_regla(n, aristas) == {alfa(n, aristas)}
            total += 1
    return total


def bosques(N=500, semilla=3):
    rng = random.Random(semilla)
    for _ in range(N):
        n = rng.randint(1, 12)
        aristas = [(i, rng.randrange(i)) for i in range(1, n) if rng.random() < .75]
        assert resultados_regla(n, aristas) == {alfa(n, aristas)}
    return N


def intercambio_comprobado(N=500, semilla=4):
    """Para cada óptimo S y hoja l: S, S + l o S - u + l es un óptimo que contiene a l."""
    rng = random.Random(semilla)
    casos = 0
    for _ in range(N):
        n = rng.randint(2, 10)
        aristas = [(i, rng.randrange(i)) for i in range(1, n)]
        a = alfa(n, aristas)
        vec = [set() for _ in range(n)]
        for u, v in aristas:
            vec[u].add(v)
            vec[v].add(u)
        optimos = [m for m in range(1 << n) if bin(m).count("1") == a and
                   not any(m >> u & 1 and m >> v & 1 for u, v in aristas)]
        for l in (x for x in range(n) if len(vec[x]) <= 1):
            for S in optimos:
                if S >> l & 1:
                    T = S
                else:
                    (u,) = vec[l]
                    assert S >> u & 1                 # si u no estuviera, S + l sería mayor
                    T = (S & ~(1 << u)) | (1 << l)
                assert T in optimos and T >> l & 1
                casos += 1
    return casos


# --- figuras -------------------------------------------------------------------------
EJ = [(1, 0), (2, 0), (3, 1), (4, 1), (5, 2), (6, 5), (7, 5)]
POS = {0: (3, 0), 1: (1.5, -1), 2: (4.5, -1), 3: (.8, -2), 4: (2.2, -2), 5: (4.5, -2),
       6: (3.8, -3), 7: (5.2, -3)}


def dibujar(ax, colores, titulo, borrados=(), etiquetas=None):
    for u, v in EJ:
        if u in borrados or v in borrados:
            continue
        (x1, y1), (x2, y2) = POS[u], POS[v]
        ax.plot([x1, x2], [y1, y2], color="#bbb", lw=2, zorder=1)
    for v, (x, y) in POS.items():
        if v in borrados:
            ax.add_patch(plt.Circle((x, y), .25, fc="white", ec="#ddd", zorder=2))
            continue
        ax.add_patch(plt.Circle((x, y), .25, color=colores.get(v, GRIS), zorder=2))
        ax.text(x, y, str(v), color="white", ha="center", va="center", zorder=3)
    ax.set_xlim(0, 6)
    ax.set_ylim(-3.5, .5)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(titulo, fontsize=9)


def dibujar_camino(ax, colores, titulo):
    xs = [0, 1.3, 2.6, 3.9]
    ax.plot([0, 3.9], [0, 0], color="#bbb", lw=2, zorder=1)
    for v, x in enumerate(xs):
        ax.add_patch(plt.Circle((x, 0), .3, color=colores.get(v, GRIS), zorder=2))
        ax.text(x, 0, str(v), color="white", ha="center", va="center", zorder=3)
    ax.text(0, -.6, "l", ha="center", color=NARANJA)
    ax.text(1.3, -.6, "u", ha="center", color=MORADO)
    ax.set_xlim(-.5, 4.4)
    ax.set_ylim(-.9, .6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(titulo, fontsize=9)


def fig1():
    camino = [(0, 1), (1, 2), (2, 3)]
    a = alfa(4, camino)
    fig, axs = plt.subplots(1, 3, figsize=(12, 2.4))
    dibujar_camino(axs[0], {0: VERDE, 2: VERDE}, f"caso 1: S = {{0, 2}} ya contiene a l")
    dibujar_camino(axs[1], {1: MORADO, 3: VERDE},
                   "caso 2: S = {1, 3} tiene a u = 1 y no a l = 0")
    dibujar_camino(axs[2], {0: NARANJA, 3: VERDE},
                   "S − {1} + {0} = {0, 3}: independiente,\ndel mismo tamaño y con l")
    fig.suptitle(f"El intercambio en el camino 0–1–2–3 (máximo = {a}); la hoja l = 0 "
                 "solo tiene al vecino u = 1", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_intercambio.png"), dpi=130)
    plt.close(fig)


def fig2():
    pasos = [(3, 1), (4, None), (6, 5), (7, None), (0, 2)]
    fig, axs = plt.subplots(1, len(pasos) + 1, figsize=(15, 3))
    tomadas, borrados = [], set()
    dibujar(axs[0], {}, "el árbol")
    for ax, (l, u) in zip(axs[1:], pasos):
        tomadas.append(l)
        col = {x: VERDE for x in tomadas} | {l: NARANJA}
        if u is not None:
            col[u] = ROJO
        dibujar(ax, col, f"toma la hoja {l}" + (f", borra {u}" if u is not None else
                                                 " (aislada)"), borrados=borrados)
        borrados |= {l} | ({u} if u is not None else set())
    fig.suptitle(f"Una ejecución: toma {tomadas}, {len(tomadas)} vértices; el máximo por "
                 f"fuerza bruta es {alfa(8, EJ)}", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_una_ejecucion.png"), dpi=130)
    plt.close(fig)
    return tomadas


def fig3(filas):
    fig, ax = plt.subplots(figsize=(8, 2.6))
    ax.axis("off")
    t = ax.table(cellText=filas, colLabels=["comprobación (con assert)", "casos"],
                 loc="center", colWidths=[.8, .15])
    t.auto_set_font_size(False)
    t.set_fontsize(9)
    t.scale(1, 1.6)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_comprobaciones.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    ex = exhaustivo()
    print("árboles de hasta 7 vértices (vectores de padres): toda elección da el máximo en", ex)
    nb = bosques()
    print("bosques al azar de hasta 12 vértices: toda elección da el máximo en", nb)
    ci = intercambio_comprobado()
    print("pares (óptimo, hoja) donde el intercambio da un óptimo con la hoja:", ci)
    tom = fig2()
    print("ejecución del ejemplo:", tom, " α =", alfa(8, EJ))
    fig1()
    fig3([["todos los árboles de hasta 7 vértices, todas las elecciones de hojas", str(ex)],
          ["bosques al azar de hasta 12 vértices, todas las elecciones", str(nb)],
          ["el intercambio S → S − u + l da un óptimo con la hoja", str(ci)]])
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
