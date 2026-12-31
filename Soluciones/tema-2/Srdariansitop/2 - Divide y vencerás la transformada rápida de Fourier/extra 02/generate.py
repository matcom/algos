"""Ejercicio 2 (tema 2, clase 2): la fft de la §5 hace exactamente (n/2) log2 n
multiplicaciones por potencias de ω_n.

Copia la `fft` de la §5 y cuenta, sin cambiar lo que calcula, cada multiplicación
`raiz(n, signo * k) * impares[k]`, en total y por nivel de la recursión. Compara con
la recurrencia exacta M(1) = 0, M(n) = 2 M(n/2) + n/2 y con su solución.
"""
import cmath
import functools
import math
import os
import random
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

print = functools.partial(print, flush=True)
OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: azul = llamadas, rojo = multiplicaciones, verde = fórmula, gris = hojas.
AZUL, ROJO, VERDE, GRIS = "#2f6fdd", "#d64545", "#2e9e5b", "#9aa5b1"


def raiz(n, k):
    return cmath.exp(2j * math.pi * k / n)


def dft(a, signo=1):
    n = len(a)
    return [sum(a[j] * raiz(n, signo * j * k) for j in range(n)) for k in range(n)]


def fft(a, signo=1, cuenta=None, prof=0):
    """La fft de la §5. cuenta[prof] suma las multiplicaciones por ω de ese nivel;
    cuenta['triviales'] las que son por ω^0 = 1."""
    n = len(a)
    if n == 1:
        return a[:]
    pares = fft(a[0::2], signo, cuenta, prof + 1)
    impares = fft(a[1::2], signo, cuenta, prof + 1)
    y = [0] * n
    for k in range(n // 2):
        t = raiz(n, signo * k) * impares[k]           # la multiplicación que se cuenta
        if cuenta is not None:
            cuenta[prof] += 1
            if k == 0:
                cuenta["triviales"] += 1
            if 4 * k == n:
                cuenta["por_i"] += 1
        y[k], y[k + n // 2] = pares[k] + t, pares[k] - t
    return y


def M(n):
    """La recurrencia exacta."""
    return 0 if n == 1 else 2 * M(n // 2) + n // 2


def comprobar():
    rng = random.Random(2)
    print(f"{'n':>7} {'contadas':>9} {'M(n)':>9} {'(n/2)log2 n':>12} {'no triviales':>13} "
          f"{'(n/2)log2 n - n + 1':>20}")
    filas = []
    for e in range(0, 17):
        n = 2 ** e
        a = [rng.uniform(-1, 1) for _ in range(n)]
        c = defaultdict(int)
        y = fft(a, cuenta=c)
        if n <= 256:
            assert max((abs(u - v) for u, v in zip(y, dft(a))), default=0) < 1e-9
        tot = sum(v for k, v in c.items() if isinstance(k, int))
        formula = n // 2 * e
        assert tot == M(n) == formula
        no_triv = tot - c["triviales"]
        assert no_triv == (formula - n + 1 if n >= 1 else 0)
        porniv = [c[i] for i in range(e)]
        assert all(v == n // 2 for v in porniv)
        filas.append((n, tot, no_triv, c["por_i"]))
        print(f"{n:>7} {tot:>9} {M(n):>9} {formula:>12} {no_triv:>13} {formula - n + 1:>20}")
    print("en todos los n = 2^0 .. 2^16: contadas = M(n) = (n/2) log2 n, y cada nivel hace n/2")
    print("fft == dft para n <= 256")
    n = 1024
    c = defaultdict(int)
    fft([0.0] * n, cuenta=c)
    print(f"n = 1024: por nivel {[c[i] for i in range(10)]}; por ω^0 = 1: {c['triviales']} "
          f"(= n - 1 = {n - 1}); por i: {c['por_i']}")
    return filas


# ----------------------------------------------------------------------------
# Figuras
# ----------------------------------------------------------------------------
def fig1():
    """El árbol de recursión de n = 16 con las multiplicaciones de cada llamada."""
    n = 16
    L = int(math.log2(n))
    fig, ax = plt.subplots(figsize=(12, 5.6))
    ax.axis("off")
    for i in range(L + 1):
        llamadas = 2 ** i
        tam = n // llamadas
        for j in range(llamadas):
            x = (j + 0.5) / llamadas
            y = L - i
            mult = tam // 2 if tam > 1 else 0
            ax.text(x, y, f"{tam}", ha="center", va="center", fontsize=10 if i < 4 else 8,
                    color="white", bbox=dict(boxstyle="circle", fc=AZUL if tam > 1 else GRIS, ec="none"))
            if tam > 1:
                ax.text(x, y - 0.32, f"×{mult}", ha="center", fontsize=8 if i < 3 else 7, color=ROJO)
                for h in (0, 1):
                    xh = (2 * j + h + 0.5) / (2 * llamadas)
                    ax.plot([x, xh], [y - 0.45, y - 0.8], color="#ccc", lw=0.8, zorder=0)
        if i < L:
            ax.text(1.04, L - i, f"nivel {i}: {llamadas} × {tam // 2} = {n // 2}", fontsize=10,
                    color=ROJO, va="center")
        else:
            ax.text(1.04, 0, f"nivel {i}: {llamadas} hojas, 0", fontsize=10, color=GRIS, va="center")
    ax.set_xlim(0, 1.3)
    ax.set_ylim(-0.6, L + 0.5)
    ax.set_title(f"n = {n}: cada llamada de tamaño m hace m/2 multiplicaciones (rojo); "
                 f"cada nivel interno suma n/2 = {n // 2}, y hay log₂ n = {L} niveles internos",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_arbol_de_multiplicaciones.png"), dpi=130)
    plt.close(fig)


def fig2(filas):
    fig, axs = plt.subplots(1, 2, figsize=(13, 4.6))
    ns = [f[0] for f in filas]
    axs[0].loglog(ns[1:], [f[1] for f in filas][1:], "o", color=ROJO, label="contadas en la fft", base=2)
    axs[0].loglog(ns[1:], [n / 2 * math.log2(n) for n in ns[1:]], "-", color=VERDE,
                  label="(n/2) log₂ n", base=2)
    axs[0].loglog(ns[2:], [f[2] for f in filas][2:], "s", color=AZUL, ms=4,
                  label="sin contar las por ω⁰ = 1", base=2)
    axs[0].set_xlabel("n")
    axs[0].set_ylabel("multiplicaciones por potencias de ω")
    axs[0].set_title("Contadas contra la fórmula, n = 2 a 2¹⁶")
    axs[0].legend()
    axs[1].plot(ns[1:], [f[1] / (n / 2 * math.log2(n)) for f, n in zip(filas[1:], ns[1:])], "o-",
                color=ROJO)
    axs[1].set_xscale("log", base=2)
    axs[1].set_ylim(0.9, 1.1)
    axs[1].set_xlabel("n")
    axs[1].set_ylabel("contadas / ((n/2) log₂ n)")
    axs[1].set_title("La razón es exactamente 1 en todos los n")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_contadas_contra_formula.png"), dpi=130)
    plt.close(fig)


def fig3():
    """GIF: la recurrencia desenrollada, un nivel por fotograma, n = 32."""
    n = 32
    L = int(math.log2(n))
    fig, ax = plt.subplots(figsize=(9, 4.6))

    def frame(t):
        ax.clear()
        niveles = list(range(L))
        vals = [n // 2 if i <= t else 0 for i in niveles]
        ax.bar(niveles, vals, color=[ROJO if i <= t else "#eee" for i in niveles])
        for i in range(min(t + 1, L)):
            ax.text(i, n // 2 + 0.4, f"2^{i}·{n >> (i + 1)}", ha="center", fontsize=9)
        ax.set_ylim(0, n // 2 + 3)
        ax.set_xticks(niveles)
        ax.set_xlabel("nivel i de la recursión (llamadas de tamaño n/2^i)")
        ax.set_ylabel("multiplicaciones del nivel")
        acumulado = (n // 2) * min(t + 1, L)
        ax.set_title(f"n = {n}: M(n) = 2M(n/2) + n/2 desenrollada; acumulado hasta el nivel "
                     f"{min(t, L - 1)}: {acumulado}" + (f" = (n/2)·log₂ n = {n // 2}·{L}" if t >= L - 1 else ""),
                     fontsize=10)
        return []

    anim = FuncAnimation(fig, frame, frames=L + 1)
    anim.save(os.path.join(OUT, "fig3_recurrencia_por_niveles.gif"), writer=PillowWriter(fps=1), dpi=80)
    plt.close(fig)


if __name__ == "__main__":
    filas = comprobar()
    fig1()
    fig2(filas)
    fig3()
