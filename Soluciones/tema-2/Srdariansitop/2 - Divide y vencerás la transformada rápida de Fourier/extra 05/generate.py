"""Ejercicio 5 (tema 2, clase 2): enteros de un millón de dígitos con la FFT de punto
flotante (numpy.fft), agrupando los dígitos en base 10^k.

Para cada k: agrupa los dígitos (unidades primero, como en la §12), multiplica los
polinomios con numpy.fft.rfft/irfft de tamaño N (la menor potencia de dos >= m),
mide el error máximo contra los coeficientes exactos antes de redondear, redondea,
propaga los acarreos y compara el producto con el * de Python.

Los coeficientes exactos salen de partir cada coeficiente en trozos menores que 10^3
y hacer las convoluciones de los trozos (con valores de a lo sumo ~10^12, muy lejos
del límite de los float); se certifican evaluando en puntos al azar módulo un primo
(C(r) = A(r)·B(r) mod p) y comparando el producto final con el de Python.
"""
import functools
import math
import os
import random
import sys
import time
from fractions import Fraction

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

sys.set_int_max_str_digits(0)
print = functools.partial(print, flush=True)
OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: azul = producto correcto, rojo = producto equivocado, gris = umbral 1/2,
# naranja = C(1) contra 2^53.
AZUL, ROJO, GRIS, NARANJA, VERDE = "#2f6fdd", "#d64545", "#7b8794", "#e08a1e", "#2e9e5b"

DIGITOS = 1_000_000
P = 998244353


def agrupar(s, k):
    """Los coeficientes en base 10^k, unidades primero, a partir del string decimal."""
    r = []
    for fin in range(len(s), 0, -k):
        r.append(int(s[max(0, fin - k):fin]))
    return r


def conv_float(a, b):
    """Convolución con numpy.fft de tamaño N = la menor potencia de dos >= m."""
    m = len(a) + len(b) - 1
    N = 1
    while N < m:
        N *= 2
    fa = np.fft.rfft(np.asarray(a, dtype=np.float64), N)
    fb = np.fft.rfft(np.asarray(b, dtype=np.float64), N)
    return np.fft.irfft(fa * fb, N)[:m], N


def conv_exacta(a, b, k):
    """Coeficientes exactos (enteros de Python) partiendo en trozos < 10^3."""
    t = 3
    piezas = -(-k // t)
    A = np.asarray(a, dtype=np.int64)
    B = np.asarray(b, dtype=np.int64)
    pa = [(A // 10 ** (t * i)) % 10 ** t for i in range(piezas)]
    pb = [(B // 10 ** (t * i)) % 10 ** t for i in range(piezas)]
    m = len(a) + len(b) - 1
    total = [0] * m
    peor_distancia = 0.0
    acum = {}
    for i in range(piezas):
        for j in range(piezas):
            c, _ = conv_float(pa[i], pb[j])
            r = np.rint(c)
            peor_distancia = max(peor_distancia, float(np.max(np.abs(c - r))))
            acum[i + j] = acum.get(i + j, 0) + r.astype(np.int64)       # < 2^63: m·10^6·piezas
    for e, v in acum.items():
        f = 10 ** (t * e)
        vl = v.tolist()
        for q in range(m):
            total[q] += vl[q] * f
    return total, peor_distancia


def evaluar(coefs, r, p):
    v = 0
    for c in reversed(coefs):
        v = (v * r + c) % p
    return v


def certificar(a, b, c, rng):
    for _ in range(2):
        r = rng.randrange(2, P - 1)
        assert evaluar(c, r, P) == evaluar(a, r, P) * evaluar(b, r, P) % P
    return True


def acarreos(coefs, k):
    """De coeficientes enteros en base 10^k al string decimal del producto."""
    B = 10 ** k
    partes, acarreo = [], 0
    for v in coefs:
        acarreo, d = divmod(v + acarreo, B)
        partes.append(str(d).zfill(k))
    if acarreo < 0:                       # coeficientes basura: el "producto" sería negativo
        return None
    while acarreo:
        acarreo, d = divmod(acarreo, B)
        partes.append(str(d).zfill(k))
    s = "".join(reversed(partes)).lstrip("0")
    return s or "0"


def experimento():
    rng = random.Random(5)
    sx = str(rng.randrange(1, 10)) + "".join(rng.choice("0123456789") for _ in range(DIGITOS - 1))
    sy = str(rng.randrange(1, 10)) + "".join(rng.choice("0123456789") for _ in range(DIGITOS - 1))
    t = time.perf_counter()
    exacto = str(int(sx) * int(sy))
    print(f"x, y de {DIGITOS:,} dígitos; producto de Python con {len(exacto):,} dígitos "
          f"({time.perf_counter() - t:.1f} s con conversiones)")
    print(f"2^53 = {2 ** 53:.3e}")
    filas = []
    errores_por_k = {}
    for k in range(1, 8):
        a, b = agrupar(sx, k), agrupar(sy, k)
        t = time.perf_counter()
        c, N = conv_float(a, b)
        t_fft = time.perf_counter() - t
        exactos, dist = conv_exacta(a, b, k)
        certificar(a, b, exactos, rng)
        assert acarreos(exactos, k) == exacto
        cl = c.tolist()
        # error exacto: el float x es un racional exacto; con v >= 2^53, float(v) ya no lo es
        err = np.array([abs(x - v) if v < 2 ** 53 else float(abs(Fraction(x) - v))
                        for x, v in zip(cl, exactos)])
        emax = float(err.max())
        malos = sum(1 for x, v in zip(cl, exactos) if round(x) != v)
        rel = [int(round(x)) for x in c.tolist()]
        ok = acarreos(rel, k) == exacto
        cmax = max(exactos)
        C1 = (sum(a) * sum(b))
        filas.append((k, len(a), N, emax, malos, ok, cmax, C1, t_fft, dist))
        errores_por_k[k] = err
        grandes = [v for v in exactos if v > 2 ** 53]
        imposibles = sum(1 for v in grandes if float(v) != v)
        print(f"   k = {k}: coeficientes exactos > 2^53: {len(grandes):,}; de ellos, no representables "
              f"como float (ningún x redondea a ellos): {imposibles:,}")
        print(f"k = {k}: {len(a):>8,} coeficientes, N = 2^{int(math.log2(N))}, error máximo antes de "
              f"redondear = {emax:.3e}, coeficientes mal redondeados = {malos:,}, producto "
              f"{'CORRECTO' if ok else 'EQUIVOCADO'}; mayor coeficiente = {cmax:.3e}, "
              f"C(1) = {C1:.3e}; FFT {t_fft:.2f} s; (trozos exactos: distancia máx. "
              f"a un entero {dist:.1e})")
    for f in filas:
        print(f"k = {f[0]}: error máximo / mayor coeficiente = {f[3] / f[6]:.2e}; "
              f"mayor coeficiente / 2^53 = {f[6] / 2 ** 53:.3f}")
    print(f"épsilon de la máquina 2^-52 = {2 ** -52:.2e}")
    primer = next((f[0] for f in filas if not f[5]), None)
    print(f"primer k con el producto equivocado: {primer}")
    return filas, errores_por_k


# ----------------------------------------------------------------------------
# Figuras
# ----------------------------------------------------------------------------
def fig1(filas):
    fig, ax = plt.subplots(figsize=(9, 5))
    ks = [f[0] for f in filas]
    errs = [f[3] for f in filas]
    ax.semilogy(ks, errs, "-", color="#999")
    for k, e, ok in zip(ks, errs, [f[5] for f in filas]):
        ax.scatter([k], [e], s=70, color=AZUL if ok else ROJO, zorder=3)
        ax.annotate(f"{e:.1e}", (k, e), xytext=(6, -12), textcoords="offset points", fontsize=8)
    ax.axhline(0.5, color=GRIS, ls="--")
    ax.text(1, 0.6, "1/2: por encima, round puede dar el entero equivocado", color=GRIS, fontsize=9)
    ax.set_xlabel("k (dígitos por coeficiente, base 10^k)")
    ax.set_ylabel("error máximo antes de redondear")
    ax.set_title(f"Enteros de {DIGITOS:,} dígitos con numpy.fft: azul = producto correcto, rojo = equivocado")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_error_por_k.png"), dpi=130)
    plt.close(fig)


def fig2(filas):
    fig, axs = plt.subplots(1, 2, figsize=(13, 4.8))
    ks = [f[0] for f in filas]
    axs[0].semilogy(ks, [f[6] for f in filas], "o-", color=AZUL, label="mayor coeficiente del producto")
    axs[0].semilogy(ks, [f[7] for f in filas], "s-", color=NARANJA, label="C(1) = A(1)·B(1), mayor valor intermedio")
    axs[0].axhline(2 ** 53, color=GRIS, ls="--")
    axs[0].text(1, 2 ** 53 * 2, "2⁵³", color=GRIS)
    axs[0].set_xlabel("k")
    axs[0].set_title("Tamaños: coeficientes y valores intermedios")
    axs[0].legend(fontsize=8)
    axs[1].bar(ks, [f[8] for f in filas], color=VERDE)
    for k, f in zip(ks, filas):
        axs[1].text(k, f[8], f"N=2^{int(math.log2(f[2]))}", ha="center", va="bottom", fontsize=8)
    axs[1].set_xlabel("k")
    axs[1].set_ylabel("segundos (las tres FFT de numpy)")
    axs[1].set_title("Tiempo de la convolución en punto flotante")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_tamanos_y_tiempo.png"), dpi=130)
    plt.close(fig)


def fig3(filas, errores):
    """GIF: el histograma del error de cada coeficiente, un k por fotograma."""
    fig, ax = plt.subplots(figsize=(9, 4.8))
    ks = sorted(errores)

    def frame(q):
        ax.clear()
        k = ks[q]
        e = errores[k]
        e = e[e > 0]
        bins = np.logspace(-12, 8, 81)
        ax.hist(np.clip(e, 1e-12, 1e8), bins=bins, color=AZUL if filas[q][5] else ROJO)
        ax.set_xscale("log")
        ax.axvline(0.5, color=GRIS, ls="--")
        ax.set_xlim(1e-12, 1e8)
        ax.set_xlabel("|coeficiente en float − coeficiente exacto|")
        ax.set_ylabel("coeficientes")
        ax.set_title(f"k = {k}: {filas[q][1]:,} coeficientes por factor, N = 2^{int(math.log2(filas[q][2]))}; "
                     f"mal redondeados: {filas[q][4]:,}; producto {'correcto' if filas[q][5] else 'equivocado'}",
                     fontsize=10)
        return []

    anim = FuncAnimation(fig, frame, frames=len(ks))
    anim.save(os.path.join(OUT, "fig3_histograma_de_errores.gif"), writer=PillowWriter(fps=0.8), dpi=80)
    plt.close(fig)


if __name__ == "__main__":
    filas, errores = experimento()
    fig1(filas)
    fig2(filas)
    fig3(filas, errores)
