"""ejercicio-06: Christofides sobre la clausura métrica no da 3/2 al TSP general.

d* (el camino más corto) es métrica. Christofides con d* garantiza 3/2
medido en d*, no en d: el atajo u → w puede costar más que u → v → w.
Con cuatro ciudades, un árbol mínimo empatado produce un recorrido de
razón 103/4. Si se permite repetir ciudades, expandir cada arista de d*
al camino más corto sí da 3/2: es el paseo *antes* de atajar.

Uso:
    python3 ejercicio-06.py
    python3 ejercicio-06.py --solo-pruebas
"""

from __future__ import annotations

import argparse
import itertools
import math
import os
import random
import sys
from functools import lru_cache

DIR_FIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figuras")


# ---------------------------------------------------------------------------
# Clausura métrica
# ---------------------------------------------------------------------------

def clausura(d):
    """d*(u, v) = costo del camino más corto. Floyd-Warshall."""
    n = len(d)
    dist = [fila[:] for fila in d]
    for k in range(n):
        for i in range(n):
            for j in range(n):
                s = dist[i][k] + dist[k][j]
                if s < dist[i][j]:
                    dist[i][j] = s
    return dist


def es_metrica(d, eps=1e-9):
    n = len(d)
    for i in range(n):
        if d[i][i] > eps:
            return False
        for j in range(n):
            if abs(d[i][j] - d[j][i]) > eps:
                return False
            if d[i][j] < -eps:
                return False
            for k in range(n):
                if d[i][k] > d[i][j] + d[j][k] + eps:
                    return False
    return True


def reconstruir_camino(d, dstar, u, v):
    """Un u-v más corto: el siguiente paso que realiza d*."""
    if u == v:
        return [u]
    n = len(d)
    camino = [u]
    actual = u
    vistos = {u}
    while actual != v:
        nxt = None
        for w in range(n):
            if w in vistos:
                continue
            if d[actual][w] + dstar[w][v] == dstar[actual][v]:
                nxt = w
                break
        if nxt is None:
            nxt = v
        camino.append(nxt)
        vistos.add(nxt)
        actual = nxt
    return camino


def expandir(d, dstar, gira):
    """Reemplaza cada tramo de la gira por un camino más corto. Paseo cerrado."""
    paseo = []
    for a, b in zip(gira, gira[1:] + gira[:1]):
        trozo = reconstruir_camino(d, dstar, a, b)
        if paseo and paseo[-1] == trozo[0]:
            paseo.extend(trozo[1:])
        else:
            paseo.extend(trozo)
    if paseo and paseo[0] == paseo[-1]:
        paseo.pop()
    return paseo


# ---------------------------------------------------------------------------
# Árbol mínimo, Euler, Christofides (como en las notas)
# ---------------------------------------------------------------------------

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


def costo_ciclo(d, gira):
    return sum(d[a][b] for a, b in zip(gira, gira[1:] + gira[:1]))


def costo_paseo(d, paseo):
    s = 0
    for a, b in zip(paseo, paseo[1:] + paseo[:1]):
        s += d[a][b]
    return s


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
                opciones.append(
                    (c + d[impares[i]][impares[j]], M + ((impares[i], impares[j]),))
                )
        return min(opciones)

    return mejor((1 << len(impares)) - 1)[1]


def atajos(circuito):
    visto, gira = set(), []
    for v in circuito:
        if v not in visto:
            visto.add(v)
            gira.append(v)
    return gira


def christofides_pasos(d, arbol=None):
    n = len(d)
    T = prim(d) if arbol is None else list(arbol)
    grado = [0] * n
    for u, v in T:
        grado[u] += 1
        grado[v] += 1
    impares = [v for v in range(n) if grado[v] % 2 == 1]
    M = emparejamiento_minimo(d, impares)
    circuito = euleriano(n, T + list(M))
    return atajos(circuito), T, impares, M, circuito


def tsp_optimo(d):
    n = len(d)
    return min(
        costo_ciclo(d, (0,) + p) for p in itertools.permutations(range(1, n))
    )


# ---------------------------------------------------------------------------
# Entrada de cuatro ciudades
# ---------------------------------------------------------------------------

def cuatro_ciudades(M=100):
    """Ciclo de peso 1, diagonal 1-3 barata, diagonal 0-2 = M."""
    d = [[0] * 4 for _ in range(4)]
    for u, v in ((0, 1), (1, 2), (2, 3), (3, 0), (1, 3)):
        d[u][v] = d[v][u] = 1
    d[0][2] = d[2][0] = M
    return d


def arbol_malo():
    """MST de d* de peso 3: 0-1-3-2. Empatado con el de Prim."""
    return [(0, 1), (1, 3), (3, 2)]


# ---------------------------------------------------------------------------
# Figuras
# ---------------------------------------------------------------------------

def _pts():
    return {0: (0.0, 1.15), 1: (1.6, 1.15), 2: (1.6, 0.0), 3: (0.0, 0.0)}


def _etiqueta(i, j, pts):
    mx = (pts[i][0] + pts[j][0]) / 2
    my = (pts[i][1] + pts[j][1]) / 2
    if {i, j} == {0, 2}:
        return mx + 0.28, my - 0.08
    if {i, j} == {1, 3}:
        return mx - 0.28, my - 0.08
    if {i, j} == {0, 1}:
        return mx, my + 0.12
    if {i, j} == {2, 3}:
        return mx, my - 0.16
    if {i, j} == {0, 3}:
        return mx - 0.16, my
    if {i, j} == {1, 2}:
        return mx + 0.16, my
    return mx, my


def _dibujar(ax, d, resaltar=(), titulo="", naranja=(), ocultar=()):
    pts = _pts()
    n = len(d)
    resaltar = {frozenset(e) for e in resaltar}
    naranja = {frozenset(e) for e in naranja}
    ocultar = {frozenset(e) for e in ocultar}
    for i in range(n):
        for j in range(i + 1, n):
            e = frozenset((i, j))
            x = [pts[i][0], pts[j][0]]
            y = [pts[i][1], pts[j][1]]
            if e in naranja:
                ax.plot(x, y, color="#9b2226", linewidth=3.0, linestyle="--", zorder=2)
            elif e in resaltar:
                ax.plot(x, y, color="#3d5a80", linewidth=3.0, zorder=2)
            else:
                ax.plot(x, y, color="#cbd5e1", linewidth=1.4, zorder=1)
            if e in ocultar:
                continue
            tx, ty = _etiqueta(i, j, pts)
            ax.text(tx, ty, str(d[i][j]), ha="center", va="center", fontsize=10,
                    color="#9b2226" if e in naranja else "#334155", zorder=4)
    for i, (x, y) in pts.items():
        ax.scatter([x], [y], s=520, c="#f8fafc", edgecolors="#1d3557",
                   linewidths=1.6, zorder=5)
        ax.text(x, y, str(i), ha="center", va="center", fontsize=12, zorder=6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_xlim(-0.55, 2.15)
    ax.set_ylim(-0.45, 1.55)
    ax.set_title(titulo, fontsize=10)


def figuras(ruta):
    import matplotlib.pyplot as plt

    os.makedirs(ruta, exist_ok=True)
    d = cuatro_ciudades()
    ds = clausura(d)

    fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.4))
    _dibujar(axes[0], d, naranja=[(0, 2)],
             titulo=r"$d$: la diagonal $0$–$2$ cuesta $100$; no es métrica")
    _dibujar(axes[1], ds, resaltar=[(0, 1), (1, 2), (2, 3), (3, 0), (1, 3)],
             titulo=r"$d^*$: $d^*(0,2)=2$; sí es métrica")
    fig.suptitle("cuatro ciudades: el camino más corto rellena la diagonal cara", fontsize=12)
    fig.tight_layout()
    fig.savefig(os.path.join(ruta, "ejercicio-06-clausura.png"), dpi=140)
    plt.close(fig)

    T = arbol_malo()
    gira, T2, impares, M, circuito = christofides_pasos(ds, arbol=T)
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.4))
    _dibujar(axes[0], ds, resaltar=T, naranja=list(M),
             titulo=r"MST $0$–$1$–$3$–$2$; impares $\{0,2\}$; $M=\{0$–$2\}$")
    ciclo_e = list(zip(gira, gira[1:] + gira[:1]))
    _dibujar(axes[1], d, resaltar=[e for e in ciclo_e if frozenset(e) != frozenset((0, 2))],
             naranja=[(0, 2)],
             titulo=r"gira $0$–$2$–$3$–$1$ medida con $d$: costo $103$")
    fig.suptitle(r"Christofides con $d^*$ ataja por $0$–$2$ y paga $100$", fontsize=12)
    fig.tight_layout()
    fig.savefig(os.path.join(ruta, "ejercicio-06-christofides.png"), dpi=140)
    plt.close(fig)

    paseo = expandir(d, ds, gira)
    cerrado = paseo + [paseo[0]]
    aristas_paseo = list(zip(cerrado, cerrado[1:]))
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.4))
    _dibujar(axes[0], d,
             resaltar=[e for e in ciclo_e if frozenset(e) != frozenset((0, 2))],
             naranja=[(0, 2)],
             titulo=r"hamiltoniano con $d$: $103$  (OPT $=4$, $103/4 > 3/2$)")
    _dibujar(axes[1], d, resaltar=aristas_paseo, ocultar=[(0, 2)],
             titulo=r"paseo $0$–$1$–$2$–$3$–$1$–$0$, costo $5\leq 6$")
    fig.suptitle(r"(b) atajar rompe la razón; (c) el paseo sin atajar hereda $3/2$", fontsize=12)
    fig.tight_layout()
    fig.savefig(os.path.join(ruta, "ejercicio-06-atajo.png"), dpi=140)
    plt.close(fig)

    # desigualdad triangular: atajo vs camino
    fig, ax = plt.subplots(figsize=(7.4, 3.6))
    ax.set_xlim(-0.3, 4.3)
    ax.set_ylim(-0.6, 1.8)
    ax.axis("off")
    xs = [0.4, 2.0, 3.6]
    ys = [0.3, 1.2, 0.3]
    labs = ["u", "v", "w"]
    ax.plot(xs[:2], ys[:2], color="#3d5a80", linewidth=2.4)
    ax.plot(xs[1:], ys[1:], color="#3d5a80", linewidth=2.4)
    ax.plot([xs[0], xs[2]], [ys[0], ys[2]], color="#9b2226", linewidth=2.4, linestyle="--")
    for (x, y), lab in zip(zip(xs, ys), labs):
        ax.scatter([x], [y], s=480, c="#f8fafc", edgecolors="#1d3557", linewidths=1.6, zorder=3)
        ax.text(x, y, lab, ha="center", va="center", fontsize=12, zorder=4)
    ax.text(1.2, 0.95, r"$1$", color="#3d5a80", fontsize=12)
    ax.text(2.8, 0.95, r"$1$", color="#3d5a80", fontsize=12)
    ax.text(2.0, -0.15, r"atajo $d(u,w)=100 > 2$", color="#9b2226", fontsize=11, ha="center")
    ax.set_title(r"sin desigualdad triangular el atajo alarga: ahí se usa la razón $3/2$")
    fig.tight_layout()
    fig.savefig(os.path.join(ruta, "ejercicio-06-triangular.png"), dpi=140)
    plt.close(fig)

    print(f"figuras en {ruta}")


# ---------------------------------------------------------------------------
# Traza y pruebas
# ---------------------------------------------------------------------------

def traza():
    d = cuatro_ciudades()
    ds = clausura(d)
    print("cuatro ciudades, M = 100")
    print("  d  = ciclo 1, diagonal 1-3 = 1, diagonal 0-2 = 100")
    print("  d* =", ds)
    print("  d* métrica:", es_metrica(ds), "  d métrica:", es_metrica(d))
    T = arbol_malo()
    gira, T2, impares, M, circuito = christofides_pasos(ds, arbol=T)
    cd, cstar, opt = costo_ciclo(d, gira), costo_ciclo(ds, gira), tsp_optimo(d)
    print(f"  T = {T2}  impares {impares}  M {list(M)}")
    print(f"  circuito {circuito}  gira {gira}")
    print(f"  costo_d {cd}, costo_d* {cstar}, OPT_d {opt}, razón {cd}/{opt} = {cd / opt}")
    print(f"  3/2 · OPT = {1.5 * opt}  →  el hamiltoniano se pasa")
    paseo = expandir(d, ds, gira)
    print(f"  paseo {paseo} costo {costo_paseo(d, paseo)}  ≤ 3/2 · OPT_paseo")


def probar():
    rng = random.Random(6)
    for _ in range(40):
        n = rng.randint(3, 6)
        d = [[0] * n for _ in range(n)]
        for i in range(n):
            for j in range(i + 1, n):
                w = rng.randint(1, 12)
                d[i][j] = d[j][i] = w
        ds = clausura(d)
        assert es_metrica(ds)
        for i in range(n):
            for j in range(n):
                assert ds[i][j] <= d[i][j]
                assert ds[i][j] == ds[j][i]

    d = cuatro_ciudades()
    assert not es_metrica(d)
    ds = clausura(d)
    assert es_metrica(ds)
    assert ds[0][2] == 2
    gira, T, impares, M, _circ = christofides_pasos(ds, arbol=arbol_malo())
    assert set(impares) == {0, 2}
    assert set(map(frozenset, M)) == {frozenset((0, 2))}
    opt = tsp_optimo(d)
    assert opt == 4
    cd = costo_ciclo(d, gira)
    assert cd == 103
    assert cd > 1.5 * opt
    paseo = expandir(d, ds, gira)
    assert set(paseo) >= set(range(4))
    assert costo_paseo(d, paseo) == costo_ciclo(ds, gira)
    assert costo_paseo(d, paseo) <= 1.5 * opt + 1e-9

    # Floyd coincide con caminos de 1 arista o 2 en esta entrada
    for u, v in itertools.combinations(range(4), 2):
        directo = d[u][v]
        dos = min(d[u][k] + d[k][v] for k in range(4))
        assert ds[u][v] == min(directo, dos)

    print("d* métrica en 40 matrices; cuatro ciudades: 103/4 > 3/2; el paseo ≤ 3/2")


def parse_args(argv):
    p = argparse.ArgumentParser(description="ejercicio-06: clausura métrica y Christofides")
    p.add_argument("--solo-pruebas", action="store_true")
    return p.parse_args(argv)


def main(argv=None):
    args = parse_args(argv if argv is not None else sys.argv[1:])
    probar()
    if args.solo_pruebas:
        return 0
    print()
    traza()
    print()
    figuras(DIR_FIG)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
