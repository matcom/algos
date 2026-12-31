"""Ejercicio 4 (tema 3, clase 7): Christofides a mano sobre las seis ciudades del ejercicio 1.

- Árbol de Prim, grados, impares, los tres emparejamientos perfectos posibles y sus costos.
- Hierholzer desde a tomando siempre el vecino alfabéticamente menor por una arista no usada (con pila, como el
  capítulo: cuando un vértice se queda sin aristas, pasa al circuito). Traza de la pila.
- Atajos y costo; comparación con el doble árbol del ejercicio 1 y con held_karp.
- Todos los circuitos eulerianos desde a del multigrafo y los recorridos distintos que dan sus atajos.
- Lo que da el código del capítulo (christofides_pasos) sobre la misma entrada.
"""
import builtins
import itertools
import math
import os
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
# Paleta: verde = árbol, naranja = emparejamiento, rojo = recorrido, azul = ciudades, gris = atajos.
VERDE, NARANJA, ROJO, AZUL, GRIS = "#2e9e5b", "#e08a1e", "#d64545", "#2f6fdd", "#9aa5b1"
NOM = "abcdef"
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


def christofides_pasos(d):
    n, T = len(d), prim(d)
    grado = [0] * n
    for u, v in T:
        grado[u] += 1
        grado[v] += 1
    impares = [v for v in range(n) if grado[v] % 2 == 1]
    M = emparejamiento_minimo(d, impares)
    return atajos(euleriano(n, T + list(M))), T, impares, M


def emparejamientos(I):
    if not I:
        yield ()
        return
    for j in range(1, len(I)):
        for resto in emparejamientos(I[1:j] + I[j + 1:]):
            yield ((I[0], I[j]),) + resto


def hierholzer_alfabetico(n, aristas, inicio):
    """Pila: desde el tope, toma la arista no usada hacia el vecino alfabéticamente menor."""
    usada = [False] * len(aristas)
    pila, circuito, traza = [inicio], [], []
    while pila:
        u = pila[-1]
        cand = sorted((v if a == u else a, k) for k, (a, v) in enumerate(aristas) if not usada[k] and u in (a, v))
        if cand:
            v, k = cand[0]
            usada[k] = True
            pila.append(v)
            traza.append("avanza %s%s" % (NOM[u], NOM[v]))
        else:
            circuito.append(pila.pop())
            traza.append("%s sin aristas: al circuito" % NOM[u])
    return circuito[::-1], traza


def todos_eulerianos(aristas, inicio):
    res = []

    def rec(u, usadas, camino):
        if len(usadas) == len(aristas):
            if u == inicio:
                res.append(list(camino))
            return
        for k, (a, b) in enumerate(aristas):
            if k not in usadas and u in (a, b):
                v = b if a == u else a
                usadas.add(k)
                camino.append(v)
                rec(v, usadas, camino)
                camino.pop()
                usadas.discard(k)

    rec(inicio, set(), [inicio])
    return res


def s(l):
    return "".join(NOM[v] for v in l)


def raizs(u, v):
    q = (P[u][0] - P[v][0]) ** 2 + (P[u][1] - P[v][1]) ** 2
    r = math.isqrt(q)
    return str(r) if r * r == q else "√%d" % q


if __name__ == "__main__":
    d = distancias(P)
    T = prim(d)
    grado = [0] * 6
    for u, v in T:
        grado[u] += 1
        grado[v] += 1
    I = [v for v in range(6) if grado[v] % 2]
    print("árbol:", ", ".join(s(e) for e in T), "; peso %.4f" % sum(d[u][v] for u, v in T))
    print("grados:", ", ".join("%s:%d" % (NOM[v], grado[v]) for v in range(6)), "; impares:", s(I))
    for m in emparejamientos(I):
        print("  emparejamiento %s: %s = %.4f" % (" + ".join(s(e) for e in m),
                                                  " + ".join(raizs(*e) for e in m), sum(d[u][v] for u, v in m)))
    M = emparejamiento_minimo(d, I)
    print("mínimo:", ", ".join(s(e) for e in M), "%.4f" % sum(d[u][v] for u, v in M))
    multi = T + list(M)
    circ, traza = hierholzer_alfabetico(6, multi, 0)
    print("Hierholzer desde a (vecino alfabético):")
    for t in traza:
        print("  " + t)
    R = atajos(circ)
    cR = costo(d, R)
    print("circuito euleriano %s (costo %.4f = w(T) + w(M)); atajos -> %s, costo %.4f" % (
        s(circ), sum(d[u][v] for u, v in multi), s(R), cR))
    opt = held_karp(d)
    print("doble árbol (ejercicio 1): adcbfe 25.9904 ; óptimo %.4f ; razón Christofides %.4f ; cota 3/2 OPT = %.4f" % (
        opt, cR / opt, 1.5 * opt))
    todos = todos_eulerianos(multi, 0)
    giras = {}
    for c in todos:
        g = tuple(atajos(c))
        giras.setdefault(g, []).append(c)
    print("%d circuitos eulerianos desde a; recorridos distintos después de atajos: %d" % (len(todos), len(giras)))
    for g, cs in sorted(giras.items(), key=lambda x: costo(d, list(x[0]))):
        print("  %s costo %.4f (de %d circuitos, p. ej. %s)" % (s(g), costo(d, list(g)), len(cs), s(cs[0])))
    gc, _, _, _ = christofides_pasos(d)
    print("código del capítulo (christofides_pasos): %s, costo %.4f" % (s(gc), costo(d, gc)))

    otro = [0, 1, 2, 3, 5, 4, 3, 0]
    Ro = atajos(otro)
    fig, axs = plt.subplots(1, 3, figsize=(14, 4.6))
    for ax in axs:
        for i, (x, y) in enumerate(P):
            ax.scatter(x, y, s=380, color=AZUL, zorder=3, ec="black" if i in I else AZUL, lw=2.5 if i in I else 0)
            ax.text(x, y, NOM[i], color="white", ha="center", va="center", weight="bold", zorder=4)
        ax.set_aspect("equal")
        ax.set_xlim(-1, 9)
        ax.set_ylim(-1, 7)
        ax.grid(alpha=0.2)
    for u, v in T:
        axs[0].plot(*zip(P[u], P[v]), color=VERDE, lw=3)
    for u, v in M:
        axs[0].plot(*zip(P[u], P[v]), color=NARANJA, lw=3, ls="--")
    axs[0].set_title("Árbol (verde), impares a, b, d, e (borde negro)\nemparejamiento mínimo ab + de (naranja) = %.3f"
                     % sum(d[u][v] for u, v in M), fontsize=10)
    arbol = {frozenset(e) for e in multi}
    for ax, gira, tit in [(axs[1], R, "Hierholzer alfabético: %s\n→ atajos %s, costo %.3f" % (s(circ), s(R), cR)),
                          (axs[2], Ro, "Otro circuito: %s\n→ atajos %s, costo %.3f (óptimo)" % (s(otro), s(Ro), costo(d, Ro)))]:
        for a, b in zip(gira, gira[1:] + gira[:1]):
            es = frozenset((a, b)) in arbol
            ax.annotate("", xy=P[b], xytext=P[a], arrowprops=dict(arrowstyle="-|>", color=ROJO if es else GRIS, lw=2.2,
                                                                  shrinkA=12, shrinkB=12, ls="-" if es else "--"))
        ax.set_title(tit, fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_christofides.png"), dpi=130)
    plt.close(fig)
    guardar_salida()
