"""
Genera las figuras del ejercicio 10 (PNG, en esta misma carpeta).

    python3 ej10_figuras.py
"""

import math
import os
import random
import statistics

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

from ej10_cercano import (
    Entrada, entrada_armonica, esperanza_reconstrucciones, par_modelo, par_rejilla,
)

AQUI = os.path.dirname(os.path.abspath(__file__))
AZUL, NARANJA, VERDE, GRIS, ROJO = "#1f6f8b", "#d1661a", "#3a8f5c", "#6b7280", "#b3243c"

plt.rcParams.update({
    "font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.alpha": 0.25, "figure.dpi": 130,
})


def guardar(fig, nombre):
    ruta = os.path.join(AQUI, nombre)
    fig.savefig(ruta, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("escrita", ruta)


# ---------------------------------------------------------------------------
# Figura 1: la reducción, sobre dos entradas concretas.
# ---------------------------------------------------------------------------
def figura_reduccion():
    filas = [
        ("con un repetido", [3.1, 7.4, 5.0, 7.4, 1.2, 9.0], "NO son todos distintos", ROJO),
        ("todos distintos", [3.1, 7.4, 5.0, 6.2, 1.2, 9.0], "SÍ son todos distintos", VERDE),
    ]
    fig, ax = plt.subplots(figsize=(12.5, 6.2))
    ax.set_xlim(0, 125)
    ax.set_ylim(0, 62)
    ax.axis("off")

    def recta(x0, y, valores, resaltar=(), color_res=ROJO, ancho=26):
        ax.plot([x0, x0 + ancho], [y, y], color=GRIS, lw=1.2)
        grupos = {}
        for k, v in enumerate(valores):                       # los iguales comparten punto y etiqueta
            grupos.setdefault(v, []).append(k)
        for v, ks in grupos.items():
            px = x0 + v / 10 * ancho
            marcado = any(k in resaltar for k in ks)
            color = color_res if marcado else AZUL
            ax.plot([px], [y], "o", ms=9 if marcado else 7, color=color, zorder=3, markeredgecolor="white")
            etiqueta = " = ".join(f"x{k + 1}" for k in ks)
            ax.text(px, y + 2.4 + (1.9 if ks[0] % 2 else 0), etiqueta, ha="center", fontsize=8, color=color)

    def caja(x, y, w, h, texto, color):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3,rounding_size=1.2",
                                    fc="white", ec=color, lw=1.8))
        ax.text(x + w / 2, y + h / 2, texto, ha="center", va="center", fontsize=9, color=color)

    def flecha(x0, x1, y, texto, color=GRIS):
        ax.annotate("", xy=(x1, y), xytext=(x0, y), arrowprops=dict(arrowstyle="->", color=color, lw=1.6))
        ax.text((x0 + x1) / 2, y + 2.2, texto, ha="center", fontsize=8, color=color)

    for fila, (titulo, xs, veredicto, color) in enumerate(filas):
        y = 44 - fila * 30
        ax.text(1, y + 11, f"Instancia {fila + 1}: {titulo}", fontsize=10, fontweight="bold", color=color)
        ax.text(1, y + 7, "entrada de DISTINCIÓN", fontsize=8, color=GRIS)
        recta(1, y, xs)
        flecha(29, 39, y, "xᵢ ↦ xᵢ\n0 pruebas")
        ax.text(41, y + 7, "entrada de PAR MÁS CERCANO", fontsize=8, color=GRIS)
        # par más cercano que devuelve la caja negra
        orden = sorted(range(len(xs)), key=lambda t: xs[t])
        par = min(zip(orden, orden[1:]), key=lambda ab: xs[ab[1]] - xs[ab[0]])
        recta(41, y, xs, resaltar=par, color_res=color)
        ax.text(41, y - 6.5, f"lo que devuelve: (x{par[0] + 1}, x{par[1] + 1}),  distancia "
                f"{abs(xs[par[0]] - xs[par[1]]):.1f}", fontsize=8, color=color)
        flecha(69, 79, y, "T(n) pruebas")
        caja(80, y - 3, 17, 7, "prueba final:\nsigno(xᵢ − xⱼ) = 0 ?", AZUL)
        flecha(97.6, 104, y, "+1")
        caja(105, y - 3, 19, 7, veredicto, color)

    ax.text(62.5, 59, "Un algoritmo rápido para el par más cercano daría uno igual de rápido para distinción de elementos",
            ha="center", fontsize=11, fontweight="bold")
    guardar(fig, "ej10_fig1_reduccion.png")


# ---------------------------------------------------------------------------
# Figura 2: la rejilla en una dimensión (3 celdas) frente al plano (25 celdas).
# ---------------------------------------------------------------------------
def figura_rejilla():
    fig = plt.figure(figsize=(12, 4.8))
    ax = fig.add_axes([0.04, 0.38, 0.62, 0.52])
    delta = 1.0
    puntos = [0.35, 1.7, 3.2, 4.4, 6.1, 7.3]       # a distancia >= δ unos de otros
    p = 3.85
    ax.set_xlim(-0.3, 8.3)
    ax.set_ylim(-1.4, 2.7)
    ax.axis("off")
    # celdas
    for k in range(0, 9):
        sombreada = k in (2, 3, 4)
        ax.add_patch(Rectangle((k * delta, 0), delta, 1, fc=("#d9edf3" if sombreada else "white"),
                               ec=GRIS, lw=1))
        ax.text(k * delta + 0.5, -0.45, f"celda {k}", ha="center", fontsize=8, color=GRIS)
        ax.plot([k * delta] * 2, [-0.1, 0], color=GRIS)
    for k in (0, 2, 4, 6, 8):
        ax.text(k * delta, -0.95, f"{k}δ", ha="center", fontsize=8, color=GRIS)
    for q in puntos:
        ax.plot([q], [0.5], "o", color=AZUL, ms=8)
    ax.plot([p], [0.5], "o", color=ROJO, ms=11, zorder=4)
    ax.text(p, 1.15, "p (el que llega)", ha="center", color=ROJO, fontsize=9, fontweight="bold")
    # intervalo (p − δ, p + δ)
    ax.annotate("", xy=(p + delta, 1.55), xytext=(p - delta, 1.55),
                arrowprops=dict(arrowstyle="<->", color=ROJO, lw=1.6))
    ax.text(p, 1.8, "un punto a distancia < δ de p está aquí: (p − δ, p + δ)", ha="center",
            fontsize=9, color=ROJO)
    ax.text(0.0, 2.45, "Rejilla en una dimensión: celdas de lado δ", fontsize=10, fontweight="bold")
    ax.text(5.9, -1.25, "cabe en las 3 celdas sombreadas ⇒ 3 consultas", fontsize=9, color=AZUL, ha="center")
    ax.text(0.0, 2.1, "azules: ya insertados (≤ 1 por celda, a distancia ≥ δ).  p está a < δ de dos de ellos: δ va a bajar",
            fontsize=8, color=GRIS)

    # panel derecho: 1D vs 2D, número de celdas a mirar
    ax2 = fig.add_axes([0.70, 0.12, 0.28, 0.78])
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis("off")
    ax2.text(0, 9.4, "celdas que hay que mirar", fontsize=10, fontweight="bold")
    # 1D: 1x3
    for k in range(3):
        ax2.add_patch(Rectangle((0.5 + k * 0.9, 6.7), 0.9, 0.9, fc="#d9edf3", ec=GRIS))
    ax2.text(4.0, 7.0, "una dimensión: 3", fontsize=9)
    # 2D: 5x5
    for a in range(5):
        for b in range(5):
            ax2.add_patch(Rectangle((0.5 + a * 0.9, 1.0 + b * 0.9), 0.9, 0.9, fc="#d9edf3", ec=GRIS))
    ax2.text(5.3, 3.0, "el plano:\n25 (5×5)", fontsize=9)
    ax2.text(0.5, 0.1, "(en el plano el lado es δ/2 para que una celda\ntenga diagonal < δ; en la recta basta δ)", fontsize=7.5, color=GRIS)
    guardar(fig, "ej10_fig2_rejilla.png")


# ---------------------------------------------------------------------------
# Figura 3: costo por elemento, en el modelo algebraico y con la rejilla.
# ---------------------------------------------------------------------------
def figura_costos():
    ks = list(range(4, 17))
    ns = [2 ** k for k in ks]
    modelo, rejilla, rej_sd = [], [], []
    for n in ns:
        rng = random.Random(n)
        xs = [rng.random() for _ in range(n)]
        e = Entrada(xs)
        par_modelo(e)
        modelo.append(e.pruebas / n)
        semillas = 8 if n <= 2 ** 13 else 3
        trabajos = [par_rejilla(xs, semilla=s)["trabajo"] / n for s in range(semillas)]
        rejilla.append(statistics.mean(trabajos))
        rej_sd.append(statistics.pstdev(trabajos))
        print("n =", n, "listo")

    fig, ax = plt.subplots(figsize=(9, 5.4))
    ax.plot(ns, modelo, "o-", color=NARANJA, lw=2, label="árbol algebraico: ordenar y recorrer  (pruebas / n)")
    ax.plot(ns, [math.log2(n) for n in ns], ":", color=NARANJA, lw=1.2, label="log₂ n  (referencia)")
    ax.errorbar(ns, rejilla, yerr=rej_sd, fmt="s-", color=AZUL, lw=2, capsize=3,
                label="rejilla aleatoria 1D  (accesos a la tabla / n)")
    ax.axhline(6, color=AZUL, ls=":", lw=1.2)
    ax.text(ns[5], 2.6, "línea punteada azul: 6 = esperanza teórica\ndel trabajo por elemento", color=AZUL, fontsize=9)
    ax.set_xscale("log", base=2)
    ax.set_xlabel("n")
    ax.set_ylabel("operaciones por elemento")
    ax.set_ylim(0, 19)
    ax.set_title("Dentro del modelo el costo por elemento crece como log n; con rejilla + hash queda plano")
    ax.legend(loc="upper left", frameon=False, fontsize=9)
    guardar(fig, "ej10_fig3_costos.png")


# ---------------------------------------------------------------------------
# Figura 4: el papel del azar.
# ---------------------------------------------------------------------------
def figura_azar():
    ks = list(range(5, 15))
    ns = [2 ** k for k in ks]
    media, sd, teoria = [], [], []
    for n in ns:
        cuentas = [par_rejilla([random.Random(10 ** 6 * s + i).random() for i in range(n)],
                               semilla=s)["reconstrucciones"] for s in range(30 if n <= 2 ** 12 else 12)]
        media.append(statistics.mean(cuentas))
        sd.append(statistics.pstdev(cuentas))
        teoria.append(esperanza_reconstrucciones(n))

    ns_adv = [2 ** k for k in range(5, 12)]
    adv_rec, adv_trab, bar_trab = [], [], []
    for n in ns_adv:
        xs = entrada_armonica(n)
        r = par_rejilla(xs, barajar=False)
        adv_rec.append(r["reconstrucciones"])
        adv_trab.append(r["trabajo"] / n)
        bar_trab.append(statistics.mean(par_rejilla(xs, semilla=s)["trabajo"] for s in range(10)) / n)

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12.5, 4.9))
    a1.errorbar(ns, media, yerr=sd, fmt="o", color=AZUL, capsize=3, label="barajando: media ± desvío (medido)")
    a1.plot(ns, teoria, "-", color=VERDE, lw=2, label="teoría: 2·Hₙ − 3")
    a1.plot(ns_adv, adv_rec, "s--", color=ROJO, lw=1.6, label="sin barajar, entrada armónica: n − 2")
    a1.set_xscale("log", base=2)
    a1.set_yscale("log")
    a1.set_xlabel("n")
    a1.set_ylabel("reconstrucciones de la rejilla")
    a1.set_title("Cuántas veces baja δ")
    a1.legend(frameon=False, fontsize=8.5)

    a2.plot(ns_adv, bar_trab, "o-", color=AZUL, lw=2, label="barajando (media de 10 semillas)")
    a2.plot(ns_adv, adv_trab, "s--", color=ROJO, lw=1.8, label="sin barajar, entrada armónica")
    a2.set_xscale("log", base=2)
    a2.set_yscale("log")
    a2.set_xlabel("n")
    a2.set_ylabel("accesos a la tabla por elemento")
    a2.set_title("Costo por elemento: lineal total vs cuadrático total")
    a2.legend(frameon=False, fontsize=8.5)
    fig.suptitle("El algoritmo es correcto con cualquier orden; lo que el azar compra es la rapidez", y=1.02)
    guardar(fig, "ej10_fig4_azar.png")


if __name__ == "__main__":
    figura_reduccion()
    figura_rejilla()
    figura_costos()
    figura_azar()
