"""Genera las tres figuras de ejercicio-01.md.  Uso: python ejercicio_01_figuras.py

  ejercicio-01-fig-evaluaciones.png   A(r)B(r) contra C(r) en los 17 puntos, tres afirmaciones
  ejercicio-01-fig-histograma.png     las 83 520 afirmaciones de grado <= 3, por # de puntos que pasan
  ejercicio-01-fig-rondas.png         error contra número de rondas k, cuatro estrategias
"""
from __future__ import annotations

from math import comb
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import ejercicio_01 as E
from ejercicio_01 import A, AFIRMADO, B, P

AQUI = Path(__file__).resolve().parent
OSCURO, ALARMA, CALIDO, VERDE, GRIS = "#1f3a5f", "#c0392b", "#e08e0b", "#2e8b57", "#8a8f98"
PEOR = [10, 2, 28, 14]                                  # A·B - (x-1)(x-2)(x-3)

plt.rcParams.update({
    "font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False,
    "axes.titleweight": "bold", "figure.dpi": 160, "savefig.dpi": 160,
})


def figura_evaluaciones():
    filas = [
        ("El producto verdadero, $C = AB$:  pasa en 17 de 17 puntos", E.multiplicar(A, B, P)),
        ("La afirmación del enunciado:  pasa en $r \\in \\{1, 2\\}$, 2 de 17", AFIRMADO),
        ("La afirmación extrema $C' = 10 + 2x + 28x^2 + 14x^3$:  pasa en $r \\in \\{1, 2, 3\\}$, 3 de 17", PEOR),
    ]
    fig, ejes = plt.subplots(3, 1, figsize=(9.2, 8.2), sharex=True, sharey=True)
    rs = np.arange(P)
    for ax, (titulo, c) in zip(ejes, filas):
        ab = [E.evaluar(A, r, P) * E.evaluar(B, r, P) % P for r in rs]
        cc = [E.evaluar(c, r, P) for r in rs]
        pasan = [r for r in rs if ab[r] == cc[r]]
        for r in pasan:                                           # franja verde donde la ronda dice "sí"
            ax.axvspan(r - 0.5, r + 0.5, color=VERDE, alpha=0.16, lw=0)
        ax.plot(rs, ab, "o", ms=9, color=OSCURO, label=r"$A(r)\,B(r) \;\mathrm{mod}\;17$", zorder=3)
        ax.plot(rs, cc, "x", ms=8, mew=2.2, color=ALARMA, label=r"$C(r) \;\mathrm{mod}\;17$", zorder=4)
        ax.set_title(titulo, loc="left", fontsize=10.5)
        ax.set_ylabel("valor en $\\mathbb{Z}_{17}$")
        ax.set_yticks([0, 4, 8, 12, 16])
        ax.grid(axis="y", color="#e3e5e8", lw=0.8)
        ax.set_ylim(-1.5, 17.5)
    # el punto r = 4 de la traza (a) en la fila del enunciado
    ax = ejes[1]
    ax.annotate("$r = 4$:  $8 \\neq 14$  →  «no»", xy=(4, 11), xytext=(6.2, 14.6), fontsize=10, color=ALARMA,
                arrowprops=dict(arrowstyle="->", color=ALARMA, lw=1.3))
    ax.plot([4, 4], [8, 14], color=ALARMA, lw=1.4, ls=":", zorder=2)
    ejes[0].legend(loc="upper center", ncol=2, frameon=False, bbox_to_anchor=(0.5, 1.50))
    ejes[-1].set_xticks(rs)
    ejes[-1].set_xlabel("$r$   (franja verde: la ronda dice «sí»)")
    fig.tight_layout()
    fig.savefig(AQUI / "ejercicio-01-fig-evaluaciones.png", bbox_inches="tight")
    plt.close(fig)


def figura_histograma():
    h = E.histograma_teorico(P, 3)
    total = sum(h.values())
    xs = sorted(h)
    fig, ax = plt.subplots(figsize=(8.2, 4.6))
    colores = [GRIS, GRIS, CALIDO, ALARMA]
    barras = ax.bar(xs, [h[j] for j in xs], color=colores, width=0.62, zorder=3)
    for j, b in zip(xs, barras):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 700, f"{h[j]:,}".replace(",", " ")
                + f"\n({100 * h[j] / total:.1f} %)", ha="center", va="bottom", fontsize=10)
    ax.axvline(3.5, color=OSCURO, lw=1.3, ls="--")
    ax.text(3.56, 31500, "4 o más es imposible:\nD no nulo de grado ≤ 3\ntiene a lo sumo 3 raíces", fontsize=9.3,
            color=OSCURO, va="top")
    ax.annotate("la afirmación\ndel enunciado", xy=(2, 11600), xytext=(1.85, 19500), fontsize=9.3, color="#a85f00", ha="center",
                arrowprops=dict(arrowstyle="->", color=CALIDO))
    ax.annotate("$C'$ de (c):\nalcanza $d/p$", xy=(3, 15700), xytext=(2.55, 24500), fontsize=9.3, color=ALARMA, ha="center",
                arrowprops=dict(arrowstyle="->", color=ALARMA))
    ax.set_xticks(xs)
    ax.set_xlim(-0.6, 4.6)
    ax.set_ylim(0, 43500)
    ax.set_xlabel("puntos $r \\in \\mathbb{Z}_{17}$ en los que la ronda dice «sí»")
    ax.set_ylabel("número de afirmaciones $C'$")
    ax.set_title("Las $17^4 - 1 = 83\\,520$ afirmaciones falsas de grado $\\leq 3$, una por una", loc="left", fontsize=10.8)
    ax.grid(axis="y", color="#e3e5e8", lw=0.8, zorder=0)
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{int(v):,}".replace(",", " ")))
    fig.tight_layout()
    fig.savefig(AQUI / "ejercicio-01-fig-histograma.png", bbox_inches="tight")
    plt.close(fig)


def simular(es_raiz, K=10, N=4_000_000, semilla=15):
    """Fracción de N corridas que pasan k rondas con monedas nuevas, k = 1..K, y con el mismo r."""
    rng = np.random.default_rng(semilla)
    nuevas = np.zeros(K)
    mismo = 0
    hecho = 0
    while hecho < N:
        n = min(1_000_000, N - hecho)
        pasa = es_raiz[rng.integers(0, P, size=(n, K))]
        nuevas += np.logical_and.accumulate(pasa, axis=1).sum(axis=0)
        mismo += es_raiz[rng.integers(0, P, size=n)].sum()
        hecho += n
    return nuevas / N, mismo / N


def figura_rondas():
    K = 10
    ks = np.arange(1, K + 1)
    es_raiz = np.zeros(P, dtype=bool)
    es_raiz[E.puntos_que_pasan(A, B, PEOR, P)] = True               # 3 raíces
    nuevas, mismo = simular(es_raiz, K)
    fig, ax = plt.subplots(figsize=(8.4, 5.8))
    ax.plot(ks, [(3 / P) ** k for k in ks], "-", color=CALIDO, lw=2, label=r"la cota $(d/p)^k = (3/17)^k$", zorder=2)
    ax.plot(ks, [(2 / P) ** k for k in ks], "-", color=GRIS, lw=1.2, alpha=0.8,
            label=r"$(2/17)^k$: la afirmación del enunciado", zorder=2)
    N = 4_000_000
    visibles = nuevas * N >= 20                  # con menos de 20 aciertos el ruido de muestreo tapa la cota
    ax.plot(ks[visibles], nuevas[visibles], "o", color=OSCURO, ms=7,
            label="medido, $r$ nuevo en cada ronda (4 millones de corridas, $\\geq 20$ aciertos)", zorder=4)
    ax.plot(ks, [mismo] * K, "s", color=ALARMA, ms=6, label="medido, el mismo $r$ en las $k$ rondas", zorder=4)
    ax.axhline(mismo, color=ALARMA, lw=1, ls=":", zorder=1)
    sin_reemplazo = [comb(3, k) / comb(P, k) for k in (1, 2, 3)]
    ax.plot([1, 2, 3], sin_reemplazo, "D--", color=VERDE, ms=6, lw=1.3,
            label="$k$ puntos distintos (exacto): 0 desde $k = 4$", zorder=3)
    ax.axhline(1e-6, color="black", lw=1, ls="--")
    ax.text(10.15, 1.15e-6, "$10^{-6}$", va="bottom", ha="right", fontsize=10)
    ax.axvline(8, color="black", lw=1, ls="--")
    ax.annotate("$k = 8$:  $(3/17)^8 = 9{,}4 \\cdot 10^{-7}$", xy=(8, (3 / P) ** 8), xytext=(8.15, 6e-6),
                fontsize=9.6, arrowprops=dict(arrowstyle="->"))
    ax.annotate("sin importar $k$,\nel error sigue en $3/17$", xy=(6, mismo), xytext=(5.0, 1.0e-1 * 0.25),
                fontsize=9.6, color=ALARMA)
    ax.set_yscale("log")
    ax.set_ylim(2e-8, 0.6)
    ax.set_xlim(0.6, 10.4)
    ax.set_xticks(ks)
    ax.set_xlabel("rondas $k$")
    ax.set_ylabel("probabilidad de pasar las $k$ rondas")
    ax.set_title("Afirmación extrema $C'$ ($p = 17$, $d = 3$, 3 raíces)", loc="left", fontsize=10.8)
    ax.grid(color="#e3e5e8", lw=0.8, which="major")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), fontsize=9, frameon=False, ncol=1)
    fig.tight_layout()
    fig.savefig(AQUI / "ejercicio-01-fig-rondas.png", bbox_inches="tight")
    plt.close(fig)
    return nuevas, mismo


if __name__ == "__main__":
    figura_evaluaciones()
    figura_histograma()
    nuevas, mismo = figura_rondas()
    print("figuras escritas en", AQUI)
    print("medido, monedas nuevas :", " ".join(f"{x:.2e}" for x in nuevas))
    print("cota (3/17)^k          :", " ".join(f"{(3 / P) ** k:.2e}" for k in range(1, 11)))
    print(f"medido, el mismo r      : {mismo:.4f}   (3/17 = {3 / P:.4f})")
