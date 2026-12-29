"""Ejercicio 2 (tema 3, clase 1): CLIQUE <=p VERTEX-COVER con una sola construcción.

- f(G, k) = (complemento de G, n - k) si k <= n; si k > n, una instancia "no" fija: una arista y k' = 0.
- Comprobación exhaustiva: todos los grafos etiquetados de 0 a 5 vértices y todo k de -1 a n + 2. Las
  aristas se guardan en los dos órdenes (u, v) y (v, u) al azar, para que la construcción no dependa de
  cómo vienen (el error plantado del capítulo 16, §11).
- Se cuentan las aristas de la salida contra n(n-1)/2.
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
# Paleta: azul = clique en G, naranja = cobertura en el complemento, gris = el resto.
AZUL, NARANJA, GRIS, VERDE, ROJO = "#2f6fdd", "#e08a1e", "#9aa5b1", "#2e9e5b", "#d64545"


def complemento(n, aristas):
    """Con una matriz simétrica: no importa en qué orden venga cada arista."""
    M = [[False] * n for _ in range(n)]
    for u, v in aristas:
        M[u][v] = M[v][u] = True
    return [(u, v) for u in range(n) for v in range(u + 1, n) if not M[u][v]]


NO_FIJA = (2, [(0, 1)], 0)          # una arista y cobertura de tamaño <= 0: siempre "no"


def f(n, aristas, k):
    if k > n:
        return NO_FIJA
    return n, complemento(n, aristas), n - k


def es_clique(S, aristas):
    E = {frozenset(e) for e in aristas}
    return all(frozenset((u, v)) in E for u, v in itertools.combinations(S, 2))


def cubre(C, aristas):
    C = set(C)
    return all(u in C or v in C for u, v in aristas)


def decide_clique(n, aristas, k):
    if k <= 0:
        return True
    return any(es_clique(S, aristas) for S in itertools.combinations(range(n), k)) if k <= n else False


def decide_cover(n, aristas, k):
    if k < 0:
        return False
    return any(cubre(C, aristas) for r in range(min(k, n) + 1) for C in itertools.combinations(range(n), r))


def fig1():
    n = 6
    G = [(0, 1), (0, 2), (1, 2), (2, 3), (1, 3), (3, 4), (4, 5), (0, 5)]
    S = [1, 2, 3]
    n2, H, k2 = f(n, G, 3)
    C = [v for v in range(n) if v not in S]
    pos = {v: (math.cos(2 * math.pi * v / n + 0.3), math.sin(2 * math.pi * v / n + 0.3)) for v in range(n)}
    fig, axs = plt.subplots(1, 2, figsize=(9.4, 4.2))
    for ax, E, titulo, marca in ((axs[0], G, f"G, k = 3: el clique S = {{1, 2, 3}}", "S"),
                                 (axs[1], H, f"f(G, 3) = (Ḡ, {k2}): la cobertura V∖S = {{0, 4, 5}}", "C")):
        for u, v in E:
            if marca == "S":
                c = AZUL if u in S and v in S else GRIS
            else:
                c = NARANJA
            ax.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]], color=c, lw=2.4 if c != GRIS else 1.2)
        for v in range(n):
            if marca == "S":
                fc = AZUL if v in S else "white"
            else:
                fc = NARANJA if v in C else "white"
            ax.scatter(*pos[v], s=420, color=fc, ec=AZUL if marca == "S" else NARANJA, lw=1.5, zorder=3)
            ax.text(*pos[v], str(v), ha="center", va="center", zorder=4,
                    color="white" if fc != "white" else "black")
        ax.set_title(titulo, fontsize=9); ax.axis("equal"); ax.axis("off"); ax.set_ylim(-1.25, 1.25)
    axs[1].text(0, -1.35, "las aristas de Ḡ dentro de S no existen: todas tocan a V∖S", ha="center", fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_ejemplo.png"), dpi=130)
    plt.close(fig)
    return G, H, k2


def fig2(por_n):
    ns = sorted(por_n)
    fig, ax = plt.subplots(figsize=(7.6, 3.6))
    si = [por_n[n][0] for n in ns]
    no = [por_n[n][1] for n in ns]
    ax.bar(ns, si, color=VERDE, label="instancias \"sí\" de CLIQUE")
    ax.bar(ns, no, bottom=si, color=GRIS, label="instancias \"no\" de CLIQUE")
    for n, a, b, d in zip(ns, si, no, [por_n[n][2] for n in ns]):
        ax.text(n, a + b, f"{a + b}\n({d} fallos)", ha="center", va="bottom", fontsize=8)
    ax.set_yscale("log"); ax.set_xlabel("n"); ax.set_ylabel("pares (G, k)")
    ax.set_ylim(0.8, max(a + b for a, b in zip(si, no)) * 8)
    ax.set_title("Todos los grafos con n ≤ 5 y todo k: f conserva la respuesta", fontsize=10)
    ax.legend(fontsize=8, loc="upper left"); ax.grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_comprobacion.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    rng = random.Random(0)
    G, H, k2 = fig1()
    print(f"ejemplo: G = {G}; f(G, 3) = (Ḡ = {H}, {k2})")
    print(f"    clique {{1,2,3}} en G: {es_clique([1, 2, 3], G)}; {{0,4,5}} cubre Ḡ: {cubre([0, 4, 5], H)}; "
          f"ω(G) >= 3: {decide_clique(6, G, 3)}, τ(Ḡ) <= 3: {decide_cover(6, H, 3)}; "
          f"ω(G) >= 4: {decide_clique(6, G, 4)}, τ(Ḡ) <= 2: {decide_cover(6, H, 2)}")
    por_n = {}
    fallos_total, pares = 0, 0
    for n in range(0, 6):
        pares_n = list(itertools.combinations(range(n), 2))
        si = no = fallos = 0
        for mascara in range(1 << len(pares_n)):
            E = [pares_n[i] if rng.random() < 0.5 else pares_n[i][::-1]
                 for i in range(len(pares_n)) if mascara >> i & 1]
            for k in range(-1, n + 3):
                a = decide_clique(n, E, k)
                b = decide_cover(*f(n, E, k))
                si += a
                no += not a
                fallos += a != b
        por_n[n] = (si, no, fallos)
        fallos_total += fallos
        pares += si + no
        print(f"n = {n}: {2 ** len(pares_n)} grafos, {si + no} pares (G, k) con k de -1 a n+2: {si} \"sí\", "
              f"{no} \"no\", {fallos} donde f cambia la respuesta")
    print(f"total: {pares} pares ({sum(v[0] for v in por_n.values())} \"sí\", {sum(v[1] for v in por_n.values())} \"no\"), {fallos_total} fallos")
    # tamaño de la salida
    for n in (10, 100, 1000):
        E = [(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < 0.1]
        _, H, _ = f(n, E, n // 2)
        print(f"n = {n}: m = {len(E)}, la salida tiene {len(H)} aristas = n(n-1)/2 - m = {n * (n - 1) // 2 - len(E)}")
    fig2(por_n)
    guardar_salida()
