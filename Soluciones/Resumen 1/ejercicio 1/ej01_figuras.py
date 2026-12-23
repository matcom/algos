"""
Genera las figuras del ejercicio 1 (PNG, en esta misma carpeta).

    python3 ej01_figuras.py
"""

import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from ej01_factores import (
    ACELERACION, COSTOS, HORA, VARIANTES_CUADRATICAS, VARIANTES_NLOGN,
    cotas_factor_nlogn, factor, factor_nlogn, mayor_n,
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
# Figura 1: la geometría. En ejes log-log, multiplicar el presupuesto desplaza
# la recta horizontal; el tamaño resuelto se corre horizontalmente 3/k décadas.
# ---------------------------------------------------------------------------
def figura_geometria():
    B1, B2 = HORA, HORA * ACELERACION
    n = np.logspace(3, 16.3, 600)
    curvas = [
        ("n", lambda x: x, AZUL, "n"),
        ("n log n", lambda x: x * np.log2(x), VERDE, "n log n"),
        ("n²", lambda x: x ** 2, NARANJA, "n^2"),
    ]
    fig, ax = plt.subplots(figsize=(9, 5.6))
    for etiqueta, f, color, clave in curvas:
        ax.loglog(n, f(n), color=color, lw=2.2, label=etiqueta)
    ax.axhline(B1, color=GRIS, ls="--", lw=1.2)
    ax.axhline(B2, color=ROJO, ls="--", lw=1.2)
    caja = dict(facecolor="white", edgecolor="none", pad=1.5, alpha=0.9)
    ax.text(2e7, B1 * 1.35, "presupuesto de 1 hora  (3,6·10¹² operaciones)", color=GRIS, fontsize=9, bbox=caja)
    ax.text(2e7, B2 * 1.35, "presupuesto con la computadora 1000× más rápida", color=ROJO, fontsize=9, bbox=caja)

    y_flecha = {"n": 4e17 / 80, "n log n": 6e13 / 1.0, "n^2": 1e15 / 1.0}
    for etiqueta, f, color, clave in curvas:
        c = COSTOS[clave]
        a, b = mayor_n(c, B1), mayor_n(c, B2)
        ax.plot([a], [B1], "o", color=color, ms=7, zorder=5)
        ax.plot([b], [B2], "o", color=color, ms=7, zorder=5)
        ax.plot([a, a], [1e3, B1], color=color, lw=0.9, ls=":")
        ax.plot([b, b], [1e3, B2], color=color, lw=0.9, ls=":")
        ax.text(a, 2.2e3, f"{a:.3g}", color=color, rotation=90, ha="right", va="bottom", fontsize=8)
        ax.text(b, 2.2e3, f"{b:.3g}", color=color, rotation=90, ha="right", va="bottom", fontsize=8)

    # flechas horizontales con el factor, a alturas distintas para que no se pisen
    for clave, y, color, texto in [
        ("n", 3e8, AZUL, "n: ×1000"),
        ("n log n", 1.1e7, VERDE, "n log n: ×791"),
        ("n^2", 4.5e5, NARANJA, "n²: ×31,6"),
    ]:
        c = COSTOS[clave]
        a, b = mayor_n(c, B1), mayor_n(c, B2)
        ax.annotate("", xy=(b, y), xytext=(a, y),
                    arrowprops=dict(arrowstyle="->", color=color, lw=1.8))
        ax.text(math.sqrt(a * b), y * 1.5, texto, color=color, ha="center", fontsize=10, fontweight="bold")

    ax.set_xlim(1e3, 2e16)
    ax.set_ylim(1e3, 1e18)
    ax.set_xlabel("tamaño de entrada n")
    ax.set_ylabel("costo en operaciones")
    ax.set_title("Mil veces más presupuesto desplaza cada curva a la derecha\n"
                 "(ejes logarítmicos: un desplazamiento de 3 décadas verticales son 3/k horizontales)")
    ax.legend(loc="upper left", ncol=3, frameon=False)
    guardar(fig, "ej01_fig1_geometria.png")


# ---------------------------------------------------------------------------
# Figura 2: el factor de n log n según el tamaño base, con las cotas.
# ---------------------------------------------------------------------------
def figura_factor_vs_tamano():
    N = np.logspace(1, 30, 400)
    f = np.array([factor_nlogn(x) for x in N])
    inf = np.array([cotas_factor_nlogn(x)[0] for x in N])
    N_ej = mayor_n(COSTOS["n log n"], HORA)
    f_ej = factor_nlogn(N_ej)

    fig, ax = plt.subplots(figsize=(9, 5.2))
    ax.fill_between(N, inf, 1000, color=VERDE, alpha=0.10, label="banda demostrada:  a/(1 + log a / log N) < f < a")
    ax.semilogx(N, f, color=VERDE, lw=2.5, label="factor de n log n  (f·(1 + log f / log N) = 1000)")
    ax.semilogx(N, inf, color=VERDE, lw=1, ls=":")
    ax.axhline(1000, color=ROJO, ls="--", lw=1.2)
    ax.text(12, 1060, "1000 = factor del algoritmo lineal", color=ROJO, fontsize=9)
    ax.axhline(math.sqrt(1000), color=NARANJA, lw=2.5)
    ax.text(12, math.sqrt(1000) * 1.08, "√1000 ≈ 31,6 = factor de n² (no depende de N)", color=NARANJA, fontsize=9)
    ax.plot([N_ej], [f_ej], "o", color=AZUL, ms=9, zorder=5)
    ax.annotate(f"el caso del ejercicio:\nN = {N_ej:.3g}, f = {f_ej:.0f}", xy=(N_ej, f_ej),
                xytext=(N_ej * 40, 330), color=AZUL, fontsize=9,
                arrowprops=dict(arrowstyle="->", color=AZUL))
    ax.set_yscale("log")
    ax.set_ylim(15, 1700)
    ax.set_xlim(8, 1e31)
    ax.set_xlabel("tamaño N que se resolvía antes de acelerar")
    ax.set_ylabel("factor f = N'/N")
    ax.set_title("n log n: el factor se acerca a 1000, pero muy despacio y sin llegar nunca")
    ax.legend(loc="lower right", frameon=False, fontsize=9)
    guardar(fig, "ej01_fig2_factor_vs_tamano.png")


# ---------------------------------------------------------------------------
# Figura 3: qué fija Θ y qué no. Varias funciones con la misma clase.
# ---------------------------------------------------------------------------
def figura_familias():
    presupuestos = [10 ** e for e in np.arange(4, 25.01, 1.0)]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4.8))

    colores = [AZUL, NARANJA, VERDE, ROJO, GRIS]
    for (nombre, c), color in zip(VARIANTES_CUADRATICAS.items(), colores):
        a1.semilogx(presupuestos, [factor(c, P) for P in presupuestos], marker="o", ms=3.5, lw=1.6,
                    color=color, label=nombre)
    a1.axhline(math.sqrt(1000), color="black", ls="--", lw=1)
    a1.set_ylim(25, 75)
    a1.set_title("Θ(n²): todas tienden a √1000 ≈ 31,62")
    a1.set_xlabel("presupuesto base (operaciones)")
    a1.set_ylabel("factor para ×1000")
    a1.legend(frameon=False, fontsize=8.5)

    for (nombre, c), color in zip(VARIANTES_NLOGN.items(), colores):
        a2.semilogx(presupuestos, [factor(c, P) for P in presupuestos], marker="o", ms=3.5, lw=1.6,
                    color=color, label=nombre)
    a2.axhline(1000, color="black", ls="--", lw=1)
    a2.axvline(HORA, color=GRIS, ls=":", lw=1)
    a2.text(HORA * 1.5, 120, "1 hora\n(10⁹ ops/s)", color=GRIS, fontsize=8)
    a2.set_ylim(100, 1050)
    a2.set_title("Θ(n log n): todas tienden a 1000, más despacio")
    a2.set_xlabel("presupuesto base (operaciones)")
    a2.legend(frameon=False, fontsize=8.5, loc="lower right")
    fig.suptitle("Θ fija la forma de crecer, no el factor a tamaños finitos", y=1.02)
    guardar(fig, "ej01_fig3_familias_theta.png")


# ---------------------------------------------------------------------------
# Figura 4: la tabla entera de la sección 7, para ×1000.
# ---------------------------------------------------------------------------
def figura_barras():
    nombres = ["n", "n log n", "n²", "n³", "2ⁿ"]
    claves = ["n", "n log n", "n^2", "n^3", "2^n"]
    antes = [mayor_n(COSTOS[k], HORA) for k in claves]
    despues = [mayor_n(COSTOS[k], HORA * ACELERACION) for k in claves]
    factores = [d / a for a, d in zip(antes, despues)]
    colores = [AZUL, VERDE, NARANJA, ROJO, GRIS]

    fig, ax = plt.subplots(figsize=(8.6, 4.8))
    barras = ax.bar(nombres, factores, color=colores, width=0.62)
    ax.set_yscale("log")
    ax.set_ylim(1, 3000)
    for b, a, d, f in zip(barras, antes, despues, factores):
        ax.text(b.get_x() + b.get_width() / 2, f * 1.12, f"×{f:,.1f}".replace(",", " "),
                ha="center", fontweight="bold")
        if f > 2:
            ax.text(b.get_x() + b.get_width() / 2, 1.18, f"{a:.3g}\n→ {d:.3g}", ha="center",
                    va="bottom", color="white", fontsize=8)
        else:                                  # barra demasiado baja: el texto va encima
            ax.text(b.get_x() + b.get_width() / 2, f * 1.9, f"{a:.3g} → {d:.3g}\n(suma ≈ 10, no multiplica)",
                    ha="center", va="bottom", color=GRIS, fontsize=8)
    ax.set_ylabel("cuánto crece el tamaño de entrada resuelto en una hora")
    ax.set_title("Con una computadora 1000× más rápida (la tabla de la sección 7, columna 1000x)")
    ax.grid(axis="x", visible=False)
    guardar(fig, "ej01_fig4_comparacion.png")


if __name__ == "__main__":
    figura_geometria()
    figura_factor_vs_tamano()
    figura_familias()
    figura_barras()
