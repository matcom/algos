"""Ejercicio 9 (tema 2, clase 2): el invariante de fft_iter.

Invariante (n = 2^L, después de la etapa de bloques de tamaño m = 2^s, s = 0..L):
el bloque b (posiciones b·m .. b·m + m - 1) contiene la DFT de tamaño m de
(a_{r}, a_{r + h}, a_{r + 2h}, ..., a_{r + (m-1)h}), con h = n/m y r = rev_{L-s}(b).

El script copia fft_iter de la §9, le agrega un gancho que mira el arreglo después
de cada etapa, y comprueba el invariante contra la dft del capítulo, para n = 1 a 256
y los dos signos. También comprueba la identidad de los bits que usa la inducción.
"""
import cmath
import functools
import math
import os
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

print = functools.partial(print, flush=True)
OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: un color por bloque (ciclo de 8 tonos suaves), gris = bordes y texto auxiliar.
TONOS = ["#cfe0fb", "#fde2c2", "#cfeedd", "#f8d0d0", "#e3d7f5", "#fbf1b8", "#d4eef2", "#efd9c9"]
GRIS = "#666666"


def raiz(n, k):
    return cmath.exp(2j * math.pi * k / n)


def dft(a, signo=1):
    n = len(a)
    return [sum(a[j] * raiz(n, signo * j * k) for j in range(n)) for k in range(n)]


def invertir_bits(n):
    b = n.bit_length() - 1
    return [int(format(p, f"0{b}b")[::-1], 2) if b else 0 for p in range(n)]


def rev(x, bits):
    return int(format(x, f"0{bits}b")[::-1], 2) if bits else 0


def fft_iter(a, signo=1, gancho=None):
    """La de la §9; gancho(m, a) se llama con el arreglo después de cada etapa (y con m = 1 tras permutar)."""
    n = len(a)
    a = [a[r] for r in invertir_bits(n)]
    if gancho:
        gancho(1, a[:])
    m = 2
    while m <= n:
        w = [raiz(m, signo * k) for k in range(m // 2)]
        for s in range(0, n, m):
            for k in range(m // 2):
                i, j = s + k, s + k + m // 2
                t = w[k] * a[j]
                a[i], a[j] = a[i] + t, a[i] - t
        if gancho:
            gancho(m, a[:])
        m *= 2
    return a


def subsecuencia(n, m, b):
    """Los índices del bloque b en la etapa m, según el invariante."""
    L = n.bit_length() - 1
    s = m.bit_length() - 1
    h = n // m
    r = rev(b, L - s)
    return [r + j * h for j in range(m)]


def comprobar():
    rng = random.Random(9)
    etapas = 0
    peor = 0.0
    for L in range(0, 9):
        n = 2 ** L
        for signo in (1, -1):
            a = [complex(rng.uniform(-1, 1), rng.uniform(-1, 1)) for _ in range(n)]

            def gancho(m, arr):
                nonlocal etapas, peor
                for b in range(n // m):
                    idx = subsecuencia(n, m, b)
                    esperado = dft([a[q] for q in idx], signo)
                    err = max(abs(x - y) for x, y in zip(arr[b * m:(b + 1) * m], esperado))
                    peor = max(peor, err)
                    assert err < 1e-9, (n, m, b)
                etapas += 1

            fft_iter(a, signo, gancho)
    print(f"invariante comprobado después de cada etapa (incluida la permutación, m = 1): "
          f"n = 1 a 256, signos ±1, {etapas} etapas; error máximo {peor:.1e}")

    # identidad de los bits: rev_q(2b) = rev_{q-1}(b), rev_q(2b+1) = rev_{q-1}(b) + 2^{q-1}
    casos = 0
    for q in range(1, 13):
        for b in range(2 ** (q - 1)):
            assert rev(2 * b, q) == rev(b, q - 1)
            assert rev(2 * b + 1, q) == rev(b, q - 1) + 2 ** (q - 1)
            casos += 1
    print(f"identidad de los bits comprobada para q = 1 a 12 ({casos} casos)")

    # las mariposas de una etapa tocan pares disjuntos y cubren todo el arreglo
    for L in range(1, 11):
        n = 2 ** L
        m = 2
        while m <= n:
            pares = [(s + k, s + k + m // 2) for s in range(0, n, m) for k in range(m // 2)]
            vistos = [x for par in pares for x in par]
            assert sorted(vistos) == list(range(n))
            m *= 2
    print("en cada etapa, las n/2 mariposas tocan pares disjuntos que cubren las n posiciones (n = 2 a 1024)")

    # ejemplo n = 8
    print("n = 8, orden de las hojas:", invertir_bits(8))
    for m in (1, 2, 4, 8):
        print(f"   después de la etapa m = {m}:",
              ["(" + ",".join(f"a{q}" for q in subsecuencia(8, m, b)) + ")" for b in range(8 // m)])
    a = [1, 2, 3, 4, 5, 6, 7, 8]
    estado = {}
    fft_iter(a, 1, lambda m, arr: estado.__setitem__(m, arr))
    fmt = lambda zs: [complex(round(z.real, 3), round(z.imag, 3)) for z in zs]
    print("   con a = 1..8: tras m = 2:", fmt(estado[2]))
    print("   bloque 0 tras m = 2 = DFT(a0, a4) = DFT(1, 5) =", fmt(dft([1, 5])))
    print("   bloque 1 tras m = 2 = DFT(a2, a6) = DFT(3, 7) =", fmt(dft([3, 7])))
    print("   tras m = 4:", fmt(estado[4]))
    print("   bloque 0 tras m = 4 = DFT(a0, a2, a4, a6) = DFT(1, 3, 5, 7) =", fmt(dft([1, 3, 5, 7])))


# ----------------------------------------------------------------------------
# Figuras
# ----------------------------------------------------------------------------
def dibujar_etapas(ax, n, hasta):
    L = n.bit_length() - 1
    ms = [2 ** s for s in range(L + 1)]
    ax.axis("off")
    ax.set_xlim(-2.4, len(ms) * 3.2)
    ax.set_ylim(-0.6, n + 0.4)
    for col, m in enumerate(ms):
        if col > hasta:
            continue
        x0 = col * 3.2
        ax.text(x0 + 1.2, n + 0.05, "permutación" if m == 1 else f"etapa m = {m}", ha="center", fontsize=9)
        for b in range(n // m):
            idx = subsecuencia(n, m, b)
            y0 = n - (b + 1) * m
            ax.add_patch(plt.Rectangle((x0, y0 + 0.05), 2.4, m - 0.1, fc=TONOS[b % len(TONOS)], ec=GRIS))
            if m <= 2 or n <= 8:
                txt = "DFT(" + ",".join(f"a{q}" for q in idx) + ")"
            else:
                txt = f"DFT de a_r, a_(r+{n // m}), …\nr = {idx[0]}"
            fs = 8 if n <= 8 else 6
            ax.text(x0 + 1.2, y0 + m / 2, txt, ha="center", va="center", fontsize=fs)
    for p in range(n):
        ax.text(-0.3, n - p - 0.5, str(p), ha="right", va="center", fontsize=7, color=GRIS)
    ax.text(-1.6, n / 2, "posición", rotation=90, va="center", fontsize=8, color=GRIS)


def fig1():
    fig, ax = plt.subplots(figsize=(11, 5.6))
    dibujar_etapas(ax, 8, 99)
    ax.set_title("n = 8: después de cada etapa, el bloque b tiene la DFT de los a cuyo índice ≡ rev(b) (mód n/m),\n"
                 "en orden creciente; la primera mitad de cada bloque es el bloque 2b de antes y la segunda, el 2b + 1",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_bloques_n8.png"), dpi=130)
    plt.close(fig)


def fig2():
    """La identidad de los bits para q = 3: rev(2b) y rev(2b+1)."""
    q = 3
    fig, ax = plt.subplots(figsize=(10, 4.6))
    ax.axis("off")
    ax.set_xlim(0, 10)
    ax.set_ylim(-0.5, 2 ** (q - 1) + 1)
    ax.text(0.2, 2 ** (q - 1) + 0.4, "b (2 bits)", fontsize=10, weight="bold")
    ax.text(2.0, 2 ** (q - 1) + 0.4, "rev₂(b)", fontsize=10, weight="bold")
    ax.text(3.8, 2 ** (q - 1) + 0.4, "2b → rev₃(2b)", fontsize=10, weight="bold")
    ax.text(6.8, 2 ** (q - 1) + 0.4, "2b+1 → rev₃(2b+1)", fontsize=10, weight="bold")
    for b in range(2 ** (q - 1)):
        y = 2 ** (q - 1) - 1 - b
        r = rev(b, q - 1)
        ax.text(0.2, y, f"{b} = {b:02b}", fontsize=10, family="monospace")
        ax.text(2.0, y, f"{r:02b} = {r}", fontsize=10, family="monospace")
        ax.text(3.8, y, f"{2 * b:03b} → {rev(2 * b, q):03b} = {rev(2 * b, q)}", fontsize=10, family="monospace",
                color="#2f6fdd")
        ax.text(6.8, y, f"{2 * b + 1:03b} → {rev(2 * b + 1, q):03b} = {rev(2 * b + 1, q)} = {r} + 4",
                fontsize=10, family="monospace", color="#d64545")
    ax.set_title("El bit que se agrega abajo (0 en 2b, 1 en 2b+1) queda arriba al invertir: rev(2b) = rev(b) "
                 "y rev(2b+1) = rev(b) + 2^(q−1)", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_identidad_de_bits.png"), dpi=130)
    plt.close(fig)


def fig3():
    n = 16
    fig, ax = plt.subplots(figsize=(13, 7))

    def frame(e):
        ax.clear()
        dibujar_etapas(ax, n, e)
        m = 2 ** e
        ax.set_title(f"n = 16, después de la etapa m = {m}: {n // m} bloques, cada uno la DFT de {m} coeficientes "
                     f"con índices separados por n/m = {n // m}" if e else
                     "n = 16, después de la permutación por inversión de bits: cada posición p tiene a_rev(p)",
                     fontsize=10)
        return []

    anim = FuncAnimation(fig, frame, frames=5)
    anim.save(os.path.join(OUT, "fig3_etapas_n16.gif"), writer=PillowWriter(fps=0.7), dpi=70)
    plt.close(fig)


if __name__ == "__main__":
    comprobar()
    fig1()
    fig2()
    fig3()
