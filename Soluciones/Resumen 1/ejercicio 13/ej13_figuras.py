"""
Figuras del ejercicio 13 (PNG en esta carpeta):   python3 ej13_figuras.py
"""

import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from ej13_experimentos import tabla_aleatorio, tabla_costo_total, tabla_lema
from ej13_splay import analisis_secuencial, camino, cota_con_periodicidad, cota_seccion_5, potencial, splay

AQUI = os.path.dirname(os.path.abspath(__file__))
AZUL, NARANJA, VERDE, GRIS, ROJO = "#1f6f8b", "#d1661a", "#3a8f5c", "#6b7280", "#b3243c"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.alpha": 0.25, "figure.dpi": 130})


def guardar(fig, nombre):
    fig.savefig(os.path.join(AQUI, nombre), bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("escrita", nombre)


# ---------------------------------------------------------------------------
# Figura 1: los árboles de n = 8 tras cada acceso (el invariante, a la vista).
# ---------------------------------------------------------------------------
def posiciones(raiz):
    """x = clave (orden en-orden), y = -profundidad. Devuelve {clave: (x, y)} y las aristas."""
    pos, aristas, pila = {}, [], [(raiz, 0)]
    while pila:
        x, d = pila.pop()
        pos[x.clave] = (x.clave, -d)
        for h in (x.izq, x.der):
            if h:
                aristas.append((x.clave, h.clave))
                pila.append((h, d + 1))
    return pos, aristas


def figura_arboles(n=8):
    raiz, nodos = camino(n)
    fig, ejes = plt.subplots(3, 3, figsize=(12, 8.4))
    for k, ax in enumerate(ejes.flat):
        ax.axis("off")
        costo = None
        if k > 0:
            costo = splay(nodos[k - 1])
            raiz = nodos[k - 1]
        pos, aristas = posiciones(raiz)
        for a, b in aristas:
            ax.plot([pos[a][0], pos[b][0]], [pos[a][1], pos[b][1]], color=GRIS, lw=1.1, zorder=1)
        for clave, (x, y) in pos.items():
            if k == 0:
                color = GRIS
            elif clave == k:
                color = ROJO
            elif clave < k:
                color = AZUL                      # el camino izquierdo (el invariante)
            else:
                color = NARANJA                   # R_k, lo que falta por recorrer
            ax.scatter([x], [y], s=330, color=color, zorder=2)
            ax.text(x, y, str(clave), color="white", ha="center", va="center", fontsize=9, zorder=3)
        ax.set_xlim(0, n + 1)
        ax.set_ylim(-n, 1)
        ax.set_title("árbol inicial: el camino" if k == 0 else f"tras acceder a {k}   (costo {costo})", fontsize=10)
    fig.suptitle("n = 8.  Rojo: la raíz recién accedida.  Azul: el camino izquierdo k−1, …, 1 (el invariante).  "
                 "Naranja: lo que falta (R_k)", y=0.995, fontsize=10)
    guardar(fig, "ej13_fig1_arboles.png")


# ---------------------------------------------------------------------------
# Figura 2: acceso por acceso, costo real, amortizado y cota del lema (n = 64).
# ---------------------------------------------------------------------------
def figura_por_acceso(n=64):
    f = analisis_secuencial(n)["filas"]
    ks = np.array([r["k"] for r in f])
    real = np.array([r["costo"] for r in f], dtype=float)
    am = np.array([r["amortizado"] for r in f])
    cota = np.array([r["cota"] for r in f])
    hoja = np.array([r["tamano"] == 1 for r in f])

    fig, ax = plt.subplots(figsize=(11, 5.2))
    ax.bar(ks, real, color=NARANJA, alpha=0.8, width=0.75, label="costo real (rotaciones)")
    ax.plot(ks, am, "o", color=AZUL, ms=4, label="costo amortizado (costo + ΔΦ)")
    ax.plot(ks[hoja], cota[hoja], "s", color=ROJO, ms=5, label="cota del lema, acceso a una HOJA: 3 log₂ n + 1")
    ax.plot(ks[~hoja], cota[~hoja], "s", color=ROJO, ms=5, mfc="none", label="cota del lema, acceso a un nodo interno")
    ax.set_yscale("log")
    ax.set_xlabel("acceso k (clave k)")
    ax.set_ylabel("rotaciones (escala logarítmica)")
    ax.set_xlim(0, n + 1)
    ax.set_ylim(0.8, 120)
    ax.set_title(f"n = {n}: el costo real es chico, pero el costo amortizado (costo + ΔΦ) y la cota del lema no:\n"
                 "tras los primeros accesos, el exceso sobre el costo real es el crédito que reconstruye Φ")
    ax.legend(frameon=False, fontsize=9, loc="upper right")
    guardar(fig, "ej13_fig2_por_acceso.png")


# ---------------------------------------------------------------------------
# Figura 3: las cotas contra el costo real, por acceso.
# ---------------------------------------------------------------------------
def figura_cotas():
    ks = list(range(2, 18))
    ns = [2 ** k for k in ks]
    tn = {n: T / n for n, T, _ in tabla_costo_total(ns)}
    lema = {r["n"]: r for r in tabla_lema([2 ** k for k in range(3, 11)])}
    nn = np.array(ns, dtype=float)

    fig, ax = plt.subplots(figsize=(9.6, 5.4))
    ax.semilogx(nn, [cota_seccion_5(n) / n for n in ns], color=ROJO, lw=2, label="cota de la sección 5:  [n(3 log₂ n + 1) + log₂ n!] / n")
    ax.semilogx(nn, [cota_con_periodicidad(n) / n for n in ns], color=ROJO, lw=1.6, ls="--",
                label="con Φ_final = Φ_0 (el árbol vuelve al camino):  3 log₂ n + 1")
    xs = sorted(lema)
    ax.semilogx(xs, [lema[n]["rangos_reales"] / n for n in xs], "o-", color=NARANJA, lw=1.8, ms=4.5,
                label="lema con los rangos verdaderos:  Σ (3 log₂(n/s_i) + 1) / n")
    ax.semilogx(nn, [tn[n] for n in ns], "s-", color=AZUL, lw=2.2, ms=4.5, label="costo real  T(n) / n")
    ax.set_xlabel("n")
    ax.set_ylabel("rotaciones por acceso")
    ax.set_title("Mismo recorrido, tres cotas y el costo real: la cota crece con log n, el costo se estabiliza")
    ax.legend(frameon=False, fontsize=9, loc="upper left")
    ax.set_ylim(0, 75)
    guardar(fig, "ej13_fig3_cotas.png")


# ---------------------------------------------------------------------------
# Figura 4: donde la cota es ajustada y donde no.
# ---------------------------------------------------------------------------
def figura_ajustada():
    ks_sec = list(range(2, 18))
    sec = [(n, r) for n, T, r in tabla_costo_total([2 ** k for k in ks_sec])]
    ale = tabla_aleatorio([2 ** k for k in range(4, 15)])
    nn = np.array([2 ** k for k in range(3, 18)], dtype=float)

    fig, ax = plt.subplots(figsize=(9.6, 5.6))
    ax.semilogx(nn, 3 * np.log2(nn) + 1, color=ROJO, lw=2.2, label="cota del lema: 3 log₂ n + 1 por acceso")
    ax.semilogx([n for n, _ in ale], [c for _, c in ale], "o-", color=NARANJA, lw=2, ms=5,
                label="splay, accesos aleatorios (medido)")
    ax.semilogx(nn, 0.5 * (np.floor(np.log2(nn)) - 1), color=VERDE, lw=1.8, ls="--",
                label="cota inferior para accesos aleatorios en CUALQUIER árbol: ½(⌊log₂ n⌋ − 1)")
    ax.semilogx([n for n, _ in sec], [c for _, c in sec], "s-", color=AZUL, lw=2.2, ms=5,
                label="splay, claves 1..n en orden (medido)")
    ax.set_xlabel("n")
    ax.set_ylabel("rotaciones por acceso")
    ax.set_title("El lema es ajustado en accesos aleatorios (entre la cota verde y la roja)\n"
                 "y no lo es en el acceso secuencial (la azul queda lejos y plana)")
    ax.legend(frameon=False, fontsize=9, loc="upper left")
    ax.set_ylim(0, 58)
    guardar(fig, "ej13_fig4_ajustada.png")


# ---------------------------------------------------------------------------
# Figura 5: el potencial a lo largo del recorrido.
# ---------------------------------------------------------------------------
def figura_potencial():
    fig, ax = plt.subplots(figsize=(9.6, 5.2))
    for n, color in [(64, GRIS), (256, VERDE), (1024, AZUL)]:
        raiz, nodos = camino(n)
        phis = [potencial(raiz)]
        for k in range(1, n + 1):
            splay(nodos[k - 1])
            phis.append(potencial(nodos[k - 1]))
        ax.plot(np.arange(n + 1) / n, np.array(phis) / n, color=color, lw=2,
                label=f"n = {n}:  Φ_0/n = {phis[0] / n:.2f},  mínimo = {min(phis) / n:.2f}·n")
    ax.set_xlabel("k / n   (fracción del recorrido)")
    ax.set_ylabel("Φ / n")
    ax.set_title("El potencial se vacía en los primeros ≈ log₂ n accesos y se vuelve a llenar durante el resto\n"
                 "(el árbol vuelve a ser el camino, que tiene Φ = log₂ n! ≈ n log₂ n)")
    ax.legend(frameon=False, fontsize=9, loc="upper left", bbox_to_anchor=(0.06, 0.97))
    guardar(fig, "ej13_fig5_potencial.png")


if __name__ == "__main__":
    figura_arboles()
    figura_por_acceso()
    figura_cotas()
    figura_ajustada()
    figura_potencial()
