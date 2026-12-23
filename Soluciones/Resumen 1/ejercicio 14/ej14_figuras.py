"""
Figuras del ejercicio 14 (PNG en esta carpeta):   python3 ej14_figuras.py
"""

import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Rectangle

from ej14_monedas import (
    Balanza, arbol_decision, buscar_falsa, cota, cota_binaria, peor_caso_algoritmo,
    posiciones_que_falla, profundidades_hojas,
)

AQUI = os.path.dirname(os.path.abspath(__file__))
AZUL, NARANJA, VERDE, GRIS, ROJO = "#1f6f8b", "#d1661a", "#3a8f5c", "#6b7280", "#b3243c"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.alpha": 0.25, "figure.dpi": 130})


def guardar(fig, nombre):
    fig.savefig(os.path.join(AQUI, nombre), bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("escrita", nombre)


# ---------------------------------------------------------------------------
# Figura 1: una ejecución completa (n = 12, la falsa es la moneda 7).
# ---------------------------------------------------------------------------
def fig_traza(n=12, falsa=6):
    traza = []
    buscar_falsa(Balanza(n, falsa), traza)
    pasos = len(traza)
    fig, ax = plt.subplots(figsize=(11, 6.2))
    ax.set_xlim(-1.6, n + 0.3)
    ax.set_ylim(-(pasos + 1) * 1.6, 0.8)
    ax.axis("off")
    ax.set_aspect("equal")
    textos = {-1: "el plato izquierdo pesa menos", 1: "el plato derecho pesa menos", 0: "los platos pesan igual"}
    for k in range(pasos + 1):
        y = -k * 1.6
        C = set(traza[k]["candidatas"]) if k < pasos else {falsa}
        izq = set(traza[k]["izq"]) if k < pasos else set()
        der = set(traza[k]["der"]) if k < pasos else set()
        for c in range(n):
            color = AZUL if c in C else "#d1d5db"
            ax.add_patch(Circle((c + 0.5, y), 0.36, fc=color, ec="white", lw=1))
            ax.text(c + 0.5, y, str(c + 1), ha="center", va="center", color="white" if c in C else GRIS, fontsize=9)
            if c == falsa and k == pasos:
                ax.add_patch(Circle((c + 0.5, y), 0.46, fc="none", ec=ROJO, lw=2.2))
        if k < pasos:
            for conj, col in ((izq, NARANJA), (der, VERDE)):
                xs = [c + 0.5 for c in sorted(conj)]
                ax.add_patch(Rectangle((min(xs) - 0.45, y - 0.55), max(xs) - min(xs) + 0.9, 1.1, fc="none", ec=col, lw=2))
            ax.text(-1.5, y, f"pesada {k + 1}\n{len(C)} candidatas", va="center", fontsize=9)
            ax.text(n / 2 + 0.2, y - 0.85, f"{len(izq)} contra {len(der)}  →  {textos[traza[k]['resultado']]}",
                    ha="center", fontsize=9, color=GRIS)
        else:
            ax.text(-1.5, y, f"resultado\n(en {pasos} pesadas)", va="center", fontsize=9)
    ax.set_title(f"n = {n}, la falsa es la moneda {falsa + 1}: la balanza reparte en tercios, naranja = plato izquierdo, "
                 f"verde = plato derecho", loc="left", fontsize=10)
    guardar(fig, "ej14_fig1_traza.png")


# ---------------------------------------------------------------------------
# Figura 2: el árbol de decisión ternario del algoritmo.
# ---------------------------------------------------------------------------
def _dibujar(ax, arbol, x0, x1, y, dy, estilo, etiqueta=None):
    """Dibuja el subárbol en el intervalo [x0, x1]. Devuelve la x del nodo."""
    x = (x0 + x1) / 2
    if arbol[0] == "hoja":
        ax.add_patch(Rectangle((x - 0.16, y - 0.16), 0.32, 0.32, fc=VERDE, ec="white"))
        return x
    _, m, a, hijos = arbol
    ax.add_patch(Circle((x, y), 0.2, fc=AZUL, ec="white"))
    ax.text(x, y, str(m), ha="center", va="center", color="white", fontsize=8)
    reales = [(i, h) for i, h in enumerate(hijos) if h is not None]
    pesos = [len(profundidades_hojas(h)) for _, h in reales]
    total = sum(pesos)
    corte = x0
    for (i, h), p in zip(reales, pesos):
        ancho = (x1 - x0) * p / total
        xc = _dibujar(ax, h, corte, corte + ancho, y - dy, dy, estilo)
        ax.plot([x, xc], [y - 0.2, y - dy + (0.16 if h[0] == "hoja" else 0.2)], color=GRIS, lw=0.8)
        ax.text((x + xc) / 2, y - dy / 2, "<>="[i], fontsize=7, color=NARANJA, ha="center", va="center",
                bbox=dict(fc="white", ec="none", pad=0.4))
        corte += ancho
    return x


def fig_arboles():
    fig, axes = plt.subplots(2, 1, figsize=(12, 8.6))
    for ax, n in zip(axes, (9, 10)):
        arbol = arbol_decision(n)
        prof = profundidades_hojas(arbol)
        ax.axis("off")
        _dibujar(ax, arbol, 0, 12, 0, 1.4, None)
        ax.set_xlim(-0.2, 12.2)
        ax.set_ylim(-3 * 1.4 - 0.7, 0.6)
        extra = "" if n == 9 else f";  3³ = 27 posibles, {27 - n} sin usar"
        ax.set_title(f"n = {n}: {len(prof)} hojas, profundidad máxima {max(prof)} = ⌈log₃ {n}⌉"
                     f"  ({prof.count(max(prof))} hojas a profundidad {max(prof)}"
                     + (f", {len(prof) - prof.count(max(prof))} a profundidad {min(prof)}" if min(prof) != max(prof) else "")
                     + f"){extra}", loc="left", fontsize=10)
    fig.text(0.5, 0.005, "círculo = nodo con m candidatas (una pesada)   ·   cuadrado verde = hoja (se sabe cuál es)   ·   "
                         "< el plato izquierdo pesa menos,  > el derecho,  = iguales", ha="center", fontsize=8.5, color=GRIS)
    guardar(fig, "ej14_fig2_arboles.png")


# ---------------------------------------------------------------------------
# Figura 3: el costo medido coincide con la cota; y cómo cambia la cota con la aridad.
# ---------------------------------------------------------------------------
def fig_costo():
    ns = np.arange(1, 101)
    medido = [peor_caso_algoritmo(int(n)) for n in ns]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12.6, 4.8))
    a1.step(ns, [cota_binaria(int(n)) for n in ns], where="post", color=GRIS, lw=1.8, ls="--",
            label="⌈log₂ n⌉ (2 respuestas)")
    a1.step(ns, [cota(int(n)) for n in ns], where="post", color=VERDE, lw=6, alpha=0.35, label="cota ⌈log₃ n⌉")
    a1.step(ns, medido, where="post", color=AZUL, lw=2, label="algoritmo (peor caso medido)")
    a1.plot(ns, np.log(ns) / np.log(3), color=NARANJA, lw=1.2, label="log₃ n (sin techo)")
    for k in range(1, 5):
        a1.axvline(3 ** k, color=GRIS, lw=0.6, ls=":")
    a1.set_xlabel("n (monedas)")
    a1.set_ylabel("pesadas en el peor caso")
    a1.set_title("El algoritmo y la cota son la misma escalera")
    a1.legend(frameon=False, fontsize=9, loc="lower right")

    ks = np.arange(1, 9)
    w = 0.27
    for i, (q, col) in enumerate(((2, GRIS), (3, VERDE), (4, ROJO))):
        a2.bar(ks + (i - 1) * w, [q ** int(k) for k in ks], w, color=col,
               label=f"{q} respuestas por pregunta" + (" (la balanza)" if q == 3 else ""))
    a2.set_yscale("log")
    a2.set_xlabel("k = número de preguntas")
    a2.set_ylabel("monedas distinguibles con k preguntas (q^k)")
    a2.set_title("La base de la cota es el número de respuestas posibles")
    a2.legend(frameon=False, fontsize=9, loc="upper left")
    guardar(fig, "ej14_fig3_costo_y_aridad.png")


# ---------------------------------------------------------------------------
# Figura 4: prometer menos que la cota.
# ---------------------------------------------------------------------------
def fig_presupuesto():
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12.6, 4.8))
    for r, col in ((2, AZUL), (3, VERDE), (4, NARANJA)):
        ns = list(range(1, 3 ** (r + 1) + 1))
        fallos = [len(posiciones_que_falla(n, r)) / n for n in ns]
        a1.plot(ns, fallos, color=col, lw=2, label=f"promete r = {r} pesadas")
        a1.plot(ns, [max(0, n - 3 ** r) / n for n in ns], color=col, lw=0.8, ls=":")
        a1.axvline(3 ** r, color=col, lw=0.6, ls=":")
    a1.set_xscale("log")
    a1.set_xlabel("n (monedas)")
    a1.set_ylabel("fracción de posiciones en que se equivoca")
    a1.set_title("Fallos medidos = n − 3ʳ (punteada)")
    a1.legend(frameon=False, fontsize=9, loc="upper left")

    rs = np.arange(1, 8)
    ns = [3 ** int(r) + 1 for r in rs]
    teoria = [1 - (1 - 1 / n) ** 20 for n in ns]
    a2.plot(rs, teoria, "o-", color=ROJO, lw=2)
    for r, n, t in zip(rs, ns, teoria):
        a2.text(r, t + 0.035, f"n = {n}", ha="center", fontsize=8)
    a2.set_ylim(0, 1.05)
    a2.set_xlabel("r (pesadas prometidas; n = 3ʳ + 1)")
    a2.set_ylabel("prob. de que 20 pruebas al azar lo detecten")
    a2.set_title("El algoritmo que promete una pesada menos falla en UNA posición,\n"
                 "y las pruebas al azar lo ven cada vez menos: 1 − (1 − 1/n)²⁰")
    guardar(fig, "ej14_fig4_presupuesto.png")


if __name__ == "__main__":
    fig_traza()
    fig_arboles()
    fig_costo()
    fig_presupuesto()
