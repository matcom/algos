"""Ejercicio 1 (tema 3, clase 7): Prim y doble árbol a mano sobre seis ciudades.

- Ciudades a..f numeradas 0..5, así que el orden alfabético es el orden de índices (como en preorden del capítulo).
- Prim desde a con traza de cada paso (vértice agregado, arista, candidatos), doble árbol, su paseo, el recorrido,
  su costo, 2 w(T) y el óptimo de held_karp. Distancias exactas como raíces de enteros.
"""
import builtins
import itertools
import math
import os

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
# Paleta: verde = árbol mínimo, rojo = recorrido, gris = atajos (tramos que no son del árbol), azul = ciudades.
VERDE, ROJO, GRIS, AZUL = "#2e9e5b", "#d64545", "#9aa5b1", "#2f6fdd"

NOMBRES = "abcdef"
P = [(0, 5), (2, 0), (4, 0), (4, 3), (7, 6), (8, 4)]


def held_karp(d):
    n = len(d)
    todas = (1 << (n - 1)) - 1
    g = [[math.inf] * n for _ in range(todas + 1)]
    for j in range(1, n):
        g[1 << (j - 1)][j] = d[0][j]
    for S in range(1, todas + 1):
        for j in range(1, n):
            bit = 1 << (j - 1)
            if S & bit and S != bit:
                resto = S ^ bit
                g[S][j] = min(g[resto][i] + d[i][j] for i in range(1, n) if resto >> (i - 1) & 1)
    return min(g[todas][j] + d[j][0] for j in range(1, n))


def distancias(P):
    return [[math.dist(p, q) for q in P] for p in P]


def costo(d, gira):
    return sum(d[a][b] for a, b in zip(gira, gira[1:] + gira[:1]))


def prim(d, traza=None):
    n = len(d)
    dentro, mejor, padre = [False] * n, [math.inf] * n, [None] * n
    mejor[0], arbol = 0, []
    for _ in range(n):
        u = min((v for v in range(n) if not dentro[v]), key=lambda v: mejor[v])
        if traza is not None:
            traza.append((u, padre[u], {v: (padre[v], mejor[v]) for v in range(n) if not dentro[v]}))
        dentro[u] = True
        if padre[u] is not None:
            arbol.append((padre[u], u))
        for v in range(n):
            if not dentro[v] and d[u][v] < mejor[v]:
                mejor[v], padre[v] = d[u][v], u
    return arbol


def preorden(n, arbol, raiz=0):
    vecinos = [[] for _ in range(n)]
    for u, v in arbol:
        vecinos[u].append(v)
        vecinos[v].append(u)
    orden, visto = [], [False] * n

    def bajar(u):
        visto[u] = True
        orden.append(u)
        for v in sorted(vecinos[u]):
            if not visto[v]:
                bajar(v)

    bajar(raiz)
    return orden


def paseo(n, arbol, raiz=0):
    vecinos = [[] for _ in range(n)]
    for u, v in arbol:
        vecinos[u].append(v)
        vecinos[v].append(u)
    W = []

    def bajar(u, p):
        W.append(u)
        for v in sorted(vecinos[u]):
            if v != p:
                bajar(v, u)
                W.append(u)

    bajar(raiz, None)
    return W


def sq(u, v):
    return (P[u][0] - P[v][0]) ** 2 + (P[u][1] - P[v][1]) ** 2


def raiz(u, v):
    s = sq(u, v)
    r = math.isqrt(s)
    return str(r) if r * r == s else "√%d" % s


def nombre(l):
    return "".join(NOMBRES[v] for v in l)


if __name__ == "__main__":
    d = distancias(P)
    print("Distancias exactas:")
    for u, v in itertools.combinations(range(6), 2):
        print("  %s%s = %s = %.4f" % (NOMBRES[u], NOMBRES[v], raiz(u, v), d[u][v]))
    tr = []
    T = prim(d, tr)
    print("Prim desde a:")
    for u, p, cand in tr:
        lista = ", ".join("%s(%s, %s)" % (NOMBRES[v], NOMBRES[q] if q is not None else "-",
                                         "%.3f" % m if m < math.inf else "inf") for v, (q, m) in cand.items())
        print("  candidatos %s -> agrega %s%s" % (lista, NOMBRES[u], " por la arista %s%s" % (NOMBRES[p], NOMBRES[u]) if p is not None else ""))
    wT = sum(d[u][v] for u, v in T)
    print("árbol:", ", ".join("%s%s (%s)" % (NOMBRES[u], NOMBRES[v], raiz(u, v)) for u, v in T), "; peso %.4f" % wT)
    W = paseo(6, T)
    R = preorden(6, T)
    print("paseo:", nombre(W), "costo %.4f" % sum(d[a][b] for a, b in zip(W, W[1:])))
    print("preorden (recorrido):", nombre(R), "; tramos:",
          ", ".join("%s%s %s" % (NOMBRES[a], NOMBRES[b], raiz(a, b)) for a, b in zip(R, R[1:] + R[:1])))
    c = costo(d, R)
    opt = held_karp(d)
    mejores = [g for g in itertools.permutations(range(1, 6)) if abs(costo(d, [0] + list(g)) - opt) < 1e-9]
    print("costo del doble árbol %.4f ; 2 w(T) = %.4f ; ahorro de los atajos %.4f" % (c, 2 * wT, 2 * wT - c))
    print("óptimo (held_karp) %.4f, recorrido %s ; razón doble árbol / óptimo %.4f ; cota 2 w(T)/OPT = %.4f" % (
        opt, nombre([0] + list(mejores[0])), c / opt, 2 * wT / opt))

    fig, axs = plt.subplots(1, 3, figsize=(14, 4.6))
    for ax in axs:
        for i, (x, y) in enumerate(P):
            ax.scatter(x, y, s=380, color=AZUL, zorder=3)
            ax.text(x, y, NOMBRES[i], color="white", ha="center", va="center", weight="bold", zorder=4)
        ax.set_aspect("equal")
        ax.set_xlim(-1, 9)
        ax.set_ylim(-1, 7)
        ax.grid(alpha=0.2)
    for k, (u, v) in enumerate(T):
        axs[0].plot(*zip(P[u], P[v]), color=VERDE, lw=3, zorder=1)
        mx, my = (P[u][0] + P[v][0]) / 2, (P[u][1] + P[v][1]) / 2
        axs[0].text(mx + 0.15, my + 0.15, "%d: %s" % (k + 1, raiz(u, v)), fontsize=9, color=VERDE)
    axs[0].set_title("Prim desde a (orden en que entra cada arista)\npeso %.3f" % wT, fontsize=10)
    for u, v in T:
        axs[1].plot(*zip(P[u], P[v]), color=VERDE, lw=2, alpha=0.5, zorder=1)
    for pos, v in enumerate(R):
        axs[1].text(P[v][0] - 0.55, P[v][1] + 0.4, str(pos + 1), fontsize=10, color=ROJO, weight="bold")
    axs[1].set_title("Preorden con hijos en orden alfabético:\n%s" % " → ".join(NOMBRES[v] for v in R), fontsize=10)
    arbol = {frozenset(e) for e in T}
    for a, b in zip(R, R[1:] + R[:1]):
        es = frozenset((a, b)) in arbol
        axs[2].annotate("", xy=P[b], xytext=P[a], arrowprops=dict(arrowstyle="-|>", color=ROJO if es else GRIS,
                                                                  lw=2.2, shrinkA=12, shrinkB=12, ls="-" if es else "--"))
    axs[2].set_title("Recorrido %.3f (atajos en gris)\n2 w(T) = %.3f, óptimo %.3f" % (c, 2 * wT, opt), fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_prim_doble_arbol.png"), dpi=130)
    plt.close(fig)
    guardar_salida()
