"""Ejercicio 10 (tema 3, clase 7): Christofides en el TSP asimétrico, paso por paso.

Distancias asimétricas con desigualdad triangular (cuasimétricas): cierre de Floyd-Warshall de pesos al azar en
arcos dirigidos. El árbol y el emparejamiento se calculan con la simetrización m(u,v) = min(d(u,v), d(v,u)).
- Lema 2 con m: w_m(T) <= OPT (se comprueba); con M(u,v) = max(...) falla (ejemplo de 3 ciudades).
- Atajos sobre paseos dirigidos: costo(R) <= costo(W) (se comprueba).
- Lema 4 con m: w_m(M) <= OPT / 2 (se comprueba).
- Circuito euleriano: el circuito no dirigido existe, pero recorrido como paseo dirigido cuesta más que
  w_m(T) + w_m(M); en el ciclo dirigido de n ciudades (adelante 1, atrás L) un sentido del circuito da razón
  min(L, n - 1).
"""
import builtins
import itertools
import math
import os
import random
from functools import lru_cache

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
# Paleta: verde = sentido barato (adelante), rojo = recorrido en el sentido caro, azul = ciudades.
VERDE, ROJO, AZUL, GRIS = "#2e9e5b", "#d64545", "#2f6fdd", "#9aa5b1"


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


def costo(d, gira):
    return sum(d[a][b] for a, b in zip(gira, gira[1:] + gira[:1]))


def costo_paseo(d, W):
    return sum(d[a][b] for a, b in zip(W, W[1:]))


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


def christofides_asim(d):
    """Christofides sobre m = min(d(u,v), d(v,u)); devuelve circuito, recorrido, T, M."""
    n = len(d)
    m = [[min(d[u][v], d[v][u]) for v in range(n)] for u in range(n)]
    T = prim(m)
    grado = [0] * n
    for u, v in T:
        grado[u] += 1
        grado[v] += 1
    impares = [v for v in range(n) if grado[v] % 2 == 1]
    M = emparejamiento_minimo(m, impares)
    circ = euleriano(n, T + list(M))
    return circ, atajos(circ), T, M, m


def cuasimetrica(rng, n):
    d = [[0 if i == j else rng.randint(1, 30) for j in range(n)] for i in range(n)]
    for k in range(n):
        for i in range(n):
            for j in range(n):
                d[i][j] = min(d[i][j], d[i][k] + d[k][j])
    return d


def triangular(d):
    n = len(d)
    return all(d[a][c] <= d[a][b] + d[b][c] for a in range(n) for b in range(n) for c in range(n))


def ciclo_dirigido(n, L):
    """Arcos i -> i+1 de costo 1 e i+1 -> i de costo L; d = caminos más cortos."""
    INF = math.inf
    d = [[0 if i == j else INF for j in range(n)] for i in range(n)]
    for i in range(n):
        d[i][(i + 1) % n] = 1
        d[(i + 1) % n][i] = min(d[(i + 1) % n][i], L)
    for k in range(n):
        for i in range(n):
            for j in range(n):
                d[i][j] = min(d[i][j], d[i][k] + d[k][j])
    return d


def emparejamientos(I):
    if not I:
        yield ()
        return
    for j in range(1, len(I)):
        for resto in emparejamientos(I[1:j] + I[j + 1:]):
            yield ((I[0], I[j]),) + resto


if __name__ == "__main__":
    rng = random.Random(10)
    asim = l2 = l2max = l4 = eul = ata = casos = 0
    for _ in range(400):
        n = rng.randint(4, 9)
        d = cuasimetrica(rng, n)
        assert triangular(d)
        asim += any(d[u][v] != d[v][u] for u in range(n) for v in range(n))
        opt = held_karp(d)
        circ, R, T, M, m = christofides_asim(d)
        wT = sum(m[u][v] for u, v in T)
        wM = sum(m[u][v] for u, v in M)
        Mx = [[max(d[u][v], d[v][u]) for v in range(n)] for u in range(n)]
        wTmax = sum(Mx[u][v] for u, v in prim(Mx))
        l2 += wT <= opt
        l2max += wTmax <= opt
        l4 += wM <= opt / 2
        eul += costo_paseo(d, circ) <= wT + wM
        W = [rng.randrange(n) for _ in range(rng.randint(n, 3 * n))]
        W = list(range(n)) + W
        rng.shuffle(W)
        W.append(W[0])
        if sorted(set(W)) == list(range(n)):
            ata += costo(d, atajos(W)) <= costo_paseo(d, W)
        casos += 1
    print("%d cuasimétricas al azar (n de 4 a 9; %d asimétricas):" % (casos, asim))
    print("  lema 2 con min: w(T) <= OPT en %d; con max: en %d" % (l2, l2max))
    print("  atajos sobre paseos dirigidos al azar: costo(R) <= costo(W) en %d" % ata)
    print("  lema 4 con min: w(M) <= OPT/2 en %d" % l4)
    print("  circuito euleriano recorrido como paseo dirigido: costo <= w(T) + w(M) en %d" % eul)

    d3 = [[0, 1, 2], [2, 0, 1], [1, 2, 0]]
    M3 = [[max(d3[u][v], d3[v][u]) for v in range(3)] for u in range(3)]
    print("3 ciudades, a->b->c->a de 1 y al revés 2: triangular %s; OPT %d; árbol con min %d; árbol con max %d" % (
        triangular(d3), held_karp(d3), sum(min(d3[u][v], d3[v][u]) for u, v in prim(d3)),
        sum(M3[u][v] for u, v in prim(M3))))

    d3b = [[0, 1, 2], [10, 0, 1], [11, 10, 0]]
    circ, R, T, M, m = christofides_asim(d3b)
    print("recta de 3 ciudades (adelante 1, atrás 10): triangular %s; w(T) + w(M) = %d; circuito %s cuesta %d; "
          "al revés %s cuesta %d; OPT %d" % (triangular(d3b), sum(m[u][v] for u, v in T) + sum(m[u][v] for u, v in M),
                                             circ, costo_paseo(d3b, circ), circ[::-1], costo_paseo(d3b, circ[::-1]),
                                             held_karp(d3b)))

    print("ciclo dirigido de n ciudades, adelante 1 y atrás L (OPT = n):")
    filas = []
    for n, L in [(6, 100), (8, 100), (10, 100), (12, 100), (8, 3)]:
        d = ciclo_dirigido(n, L)
        assert triangular(d)
        circ, R, T, M, m = christofides_asim(d)
        c1, c2 = costo(d, R), costo(d, R[::-1])
        opt = held_karp(d)
        filas.append((n, L, opt, c1, c2))
        print("  n = %2d, L = %3d: OPT %d; w(T) + w(M) = %d; recorrido del código %s cuesta %d; el mismo al revés %d; "
              "razón %.2f (min(L, n-1) = %d)" % (n, L, opt, sum(m[u][v] for u, v in T) + sum(m[u][v] for u, v in M),
                                                 R, c1, c2, max(c1, c2) / opt, min(L, n - 1)))

    n = 8
    ang = [math.pi / 2 - 2 * math.pi * i / n for i in range(n)]
    pos = [(math.cos(a), math.sin(a)) for a in ang]
    fig, axs = plt.subplots(1, 2, figsize=(10, 4.8))
    for ax, sentido, col, tit in [(axs[0], 1, VERDE, "Circuito en el sentido barato: costo 8 = OPT"),
                                  (axs[1], -1, ROJO, "Al revés (lo que devuelve el código del capítulo):\ncada paso cuesta min(L, n-1) = 7; "
                                   "costo 56")]:
        for i in range(n):
            a, b = i, (i + sentido) % n
            ax.annotate("", xy=pos[b], xytext=pos[a], arrowprops=dict(arrowstyle="-|>", color=col, lw=2.2,
                                                                      shrinkA=13, shrinkB=13))
        for i, p in enumerate(pos):
            ax.scatter(*p, s=420, color=AZUL, zorder=3)
            ax.text(*p, str(i), color="white", ha="center", va="center", weight="bold", zorder=4)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(tit, fontsize=10)
    fig.suptitle("Ciclo dirigido, n = 8: i → i+1 cuesta 1, i+1 → i cuesta L = 100 (o rodear: 7). "
                 "Con min, T + M es el ciclo no dirigido, de peso 8", fontsize=9.5)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_ciclo_dirigido.png"), dpi=130)
    plt.close(fig)
    guardar_salida()
