"""Ejercicio 5 (tema 3, clase 1): reducciones "hacia" un problema difícil.

- La reducción del compañero, 2-COLORACIÓN -> SAT: una variable x_v por vértice y, por cada arista uv, las
  cláusulas (x_u o x_v) y (no x_u o no x_v). Se comprueba con SAT por fuerza bruta.
- La reducción a CLIQUE que no usa nada de los cliques: resolver 2-coloración con BFS y devolver una
  instancia fija "sí" (K1, 1) o una fija "no" (K1, 2).
- Comprobación en todos los grafos con n <= 6, y pasos de la reducción por BFS contra n + m.
"""
import builtins
import itertools
import math
import os
import random
from collections import deque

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
# Paleta: azul y naranja = los dos colores, rojo = la arista que rompe la coloración, gris = referencias.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"


def bfs_2color(n, aristas, pasos=None):
    """Devuelve (True, colores) o (False, arista en conflicto)."""
    ady = [[] for _ in range(n)]
    for u, v in aristas:
        ady[u].append(v); ady[v].append(u)
    color = [-1] * n
    cuenta = n + len(aristas)
    for s in range(n):
        if color[s] != -1:
            continue
        color[s] = 0
        cola = deque([s])
        while cola:
            u = cola.popleft()
            for w in ady[u]:
                cuenta += 1
                if color[w] == -1:
                    color[w] = 1 - color[u]
                    cola.append(w)
                elif color[w] == color[u]:
                    if pasos is not None:
                        pasos[0] += cuenta
                    return False, (u, w)
    if pasos is not None:
        pasos[0] += cuenta
    return True, color


def a_clique(n, aristas, pasos=None):
    ok, _ = bfs_2color(n, aristas, pasos)
    return (1, [], 1) if ok else (1, [], 2)      # (K1, 1) es "sí"; (K1, 2) es "no"


def a_sat(n, aristas):
    """Literal +(v+1) es x_v, -(v+1) es no x_v."""
    cl = []
    for u, v in aristas:
        cl.append((u + 1, v + 1))
        cl.append((-(u + 1), -(v + 1)))
    return n, cl


def sat_bruta(nv, clausulas):
    for asig in itertools.product((False, True), repeat=nv):
        if all(any(asig[abs(l) - 1] == (l > 0) for l in c) for c in clausulas):
            return True
    return False


def dos_color_bruta(n, aristas):
    return any(all(c[u] != c[v] for u, v in aristas) for c in itertools.product((0, 1), repeat=n))


def clique_bruta(n, aristas, k):
    E = {frozenset(e) for e in aristas}
    if k <= 0:
        return True
    return k <= n and any(all(frozenset(p) in E for p in itertools.combinations(S, 2))
                          for S in itertools.combinations(range(n), k))


def dibuja(ax, n, aristas, titulo):
    pos = {v: (math.cos(2 * math.pi * v / n + math.pi / 2), math.sin(2 * math.pi * v / n + math.pi / 2)) for v in range(n)}
    ok, r = bfs_2color(n, aristas)
    for u, v in aristas:
        c = ROJO if (not ok and {u, v} == set(r)) else GRIS
        ax.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]], color=c, lw=2.6 if c == ROJO else 1.4)
    if ok:
        cols = [AZUL if r[v] == 0 else NARANJA for v in range(n)]
    else:
        # colores de la BFS hasta el conflicto: se recalculan por distancia desde 0
        dist = [-1] * n; dist[0] = 0; q = deque([0])
        ady = [[] for _ in range(n)]
        for u, v in aristas:
            ady[u].append(v); ady[v].append(u)
        while q:
            u = q.popleft()
            for w in ady[u]:
                if dist[w] < 0:
                    dist[w] = dist[u] + 1; q.append(w)
        cols = [AZUL if dist[v] % 2 == 0 else NARANJA for v in range(n)]
    for v in range(n):
        ax.scatter(*pos[v], s=330, color=cols[v], zorder=3)
        ax.text(*pos[v], str(v), color="white", ha="center", va="center", zorder=4, fontsize=9)
    salida = "(K₁, 1): «sí»" if ok else "(K₁, 2): «no»"
    ax.set_title(f"{titulo}\nBFS: {'2-coloreable' if ok else f'conflicto en la arista {r[0]}{r[1]}'}\n"
                 f"f(G) = {salida}", fontsize=9)
    ax.axis("equal"); ax.axis("off")


def fig1():
    fig, axs = plt.subplots(1, 2, figsize=(8.4, 4.2))
    C6 = [(i, (i + 1) % 6) for i in range(6)]
    C5 = [(i, (i + 1) % 5) for i in range(5)]
    dibuja(axs[0], 6, C6, "C₆ (ciclo par)")
    dibuja(axs[1], 5, C5, "C₅ (ciclo impar)")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_reduccion_trivial.png"), dpi=130)
    plt.close(fig)


def fig2(datos):
    fig, ax = plt.subplots(figsize=(7.6, 3.8))
    xs = [d[0] for d in datos]
    ax.loglog(xs, [d[1] for d in datos], "o", color=AZUL, ms=4, label="pasos de f (BFS + escribir la salida)")
    lim = [min(xs), max(xs)]
    ax.loglog(lim, [3 * x for x in lim], "--", color=ROJO, label="3(n + m)")
    ax.set_xlabel("n + m"); ax.set_ylabel("pasos")
    ax.set_title("La reducción a CLIQUE es lineal: todo el trabajo lo hace la BFS", fontsize=10)
    ax.legend(fontsize=8); ax.grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_costo.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    rng = random.Random(0)
    fig1()
    nv, cl = a_sat(3, [(0, 1), (1, 2), (0, 2)])
    print(f"ejemplo: el triángulo da {len(cl)} cláusulas {cl}; satisfacible: {sat_bruta(nv, cl)}")
    total = f_sat = f_clique = si = 0
    for n in range(0, 7):
        pares = list(itertools.combinations(range(n), 2))
        for mascara in range(1 << len(pares)):
            E = [pares[i] for i in range(len(pares)) if mascara >> i & 1]
            r = dos_color_bruta(n, E)
            total += 1
            si += r
            f_sat += sat_bruta(*a_sat(n, E)) != r
            f_clique += clique_bruta(*a_clique(n, E)) != r
    print(f"todos los grafos con n <= 6: {total} grafos ({si} 2-coloreables); la reducción a SAT falla en "
          f"{f_sat}, la reducción a CLIQUE falla en {f_clique}")
    datos = []
    for n in (10, 30, 100, 300, 1000, 3000, 10000):
        for p_med in (1, 3, 10):
            # árboles y bosques (2-coloreables) con o sin una arista extra
            E = set()
            for v in range(1, n):
                E.add((rng.randrange(v), v))
            while len(E) < min(n * (n - 1) // 2, p_med * n):
                u, v = sorted(rng.sample(range(n), 2))
                E.add((u, v))
            E = list(E)
            pasos = [0]
            a_clique(n, E, pasos)
            pasos[0] += 3                         # escribir la salida fija
            datos.append((n + len(E), pasos[0]))
    print(f"pasos / (n + m): máximo {max(d[1] / d[0] for d in datos):.3f} en {len(datos)} grafos con n hasta 10000")
    fig2(datos)
    guardar_salida()
