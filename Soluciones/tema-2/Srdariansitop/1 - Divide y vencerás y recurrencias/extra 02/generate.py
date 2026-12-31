"""Ejercicio 2 (tema 2, clase 1): T(n) = 2T(n/2) + n / log2 n, con n = 2^L.

Evalúa la recurrencia con fracciones exactas, comprueba la forma cerrada
T(2^L) = 2^L (T(1) + H_L) y genera las figuras de la solución.
"""
import math
import os
from fractions import Fraction

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: azul = este ejercicio, gris = mergesort (caso r = 1), naranja = n·log2 n,
# verde = cotas/forma cerrada, rojo = lo que el teorema exigiría.
AZUL, GRIS, NARANJA, VERDE, ROJO = "#2f6fdd", "#7b8794", "#e08a1e", "#2e9e5b", "#d64545"


def T_recurrencia(L, T1):
    """T(2^L) iterando la recurrencia exactamente: T(2^k) = 2 T(2^(k-1)) + 2^k / k."""
    T = Fraction(T1)
    for k in range(1, L + 1):
        T = 2 * T + Fraction(2 ** k, k)
    return T


def H(L):
    return sum(Fraction(1, j) for j in range(1, L + 1))


def trabajo_niveles(L):
    """Trabajo del nivel i = 0..L-1: 2^i nodos de tamaño 2^(L-i), cada uno (2^(L-i)) / (L-i)."""
    return [Fraction(2 ** i * 2 ** (L - i), L - i) for i in range(L)]


def comprobar():
    for T1 in (0, 1, 7):
        for L in range(0, 61):
            assert T_recurrencia(L, T1) == 2 ** L * (T1 + H(L)), (T1, L)
    for L in range(1, 41):
        assert sum(trabajo_niveles(L)) == 2 ** L * H(L)
        assert math.log(L + 1) <= float(H(L)) <= 1 + math.log(L)
    print("T(2^L) = 2^L (T(1) + H_L) exacto para L = 0..60 y T(1) en {0, 1, 7}")
    print("suma de los niveles = n·H_L para L = 1..40")
    print("ln(L+1) <= H_L <= 1 + ln L para L = 1..40")


# ----------------------------------------------------------------------------
def fig1():
    L = 10
    n = 2 ** L
    w = [float(v) for v in trabajo_niveles(L)]
    fig, ax = plt.subplots(figsize=(11, 5))
    xs = list(range(L))
    ax.bar([x - 0.2 for x in xs], [n] * L, 0.4, color=GRIS, label="2T(n/2) + n  (mergesort): n por nivel")
    ax.bar([x + 0.2 for x in xs], w, 0.4, color=AZUL, label="2T(n/2) + n/log₂n: n/(L−i) por nivel")
    for x, v in zip(xs, w):
        ax.text(x + 0.2, v + 12, f"n/{L - x}", ha="center", fontsize=9, color=AZUL)
    ax.set_xticks(xs)
    ax.set_xlabel("nivel i del árbol")
    ax.set_ylabel("trabajo del nivel")
    ax.set_title(f"Trabajo por nivel con n = 2^{L} = {n}: crece hacia las hojas, pero no "
                 f"geométricamente\n(suma = n·H_{L} = {sum(w):.1f}  frente a  n·L = {n * L})")
    ax.set_ylim(0, n * 1.4)
    ax.legend(loc="upper left", ncol=2)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_trabajo_por_nivel.png"), dpi=130)
    plt.close(fig)


def fig2():
    L = 4
    n = 2 ** L
    fig, ax = plt.subplots(figsize=(13, 6.2))
    ax.axis("off")
    for i in range(L + 1):
        cant = 2 ** i
        tam = 2 ** (L - i)
        y = -i
        for k in range(cant):
            x = (k + 0.5) / cant * 16
            if i < L:
                for h in (2 * k, 2 * k + 1):
                    xh = (h + 0.5) / (2 * cant) * 16
                    ax.plot([x, xh], [y - 0.18, y - 0.82], color=GRIS, lw=1, zorder=1)
            etiqueta = f"{tam}/{L - i}" if i < L else "T(1)"
            ax.text(x, y, etiqueta, ha="center", va="center", fontsize=10 if i < 3 else 8.5,
                    bbox=dict(boxstyle="round,pad=0.3", fc="#eaf1fc" if i < L else "#e6f5ec",
                              ec=AZUL if i < L else VERDE), zorder=2)
        if i < L:
            txt = f"nivel {i}: {cant} × {tam}/{L - i} = n/{L - i} = {Fraction(n, L - i)}"
        else:
            txt = f"hojas: {cant} × T(1) = n·T(1)"
        ax.text(16.6, y, txt, va="center", fontsize=11, color=AZUL if i < L else VERDE)
    ax.set_xlim(-0.3, 23)
    ax.set_ylim(-L - 0.6, 0.6)
    ax.set_title(f"Árbol de recursión para n = 2^{L} = {n}: cada nodo de tamaño s trabaja s/log₂ s\n"
                 f"T(16) = 16·(1/4 + 1/3 + 1/2 + 1) + 16·T(1) = 16·H₄ + 16·T(1) = "
                 f"{float(n * H(L)):.2f} + 16·T(1)", fontsize=12)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_arbol_de_recursion.png"), dpi=130)
    plt.close(fig)


def fig3():
    Ls = list(range(1, 61))
    razon = [float(T_recurrencia(L, 0)) / 2 ** L for L in Ls]
    fig, axs = plt.subplots(1, 2, figsize=(14, 5))
    axs[0].plot(Ls, razon, "o", ms=4, color=AZUL, label="T(n)/n (recurrencia, T(1) = 0)")
    axs[0].plot(Ls, [math.log(L) + 0.5772156649 for L in Ls], color=VERDE, lw=2,
                label="ln L + γ  (≈ H_L)")
    axs[0].plot(Ls, [math.log(L + 1) for L in Ls], "--", color=GRIS, label="ln(L+1)  (cota inferior)")
    axs[0].plot(Ls, [1 + math.log(L) for L in Ls], ":", color=GRIS, lw=2, label="1 + ln L  (cota superior)")
    axs[0].set_xlabel("L = log₂ n")
    axs[0].set_title("T(n)/n = H_L: crece como ln log₂ n")
    axs[0].legend()
    axs[1].plot(Ls, [1] * len(Ls), color=GRIS, lw=2, label="n  →  T(n)/n constante")
    axs[1].plot(Ls, razon, color=AZUL, lw=2.5, label="este T(n)  =  n·H_L")
    axs[1].plot(Ls, Ls, color=NARANJA, lw=2, label="n log₂ n  →  T(n)/n = L")
    axs[1].set_yscale("log")
    axs[1].set_xlabel("L = log₂ n")
    axs[1].set_ylabel("T(n)/n (escala log)")
    axs[1].set_title("Θ(n log log n) queda estrictamente entre Θ(n) y Θ(n log n)")
    axs[1].legend()
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_crecimiento.png"), dpi=130)
    plt.close(fig)


def fig4():
    L = 30
    w = trabajo_niveles(L)
    r = [float(w[i + 1] / w[i]) for i in range(L - 1)]
    fig, ax = plt.subplots(figsize=(11, 4.8))
    ax.plot(range(L - 1), r, "o-", color=AZUL, label="razón nivel i+1 / nivel i = (L−i)/(L−i−1)")
    ax.axhline(1, color=GRIS, lw=2, label="r = 1 (mergesort)")
    ax.set_ylim(0.9, 2.1)
    ax.set_xlabel(f"nivel i  (n = 2^{L})")
    ax.set_ylabel("razón entre niveles consecutivos")
    ax.set_title("No hay una razón fija r = a/b^d: los niveles de arriba se parecen a r = 1 "
                 "y el último dobla al penúltimo")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig4_razon_entre_niveles.png"), dpi=130)
    plt.close(fig)


def fig5():
    ks = list(range(1, 201))
    fig, ax = plt.subplots(figsize=(11, 5))
    for d, col in [(1.0, ROJO), (0.99, NARANJA), (0.95, VERDE), (0.9, AZUL)]:
        # log2 de f(n)/n^d con n = 2^k: k(1 - d) - log2 k
        ax.plot(ks, [k * (1 - d) - math.log2(k) for k in ks], color=col, lw=2,
                label=f"d = {d:g}")
    ax.axhline(0, color=GRIS, lw=1)
    ax.set_xlabel("k = log₂ n")
    ax.set_ylabel("log₂( f(n) / n^d )")
    ax.set_title("f(n) = n/log₂ n no es Θ(n^d) para ningún d: con d = 1 el cociente → 0,\n"
                 "con d < 1 termina subiendo sin cota (aunque tarde)")
    ax.legend(title="f(n)/n^d")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig5_f_no_es_potencia.png"), dpi=130)
    plt.close(fig)


def fig6():
    L = 12
    n = 2 ** L
    w = [float(v) for v in trabajo_niveles(L)]
    fig, axs = plt.subplots(1, 2, figsize=(13, 5))

    def cuadro(t):
        for ax in axs:
            ax.clear()
        hechos = min(t, L)
        cols = [AZUL if i < hechos else "#d5dde8" for i in range(L)]
        axs[0].bar(range(L), w, color=cols)
        axs[0].set_xticks(range(L))
        axs[0].set_xlabel("nivel i")
        axs[0].set_ylabel("trabajo n/(L−i)")
        axs[0].set_ylim(0, n * 1.08)
        axs[0].set_title(f"n = 2^{L}: sumando los niveles 0..{hechos - 1}" if hechos else
                         f"n = 2^{L}: niveles del árbol")
        acum = [sum(w[:i + 1]) / n for i in range(hechos)]
        axs[1].plot(range(1, hechos + 1), acum, "o-", color=AZUL, label="Σ / n  (= H parcial)")
        axs[1].axhline(float(H(L)), color=VERDE, ls="--", label=f"H_{L} = {float(H(L)):.3f}")
        axs[1].axhline(L, color=NARANJA, ls=":", label=f"L = {L} (sería n log n)")
        axs[1].set_xlim(0.5, L + 0.5)
        axs[1].set_ylim(0, L + 1)
        axs[1].set_xlabel("niveles sumados")
        axs[1].set_title("trabajo acumulado / n")
        axs[1].legend(loc="upper left")
        fig.suptitle("Los últimos niveles aportan 1, 1/2, 1/3, …: la suma es n·H_L, no n·L",
                     fontsize=12)

    anim = FuncAnimation(fig, cuadro, frames=L + 3, interval=800)
    anim.save(os.path.join(OUT, "fig6_suma_de_niveles.gif"), writer=PillowWriter(fps=1.2), dpi=70)
    plt.close(fig)


if __name__ == "__main__":
    comprobar()
    for L in (4, 10, 20, 40, 60):
        t = T_recurrencia(L, 0)
        print(f"L = {L:>2}: T(2^L)/2^L = H_L = {float(t) / 2 ** L:.4f}   "
              f"ln L + γ = {math.log(L) + 0.5772156649:.4f}   L = {L}")
    print("T(16) con T(1)=0:", T_recurrencia(4, 0), "=", float(T_recurrencia(4, 0)))
    w = trabajo_niveles(30)
    print("razón último/penúltimo nivel (L=30):", w[-1] / w[-2],
          " razón nivel 1/nivel 0:", float(w[1] / w[0]))
    k_cruce = next(k for k in range(2, 10 ** 6) if k * (1 - 0.9) - math.log2(k) > 0)
    print("con d = 0.9, f(n)/n^d supera 1 desde log2 n =", k_cruce)
    fig1()
    fig2()
    fig3()
    fig4()
    fig5()
    fig6()
    print("figuras generadas en", OUT)
