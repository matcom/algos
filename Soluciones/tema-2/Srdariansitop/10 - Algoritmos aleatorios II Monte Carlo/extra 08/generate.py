"""Ejercicio 8 (tema 2, clase 10): comparar dos archivos con x mod p, p primo al azar.

- Criba hasta 2*10^7 y comprueba pi(T) >= T / ln T para todo entero T entre 17 y 2*10^7
  (basta mirar justo antes de cada primo, donde pi está en su valor más bajo para el tramo).
- Con n = 1000, busca el menor T con T / ln T >= n^2 (y el menor con pi(T) >= n^2), cuenta los
  bits que viajan y mide el error en el peor caso: x - y = producto de los primeros primos.
- Comprueba que T = ceil(4 n^2 ln n) cumple T / ln T >= n^2 para n = 3..10^6.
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
import numpy as np
# Paleta: azul = medido, rojo = cotas, naranja = el T elegido, gris = referencias.
AZUL, ROJO, NARANJA, GRIS = "#2f6fdd", "#d64545", "#e08a1e", "#9aa5b1"


# (este ejercicio no usa código del capítulo)


LIM = 2 * 10 ** 7


def criba(lim):
    es = np.ones(lim + 1, dtype=bool)
    es[:2] = False
    for p in range(2, math.isqrt(lim) + 1):
        if es[p]:
            es[p * p::p] = False
    return es


def menor_T(n2, desde=17):
    """El menor entero T >= desde con T / ln T >= n2 (T / ln T es creciente para T >= 3)."""
    lo, hi = desde, desde
    while hi / math.log(hi) < n2:
        hi *= 2
    while lo < hi:
        mid = (lo + hi) // 2
        if mid / math.log(mid) >= n2:
            hi = mid
        else:
            lo = mid + 1
    return lo


def fig1(T, ratio):
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(T, ratio, color=AZUL, lw=1)
    ax.axhline(1, color=ROJO, ls="--", label="π(T) = T / ln T")
    ax.set_xscale("log")
    ax.set_xlabel("T"); ax.set_ylabel("π(T) / (T / ln T)")
    ax.set_title("La criba: π(T) ≥ T / ln T en todo el tramo 17 ≤ T ≤ 2·10⁷", fontsize=10)
    ax.legend(fontsize=8.5); ax.grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_pi_contra_T_lnT.png"), dpi=130)
    plt.close(fig)


def fig2(Ts, cota, peor, T_el, n):
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.loglog(Ts, cota, color=ROJO, label=f"cota n / π(T), n = {n}")
    ax.loglog(Ts, peor, color=AZUL, label="peor caso medido: x − y = 2·3·5···(primos con producto < 2ⁿ)")
    ax.axhline(1 / n, color=GRIS, ls=":", label="1/n")
    ax.axvline(T_el, color=NARANJA, ls="--", label=f"T elegido = {T_el:,}".replace(",", " "))
    ax.set_ylim(5e-5, 1.5)
    ax.set_xlabel("T"); ax.set_ylabel("probabilidad de responder \"iguales\" con x ≠ y")
    ax.set_title("El error baja como 1/π(T); con T ≈ 1.7·10⁷ queda por debajo de 1/n", fontsize=10)
    ax.legend(fontsize=8); ax.grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_error_segun_T.png"), dpi=130)
    plt.close(fig)


def fig3(ns):
    fig, ax = plt.subplots(figsize=(7.6, 4))
    bits = [2 * math.ceil(math.log2(math.ceil(4 * n * n * math.log(n)))) for n in ns]
    ax.semilogx(ns, bits, "o-", color=AZUL, ms=4, label="2⌈log₂ T⌉ con T = ⌈4 n² ln n⌉")
    ax.semilogx(ns, [4 * math.log2(n) for n in ns], "--", color=GRIS, label="4 log₂ n")
    ax.set_xlabel("n (bits del archivo)"); ax.set_ylabel("bits que viajan")
    ax.set_title("Viajan O(log n) bits, no n", fontsize=10)
    ax.legend(fontsize=8.5); ax.grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_bits.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    es = criba(LIM)
    pi = np.cumsum(es, dtype=np.int64)                 # pi[T] = número de primos <= T
    T = np.arange(17, LIM + 1, dtype=np.float64)
    ratio = pi[17:] / (T / np.log(T))
    i = int(np.argmin(ratio))
    print(f"(c) pi(T) >= T/ln T para todo T entero en [17, {LIM}]: {bool(ratio.min() >= 1)}; "
          f"razón mínima {ratio.min():.5f} en T = {17 + i} (pi = {pi[17 + i]})")
    pequenos = [t for t in range(2, 17) if pi[t] < t / math.log(t)]
    print(f"    por debajo de 17 falla en T = {pequenos}")
    n = 1000
    T1 = menor_T(n * n)
    T2 = int(np.searchsorted(pi, n * n))              # el menor T con pi(T) >= n^2
    print(f"n = {n}: hace falta pi(T) >= n^2 = {n * n}. El menor T con T/ln T >= n^2 es {T1} "
          f"(T/ln T = {T1 / math.log(T1):.1f}; con T - 1: {(T1 - 1) / math.log(T1 - 1):.1f}); "
          f"ahí pi(T) = {pi[T1]}")
    print(f"    el menor T con pi(T) >= n^2 (por la criba) es {T2}, el primo número {pi[T2]}")
    print(f"    bits: p y x mod p, cada uno < T = {T1} < 2^{math.ceil(math.log2(T1))}: "
          f"2 * {math.ceil(math.log2(T1))} = {2 * math.ceil(math.log2(T1))} bits, contra n = {n}")
    # peor caso: el producto de los primeros primos menor que 2^n
    primos = np.flatnonzero(es)
    prod, k = 1, 0
    while prod * int(primos[k]) < 2 ** n:
        prod *= int(primos[k]); k += 1
    print(f"    peor caso: x - y = producto de los primeros {k} primos (hasta {primos[k - 1]}), < 2^{n}; "
          f"lo dividen {k} primos <= T, error = {k}/{pi[T1]} = {k / pi[T1]:.2e} (cota n/pi(T) = {n / pi[T1]:.2e}, 1/n = {1 / n:.0e})")
    random.seed(8)
    ps = [int(primos[random.randrange(pi[T1])]) for _ in range(200000)]
    eng = sum(prod % p == 0 for p in ps)
    print(f"    simulación: 200000 primos al azar <= T contra ese x - y: lo dividen {eng} ({eng / 200000:.2e})")
    malos = all(math.ceil(4 * m * m * math.log(m)) / math.log(math.ceil(4 * m * m * math.log(m))) >= m * m
                for m in range(3, 10 ** 6 + 1))
    print(f"(d) T = ceil(4 n^2 ln n) cumple T/ln T >= n^2 para n = 3..10^6: {malos}")
    for m in (10, 1000, 10 ** 6, 10 ** 9):
        Tm = math.ceil(4 * m * m * math.log(m))
        print(f"    n = {m}: T = {Tm}, bits = 2 ceil(log2 T) = {2 * math.ceil(math.log2(Tm))} "
              f"(4 log2 n = {4 * math.log2(m):.1f})")
    # figuras
    idx = np.concatenate([np.arange(0, 20000), np.arange(20000, len(T), 997)])   # todo T < 20 017, después 1 de cada 997
    fig1(T[idx], ratio[idx])
    Ts = np.unique(np.logspace(math.log10(100), math.log10(LIM), 200).astype(int))
    cota = [n / pi[t] for t in Ts]
    peor = [sum(1 for q in primos[:k] if q <= t) / pi[t] for t in Ts]
    fig2(Ts, cota, peor, T1, n)
    fig3([int(10 ** (x / 4)) for x in range(4, 37)])
    guardar_salida()
