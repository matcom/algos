"""Ejercicio 7 (tema 3, clase 4): CAMINO-MÁS-LARGO es NP-completo.

- Reducción desde CAMINO-HAMILTONIANO: el mismo grafo con pesos 1 y L = n - 1.
- Comprobación: camino hamiltoniano por fuerza bruta contra el camino simple más pesado (DP sobre subconjuntos).
- Por qué el más corto es fácil: subestructura óptima. En el camino más largo un tramo de un camino óptimo no es
  óptimo; se muestra un ejemplo, y se compara con Dijkstra.
"""
import builtins
import heapq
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
# Paleta: naranja = camino más largo, azul = camino más corto, verde/gris = sí/no.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"


def camino_ham(n, E):
    ady = {v: set() for v in range(n)}
    for u, v in E:
        ady[u].add(v); ady[v].add(u)
    for p in itertools.permutations(range(n)):
        if all(p[i + 1] in ady[p[i]] for i in range(n - 1)):
            return p
    return None


def mas_largo(n, W, s=None, t=None):
    """Peso máximo de un camino simple (entre s y t si se dan). W: dict {(u, v): w} no dirigido. DP en subconjuntos."""
    ady = {v: [] for v in range(n)}
    for (u, v), w in W.items():
        ady[u].append((v, w)); ady[v].append((u, w))
    mejor = {}
    inicio = [s] if s is not None else range(n)
    for v in inicio:
        mejor[(1 << v, v)] = (0, [v])
    res = (-1, None)
    for mask in range(1, 1 << n):
        for v in range(n):
            if (mask, v) not in mejor:
                continue
            p, cam = mejor[(mask, v)]
            if t is None or v == t:
                if p > res[0]:
                    res = (p, cam)
            for w, peso in ady[v]:
                if not mask >> w & 1:
                    clave = (mask | 1 << w, w)
                    if clave not in mejor or mejor[clave][0] < p + peso:
                        mejor[clave] = (p + peso, cam + [w])
    return res


def dijkstra(n, W, s):
    ady = {v: [] for v in range(n)}
    for (u, v), w in W.items():
        ady[u].append((v, w)); ady[v].append((u, w))
    dist = {s: 0}
    prev = {}
    pq = [(0, s)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist.get(u, math.inf):
            continue
        for v, w in ady[u]:
            if d + w < dist.get(v, math.inf):
                dist[v] = d + w; prev[v] = u
                heapq.heappush(pq, (d + w, v))
    return dist, prev


def fig1(n, W, pos, largo, corto):
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    for (u, v), w in W.items():
        ax.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]], color=GRIS, lw=1.2, zorder=1)
        ax.text((pos[u][0] + pos[v][0]) / 2, (pos[u][1] + pos[v][1]) / 2 + .08, str(w), fontsize=9, color="black",
                ha="center")
    for cam, col, off in ((largo, NARANJA, .05), (corto, AZUL, -.05)):
        for a, b in zip(cam, cam[1:]):
            ax.plot([pos[a][0], pos[b][0]], [pos[a][1] + off, pos[b][1] + off], color=col, lw=3.2, zorder=2, alpha=.85)
    for v, (x, y) in pos.items():
        ax.scatter([x], [y], s=420, color="white", edgecolor="black", zorder=3)
        ax.text(x, y, "stuv"[v], ha="center", va="center", fontsize=10, zorder=4)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("De s a t: el más corto (azul, Dijkstra) y el más largo (naranja). El tramo s…v del más largo\n"
                 "no es el camino más largo de s a v (ese es s–u–t–v, y pasa por t)", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_corto_largo.png"), dpi=130)
    plt.close(fig)


def fig2(si, no, fallos):
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    ax.bar(["con camino hamiltoniano", "sin camino hamiltoniano"], [si, no], color=[VERDE, GRIS])
    for i, v in enumerate((si, no)):
        ax.text(i, v + 3, str(v), ha="center", fontsize=9)
    ax.set_ylabel("grafos"); ax.set_ylim(0, max(si, no) * 1.2)
    ax.set_title(f"Pesos 1, L = n − 1: camino de peso ≥ L ⇔ hamiltoniano ({fallos} fallos)", fontsize=10)
    ax.grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_comprobacion.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    rng = random.Random(7)
    si = no = fallos = 0
    for _ in range(300):
        n = rng.randint(1, 8)
        E = [(u, v) for u, v in itertools.combinations(range(n), 2) if rng.random() < rng.choice([.2, .35, .5])]
        h = camino_ham(n, E) is not None
        peso, _ = mas_largo(n, {e: 1 for e in E})
        r = peso >= n - 1
        fallos += h != r; si += h; no += not h
    print(f"300 grafos al azar con 1 a 8 vértices ({si} con camino hamiltoniano, {no} sin): "
          f"'camino de peso >= n - 1 con pesos 1' difiere en {fallos}")
    # ejemplo: subestructura. s=0, t=1, u=2, v=3
    W = {(0, 2): 1, (2, 1): 1, (0, 3): 1, (3, 1): 5, (3, 2): 5}
    n = 4
    pos = {0: (0, 0), 2: (2, 1), 3: (2, -1), 1: (4, 0)}
    dist, prev = dijkstra(n, W, 0)
    corto = [1]
    while corto[-1] != 0:
        corto.append(prev[corto[-1]])
    corto = corto[::-1]
    pl, largo = mas_largo(n, W, 0, 1)
    pv, largo_v = mas_largo(n, W, 0, 3)
    nom = lambda c: " – ".join("stuv"[x] for x in c)
    peso = lambda c: sum(W.get((a, b), W.get((b, a))) for a, b in zip(c, c[1:]))
    print(f"ejemplo: más corto de s a t: {nom(corto)}, peso {dist[1]}; más largo de s a t: {nom(largo)}, peso {pl}")
    tramo = largo[:largo.index(3) + 1]
    print(f"    tramo s…v del más largo: {nom(tramo)}, peso {peso(tramo)}; el más largo de s a v es {nom(largo_v)}, "
          f"peso {pv}, y pasa por t: no se puede seguir hasta t")
    # el tramo del más corto sí es el más corto
    print(f"    en cambio, cada tramo del más corto es más corto: dist(s, u) = {dist[2]}, tramo s…u del más corto = "
          f"{peso(corto[:corto.index(2) + 1])}")
    fig1(n, W, pos, largo, corto)
    fig2(si, no, fallos)
    guardar_salida()
