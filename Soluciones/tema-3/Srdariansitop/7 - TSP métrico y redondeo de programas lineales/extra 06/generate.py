"""Ejercicio 6 (tema 3, clase 7): los vértices del poliedro de vertex cover tienen coordenadas en {0, 1/2, 1}.

- partir(x, aristas): construye x+ y x- moviendo +-eps las coordenadas en (0, 1/2) y -+eps las de (1/2, 1), con
  eps = mínimo de las distancias a {0, 1/2, 1} de esas coordenadas y de la mitad de la holgura de las aristas no
  ajustadas. Fracciones exactas.
- En puntos factibles al azar no semienteros: x+ y x- factibles, distintos, con x = (x+ + x-)/2; las aristas
  ajustadas siguen ajustadas.
- vertices() del capítulo (enumeración de soluciones de n restricciones) en grafos chicos: todas las coordenadas
  en {0, 1/2, 1}. simplex del capítulo con pesos al azar: el óptimo tiene esos valores.
"""
import builtins
import itertools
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
# Paleta: verde = región factible, azul = vértices del poliedro, rojo = x, naranja = x+ y x-.
VERDE, AZUL, ROJO, NARANJA = "#d7f0df", "#2f6fdd", "#d64545", "#e08a1e"
H = Fraction(1, 2)
SEMI = {Fraction(0), H, Fraction(1)}


def resolver(A, r):
    n = len(A)
    M = [list(fila) + [ri] for fila, ri in zip(A, r)]
    for c in range(n):
        p = next((i for i in range(c, n) if M[i][c] != 0), None)
        if p is None:
            return None
        M[c], M[p] = M[p], M[c]
        for i in range(n):
            if i != c and M[i][c] != 0:
                f = M[i][c] / M[c][c]
                M[i] = [a - f * b for a, b in zip(M[i], M[c])]
    return tuple(M[i][-1] / M[i][i] for i in range(n))


def restricciones(n, aristas):
    e = lambda S: tuple(Fraction(int(k in S)) for k in range(n))
    return ([(e(set(a)), 1) for a in aristas] + [(e({v}), 0) for v in range(n)]
            + [(tuple(-x for x in e({v})), -1) for v in range(n)])


def vertices(n, aristas):
    R = restricciones(n, aristas)
    V = set()
    for S in itertools.combinations(R, n):
        x = resolver([a for a, _ in S], [r for _, r in S])
        if x and all(sum(ai * xi for ai, xi in zip(a, x)) >= r for a, r in R):
            V.add(x)
    return sorted(V)


def simplex(A, b, c):
    m, n = len(A), len(c)
    T = [[Fraction(x) for x in A[i]] + [Fraction(int(i == k)) for k in range(m)] + [Fraction(b[i])] for i in range(m)]
    obj = [Fraction(-x) for x in c] + [Fraction(0)] * (m + 1)
    base = list(range(n, n + m))
    while (e := next((j for j in range(n + m) if obj[j] < 0), None)) is not None:
        r = min((i for i in range(m) if T[i][e] > 0), key=lambda i: (T[i][-1] / T[i][e], base[i]))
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
    A = [[int(k in a) for k in range(n)] for a in aristas] + [[int(k == v) for k in range(n)] for v in range(n)]
    valor, z = simplex(A, [1] * (len(aristas) + n), w)
    return sum(w) - valor, [1 - zi for zi in z]


def factible(x, aristas):
    return all(0 <= xi <= 1 for xi in x) and all(x[u] + x[v] >= 1 for u, v in aristas)


def partir(x, aristas):
    menos = [v for v, xv in enumerate(x) if 0 < xv < H]
    mas = [v for v, xv in enumerate(x) if H < xv < 1]
    cand = [min(x[v], H - x[v]) for v in menos] + [min(x[v] - H, 1 - x[v]) for v in mas]
    cand += [(x[u] + x[v] - 1) / 2 for u, v in aristas if x[u] + x[v] > 1]
    eps = min(cand)
    xp = list(x)
    xm = list(x)
    for v in menos:
        xp[v] += eps
        xm[v] -= eps
    for v in mas:
        xp[v] -= eps
        xm[v] += eps
    return eps, xp, xm


def punto_al_azar(rng, n, aristas):
    x = [Fraction(rng.randint(0, 20), 20) for _ in range(n)]
    for u, v in aristas:
        if x[u] + x[v] < 1:
            if rng.random() < 0.5:
                x[u] = 1 - x[v]
            else:
                x[v] = 1 - x[u]
    for u, v in aristas:                       # segunda pasada por si una corrección rompió otra arista
        if x[u] + x[v] < 1:
            x[u] = 1 - x[v]
    return x


if __name__ == "__main__":
    rng = random.Random(6)
    casos = fallos = ajust = 0
    for _ in range(4000):
        n = rng.randint(2, 9)
        A = [a for a in itertools.combinations(range(n), 2) if rng.random() < 0.4]
        x = punto_al_azar(rng, n, A)
        if not factible(x, A) or all(xi in SEMI for xi in x):
            continue
        eps, xp, xm = partir(x, A)
        ok = (eps > 0 and factible(xp, A) and factible(xm, A) and xp != xm
              and all((a + b) / 2 == c for a, b, c in zip(xp, xm, x)))
        ok &= all(xp[u] + xp[v] == 1 == xm[u] + xm[v] for u, v in A if x[u] + x[v] == 1)
        ajust += sum(x[u] + x[v] == 1 for u, v in A)
        fallos += not ok
        casos += 1
    print("%d puntos factibles no semienteros al azar: x+ y x- factibles, distintos y con promedio x en todos salvo %d; "
          "%d aristas ajustadas siguieron ajustadas" % (casos, fallos, ajust))

    rng = random.Random(22)
    nv = nfrac = ng = 0
    valores = set()
    for _ in range(150):
        n = rng.randint(2, 5)
        A = [a for a in itertools.combinations(range(n), 2) if rng.random() < 0.5]
        if not A:
            continue
        V = vertices(n, A)
        nv += len(V)
        for v in V:
            valores |= set(v)
        nfrac += sum(any(c == H for c in v) for v in V)
        ng += 1
    print("vértices del poliedro (enumeración del capítulo) en %d grafos de 2 a 5 vértices: %d vértices, %d con "
          "algún 1/2; valores que aparecen: %s" % (ng, nv, nfrac, sorted(str(v) for v in valores)))

    rng = random.Random(7)
    vals = set()
    for _ in range(300):
        n = rng.randint(3, 9)
        A = [a for a in itertools.combinations(range(n), 2) if rng.random() < 0.4]
        if not A:
            continue
        _, x = relajacion(n, A, [rng.randint(1, 20) for _ in range(n)])
        vals |= set(x)
    print("óptimos del simplex (300 grafos de 3 a 9 vértices, pesos 1..20): valores", sorted(str(v) for v in vals))

    x = [Fraction(3, 10), Fraction(7, 10)]
    eps, xp, xm = partir(x, [(0, 1)])
    print("ejemplo de la figura: arista uv, x = (3/10, 7/10): eps = %s, x+ = %s, x- = %s" % (
        eps, tuple(str(c) for c in xp), tuple(str(c) for c in xm)))
    x2 = [Fraction(3, 10), Fraction(9, 10)]
    eps2, xp2, xm2 = partir(x2, [(0, 1)])
    print("  x = (3/10, 9/10) (arista no ajustada): eps = %s, x+ = %s, x- = %s" % (
        eps2, tuple(str(c) for c in xp2), tuple(str(c) for c in xm2)))

    fig, ax = plt.subplots(figsize=(5.6, 5.2))
    ax.fill([1, 0, 1], [0, 1, 1], color=VERDE, label="x_u + x_v ≥ 1, 0 ≤ x ≤ 1")
    for p in [(1, 0), (0, 1), (1, 1)]:
        ax.scatter(*p, s=90, color=AZUL, zorder=3)
    ax.text(1.02, -0.06, "(1, 0)")
    ax.text(-0.12, 1.03, "(0, 1)")
    ax.text(1.02, 1.03, "(1, 1)")
    for (xx, pp, mm, et) in [(x, xp, xm, "ajustada"), (x2, xp2, xm2, "no ajustada")]:
        ax.plot([float(pp[0]), float(mm[0])], [float(pp[1]), float(mm[1])], color=NARANJA, lw=2)
        ax.scatter([float(pp[0]), float(mm[0])], [float(pp[1]), float(mm[1])], color=NARANJA, s=50, zorder=4)
        ax.scatter(float(xx[0]), float(xx[1]), color=ROJO, s=70, zorder=5)
        ax.text(float(xx[0]) - 0.02, float(xx[1]) + 0.04, "x = (%s, %s)" % (xx[0], xx[1]), fontsize=8.5, color=ROJO,
                ha="right")
    ax.axvline(0.5, color="#bbb", ls=":", lw=1)
    ax.axhline(0.5, color="#bbb", ls=":", lw=1)
    ax.set_xlim(-0.15, 1.2)
    ax.set_ylim(-0.15, 1.2)
    ax.set_aspect("equal")
    ax.set_xlabel("x_u")
    ax.set_ylabel("x_v")
    ax.set_title("Una arista: los puntos no semienteros son\npunto medio de x+ y x- (naranja); los vértices son "
                 "enteros", fontsize=9.5)
    ax.legend(fontsize=8, loc="lower left")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_partir.png"), dpi=130)
    plt.close(fig)
    guardar_salida()
