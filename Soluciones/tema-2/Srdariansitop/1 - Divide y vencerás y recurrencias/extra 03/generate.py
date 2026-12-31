"""Ejercicio 3 (tema 2, clase 1): T(n) = 2T(sqrt n) + log2 n con un cambio de variable.

Comprueba la forma cerrada T(2^(2^k)) = 2^k (T(2) + k) con enteros exactos, evalúa la
versión con piso T(n) = 2T(isqrt(n)) + log2 n para todo n y genera las figuras.
"""
import math
import os
from functools import lru_cache

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: azul = T(n) original, naranja = S(m) tras el cambio de variable,
# verde = forma cerrada / cotas, gris = auxiliares.
AZUL, NARANJA, VERDE, GRIS, ROJO = "#2f6fdd", "#e08a1e", "#2e9e5b", "#7b8794", "#d64545"
C0 = 1                       # T(2), la constante del caso base usada en las figuras


# ----------------------------------------------------------------------------
# Recurrencia exacta sobre n = 2^(2^k): se representa n por m = log2 n (entero)
# ----------------------------------------------------------------------------
def T_torre(k, c0):
    """T(2^(2^k)) iterando T(n) = 2T(sqrt n) + log2 n desde T(2) = c0."""
    T = c0                   # k = 0: n = 2
    for j in range(1, k + 1):
        T = 2 * T + 2 ** j   # sqrt(2^(2^j)) = 2^(2^(j-1)),  log2 n = 2^j
    return T


def S(m, c0):
    """S(m) = T(2^m) para m potencia de 2: S(m) = 2 S(m/2) + m, S(1) = c0."""
    return c0 if m == 1 else 2 * S(m // 2, c0) + m


# ----------------------------------------------------------------------------
# Versión con piso, para todo n >= 2: T(n) = 2 T(isqrt n) + log2 n, T(2) = T(3) = c0
# ----------------------------------------------------------------------------
@lru_cache(maxsize=None)
def T_piso(n, c0=C0):
    if n < 4:
        return float(c0)
    return 2 * T_piso(math.isqrt(n), c0) + math.log2(n)


def comprobar():
    for c0 in (0, 1, 5):
        for k in range(0, 40):
            assert T_torre(k, c0) == 2 ** k * (c0 + k) == S(2 ** k, c0), (c0, k)
    print("T(2^(2^k)) = 2^k (T(2) + k) = S(2^k) exacto para k = 0..39 y T(2) en {0, 1, 5}")
    # monotonía de la versión con piso (lema de la extensión), hasta 2^20
    prev = T_piso(2)
    for n in range(3, 2 ** 20 + 1):
        t = T_piso(n)
        assert t >= prev - 1e-9, n
        prev = t
    print("versión con piso: no decreciente para 2 <= n <= 2^20")
    # cotas de la extensión: (1/4)·log n·loglog n <= T(n) <= 2(c0+2)·log n·loglog n, n >= 16
    peor_bajo, peor_alto = math.inf, 0.0
    for e in range(4, 4097):            # n = 2^e, y n = 2^e - 1, 2^e + 1
        for n in (2 ** e - 1, 2 ** e, 2 ** e + 1):
            if n < 16:
                continue
            g = math.log2(n) * math.log2(math.log2(n))
            peor_bajo = min(peor_bajo, T_piso(n) / g)
            peor_alto = max(peor_alto, T_piso(n) / g)
    assert peor_bajo >= 0.25 and peor_alto <= 2 * (C0 + 2)
    print(f"versión con piso, 16 <= n <= 2^4096 (muestras 2^e y 2^e ± 1): "
          f"T(n) / (log2 n · log2 log2 n) entre {peor_bajo:.3f} y {peor_alto:.3f}")
    return peor_bajo, peor_alto


# ----------------------------------------------------------------------------
def fig1():
    fig, ax = plt.subplots(figsize=(14, 6))
    ax.axis("off")
    cols = [(0.17, "variable n", AZUL, ["T(n) = 2 T(√n) + log₂ n", "T(2) = c₀",
                                         "√ achica muchísimo:", "n → √n → n^(1/4) → …"]),
            (0.5, "m = log₂ n", NARANJA, ["S(m) := T(2^m)", "S(m) = 2 S(m/2) + m", "S(1) = c₀",
                                          "¡es la de mergesort!"]),
            (0.83, "resultado", VERDE, ["S(m) = m (c₀ + log₂ m)", "T(n) = S(log₂ n)",
                                        "= log₂ n · (c₀ + log₂ log₂ n)", "= Θ(log n · log log n)"])]
    for x, tit, c, lineas in cols:
        ax.text(x, 0.88, tit, ha="center", fontsize=15, color=c, fontweight="bold",
                transform=ax.transAxes)
        for i, t in enumerate(lineas):
            ax.text(x, 0.74 - 0.1 * i, t, ha="center", fontsize=13, transform=ax.transAxes,
                    family="DejaVu Sans")
    for x0, x1, t in [(0.3, 0.38, "√n = 2^(m/2)"), (0.63, 0.71, "Teorema 1")]:
        ax.annotate("", xy=(x1, 0.6), xytext=(x0, 0.6), xycoords="axes fraction",
                    arrowprops=dict(arrowstyle="-|>", lw=2.5, color=GRIS))
        ax.text((x0 + x1) / 2, 0.64, t, ha="center", fontsize=11, color=GRIS,
                transform=ax.transAxes)
    filas = [(k, 2 ** (2 ** k), 2 ** k, T_torre(k, C0)) for k in range(0, 6)]
    texto = "  k    n = 2^(2^k)               m = log₂ n    T(n) con c₀ = 1    m·(1 + k)\n"
    for k, n, m, t in filas:
        nn = str(n) if n < 10 ** 12 else f"2^{2 ** k}"
        texto += f"  {k:<4} {nn:<25} {m:<13} {t:<18} {m * (1 + k)}\n"
    ax.text(0.5, 0.03, texto, ha="center", va="bottom", fontsize=11, family="DejaVu Sans Mono",
            transform=ax.transAxes, bbox=dict(fc="#f6f8fb", ec=GRIS))
    ax.set_title("El cambio de variable m = log₂ n convierte la recurrencia en la de mergesort",
                 fontsize=14)
    fig.savefig(os.path.join(OUT, "fig1_cambio_de_variable.png"), dpi=130, bbox_inches="tight")
    plt.close(fig)


def fig2():
    k = 4                                # n = 2^16
    fig, ax = plt.subplots(figsize=(14, 6.5))
    ax.axis("off")
    for i in range(k + 1):
        cant = 2 ** i
        exp = 2 ** (k - i)               # tamaño 2^exp
        y = -i
        for j in range(cant):
            x = (j + 0.5) / cant * 16
            if i < k:
                for h in (2 * j, 2 * j + 1):
                    ax.plot([x, (h + 0.5) / (2 * cant) * 16], [y - 0.2, y - 0.8], color=GRIS,
                            lw=1, zorder=1)
            etq = (f"2^{exp}\ntrabaja {exp}" if i < 2 else f"2^{exp}\n{exp}") if i < k else "T(2)"
            ax.text(x, y, etq, ha="center", va="center", fontsize=10 if i < 3 else 7.5, zorder=2,
                    bbox=dict(boxstyle="round,pad=0.25", fc="#eaf1fc" if i < k else "#e6f5ec",
                              ec=AZUL if i < k else VERDE))
        if i < k:
            ax.text(16.7, y, f"nivel {i}: {cant} × {exp} = {cant * exp} = log₂ n", va="center",
                    fontsize=12, color=AZUL)
        else:
            ax.text(16.7, y, f"hojas: 2^{k} = {cant} = log₂ n nodos × T(2)", va="center",
                    fontsize=12, color=VERDE)
    ax.set_xlim(-0.3, 25)
    ax.set_ylim(-k - 0.6, 0.6)
    ax.set_title(f"Árbol de recursión para n = 2^16 = 65536: el nivel i tiene 2^i nodos de tamaño "
                 f"n^(1/2^i), cada uno trabaja (log₂ n)/2^i\nhay log₂ log₂ n = {k} niveles internos "
                 f"y cada uno trabaja log₂ n = 16:  T(n) = 16·{k} + 16·T(2) = "
                 f"{T_torre(k, C0)} con T(2) = {C0}", fontsize=12)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_arbol_de_recursion.png"), dpi=130)
    plt.close(fig)


def fig3(peor_bajo, peor_alto):
    es = list(range(4, 4097))
    r_piso = [T_piso(2 ** e) / (e * math.log2(e)) for e in es]
    r_menos = [T_piso(2 ** e - 1) / (math.log2(2 ** e - 1) * math.log2(math.log2(2 ** e - 1)))
               for e in es[1:]]                 # 2^4 - 1 = 15 < 16 queda fuera, como en la cota
    ks = list(range(2, 13))
    r_torre = [T_torre(k, C0) / (2 ** k * k) for k in ks]
    fig, axs = plt.subplots(1, 2, figsize=(14, 5))
    axs[0].plot([2 ** k for k in ks], r_torre, "o-", color=VERDE, lw=2,
                label="n = 2^(2^k): exacto, (c₀ + k)/k")
    axs[0].plot(es, r_piso, color=AZUL, lw=1, label="versión con piso, n = 2^e")
    axs[0].plot(es[1:], r_menos, color=NARANJA, lw=1, alpha=0.8, label="versión con piso, n = 2^e − 1")
    axs[0].axhline(1, color=GRIS, ls="--")
    axs[0].set_xscale("log", base=2)
    axs[0].set_xlabel("log₂ n")
    axs[0].set_ylabel("T(n) / (log₂ n · log₂ log₂ n)")
    axs[0].set_title(f"El cociente queda acotado (medido: entre {peor_bajo:.2f} y {peor_alto:.2f})")
    axs[0].legend()
    ns = [2 ** e for e in range(2, 200)]
    axs[1].plot([math.log2(n) for n in ns], [T_piso(n) for n in ns], color=AZUL, lw=2.5,
                label="T(n)")
    axs[1].plot([math.log2(n) for n in ns], [math.log2(n) * math.log2(math.log2(n)) for n in ns],
                "--", color=VERDE, lw=2, label="log₂ n · log₂ log₂ n")
    axs[1].plot([math.log2(n) for n in ns], [math.log2(n) for n in ns], ":", color=GRIS, lw=2,
                label="log₂ n")
    axs[1].plot([math.log2(n) for n in ns], [math.log2(n) ** 2 for n in ns], ":", color=ROJO,
                lw=2, label="(log₂ n)²")
    axs[1].set_ylim(0, 2200)
    axs[1].set_xlabel("log₂ n")
    axs[1].set_title("T(n) crece un poco más que log n y mucho menos que log² n")
    axs[1].legend()
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_crecimiento.png"), dpi=130)
    plt.close(fig)


def fig4():
    k = 5                                     # n = 2^32
    fig, axs = plt.subplots(1, 2, figsize=(13, 5))

    def cuadro(t):
        for ax in axs:
            ax.clear()
        hasta = min(t, k)
        niveles = list(range(hasta + 1))
        axs[0].bar(niveles, [2 ** (k - i) for i in niveles], color=NARANJA)
        for i in niveles:
            axs[0].text(i, 2 ** (k - i) + 0.5, f"2^{2 ** (k - i)}", ha="center", fontsize=10)
        axs[0].set_xlim(-0.6, k + 0.6)
        axs[0].set_ylim(0, 2 ** k + 4)
        axs[0].set_xlabel("nivel i")
        axs[0].set_ylabel("log₂(tamaño) = trabajo de cada nodo")
        axs[0].set_title("cada nodo: log₂ de su tamaño se divide por 2")
        axs[1].bar(niveles, [2 ** i for i in niveles], color=GRIS, label="nodos 2^i")
        axs[1].bar(niveles, [2 ** i * 2 ** (k - i) if i < k else 0 for i in niveles], width=0.35,
                   color=AZUL, label="trabajo del nivel = 2^i · (log₂ n)/2^i")
        axs[1].axhline(2 ** k, color=VERDE, ls="--", label=f"log₂ n = {2 ** k}")
        axs[1].set_xlim(-0.6, k + 0.6)
        axs[1].set_ylim(0, 2 ** k + 6)
        axs[1].set_xlabel("nivel i")
        axs[1].legend(loc="upper left")
        axs[1].set_title("nodos × trabajo por nodo = log₂ n en cada nivel")
        fig.suptitle(f"n = 2^{2 ** k}: bajando nivel {hasta} de {k}  —  trabajo acumulado = "
                     f"{min(hasta, k) * 2 ** k} (+ hojas)", fontsize=12)

    anim = FuncAnimation(fig, cuadro, frames=k + 3, interval=900)
    anim.save(os.path.join(OUT, "fig4_niveles_del_arbol.gif"), writer=PillowWriter(fps=1.1), dpi=70)
    plt.close(fig)


if __name__ == "__main__":
    peor_bajo, peor_alto = comprobar()
    for k in range(0, 6):
        print(f"k = {k}: n = 2^{2 ** k}, T(n) = {T_torre(k, C0)} con T(2) = {C0}"
              f"  = log2 n·(1 + loglog n) = {2 ** k}·{1 + k}")
    print("T(2^16) =", T_torre(4, C0), " T(4) =", T_torre(1, C0))
    fig1()
    fig2()
    fig3(peor_bajo, peor_alto)
    fig4()
    print("figuras generadas en", OUT)
