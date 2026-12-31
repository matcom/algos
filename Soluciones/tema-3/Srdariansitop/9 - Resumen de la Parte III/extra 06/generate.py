"""Ejercicio 6 (tema 3, clase 9): Christofides sobre la métrica de caminos más cortos d*.

- (a) d* (Floyd-Warshall) es métrica: se comprueba en instancias al azar.
- (b) Entrada de 4 ciudades: todas las distancias valen 1 salvo d(1, 3) = L. Se enumeran todas las ejecuciones
  que Christofides permite con empates (árboles mínimos, emparejamientos mínimos, circuitos eulerianos) y se
  mide el recorrido con d. La familia en L da razón (3 + L)/4.
- (c) Expandiendo cada salto del recorrido por su camino más corto sale un paseo cerrado de costo d*(gira);
  el paseo cerrado óptimo vale el óptimo del TSP con d*. Se comprueba la razón 3/2 en instancias al azar.
"""
import builtins
import itertools
import math
import os
import random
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
# Paleta: azul = recorrido óptimo / bueno, rojo = recorrido malo y la arista cara, gris = otras aristas.
AZUL, ROJO, GRIS = "#2f6fdd", "#d64545", "#9aa5b1"


def floyd(d):
    n = len(d)
    D = [r[:] for r in d]
    sig = [[j for j in range(n)] for _ in range(n)]
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if D[i][k] + D[k][j] < D[i][j]:
                    D[i][j] = D[i][k] + D[k][j]
                    sig[i][j] = sig[i][k]
    return D, sig


def camino(sig, u, v):
    c = [u]
    while u != v:
        u = sig[u][v]
        c.append(u)
    return c


def arboles(n):
    E = list(itertools.combinations(range(n), 2))
    for T in itertools.combinations(E, n - 1):
        p = list(range(n))

        def f(x):
            while p[x] != x:
                x = p[x]
            return x
        ok = True
        for u, v in T:
            a, b = f(u), f(v)
            if a == b:
                ok = False
                break
            p[a] = b
        if ok:
            yield list(T)


def emparejamientos(I):
    if not I:
        yield []
        return
    a = I[0]
    for j in range(1, len(I)):
        for M in emparejamientos(I[1:j] + I[j + 1:]):
            yield [(a, I[j])] + M


def eulerianos(aristas):
    m = len(aristas)
    res = []

    def rec(u, usadas, cam):
        if len(cam) == m + 1:
            if cam[-1] == cam[0]:
                res.append(cam[:])
            return
        for k, (a, b) in enumerate(aristas):
            if k not in usadas and u in (a, b):
                w = b if a == u else a
                usadas.add(k)
                cam.append(w)
                rec(w, usadas, cam)
                cam.pop()
                usadas.discard(k)

    for s in sorted({u for e in aristas for u in e}):
        rec(s, set(), [s])
    return res


def atajos(circuito):  # capítulo 22, §7
    visto, gira = set(), []
    for v in circuito:
        if v not in visto:
            visto.add(v)
            gira.append(v)
    return gira


def costo(d, g):
    return sum(d[g[i]][g[(i + 1) % len(g)]] for i in range(len(g)))


def opt_tsp(d):
    n = len(d)
    return min(costo(d, (0,) + p) for p in itertools.permutations(range(1, n)))


def ejecuciones(d, D):
    """Todas las ejecuciones de Christofides sobre D que permiten los empates."""
    n = len(d)
    trees = list(arboles(n))
    w = lambda T: sum(D[u][v] for u, v in T)
    mw = min(map(w, trees))
    salida = []
    for T in trees:
        if w(T) != mw:
            continue
        g = [0] * n
        for u, v in T:
            g[u] += 1
            g[v] += 1
        I = [v for v in range(n) if g[v] % 2]
        Ms = list(emparejamientos(I))
        cm = min(sum(D[u][v] for u, v in M) for M in Ms)
        for M in Ms:
            if sum(D[u][v] for u, v in M) != cm:
                continue
            for c in eulerianos(T + M):
                salida.append((T, M, c, atajos(c)))
    return salida, mw


def christofides_cualquiera(d, D):
    """Una ejecución (la primera de la enumeración) para la prueba de (c)."""
    ej, _ = ejecuciones(d, D)
    return ej[0][3]


if __name__ == "__main__":
    rng = random.Random(6)
    # (a)
    malos = 0
    for _ in range(300):
        n = rng.randint(3, 7)
        d = [[0] * n for _ in range(n)]
        for i, j in itertools.combinations(range(n), 2):
            d[i][j] = d[j][i] = rng.randint(1, 30)
        D, _ = floyd(d)
        sim = all(D[i][j] == D[j][i] for i in range(n) for j in range(n))
        cero = all((D[i][j] == 0) == (i == j) for i in range(n) for j in range(n))
        tri = all(D[i][k] <= D[i][j] + D[j][k] for i in range(n) for j in range(n) for k in range(n))
        malos += not (sim and cero and tri)
    print("(a) 300 instancias al azar: d* no es métrica en %d" % malos)

    # (b)
    L = 10
    d = [[0, 1, 1, 1], [1, 0, 1, L], [1, 1, 0, 1], [1, L, 1, 0]]
    D, sig = floyd(d)
    o = opt_tsp(d)
    print("(b) d = %s; d* = %s; óptimo con d = %d (recorrido 0 1 2 3)" % (d, D, o))
    ej, mw = ejecuciones(d, D)
    costos = [costo(d, t) for *_, t in ej]
    print("    árbol mínimo con d*: peso %d; ejecuciones permitidas: %d; costos con d de sus recorridos: %s" % (
        mw, len(ej), sorted(set(costos))))
    print("    ejecuciones con recorrido de costo > 3/2 OPT = %s: %d" % (Fraction(3, 2) * o,
                                                                    sum(c > Fraction(3, 2) * o for c in costos)))
    T, M, c, t = next(e for e in ej if e[0] == [(0, 1), (0, 2), (0, 3)] and e[1] == [(0, 1), (2, 3)]
                      and e[2] == [0, 1, 0, 3, 2, 0])
    print("    la ejecución elegida: árbol %s (estrella en 0), impares %s, emparejamiento %s, circuito %s, "
          "atajos %s" % (T, [v for v in range(4) if sum(v in e for e in T) % 2], M, c, t))
    print("    costo con d* = %d (<= 3/2 OPT* = %s); costo con d = %d = %s OPT" % (
        costo(D, t), Fraction(3, 2) * opt_tsp(D), costo(d, t), Fraction(costo(d, t), o)))
    for LL in [10, 100, 1000]:
        dd = [[0, 1, 1, 1], [1, 0, 1, LL], [1, 1, 0, 1], [1, LL, 1, 0]]
        print("    L = %4d: misma ejecución, recorrido 0 1 3 2 cuesta %d con d, óptimo %d, razón %s" % (
            LL, costo(dd, [0, 1, 3, 2]), opt_tsp(dd), Fraction(costo(dd, [0, 1, 3, 2]), opt_tsp(dd))))
    paseo = [0]
    for i in range(4):
        paseo += camino(sig, t[i], t[(i + 1) % 4])[1:]
    print("(c) el mismo recorrido, expandido por caminos más cortos: paseo %s, costo con d = %d" % (
        paseo, sum(d[paseo[i]][paseo[i + 1]] for i in range(len(paseo) - 1))))

    # (c) al azar
    peor, viol = Fraction(0), 0
    for _ in range(200):
        n = rng.randint(4, 6)
        d = [[0] * n for _ in range(n)]
        for i, j in itertools.combinations(range(n), 2):
            d[i][j] = d[j][i] = rng.choice([1, 2, 3, 5, 20, 50])
        D, sig = floyd(d)
        ej, _ = ejecuciones(d, D)
        opt_paseo = opt_tsp(D)
        for *_, t in ej[:40]:
            p = [t[0]]
            for i in range(n):
                p += camino(sig, t[i], t[(i + 1) % n])[1:]
            cp = sum(d[p[i]][p[i + 1]] for i in range(len(p) - 1))
            assert cp == costo(D, t) and set(p) == set(range(n))
            viol += cp > Fraction(3, 2) * opt_paseo
            peor = max(peor, Fraction(cp, opt_paseo))
    print("    200 instancias al azar (n de 4 a 6, hasta 40 ejecuciones cada una): paseo expandido <= 3/2 OPT_paseo "
          "violado %d veces; peor razón %.3f" % (viol, float(peor)))

    # figura
    pos = [(0, 0), (-1, 1), (0, 2), (1, 1)]
    d = [[0, 1, 1, 1], [1, 0, 1, L], [1, 1, 0, 1], [1, L, 1, 0]]
    fig, axs = plt.subplots(1, 3, figsize=(12, 4.6))
    paneles = [("instancia: todo 1, salvo d(1,3) = %d" % L, None, None),
               ("Christofides con d*: árbol + emparejamiento", T + M, None),
               ("recorrido 0 1 3 2: %d con d (óptimo %d)" % (costo(d, [0, 1, 3, 2]), o), None, [0, 1, 3, 2])]
    for ax, (tit, multi, gira) in zip(axs, paneles):
        for i, j in itertools.combinations(range(4), 2):
            ax.plot([pos[i][0], pos[j][0]], [pos[i][1], pos[j][1]], color=ROJO if d[i][j] > 1 else GRIS,
                    lw=1, ls="--" if d[i][j] > 1 else "-", alpha=0.6, zorder=1)
        if multi:
            usados = {}
            for u, v in multi:
                k = usados.get((u, v), 0)
                usados[(u, v)] = k + 1
                off = 0.06 * k
                ax.plot([pos[u][0] + off, pos[v][0] + off], [pos[u][1] + off, pos[v][1] + off], color=AZUL, lw=2.5,
                        zorder=2)
        if gira:
            for i in range(4):
                u, v = gira[i], gira[(i + 1) % 4]
                ax.annotate("", xy=pos[v], xytext=pos[u],
                            arrowprops=dict(arrowstyle="->", color=ROJO if d[u][v] > 1 else AZUL, lw=2.2,
                                            shrinkA=14, shrinkB=14))
        for v, (x, y) in enumerate(pos):
            ax.scatter([x], [y], s=480, color="white", edgecolor="#222", zorder=3)
            ax.text(x, y, str(v), ha="center", va="center", zorder=4)
        ax.text(0, 1.05, "%d" % L, color=ROJO, ha="center", fontsize=9)
        ax.set_title(tit, fontsize=9.5)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_xlim(-1.4, 1.4)
        ax.set_ylim(-0.4, 2.4)
    fig.tight_layout()
    fig.subplots_adjust(top=0.88)
    fig.savefig(os.path.join(OUT, "fig1_christofides_dstar.png"), dpi=130)
    plt.close(fig)
    guardar_salida()
