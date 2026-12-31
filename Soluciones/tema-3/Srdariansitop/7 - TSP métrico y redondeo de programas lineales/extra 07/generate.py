"""Ejercicio 7 (tema 3, clase 7): la relajación de vertex cover en K_n.

- relajacion (simplex del capítulo) en K_n con pesos 1, n = 2..12: LP = n/2, con x = (1/2, ..., 1/2).
- Cubrimiento mínimo por fuerza bruta: n - 1. Cociente OPT / LP = 2 - 2/n.
- El redondeo del teorema 7 sobre el óptimo semientero (1/2, ..., 1/2) toma los n vértices.
"""
import builtins
import itertools
import os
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
# Paleta: azul = OPT / LP en K_n, gris = 2 (la razón del teorema 7).
AZUL, GRIS, ROJO = "#2f6fdd", "#9aa5b1", "#d64545"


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


def optimo(n, aristas):
    for k in range(n + 1):
        for S in itertools.combinations(range(n), k):
            if all(u in S or v in S for u, v in aristas):
                return k


if __name__ == "__main__":
    filas = []
    for n in range(2, 13):
        A = list(itertools.combinations(range(n), 2))
        lp, x = relajacion(n, A, [1] * n)
        opt = optimo(n, A)
        C = [v for v in range(n) if x[v] >= Fraction(1, 2)]
        filas.append((n, lp, opt))
        print("K_%d: LP = %s (x del simplex = %s), OPT = %d, OPT/LP = %s = 2 - 2/n: %s; redondeo toma %d vértices" % (
            n, lp, "todos 1/2" if all(c == Fraction(1, 2) for c in x) else [str(c) for c in x], opt,
            Fraction(opt) / lp, Fraction(opt) / lp == 2 - Fraction(2, n), len(C)))
        assert lp == Fraction(n, 2) and opt == n - 1

    fig, ax = plt.subplots(figsize=(7, 4))
    ns = [f[0] for f in filas]
    ax.plot(ns, [float(f[2] / f[1]) for f in filas], "o-", color=AZUL, label="OPT / LP en K_n = 2 - 2/n")
    ax.axhline(2, color=GRIS, ls="--", label="2 = razón del teorema 7")
    ax.set_xlabel("n")
    ax.set_ylabel("OPT / LP")
    ax.set_ylim(0.9, 2.1)
    ax.set_title("El hueco de integralidad de vertex cover se acerca a 2", fontsize=10)
    ax.legend(fontsize=9)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_hueco_kn.png"), dpi=130)
    plt.close(fig)
    guardar_salida()
