"""Ejercicio 4 (tema 2, clase 10): la contracción sobre el ciclo, orden por orden.

- Corre `karger` del capítulo (sin cambios) con cada uno de los n! órdenes de las aristas del
  ciclo C_n, para n = 3..8: para fijar el orden, se le pasa la lista ya ordenada y se
  reemplaza `random.shuffle` por una función que no hace nada mientras dura la enumeración.
- Cuenta cuántos órdenes devuelven un corte mínimo y cuántos devuelven el corte de dos
  aristas dadas, y compara con 2/(n(n-1)), con fracciones exactas.
- Comprueba que lo devuelto son siempre las dos últimas aristas del orden.
"""
import builtins
import itertools
import math
import os
import random
import sys
import time
from collections import deque

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch
from PIL import Image

sys.setrecursionlimit(10_000)
_SALIDA = []


def print(*a, **k):
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


def guardar_salida():
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")



from fractions import Fraction

OUT = os.path.dirname(os.path.abspath(__file__))
# Paleta: azul = medido, rojo = cota 2/(n(n-1)), gris = aristas contraídas, naranja = las dos
# aristas que quedan (el corte devuelto).
AZUL, ROJO, GRIS, NARANJA = "#2f6fdd", "#d64545", "#9aa5b1", "#e08a1e"


# --- Del capítulo 15 (§8 y §9), sin cambios ---
def valor(aristas, lado):
    return sum(lado[u] != lado[v] for u, v in aristas)

def corte_bruto(n, aristas):
    return min(valor(aristas, [(S >> v) & 1 for v in range(n)])
               for S in range(1, 2 ** (n - 1)))

def karger(n, aristas, registro=None):
    padre, rango = list(range(n)), [0] * n
    def raiz(x):
        r = x
        while padre[r] != r:
            r = padre[r]
        while padre[x] != r:                       # compresión de caminos
            padre[x], x = r, padre[x]
        return r
    orden = aristas[:]
    random.shuffle(orden)
    vertices = n
    for u, v in orden:
        if vertices == 2:
            break
        a, b = raiz(u), raiz(v)
        if a == b:
            continue                               # un lazo: ya no existe
        if rango[a] < rango[b]:
            a, b = b, a
        padre[b] = a                               # contraer {u, v}
        rango[a] += rango[a] == rango[b]
        vertices -= 1
        if registro is not None:
            registro.append((u, v))
    return [(u, v) for u, v in aristas if raiz(u) != raiz(v)]
# --- fin de lo copiado ---


def ciclo(n):
    return [(i, (i + 1) % n) for i in range(n)]


def con_orden(n, orden):
    """`karger` del capítulo con la baraja fija en `orden`."""
    original = random.shuffle
    random.shuffle = lambda x: None
    try:
        registro = []
        C = karger(n, list(orden), registro)
    finally:
        random.shuffle = original
    return C, registro


def enumerar(n):
    A = ciclo(n)
    total = minimos = 0
    por_par = {}
    ultimas = True
    for orden in itertools.permutations(A):
        C, reg = con_orden(n, orden)
        total += 1
        minimos += len(C) == 2
        par = frozenset(C)
        por_par[par] = por_par.get(par, 0) + 1
        ultimas &= par == frozenset(orden[-2:]) and list(reg) == list(orden[:n - 2])
    return total, minimos, por_par, ultimas


def fig1(res):
    ns = sorted(res)
    fig, ax = plt.subplots(figsize=(7.2, 4))
    ax.plot(ns, [float(res[n]) for n in ns], "o", color=AZUL, ms=9, label="corte de dos aristas dadas (exacto, por enumeración)")
    xs = [x / 10 for x in range(30, 81)]
    ax.plot(xs, [2 / (x * (x - 1)) for x in xs], "--", color=ROJO, label="cota 2/(n(n − 1)) de la §10")
    ax.set_xlabel("n"); ax.set_ylabel("probabilidad"); ax.set_yscale("log")
    ax.set_title("En el ciclo, la probabilidad de un corte fijado es exactamente la cota", fontsize=10)
    ax.legend(fontsize=8.5); ax.grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_exacto_vs_cota.png"), dpi=130)
    plt.close(fig)


def fig2():
    """Una corrida en C_5: contraer una arista de un ciclo deja un ciclo más corto."""
    n = 5
    orden = [(1, 2), (3, 4), (4, 0), (0, 1), (2, 3)]
    C, reg = con_orden(n, orden)
    pos = {v: (math.cos(2 * math.pi * v / n + math.pi / 2), math.sin(2 * math.pi * v / n + math.pi / 2)) for v in range(n)}
    fig, axs = plt.subplots(1, 4, figsize=(13, 3.6))
    for paso, ax in enumerate(axs):
        hechas = reg[:paso]
        siguiente = reg[paso] if paso < len(reg) else None
        for e in ciclo(n):
            u, v = e
            if e in hechas:
                col, lw, ls = GRIS, 4, "-"
            elif e == siguiente:
                col, lw, ls = AZUL, 3, "-"
            elif paso == len(reg) and e in C:
                col, lw, ls = NARANJA, 3, "--"
            else:
                col, lw, ls = "#444444", 1.4, "-"
            ax.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]], color=col, lw=lw, ls=ls)
        for v in range(n):
            ax.scatter(*pos[v], s=300, c="#444444", zorder=3)
            ax.text(*pos[v], str(v), color="white", ha="center", va="center", fontsize=9, zorder=4)
        ax.set_aspect("equal"); ax.axis("off")
        quedan = n - paso
        ax.set_title(f"{quedan} grupos: un ciclo de {quedan} aristas" if quedan > 2 else
                     "2 grupos: quedan las 2 últimas aristas", fontsize=9)
    fig.suptitle("Orden " + ", ".join(f"{u}{v}" for u, v in orden) + ": se contraen las tres primeras "
                 "(gris; en azul la siguiente) y el corte son las dos últimas (naranja)", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, .9))
    fig.savefig(os.path.join(OUT, "fig2_una_corrida.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    res = {}
    for n in range(3, 9):
        total, minimos, por_par, ultimas = enumerar(n)
        assert total == math.factorial(n) and minimos == total and ultimas
        probs = {Fraction(c, total) for c in por_par.values()}
        assert len(por_par) == math.comb(n, 2) and probs == {Fraction(2, n * (n - 1))}
        res[n] = Fraction(2, n * (n - 1))
        print(f"C_{n}: {total} órdenes; devuelven un corte mínimo {minimos} (probabilidad {Fraction(minimos, total)}); "
              f"cada uno de los {len(por_par)} pares sale en {next(iter(por_par.values()))} órdenes: probabilidad "
              f"{probs.pop()} = 2/(n(n-1)); lo devuelto son siempre las dos últimas aristas del orden")
    random.seed(4)
    T, n = 20000, 9
    fijo = frozenset([(0, 1), (4, 5)])
    sale = sum(frozenset(karger(n, ciclo(n))) == fijo for _ in range(T))
    print(f"C_{n} con karger al azar, {T} corridas: el corte {{01, 45}} salió {sale} veces = {sale / T:.4f} "
          f"(2/(n(n-1)) = {2 / (n * (n - 1)):.4f})")
    fig1(res); fig2()
    guardar_salida()
