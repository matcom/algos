"""Ejercicio 11 (tema 3, clase 1): el algoritmo del ejercicio 4 con el oráculo de fuerza bruta de la §10.

- El oráculo es decide_cover del capítulo: prueba todos los conjuntos de a lo sumo k vértices.
- Algoritmo: búsqueda binaria de tau en [0, n] y después un recorrido de los vértices; cuenta llamadas.
- Grafos al azar con n = 4, 6, 8, 10, 12 (G(n, p) con varias p); cota n + ceil(log2(n + 1)).
- Un grafo que alcanza la cota: la estrella con centro en el último vértice, n - 1.
- Llamadas de la búsqueda binaria para cada valor de tau.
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
# Paleta: azul = búsqueda binaria, naranja = recorrido, rojo = cota, verde = la estrella, gris = referencias.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"


def cubre(C, aristas):
    return all(u in C or v in C for u, v in aristas)


class Oraculo:
    def __init__(self):
        self.llamadas = 0

    def __call__(self, n, aristas, k):
        """decide_cover de la §10: fuerza bruta sobre los conjuntos de a lo sumo k vértices."""
        self.llamadas += 1
        if k < 0:
            return False
        return any(cubre(set(C), aristas) for r in range(min(k, n) + 1) for C in itertools.combinations(range(n), r))


def quitar(aristas, v):
    return [(a, b) for a, b in aristas if a != v and b != v]


def cobertura_minima(n, aristas, oraculo):
    lo, hi = 0, n
    while lo < hi:
        mid = (lo + hi) // 2
        if oraculo(n, aristas, mid):
            hi = mid
        else:
            lo = mid + 1
    binaria = oraculo.llamadas
    k, G, C = lo, list(aristas), []
    for v in range(n):
        if k == 0:
            break
        if oraculo(n, quitar(G, v), k - 1):
            C.append(v); G = quitar(G, v); k -= 1
    return C, lo, binaria, oraculo.llamadas - binaria


def llamadas_binaria(n, tau):
    lo, hi, c = 0, n, 0
    while lo < hi:
        mid = (lo + hi) // 2
        c += 1
        if tau <= mid:
            hi = mid
        else:
            lo = mid + 1
    return c


def tau_bruta(n, aristas):
    for r in range(n + 1):
        if any(cubre(set(C), aristas) for C in itertools.combinations(range(n), r)):
            return r


def cota(n):
    return n + math.ceil(math.log2(n + 1))


def fig1(res):
    ns = sorted(res)
    fig, ax = plt.subplots(figsize=(7.8, 3.9))
    for i, n in enumerate(ns):
        tot = [b + r for b, r, _ in res[n]]
        xs = [n + rng_j for rng_j in jitter[: len(tot)]]
        ax.scatter(xs, tot, s=10, color=AZUL, alpha=.35, label="grafos al azar" if i == 0 else None)
        ax.plot([n - 0.4, n + 0.4], [cota(n)] * 2, color=ROJO, lw=2, label="cota n + ⌈log₂(n+1)⌉" if i == 0 else None)
        ax.scatter([n], [estrella[n]], marker="*", s=200, color=VERDE, ec="black", zorder=4,
                   label="estrella con centro n − 1" if i == 0 else None)
    ax.set_xticks(ns); ax.set_xlabel("n"); ax.set_ylabel("llamadas al oráculo")
    ax.set_title("Llamadas medidas en grafos al azar; la estrella alcanza la cota", fontsize=10)
    ax.legend(fontsize=8, loc="upper left"); ax.grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_llamadas.png"), dpi=130)
    plt.close(fig)


def fig2(res):
    ns = sorted(res)
    fig, axs = plt.subplots(1, 2, figsize=(10.4, 3.8))
    for n in ns:
        m = math.ceil(math.log2(n + 1))
        for t in range(n + 1):
            c = llamadas_binaria(n, t)
            axs[0].scatter(t, n, s=230, color=ROJO if c == m else GRIS, zorder=3)
            axs[0].text(t, n, str(c), ha="center", va="center", color="white", fontsize=8, zorder=4)
    axs[0].set_yticks(ns); axs[0].set_xticks(range(0, 13))
    axs[0].set_xlabel("τ"); axs[0].set_ylabel("n")
    axs[0].set_title("Llamadas de la búsqueda binaria por τ (rojo: el máximo ⌈log₂(n+1)⌉)", fontsize=9)
    axs[0].set_ylim(2.8, 13.2); axs[0].grid(alpha=.3)
    prom_b = [sum(b for b, _, _ in res[n]) / len(res[n]) for n in ns]
    prom_r = [sum(r for _, r, _ in res[n]) / len(res[n]) for n in ns]
    axs[1].bar(ns, prom_b, color=AZUL, label="búsqueda binaria")
    axs[1].bar(ns, prom_r, bottom=prom_b, color=NARANJA, label="recorrido")
    axs[1].plot(ns, [cota(n) for n in ns], "_", ms=28, mew=2.5, color=ROJO, label="cota")
    axs[1].set_xticks(ns); axs[1].set_xlabel("n"); axs[1].set_ylabel("llamadas, promedio")
    axs[1].set_title("De dónde salen las llamadas (promedio en grafos al azar)", fontsize=9)
    axs[1].set_ylim(0, 20)
    axs[1].legend(fontsize=8, loc="upper left", ncol=3); axs[1].grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_desglose.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    rng = random.Random(0)
    jitter = [rng.uniform(-0.3, 0.3) for _ in range(1000)]
    res = {}
    estrella = {}
    for n in (4, 6, 8, 10, 12):
        res[n] = []
        malos = 0
        for i in range(150):
            p = (0.15, 0.3, 0.5, 0.7, 0.9)[i % 5]
            E = [(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < p]
            o = Oraculo()
            C, t, b, r = cobertura_minima(n, E, o)
            malos += not (cubre(set(C), E) and len(C) == t == tau_bruta(n, E))
            res[n].append((b, r, t))
        tot = [b + r for b, r, _ in res[n]]
        alcanzan = sum(x == cota(n) for x in tot)
        E = [(v, n - 1) for v in range(n - 1)]
        o = Oraculo()
        C, t, b, r = cobertura_minima(n, E, o)
        estrella[n] = b + r
        print(f"n = {n:2d}: 150 grafos al azar, llamadas mín {min(tot)}, promedio {sum(tot) / len(tot):.2f}, "
              f"máx {max(tot)}; cota {cota(n)}; {alcanzan} grafos la alcanzan; salidas malas {malos}; "
              f"estrella con centro {n - 1}: {b} + {r} = {b + r} llamadas, C = {C}")
    for n in (4, 6, 8, 10, 12):
        print(f"búsqueda binaria con n = {n}: llamadas por τ = "
              f"{[llamadas_binaria(n, t) for t in range(n + 1)]}, ⌈log2(n+1)⌉ = {math.ceil(math.log2(n + 1))}")
    # en todos los grafos con n <= 5: cuántos alcanzan la cota, y si alguno la pasa
    for n in (3, 4, 5):
        pares = list(itertools.combinations(range(n), 2))
        alc = pasa = 0
        for mascara in range(1 << len(pares)):
            E = [pares[i] for i in range(len(pares)) if mascara >> i & 1]
            o = Oraculo()
            cobertura_minima(n, E, o)
            alc += o.llamadas == cota(n)
            pasa += o.llamadas > cota(n)
        print(f"todos los grafos con n = {n}: {1 << len(pares)} grafos, {alc} alcanzan la cota {cota(n)}, {pasa} la pasan")
    fig1(res)
    fig2(res)
    guardar_salida()
