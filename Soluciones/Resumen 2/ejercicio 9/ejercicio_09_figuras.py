"""Dibuja las figuras de ejercicio-09.md a partir de ejercicio-09-datos.npz.

Uso: python ejercicio_09_experimentos.py && python ejercicio_09_figuras.py

  ejercicio-09-fig-distribucion.png   comparaciones / n en 10 000 corridas de quickselect
  ejercicio-09-fig-markov.png         la cola medida contra Markov
  ejercicio-09-fig-entradas.png       los dos originales y el híbrido con tres tipos de entrada
  ejercicio-09-fig-peor-caso.png      el peor caso: quickselect contra el híbrido
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

AQUI = Path(__file__).resolve().parent
D = np.load(AQUI / "ejercicio-09-datos.npz")
OSCURO, ALARMA, CALIDO, VERDE, GRIS = "#1f3a5f", "#c0392b", "#e08e0b", "#2e8b57", "#8a8f98"

plt.rcParams.update({
    "font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False,
    "axes.titleweight": "bold", "figure.dpi": 160, "savefig.dpi": 160,
})


def coma(x, dec=1):
    return f"{x:.{dec}f}".replace(".", ",")


def fig_distribucion():
    C = D["a_C"]
    media, exacto = float(D["a_media"]), float(D["a_exacto"])
    fig, ax = plt.subplots(figsize=(9.2, 4.9))
    cuenta, bordes, _ = ax.hist(C, bins=np.arange(1.4, 8.6, 0.1), color=GRIS, edgecolor="white", lw=0.6, zorder=2)
    tope = cuenta.max()
    ax.axvline(exacto, color=OSCURO, lw=2, zorder=4)
    ax.text(exacto - 0.07, tope * 1.36, f"media exacta {coma(exacto, 3)} n\n(medida: {coma(media, 3)} n)", color=OSCURO,
            ha="right", va="top", fontsize=9.6)
    ax.axvline(4, color=ALARMA, lw=2, ls="--", zorder=4)
    pasan = float(np.mean(C >= 4))
    ax.text(4.08, tope * 1.36, f"4n: el presupuesto del híbrido\n{coma(100 * pasan)} % de las corridas lo pasan", color=ALARMA,
            ha="left", va="top", fontsize=9.6)
    ax.axvline(8, color=CALIDO, lw=2, ls=":", zorder=4)
    ax.text(7.93, tope * 0.75, f"8n: la cota del libro,\nsobre la ESPERANZA.\n{int(np.sum(C >= 8))} corridas la pasan", color="#a85f00",
            ha="right", va="top", fontsize=9.6)
    ax.set_xlabel("comparaciones de una corrida, dividido entre $n$")
    ax.set_ylabel("corridas (de 10 000)")
    ax.set_xlim(1.2, 8.8)
    ax.set_ylim(0, tope * 1.42)
    ax.set_title("Quickselect, la mediana de la misma entrada de $n = 10^5$, 10 000 monedas distintas", loc="left", fontsize=10.8)
    ax.grid(axis="y", color="#e3e5e8", lw=0.8, zorder=0)
    fig.tight_layout()
    fig.savefig(AQUI / "ejercicio-09-fig-distribucion.png", bbox_inches="tight")
    plt.close(fig)


def fig_markov():
    C = D["a_C"]
    media = float(D["a_media"])
    tabla = D["a_markov"]
    ts = np.linspace(1.0, 3.2, 600)
    cola = np.array([np.mean(C >= t * media) for t in ts])
    fig, ax = plt.subplots(figsize=(8.4, 5.0))
    ax.plot(ts, 1 / ts, color=CALIDO, lw=2.2, label=r"Markov: $1/t$", zorder=3)
    vis = cola > 0
    ax.plot(ts[vis], cola[vis], color=OSCURO, lw=2.2, label="medido en 10 000 corridas", zorder=4)
    ax.plot(tabla[:, 0], np.maximum(tabla[:, 1], 1e-9), "o", color=OSCURO, ms=7, zorder=5)
    for t, f in tabla:
        if f > 0 and t in (1.5, 2.0):
            ax.annotate(f"{coma(100 * f, 1)} %  (t = {coma(t, 1)})", xy=(t, f), xytext=(t + 0.06, f * 2.2), fontsize=9, color=OSCURO)
    ax.axhline(1e-4, color=GRIS, lw=1, ls=":")
    ax.text(3.2, 7e-5, "una sola corrida = $10^{-4}$: por debajo no se mide nada", color="#5c616b", fontsize=8.8, ha="right", va="top")
    ax.plot([3], [1.6e-4], "v", color=OSCURO, ms=8, zorder=5)
    ax.annotate("$t = 3$: ninguna de 10 000\ncorridas; Markov permite 1/3", xy=(3, 1.8e-4), xytext=(2.45, 1.6e-3), fontsize=9.3, color=OSCURO,
                arrowprops=dict(arrowstyle="->", color=OSCURO))
    ax.set_yscale("log")
    ax.set_ylim(2.5e-5, 1.4)
    ax.set_xlim(0.95, 3.25)
    ax.set_xlabel("$t$   (veces la media)")
    ax.set_ylabel(r"fracción de corridas con $C \geq t \cdot$ media")
    ax.set_title("La cola real de quickselect contra la que Markov permite", loc="left", fontsize=10.8)
    ax.grid(color="#e3e5e8", lw=0.8)
    ax.legend(loc="lower left", frameon=False)
    fig.tight_layout()
    fig.savefig(AQUI / "ejercicio-09-fig-markov.png", bbox_inches="tight")
    plt.close(fig)


def fig_entradas():
    T = D["c_tipos"]                      # por fila (azar, ordenada, iguales): qs media/mín/máx, mm, hy media/mín/máx, cambia
    nombres = ["al azar", "ordenada", "todas iguales"]
    x = np.arange(3)
    ancho = 0.26
    fig, ax = plt.subplots(figsize=(9.0, 5.0))
    for j, (etq, col, med, lo, hi) in enumerate([
        ("quickselect", OSCURO, T[:, 0], T[:, 1], T[:, 2]),
        ("mediana de medianas", CALIDO, T[:, 3], None, None),
        ("híbrido", VERDE, T[:, 4], T[:, 5], T[:, 6]),
    ]):
        pos = x + (j - 1) * ancho
        ax.bar(pos, med, ancho * 0.92, color=col, label=etq, zorder=3)
        if lo is not None:
            ax.errorbar(pos, med, yerr=[np.maximum(med - lo, 0), np.maximum(hi - med, 0)], fmt="none", ecolor="black", elinewidth=1.1, capsize=3, zorder=4)
        for p, m in zip(pos, med):
            ax.text(p, 0.56, coma(m, 2), ha="center", va="bottom", fontsize=9.6, color="white", fontweight="bold", zorder=5)
    ax.set_yscale("log")
    ax.set_ylim(0.5, 40)
    ax.set_yticks([0.5, 1, 2, 4, 8, 16, 32])
    ax.set_yticklabels(["0,5", "1", "2", "4", "8", "16", "32"])
    ax.set_xticks(x)
    ax.set_xticklabels(nombres)
    ax.set_ylabel("comparaciones por elemento (media; barras: mín–máx)")
    ax.set_title("La mediana con $n = 10^5$: quickselect, mediana de medianas e híbrido", loc="left", fontsize=10.8)
    ax.grid(axis="y", color="#e3e5e8", lw=0.8, zorder=0)
    ax.legend(loc="upper right", frameon=False)
    fig.tight_layout()
    fig.savefig(AQUI / "ejercicio-09-fig-entradas.png", bbox_inches="tight")
    plt.close(fig)


def fig_peor_caso():
    Q = D["peor_qs"]                      # n, comparaciones/n
    H = D["peor_hy"]                      # n, qs/n, mm/n, cota demostrada/n
    fig, ax = plt.subplots(figsize=(8.8, 5.2))
    ns = np.logspace(3, 6, 50)
    ax.plot(ns, 3 * ns / 8, color=ALARMA, lw=1.2, ls=":", zorder=2)
    ax.plot(Q[:, 0], Q[:, 1], "o-", color=ALARMA, lw=2, ms=7, label="quickselect, pivote del adversario (cuenta exacta $3n/8$ por elemento)", zorder=4)
    ax.plot(H[:, 0], H[:, 1] + H[:, 2], "s-", color=VERDE, lw=2, ms=7, label="híbrido, el peor de 12 adversarios × entradas (medido)", zorder=4)
    ax.plot(H[:, 0], H[:, 3], "--", color=CALIDO, lw=2, label=r"cota demostrada $5 + U(n)/n$", zorder=3)
    ax.axhline(85, color=GRIS, lw=1.2, ls="-.")
    ax.text(1.1e3, 92, "85: la constante de la demostración (5 + 80)", color="#5c616b", fontsize=9)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_ylim(5, 2.5e4)
    ax.set_xlim(8e2, 1.3e6)
    ax.set_xlabel("$n$")
    ax.set_ylabel("comparaciones por elemento")
    ax.set_title("Peor caso: el cociente de quickselect crece con $n$, el del híbrido se queda quieto", loc="left", fontsize=10.8)
    ax.grid(color="#e3e5e8", lw=0.8)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.13), frameon=False, fontsize=9)
    fig.tight_layout()
    fig.savefig(AQUI / "ejercicio-09-fig-peor-caso.png", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    fig_distribucion()
    fig_markov()
    fig_entradas()
    fig_peor_caso()
    print("figuras escritas en", AQUI)
