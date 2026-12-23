"""Genera las tres figuras de ejercicio-07.md.  Uso: python ejercicio_07_figuras.py

  ejercicio-07-fig-camino.png      el camino de tres vértices: goloso, recurrencia y cuánto pierde
  ejercicio-07-fig-familia.png     fracción goloso/óptimo en estrellas, contra la cota 1/Δ
  ejercicio-07-fig-baterias.png    fallos de la variante del capítulo 11 y del goloso en las mismas baterías
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle

import ejercicio_07 as E
from ejercicio_07 import adyacencias, dp, extremos, goloso, peso

AQUI = Path(__file__).resolve().parent
OSCURO, ALARMA, CALIDO, VERDE, GRIS = "#1f3a5f", "#c0392b", "#e08e0b", "#2e8b57", "#8a8f98"

plt.rcParams.update({
    "font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False,
    "axes.titleweight": "bold", "figure.dpi": 160, "savefig.dpi": 160,
})


def nodo(ax, x, y, texto, color, borde=None, alpha=1.0, tachado=False, r=0.26, pie=None):
    ax.add_patch(Circle((x, y), r, facecolor=color, edgecolor=borde or color, lw=2, alpha=alpha, zorder=3))
    ax.text(x, y, texto, ha="center", va="center", fontsize=13, fontweight="bold",
            color="white" if color in (OSCURO, VERDE, ALARMA) else "black", zorder=4)
    if tachado:
        ax.plot([x - r * 0.9, x + r * 0.9], [y - r * 0.9, y + r * 0.9], color=ALARMA, lw=2.4, alpha=0.5, zorder=5)
        ax.plot([x - r * 0.9, x + r * 0.9], [y + r * 0.9, y - r * 0.9], color=ALARMA, lw=2.4, alpha=0.5, zorder=5)
    if pie:
        ax.text(x, y - r - 0.18, pie, ha="center", va="top", fontsize=10.5, zorder=4)


def arista(ax, x0, y0, x1, y1):
    ax.plot([x0, x1], [y0, y1], color="#444", lw=2, zorder=1)


def preparar(ax, titulo):
    ax.set_xlim(-0.7, 2.7)
    ax.set_ylim(-1.35, 0.95)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(titulo, fontsize=10.8, loc="left")


def figura_camino():
    fig = plt.figure(figsize=(14.2, 4.3))
    gs = fig.add_gridspec(1, 3, width_ratios=[1, 1, 1.25], wspace=0.12)

    ax = fig.add_subplot(gs[0])
    preparar(ax, "El goloso: toma el más pesado")
    arista(ax, 0, 0, 1, 0), arista(ax, 1, 0, 2, 0)
    nodo(ax, 1, 0, "3", OSCURO, pie="vértice 1\ntomado")
    nodo(ax, 0, 0, "2", "#e4e6ea", borde=GRIS, tachado=True, pie="vértice 0\nborrado")
    nodo(ax, 2, 0, "2", "#e4e6ea", borde=GRIS, tachado=True, pie="vértice 2\nborrado")
    ax.text(1, 0.62, "peso del goloso: 3", ha="center", fontsize=11.5, color=ALARMA, fontweight="bold")

    ax = fig.add_subplot(gs[1])
    preparar(ax, "La recurrencia (raíz en el centro)")
    arista(ax, 0, 0, 1, 0), arista(ax, 1, 0, 2, 0)
    nodo(ax, 1, 0, "3", "#e4e6ea", borde=GRIS, pie="tom = 3\nno = 4")
    nodo(ax, 0, 0, "2", VERDE, pie="tom = 2\nno = 0")
    nodo(ax, 2, 0, "2", VERDE, pie="tom = 2\nno = 0")
    ax.text(1, 0.62, "no(raíz) = 4 > tom(raíz) = 3:  óptimo 4", ha="center", fontsize=11.5, color=VERDE, fontweight="bold")

    ax = fig.add_subplot(gs[2])
    s = 1000
    ts = np.linspace(0.3, 3.0, 541)
    adj3 = adyacencias([-1, 0, 1])
    peor, mejor = [], []
    for t in ts:
        w = [s, int(round(t * s)), s]
        opt = max(w[1], 2 * s)
        lo, hi = extremos(adj3, w)
        peor.append(lo / opt)
        mejor.append(hi / opt)
    ax.fill_between(ts, peor, mejor, color=CALIDO, alpha=0.25, lw=0, label="entre el peor y el mejor desempate")
    ax.plot(ts, peor, color=ALARMA, lw=2.2, label="goloso / óptimo (peor desempate)")
    ax.plot([1.5], [0.75], "o", color=OSCURO, ms=9, zorder=5)
    ax.annotate("pesos del Teorema 2\n(3, 2, 2):  3/4", xy=(1.5, 0.75), xytext=(2.0, 0.6), fontsize=10,
                arrowprops=dict(arrowstyle="->", color=OSCURO))
    ax.axhline(0.5, color=GRIS, lw=1, ls="--")
    ax.text(3.0, 0.465, "1/2: lo peor posible con tres vértices", fontsize=9.3, color="#555", va="top", ha="right")
    ax.set_xlabel("peso del centro / peso de cada hoja")
    ax.set_ylabel("goloso / óptimo")
    ax.set_ylim(0.38, 1.05)
    ax.set_xlim(0.3, 3.0)
    ax.set_title("Cuánto pierde (hojas de peso igual)", fontsize=10.8, loc="left")
    ax.grid(color="#e3e5e8", lw=0.8)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), fontsize=8.8, frameon=False)
    fig.savefig(AQUI / "ejercicio-07-fig-camino.png", bbox_inches="tight")
    plt.close(fig)


def figura_familia():
    ms = np.unique(np.round(np.logspace(np.log10(2), 3, 40)).astype(int))
    fig, ax = plt.subplots(figsize=(8.4, 5.4))
    estilos = [((3, 2), OSCURO, "o", "centro 3, hojas 2 (los pesos del Teorema 2):  3/(2m)"),
               ((2, 1), CALIDO, "s", "centro 2, hojas 1:  2/m"),
               ((101, 100), ALARMA, "D", "centro 101, hojas 100:  101/(100m)")]
    for (c, l), color, marca, etiqueta in estilos:
        medido = []
        for m in ms:
            p, w = E.estrella(int(m), c, l)
            medido.append(peso(goloso(adyacencias(p), w), w) / dp(p, w))
        ax.plot(ms, medido, marca, color=color, ms=5.5, label="medido, " + etiqueta, zorder=4)
    xs = np.linspace(2, 1000, 500)
    ax.plot(xs, 1 / xs, "k--", lw=1.6, label="cota $1/\\Delta$ = 1/m  (ningún árbol de grado máximo $m$ baja de aquí)", zorder=3)
    ax.axhline(1e-2, color=GRIS, lw=0.9, ls=":")
    ax.text(2.1, 1.15e-2, "ε = 1/100", color="#555", fontsize=9.5)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(1.8, 1400)
    ax.set_ylim(6e-4, 1.3)
    ax.set_xlabel("hojas $m$ de la estrella  ($\\Delta = m$)")
    ax.set_ylabel("goloso / óptimo")
    ax.set_title("La fracción que obtiene el goloso en estrellas", loc="left", fontsize=10.8)
    ax.grid(color="#e3e5e8", lw=0.8, which="major")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.15), fontsize=9, frameon=False, ncol=1)
    fig.savefig(AQUI / "ejercicio-07-fig-familia.png", bbox_inches="tight")
    plt.close(fig)


def figura_baterias():
    filas = E.tabla_baterias(E.instancias_del_libro())
    formas = E.FORMAS
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 4.9), sharey=True)
    x = np.arange(len(formas))

    def barras(ax, pesos, series, ancho):
        for i, (campo, etiqueta, color) in enumerate(series):
            valores = [filas[(f, pesos)][campo] for f in formas]
            pos = x + (i - (len(series) - 1) / 2) * ancho
            b = ax.bar(pos, valores, ancho * 0.92, color=color, label=etiqueta, zorder=3)
            for rect, v in zip(b, valores):
                ax.text(rect.get_x() + rect.get_width() / 2, v + 1.2, str(v), ha="center", fontsize=8.8)
        ax.set_xticks(x)
        ax.set_xticklabels(formas)
        ax.grid(axis="y", color="#e3e5e8", lw=0.8, zorder=0)

    barras(ax1, "al azar", [("dp_con_error", "variante del capítulo 11 (§5)", OSCURO),
                            ("indice_menor", "goloso, desempate por menor índice", ALARMA),
                            ("todo_desempate", "goloso, con el MEJOR desempate posible", CALIDO)], 0.26)
    ax1.set_title("Pesos al azar de 1 a 9", loc="left", fontsize=10.8)
    ax1.set_ylabel("árboles mal resueltos, de 100")
    ax1.legend(loc="upper left", fontsize=8.8, frameon=False)
    ax1.set_ylim(0, 135)
    ax1.annotate("la estrella no\natrapa la variante", xy=(2 - 0.26, 8), xytext=(1.35, 52), fontsize=9.3, color=OSCURO,
                 arrowprops=dict(arrowstyle="->", color=OSCURO))

    barras(ax2, "unos", [("dp_con_error", "variante del capítulo 11 (§5)", OSCURO),
                         ("indice_menor", "goloso, menor índice (el centro primero)", ALARMA),
                         ("algun_desempate", "goloso, con ALGÚN desempate", "#e8a49b"),
                         ("todo_desempate", "goloso, con el MEJOR desempate", CALIDO)], 0.2)
    ax2.set_title("Todos los pesos iguales a 1 (el desempate decide)", loc="left", fontsize=10.8)
    ax2.legend(loc="upper left", fontsize=8.8, frameon=False)
    fig.savefig(AQUI / "ejercicio-07-fig-baterias.png", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    figura_camino()
    figura_familia()
    figura_baterias()
    print("figuras escritas en", AQUI)
