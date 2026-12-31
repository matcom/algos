"""Ejercicio 9 (tema 3, clase 3): CLIQUE en grafos de grado máximo 3 está en P.

- Un clique de tamaño s necesita grado >= s - 1 en cada vértice, así que no hay cliques de más de 4 vértices.
- Algoritmo: si k <= 1 la respuesta es trivial; si k >= 5, "no"; si no, para cada v se prueban los subconjuntos de
  k - 1 vecinos (a lo sumo C(3, k-1) <= 3). Costo O(n).
- Comprobación contra fuerza bruta, conteo de operaciones, y el grado del complemento.
"""
import builtins
import itertools
import math
import os
import random
import time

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
# Paleta: azul = algoritmo, naranja = complemento, verde = coincide, gris = referencias.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"


def grado3(n, rng, intentos=None):
    ady = [set() for _ in range(n)]
    for _ in range(intentos if intentos is not None else 3 * n):
        u, v = rng.randrange(n), rng.randrange(n)
        if u != v and v not in ady[u] and len(ady[u]) < 3 and len(ady[v]) < 3:
            ady[u].add(v); ady[v].add(u)
    return ady


def clique_grado3(ady, k, cuenta=None):
    """¿Hay un clique de tamaño >= k? Devuelve un testigo o None."""
    n = len(ady)
    if k <= 0:
        return []
    if k == 1:
        return [0] if n else None
    if k >= 5:
        return None
    for v in range(n):
        for S in itertools.combinations(sorted(ady[v]), k - 1):
            if cuenta is not None:
                cuenta[0] += 1
            if all(b in ady[a] for a, b in itertools.combinations(S, 2)):
                return [v, *S]
    return None


def max_clique_bruta(ady):
    n = len(ady)
    best = 0
    for k in range(1, n + 1):
        if any(all(b in ady[a] for a, b in itertools.combinations(S, 2)) for S in itertools.combinations(range(n), k)):
            best = k
        else:
            break
    return best


def max_indep_bruta(ady):
    n = len(ady)
    best = 0
    for k in range(1, n + 1):
        if any(all(b not in ady[a] for a, b in itertools.combinations(S, 2)) for S in itertools.combinations(range(n), k)):
            best = k
        else:
            break
    return best


def fig1(tiempos):
    fig, ax = plt.subplots(figsize=(7.6, 3.8))
    xs = [t[0] for t in tiempos]
    ax.loglog(xs, [t[1] for t in tiempos], "o-", color=AZUL, label="pruebas de subconjuntos (peor caso: k = 4, no hay)")
    ax.loglog(xs, [x for x in xs], "--", color=GRIS, label="n")
    ax.set_xlabel("n (vértices)"); ax.set_ylabel("subconjuntos probados")
    ax.set_title("Cada vértice prueba a lo sumo 3 subconjuntos de vecinos: costo lineal", fontsize=10)
    ax.legend(fontsize=8); ax.grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_costo.png"), dpi=130)
    plt.close(fig)


def fig2(n, ady):
    fig, axs = plt.subplots(1, 2, figsize=(10, 4.4))
    pos = {v: (math.cos(2 * math.pi * v / n), math.sin(2 * math.pi * v / n)) for v in range(n)}
    comp = [set(range(n)) - ady[v] - {v} for v in range(n)]
    for ax, A, col, tit in ((axs[0], ady, AZUL, f"G: grado máximo {max(len(a) for a in ady)}"),
                            (axs[1], comp, NARANJA, f"complemento: grado mínimo {min(len(a) for a in comp)}")):
        for u in range(n):
            for v in A[u]:
                if u < v:
                    ax.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]], color=col, lw=1.2, zorder=1)
        for v in range(n):
            ax.scatter(*pos[v], s=260, color="white", edgecolor="black", zorder=2)
            ax.text(*pos[v], str(v), ha="center", va="center", fontsize=8, zorder=3)
        ax.set_aspect("equal"); ax.axis("off"); ax.set_title(tit, fontsize=10)
    fig.suptitle("El complemento de un grafo de grado ≤ 3 sale de la clase: tiene grado ≥ n − 4", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_complemento.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    rng = random.Random(9)
    fallos = pares = 0
    maximos = {}
    for _ in range(300):
        n = rng.randint(1, 10)
        ady = grado3(n, rng)
        mb = max_clique_bruta(ady)
        maximos[mb] = maximos.get(mb, 0) + 1
        for k in range(0, n + 2):
            r = clique_grado3(ady, k)
            ok = (r is not None) == (mb >= k)
            if r is not None and len(r) >= 1:
                ok = ok and all(b in ady[a] for a, b in itertools.combinations(r, 2))
            fallos += not ok
            pares += 1
    print(f"300 grafos de grado máximo 3 con 1 a 10 vértices, {pares} pares (G, k): fallos {fallos}; "
          f"clique máximo: {dict(sorted(maximos.items()))}")
    k4 = [set(range(4)) - {v} for v in range(4)]
    print(f"K4 (grado 3): clique de 4: {clique_grado3(k4, 4)}; de 5: {clique_grado3(k4, 5)}")
    tiempos = []
    for n in (100, 1000, 10000, 100000):
        ady = grado3(n, rng, intentos=6 * n)
        # con k = 4 y sin K4 el algoritmo recorre todos los vértices: es el peor caso
        cuenta = [0]
        t0 = time.perf_counter()
        r = clique_grado3(ady, 4, cuenta)
        t = time.perf_counter() - t0
        tiempos.append((n, cuenta[0]))
        print(f"n = {n}: k = 4 -> {'sí' if r else 'no'}; subconjuntos probados {cuenta[0]} (<= 3n = {3 * n}); "
              f"{t * 1e3:.1f} ms")
    # complemento: grado y conjunto independiente
    n = 10
    ady = grado3(n, random.Random(1), intentos=40)
    comp = [set(range(n)) - ady[v] - {v} for v in range(n)]
    print(f"ejemplo de 10 vértices: grado máximo {max(map(len, ady))}; el complemento tiene grado mínimo "
          f"{min(map(len, comp))} y máximo {max(map(len, comp))}")
    print(f"    mayor independiente de G = mayor clique del complemento = {max_indep_bruta(ady)} "
          f"= {max_clique_bruta(comp)}; mayor clique de G = {max_clique_bruta(ady)}")
    fig1(tiempos)
    fig2(n, ady)
    guardar_salida()
