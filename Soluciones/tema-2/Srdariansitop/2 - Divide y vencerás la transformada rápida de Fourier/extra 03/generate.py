"""Ejercicio 3 (tema 2, clase 2): la DFT aplicada dos veces invierte la lista.

Comprueba DFT(DFT(a)) = n·(a0, a_{n-1}, ..., a1), y estudia `multiplicar_signo`,
que es el `multiplicar` de la §6 con signo=1 en la tercera FFT: devuelve
out[l] = c[(N - l) mod N]. Busca en forma exhaustiva los productos en los que el
error pasa inadvertido y los compara con la caracterización demostrada.
"""
import cmath
import functools
import itertools
import math
import os
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

print = functools.partial(print, flush=True)
OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: azul = entrada / correcto, naranja = salida con el error, verde = coincide,
# rojo = no coincide, gris = cero de relleno.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#b8c0c8"


# ----------------------------------------------------------------------------
# Código del capítulo (§4, §5, §6)
# ----------------------------------------------------------------------------
def raiz(n, k):
    return cmath.exp(2j * math.pi * k / n)


def dft(a, signo=1):
    n = len(a)
    return [sum(a[j] * raiz(n, signo * j * k) for j in range(n)) for k in range(n)]


def fft(a, signo=1):
    n = len(a)
    if n == 1:
        return a[:]
    pares, impares = fft(a[0::2], signo), fft(a[1::2], signo)
    y = [0] * n
    for k in range(n // 2):
        t = raiz(n, signo * k) * impares[k]
        y[k], y[k + n // 2] = pares[k] + t, pares[k] - t
    return y


def ingenua(a, b):
    c = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            c[i + j] += x * y
    return c


def multiplicar(a, b, signo_inversa=-1):
    """El multiplicar de la §6; con signo_inversa=1 es la variante del enunciado."""
    m = len(a) + len(b) - 1
    N = 1
    while N < m:
        N *= 2
    fa = fft(a + [0] * (N - len(a)))
    fb = fft(b + [0] * (N - len(b)))
    c = fft([u * v for u, v in zip(fa, fb)], signo=signo_inversa)
    return [round((z / N).real) for z in c[:m]]


def multiplicar_signo(a, b):
    return multiplicar(a, b, signo_inversa=1)


def N_de(m):
    N = 1
    while N < m:
        N *= 2
    return N


def prediccion(c):
    """Lo que la demostración dice que devuelve multiplicar_signo: c[(N - l) mod N]."""
    m = len(c)
    N = N_de(m)
    cc = c + [0] * (N - m)
    return [cc[(N - l) % N] for l in range(m)]


def pasa(c):
    """La caracterización: c_l = c_{N-l} para 1 <= l < m (con c_j = 0 si j >= m)."""
    return prediccion(c) == c


# ----------------------------------------------------------------------------
# Comprobaciones
# ----------------------------------------------------------------------------
def comprobar():
    rng = random.Random(3)
    for n in [1, 2, 4, 8, 16, 64, 256]:
        a = [complex(rng.uniform(-1, 1), rng.uniform(-1, 1)) for _ in range(n)]
        dos = fft(fft(a))
        esperado = [n * a[(-l) % n] for l in range(n)]
        assert max(abs(u - v) for u, v in zip(dos, esperado)) < 1e-8
        if n <= 64:
            dos_def = dft(dft(a))
            assert max(abs(u - v) for u, v in zip(dos_def, esperado)) < 1e-8
    print("DFT(DFT(a)) = n·(a0, a_{n-1}, ..., a1) para n = 1 a 256 (complejos al azar)")
    a = [1, 2, 3, 4]
    print("DFT(DFT(1, 2, 3, 4)) =", [round(z.real, 9) + 0 for z in fft(fft(a))])

    # multiplicar_signo devuelve c[(N - l) mod N]
    for _ in range(2000):
        a = [rng.randint(-9, 9) for _ in range(rng.randint(1, 40))]
        b = [rng.randint(-9, 9) for _ in range(rng.randint(1, 40))]
        assert multiplicar_signo(a, b) == prediccion(ingenua(a, b))
    print("2000 pares al azar: multiplicar_signo devuelve exactamente c[(N - l) mod N]")
    ej = ([1, 2], [3, 1, 4])
    print(f"(1 + 2x)(3 + x + 4x²): correcto {ingenua(*ej)}, con signo=1 {multiplicar_signo(*ej)}")
    ej2 = ([1, 1], [1, 1])
    print(f"(1 + x)²: correcto {ingenua(*ej2)}, con signo=1 {multiplicar_signo(*ej2)}")
    ej3 = ([1, 1], [1, 0, 1])
    print(f"(1 + x)(1 + x²): correcto {ingenua(*ej3)}, con signo=1 {multiplicar_signo(*ej3)}")
    ej4 = ([1, 2, 3], [1, 2, 3])
    print(f"(1 + 2x + 3x²)²: correcto {ingenua(*ej4)}, con signo=1 {multiplicar_signo(*ej4)}")

    # exhaustivo: factores con coeficientes en {-1, 0, 1, 2}, largos 1..3
    vals = [-1, 0, 1, 2]
    total = pasan = 0
    por_m = {}
    for na in range(1, 4):
        for nb in range(1, 4):
            for a in itertools.product(vals, repeat=na):
                for b in itertools.product(vals, repeat=nb):
                    c = ingenua(list(a), list(b))
                    ok = multiplicar_signo(list(a), list(b)) == c
                    assert ok == pasa(c)
                    m = na + nb - 1
                    t, p = por_m.get(m, (0, 0))
                    por_m[m] = (t + 1, p + ok)
                    total += 1
                    pasan += ok
    print(f"exhaustivo (coeficientes en {vals}, largos 1..3): {total} pares; "
          f"el error pasa inadvertido en {pasan}; la caracterización acierta en todos")
    for m in sorted(por_m):
        t, p = por_m[m]
        print(f"  m = {m} (N = {N_de(m)}): {p} de {t} pasan ({100 * p / t:.1f} %)")
    # con coeficientes distintos de cero en los extremos y al azar
    malos = 0
    for _ in range(5000):
        a = [rng.randint(1, 9) for _ in range(rng.randint(1, 30))]
        b = [rng.randint(1, 9) for _ in range(rng.randint(1, 30))]
        if multiplicar_signo(a, b) == ingenua(a, b):
            malos += 1
    print(f"5000 pares al azar con coeficientes en 1..9: pasa inadvertido en {malos}")
    return por_m


# ----------------------------------------------------------------------------
# Figuras
# ----------------------------------------------------------------------------
def fig1():
    """La permutación l -> -l mod n que hace aplicar dos veces la DFT, n = 8."""
    n = 8
    fig, ax = plt.subplots(figsize=(10, 3.8))
    ax.axis("off")
    for l in range(n):
        ax.text(l, 1, f"a{l}", ha="center", va="center", color="white", fontsize=12,
                bbox=dict(boxstyle="round", fc=AZUL, ec="none"))
        j = (-l) % n
        ax.text(l, -1, f"8·a{j}", ha="center", va="center", color="white", fontsize=11,
                bbox=dict(boxstyle="round", fc=NARANJA, ec="none"))
        ax.annotate("", xy=(l, -0.7), xytext=(j, 0.7),
                    arrowprops=dict(arrowstyle="->", color="#888", lw=1))
    ax.text(-1.2, 1, "a", fontsize=13, va="center", color=AZUL)
    ax.text(-1.2, -1, "DFT(DFT(a))", fontsize=11, va="center", color=NARANJA, ha="center")
    ax.set_xlim(-2, n)
    ax.set_ylim(-1.6, 1.6)
    ax.set_title("Aplicar dos veces la DFT (n = 8): la posición l recibe n·a_{−l mod n}. "
                 "a₀ se queda; el resto se invierte", fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_permutacion.png"), dpi=130)
    plt.close(fig)


def fig2():
    """El ejemplo del capítulo con la tercera FFT mal: correcto contra devuelto."""
    casos = [([1, 2], [3, 1, 4], "(1 + 2x)(3 + x + 4x²)"),
             ([1, 2, 3], [1, 2, 3], "(1 + 2x + 3x²)²"),
             ([1, 1], [1, 0, 1], "(1 + x)(1 + x²)")]
    fig, axs = plt.subplots(1, 3, figsize=(14, 4.2))
    for ax, (a, b, nombre) in zip(axs, casos):
        c = ingenua(a, b)
        d = multiplicar_signo(a, b)
        xs = range(len(c))
        ax.bar([x - 0.2 for x in xs], c, width=0.4, color=AZUL, label="correcto (ingenua)")
        ax.bar([x + 0.2 for x in xs], d, width=0.4,
               color=[VERDE if u == v else ROJO for u, v in zip(c, d)], label="con signo=1")
        for x, u, v in zip(xs, c, d):
            ax.text(x - 0.2, u, str(u), ha="center", va="bottom", fontsize=8, color=AZUL)
            ax.text(x + 0.2, v, str(v), ha="center", va="bottom", fontsize=8,
                    color=VERDE if u == v else ROJO, weight="bold")
        ax.set_ylim(0, max(c) * 1.3)
        ax.set_xticks(list(xs))
        ax.set_xticklabels([f"c{x}" for x in xs])
        ok = "pasa inadvertido" if c == d else "sale mal"
        ax.set_title(f"{nombre}\nN = {N_de(len(c))}: {ok}", fontsize=10)
        ax.legend(fontsize=8)
    fig.suptitle("La tercera FFT con signo=1 devuelve (c₀, c_{N−1}, c_{N−2}, …): verde = coincide, rojo = no",
                 fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_ejemplos.png"), dpi=130)
    plt.close(fig)


def fig3(por_m):
    fig, ax = plt.subplots(figsize=(9, 4.4))
    ms = sorted(por_m)
    ax.bar(ms, [100 * por_m[m][1] / por_m[m][0] for m in ms], color=NARANJA)
    for m in ms:
        t, p = por_m[m]
        ax.text(m, 100 * p / t + 2, f"{p}/{t}", ha="center", fontsize=9)
    ax.set_xticks(ms)
    ax.set_xticklabels([f"m = {m}\nN = {N_de(m)}" for m in ms])
    ax.set_ylim(0, 112)
    ax.set_ylabel("% de los pares en que pasa inadvertido")
    ax.set_title("Exhaustivo con coeficientes en {−1, 0, 1, 2}: con m ≤ 2 siempre pasa;\n"
                 "con m ≥ 3 solo si se cumple la simetría c_l = c_{N−l}", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_cuando_pasa.png"), dpi=130)
    plt.close(fig)


def fig4():
    """GIF: a, DFT(a) y DFT(DFT(a))/n para n = 8."""
    n = 8
    a = [3, 1, 4, 1, 5, 9, 2, 6]
    y1 = fft(a)
    y2 = [z / n for z in fft(y1)]
    cuadros = [("a", [complex(v) for v in a]), ("DFT(a)", y1), ("DFT(DFT(a)) / n", y2)]
    fig, ax = plt.subplots(figsize=(9, 4.4))

    def frame(q):
        ax.clear()
        nombre, v = cuadros[q]
        ax.bar([x - 0.2 for x in range(n)], [z.real for z in v], width=0.4, color=AZUL, label="parte real")
        ax.bar([x + 0.2 for x in range(n)], [z.imag for z in v], width=0.4, color=NARANJA,
               label="parte imaginaria")
        ax.set_xticks(range(n))
        ax.axhline(0, color="#999", lw=0.6)
        ax.set_ylim(-16, 32)
        ax.legend(loc="upper right", fontsize=8)
        extra = ""
        if q == 2:
            extra = "\n= (a₀, a₇, a₆, …, a₁) = " + str(tuple(round(z.real) for z in v))
        ax.set_title(f"{nombre}{extra}", fontsize=11)
        return []

    anim = FuncAnimation(fig, frame, frames=3)
    anim.save(os.path.join(OUT, "fig4_dos_veces.gif"), writer=PillowWriter(fps=0.5), dpi=80)
    plt.close(fig)


if __name__ == "__main__":
    por_m = comprobar()
    fig1()
    fig2()
    fig3(por_m)
    fig4()
