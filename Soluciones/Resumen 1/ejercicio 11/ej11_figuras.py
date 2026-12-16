"""
Figuras del ejercicio 11 (PNG en esta carpeta):   python3 ej11_figuras.py
"""

import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle

from ej11_experimentos import medir_division, medir_mochila, pendiente
from ej11_mochila import (
    SEGUNDOS_POR_ANIO, memoria_bytes, segundos_division, segundos_mochila,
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
# Figura 1: log2(costo) contra bits. Exponencial = recta; polinomial = se aplana.
# ---------------------------------------------------------------------------
def fig_pendientes():
    m, d = medir_mochila(5, 20), medir_division(4, 40)
    bm, cm = zip(*m)
    bd, cd = zip(*d)
    pm, pd = pendiente(m), pendiente(d, 8)
    bs = np.arange(1, 41)

    fig, ax = plt.subplots(figsize=(8.6, 5.2))
    ax.plot(bm, np.log2(cm), "o", color=NARANJA, ms=5, label=f"mochila, n = 5: celdas medidas (pendiente {pm:.2f})")
    ax.plot(bs, np.log2(5 * 2.0 ** bs), color=NARANJA, lw=1, ls=":")
    ax.plot(bd, np.log2(cd), "s", color=AZUL, ms=4.5, label=f"primalidad por división: divisiones medidas (pendiente {pd:.2f})")
    ax.plot(bs, bs / 2, color=AZUL, lw=1, ls=":")
    ax.plot(bs, np.log2(bs ** 3), color=VERDE, lw=2.2, label="un algoritmo polinomial en los bits, b³ (la pendiente se aplana)")
    ax.set_xlabel("bits del número que manda (W en la mochila, n en la primalidad)")
    ax.set_ylabel("log₂ de las operaciones")
    ax.set_title("Exponencial en los bits = recta en este gráfico;  polinomial en los bits = curva que se aplana\n"
                 "(cada bit más: ×2 en la mochila, ×√2 en la división, ×(1 + 3/b) en b³)")
    ax.legend(frameon=False, fontsize=9, loc="upper left")
    ax.set_xlim(0, 41)
    guardar(fig, "ej11_fig1_pendientes.png")


# ---------------------------------------------------------------------------
# Figura 2: lo que cuesta de verdad, en tiempo y en memoria.
# ---------------------------------------------------------------------------
def fig_tiempo_memoria():
    bs = np.arange(1, 81)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12.5, 5))

    a1.semilogy(bs, [segundos_mochila(100, int(b)) for b in bs], color=NARANJA, lw=2.4, label="mochila, n = 100  (n·2ᵇ celdas)")
    a1.semilogy(bs, [segundos_division(int(b)) for b in bs], color=AZUL, lw=2.4, label="primalidad por división  (2^(b/2))")
    hitos = [(1, "1 segundo"), (3600, "1 hora"), (SEGUNDOS_POR_ANIO, "1 año"), (4.35e17, "edad del universo")]
    for y, txt in hitos:
        a1.axhline(y, color=GRIS, ls="--", lw=0.9)
        a1.text(1.5, y * 1.5, txt, color=GRIS, fontsize=8.5)
    a1.axvline(64, color=ROJO, lw=1, ls=":")
    a1.text(65.5, 1e-7, "b = 64", color=ROJO, fontsize=8.5)
    a1.annotate("5,8·10⁴ años (b = 64, n = 100)", xy=(64, segundos_mochila(100, 64)),
                xytext=(8, 1e12), color=NARANJA, fontsize=9, arrowprops=dict(arrowstyle="->", color=NARANJA))
    a1.set_ylim(1e-9, 1e26)
    a1.set_xlabel("bits de W (o de n)")
    a1.set_ylabel("tiempo a 10⁹ operaciones por segundo")
    a1.set_title("Tiempo")
    a1.legend(frameon=False, fontsize=9, loc="upper left")

    GB = 2 ** 30
    a2.semilogy(bs[:50], [memoria_bytes(100, int(b)) / GB for b in bs[:50]], color=NARANJA, lw=2.4, ls="-",
                label="una fila de W + 1 celdas (8 B por celda)")
    a2.semilogy(bs[:50], [memoria_bytes(100, int(b), completa=True) / GB for b in bs[:50]], color=NARANJA, lw=2.0, ls="--",
                label="tabla completa n × (W + 1), n = 100")
    for y, txt in [(16, "16 GB (una laptop)"), (1024, "1 TB"), (2 ** 20 * 1024, "1 EB")]:
        a2.axhline(y, color=GRIS, ls="--", lw=0.9)
        a2.text(1.5, y * 1.4, txt, color=GRIS, fontsize=8.5)
    a2.set_ylim(1e-9, 1e18)
    a2.set_xlabel("bits de W")
    a2.set_ylabel("memoria de la tabla (GB)")
    a2.set_title("Memoria: se acaba antes que la paciencia")
    a2.legend(frameon=False, fontsize=9, loc="lower right")
    guardar(fig, "ej11_fig2_tiempo_memoria.png")


# ---------------------------------------------------------------------------
# Figura 3: el mismo algoritmo con dos codificaciones de W.
# ---------------------------------------------------------------------------
def fig_codificaciones():
    L = np.arange(5, 61)
    binario = 2.0 ** (L - 5)                       # n = 1: L = k + 5 bits, costo 2^k
    unario = L - 3.0                               # W en unario: W = L - c, costo ~ W + 1
    fig, ax = plt.subplots(figsize=(8.4, 4.8))
    ax.semilogy(L, binario, color=NARANJA, lw=2.4, label="W escrito en binario  (L = log W + O(1)):  costo ≈ 2^L")
    ax.semilogy(L, unario, color=VERDE, lw=2.4, label="W escrito en unario  (L ≈ W):  costo ≈ L")
    ax.semilogy(L, L ** 3.0, color=GRIS, lw=1.2, ls="--", label="L³, para comparar")
    ax.set_xlabel("tamaño de la entrada L (en bits)")
    ax.set_ylabel("celdas de la tabla (n = 1)")
    ax.set_ylim(1, 1e17)
    ax.set_title("El mismo algoritmo, la misma tabla: es polinomial o exponencial según cómo se escribe W")
    ax.legend(frameon=False, fontsize=9, loc="upper left")
    guardar(fig, "ej11_fig3_codificaciones.png")


# ---------------------------------------------------------------------------
# Figura 4: un bit más duplica la tabla.
# ---------------------------------------------------------------------------
def fig_tabla_duplica():
    fig, ax = plt.subplots(figsize=(9.6, 4.6))
    ax.axis("off")
    ancho_celda, alto = 0.18, 0.55
    for fila, b in enumerate(range(1, 6)):
        y = 4.6 - fila * 0.95
        W1 = 2 ** b
        ax.text(0.0, y + 0.22, f"W = {W1 - 1}\nb = {b} bit{'s' if b > 1 else ''}", fontsize=9, va="center")
        for j in range(b):                                    # los bits de W
            ax.add_patch(Rectangle((1.5 + 0.34 * j, y + 0.05), 0.3, 0.34, fc=AZUL, ec="white"))
            ax.text(1.5 + 0.34 * j + 0.15, y + 0.22, "1", color="white", ha="center", va="center", fontsize=8)
        ax.text(1.5 + 0.34 * b + 0.1, y + 0.22, "← W en binario", fontsize=8, color=AZUL, va="center")
        for j in range(W1):                                   # la tabla: una fila de W + 1 celdas
            ax.add_patch(Rectangle((5.6 + ancho_celda * j, y), ancho_celda * 0.92, alto * 0.7, fc=NARANJA, ec="white", lw=0.5))
        ax.text(5.6 + ancho_celda * W1 + 0.1, y + 0.2, f"{W1} celdas", fontsize=8.5, color=NARANJA, va="center")
    ax.set_xlim(0, 11.6)
    ax.set_ylim(0, 5.5)
    ax.set_title("Un bit más en W: la entrada crece en 1, la tabla se duplica", loc="left")
    guardar(fig, "ej11_fig4_tabla_duplica.png")


if __name__ == "__main__":
    fig_pendientes()
    fig_tiempo_memoria()
    fig_codificaciones()
    fig_tabla_duplica()
