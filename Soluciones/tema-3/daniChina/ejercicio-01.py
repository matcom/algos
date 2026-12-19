"""ejercicio-01: traza de C5 por cubrimiento, cover_k, relajación e independiente.

Los cuatro métodos del ejercicio 1 sobre el ciclo de 5 vértices. Genera las
figuras de la demostración (el grafo, los dos árboles, la relajación y las
razones) y comprueba las cuentas contra la fuerza bruta.

Uso:
    python3 ejercicio-01.py
    python3 ejercicio-01.py --solo-pruebas
"""

from __future__ import annotations

import argparse
import itertools
import math
import os
import sys
from fractions import Fraction

DIR_FIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figuras")

C5 = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 4)]
N = 5


# ---------------------------------------------------------------------------
# (a) cubrimiento por emparejamiento maximal
# ---------------------------------------------------------------------------

def cubrimiento_emparejamiento(aristas):
    """Mete los dos extremos de cada arista descubierta. Razón 2."""
    C, M = set(), []
    for u, v in aristas:
        if u not in C and v not in C:
            C |= {u, v}
            M.append((u, v))
    return C, M


def es_cubrimiento(C, aristas):
    return all(u in C or v in C for u, v in aristas)


def cubrimiento_optimo(n, aristas):
    for k in range(n + 1):
        for S in itertools.combinations(range(n), k):
            if es_cubrimiento(set(S), aristas):
                return k, set(S)
    return n, set(range(n))


# ---------------------------------------------------------------------------
# (b) cover_k: ramifica en una arista, profundidad k
# ---------------------------------------------------------------------------

def cover_k(aristas, k, cuenta=None, registro=None, padre=None, etiqueta="raíz"):
    """¿Hay un vertex cover de tamaño a lo sumo k? Árbol de a lo sumo 2^{k+1}-1 nodos."""
    if cuenta is not None:
        cuenta[0] += 1
    yo = len(registro) if registro is not None else None
    if registro is not None:
        registro.append(dict(padre=padre, etiqueta=etiqueta, k=k,
                             arista=aristas[0] if aristas else None))
    if not aristas:
        if registro is not None:
            registro[yo]["fin"] = "sí"
        return True
    if k == 0:
        if registro is not None:
            registro[yo]["fin"] = "no"
        return False
    u, v = aristas[0]
    for x in (u, v):
        resto = [(a, b) for a, b in aristas if a != x and b != x]
        if cover_k(resto, k - 1, cuenta, registro, yo, str(x)):
            return True
    return False


def cover_del_arbol(registro):
    """Vértices del camino de la raíz a la hoja sí, si existe."""
    si = next((i for i, r in enumerate(registro) if r.get("fin") == "sí"), None)
    if si is None:
        return None
    C = []
    i = si
    while i is not None:
        et = registro[i]["etiqueta"]
        if et != "raíz":
            C.append(int(et))
        i = registro[i]["padre"]
    C.reverse()
    return C


# ---------------------------------------------------------------------------
# (c) relajación lineal y redondeo en 1/2
# ---------------------------------------------------------------------------

def simplex(A, b, c):
    """max c·z con A z <= b, z >= 0 y b >= 0, en fracciones exactas (regla de Bland)."""
    m, n = len(A), len(c)
    T = [[Fraction(x) for x in A[i]] + [Fraction(int(i == k)) for k in range(m)]
         + [Fraction(b[i])] for i in range(m)]
    obj = [Fraction(-x) for x in c] + [Fraction(0)] * (m + 1)
    base = list(range(n, n + m))
    while (e := next((j for j in range(n + m) if obj[j] < 0), None)) is not None:
        candidatos = [i for i in range(m) if T[i][e] > 0]
        if not candidatos:
            raise RuntimeError("el dual es no acotado")
        r = min(candidatos, key=lambda i: (T[i][-1] / T[i][e], base[i]))
        T[r] = [x / T[r][e] for x in T[r]]
        for i in range(m):
            if i != r and T[i][e] != 0:
                T[i] = [a - T[i][e] * b for a, b in zip(T[i], T[r])]
        obj = [a - obj[e] * b for a, b in zip(obj, T[r])]
        base[r] = e
    z = [Fraction(0)] * n
    for i, v in enumerate(base):
        if v < n:
            z[v] = T[i][-1]
    return obj[-1], z


def relajacion(n, aristas, w):
    """Óptimo de min w·x con x_u + x_v >= 1, 0 <= x <= 1. Vía z_v = 1 - x_v."""
    A = ([[int(k in a) for k in range(n)] for a in aristas]
         + [[int(k == v) for k in range(n)] for v in range(n)])
    valor, z = simplex(A, [1] * (len(aristas) + n), w)
    return sum(w) - valor, [1 - zi for zi in z]


def redondeo(n, aristas, w):
    lp, x = relajacion(n, aristas, w)
    return {v for v in range(n) if x[v] >= Fraction(1, 2)}, lp, x


# ---------------------------------------------------------------------------
# (d) lema del complemento: S independiente ⇔ V − S cubrimiento
# ---------------------------------------------------------------------------

def es_independiente(S, aristas):
    S = set(S)
    return all(u not in S or v not in S for u, v in aristas)


def independiente_de_cover(n, C):
    return set(range(n)) - set(C)


# ---------------------------------------------------------------------------
# Figuras
# ---------------------------------------------------------------------------

def _coords_ciclo(n):
    pts = []
    for i in range(n):
        ang = math.pi / 2 - i * 2 * math.pi / n
        pts.append((math.cos(ang), math.sin(ang)))
    return pts


def _dibujar_ciclo(ax, n, aristas, pts, C=None, M=None, I=None, valores=None,
                   titulo=""):
    C = set() if C is None else set(C)
    I = set() if I is None else set(I)
    Mset = {frozenset(e) for e in (M or [])}
    for u, v in aristas:
        x = [pts[u][0], pts[v][0]]
        y = [pts[u][1], pts[v][1]]
        if frozenset((u, v)) in Mset:
            ax.plot(x, y, color="#9b2226", linewidth=3.2, zorder=2)
        else:
            ax.plot(x, y, color="#94a3b8", linewidth=1.6, zorder=1)
    for i, (x, y) in enumerate(pts):
        if i in C and i in I:
            color, edge = "#e07a3d", "#9b2226"
        elif i in C:
            color, edge = "#3d5a80", "#1d3557"
        elif i in I:
            color, edge = "#e07a3d", "#9b2226"
        else:
            color, edge = "#f1f5f9", "#64748b"
        ax.scatter([x], [y], s=520, c=color, edgecolors=edge, linewidths=1.6,
                   zorder=3)
        if valores is not None:
            ax.text(x, y, str(valores[i]), ha="center", va="center",
                    color="white" if i in C else "#1d3557", fontsize=10, zorder=4)
            ax.text(1.18 * x, 1.18 * y, str(i), ha="center", va="center",
                    color="#64748b", fontsize=8, zorder=4)
        else:
            ax.text(x, y, str(i), ha="center", va="center",
                    color="white" if (i in C or i in I) else "#1d3557",
                    fontsize=12, zorder=4)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_xlim(-1.45, 1.45)
    ax.set_ylim(-1.45, 1.45)
    ax.set_title(titulo, fontsize=11)


def _posiciones_arbol(registro, dx=1.0, dy=1.15):
    hijos = {i: [] for i in range(len(registro))}
    raiz = 0
    for i, r in enumerate(registro):
        p = r["padre"]
        if p is None:
            raiz = i
        else:
            hijos[p].append(i)
    pos, siguiente = {}, [0]

    def colocar(v, nivel):
        if not hijos[v]:
            pos[v] = (siguiente[0] * dx, -nivel * dy)
            siguiente[0] += 1
            return
        for h in hijos[v]:
            colocar(h, nivel + 1)
        xs = [pos[h][0] for h in hijos[v]]
        pos[v] = ((min(xs) + max(xs)) / 2, -nivel * dy)

    colocar(raiz, 0)
    return pos


def _dibujar_arbol(ax, registro, titulo=""):
    pos = _posiciones_arbol(registro)
    for i, r in enumerate(registro):
        p = r["padre"]
        if p is not None:
            ax.plot([pos[p][0], pos[i][0]], [pos[p][1], pos[i][1]],
                    color="#94a3b8", linewidth=1.2, zorder=1)
            mx = (pos[p][0] + pos[i][0]) / 2
            my = (pos[p][1] + pos[i][1]) / 2
            ax.text(mx + (0.12 if pos[i][0] >= pos[p][0] else -0.12), my,
                    r["etiqueta"], color="#e07a3d", fontsize=9, ha="center")
    for i, r in enumerate(registro):
        x, y = pos[i]
        fin = r.get("fin")
        if fin == "no":
            ax.scatter([x], [y], s=420, c="#f8d7da", edgecolors="#9b2226",
                       linewidths=1.4, zorder=3)
            ax.text(x, y, "✗", ha="center", va="center", color="#9b2226",
                    fontsize=11, zorder=4)
        elif fin == "sí":
            ax.scatter([x], [y], s=420, c="#d8f3dc", edgecolors="#2d6a4f",
                       linewidths=1.4, zorder=3)
            ax.text(x, y, "✓", ha="center", va="center", color="#2d6a4f",
                    fontsize=11, zorder=4)
        else:
            u, v = r["arista"]
            ax.scatter([x], [y], s=980, c="white", edgecolors="#1d3557",
                       linewidths=1.3, zorder=3)
            ax.text(x, y, f"{u}–{v}", ha="center", va="center", color="#1d3557",
                    fontsize=9, zorder=4)
        ax.text(x, y - 0.28, f"k={r['k']}", ha="center", va="top",
                color="#64748b", fontsize=8)
    xs = [p[0] for p in pos.values()]
    ys = [p[1] for p in pos.values()]
    ax.set_xlim(min(xs) - 0.7, max(xs) + 0.7)
    ax.set_ylim(min(ys) - 0.55, max(ys) + 0.45)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(titulo, fontsize=11)


def figuras(C_emp, M, reg2, reg3, C_k3, lp, x, C_red, I, opt, ruta_dir):
    import matplotlib.pyplot as plt

    os.makedirs(ruta_dir, exist_ok=True)
    pts = _coords_ciclo(N)

    fig, ax = plt.subplots(figsize=(4.4, 4.4))
    _dibujar_ciclo(ax, N, C5, pts, titulo=r"$C_5$: vértices $0,\dots,4$")
    fig.tight_layout()
    fig.savefig(os.path.join(ruta_dir, "ejercicio-01-c5.png"), dpi=140)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(4.4, 4.4))
    _dibujar_ciclo(ax, N, C5, pts, C=C_emp, M=M,
                   titulo="emparejamiento: $|C|=4=2|M|$")
    fig.tight_layout()
    fig.savefig(os.path.join(ruta_dir, "ejercicio-01-emparejamiento.png"), dpi=140)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(6.2, 4.2))
    _dibujar_arbol(ax, reg2, titulo=r"$\mathtt{cover\_k}$, $k=2$: 7 nodos, no")
    fig.tight_layout()
    fig.savefig(os.path.join(ruta_dir, "ejercicio-01-arbol-k2.png"), dpi=140)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(5.2, 4.6))
    _dibujar_arbol(ax, reg3, titulo=r"$\mathtt{cover\_k}$, $k=3$: 5 nodos, sí")
    fig.tight_layout()
    fig.savefig(os.path.join(ruta_dir, "ejercicio-01-arbol-k3.png"), dpi=140)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(4.4, 4.4))
    _dibujar_ciclo(ax, N, C5, pts, C=C_k3,
                   titulo=f"cover exacto {sorted(C_k3)}")
    fig.tight_layout()
    fig.savefig(os.path.join(ruta_dir, "ejercicio-01-cover-k3.png"), dpi=140)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(4.4, 4.4))
    _dibujar_ciclo(ax, N, C5, pts, C=C_red, valores=x,
                   titulo=rf"relajación LP $={lp}$, redondeo $|C|=5$")
    fig.tight_layout()
    fig.savefig(os.path.join(ruta_dir, "ejercicio-01-relajacion.png"), dpi=140)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(4.4, 4.4))
    _dibujar_ciclo(ax, N, C5, pts, C=C_k3, I=I,
                   titulo=f"independiente máximo {sorted(I)} = V − C")
    fig.tight_layout()
    fig.savefig(os.path.join(ruta_dir, "ejercicio-01-independiente.png"), dpi=140)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    nombres = ["emparejamiento", "redondeo LP", "cover_k (k=3)", "independiente"]
    tams = [len(C_emp), len(C_red), len(C_k3), len(I)]
    colores = ["#3d5a80", "#9b2226", "#2d6a4f", "#e07a3d"]
    barras = ax.bar(nombres, tams, color=colores, width=0.55)
    ax.axhline(opt, color="#1d3557", linestyle="--", linewidth=1.2,
               label=f"OPT cubrimiento = {opt}")
    ax.axhline(2 * opt, color="#9b2226", linestyle=":", linewidth=1.2,
               label=f"garantía 2 · OPT = {2 * opt}")
    ax.set_ylabel("tamaño")
    ax.set_ylim(0, 6.5)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=False, loc="upper right")
    for b, t in zip(barras, tams):
        ax.text(b.get_x() + b.get_width() / 2, t + 0.12, str(t),
                ha="center", fontsize=10)
    ax.set_title("tamaño que devuelve cada método sobre $C_5$")
    fig.tight_layout()
    fig.savefig(os.path.join(ruta_dir, "ejercicio-01-razones.png"), dpi=140)
    plt.close(fig)
    print(f"figuras en {ruta_dir}")


# ---------------------------------------------------------------------------
# Traza
# ---------------------------------------------------------------------------

def traza():
    print("C5 aristas =", C5)

    C_emp, M = cubrimiento_emparejamiento(C5)
    print(f"(a) cubrimiento_emparejamiento: C = {sorted(C_emp)}  "
          f"|C| = {len(C_emp)}  M = {M}  |M| = {len(M)}")

    opt, C_opt = cubrimiento_optimo(N, C5)
    print(f"    óptimo entero = {opt}, un cubrimiento {sorted(C_opt)}")

    cuenta2, reg2 = [0], []
    r2 = cover_k(list(C5), 2, cuenta2, reg2)
    print(f"(b) cover_k k = 2: {'sí' if r2 else 'no'}  nodos {cuenta2[0]}  "
          f"(techo 2^{3}-1 = {2 ** 3 - 1})")

    cuenta3, reg3 = [0], []
    r3 = cover_k(list(C5), 3, cuenta3, reg3)
    C_k3 = cover_del_arbol(reg3)
    print(f"    cover_k k = 3: {'sí' if r3 else 'no'}  nodos {cuenta3[0]}  "
          f"camino {C_k3}")

    w = [1] * N
    C_red, lp, x = redondeo(N, C5, w)
    print(f"(c) LP = {lp}  x = {[str(xi) for xi in x]}  "
          f"redondeo C = {sorted(C_red)}  |C| = {len(C_red)}")

    I = independiente_de_cover(N, C_k3)
    print(f"(d) independiente V − C = {sorted(I)}  |I| = {len(I)}  "
          f"es independiente: {es_independiente(I, C5)}")

    print()
    print(f"{'método':<22} {'tamaño':>6} {'OPT':>5} {'razón':>8}")
    filas = [
        ("emparejamiento", len(C_emp), opt, Fraction(len(C_emp), opt)),
        ("redondeo LP", len(C_red), opt, Fraction(len(C_red), opt)),
        ("cover_k k=3", len(C_k3), opt, Fraction(len(C_k3), opt)),
        ("independiente", len(I), N - opt, Fraction(1, 1)),
    ]
    for nombre, tam, o, razon in filas:
        print(f"{nombre:<22} {tam:>6} {o:>5} {str(razon):>8}")
    print("el de garantía 2 más cerca de 2 es el redondeo "
          f"({filas[1][3]} contra {filas[0][3]} del emparejamiento)")
    return C_emp, M, reg2, reg3, C_k3, lp, x, C_red, I, opt


# ---------------------------------------------------------------------------
# Pruebas
# ---------------------------------------------------------------------------

def probar():
    C, M = cubrimiento_emparejamiento(C5)
    assert C == {0, 1, 2, 3} and M == [(0, 1), (2, 3)]
    opt, _ = cubrimiento_optimo(N, C5)
    assert opt == 3
    assert es_cubrimiento(C, C5) and len(C) == 2 * len(M)

    c2, r2 = [0], []
    assert cover_k(list(C5), 2, c2, r2) is False
    assert c2[0] == 7 == 2 ** 3 - 1
    c3, r3 = [0], []
    assert cover_k(list(C5), 3, c3, r3) is True
    Ck = cover_del_arbol(r3)
    assert Ck == [0, 1, 3] and es_cubrimiento(Ck, C5) and c3[0] == 5

    lp, x = relajacion(N, C5, [1] * N)
    assert lp == Fraction(5, 2)
    assert all(xi == Fraction(1, 2) for xi in x)
    Cred, _, _ = redondeo(N, C5, [1] * N)
    assert Cred == set(range(5))

    I = independiente_de_cover(N, Ck)
    assert I == {2, 4} and es_independiente(I, C5)
    assert not es_cubrimiento(I, C5)

    import random
    rng = random.Random(1)
    for _ in range(80):
        n = rng.randint(1, 7)
        E = [(a, b) for a in range(n) for b in range(a + 1, n)
             if rng.random() < 0.45]
        Ce, Me = cubrimiento_emparejamiento(E)
        o, _ = cubrimiento_optimo(n, E)
        assert es_cubrimiento(Ce, E)
        assert len(Ce) == 2 * len(Me)
        if E:
            assert len(Ce) <= 2 * o
        for k in range(min(4, n + 1)):
            assert cover_k(list(E), k) == (o <= k)
    print("C5: cuentas fijas; 80 grafos chicos: razón ≤ 2 y cover_k = bruta")


def parse_args(argv):
    p = argparse.ArgumentParser(description="ejercicio-01: traza de C5")
    p.add_argument("--solo-pruebas", action="store_true")
    return p.parse_args(argv)


def main(argv=None):
    args = parse_args(argv if argv is not None else sys.argv[1:])
    probar()
    if args.solo_pruebas:
        return 0
    print()
    C_emp, M, reg2, reg3, C_k3, lp, x, C_red, I, opt = traza()
    print()
    figuras(C_emp, M, reg2, reg3, C_k3, lp, x, C_red, I, opt, DIR_FIG)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
