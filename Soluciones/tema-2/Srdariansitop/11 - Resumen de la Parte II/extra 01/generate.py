"""Ejercicio 1 (tema 2, clase 11): comprobar un producto de polinomios en Z_17.

- (a) Evalúa los dos lados de (1 + 2x + 3x^2)(4 + 5x) = 6 + 10x + 23x^2 + 15x^3 en r = 4 módulo 17.
- (b) Recorre los 17 valores de r y cuenta en cuáles la comprobación dice "sí".
- (c) Recorre los 17^4 polinomios de grado <= 3 sobre Z_17: para cada uno distinto del producto,
  cuenta en cuántos r coincide; busca el máximo y cuántos de grado exactamente 3 lo alcanzan.
- (d) Rondas para error < 10^-6 con la cota 3/17, con fracciones exactas, y simulación de rondas
  independientes contra rondas con el mismo r.
"""
import builtins
import itertools
import math
import os
import random
import sys
import time
from collections import deque

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch
from PIL import Image

sys.setrecursionlimit(10_000)
_SALIDA = []


def print(*a, **k):
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


def guardar_salida():
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")



from fractions import Fraction

OUT = os.path.dirname(os.path.abspath(__file__))
# Paleta: azul = lado izquierdo (el producto), naranja = la afirmación, verde = coincide, rojo = cota d/p,
# gris = referencias.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"


# (este ejercicio no usa código del capítulo)


P_MOD = 17


def ev(c, r, p=P_MOD):
    """Valor de sum c[i] r^i módulo p (Horner)."""
    v = 0
    for a in reversed(c):
        v = (v * r + a) % p
    return v


def mult(a, b):
    res = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            res[i + j] += x * y
    return res


A, B = [1, 2, 3], [4, 5]
AFIRMA = [6, 10, 23, 15]


def fig1(prod):
    rs = list(range(P_MOD))
    izq = [ev(A, r) * ev(B, r) % P_MOD for r in rs]
    der = [ev(AFIRMA, r) for r in rs]
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(rs, izq, "o", color=AZUL, ms=8, label="(1 + 2r + 3r²)(4 + 5r) mod 17")
    ax.plot(rs, der, "s", color=NARANJA, ms=5, label="6 + 10r + 23r² + 15r³ mod 17")
    for r in rs:
        if izq[r] == der[r]:
            ax.axvspan(r - .4, r + .4, color=VERDE, alpha=.25)
    ax.axvline(4, color=GRIS, ls=":", lw=1)
    ax.text(4.1, 16.3, "r = 4", fontsize=8, color="#555555")
    ax.set_xticks(rs); ax.set_ylim(-0.5, 21)
    ax.set_xlabel("r ∈ Z₁₇"); ax.set_ylabel("valor módulo 17")
    ax.set_title("Los dos lados coinciden solo en r = 1 y r = 2 (verde): la comprobación dice \"sí\" con 2/17", fontsize=10)
    ax.legend(fontsize=8, loc="upper center", ncol=2); ax.grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_los_17_valores.png"), dpi=130)
    plt.close(fig)


def fig2(hist):
    fig, ax = plt.subplots(figsize=(7.4, 4))
    xs = sorted(hist)
    ax.bar(xs, [hist[x] for x in xs], color=[ROJO if x == 3 else AZUL for x in xs])
    for x in xs:
        ax.text(x, hist[x] * 1.05, str(hist[x]), ha="center", fontsize=8)
    ax.set_yscale("log"); ax.set_xticks(xs)
    ax.set_xlabel("cantidad de r ∈ Z₁₇ en los que pasa la comprobación")
    ax.set_ylabel("polinomios Q ≠ producto, grado ≤ 3")
    ax.set_title("Ningún Q distinto del producto pasa en más de 3 de los 17 puntos (= d/p)", fontsize=10)
    ax.grid(alpha=.3, axis="y", which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_cuantos_pasan.png"), dpi=130)
    plt.close(fig)


def fig3(indep, mismo, ks):
    fig, ax = plt.subplots(figsize=(7.6, 4))
    ax.semilogy(ks, [(3 / 17) ** k for k in ks], "-", color=ROJO, label="cota (3/17)ᵏ, rondas independientes")
    pos = [(k, f) for k, f in zip(ks, indep) if f > 0]          # los k sin ningún caso que pase no se dibujan
    ax.semilogy([k for k, f in pos], [f for k, f in pos], "o", color=AZUL, label="simulado, rondas independientes (los ceros no se dibujan)")
    ax.semilogy(ks, mismo, "s-", color=NARANJA, label="simulado, el mismo r en todas las rondas")
    ax.axhline(1e-6, color=GRIS, ls=":", label="10⁻⁶")
    ax.set_xlabel("rondas k"); ax.set_ylabel("fracción que pasa las k rondas")
    ax.set_title("Con el mismo r, repetir no baja el error de 3/17", fontsize=10)
    ax.legend(fontsize=8); ax.grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_rondas.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    prod = mult(A, B)
    print(f"producto verdadero sobre los enteros: {prod}; la afirmación: {AFIRMA}; diferencia afirmación - producto: "
          f"{[a - b for a, b in zip(AFIRMA, prod)]}")
    # (a)
    r = 4
    a4, b4, d4 = ev(A, r), ev(B, r), ev(AFIRMA, r)
    print(f"(a) r = 4: 1 + 2·4 + 3·16 = {1 + 8 + 48} = {a4} mod 17; 4 + 5·4 = 24 = {b4}; producto {a4 * b4} = {a4 * b4 % 17}; "
          f"6 + 40 + 23·16 + 15·64 = {6 + 40 + 23 * 16 + 15 * 64} = {d4} mod 17 -> \"{'sí' if a4 * b4 % 17 == d4 else 'no'}\"")
    # (b)
    si = [r for r in range(P_MOD) if ev(A, r) * ev(B, r) % P_MOD == ev(AFIRMA, r)]
    print(f"(b) dice \"sí\" en r = {si}: fracción {Fraction(len(si), P_MOD)}; cota d/p = {Fraction(3, P_MOD)}")
    # (c)
    prod17 = [c % P_MOD for c in prod]
    hist, alcanzan3, ejemplos = {}, 0, []
    for c in itertools.product(range(P_MOD), repeat=4):
        c = list(c)
        if c == prod17:
            continue
        n = sum(ev(c, r) == ev(prod17, r) for r in range(P_MOD))
        hist[n] = hist.get(n, 0) + 1
        if n == 3 and c[3] != 0:
            alcanzan3 += 1
    print(f"(c) los {P_MOD ** 4 - 1} polinomios de grado <= 3 distintos del producto, por número de r en que pasan: "
          f"{dict(sorted(hist.items()))}")
    print(f"    máximo {max(hist)} de 17; lo alcanzan {hist[max(hist)]} de grado <= 3, {alcanzan3} de grado exactamente 3 "
          f"(C(17,3)·16 = {math.comb(17, 3) * 16}; C(17,3)·15 = {math.comb(17, 3) * 15})")
    Q = [x + y for x, y in itertools.zip_longest(prod, mult(mult([-1, 1], [-2, 1]), [-3, 1]), fillvalue=0)]
    pasa = [r for r in range(P_MOD) if ev(A, r) * ev(B, r) % P_MOD == ev(Q, r)]
    print(f"    Q = producto + (x-1)(x-2)(x-3) = {Q}: pasa en r = {pasa}, fracción {Fraction(len(pasa), P_MOD)}")
    Z = [prod[0] + 17] + prod[1:]
    print(f"    {Z} es falso sobre los enteros y pasa en los 17 valores: "
          f"{all(ev(A, r) * ev(B, r) % P_MOD == ev(Z, r) for r in range(P_MOD))}")
    # (d)
    q = Fraction(3, P_MOD)
    k = 1
    while q ** k >= Fraction(1, 10 ** 6):
        k += 1
    print(f"(d) cota (3/17)^k < 10^-6: k = {k}; (3/17)^{k} = {q ** k} = {float(q ** k):.3e}; "
          f"(3/17)^{k - 1} = {float(q ** (k - 1)):.3e}")
    random.seed(11)
    T, ks = 200000, list(range(1, 9))
    indep, mismo = [], []
    for kk in ks:
        indep.append(sum(all(random.randrange(P_MOD) in pasa for _ in range(kk)) for _ in range(T)) / T)
        mismo.append(sum(all(rr in pasa for rr in [random.randrange(P_MOD)] * kk) for _ in range(T)) / T)
    print(f"    simulación con Q, {T} repeticiones por k: independientes {[f'{x:.2e}' for x in indep]}; "
          f"el mismo r {[f'{x:.4f}' for x in mismo]} (3/17 = {3 / 17:.4f})")
    fig1(prod); fig2(hist); fig3(indep, mismo, ks)
    guardar_salida()
