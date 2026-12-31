"""Ejercicio 5 (tema 2, clase 11): cuánto vale el emparejamiento de Dinic después de p fases.

- Dinic del capítulo 13 sobre la red bipartita de la §12 (s -> L -> R -> t, capacidades 1), con las
  listas de adyacencia en un orden dado, para poder forzar flujos bloqueantes malos.
- Después de cada fase: |M|, si M es maximal, la distancia de s a t en la residual (siempre impar),
  j = número de aristas de M en un camino de aumento más corto, y las cotas j/(j+1)|M*| y p/(p+1)|M*|.
- (a) La instancia de tres aristas donde la primera fase deja |M| = |M*|/2.
- Prueba en grafos bipartitos al azar con órdenes de adyacencia al azar.
"""
import builtins
import os
import random
from collections import deque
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
# Paleta: azul = emparejamiento de Dinic, verde = emparejamiento máximo, rojo = cota, gris = aristas libres.
AZUL, VERDE, ROJO, GRIS, NARANJA = "#2f6fdd", "#2e9e5b", "#d64545", "#9aa5b1", "#e08a1e"


class Red:
    def __init__(self, n):
        self.n = n
        self.g = [[] for _ in range(n)]          # aristas: [destino, capacidad, índice de la inversa]

    def arista(self, u, v):
        self.g[u].append([v, 1, len(self.g[v])])
        self.g[v].append([u, 0, len(self.g[u]) - 1])


def red_bipartita(nL, nR, E):
    """s = 0, L = 1..nL, R = nL+1..nL+nR, t = nL+nR+1. E en el orden en que entran a las listas."""
    s, t = 0, nL + nR + 1
    red = Red(nL + nR + 2)
    for x in range(nL):
        red.arista(s, 1 + x)
    for x, y in E:
        red.arista(1 + x, 1 + nL + y)
    for y in range(nR):
        red.arista(1 + nL + y, t)
    return red, s, t


def bfs(red, s):
    nivel = [-1] * red.n
    nivel[s] = 0
    cola = deque([s])
    while cola:
        u = cola.popleft()
        for v, c, _ in red.g[u]:
            if c > 0 and nivel[v] < 0:
                nivel[v] = nivel[u] + 1
                cola.append(v)
    return nivel


def fase(red, s, t):
    """Una fase de Dinic (capítulo 13, §8): BFS y flujo bloqueante con punteros. Devuelve (distancia, enviado)."""
    nivel = bfs(red, s)
    if nivel[t] < 0:
        return None, 0
    ptr = [0] * red.n

    def dfs(u):
        if u == t:
            return True
        while ptr[u] < len(red.g[u]):
            e = red.g[u][ptr[u]]
            v, c, r = e
            if c > 0 and nivel[v] == nivel[u] + 1 and dfs(v):
                e[1] -= 1
                red.g[v][r][1] += 1
                return True
            ptr[u] += 1
        return False
    enviado = 0
    while dfs(s):
        enviado += 1
    return nivel[t], enviado


def emparejamiento(red, nL):
    M = []
    for x in range(nL):
        for v, c, _ in red.g[1 + x]:
            if 1 + nL <= v < red.n - 1 and c == 0:
                M.append((x, v - 1 - nL))
    return M


def es_maximal(M, E):
    usados = {("L", x) for x, _ in M} | {("R", y) for _, y in M}
    return all(("L", x) in usados or ("R", y) in usados for x, y in E)


def maximo(nL, nR, E):
    red, s, t = red_bipartita(nL, nR, E)
    total = 0
    while True:
        d, f = fase(red, s, t)
        if d is None:
            return total
        total += f


def correr(nL, nR, E):
    """Dinic fase a fase. Devuelve la lista de (p, |M|, maximal, distancia tras la fase)."""
    red, s, t = red_bipartita(nL, nR, E)
    hist, p = [], 0
    vistos = set()
    while True:
        d, f = fase(red, s, t)
        if d is None:
            return hist
        p += 1
        M = emparejamiento(red, nL)
        nuevos = {("L", x) for x, _ in M} | {("R", y) for _, y in M}
        assert vistos <= nuevos, "un vértice emparejado quedó libre"
        vistos = nuevos
        dist = bfs(red, s)[t]
        hist.append((p, len(M), es_maximal(M, E), d, dist if dist >= 0 else None))


def al_azar(rng, nL, nR, prob):
    E = [(x, y) for x in range(nL) for y in range(nR) if rng.random() < prob]
    rng.shuffle(E)
    return E


def fig1():
    E = [(1, 0), (0, 0), (1, 1)]          # x2-y1 entra primero a las listas
    nombres_L, nombres_R = ["x1", "x2"], ["y1", "y2"]
    red, s, t = red_bipartita(2, 2, E)
    # el orden de s: forzamos que s pruebe x2 antes que x1
    red.g[s].reverse()
    for u in range(red.n):
        for i, (v, _, r) in enumerate(red.g[u]):
            red.g[v][r][2] = i
    d, _ = fase(red, s, t)
    M = emparejamiento(red, 2)
    fig, axs = plt.subplots(1, 2, figsize=(8.6, 3.4))
    for ax, (titulo, marcadas, color) in zip(axs, [
            (f"Tras la primera fase de Dinic: M = {{x2y1}}, |M| = {len(M)}", M, AZUL),
            ("Máximo: M* = {x1y1, x2y2}, |M*| = 2", [(0, 0), (1, 1)], VERDE)]):
        for x, y in E:
            m = (x, y) in marcadas
            ax.plot([0, 1], [-x, -y], color=color if m else GRIS, lw=4 if m else 1.6)
        for x in range(2):
            ax.scatter([0], [-x], s=700, color="#cfe3ff", ec=AZUL, zorder=3)
            ax.text(0, -x, nombres_L[x], ha="center", va="center", fontsize=10, zorder=4)
        for y in range(2):
            ax.scatter([1], [-y], s=700, color="#ffe0ec", ec="#c2417a", zorder=3)
            ax.text(1, -y, nombres_R[y], ha="center", va="center", fontsize=10, zorder=4)
        ax.set_title(titulo, fontsize=9); ax.axis("off")
        ax.set_xlim(-0.4, 1.4); ax.set_ylim(-1.5, 0.5)
    axs[0].text(0.5, -1.4, "bloqueante: s→x1→y1→t tiene y1→t saturada,\ns→x2→y2→t tiene s→x2 saturada",
                ha="center", fontsize=8)
    fig.suptitle("(a) La primera fase da un emparejamiento maximal, y 1/2 es lo más que garantiza", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_primera_fase_ajustada.png"), dpi=130)
    plt.close(fig)
    return M, d


def fig2(puntos, minimos):
    fig, ax = plt.subplots(figsize=(7.8, 4.2))
    rng = random.Random(1)
    for p, r in puntos:
        ax.plot(p + rng.uniform(-.18, .18), r, ".", color=AZUL, alpha=.25, ms=4)
    ps = sorted(minimos)
    ax.plot(ps, [minimos[p] for p in ps], "s-", color=NARANJA, label="mínimo medido")
    xs = [x / 10 for x in range(10, 10 * max(ps) + 1)]
    ax.plot(xs, [x / (x + 1) for x in xs], color=ROJO, lw=2, label="cota p/(p+1)")
    ax.set_xticks(ps)
    ax.set_xlabel("fases p"); ax.set_ylabel("|M| / |M*| tras p fases")
    ax.set_ylim(0.45, 1.02)
    ax.set_title("Dinic en grafos bipartitos al azar, con listas de adyacencia al azar", fontsize=10)
    ax.legend(fontsize=8, loc="lower right"); ax.grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_fraccion_por_fase.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    M, d = fig1()
    E = [(1, 0), (0, 0), (1, 1)]
    print(f"(a) camino x1-y1-x2-y2, s prueba x2 primero: la fase usa distancia {d}, deja M = {M}, "
          f"maximal {es_maximal(M, E)}, |M*| = {maximo(2, 2, E)}")
    rng = random.Random(0)
    puntos, minimos = [], {}
    viol_j, viol_p, no_max, dist_pares, total = 0, 0, 0, 0, 0
    distancias = {}
    for _ in range(3000):
        nL, nR = rng.randint(2, 12), rng.randint(2, 12)
        E = al_azar(rng, nL, nR, rng.uniform(0.1, 0.5))
        if not E:
            continue
        opt = maximo(nL, nR, E)
        total += 1
        for p, m, maximal, d_fase, dist in correr(nL, nR, E):
            no_max += not maximal
            r = Fraction(m, opt)
            puntos.append((p, float(r)))
            minimos[p] = min(minimos.get(p, 1), float(r))
            viol_p += r < Fraction(p, p + 1)
            distancias.setdefault(p, set()).add(d_fase)
            if dist is not None:
                dist_pares += dist % 2 == 0
                j = (dist - 3) // 2
                viol_j += r < Fraction(j, j + 1)
    print(f"    {total} grafos bipartitos al azar (2 a 12 por lado), listas en orden al azar:")
    print(f"    fases donde M no es maximal: {no_max}; distancias pares: {dist_pares}; "
          f"violaciones de |M| >= j/(j+1)|M*|: {viol_j}; de |M| >= p/(p+1)|M*|: {viol_p}")
    print(f"    distancia usada en la fase p: " + "; ".join(f"p={p}: {sorted(distancias[p])}" for p in sorted(distancias)))
    print(f"    menor |M|/|M*| tras p fases: " + "; ".join(f"p={p}: {minimos[p]:.3f} (cota {p}/{p + 1} = {p / (p + 1):.3f})"
                                                       for p in sorted(minimos)))
    fig2(puntos, minimos)
    guardar_salida()
