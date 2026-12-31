"""Ejercicio 2 (tema 2, clase 6): la regla de las hojas con pesos.

Regla: mientras queden vértices, toma una hoja (grado <= 1 en lo que queda, así que un
vértice aislado también cuenta), agrégala y borra la hoja y su vecino. Se recorren
TODAS las elecciones posibles y se busca el árbol más pequeño (y con los pesos que
sean) donde ninguna elección da el óptimo.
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

# Paleta: naranja = lo que toma la regla, verde = óptimo, gris = resto,
# rojo = siempre falla, azul = alguna elección acierta.
NARANJA, VERDE, GRIS, ROJO, AZUL = "#e08a1e", "#2e9e5b", "#9aa5b1", "#d64545", "#2f6fdd"


# --- código del capítulo -----------------------------------------------------------
def fuerza_bruta(padre, w):
    n, mejor = len(padre), 0
    for m in range(1 << n):
        if any(m >> v & 1 and m >> padre[v] & 1 for v in range(1, n)):
            continue
        mejor = max(mejor, sum(w[v] for v in range(n) if m >> v & 1))
    return mejor


# --- la regla, con todas las elecciones ----------------------------------------------
def resultados_de_la_regla(padre, w):
    """Conjunto de pesos que puede obtener la regla, sobre todas las elecciones."""
    n = len(padre)
    vecinos = [set() for _ in range(n)]
    for v in range(1, n):
        vecinos[v].add(padre[v])
        vecinos[padre[v]].add(v)

    @lru_cache(maxsize=None)
    def rec(vivos):
        if not vivos:
            return frozenset([0])
        res = set()
        for h in vivos:
            nb = vecinos[h] & vivos
            if len(nb) <= 1:                        # es hoja (o aislado) en lo que queda
                resto = vivos - {h} - nb
                res |= {w[h] + x for x in rec(resto)}
        return frozenset(res)
    return rec(frozenset(range(n)))


def todos_los_arboles(n):
    """Todos los vectores de padres con padre[i] < i (cubren todas las formas)."""
    for elec in itertools.product(*[range(i) for i in range(1, n)]):
        yield [-1] + list(elec)


def buscar_minimo(nmax=5, wmax=4):
    resumen = {}
    for n in range(1, nmax + 1):
        siempre, alguna = 0, 0
        ejemplo = None
        for padre in todos_los_arboles(n):
            for w in itertools.product(range(1, wmax + 1), repeat=n):
                opt = fuerza_bruta(padre, list(w))
                res = resultados_de_la_regla(padre, list(w))
                if max(res) < opt:
                    siempre += 1
                    if ejemplo is None:
                        ejemplo = (padre, list(w), sorted(res), opt)
                elif min(res) < opt:
                    alguna += 1
        resumen[n] = (siempre, alguna, ejemplo)
    return resumen


def camino3(a, b, c):
    padre, w = [-1, 0, 1], [a, b, c]
    return max(resultados_de_la_regla(padre, w)), fuerza_bruta(padre, w)


def caracterizacion_camino3(wmax=8):
    for a, b, c in itertools.product(range(1, wmax + 1), repeat=3):
        g, o = camino3(a, b, c)
        assert (g < o) == (b > a + c)
    return wmax ** 3


def experimento(N=400, semilla=2):
    rng = random.Random(semilla)
    filas = []
    for n in range(1, 9):
        siempre = alguna = 0
        for _ in range(N):
            padre = [-1] + [rng.randrange(i) for i in range(1, n)]
            w = [rng.randint(1, 9) for _ in range(n)]
            opt = fuerza_bruta(padre, w)
            res = resultados_de_la_regla(padre, w)
            siempre += max(res) < opt
            alguna += min(res) < opt
        filas.append((n, siempre / N, alguna / N))
    return filas


# --- figuras -------------------------------------------------------------------------
def dibujar_camino(ax, w, colores, titulo):
    pos = [(0, 0), (1.5, 0), (3, 0)]
    ax.plot([0, 3], [0, 0], color="#bbb", lw=2, zorder=1)
    for v, (x, y) in enumerate(pos):
        ax.add_patch(plt.Circle((x, y), .3, color=colores.get(v, GRIS), zorder=2))
        ax.text(x, y, f"w={w[v]}", ha="center", va="center", color="white", fontsize=9,
                zorder=3)
        ax.text(x, -.55, "abc"[v], ha="center")
    ax.set_xlim(-.6, 3.6)
    ax.set_ylim(-.9, .6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(titulo, fontsize=10)


def fig1():
    w = [1, 3, 1]
    fig, axs = plt.subplots(1, 3, figsize=(12, 2.6))
    dibujar_camino(axs[0], w, {0: NARANJA, 2: NARANJA},
                   "toma a: borra a y b; queda c aislada → la toma\npeso 2")
    dibujar_camino(axs[1], w, {0: NARANJA, 2: NARANJA},
                   "toma c: borra c y b; queda a aislada → la toma\npeso 2")
    dibujar_camino(axs[2], w, {1: VERDE}, "óptimo: {b}\npeso 3")
    fig.suptitle("Camino de 3 vértices con pesos 1, 3, 1: b nunca es hoja, y toda elección "
                 "termina en {a, c}", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_camino_de_tres.png"), dpi=130)
    plt.close(fig)


def fig2():
    fig, axs = plt.subplots(1, 3, figsize=(10, 2.4))
    for ax, (col, tit) in zip(axs, [({0: NARANJA}, "toma u: peso w(u)"),
                                    ({1: NARANJA}, "toma v: peso w(v)"),
                                    ({}, "n = 1: toma el único vértice")]):
        if tit.startswith("n = 1"):
            ax.add_patch(plt.Circle((0, 0), .3, color=NARANJA))
            ax.text(0, 0, "u", color="white", ha="center", va="center")
            ax.set_xlim(-1, 1)
        else:
            ax.plot([0, 1.5], [0, 0], color="#bbb", lw=2, zorder=1)
            for v, x in enumerate([0, 1.5]):
                ax.add_patch(plt.Circle((x, 0), .3, color=col.get(v, GRIS), zorder=2))
                ax.text(x, 0, "uv"[v], color="white", ha="center", va="center", zorder=3)
            ax.set_xlim(-.6, 2.1)
        ax.set_ylim(-.6, .6)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(tit, fontsize=10)
    fig.suptitle("Con 1 o 2 vértices todo vértice es hoja: la elección del más pesado "
                 "da el óptimo", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_menos_de_tres.png"), dpi=130)
    plt.close(fig)


def fig3(filas):
    fig, ax = plt.subplots(figsize=(7.5, 3.5))
    ns = [n for n, _, _ in filas]
    ax.plot(ns, [100 * a for _, a, _ in filas], "o-", color=ROJO,
            label="toda elección falla")
    ax.plot(ns, [100 * b for _, _, b in filas], "s-", color=AZUL,
            label="alguna elección falla")
    ax.set_xlabel("n (vértices)")
    ax.set_ylabel("% de árboles al azar")
    ax.set_xticks(ns)
    ax.legend(fontsize=8)
    ax.set_title("Árboles al azar con pesos 1 a 9 (400 por tamaño)", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_experimento.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    r = buscar_minimo()
    for n, (s, a, ej) in r.items():
        print(f"n = {n}: árboles con pesos 1..4 donde toda elección falla: {s};"
              f" donde falla alguna pero no todas: {a}")
    n_min = min(n for n, (s, _, _) in r.items() if s)
    print("menor n donde toda elección falla:", n_min, " primer ejemplo:", r[n_min][2])
    g, o = camino3(1, 3, 1)
    print("camino 1, 3, 1: mejor resultado de la regla", g, " óptimo", o)
    print("camino de 3: falla siempre <=> w(b) > w(a) + w(c), comprobado en",
          caracterizacion_camino3(), "pesos")
    filas = experimento()
    for n, a, b in filas:
        print(f"  azar n = {n}: toda elección falla {100*a:.1f} %, alguna falla {100*b:.1f} %")
    fig1(); fig2(); fig3(filas)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
