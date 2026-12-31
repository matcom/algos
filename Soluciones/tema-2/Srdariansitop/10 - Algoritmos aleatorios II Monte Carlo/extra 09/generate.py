"""Ejercicio 9 (tema 2, clase 10): la prueba de Miller-Rabin.

- Implementa una ronda con pow(a, d, n) y compara 10 rondas independientes contra una criba de
  Eratóstenes para todo impar 5 <= n < 10^6.
- Para cada compuesto impar n < 10^4, cuenta exactamente las bases a en {2..n-2} que lo
  declaran primo, y busca la mayor fracción.
- Para los compuestos de Carmichael del ejercicio 6, compara las bases que engañan a Fermat y
  a Miller-Rabin.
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
# Paleta: azul = Miller-Rabin, naranja = Fermat, rojo = 1/4, gris = compuestos comunes.
AZUL, NARANJA, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#d64545", "#9aa5b1"


# (este ejercicio no usa código del capítulo)


def descomponer(n):
    s, d = 0, n - 1
    while d % 2 == 0:
        d //= 2; s += 1
    return s, d


def ronda(n, a, s=None, d=None):
    """Una ronda de Miller-Rabin con base a: True = "primo"."""
    if s is None:
        s, d = descomponer(n)
    x = pow(a, d, n)
    if x == 1 or x == n - 1:
        return True
    for _ in range(s - 1):
        x = x * x % n
        if x == n - 1:
            return True
    return False


def miller_rabin(n, k, rng):
    s, d = descomponer(n)
    return all(ronda(n, rng.randint(2, n - 2), s, d) for _ in range(k))


def criba(lim):
    es = np.ones(lim, dtype=bool)
    es[:2] = False
    for p in range(2, math.isqrt(lim - 1) + 1):
        if es[p]:
            es[p * p::p] = False
    return es


def mentirosos_mr(n):
    s, d = descomponer(n)
    return sum(ronda(n, a, s, d) for a in range(2, n - 1))


def mentirosos_fermat(n):
    return sum(pow(a, n - 1, n) == 1 for a in range(2, n - 1))


CARMICHAEL = [561, 1105, 1729, 2465, 2821, 6601, 8911, 10585, 15841]


def fig1(fr, peor):
    fig, ax = plt.subplots(figsize=(8.2, 4.3))
    ns = sorted(fr)
    ax.scatter(ns, [float(fr[n]) for n in ns], s=5, color=GRIS, label="compuestos impares < 10⁴")
    carm = [n for n in CARMICHAEL if n in fr]
    ax.scatter(carm, [float(fr[n]) for n in carm], s=30, color=AZUL, zorder=3, label="Carmichael (ejercicio 6)")
    ax.scatter([peor], [float(fr[peor])], s=90, marker="*", color=NARANJA, zorder=4,
               label=f"máximo: n = {peor}, {fr[peor]}")
    ax.axhline(0.25, color=ROJO, ls="--", label="1/4")
    ax.set_xscale("log"); ax.set_ylim(-0.01, 0.3)
    ax.set_xlabel("n"); ax.set_ylabel("fracción de a ∈ {2, …, n − 2} que dicen \"primo\"")
    ax.set_title("Miller-Rabin: ningún compuesto impar menor que 10⁴ engaña a más de 1/4 de las bases", fontsize=10)
    ax.legend(fontsize=8); ax.grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_fraccion_de_bases.png"), dpi=130)
    plt.close(fig)


def fig2(filas):
    fig, ax = plt.subplots(figsize=(8.2, 4))
    x = np.arange(len(filas))
    ax.bar(x - 0.2, [f[1] for f in filas], 0.4, color=NARANJA, label="Fermat")
    ax.bar(x + 0.2, [f[2] for f in filas], 0.4, color=AZUL, label="Miller-Rabin")
    ax.set_xticks(x); ax.set_xticklabels([str(f[0]) for f in filas], fontsize=8)
    ax.set_yscale("log"); ax.set_ylim(0.01, 3)
    ax.set_xlabel("número de Carmichael n"); ax.set_ylabel("fracción de bases en {2, …, n − 2} que engañan")
    ax.set_title("En los Carmichael, Fermat se engaña con la mayoría de las bases; Miller-Rabin, con pocas", fontsize=10)
    ax.legend(fontsize=8.5, loc="upper center", ncol=2); ax.grid(alpha=.3, axis="y", which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_carmichael.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    LIM = 10 ** 6
    es = criba(LIM)
    rng = random.Random(9)
    malos, primos, comp = [], 0, 0
    for n in range(5, LIM, 2):
        r = miller_rabin(n, 10, rng)
        if es[n]:
            primos += 1
        else:
            comp += 1
        if r != bool(es[n]):
            malos.append(n)
    print(f"impares 5 <= n < 10^6: {primos} primos y {comp} compuestos; Miller-Rabin con 10 rondas difiere de la "
          f"criba en {len(malos)} números {malos[:10]}")
    # todas las bases de un primo dicen "primo"
    assert all(ronda(p, a) for p in range(5, 2000, 2) if es[p] for a in range(2, p - 1))
    print("comprobado: para todo primo 5 <= p < 2000, todas las bases dicen \"primo\"")
    fr = {}
    for n in range(9, 10 ** 4, 2):
        if not es[n]:
            fr[n] = Fraction(mentirosos_mr(n), n - 3)
    peor = max(fr, key=lambda n: (fr[n], -n))
    assert peor == 31 * 61
    orden = sorted(fr, key=lambda n: -fr[n])
    print(f"compuestos impares 9 <= n < 10^4: {len(fr)}; mayor fracción de bases que dicen \"primo\": "
          f"{fr[peor]} = {float(fr[peor]):.4f} en n = {peor} = 31·61, n - 1 = 2^s d con (s, d) = {descomponer(peor)}")
    print("   los 8 mayores: " + ", ".join(f"{n} ({fr[n]} = {float(fr[n]):.4f})" for n in orden[:8]))
    ceros = sum(1 for n in fr if fr[n] == 0)
    print(f"   compuestos sin ninguna base mentirosa en {{2..n-2}}: {ceros} de {len(fr)}; "
          f"con fracción > 1/4: {sum(1 for n in fr if fr[n] > Fraction(1, 4))}")
    filas = []
    for n in CARMICHAEL:
        m, f = mentirosos_mr(n), mentirosos_fermat(n)
        filas.append((n, f / (n - 3), m / (n - 3)))
        print(f"Carmichael {n}: engañan a Fermat {f} bases de {n - 3} ({f / (n - 3):.4f}); a Miller-Rabin {m} "
              f"({m / (n - 3):.5f}); 10 rondas dicen \"primo\" con probabilidad exacta (m/(n-3))^10 = {(m / (n - 3)) ** 10:.2e}")
    q = Fraction(mentirosos_mr(8911), 8908)
    k = 1
    while q ** k >= Fraction(1, 10 ** 9):
        k += 1
    print(f"8911 con Miller-Rabin: fracción {q}; rondas para error < 1e-9: {k} "
          f"({float(q ** k):.2e} < 1e-9 <= {float(q ** (k - 1)):.2e})")
    fig1(fr, peor); fig2(filas)
    guardar_salida()
