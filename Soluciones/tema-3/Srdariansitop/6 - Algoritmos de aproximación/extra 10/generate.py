"""Ejercicio 10 (tema 3, clase 6): bases de ambulancias en 60 policlínicas.

Ciudad sintética: cuadrícula de 15 x 15 esquinas, cada cuadra con un tiempo de 1 a 3 minutos; 60 esquinas al
azar son las policlínicas. Tiempos = caminos más cortos (Dijkstra) entre policlínicas.

(a) Set cover: U = policlínicas, S_j = {i : t(j -> i) <= 10}. Goloso de la §10 con costos 1 contra el óptimo
    exacto (ramificación y poda). También la variante "radio doble": elegir una policlínica sin cubrir, ponerle
    base y cubrir todo a <= 20 min; usa a lo sumo OPT(10) bases (desigualdad triangular).
(b) k-center con k = 6: el más lejano contra el óptimo exacto (búsqueda binaria sobre los radios + set cover
    exacto con a lo sumo 6 conjuntos).
Hipótesis del teorema 6: se comprueba simetría y desigualdad triangular de los tiempos. Después se ponen calles de
un solo sentido (40 % de las cuadras) y se repite: se pierde la simetría, el más lejano se aplica con
t(base -> policlínica), y se compara con la simetrización max(t(u, v), t(v, u)).
"""
import builtins
import heapq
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
# Paleta: gris = calles, azul = policlínicas, rojo = bases del algoritmo, verde = bases óptimas, naranja = sentido único.
GRIS, AZUL, ROJO, VERDE, NARANJA = "#c9d1d9", "#2f6fdd", "#d64545", "#2e9e5b", "#e08a1e"
LADO, NPOL, UMBRAL, K = 15, 60, 10, 6


def ciudad(rng, p_unico=0.0):
    """Devuelve (adyacencia dirigida, aristas con sentido) de la cuadrícula."""
    ady = {(x, y): [] for x in range(LADO) for y in range(LADO)}
    calles = []
    for x in range(LADO):
        for y in range(LADO):
            for dx, dy in ((1, 0), (0, 1)):
                u, v = (x, y), (x + dx, y + dy)
                if v not in ady:
                    continue
                w = rng.randint(1, 3)
                if rng.random() < p_unico:
                    if rng.random() < 0.5:
                        u, v = v, u
                    ady[u].append((v, w))
                    calles.append((u, v, w, True))
                else:
                    ady[u].append((v, w))
                    ady[v].append((u, w))
                    calles.append((u, v, w, False))
    return ady, calles


def dijkstra(ady, s):
    dist = {s: 0}
    pq = [(0, s)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        for v, w in ady[u]:
            if d + w < dist.get(v, math.inf):
                dist[v] = d + w
                heapq.heappush(pq, (d + w, v))
    return dist


def tiempos(ady, pol):
    t = []
    for p in pol:
        dist = dijkstra(ady, p)
        if len(dist) < len(ady):
            return None                                     # no fuertemente conexa
        t.append([dist[q] for q in pol])
    return t


# ---------- set cover ----------
def cubre(t, r):
    """S_j = policlínicas a <= r minutos desde la base j (sentido base -> policlínica), como máscaras."""
    n = len(t)
    return [sum(1 << i for i in range(n) if t[j][i] <= r) for j in range(n)]


def set_cover_goloso(n, S):
    falta, eleg = (1 << n) - 1, []
    while falta:
        j = max(range(len(S)), key=lambda j: (bin(S[j] & falta).count("1"), -j))
        eleg.append(j)
        falta &= ~S[j]
    return eleg


def set_cover_exacto(n, S, limite=None):
    todos = (1 << n) - 1
    mejor = [limite + 1 if limite is not None else n + 1]
    sol = [None]
    maxs = max(bin(s).count("1") for s in S)
    quien = [[j for j in range(len(S)) if S[j] >> i & 1] for i in range(n)]

    def rec(cub, eleg):
        if cub == todos:
            if len(eleg) < mejor[0]:
                mejor[0], sol[0] = len(eleg), list(eleg)
            return
        falta = todos & ~cub
        if len(eleg) + -(-bin(falta).count("1") // maxs) >= mejor[0]:
            return
        e = min((i for i in range(n) if falta >> i & 1), key=lambda i: len(quien[i]))
        for j in sorted(quien[e], key=lambda j: -bin(S[j] & falta).count("1")):
            eleg.append(j)
            rec(cub | S[j], eleg)
            eleg.pop()

    rec(0, [])
    return sol[0]


def radio_doble(t, r):
    n = len(t)
    falta, eleg = set(range(n)), []
    while falta:
        p = min(falta)
        eleg.append(p)
        falta -= {i for i in range(n) if t[p][i] <= 2 * r}
    return eleg


# ---------- k-center ----------
def mas_lejano(t, k):
    n = len(t)
    C = [0]
    while len(C) < k:
        C.append(max(range(n), key=lambda j: min(t[c][j] for c in C)))
    return C


def radio(t, C):
    return max(min(t[c][p] for c in C) for p in range(len(t)))


def radio_optimo(t, k):
    n = len(t)
    cand = sorted({t[i][j] for i in range(n) for j in range(n)})
    lo, hi = 0, len(cand) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if set_cover_exacto(n, cubre(t, cand[mid]), limite=k) is not None:
            hi = mid
        else:
            lo = mid + 1
    r = cand[lo]
    return r, set_cover_exacto(n, cubre(t, r), limite=k)


def hipotesis(t):
    n = len(t)
    asim = sum(t[i][j] != t[j][i] for i in range(n) for j in range(i + 1, n))
    tri = sum(t[a][c] > t[a][b] + t[b][c] for a in range(n) for b in range(n) for c in range(n))
    return asim, tri


def resolver(nombre, t):
    n = len(t)
    asim, tri = hipotesis(t)
    print("== %s ==" % nombre)
    print("  pares con t(u,v) != t(v,u): %d de %d; ternas que violan t(a,c) <= t(a,b) + t(b,c): %d" % (
        asim, n * (n - 1) // 2, tri))
    S = cubre(t, UMBRAL)
    g = set_cover_goloso(n, S)
    o = set_cover_exacto(n, S)
    d = radio_doble(t, UMBRAL)
    print("  (a) a <= %d min: goloso %d bases, óptimo %d bases (H_60 = %.2f); radio doble: %d bases con peor tiempo %d" % (
        UMBRAL, len(g), len(o), float(sum(Fraction(1, i) for i in range(1, 61))), len(d), radio(t, d)))
    C = mas_lejano(t, K)
    rg = radio(t, C)
    ro, Co = radio_optimo(t, K)
    print("  (b) %d bases: más lejano peor tiempo %d min, óptimo %d min, razón %s (%.2f)" % (
        K, rg, ro, Fraction(rg, ro), rg / ro))
    return dict(g=g, o=o, C=C, Co=Co, rg=rg, ro=ro)


def simetrizada(t):
    n = len(t)
    return [[max(t[i][j], t[j][i]) for j in range(n)] for i in range(n)]


def dibujar(ax, calles, pol, bases, otras, titulo, t):
    for u, v, w, unico in calles:
        ax.plot([u[0], v[0]], [u[1], v[1]], color=NARANJA if unico else GRIS, lw=0.8 if not unico else 1.0, zorder=1)
    xs, ys = zip(*pol)
    ax.scatter(xs, ys, s=18, color=AZUL, zorder=2)
    for j in otras:
        ax.scatter(*pol[j], s=170, facecolor="none", ec=VERDE, lw=2, zorder=3)
    for j in bases:
        ax.scatter(*pol[j], s=110, marker="s", color=ROJO, zorder=4)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(titulo, fontsize=9.5)


if __name__ == "__main__":
    rng = random.Random(10)
    ady, calles = ciudad(rng)
    pol = rng.sample(sorted(ady), NPOL)
    t = tiempos(ady, pol)
    r1 = resolver("calles de doble sentido", t)

    rng2 = random.Random(11)
    while True:
        ady2, calles2 = ciudad(rng2, p_unico=0.4)
        t2 = tiempos(ady2, pol)
        if t2 is not None:
            break
    r2 = resolver("40 % de las cuadras de un solo sentido (t medido base -> policlínica)", t2)
    ts = simetrizada(t2)
    Cs = mas_lejano(ts, K)
    ros, _ = radio_optimo(ts, K)
    print("  simetrizada max(t(u,v), t(v,u)): asimetrías y violaciones triangulares %s; más lejano sobre ella: "
          "peor tiempo real (base -> policlínica) %d min, %d en la simetrizada (<= 2 x %d = %d); óptimo real %d" % (
              hipotesis(ts), radio(t2, Cs), radio(ts, Cs), ros, 2 * ros, r2["ro"]))

    rng3 = random.Random(5)
    peor_sim, peor_asim, n_ok = 0, 0, 0
    for _ in range(12):
        a, _c = ciudad(rng3)
        p = rng3.sample(sorted(a), 25)
        tt = tiempos(a, p)
        peor_sim = max(peor_sim, radio(tt, mas_lejano(tt, 4)) / radio_optimo(tt, 4)[0])
        while True:
            a2, _c2 = ciudad(rng3, p_unico=0.6)
            tt2 = tiempos(a2, p)
            if tt2 is not None:
                break
        peor_asim = max(peor_asim, radio(tt2, mas_lejano(tt2, 4)) / radio_optimo(tt2, 4)[0])
        n_ok += 1
    print("12 ciudades más (25 policlínicas, k = 4): peor razón del más lejano %.2f con doble sentido, "
          "%.2f con 60 %% de sentido único" % (peor_sim, peor_asim))

    for L in (5, 20, 100):
        # red dirigida a, b, c: b -> a y b -> c de 1 minuto; a -> b y c -> b de L minutos (sentido único lento)
        a3 = {"a": [("b", L)], "b": [("a", 1), ("c", 1)], "c": [("b", L)]}
        t3 = tiempos(a3, ["a", "b", "c"])
        C3 = mas_lejano(t3, 1)
        print("Red dirigida a, b, c con L = %d: tiempos %s; triangulares violadas %d; el más lejano elige %s, "
              "peor tiempo %d; óptimo %d (base b); razón %d" % (
                  L, t3, hipotesis(t3)[1], ["abc"[c] for c in C3], radio(t3, C3), radio_optimo(t3, 1)[0],
                  radio(t3, C3) // radio_optimo(t3, 1)[0]))

    fig, axs = plt.subplots(1, 3, figsize=(15, 5.3))
    dibujar(axs[0], calles, pol, r1["g"], r1["o"],
            "(a) a <= 10 min: goloso %d bases (rojo), óptimo %d (verde)" % (len(r1["g"]), len(r1["o"])), t)
    dibujar(axs[1], calles, pol, r1["C"], r1["Co"],
            "(b) 6 bases: más lejano %d min (rojo), óptimo %d min (verde)" % (r1["rg"], r1["ro"]), t)
    dibujar(axs[2], calles2, pol, r2["C"], r2["Co"],
            "sentido único (naranja): más lejano %d min, óptimo %d min" % (r2["rg"], r2["ro"]), t2)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_ciudad.png"), dpi=120)
    plt.close(fig)
    guardar_salida()
