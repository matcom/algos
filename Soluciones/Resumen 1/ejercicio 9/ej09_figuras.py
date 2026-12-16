"""
Genera las figuras del ejercicio 9 (PNG, en esta misma carpeta).

    python3 ej09_figuras.py

Todo lo que se dibuja sale de correr los algoritmos: nada está escrito a mano.
"""

import os
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from ej09_mezcla import (
    GENERADORES, MEZCLAS, adversario, correr, mezcla_estandar, mezcla_optimizada,
    tasa_de_fallo, todas_las_entradas,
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
# Figura 1: la cadena del adversario y los pares que cada mezcla compara.
# ---------------------------------------------------------------------------
def dibujar_cadena(ax, mezcla, n, titulo):
    r = adversario(mezcla, n)
    comparados = r["comparados"]
    pos = {}
    for k in range(2 * n):
        pos[k] = (k, 1.0 if k % 2 == 0 else 0.0)        # A arriba (pares), B abajo (impares)
    for k in range(2 * n - 1):
        (x1, y1), (x2, y2) = pos[k], pos[k + 1]
        if (k, k + 1) in comparados:
            ax.plot([x1, x2], [y1, y2], color=NARANJA, lw=2.4, zorder=1)
        else:
            ax.plot([x1, x2], [y1, y2], color=ROJO, lw=2.6, ls=(0, (3, 2)), zorder=1)
            ax.text((x1 + x2) / 2 + 0.12, (y1 + y2) / 2, "nunca\ncomparado", color=ROJO, fontsize=7.5,
                    ha="left", va="center")
    for k in range(2 * n):
        x, y = pos[k]
        es_a = k % 2 == 0
        etiqueta = f"a{k // 2 + 1}" if es_a else f"b{k // 2 + 1}"
        ax.scatter([x], [y], s=520, color="white", edgecolor=AZUL if es_a else VERDE, lw=2, zorder=3)
        ax.text(x, y, etiqueta, ha="center", va="center", fontsize=9, zorder=4)
    ax.text(-0.9, 1.0, "lista A", ha="right", va="center", color=AZUL)
    ax.text(-0.9, 0.0, "lista B", ha="right", va="center", color=VERDE)
    ax.set_xlim(-2, 2 * n)
    ax.set_ylim(-0.55, 1.55)
    ax.axis("off")
    ax.set_title(f"{titulo}: {r['comparaciones']} comparaciones de {2 * n - 1} pares", fontsize=10.5)
    return r


def figura_cadena(n=5):
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(9.5, 6.4))
    dibujar_cadena(a1, mezcla_estandar, n, "mezcla estándar")
    r = dibujar_cadena(a2, mezcla_optimizada, n, "mezcla «optimizada»")
    salida = " ".join(str(v) for v in r["salida"])
    a2.text(n - 0.5, -0.5, f"salida sobre esta entrada:  {salida}   ← los dos últimos están al revés",
            ha="center", color=ROJO, fontsize=9)
    fig.suptitle(f"La entrada del adversario (n = {n}): a₁ < b₁ < a₂ < b₂ < … < aₙ < bₙ", y=1.0)
    guardar(fig, "ej09_fig1_cadena.png")


# ---------------------------------------------------------------------------
# Figura 2: peor caso medido y distribución de comparaciones.
# ---------------------------------------------------------------------------
def figura_conteo():
    ns = list(range(1, 9))
    peor = {nombre: [] for nombre in MEZCLAS}
    for n in ns:
        for nombre, m in MEZCLAS.items():
            peor[nombre].append(max(correr(m, A, B)[1] for A, B in todas_las_entradas(n)))

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4.8))
    a1.plot(ns, [2 * n - 1 for n in ns], color=GRIS, ls="--", lw=1.6, label="cota mínima 2n − 1 (conferencia 5, §6)")
    a1.plot(ns, peor["estándar"], "o-", color=AZUL, lw=2, ms=7, label="estándar")
    a1.plot(ns, peor["con inserción binaria"], "s", color=VERDE, ms=10, mfc="none", mew=2, label="con inserción binaria")
    a1.plot(ns, peor["optimizada (enunciado)"], "o-", color=ROJO, lw=2, ms=7, label="«optimizada»: 2n − 2")
    a1.fill_between(ns, peor["optimizada (enunciado)"], [2 * n - 1 for n in ns], color=ROJO, alpha=0.12)
    a1.text(4.6, 2.2, "zona sombreada: por debajo de la cota,\nimposible para una mezcla correcta", color=ROJO, fontsize=9)
    a1.set_xlabel("n (largo de cada lista)")
    a1.set_ylabel("comparaciones en el peor caso")
    a1.set_title("Peor caso medido sobre TODAS las entradas")
    a1.legend(frameon=False, fontsize=8.5, loc="upper left")

    n = 6
    cuentas = {nombre: Counter(correr(m, A, B)[1] for A, B in todas_las_entradas(n))
               for nombre, m in MEZCLAS.items() if nombre != "con inserción binaria"}
    xs = range(0, 2 * n)
    ancho = 0.38
    a2.bar([x - ancho / 2 for x in xs], [cuentas["estándar"][x] for x in xs], ancho, color=AZUL, label="estándar")
    a2.bar([x + ancho / 2 for x in xs], [cuentas["optimizada (enunciado)"][x] for x in xs], ancho,
           color=ROJO, label="«optimizada»")
    a2.set_xlabel("comparaciones hechas")
    a2.set_ylabel(f"cuántas de las {sum(cuentas['estándar'].values())} entradas (n = {n})")
    a2.set_xticks(list(xs))
    a2.set_title("Distribución sobre todas las entradas posibles, n = 6")
    a2.legend(frameon=False)
    guardar(fig, "ej09_fig2_conteo.png")


# ---------------------------------------------------------------------------
# Figura 3: qué baterías de pruebas lo atrapan.
# ---------------------------------------------------------------------------
def figura_generadores():
    nombres = list(GENERADORES)
    tasas = {nombre: [100 * tasa_de_fallo(m, g) for g in GENERADORES.values()]
             for nombre, m in MEZCLAS.items()}
    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    x = range(len(nombres))
    ancho = 0.27
    colores = {"estándar": AZUL, "optimizada (enunciado)": ROJO, "con inserción binaria": VERDE}
    for i, (nombre, valores) in enumerate(tasas.items()):
        barras = ax.bar([k + (i - 1) * ancho for k in x], valores, ancho, color=colores[nombre], label=nombre)
        for b, v in zip(barras, valores):
            ax.text(b.get_x() + b.get_width() / 2, v + 1.5, f"{v:.0f} %", ha="center", fontsize=8)
    ax.set_xticks(list(x))
    ax.set_xticklabels([n.replace(" ", "\n", 1) if len(n) > 14 else n for n in nombres], fontsize=9)
    ax.set_ylim(0, 112)
    ax.set_ylabel("% de pruebas en que la salida está mal")
    ax.set_title("Misma mezcla, cinco generadores de pruebas: de 0 % a 100 % de detección")
    ax.legend(frameon=False, loc="upper right", fontsize=8.5)
    ax.grid(axis="x", visible=False)
    guardar(fig, "ej09_fig3_generadores.png")


if __name__ == "__main__":
    figura_cadena()
    figura_conteo()
    figura_generadores()
