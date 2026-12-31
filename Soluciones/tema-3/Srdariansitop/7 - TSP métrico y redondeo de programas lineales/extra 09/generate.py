"""Ejercicio 9 (tema 3, clase 7): doble árbol y Christofides contra held_karp, n = 6..13, 60 entradas por tamaño.

Código copiado del capítulo (held_karp, prim, preorden, doble_arbol, euleriano, emparejamiento_minimo, atajos,
christofides). Puntos al azar del cuadrado unidad, semilla fija. Se imprime peor y promedio por n y la diferencia
de promedios y de peores; se ajusta una recta a la diferencia de promedios contra n.
"""
import builtins
import math
import os
import random
from functools import lru_cache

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
# Paleta: rojo = doble árbol, azul = Christofides; línea llena = peor, discontinua = promedio.
ROJO, AZUL, GRIS = "#d64545", "#2f6fdd", "#9aa5b1"
VECES = 60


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


def prim(d):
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


def doble_arbol(d):
    return preorden(len(d), prim(d))


def euleriano(n, aristas):
    vecinos = [[] for _ in range(n)]
    for k, (u, v) in enumerate(aristas):
        vecinos[u].append((v, k))
        vecinos[v].append((u, k))
    usada, pila, circuito = [False] * len(aristas), [aristas[0][0]], []
    while pila:
        u = pila[-1]
        while vecinos[u] and usada[vecinos[u][-1][1]]:
            vecinos[u].pop()
        if vecinos[u]:
            v, k = vecinos[u].pop()
            usada[k] = True
            pila.append(v)
        else:
            circuito.append(pila.pop())
    assert len(circuito) == len(aristas) + 1
    return circuito[::-1]


def emparejamiento_minimo(d, impares):
    @lru_cache(maxsize=None)
    def mejor(libres):
        if libres == 0:
            return 0.0, ()
        i = (libres & -libres).bit_length() - 1
        opciones = []
        for j in range(i + 1, len(impares)):
            if libres >> j & 1:
                c, M = mejor(libres & ~(1 << i) & ~(1 << j))
                opciones.append((c + d[impares[i]][impares[j]], M + ((impares[i], impares[j]),)))
        return min(opciones)
    return mejor((1 << len(impares)) - 1)[1]


def atajos(circuito):
    visto, gira = set(), []
    for v in circuito:
        if v not in visto:
            visto.add(v)
            gira.append(v)
    return gira


def christofides(d):
    n, T = len(d), prim(d)
    grado = [0] * n
    for u, v in T:
        grado[u] += 1
        grado[v] += 1
    impares = [v for v in range(n) if grado[v] % 2 == 1]
    M = emparejamiento_minimo(d, impares)
    return atajos(euleriano(n, T + list(M)))


if __name__ == "__main__":
    rng = random.Random(9)
    filas = []
    todas_da, todas_ch = [], []
    print("n   doble árbol: peor  prom  | Christofides: peor  prom | dif. prom  dif. peor | Chr. mejor/igual/peor")
    for n in range(6, 14):
        rd, rc = [], []
        gana = [0, 0, 0]
        for _ in range(VECES):
            P = [(rng.random(), rng.random()) for _ in range(n)]
            d = distancias(P)
            opt = held_karp(d)
            g1, g2 = doble_arbol(d), christofides(d)
            assert sorted(g1) == sorted(g2) == list(range(n))
            a, b = costo(d, g1) / opt, costo(d, g2) / opt
            assert opt - 1e-9 <= costo(d, g1) <= 2 * opt + 1e-9 and costo(d, g2) <= 1.5 * opt + 1e-9
            rd.append(a)
            rc.append(b)
            gana[0 if b < a - 1e-12 else (1 if abs(a - b) <= 1e-12 else 2)] += 1
        f = dict(n=n, dw=max(rd), dm=np.mean(rd), cw=max(rc), cm=np.mean(rc), gana=gana)
        filas.append(f)
        todas_da += rd
        todas_ch += rc
        print("%2d        %.3f  %.3f  |          %.3f  %.3f |   %.3f     %.3f   | %d/%d/%d" % (
            n, f["dw"], f["dm"], f["cw"], f["cm"], f["dm"] - f["cm"], f["dw"] - f["cw"], *gana))
    ns = np.array([f["n"] for f in filas])
    dif = np.array([f["dm"] - f["cm"] for f in filas])
    pend, orde = np.polyfit(ns, dif, 1)
    print("recta de mínimos cuadrados de la diferencia de promedios: %.4f + %.4f n" % (orde, pend))
    print("promedio global: doble árbol %.3f, Christofides %.3f; peor global: %.3f y %.3f" % (
        np.mean(todas_da), np.mean(todas_ch), max(todas_da), max(todas_ch)))

    fig, axs = plt.subplots(1, 2, figsize=(12, 4.4))
    ax = axs[0]
    ax.plot(ns, [f["dw"] for f in filas], "o-", color=ROJO, label="doble árbol, peor")
    ax.plot(ns, [f["dm"] for f in filas], "o--", color=ROJO, label="doble árbol, promedio")
    ax.plot(ns, [f["cw"] for f in filas], "s-", color=AZUL, label="Christofides, peor")
    ax.plot(ns, [f["cm"] for f in filas], "s--", color=AZUL, label="Christofides, promedio")
    ax.set_xlabel("n")
    ax.set_ylabel("costo / óptimo")
    ax.set_title("Razón real contra held_karp (%d entradas por n)" % VECES, fontsize=10)
    ax.legend(fontsize=8.5)
    ax.grid(alpha=0.3)
    ax = axs[1]
    ax.plot(ns, dif, "o-", color="#222", label="promedio doble árbol − promedio Christofides")
    ax.plot(ns, [f["dw"] - f["cw"] for f in filas], "^:", color=GRIS, label="peor doble árbol − peor Christofides")
    ax.plot(ns, orde + pend * ns, color="#e08a1e", lw=1, label="recta ajustada: pendiente %.4f" % pend)
    ax.set_xlabel("n")
    ax.set_ylabel("diferencia de razones")
    ax.set_title("¿Crece la diferencia con n?", fontsize=10)
    ax.legend(fontsize=8.5)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_razones.png"), dpi=130)
    plt.close(fig)
    guardar_salida()
