"""Ejercicio 7 (tema 3, clase 1): 2-SAT en tiempo lineal con el grafo de implicaciones y Kosaraju.

- Literales: x_i es el vértice 2i y "no x_i" es 2i + 1; negar es xor 1.
- Por cada cláusula (a o b): aristas no a -> b y no b -> a. Una cláusula (a) cuenta como (a o a).
- Kosaraju iterativo: un DFS sobre G guarda el orden de terminación; el segundo, sobre el transpuesto en orden
  decreciente de terminación, numera las componentes en orden topológico de G (fuentes primero).
- Asignación: x_i verdadera si comp(x_i) > comp(no x_i).
- Comprobación contra la fuerza bruta en fórmulas al azar con hasta 12 variables, y tiempo contra el tamaño.
"""
import builtins
import itertools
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
# Paleta: un color por componente fuertemente conexa en la figura 1; azul = satisfacibles, rojo = no.
PALETA = ["#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#8e5bd6", "#9aa5b1", "#c2a12d", "#3fb5c4"]
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"


def lit(v, positivo):
    return 2 * v + (0 if positivo else 1)


def grafo(n, clausulas):
    N = 2 * n
    adj = [[] for _ in range(N)]
    radj = [[] for _ in range(N)]
    for a, b in clausulas:
        adj[a ^ 1].append(b); radj[b].append(a ^ 1)
        adj[b ^ 1].append(a); radj[a].append(b ^ 1)
    return adj, radj


def kosaraju(N, adj, radj, ops=None):
    visto = [False] * N
    orden = []
    for s in range(N):
        if visto[s]:
            continue
        visto[s] = True
        pila = [(s, 0)]
        while pila:
            v, i = pila[-1]
            if i < len(adj[v]):
                pila[-1] = (v, i + 1)
                w = adj[v][i]
                if ops is not None:
                    ops[0] += 1
                if not visto[w]:
                    visto[w] = True
                    pila.append((w, 0))
            else:
                pila.pop()
                orden.append(v)
    comp = [-1] * N
    c = 0
    for s in reversed(orden):
        if comp[s] != -1:
            continue
        comp[s] = c
        pila = [s]
        while pila:
            v = pila.pop()
            if ops is not None:
                ops[0] += 1 + len(radj[v])
            for w in radj[v]:
                if comp[w] == -1:
                    comp[w] = c
                    pila.append(w)
        c += 1
    return comp, c


def dos_sat(n, clausulas, ops=None):
    adj, radj = grafo(n, clausulas)
    if ops is not None:
        ops[0] += 2 * n + 4 * len(clausulas)          # armar el grafo
    comp, _ = kosaraju(2 * n, adj, radj, ops)
    for i in range(n):
        if comp[2 * i] == comp[2 * i + 1]:
            return None
    return [comp[2 * i] > comp[2 * i + 1] for i in range(n)]


def valor(asig, l):
    return asig[l >> 1] if l % 2 == 0 else not asig[l >> 1]


def satisface(asig, clausulas):
    return all(valor(asig, a) or valor(asig, b) for a, b in clausulas)


def bruta(n, clausulas):
    return any(satisface(a, clausulas) for a in itertools.product((False, True), repeat=n))


def formula(n, m, rng, p_unit=0.1):
    cl = []
    for _ in range(m):
        a = lit(rng.randrange(n), rng.random() < 0.5)
        b = a if rng.random() < p_unit else lit(rng.randrange(n), rng.random() < 0.5)
        cl.append((a, b))
    return cl


def nombre(l):
    return ("x" if l % 2 == 0 else "¬x") + str(l // 2 + 1)


def fig1(n, cl, comp):
    import math
    adj, _ = grafo(n, cl)
    N = 2 * n
    pos = {}
    for i in range(n):
        pos[2 * i] = (i, 1)
        pos[2 * i + 1] = (i, -1)
    fig, ax = plt.subplots(figsize=(8.4, 3.8))
    for v in range(N):
        for w in adj[v]:
            if v == w:
                continue
            x0, y0 = pos[v]; x1, y1 = pos[w]
            rad = 0.25 if y0 == y1 else 0.08
            ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                        arrowprops=dict(arrowstyle="-|>", color=GRIS, lw=1.1, shrinkA=14, shrinkB=14,
                                        connectionstyle=f"arc3,rad={rad}"))
    for v in range(N):
        ax.scatter(*pos[v], s=900, color=PALETA[comp[v] % len(PALETA)], zorder=3)
        ax.text(*pos[v], nombre(v), ha="center", va="center", color="white", fontsize=9, zorder=4)
    texto = " ∧ ".join(f"({nombre(a)} ∨ {nombre(b)})" if a != b else f"({nombre(a)})" for a, b in cl)
    ax.set_title(f"{texto}\nmismo color = misma componente; x y ¬x en componentes distintas", fontsize=9)
    ax.set_xlim(-0.6, n - 0.4); ax.set_ylim(-1.6, 1.6); ax.axis("off")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_grafo_de_implicaciones.png"), dpi=130)
    plt.close(fig)


def fig2(tiempos, fraccion):
    fig, axs = plt.subplots(1, 2, figsize=(10.4, 3.9))
    xs = [t[0] for t in tiempos]
    axs[0].semilogx(xs, [t[2] / t[0] for t in tiempos], "o-", color=AZUL, label="operaciones / (n + m)")
    axs[0].semilogx(xs, [t[1] / t[0] * 1e6 for t in tiempos], "s--", color=NARANJA, label="μs / (n + m), medido")
    axs[0].set_ylim(0, max(max(t[2] / t[0] for t in tiempos), max(t[1] / t[0] * 1e6 for t in tiempos)) * 1.25)
    axs[0].set_xlabel("n + m (variables + cláusulas), con m = n"); axs[0].set_ylabel("por unidad de n + m")
    axs[0].set_title("Operaciones: constante por unidad; el tiempo de Python crece algo", fontsize=9)
    axs[0].legend(fontsize=8); axs[0].grid(alpha=.3, which="both")
    rs = sorted(fraccion)
    axs[1].plot(rs, [fraccion[r] for r in rs], "o-", color=VERDE)
    axs[1].set_xlabel("m / n (cláusulas por variable)"); axs[1].set_ylabel("fracción satisfacible")
    axs[1].set_title("Fórmulas al azar con n = 12: la fracción satisfacible baja con m / n", fontsize=9)
    axs[1].grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_tiempo_y_fraccion.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    rng = random.Random(0)
    # ejemplo
    n = 3
    cl = [(lit(0, True), lit(1, True)), (lit(0, False), lit(2, True)), (lit(1, False), lit(2, False)),
          (lit(0, True), lit(0, True))]
    adj, radj = grafo(n, cl)
    comp, nc = kosaraju(2 * n, adj, radj)
    asig = dos_sat(n, cl)
    print(f"ejemplo: componentes {[(nombre(v), comp[v]) for v in range(2 * n)]}; asignación {asig}, "
          f"satisface {satisface(asig, cl)}")
    fig1(n, cl, comp)
    cl2 = cl + [(lit(2, False), lit(2, False))]
    comp2, _ = kosaraju(6, *grafo(3, cl2))
    print(f"agregando (¬x3): x3 y ¬x3 en componentes {comp2[4]} y {comp2[5]}; dos_sat = {dos_sat(3, cl2)}; "
          f"fuerza bruta: {bruta(3, cl2)}")
    # contra la fuerza bruta
    total = dif = malas = sat = 0
    fraccion = {}
    for n in range(1, 13):
        for _ in range(250):
            m = rng.randint(1, 3 * n)
            cl = formula(n, m, rng)
            r = dos_sat(n, cl)
            b = bruta(n, cl)
            total += 1
            sat += b
            dif += (r is not None) != b
            malas += r is not None and not satisface(r, cl)
    print(f"fórmulas al azar, n de 1 a 12: {total} fórmulas ({sat} satisfacibles); decisión distinta de la "
          f"fuerza bruta en {dif}; asignaciones devueltas que no satisfacen: {malas}")
    for r10 in range(2, 31, 2):
        r = r10 / 10
        ok = 0
        for _ in range(200):
            ok += dos_sat(12, formula(12, round(r * 12), rng, p_unit=0)) is not None
        fraccion[r] = ok / 200
    print("fracción satisfacible con n = 12 y sin cláusulas unitarias: "
          + ", ".join(f"m/n = {r:.1f}: {f:.2f}" for r, f in fraccion.items() if r in (0.6, 1.0, 1.6, 3.0)))
    # tiempo
    tiempos = []
    for n in (1000, 3000, 10000, 30000, 100000, 300000):
        cl = formula(n, n, rng)
        mejor = float("inf")
        for _ in range(3):
            t0 = time.perf_counter()
            dos_sat(n, cl)
            mejor = min(mejor, time.perf_counter() - t0)
        ops = [0]
        dos_sat(n, cl, ops)
        tiempos.append((2 * n, mejor, ops[0]))
        print(f"n = m = {n}: {ops[0]} operaciones = {ops[0] / (2 * n):.3f} por unidad de n + m; "
              f"{mejor * 1e3:.1f} ms, {mejor / (2 * n) * 1e9:.0f} ns por unidad de n + m")
    fig2(tiempos, fraccion)
    guardar_salida()
