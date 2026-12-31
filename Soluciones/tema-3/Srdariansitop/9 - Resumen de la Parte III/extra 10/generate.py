"""Ejercicio 10 (tema 3, clase 9): modelar tres problemas del laboratorio.

(a) Makespan con m = 4 y m = 200 servidores, 200 trabajos: lpt (capítulo 21) contra la cota max(T/m, t_max).
(b) Mochila con un servidor de 8 h = 480 min: tabla exacta por capacidad O(nW), comprobada contra la tabla por
    valores (capítulo 23, §2), y FPTAS con eps = 1/10.
(c) TSP métrico: 12 locales con held_karp exacto (capítulo 11 / 22) contra el doble árbol (capítulo 22, §4);
    120 locales: solo el doble árbol, comparado con la cota del árbol mínimo.
"""
import builtins
import math
import os
import random
import time
from fractions import Fraction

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
# Paleta: azul = solución del algoritmo, gris = aristas o cota, naranja = el inicio del técnico.
AZUL, GRIS, NARANJA = "#2f6fdd", "#9aa5b1", "#e08a1e"


def graham(t, m):  # capítulo 21
    carga, asign = [0] * m, []
    for x in t:
        i = min(range(m), key=lambda i: carga[i])
        carga[i] += x
        asign.append(i)
    return max(carga), asign


def lpt(t, m):  # capítulo 21
    return graham(sorted(t, reverse=True), m)


def mochila_capacidad(p, v, W):
    mejor = [0] * (W + 1)
    for pi, vi in zip(p, v):
        for c in range(W, pi - 1, -1):
            mejor[c] = max(mejor[c], mejor[c - pi] + vi)
    return mejor[W]


def mochila_valores(p, v, W):  # capítulo 23, §2
    V = sum(v)
    INF = float("inf")
    peso = [0] + [INF] * V
    mejoro = []
    for i in range(len(p)):
        fila = bytearray(V + 1)
        for x in range(V, v[i] - 1, -1):
            if peso[x - v[i]] + p[i] < peso[x]:
                peso[x] = peso[x - v[i]] + p[i]
                fila[x] = 1
        mejoro.append(fila)
    mejor = max(x for x in range(V + 1) if peso[x] <= W)
    S, x = [], mejor
    for i in reversed(range(len(p))):
        if mejoro[i][x]:
            S.append(i)
            x -= v[i]
    return mejor, S[::-1]


def fptas_mochila(p, v, W, eps):  # capítulo 23, §2
    caben = [i for i in range(len(p)) if p[i] <= W]
    if not caben:
        return 0, []
    n, vmax = len(caben), max(v[i] for i in caben)
    vr = [(v[i] * n * eps.denominator) // (eps.numerator * vmax) for i in caben]
    _, S = mochila_valores([p[i] for i in caben], vr, W)
    S = [caben[j] for j in S]
    return sum(v[i] for i in S), S


def held_karp(d):  # capítulo 22 (del capítulo 11)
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


def prim(d):  # capítulo 22
    n = len(d)
    dentro, mejor, padre = [False] * n, [math.inf] * n, [None] * n
    mejor[0], arbol = 0, []
    for _ in range(n):
        u = min((v for v in range(n) if not dentro[v]), key=lambda v: mejor[v])
        dentro[u] = True
        if padre[u] is not None:
            arbol.append((padre[u], u))
        for v in range(n):
            if not dentro[v] and d[u][v] < mejor[v]:
                mejor[v], padre[v] = d[u][v], u
    return arbol


def doble_arbol(d):  # capítulo 22, §4: preorden del árbol mínimo
    arbol = prim(d)
    hijos = {u: [] for u in range(len(d))}
    for u, v in arbol:
        hijos[u].append(v)
    orden, pila = [], [0]
    while pila:
        u = pila.pop()
        orden.append(u)
        pila.extend(reversed(hijos[u]))
    return orden, arbol


def costo(d, gira):
    return sum(d[a][b] for a, b in zip(gira, gira[1:] + gira[:1]))


if __name__ == "__main__":
    rng = random.Random(10)
    t = [rng.randint(2, 20) for _ in range(200)]      # minutos
    T = sum(t)
    print("(a) 200 trabajos, total %d min, el más largo %d min" % (T, max(t)))
    for m in [4, 200]:
        L, _ = lpt(t, m)
        cota = max(math.ceil(T / m), max(t))
        print("  m = %3d: LPT %d min, cota inferior max(T/m, t_max) = %d, cociente <= %.4f; garantía LPT 4/3 - 1/(3m) = %.4f"
              % (m, L, cota, L / cota, 4 / 3 - 1 / (3 * m)))

    for m in [4, 200]:
        for q in [4, 10]:
            k = min(200, m * (q - 1))
            print("  ptas_carga m = %d, eps = 1/%d: k = %d tareas largas, m^k = 10^%.1f combinaciones" % (m, q, k, k * math.log10(m)))
    print("  tabla exacta O(T^(m-1)) con m = 4: T^3 = %.2e entradas" % (T ** 3))
    v = [rng.randint(1, 100) for _ in range(200)]
    W = 480
    t0 = time.perf_counter()
    opt_c = mochila_capacidad(t, v, W)
    tc = time.perf_counter() - t0
    t0 = time.perf_counter()
    opt_v, S = mochila_valores(t, v, W)
    tv = time.perf_counter() - t0
    t0 = time.perf_counter()
    apx, _ = fptas_mochila(t, v, W, Fraction(1, 10))
    tf = time.perf_counter() - t0
    print("(b) un servidor, W = 480 min: tabla por capacidad %d celdas, óptimo %d (%.3f s); tabla por valores %d celdas, "
          "óptimo %d (%.3f s), %d trabajos; FPTAS eps = 1/10: %d = %.4f del óptimo (%.3f s)" % (
              200 * W, opt_c, tc, 200 * sum(v), opt_v, tv, len(S), apx, apx / opt_v, tf))
    print("    los 200 trabajos piden %d min, %.1f veces la capacidad de un servidor; con 4 servidores caben %d min, "
          "con 200 servidores %d min" % (T, T / W, 4 * W, 200 * W))

    print("(c) TSP métrico (puntos al azar en el cuadrado de 10 x 10, distancia euclídea = minutos)")
    peores = []
    for rep in range(5):
        P = [(rng.uniform(0, 10), rng.uniform(0, 10)) for _ in range(12)]
        d = [[math.dist(p, q) for q in P] for p in P]
        t0 = time.perf_counter()
        opt = held_karp(d)
        th = time.perf_counter() - t0
        gira, arbol = doble_arbol(d)
        c = costo(d, gira)
        peores.append(c / opt)
        if rep == 0:
            P12, d12, gira12, opt12 = P, d, gira, opt
        print("  12 locales, instancia %d: Held-Karp %.2f (%.2f s, 2^11 * 11^2 = %d pasos); doble árbol %.2f = %.3f OPT"
              % (rep, opt, th, 2 ** 11 * 121, c, c / opt))
    print("  doble árbol / OPT en las 5: máx. %.3f (garantía 2)" % max(peores))
    P = [(rng.uniform(0, 30), rng.uniform(0, 30)) for _ in range(120)]
    d = [[math.dist(p, q) for q in P] for p in P]
    gira, arbol = doble_arbol(d)
    w = sum(d[u][v] for u, v in arbol)
    c = costo(d, gira)
    print("  120 locales: árbol mínimo %.1f <= OPT; doble árbol %.1f, a lo sumo %.3f OPT; Held-Karp pediría "
          "2^119 * 119^2 = %.2e pasos" % (w, c, c / w, 2 ** 119 * 119 ** 2))

    fig, axs = plt.subplots(1, 2, figsize=(10.5, 4.8))
    for ax, (Q, g, tit) in zip(axs, [(P12, gira12, "12 locales: doble árbol %.2f, óptimo %.2f" % (costo(d12, gira12), opt12)),
                                       (P, gira, "120 locales: doble árbol %.1f, árbol mínimo %.1f" % (c, w))]):
        xs = [Q[i][0] for i in g + g[:1]]
        ys = [Q[i][1] for i in g + g[:1]]
        ax.plot(xs, ys, "-", color=AZUL, lw=1.4)
        ax.scatter([q[0] for q in Q], [q[1] for q in Q], s=18, color=GRIS, zorder=3)
        ax.scatter([Q[0][0]], [Q[0][1]], s=60, color=NARANJA, zorder=4, label="inicio")
        ax.set_title(tit, fontsize=10)
        ax.set_aspect("equal")
        ax.legend(fontsize=8, loc="lower right")
        ax.set_xticks([])
        ax.set_yticks([])
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_tecnico.png"), dpi=130)
    plt.close(fig)
    guardar_salida()
