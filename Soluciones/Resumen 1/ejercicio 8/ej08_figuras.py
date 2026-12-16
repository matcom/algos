"""
Genera las figuras del ejercicio 8 (PNG, en esta misma carpeta).

    python3 ej08_figuras.py
"""

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

from ej08_pesados import (
    GENERADORES, clasificar_exhaustivo, oraculo, pesados, primera_pasada,
    sin_verificar, tasa_de_fallos,
)

AQUI = os.path.dirname(os.path.abspath(__file__))
AZUL, NARANJA, VERDE, GRIS, ROJO = "#1f6f8b", "#d1661a", "#3a8f5c", "#6b7280", "#b3243c"
PASTEL = ["#cfe8d5", "#f6dcb8", "#d9d2ee", "#f3cfd6", "#cfe3f3", "#e8e6b8"]

plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "figure.dpi": 130})


def guardar(fig, nombre):
    ruta = os.path.join(AQUI, nombre)
    fig.savefig(ruta, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("escrita", ruta)


# ---------------------------------------------------------------------------
# Figura 1: la primera pasada paso a paso, con las ternas que se van formando
# ---------------------------------------------------------------------------
def grupos_de_la_traza(A):
    traza = []
    primera_pasada(A, traza)
    pos1, pos2, ternas = [], [], []
    for i, x, accion, *_ in traza:
        if accion == "c1+":
            pos1.append(i)
        elif accion == "c2+":
            pos2.append(i)
        elif accion == "nuevo c1":
            pos1 = [i]
        elif accion == "nuevo c2":
            pos2 = [i]
        else:                                           # cancela: x, una copia de c1 y una de c2
            ternas.append((pos1.pop(), pos2.pop(), i))
    return traza, ternas, pos1, pos2


def dibujar_traza(ax, A, titulo):
    traza, ternas, sobrev1, sobrev2 = grupos_de_la_traza(A)
    n = len(A)
    color = {}
    for j, t in enumerate(ternas):
        for i in t:
            color[i] = PASTEL[j % len(PASTEL)]
    for i in sobrev1:
        color[i] = "#9cc9dc"
    for i in sobrev2:
        color[i] = "#f1b98a"

    for i, x in enumerate(A):
        ax.add_patch(FancyBboxPatch((i - 0.36, -0.36), 0.72, 0.72, boxstyle="round,pad=0.02",
                                    fc=color[i], ec="#444", lw=1))
        ax.text(i, 0, x, ha="center", va="center", fontsize=13, fontweight="bold")
        _, _, accion, c1, k1, c2, k2 = traza[i][0], traza[i][1], traza[i][2], traza[i][3], traza[i][4], traza[i][5], traza[i][6]
        s1 = f"{c1}:{k1}" if k1 > 0 else "·"
        s2 = f"{c2}:{k2}" if k2 > 0 else "·"
        ax.text(i, -0.75, s1, ha="center", va="center", color=AZUL, fontsize=10)
        ax.text(i, -1.15, s2, ha="center", va="center", color=NARANJA, fontsize=10)
        marca = {"cancela": "✂", "nuevo c1": "◂", "nuevo c2": "◂"}.get(accion, "+")
        ax.text(i, 0.62, marca, ha="center", va="center", color=ROJO if accion == "cancela" else GRIS, fontsize=9)
    ax.text(-0.75, -0.75, "c1:k1", ha="right", va="center", color=AZUL, fontsize=10)
    ax.text(-0.75, -1.15, "c2:k2", ha="right", va="center", color=NARANJA, fontsize=10)
    ax.text(-0.75, 0, "A[i]", ha="right", va="center", color=GRIS)
    # numeración de las ternas, debajo
    for j, t in enumerate(ternas):
        xm = sum(t) / 3
        ax.text(xm, -1.6, f"terna {j + 1}", ha="center", color=GRIS, fontsize=8)
    verdad = sorted(oraculo(A))
    atajo = sin_verificar(A)
    ax.set_xlim(-2.2, max(n, 11) - 0.3)
    ax.set_ylim(-2.6, 1.0)
    ax.axis("off")
    ax.set_title(titulo, loc="left", fontsize=11)
    ax.text(n - 0.4, -2.3,
            f"pesados de verdad: {{{', '.join(verdad)}}}    candidatos con contador > 0: {{{', '.join(map(str, atajo))}}}",
            ha="right", color=VERDE if set(atajo) == set(verdad) else ROJO, fontsize=9.5)


def figura_traza():
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(11, 6.2), gridspec_kw={"height_ratios": [1, 1]})
    dibujar_traza(a1, list("ABCABDABCAB"),
                  "(a) n = 11, n/3 ≈ 3,67: A y B aparecen 4 veces. Tres ternas {A,B,C}, {A,B,D}, {A,B,C} y las copias que sobreviven")
    dibujar_traza(a2, list("ABCDB"),
                  "(b) n = 5, n/3 ≈ 1,67: sólo B es pesado, pero D sobrevive con contador 1 (falso positivo del atajo)")
    fig.suptitle("La primera pasada de dos candidatos. Cada caja tiene el color de la terna en que se canceló;\n"
                 "las azules son copias de c1 y las naranjas de c2 (lo que dice el contador).",
                 y=1.02, fontsize=11)
    guardar(fig, "ej08_fig1_traza.png")


# ---------------------------------------------------------------------------
# Figura 2: qué generadores atrapan el atajo
# ---------------------------------------------------------------------------
def figura_generadores():
    nombres = list(GENERADORES)
    fig, ejes = plt.subplots(1, 2, figsize=(12, 4.6), sharey=True)
    for ax, (lo, hi, casos, titulo) in zip(ejes, [
            (1, 15, 4000, "n al azar entre 1 y 15 (4000 arreglos por generador)"),
            (999, 999, 300, "n = 999 (300 arreglos por generador)")]):
        tasas = [100 * tasa_de_fallos(GENERADORES[g], sin_verificar, lo, hi, casos, 5) for g in nombres]
        ok = [100 * tasa_de_fallos(GENERADORES[g], pesados, lo, hi, casos, 5) for g in nombres]
        xs = range(len(nombres))
        b1 = ax.bar([x - 0.2 for x in xs], tasas, 0.4, color=ROJO,
                    label="atajo (sin verificar)")
        b2 = ax.bar([x + 0.2 for x in xs], ok, 0.4, color=GRIS, label="con segunda pasada")
        for b, t in zip(b1, tasas):
            ax.text(b.get_x() + b.get_width() / 2, t + 1.2, f"{t:.1f} %", ha="center", fontsize=9, fontweight="bold")
        ax.set_xticks(list(xs))
        ax.set_xticklabels(["dos pesados\nplantados", "un pesado\nplantado", "binario", "3 símbolos", "5 símbolos"], fontsize=9)
        ax.set_title(titulo, fontsize=10)
        ax.set_ylim(0, 85)
        ax.grid(axis="y", alpha=0.25)
    ejes[0].set_ylabel("% de arreglos en que la salida es incorrecta")
    ejes[0].legend(frameon=False, loc="upper left", fontsize=9)
    fig.suptitle("Sólo \"dos pesados plantados\" es invisible para el atajo, a cualquier tamaño. "
                 "El binario lo atrapa con n chico y deja de hacerlo con n grande.", y=1.02, fontsize=11)
    guardar(fig, "ej08_fig2_generadores.png")


# ---------------------------------------------------------------------------
# Figura 3: clasificación exhaustiva por número de pesados
# ---------------------------------------------------------------------------
def figura_exhaustiva():
    tabla, falsos_negativos = clasificar_exhaustivo(4, 9)
    assert falsos_negativos == 0
    fig, ax = plt.subplots(figsize=(8.4, 4.8))
    etiquetas = ["0 pesados", "1 pesado", "2 pesados"]
    for h in (0, 1, 2):
        total, mal = tabla[h]
        ax.bar(h, total - mal, color=VERDE, width=0.6, label="el atajo acierta" if h == 0 else None)
        ax.bar(h, mal, bottom=total - mal, color=ROJO, width=0.6, label="el atajo se equivoca" if h == 0 else None)
        ax.text(h, total + 3500, f"{100 * mal / total:.1f} % mal", ha="center", fontweight="bold")
        ax.text(h, total / 2, f"{total:,}\narreglos".replace(",", " "), ha="center", color="white", fontsize=9)
    ax.set_xticks([0, 1, 2])
    ax.set_xticklabels(etiquetas)
    ax.set_ylabel("arreglos")
    ax.set_title("Todos los arreglos de largo 1 a 9 sobre 4 símbolos, según cuántos elementos pesan más de n/3\n"
                 "(el atajo nunca omite un pesado: sus errores son sólo falsos positivos)", fontsize=10)
    ax.legend(frameon=False)
    ax.grid(axis="y", alpha=0.25)
    guardar(fig, "ej08_fig3_exhaustivo.png")


if __name__ == "__main__":
    figura_traza()
    figura_generadores()
    figura_exhaustiva()
