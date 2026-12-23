"""
Genera las figuras del ejercicio 2 (PNG, en esta misma carpeta).

    python3 ej02_figuras.py
"""

import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from ej02_busqueda import (
    arreglo_canonico, buscar, buscar_con_limite, buscar_lo_igual_m, consultas,
    es_hueco, maximo_de_comparaciones,
)

AQUI = os.path.dirname(os.path.abspath(__file__))
AZUL, NARANJA, VERDE, GRIS, ROJO = "#1f6f8b", "#d1661a", "#3a8f5c", "#6b7280", "#b3243c"

plt.rcParams.update({
    "font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.alpha": 0.25, "figure.dpi": 130,
})

SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")


def guardar(fig, nombre):
    ruta = os.path.join(AQUI, nombre)
    fig.savefig(ruta, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("escrita", ruta)


# ---------------------------------------------------------------------------
# Figura 1: el árbol de decisión de la búsqueda binaria, con los intervalos
# ---------------------------------------------------------------------------
def figura_arbol(n=7):
    A = arreglo_canonico(n)
    nodos, aristas = [], []
    contador = [0]

    def construir(lo, hi, profundidad):
        """Devuelve el índice del nodo creado. El orden de x es el orden simétrico del árbol."""
        if lo == hi:                                   # hoja: el hueco h_lo
            idx = len(nodos)
            nodos.append(dict(x=contador[0], y=-profundidad, lo=lo, hi=hi, hoja=True))
            contador[0] += 1
            return idx
        m = (lo + hi) // 2
        izq = construir(lo, m, profundidad + 1)
        idx = len(nodos)
        nodos.append(dict(x=contador[0], y=-profundidad, lo=lo, hi=hi, m=m, hoja=False))
        contador[0] += 1
        der = construir(m + 1, hi, profundidad + 1)
        aristas.append((idx, izq, "x < a"))
        aristas.append((idx, der, "x > a"))
        return idx

    construir(0, n, 0)
    fig, ax = plt.subplots(figsize=(13, 5.8))
    ax.axis("off")
    for p, h, etiqueta in aristas:
        a, b = nodos[p], nodos[h]
        ax.plot([a["x"], b["x"]], [a["y"], b["y"]], color=GRIS, lw=1.1, zorder=1)
        xm, ym = (a["x"] + b["x"]) / 2, (a["y"] + b["y"]) / 2
        ax.text(xm, ym + 0.08, "<" if etiqueta == "x < a" else ">", color=GRIS, ha="center", fontsize=9,
                bbox=dict(facecolor="white", edgecolor="none", pad=0.5))
    for nd in nodos:
        if nd["hoja"]:
            ax.text(nd["x"], nd["y"], f"h{str(nd['lo']).translate(SUB)}\n[{nd['lo']},{nd['hi']})\nΦ = 0",
                    ha="center", va="center", fontsize=8.5, zorder=3,
                    bbox=dict(boxstyle="round,pad=0.3", facecolor="#dff0e6", edgecolor=VERDE))
        else:
            m = nd["m"]
            ax.text(nd["x"], nd["y"], f"x vs a{str(m + 1).translate(SUB)}\n[{nd['lo']},{nd['hi']})\nΦ = {nd['hi'] - nd['lo']}\n"
                    f"(= → está en {m})",
                    ha="center", va="center", fontsize=8.5, zorder=3,
                    bbox=dict(boxstyle="round,pad=0.3", facecolor="#dcebf1", edgecolor=AZUL))
    ax.set_xlim(-0.8, contador[0] - 0.2)
    ax.set_ylim(-3.5, 0.45)
    ax.set_title(f"Árbol de decisión de la búsqueda binaria con n = {n}: cada nodo es un intervalo [lo, hi) "
                 f"del invariante y su Φ = hi − lo\n"
                 f"(hojas verdes = los {n + 1} huecos; la altura es {n.bit_length()} = ⌈log₂({n}+1)⌉ = ⌊log₂ {n}⌋ + 1)")
    guardar(fig, "ej02_fig1_arbol.png")


# ---------------------------------------------------------------------------
# Figura 2: el potencial. Izquierda: baja a la mitad. Derecha: variante lo = m.
# ---------------------------------------------------------------------------
def phis_de(A, x):
    traza = []
    buscar(A, x, traza=traza)
    return [hi - lo for (lo, hi, _, _) in traza]


def figura_potencial(n=1000):
    A = arreglo_canonico(n)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12.5, 4.9))

    for x in consultas(n):
        ph = phis_de(A, x)
        a1.plot(range(len(ph)), ph, color=AZUL, alpha=0.06, lw=1)
    ks = list(range(0, 11))
    a1.plot(ks, [n / 2 ** k for k in ks], color=ROJO, ls="--", lw=2, label="cota  n / 2ᵏ")
    peor = [x for x in consultas(n) if len(phis_de(A, x)) == n.bit_length()][0]
    ph = phis_de(A, peor)
    a1.plot(range(len(ph)), ph, color=NARANJA, lw=2.4, marker="o", ms=5,
            label=f"un x de peor caso ({len(ph)} vueltas)")
    a1.set_yscale("log")
    a1.set_ylim(0.7, 1800)
    a1.set_xlabel("vuelta k (0 = antes de la primera comparación)")
    a1.set_ylabel("Φ = hi − lo  al empezar la vuelta")
    a1.set_title(f"Correcta: las {2 * n + 1} consultas posibles (n = {n}), todas bajo la cota")
    a1.legend(frameon=False, loc="upper right")

    x_malo = 2 * n + 1                                # el último hueco: siempre se va por la derecha
    res, phis_mal = buscar_lo_igual_m(A, x_malo, tope=25)
    ph_bien = phis_de(A, x_malo)
    a2.plot(range(len(ph_bien)), ph_bien, color=VERDE, lw=2.4, marker="o", ms=5, label="con lo = m + 1 (termina)")
    a2.plot(range(len(phis_mal)), phis_mal, color=ROJO, lw=2, marker="s", ms=4, label="con lo = m (no termina)")
    a2.annotate("Φ = 1 para siempre:\nm = lo, y lo ← m no mueve nada", xy=(18, 1), xytext=(11.5, 5.5),
                color=ROJO, fontsize=9, arrowprops=dict(arrowstyle="->", color=ROJO))
    a2.annotate(f"termina tras {len(ph_bien)} vueltas:\nel Φ siguiente sería 0", xy=(len(ph_bien) - 1, ph_bien[-1]),
                xytext=(0.3, 4), color=VERDE, fontsize=9, arrowprops=dict(arrowstyle="->", color=VERDE))
    a2.set_yscale("log")
    a2.set_ylim(0.7, 1800)
    a2.set_xlabel("vuelta k")
    a2.set_title(f"El error del ejercicio 7 de la conferencia 3 (n = {n}, x = {x_malo})")
    a2.legend(frameon=False, loc="upper right")
    guardar(fig, "ej02_fig2_potencial.png")


# ---------------------------------------------------------------------------
# Figura 3: cota inferior = peor caso medido
# ---------------------------------------------------------------------------
def figura_cota(nmax=256):
    ns = list(range(1, nmax + 1))
    medido = [maximo_de_comparaciones(n) for n in ns]
    cota = [math.ceil(math.log2(n + 1)) for n in ns]
    ingenua = [math.ceil(math.log(2 * n + 1, 3)) for n in ns]
    fig, ax = plt.subplots(figsize=(9.5, 5))
    ax.step(ns, cota, where="post", color=VERDE, lw=3, alpha=0.55, label="cota de información  ⌈log₂(n+1)⌉  (lema 4 + lema 1)")
    ax.plot(ns, medido, ".", color=AZUL, ms=5, label="peor caso medido de la búsqueda binaria")
    ax.step(ns, ingenua, where="post", color=ROJO, ls="--", lw=1.8,
            label="cota ingenua  ⌈log₃(2n+1)⌉  (2n+1 salidas, 3 ramas)")
    ax.set_xlabel("n (largo del arreglo)")
    ax.set_ylabel("comparaciones")
    ax.set_title("La búsqueda binaria alcanza la cota para todos los n del gráfico\n"
                 "(y la cota ingenua con tres ramas se queda corta; las líneas punteadas marcan n = 2ᵏ − 1 → 2ᵏ)")
    ax.legend(frameon=False, loc="lower right")
    for k in range(1, 9):
        ax.axvline(2 ** k - 0.5, color=GRIS, lw=0.5, ls=":")
    guardar(fig, "ej02_fig3_cota.png")


# ---------------------------------------------------------------------------
# Figura 4: la cota como detector de errores
# ---------------------------------------------------------------------------
def figura_detector(nmax=300):
    ns = list(range(1, nmax + 1))
    presentes, ausentes = [], []
    for n in ns:
        A = arreglo_canonico(n)
        pres = [x for x in consultas(n) if not es_hueco(x)]
        aus = [x for x in consultas(n) if es_hueco(x)]
        presentes.append(100 * sum(buscar_con_limite(A, x)[0] != "está" for x in pres) / len(pres))
        ausentes.append(100 * sum(buscar_con_limite(A, x)[0] == "está" for x in aus) / len(aus))
    fig, ax = plt.subplots(figsize=(10, 4.9))
    ax.plot(ns, presentes, color=ROJO, lw=1.4, label="pruebas con x presente en el arreglo")
    ax.plot(ns, ausentes, color=AZUL, lw=2.6, label="pruebas con x ausente (n + 1 huecos)")
    for k in range(1, 9):
        ax.plot([2 ** k - 1], [presentes[2 ** k - 2]], "o", color=ROJO, ms=5)
        ax.plot([2 ** k], [presentes[2 ** k - 1]], "s", color=NARANJA, ms=5)
    ax.plot([], [], "o", color=ROJO, label="n = 2ᵏ − 1: falla ≈ la mitad")
    ax.plot([], [], "s", color=NARANJA, label="n = 2ᵏ: falla un solo elemento (1/n)")
    ax.set_xlabel("n")
    ax.set_ylabel("% de entradas en que la variante se equivoca")
    ax.set_title("Búsqueda binaria con ⌊log₂ n⌋ vueltas en vez de ⌊log₂ n⌋ + 1\n"
                 "La cota dice que está mal; una batería con x ausente no lo ve nunca")
    ax.legend(frameon=False, loc="upper right", fontsize=9)
    ax.set_ylim(-3, 105)
    guardar(fig, "ej02_fig4_detector.png")


if __name__ == "__main__":
    figura_arbol()
    figura_potencial()
    figura_cota()
    figura_detector()
