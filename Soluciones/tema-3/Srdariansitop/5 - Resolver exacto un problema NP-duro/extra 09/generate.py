"""Ejercicio 9 (tema 3, clase 5): con la ETH, vertex cover no se resuelve en 2^(o(k)) n^(O(1)).

- La cadena de la demostración del teorema 8, sin el lema de esparcimiento (que el capítulo no demuestra):
  3-SAT con m cláusulas -> grafo del capítulo 18, §2 (un triángulo por cláusula, aristas entre literales
  opuestos), independiente de tamaño m -> vertex cover de tamaño N - m (capítulo 16, §10).
- Comprobación: F satisfacible <=> el grafo tiene un cover de tamaño <= k = 2m, en fórmulas al azar.
- El parámetro: N = 3m y k = 2m; con m <= c n (lo que da el esparcimiento), k <= 2 c n.
- Ejemplo de la prosa: (x1 ∨ x2 ∨ ¬x3) ∧ (¬x1 ∨ x2 ∨ x3) ∧ (¬x2 ∨ ¬x3 ∨ x1).
"""
import builtins
import itertools
import os
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

_SALIDA = []


def print(*a, **k):
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


def guardar_salida():
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")


OUT = os.path.dirname(os.path.abspath(__file__))
# Paleta: azul = fórmula, naranja = grafo de independiente, verde = vertex cover, rojo = el parámetro, gris = guías.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"


def a_independiente(clausulas):
    """Capítulo 18, §2: vértice (j, l) por aparición del literal l en la cláusula j."""
    V = [(j, l) for j, c in enumerate(clausulas) for l in c]
    idx = {v: i for i, v in enumerate(V)}
    E = set()
    for j, c in enumerate(clausulas):
        for a, b in itertools.combinations(c, 2):
            E.add((idx[(j, a)], idx[(j, b)]))
    for (j1, l1), (j2, l2) in itertools.combinations(V, 2):
        if j1 != j2 and l1 == -l2:
            E.add((idx[(j1, l1)], idx[(j2, l2)]))
    return V, sorted(E), len(clausulas)


def a_cover(N, E, k_ind):
    """Capítulo 16, §10: (G, k) -> (G, N - k)."""
    return N, E, N - k_ind


def cover_min(N, E):
    g = [0] * N
    for a, b in E:
        g[a] |= 1 << b
        g[b] |= 1 << a

    def mis(S):
        if not S:
            return 0, 0
        v = max((x for x in range(N) if S >> x & 1), key=lambda x: bin(g[x] & S).count("1"))
        if not (g[v] & S):
            t, I = mis(S & ~(1 << v))
            return t + 1, I | 1 << v
        a, Ia = mis(S & ~(1 << v))
        b, Ib = mis(S & ~(g[v] | 1 << v))
        return (a, Ia) if a >= b + 1 else (b + 1, Ib | 1 << v)

    t, I = mis((1 << N) - 1)
    return N - t, ((1 << N) - 1) & ~I


def satisfacible(n, clausulas):
    for asig in itertools.product([False, True], repeat=n):
        if all(any((l > 0) == asig[abs(l) - 1] for l in c) for c in clausulas):
            return True
    return False


def formula_azar(rng, n, m):
    return [tuple(v if rng.random() < 0.5 else -v for v in rng.sample(range(1, n + 1), 3)) for _ in range(m)]


EJ_N = 3
EJ = [(1, 2, -3), (-1, 2, 3), (-2, -3, 1)]


def lit(l):
    return ("x%d" % l) if l > 0 else ("¬x%d" % -l)


def ejemplo():
    V, E, m = a_independiente(EJ)
    N, E2, k = a_cover(len(V), E, m)
    tam, C = cover_min(N, E2)
    print("Ejemplo: n = %d variables, m = %d cláusulas -> N = %d vértices, %d aristas; independiente pedido = %d;"
          " vertex cover pedido k = N - m = %d" % (EJ_N, m, N, len(E2), m, k))
    print("  cover mínimo:", tam, "->", [("C%d:" % (V[i][0] + 1)) + lit(V[i][1]) for i in range(N) if C >> i & 1])
    print("  fuera del cover (independiente):", [("C%d:" % (V[i][0] + 1)) + lit(V[i][1]) for i in range(N)
                                                 if not C >> i & 1])
    print("  ¿satisfacible?", satisfacible(EJ_N, EJ), " ¿cover <= k?", tam <= k)
    return V, E2, C, k


def comprobar():
    rng = random.Random(0)
    malos = 0
    params = []
    T = 600
    for _ in range(T):
        n = rng.randint(3, 6)
        m = rng.randint(1, 8)
        F = formula_azar(rng, n, m)
        V, E, mm = a_independiente(F)
        N, E2, k = a_cover(len(V), E, mm)
        assert N == 3 * m and k == 2 * m
        tam, _ = cover_min(N, E2)
        malos += satisfacible(n, F) != (tam <= k)
        params.append((n, m, N, k))
    print("%d fórmulas al azar (n de 3 a 6, m de 1 a 8): satisfacible <=> cover <= 2m falla en %d casos" % (T, malos))
    print("en todas: N = 3m y k = 2m")
    for c in (2, 4, 8):
        print("  con m <= %d n cláusulas (esparcida con c = %d): k = 2m <= %d n" % (c, c, 2 * c))
    return params


def fig1():
    fig, ax = plt.subplots(figsize=(13, 3.6))
    cajas = [
        (1.1, "F: 3-SAT\nn variables\n(hasta ~n³ cláusulas)", AZUL),
        (4.0, "F₁ ∨ … ∨ F_t\nt ≤ 2^(εn)\ncada Fᵢ con mᵢ ≤ c·n\ncláusulas", AZUL),
        (7.0, "Gᵢ (cap. 18, §2)\nNᵢ = 3mᵢ ≤ 3cn vértices\n¿independiente de\ntamaño mᵢ?", NARANJA),
        (10.0, "(Gᵢ, kᵢ) (cap. 16, §10)\nkᵢ = Nᵢ − mᵢ = 2mᵢ\n≤ 2cn", VERDE),
    ]
    for x, txt, col in cajas:
        ax.add_patch(FancyBboxPatch((x - 1.2, 0.2), 2.4, 1.6, boxstyle="round,pad=0.05", fc="white", ec=col, lw=2))
        ax.text(x, 1.0, txt, ha="center", va="center", fontsize=9.5)
    flechas = [(2.3, 2.8, "esparcimiento\npoly(n)·2^(εn)"), (5.2, 5.8, "poly(n)"), (8.2, 8.8, "lineal")]
    for a, b, t in flechas:
        ax.annotate("", xy=(b, 1.0), xytext=(a, 1.0), arrowprops=dict(arrowstyle="-|>", lw=1.6, color="black"))
        ax.text((a + b) / 2, 1.55, t, ha="center", fontsize=8)
    ax.text(12.1, 1.0, "algoritmo en\n2^(g(k)) N^d\ncon g(k)/k → 0:\n2^(εn) poly(n)\npor fórmula", ha="center",
            va="center", fontsize=9, color=ROJO)
    ax.annotate("", xy=(11.4, 1.0), xytext=(11.2, 1.0), arrowprops=dict(arrowstyle="-|>", lw=1.6, color=ROJO))
    ax.text(6.5, -0.25, "total: poly(n)·2^(εn)·2^(εn) = O(2^(3εn)) para todo ε > 0  ⇒  s₃ = 0, contra la ETH",
            ha="center", fontsize=10, color=ROJO)
    ax.set_xlim(-0.3, 13.3)
    ax.set_ylim(-0.5, 2.1)
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_cadena.png"), dpi=130)
    plt.close(fig)


def fig2(V, E, C, k):
    import math
    pos = {}
    centros = [(0, 0), (4, 0), (2, -3.2)]
    for i, (j, l) in enumerate(V):
        t = [p for p, (jj, _) in enumerate(V) if jj == j].index(i)
        cx, cy = centros[j]
        ang = math.pi / 2 + 2 * math.pi * t / 3
        pos[i] = (cx + 0.9 * math.cos(ang), cy + 0.9 * math.sin(ang))
    fig, ax = plt.subplots(figsize=(7.5, 6))
    for a, b in E:
        mismo = V[a][0] == V[b][0]
        if mismo:
            ax.plot([pos[a][0], pos[b][0]], [pos[a][1], pos[b][1]], color="black", lw=1.6, zorder=1)
        else:
            ax.annotate("", xy=pos[b], xytext=pos[a], zorder=1,
                        arrowprops=dict(arrowstyle="-", color=GRIS, lw=1.2, ls="--",
                                        connectionstyle="arc3,rad=0.3", shrinkA=14, shrinkB=14))
    for i, (j, l) in enumerate(V):
        en = C >> i & 1
        ax.scatter(*pos[i], s=900, fc="#d7f0df" if en else "#fdebd3", ec=VERDE if en else NARANJA, lw=2, zorder=3)
        ax.text(*pos[i], lit(l), ha="center", va="center", fontsize=9, zorder=4)
    for j, (cx, cy) in enumerate(centros):
        ax.text(cx, cy - 1.55 if j < 2 else cy - 1.6, "C%d" % (j + 1), ha="center", fontsize=10, color=AZUL)
    ax.set_title("Un triángulo por cláusula; discontinuas: literales opuestos.\n"
                 "Verde: cover mínimo de tamaño %d = k = 2m; naranja: independiente de tamaño m = 3" % bin(C).count("1"),
                 fontsize=9.5)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_ejemplo.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    V, E, C, k = ejemplo()
    comprobar()
    fig1()
    fig2(V, E, C, k)
    guardar_salida()
