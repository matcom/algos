"""Ejercicio 4 (tema 3, clase 1): encontrar un vertex cover mínimo con un oráculo de decisión.

- El oráculo es la fuerza bruta: dice si (G, k) tiene una cobertura de tamaño <= k. Cada llamada se cuenta.
- El algoritmo: búsqueda binaria de tau = tau(G) en [0, n]; después, para cada vértice v en orden, si el
  oráculo acepta (G - v, k - 1), v entra en la cobertura, se quita de G y k baja en 1. Se detiene en k = 0.
- Se comprueba en todos los grafos con n <= 5 y en grafos al azar hasta n = 14 que la salida es una
  cobertura de tamaño tau (calculado aparte, por fuerza bruta) y que las llamadas no pasan de n + ceil(log2(n+1)).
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
# Paleta: naranja = en la cobertura, azul = rechazado por el oráculo, gris = aristas ya cubiertas.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"


class Oraculo:
    def __init__(self):
        self.llamadas = 0

    def __call__(self, n, aristas, k):
        """Fuerza bruta con máscaras: ¿hay C con |C| <= k que toca todas las aristas?"""
        self.llamadas += 1
        if k < 0:
            return False
        for r in range(min(k, n) + 1):
            for C in itertools.combinations(range(n), r):
                m = 0
                for v in C:
                    m |= 1 << v
                if all(m >> u & 1 or m >> v & 1 for u, v in aristas):
                    return True
        return False


def tau_bruta(n, aristas):
    for r in range(n + 1):
        for C in itertools.combinations(range(n), r):
            s = set(C)
            if all(u in s or v in s for u, v in aristas):
                return r
    return n


def quitar(aristas, v):
    """G - v: se borran v y sus aristas. Los nombres de los otros vértices no cambian (v queda aislado)."""
    return [(a, b) for a, b in aristas if a != v and b != v]


def cobertura_minima(n, aristas, oraculo, traza=None):
    lo, hi = 0, n                         # tau está en [0, n]: V siempre es una cobertura
    while lo < hi:
        mid = (lo + hi) // 2
        if oraculo(n, aristas, mid):
            hi = mid
        else:
            lo = mid + 1
    k = lo
    G = list(aristas)
    C = []
    for v in range(n):
        if k == 0:
            break
        acepta = oraculo(n, quitar(G, v), k - 1)
        if traza is not None:
            traza.append((v, k, acepta, list(G)))
        if acepta:
            C.append(v)
            G = quitar(G, v)
            k -= 1
    return C, lo


def cubre(C, aristas):
    s = set(C)
    return all(u in s or v in s for u, v in aristas)


def fig1(n, aristas, pos, traza, C):
    pasos = len(traza)
    fig, axs = plt.subplots(1, pasos + 1, figsize=(2.3 * (pasos + 1), 1.9))
    elegidos = []
    for i, ax in enumerate(axs):
        if i < pasos:
            v, k, acepta, G = traza[i]
        else:
            v, k, acepta, G = None, 0, None, quitar(aristas, -1)
            for c in C:
                G = quitar(G, c)
        vivas = set(G)
        for a, b in aristas:
            c = NARANJA if (a, b) not in vivas else "black"
            if (a, b) not in vivas:
                c = GRIS
            ax.plot([pos[a][0], pos[b][0]], [pos[a][1], pos[b][1]], color=c, lw=1.6 if c == "black" else 1, zorder=1)
        for u in range(n):
            fc = NARANJA if u in elegidos else "white"
            ec = ROJO if u == v else "black"
            ax.scatter(*pos[u], s=260, color=fc, ec=ec, lw=2.2 if u == v else 1, zorder=3)
            ax.text(*pos[u], str(u), ha="center", va="center", fontsize=8, zorder=4)
        if i < pasos:
            r = "sí: entra" if acepta else "no: queda fuera"
            ax.set_title(f"¿τ(G − {v}) ≤ {k - 1}?\n{r}", fontsize=8, color=NARANJA if acepta else AZUL)
            if acepta:
                elegidos.append(v)
        else:
            ax.set_title(f"k = 0: C = {{{', '.join(map(str, C))}}}\nnada sin cubrir", fontsize=8, color=VERDE)
        ax.set_xlim(-0.5, 5.5); ax.set_ylim(-0.4, 1.5); ax.axis("off")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_traza.png"), dpi=130)
    plt.close(fig)


def fig2(por_n):
    ns = [n for n in sorted(por_n) if n >= 1]
    fig, ax = plt.subplots(figsize=(7.6, 3.8))
    ax.plot(ns, [max(por_n[n]) for n in ns], "o-", color=NARANJA, label="llamadas, máximo medido")
    ax.plot(ns, [sum(por_n[n]) / len(por_n[n]) for n in ns], "s-", color=AZUL, label="llamadas, promedio")
    ax.plot(ns, [n + math.ceil(math.log2(n + 1)) for n in ns], "--", color=ROJO, label="cota n + ⌈log₂(n+1)⌉")
    ax.plot(ns, [2 ** n for n in ns], ":", color=GRIS, label="2ⁿ subconjuntos")
    ax.set_yscale("log"); ax.set_xlabel("n"); ax.set_ylabel("llamadas al oráculo")
    ax.set_title("Llamadas al oráculo: lineales en n", fontsize=10)
    ax.legend(fontsize=8); ax.grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_llamadas.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    rng = random.Random(0)
    # ejemplo: un camino 0-1-2-3-4 con la cuerda 1-3 y el vértice 5 colgado de 4
    n = 6
    ar = [(0, 1), (1, 2), (2, 3), (3, 4), (1, 3), (4, 5)]
    pos = {0: (0, 0), 1: (1, 0.6), 2: (2, 1.1), 3: (3, 0.6), 4: (4, 0), 5: (5, 0.6)}
    o = Oraculo()
    traza = []
    C, t = cobertura_minima(n, ar, o, traza)
    print(f"ejemplo: aristas {ar}; tau = {t}; llamadas de la búsqueda binaria {o.llamadas - len(traza)}, "
          f"del recorrido {len(traza)}; C = {C}, cubre: {cubre(C, ar)}")
    for v, k, acepta, _ in traza:
        print(f"    v = {v}, k = {k}: oráculo(G - {v}, {k - 1}) = {acepta}")
    fig1(n, ar, pos, traza, C)
    # todos los grafos con n <= 5
    malos, total, exceso = 0, 0, 0
    por_n = {}
    for n in range(0, 6):
        pares = list(itertools.combinations(range(n), 2))
        for mascara in range(1 << len(pares)):
            E = [pares[i] for i in range(len(pares)) if mascara >> i & 1]
            o = Oraculo()
            C, t = cobertura_minima(n, E, o)
            total += 1
            malos += not (cubre(C, E) and len(C) == tau_bruta(n, E) == t)
            exceso += o.llamadas > n + math.ceil(math.log2(n + 1))
            por_n.setdefault(n, []).append(o.llamadas)
    print(f"todos los grafos con n <= 5: {total} grafos, {malos} salidas que no son coberturas mínimas, "
          f"{exceso} que pasan de n + ceil(log2(n+1)) llamadas")
    malos, total, exceso = 0, 0, 0
    for n in range(6, 15):
        for _ in range(40):
            p = rng.choice([0.15, 0.3, 0.5, 0.8])
            E = [(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < p]
            o = Oraculo()
            C, t = cobertura_minima(n, E, o)
            total += 1
            malos += not (cubre(C, E) and len(C) == tau_bruta(n, E) == t)
            exceso += o.llamadas > n + math.ceil(math.log2(n + 1))
            por_n.setdefault(n, []).append(o.llamadas)
    print(f"al azar, n de 6 a 14: {total} grafos, {malos} salidas malas, {exceso} con exceso de llamadas")
    for n in (5, 10, 14):
        print(f"    n = {n}: llamadas máx {max(por_n[n])}, promedio {sum(por_n[n]) / len(por_n[n]):.2f}, "
              f"cota {n + math.ceil(math.log2(n + 1))}")
    fig2(por_n)
    guardar_salida()
