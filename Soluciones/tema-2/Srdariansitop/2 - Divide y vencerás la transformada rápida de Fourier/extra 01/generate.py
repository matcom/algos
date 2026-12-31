"""Ejercicio 1 (tema 2, clase 2): la DFT de (1, 2, 3, 4) con la recursión de la §5.

Copia `raiz`, `dft` y `fft` de la §4 y la §5, registra cada llamada de la recursión
(su entrada, las DFT de pares e impares y la combinación) y dibuja el árbol, la
traza de las combinaciones y los valores en el plano complejo.
"""
import cmath
import functools
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

print = functools.partial(print, flush=True)
OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: azul = pares, naranja = impares, verde = resultado, gris = raíces, rojo = factor ω^k.
AZUL, NARANJA, VERDE, GRIS, ROJO = "#2f6fdd", "#e08a1e", "#2e9e5b", "#9aa5b1", "#d64545"

A = [1, 2, 3, 4]


# ----------------------------------------------------------------------------
# Código del capítulo (§4, §5)
# ----------------------------------------------------------------------------
def raiz(n, k):
    return cmath.exp(2j * math.pi * k / n)


def dft(a, signo=1):
    n = len(a)
    return [sum(a[j] * raiz(n, signo * j * k) for j in range(n)) for k in range(n)]


def fft(a, signo=1, registro=None, prof=0):
    """La fft de la §5; `registro` guarda cada llamada para la traza."""
    n = len(a)
    if n == 1:
        if registro is not None:
            registro.append(dict(prof=prof, a=list(a), y=a[:], pasos=[]))
        return a[:]
    pares = fft(a[0::2], signo, registro, prof + 1)
    impares = fft(a[1::2], signo, registro, prof + 1)
    y = [0] * n
    pasos = []
    for k in range(n // 2):
        w = raiz(n, signo * k)
        t = w * impares[k]
        y[k], y[k + n // 2] = pares[k] + t, pares[k] - t
        pasos.append((k, w, t, y[k], y[k + n // 2]))
    if registro is not None:
        registro.append(dict(prof=prof, a=list(a), P=pares, I=impares, y=y, pasos=pasos))
    return y


def limpio(z):
    """Redondea a 12 decimales para imprimir sin ruido de punto flotante."""
    z = complex(round(z.real, 12) + 0.0, round(z.imag, 12) + 0.0)
    return z


def txt(z):
    z = limpio(z)
    re, im = int(z.real) if z.real == int(z.real) else z.real, int(z.imag) if z.imag == int(z.imag) else z.imag
    if im == 0:
        return f"{re}"
    if re == 0:
        return f"{im}i" if im not in (1, -1) else ("i" if im == 1 else "−i")
    s = "+" if im > 0 else "−"
    m = abs(im)
    return f"{re} {s} {'' if m == 1 else m}i"


def horner(a, x):
    r = 0
    for c in reversed(a):
        r = r * x + c
    return r


# ----------------------------------------------------------------------------
# Traza
# ----------------------------------------------------------------------------
def traza():
    reg = []
    y = fft(A, registro=reg)
    for r in reg:
        if "P" in r:
            print(f"llamada sobre {r['a']} (n = {len(r['a'])}): DFT pares = {[txt(z) for z in r['P']]}, "
                  f"DFT impares = {[txt(z) for z in r['I']]}")
            for k, w, t, yk, yk2 in r["pasos"]:
                n = len(r["a"])
                print(f"   k = {k}: ω_{n}^{k} = {txt(w)}, t = ω·I_{k} = {txt(t)}, "
                      f"y_{k} = {txt(yk)}, y_{k + n // 2} = {txt(yk2)}")
        else:
            print(f"hoja {r['a']}: DFT = {[txt(z) for z in r['y']]}")
    print("DFT de (1, 2, 3, 4) con fft:", [txt(z) for z in y])
    print("con dft (definición):       ", [txt(z) for z in dft(A)])
    print("A(i^k) con Horner:           ", [txt(horner(A, 1j ** k)) for k in range(4)])
    assert max(abs(u - v) for u, v in zip(y, dft(A))) < 1e-12
    print("suma de los y_k / 4 =", txt(sum(y) / 4), "(debe ser a_0 = 1)")
    return reg, y


# ----------------------------------------------------------------------------
# Figuras
# ----------------------------------------------------------------------------
def fig1(reg):
    """El árbol de recursión con la DFT de cada nodo."""
    fig, ax = plt.subplots(figsize=(11, 5.4))
    ax.axis("off")
    ax.set_xlim(0, 1)
    ax.set_ylim(-0.6, 2.7)
    pos = {(4, 0): (0.5, 2.1), (2, 0): (0.25, 1.1), (2, 1): (0.75, 1.1),
           (1, 0): (0.12, 0.1), (1, 1): (0.38, 0.1), (1, 2): (0.62, 0.1), (1, 3): (0.88, 0.1)}
    cont = {1: 0, 2: 0, 4: 0}
    nodos = []
    for r in reg:
        n = len(r["a"])
        nodos.append(((n, cont[n]), r))
        cont[n] += 1
    for (n, i), r in nodos:
        x, y = pos[(n, i)]
        col = VERDE if n == 4 else (AZUL if (n == 2 and i == 0) or (n == 1 and i in (0, 1)) else NARANJA)
        ax.text(x, y + 0.22, "entrada " + str(tuple(r["a"])) if n > 1 else str(tuple(r["a"])),
                ha="center", fontsize=10)
        ax.text(x, y - 0.08, "DFT = (" + ", ".join(txt(z) for z in r["y"]) + ")", ha="center",
                fontsize=10, color="white", bbox=dict(boxstyle="round", fc=col, ec="none"))
    for hijo, padre in [((2, 0), (4, 0)), ((2, 1), (4, 0)), ((1, 0), (2, 0)), ((1, 1), (2, 0)),
                        ((1, 2), (2, 1)), ((1, 3), (2, 1))]:
        (x1, y1), (x2, y2) = pos[hijo], pos[padre]
        ax.plot([x1, x2], [y1 + 0.38, y2 - 0.25], color="#bbb", lw=1, zorder=0)
    ax.text(0.25, 1.63, "pares: (a₀, a₂)", ha="center", color=AZUL, fontsize=9)
    ax.text(0.75, 1.63, "impares: (a₁, a₃)", ha="center", color=NARANJA, fontsize=9)
    ax.set_title("La recursión de la §5 sobre (1, 2, 3, 4): cada nodo combina las DFT de sus hijos",
                 fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_arbol_de_recursion.png"), dpi=130)
    plt.close(fig)


def fig2(reg):
    """GIF: cada combinación (k) de cada llamada, en el orden en que se ejecutan."""
    cuadros = []
    for r in reg:
        if "P" not in r:
            continue
        n = len(r["a"])
        for k, w, t, yk, yk2 in r["pasos"]:
            cuadros.append((r, n, k, w, t, yk, yk2))
    fig, ax = plt.subplots(figsize=(10, 4.4))

    def frame(q):
        ax.clear()
        ax.axis("off")
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 4.4)
        r, n, k, w, t, yk, yk2 = cuadros[q]
        ax.text(5, 4.05, f"llamada sobre {tuple(r['a'])}  (n = {n}, ω_{n} = {txt(raiz(n, 1))})",
                ha="center", fontsize=12)
        ax.text(1.4, 3.2, "P (pares)", color=AZUL, fontsize=11, ha="center")
        ax.text(1.4, 1.7, "I (impares)", color=NARANJA, fontsize=11, ha="center")
        for j, z in enumerate(r["P"]):
            ax.text(3 + 1.6 * j, 3.2, f"P_{j} = {txt(z)}", ha="center", fontsize=11,
                    bbox=dict(boxstyle="round", fc="#eef3fb" if j != k else "#c9dafb", ec=AZUL))
        for j, z in enumerate(r["I"]):
            ax.text(3 + 1.6 * j, 1.7, f"I_{j} = {txt(z)}", ha="center", fontsize=11,
                    bbox=dict(boxstyle="round", fc="#fdf1e3" if j != k else "#f7d3a6", ec=NARANJA))
        ax.text(7.6, 2.45, f"k = {k}:\nt = ω_{n}^{k} · I_{k} = {txt(w)} · {txt(r['I'][k])} = {txt(t)}",
                ha="center", fontsize=11, color=ROJO)
        ax.text(5, 0.55, f"y_{k} = P_{k} + t = {txt(yk)}          y_{k + n // 2} = P_{k} − t = {txt(yk2)}",
                ha="center", fontsize=12, color="white", bbox=dict(boxstyle="round", fc=VERDE, ec="none"))
        return []

    anim = FuncAnimation(fig, frame, frames=len(cuadros))
    anim.save(os.path.join(OUT, "fig2_traza_combinaciones.gif"), writer=PillowWriter(fps=0.5), dpi=80)
    plt.close(fig)


def fig3(y):
    """Los puntos ω_4^k y los valores y_k = A(ω_4^k) en el plano complejo."""
    fig, axs = plt.subplots(1, 2, figsize=(11, 5))
    ts = [i / 200 * 2 * math.pi for i in range(201)]
    axs[0].plot([math.cos(t) for t in ts], [math.sin(t) for t in ts], color="#ddd")
    for k in range(4):
        z = raiz(4, k)
        axs[0].scatter([z.real], [z.imag], color=GRIS, s=60, zorder=3)
        axs[0].annotate(f"ω₄^{k} = {txt(z)}", (z.real, z.imag), xytext=(8, 8), textcoords="offset points")
    axs[0].set_aspect("equal")
    axs[0].set_xlim(-1.6, 1.9)
    axs[0].set_ylim(-1.6, 1.6)
    axs[0].axhline(0, color="#eee", lw=0.6)
    axs[0].axvline(0, color="#eee", lw=0.6)
    axs[0].set_title("Los 4 puntos: las raíces cuartas de la unidad")
    for k, z in enumerate(y):
        z = limpio(z)
        axs[1].scatter([z.real], [z.imag], color=VERDE, s=70, zorder=3)
        axs[1].annotate(f"y_{k} = A(ω₄^{k}) = {txt(z)}", (z.real, z.imag), xytext=(6, 6),
                        textcoords="offset points", fontsize=9)
    axs[1].axhline(0, color="#ccc", lw=0.6)
    axs[1].axvline(0, color="#ccc", lw=0.6)
    axs[1].set_xlim(-4, 13)
    axs[1].set_ylim(-4, 4)
    axs[1].set_title("La DFT: los valores de A(x) = 1 + 2x + 3x² + 4x³")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_valores_en_el_plano.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    reg, y = traza()
    fig1(reg)
    fig2(reg)
    fig3(y)
