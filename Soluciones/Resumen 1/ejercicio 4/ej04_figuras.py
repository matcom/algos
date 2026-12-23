"""
Genera las figuras del ejercicio 4 (PNG, en esta misma carpeta).

    python3 ej04_figuras.py
"""

import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle

from ej04_turing import (
    INCREMENTAR, SIN_DESBORDE, SIN_RETORNO, cinta_desde_entero, incrementos_encadenados, potencial,
    total_exacto, traza_configuraciones, un_incremento, unos_finales,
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
# Figura 1: el diagrama de estados de la máquina
# ---------------------------------------------------------------------------
def figura_maquina():
    fig, ax = plt.subplots(figsize=(11.5, 4.6))
    ax.axis("off")
    ax.set_xlim(-2.6, 9.6)
    ax.set_ylim(-2.1, 2.5)
    ax.set_aspect("equal")

    pos = {"inc": (0, 0), "ret": (4.2, 0), "fin": (8.2, 0)}
    nombres = {"inc": "inc\n(acarreo)", "ret": "ret\n(volver)", "fin": "fin"}
    for k, (x, y) in pos.items():
        ax.add_patch(Circle((x, y), 0.72, facecolor="#dcebf1" if k != "fin" else "#dff0e6", edgecolor=AZUL if k != "fin" else VERDE, lw=2))
        if k == "fin":
            ax.add_patch(Circle((x, y), 0.6, facecolor="none", edgecolor=VERDE, lw=1.4))
        ax.text(x, y, nombres[k], ha="center", va="center", fontsize=10, fontweight="bold")

    def flecha(a, b, rad=0.0, color=GRIS):
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=16, lw=1.6, color=color,
                                     connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0))

    # inicio
    flecha((-2.3, 0), (-0.74, 0), color=NARANJA)
    ax.text(-2.5, 0.35, "inicio: cabezal\nen el bit menos\nsignificativo", ha="left", va="bottom", fontsize=8.5, color=NARANJA)

    # bucle de inc (acarreo)
    flecha((-0.38, 0.62), (0.38, 0.62), rad=-1.6, color=AZUL)
    ax.text(0, 1.72, "1 → 0, mover a la izquierda\n(el acarreo sigue)", ha="center", fontsize=9, color=AZUL)

    # inc -> ret: dos transiciones
    flecha((0.72, 0.22), (3.5, 0.22), rad=-0.08, color=AZUL)
    ax.text(2.1, 0.5, "0 → 1, mover a la derecha", ha="center", fontsize=9, color=AZUL)
    flecha((0.72, -0.22), (3.5, -0.22), rad=0.08, color=AZUL)
    ax.text(2.1, -0.72, "B → 1, mover a la derecha\n(el acarreo pasó el bit más significativo)", ha="center", va="top", fontsize=9, color=AZUL)

    # bucle de ret
    flecha((3.82, 0.62), (4.58, 0.62), rad=-1.6, color=AZUL)
    ax.text(4.2, 1.72, "0 → 0 ,  1 → 1,  mover a la derecha\n(hasta el blanco)", ha="center", fontsize=9, color=AZUL)

    # ret -> fin
    flecha((4.92, 0), (7.48, 0), color=VERDE)
    ax.text(6.2, 0.3, "B → B, mover a la izquierda", ha="center", fontsize=9, color=VERDE)
    ax.text(6.2, -0.35, "(el cabezal queda sobre\nel bit menos significativo)", ha="center", va="top", fontsize=8.5, color=GRIS)

    ax.set_title("INCREMENTAR: 3 estados, 6 transiciones. Cada transición es (símbolo leído → símbolo escrito, movimiento)")
    guardar(fig, "ej04_fig1_maquina.png")


# ---------------------------------------------------------------------------
# Figura 2: un incremento paso a paso (n = 23 = 10111 -> 11000, t = 3, 8 pasos)
# ---------------------------------------------------------------------------
def figura_ejecucion(n=23):
    ventana, filas = traza_configuraciones(n)
    fig, ax = plt.subplots(figsize=(9.6, 6.3))
    ax.axis("off")
    ancho, alto = 0.72, 0.62
    k = len(filas)
    for fila, (paso, estado, x, celdas) in enumerate(filas):
        y0 = (k - 1 - fila) * (alto + 0.12)
        ax.text(-0.35, y0 + alto / 2, f"paso {paso}", ha="right", va="center", fontsize=10, fontweight="bold")
        for j, (cx, simbolo) in enumerate(zip(ventana, celdas)):
            x0 = j * ancho
            es_cabezal = cx == x
            color = "#fff3d6" if es_cabezal else "white"
            ax.add_patch(Rectangle((x0, y0), ancho, alto, facecolor=color, edgecolor=NARANJA if es_cabezal else GRIS,
                                   lw=2.2 if es_cabezal else 0.8))
            ax.text(x0 + ancho / 2, y0 + alto / 2, "" if simbolo == "B" else simbolo, ha="center", va="center",
                    fontsize=13, fontweight="bold" if es_cabezal else "normal",
                    color=NARANJA if es_cabezal else ("black" if simbolo != "B" else GRIS))
        etiqueta = {"inc": "acarreo (inc)", "ret": "volviendo (ret)", "fin": "terminó (fin)"}[estado]
        color = {"inc": AZUL, "ret": VERDE, "fin": ROJO}[estado]
        ax.text(len(ventana) * ancho + 0.2, y0 + alto / 2, etiqueta, ha="left", va="center", fontsize=9.5, color=color)
    # índices de bit sobre la primera fila
    for j, cx in enumerate(ventana):
        if cx <= 0 and -cx <= n.bit_length():
            ax.text(j * ancho + ancho / 2, k * (alto + 0.12) - 0.02, f"bit {-cx}", ha="center", fontsize=7.5, color=GRIS)
    ax.set_xlim(-1.6, len(ventana) * ancho + 2.3)
    ax.set_ylim(-0.3, k * (alto + 0.12) + 0.5)
    t = unos_finales(n)
    ax.set_title(f"INCREMENTAR sobre {n} = {bin(n)[2:]}: t = {t} unos finales, {2 * t + 2} pasos = 2t + 2\n"
                 f"({t + 1} para subir con el acarreo, {t + 1} para volver) y queda {n + 1} = {bin(n + 1)[2:]}")
    guardar(fig, "ej04_fig2_ejecucion.png")


# ---------------------------------------------------------------------------
# Figura 3: costos reales, potencial y total
# ---------------------------------------------------------------------------
def figura_costos():
    N = 64
    reales = [un_incremento(n)["pasos"] for n in range(N)]
    phi = [potencial(cinta_desde_entero(n)) for n in range(N + 1)]
    amort = [reales[n] + phi[n + 1] - phi[n] for n in range(N)]

    fig, (a1, a2, a3) = plt.subplots(1, 3, figsize=(16, 4.7))
    a1.bar(range(N), reales, color=AZUL, width=0.85, label="costo real  2t + 2")
    a1.plot(range(N), amort, color=ROJO, lw=2.4, label="costo amortizado = 4 (siempre)")
    a1.set_xlabel("n  (el incremento que lleva de n a n + 1)")
    a1.set_ylabel("pasos de la máquina")
    a1.set_title("Costo de cada incremento: picos en n = 2ᵏ − 1")
    a1.legend(frameon=False, loc="upper left")

    a2.step(range(N + 1), phi, where="post", color=NARANJA, lw=2)
    a2.set_xlabel("n  (valor del contador)")
    a2.set_ylabel("Φ = 2 · (número de unos)")
    a2.set_title("El potencial: sube 2 si el incremento es barato,\ncae a lo grande cuando el acarreo es largo")
    a2.set_ylim(-0.5, 14)

    ms = [2 ** (j / 4) for j in range(0, 4 * 16 + 1)]
    ms = sorted({int(round(m)) for m in ms})
    exacto = [total_exacto(m) for m in ms]
    a3.loglog(ms, [4 * m for m in ms], "--", color=GRIS, lw=1.5, label="4m (cota del potencial)")
    a3.loglog(ms, exacto, color=VERDE, lw=3, alpha=0.7, label="total medido = 4m − 2·popcount(m)")
    a3.loglog(ms, [m * (2 * (m.bit_length() - 1) + 2) for m in ms], color=ROJO, lw=2,
              label="cota ingenua: m · (peor incremento)")
    a3.set_xlabel("m  (número de incrementos desde 0)")
    a3.set_ylabel("pasos totales")
    a3.set_title("Total: lineal. La cota ingenua pierde un factor log m")
    a3.legend(frameon=False, loc="upper left", fontsize=9)
    guardar(fig, "ej04_fig3_costos.png")


# ---------------------------------------------------------------------------
# Figura 4: qué ven las pruebas
# ---------------------------------------------------------------------------
def figura_errores():
    detecta = {
        "SIN_RETORNO\n(no vuelve al bit menos significativo)": [0.0, 0.0, 100.0],
        "SIN_DESBORDE\n(sin transición para el acarreo final)": [20 / 2 ** 20 * 100, 12 / 4096 * 100, 100.0],
    }
    categorias = ["incrementos aislados,\nn al azar de hasta 20 bits", "incrementos aislados,\ntodos los n < 4096", "m incrementos\nseguidos desde 0"]
    fig, ax = plt.subplots(figsize=(10.5, 4.9))
    ancho = 0.36
    piso = 1e-4
    for i, (nombre, valores) in enumerate(detecta.items()):
        xs = [j + (i - 0.5) * ancho for j in range(3)]
        alturas = [max(v, piso) for v in valores]
        barras = ax.bar(xs, alturas, width=ancho, color=[ROJO, AZUL][i], label=nombre.replace("\n", " "))
        for b, v in zip(barras, valores):
            texto = "0 %" if v == 0 else (f"{v:.4f} %".replace(".", ",") if v < 0.01 else
                                          (f"{v:.2f} %".replace(".", ",") if v < 10 else f"{v:.0f} %"))
            ax.text(b.get_x() + b.get_width() / 2, max(b.get_height(), piso) * 1.6, texto, ha="center", fontsize=9)
    ax.set_yscale("log")
    ax.set_ylim(piso, 1000)
    ax.set_xticks(range(3))
    ax.set_xticklabels(categorias)
    ax.set_ylabel("% de entradas de la batería en que el error se manifiesta")
    ax.set_title("La pregunta del ejercicio (m incrementos SEGUIDOS) atrapa los dos errores;\n"
                 "una batería de incrementos aislados no ve el primero y casi nunca el segundo")
    ax.legend(frameon=False, loc="upper left", fontsize=9)
    ax.grid(axis="x", visible=False)
    guardar(fig, "ej04_fig4_errores.png")


if __name__ == "__main__":
    figura_maquina()
    figura_ejecucion()
    figura_costos()
    figura_errores()
