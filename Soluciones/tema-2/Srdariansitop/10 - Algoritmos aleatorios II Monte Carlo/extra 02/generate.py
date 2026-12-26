"""Ejercicio 2 (tema 2, clase 10): rondas y bits aleatorios para error < 10^-9.

- Para q = 2 y q = 2^16 calcula el menor k con q^-k < 10^-9 y comprueba con enteros exactos
  las dos desigualdades que lo deciden: q^k > 10^9 (k basta) y q^(k-1) <= 10^9 (k - 1 no).
- Bits aleatorios con n = 1000: cada coordenada de r cuesta log2(q) bits, cada ronda n.
- Repite para q = 2^b, b = 1..32, y para varios errores, y simula la ronda con q = 2^16
  para ver que la peor matriz pasa con frecuencia cercana a 2^-16.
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
# Paleta: azul = q = 2, naranja = q = 2^16, rojo = el umbral 10^-9, gris = otras q.
AZUL, NARANJA, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#d64545", "#9aa5b1"


# --- Del capítulo 15 (§3), sin cambios ---
def matriz(n, M=9):
    return [[random.randint(-M, M) for _ in range(n)] for _ in range(n)]

def producto(A, B):                               # el escolar: n³ multiplicaciones
    columnas = list(zip(*B))
    return [[sum(a * b for a, b in zip(fila, col)) for col in columnas] for fila in A]

def por_vector(A, x):                             # n² multiplicaciones
    return [sum(a * b for a, b in zip(fila, x)) for fila in A]
# --- fin de lo copiado ---


DELTA = Fraction(1, 10 ** 9)


def rondas(q, delta=DELTA):
    """El menor k con (1/q)^k < delta, con aritmética exacta."""
    k = 1
    while Fraction(1, q ** k) >= delta:
        k += 1
    return k


def comprobar(q, k, delta=DELTA):
    """Las dos desigualdades que deciden k: q^-k < delta y q^-(k-1) >= delta."""
    basta = Fraction(1, q ** k) < delta
    no_basta = Fraction(1, q ** (k - 1)) >= delta
    return basta, no_basta


def fig1():
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ks = list(range(1, 36))
    ax.semilogy(ks, [2.0 ** -k for k in ks], "o-", color=AZUL, ms=4, label="q = 2: error ≤ 2⁻ᵏ")
    ks2 = [1, 2, 3]
    ax.semilogy(ks2, [2.0 ** (-16 * k) for k in ks2], "s-", color=NARANJA, label="q = 2¹⁶: error ≤ 2⁻¹⁶ᵏ")
    ax.axhline(1e-9, color=ROJO, ls="--", label="10⁻⁹")
    ax.annotate("k = 30", (30, 2.0 ** -30), xytext=(24, 1e-12), arrowprops=dict(arrowstyle="->", color=AZUL),
                color=AZUL, fontsize=9)
    ax.annotate("k = 2", (2, 2.0 ** -32), xytext=(4, 1e-13), arrowprops=dict(arrowstyle="->", color=NARANJA),
                color=NARANJA, fontsize=9)
    ax.set_xlabel("rondas k"); ax.set_ylabel("cota del error")
    ax.set_title("Rondas necesarias para error < 10⁻⁹", fontsize=10)
    ax.legend(fontsize=8.5); ax.grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_error_por_rondas.png"), dpi=130)
    plt.close(fig)


def fig2(n):
    bs = list(range(1, 33))
    bits = [rondas(2 ** b) * n * b for b in bs]
    fig, ax = plt.subplots(figsize=(8, 4.2))
    cols = [NARANJA if b == 16 else (AZUL if b == 1 else GRIS) for b in bs]
    ax.bar(bs, bits, color=cols)
    ax.axhline(30 * n, color=ROJO, ls="--", lw=1.2, label=f"30 n = {30 * n} (la cantidad mínima, ⌈log₂ 10⁹⌉ n)")
    for b in bs:
        ax.text(b, bits[b - 1] + 300, str(rondas(2 ** b)), ha="center", fontsize=7)
    ax.set_xlabel("b (q = 2ᵇ); el número sobre cada barra es k")
    ax.set_ylabel(f"bits aleatorios (n = {n})")
    ax.set_ylim(0, max(bits) * 1.12)
    ax.set_title("Bits para error < 10⁻⁹: nunca menos de 30 n; el redondeo de k decide cuánto más", fontsize=10)
    ax.legend(fontsize=8.5); ax.grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_bits_segun_q.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    n = 1000
    for q, nombre in ((2, "q = 2"), (2 ** 16, "q = 2^16")):
        k = rondas(q)
        basta, no_basta = comprobar(q, k)
        assert basta and no_basta
        b = q.bit_length() - 1
        print(f"{nombre}: k = {k}. Comprobación exacta: q^k = {q ** k} > 10^9 es {q ** k > 10 ** 9}; "
              f"q^(k-1) = {q ** (k - 1)} <= 10^9 es {q ** (k - 1) <= 10 ** 9}")
        print(f"   cota del error con k rondas: {float(Fraction(1, q ** k)):.3e}; con k - 1: "
              f"{float(Fraction(1, q ** (k - 1))):.3e}")
        print(f"   bits con n = {n}: k * n * log2(q) = {k} * {n} * {b} = {k * n * b}; "
              f"multiplicaciones: 3 k n^2 = {3 * k * n * n}")
    print("q = 2^b, b = 1..32: (b, k, bits con n = 1000)")
    print("   " + ", ".join(f"({b}, {rondas(2 ** b)}, {rondas(2 ** b) * n * b})" for b in range(1, 33)))
    print("menos bits posible: b k >= log2(10^9) = 29.897..., es decir 30 bits por coordenada; "
          f"lo logran b en {[b for b in range(1, 33) if rondas(2 ** b) * b == 30]}")
    # simulación de la peor matriz con q = 2^16: una entrada mala
    random.seed(2)
    T, q = 200000, 2 ** 16
    pasan = sum(random.randrange(q) == 0 for _ in range(T))
    print(f"peor matriz (una sola entrada no nula: pasa si r_j = 0), q = 2^16, {T} rondas: pasan {pasan} "
          f"(se esperan {T / q:.2f})")
    fig1(); fig2(n)
    guardar_salida()
