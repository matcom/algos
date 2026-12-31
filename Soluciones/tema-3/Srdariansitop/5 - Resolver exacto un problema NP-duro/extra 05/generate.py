"""Ejercicio 5 (tema 3, clase 5): independiente_max con reglas para grado 0, 1 y 2.

- independiente_max como en la §10: si el grado máximo es <= 2 resuelve caminos y ciclos (lema 5); si no, ramifica en
  un vértice v de grado máximo: max(rec(S - v), 1 + rec(S - N[v])) (lema 6).
- independiente_reglas: lo mismo, pero antes de ramificar aplica (a) grado 0 o 1: meter v; (b) grado 2 con vecinos
  u, w: si u ~ w, meter v; si no, max(1 + rec(S - N[v]), 2 + rec(S - N[u] - N[w])).
- Comprobación de (a) y (b) con fuerza bruta: para cada vértice de grado <= 2 de grafos chicos, existe un máximo
  con la forma que dice el enunciado.
- Las bases: beta de (1, 4), (3, 4), (1, 5), (4, 4) y (4, 4, 5), y las recurrencias C(n) del teorema 7 y D(n) del
  análisis fino; el número de llamadas medido nunca pasa de C(n) ni de D(n).
"""
import builtins
import itertools
import os
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

_SALIDA = []


def print(*a, **k):
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


def guardar_salida():
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")


OUT = os.path.dirname(os.path.abspath(__file__))
# Paleta: verde = capítulo (vector (1, 4)), azul = con reglas (a) y (b), rojo = rama que manda, gris = guías.
VERDE, AZUL, ROJO, GRIS, NARANJA = "#2e9e5b", "#2f6fdd", "#d64545", "#9aa5b1", "#e08a1e"


def vecinos(n, aristas):
    g = [0] * n
    for a, b in aristas:
        g[a] |= 1 << b
        g[b] |= 1 << a
    return g


def caminos_y_ciclos(S, g):
    """Lema 5: con grados <= 2, cada componente es un camino (ceil(c/2)) o un ciclo (floor(c/2))."""
    total = 0
    while S:
        v = (S & -S).bit_length() - 1
        comp, pila = 0, [v]
        comp |= 1 << v
        while pila:
            x = pila.pop()
            nuevos = g[x] & S & ~comp
            comp |= nuevos
            while nuevos:
                y = (nuevos & -nuevos).bit_length() - 1
                nuevos &= nuevos - 1
                pila.append(y)
        c = bin(comp).count("1")
        e = sum(bin(g[x] & comp).count("1") for x in range(len(g)) if comp >> x & 1) // 2
        total += c // 2 if e == c else (c + 1) // 2
        S &= ~comp
    return total


def independiente_max(n, aristas, reglas=False):
    g = vecinos(n, aristas)
    llamadas = [0]

    def rec(S):
        llamadas[0] += 1
        grados = {x: bin(g[x] & S).count("1") for x in range(n) if S >> x & 1}
        if not grados:
            return 0
        v = max(grados, key=lambda x: grados[x])
        if grados[v] <= 2:
            return caminos_y_ciclos(S, g)
        if reglas:
            bajo = [x for x in grados if grados[x] <= 1]
            if bajo:                                   # (a)
                x = bajo[0]
                return 1 + rec(S & ~(g[x] | 1 << x))
            dos = [x for x in grados if grados[x] == 2]
            if dos:                                    # (b)
                x = dos[0]
                N = g[x] & S
                u = (N & -N).bit_length() - 1
                w = (N & ~(1 << u)).bit_length() - 1
                con_x = 1 + rec(S & ~(N | 1 << x))
                if g[u] >> w & 1:
                    return con_x
                return max(con_x, 2 + rec(S & ~(g[u] | g[w] | 1 << u | 1 << w)))
        sin_v = rec(S & ~(1 << v))
        con_v = 1 + rec(S & ~(g[v] | 1 << v))           # lema 6
        return max(sin_v, con_v)

    return rec((1 << n) - 1), llamadas[0]


def bruta(n, aristas):
    g = vecinos(n, aristas)
    mejor = 0
    for S in range(1 << n):
        if all(not (g[x] & S) for x in range(n) if S >> x & 1):
            mejor = max(mejor, bin(S).count("1"))
    return mejor


def maximos(n, aristas):
    g = vecinos(n, aristas)
    indep = [S for S in range(1 << n) if all(not (g[x] & S) for x in range(n) if S >> x & 1)]
    a = max(bin(S).count("1") for S in indep)
    return [S for S in indep if bin(S).count("1") == a], g


def grafo_azar(rng, n, p):
    return [(a, b) for a in range(n) for b in range(a + 1, n) if rng.random() < p]


def regular(rng, n, d):
    """Grafo d-regular simple al azar (modelo de configuración con reintentos)."""
    while True:
        puntos = [x for x in range(n) for _ in range(d)]
        rng.shuffle(puntos)
        A = set()
        ok = True
        for i in range(0, len(puntos), 2):
            a, b = sorted((puntos[i], puntos[i + 1]))
            if a == b or (a, b) in A:
                ok = False
                break
            A.add((a, b))
        if ok:
            return sorted(A)


def comprobar_reglas():
    rng = random.Random(0)
    casos = {"grado 0": 0, "grado 1": 0, "grado 2 adyacentes": 0, "grado 2 no adyacentes": 0}
    fallos = dict.fromkeys(casos, 0)
    for _ in range(1500):
        n = rng.randint(1, 9)
        A = grafo_azar(rng, n, rng.choice([0.2, 0.35, 0.5]))
        M, g = maximos(n, A)
        for v in range(n):
            d = bin(g[v]).count("1")
            if d <= 1:
                clave = "grado %d" % d
                casos[clave] += 1
                fallos[clave] += not any(S >> v & 1 for S in M)
            elif d == 2:
                N = g[v]
                u = (N & -N).bit_length() - 1
                w = (N & ~(1 << u)).bit_length() - 1
                if g[u] >> w & 1:
                    clave = "grado 2 adyacentes"
                    ok = any(S >> v & 1 for S in M)
                else:
                    clave = "grado 2 no adyacentes"
                    ok = any((S >> v & 1) or (S >> u & 1 and S >> w & 1) for S in M)
                casos[clave] += 1
                fallos[clave] += not ok
    print("Reglas (a) y (b) contra la fuerza bruta, 1500 grafos con n <= 9:")
    for k in casos:
        print("  %s: %d vértices revisados, %d sin un máximo de la forma pedida" % (k, casos[k], fallos[k]))
    # ¿hace falta el "o"? casos de grado 2 no adyacente donde ningún máximo contiene a v
    sin_v = 0
    for _ in range(1500):
        n = rng.randint(3, 9)
        A = grafo_azar(rng, n, 0.4)
        M, g = maximos(n, A)
        for v in range(n):
            if bin(g[v]).count("1") == 2:
                N = g[v]
                u = (N & -N).bit_length() - 1
                w = (N & ~(1 << u)).bit_length() - 1
                if not (g[u] >> w & 1) and not any(S >> v & 1 for S in M):
                    sin_v += 1
    print("  grado 2 no adyacentes donde ningún máximo contiene a v (hace falta la segunda rama):", sin_v)
    M, _ = maximos(3, [(0, 1), (1, 2)])          # camino u=0 - v=1 - w=2
    print("  ejemplo: el camino u - v - w tiene como máximos", [[x for x in range(3) if S >> x & 1] for S in M],
          "(u = 0, v = 1, w = 2): ninguno contiene a v")


def beta(*vec, tol=1e-13):
    f = lambda x: sum(x ** -a for a in vec) - 1
    lo, hi = 1.0, 3.0
    while hi - lo > tol:
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if f(mid) > 0 else (lo, mid)
    return hi


def cotas(N):
    C = [1, 1, 1, 1]
    for n in range(4, N + 1):
        C.append(1 + C[n - 1] + C[n - 4])
    D = [1, 1, 1, 1]
    at = lambda m: D[max(m, 0)]
    for n in range(4, N + 1):
        D.append(max(1 + at(n - 1) + at(n - 5),            # grado >= 4: vector (1, 5)
                     2 + 2 * at(n - 4) + at(n - 5),        # 3-regular: v, luego regla (b) en G - v: (4, 4, 5)
                     1 + at(n - 3) + at(n - 4),            # regla (b), u y w no adyacentes: (3, 4)
                     1 + at(n - 1)))                       # reglas sin ramificar
    return C, D


def informe_bases():
    for vec in [(1, 4), (3, 4), (1, 5), (4, 4), (4, 4, 5)]:
        print("vector %s: beta = %.6f" % (vec, beta(*vec)))
    C, D = cotas(200)
    print("C(200)/C(199) = %.6f (teorema 7);  D(200)/D(199) = %.6f (análisis fino)" % (C[200] / C[199], D[200] / D[199]))


def medir():
    rng = random.Random(7)
    C, D = cotas(80)
    # correctitud en grafos chicos
    malos = 0
    for _ in range(600):
        n = rng.randint(1, 13)
        A = grafo_azar(rng, n, rng.choice([0.15, 0.3, 0.5]))
        b = bruta(n, A)
        r0, _ = independiente_max(n, A)
        r1, _ = independiente_max(n, A, reglas=True)
        malos += (r0 != b) + (r1 != b)
    print("600 grafos con n <= 13: respuestas distintas de la fuerza bruta:", malos)
    filas = []
    print("familia | n | llamadas capítulo (peor de 5) | llamadas con reglas (peor de 5) | C(n) | D(n)")
    for fam in ("3-regular", "azar grado medio 4"):
        for n in range(10, 51, 8):
            p0 = p1 = 0
            for _ in range(5):
                A = regular(rng, n, 3) if fam == "3-regular" else grafo_azar(rng, n, 4 / (n - 1))
                r0, c0 = independiente_max(n, A)
                r1, c1 = independiente_max(n, A, reglas=True)
                assert r0 == r1 and c0 <= C[n] and c1 <= D[n]
                p0, p1 = max(p0, c0), max(p1, c1)
            filas.append((fam, n, p0, p1))
            print("%s | %d | %d | %d | %d | %d" % (fam, n, p0, p1, C[n], D[n]))
    return filas


def fig1():
    """Las reglas (a) y (b) en dibujos: qué se mete y qué se borra en cada rama."""
    fig, axs = plt.subplots(1, 4, figsize=(14, 3.6))
    casos = [
        ("(a) grado 1: meter v", {"v": (0, 0), "u": (1, 0), "x": (2, 0.6), "y": (2, -0.6)},
         [("v", "u"), ("u", "x"), ("u", "y")], [{"v"}], [{"v", "u"}]),
        ("(b) u ~ w: meter v", {"v": (0, 0), "u": (1, 0.6), "w": (1, -0.6), "x": (2, 0.6), "y": (2, -0.6)},
         [("v", "u"), ("v", "w"), ("u", "w"), ("u", "x"), ("w", "y")], [{"v"}], [{"v", "u", "w"}]),
        ("(b) u ≁ w, rama 1: meter v", {"v": (0, 0), "u": (1, 0.6), "w": (1, -0.6), "x": (2, 0.6), "y": (2, -0.6),
                                        "z": (2, 0)},
         [("v", "u"), ("v", "w"), ("u", "x"), ("w", "y"), ("u", "z"), ("w", "z")], [{"v"}], [{"v", "u", "w"}]),
        ("(b) u ≁ w, rama 2: meter u y w", {"v": (0, 0), "u": (1, 0.6), "w": (1, -0.6), "x": (2, 0.6),
                                            "y": (2, -0.6), "z": (2, 0)},
         [("v", "u"), ("v", "w"), ("u", "x"), ("w", "y"), ("u", "z"), ("w", "z")], [{"u", "w"}],
         [{"v", "u", "w", "x", "y", "z"}]),
    ]
    for ax, (tit, pos, ar, metidos, borrados) in zip(axs, casos):
        met, bor = metidos[0], borrados[0]
        for a, b in ar:
            col = GRIS if (a in bor or b in bor) else "black"
            ax.plot([pos[a][0], pos[b][0]], [pos[a][1], pos[b][1]], color=col, lw=1.5,
                    ls=":" if col == GRIS else "-")
        for x, (px, py) in pos.items():
            ec = ROJO if x in met else (GRIS if x in bor else "black")
            fc = "#fde2e2" if x in met else "white"
            ax.scatter(px, py, s=600, fc=fc, ec=ec, lw=2, zorder=3)
            ax.text(px, py, x, ha="center", va="center", fontsize=11, zorder=4)
        ax.text(2.6, 0, "…", fontsize=16, va="center", color=GRIS)
        ax.set_title(tit + "\nse borran %d vértices" % len(bor), fontsize=9.5)
        ax.set_xlim(-0.5, 3)
        ax.set_ylim(-1.1, 1.1)
        ax.axis("off")
    fig.text(0.5, 0.02, "rojo: entra al conjunto   gris punteado: se borra (el vértice metido y sus vecinos)   "
             "en la rama 2, con grado mínimo 2, se borran al menos 4", ha="center", fontsize=9)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(os.path.join(OUT, "fig1_reglas.png"), dpi=130)
    plt.close(fig)


def fig2():
    fig, ax = plt.subplots(figsize=(7.5, 4.3))
    vecs = [(1, 4), (3, 4), (1, 5), (4, 4, 5), (4, 4)]
    nombres = ["(1, 4): grado 3\n(teorema 7)", "(3, 4): regla (b)", "(1, 5): grado ≥ 4", "(4, 4, 5): 3-regular\n+ regla (b)",
               "(4, 4): 3-regular,\nu ~ w"]
    bs = [beta(*v) for v in vecs]
    cols = [ROJO, AZUL, NARANJA, AZUL, AZUL]
    ax.barh(range(len(vecs)), [b - 1 for b in bs], left=1, color=cols)
    for i, b in enumerate(bs):
        ax.text(b + 0.004, i, "%.4f" % b, va="center", fontsize=9)
    ax.set_yticks(range(len(vecs)))
    ax.set_yticklabels(nombres, fontsize=8.5)
    ax.invert_yaxis()
    ax.set_xlim(1, 1.45)
    ax.set_xlabel("base β (menos es mejor)")
    ax.set_title("La base del algoritmo es la mayor de sus reglas", fontsize=10)
    ax.grid(alpha=0.3, axis="x")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_bases.png"), dpi=130)
    plt.close(fig)


def fig3(filas):
    C, D = cotas(50)
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.3), sharey=True)
    for ax, fam in zip(axs, ("3-regular", "azar grado medio 4")):
        fs = [f for f in filas if f[0] == fam]
        ns = [f[1] for f in fs]
        ax.semilogy(ns, [f[2] for f in fs], "o-", color=VERDE, label="capítulo (peor de 5)")
        ax.semilogy(ns, [f[3] for f in fs], "s-", color=AZUL, label="con reglas (a) y (b) (peor de 5)")
        nn = np.arange(10, 51)
        ax.semilogy(nn, [C[n] for n in nn], color=VERDE, ls="--", lw=1, label="C(n), base 1.3803")
        ax.semilogy(nn, [D[n] for n in nn], color=AZUL, ls="--", lw=1, label="D(n), base 1.3247")
        ax.set_title(fam, fontsize=10)
        ax.set_xlabel("n")
        ax.grid(alpha=0.3, which="both")
        ax.legend(fontsize=8)
    axs[0].set_ylabel("llamadas a rec")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_llamadas.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    comprobar_reglas()
    informe_bases()
    filas = medir()
    fig1()
    fig2()
    fig3(filas)
    guardar_salida()
