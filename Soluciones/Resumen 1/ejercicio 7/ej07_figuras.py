"""
Genera las figuras del ejercicio 7 (PNG, en esta carpeta).   python3 ej07_figuras.py
Todo sale de ejecuciones reales de los algoritmos, no de fórmulas dibujadas.
"""

import itertools
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from ej07_mediana import (
    a_antes_que_b, cota_informacion, mediana_descarte, mediana_oraculo,
    mediana_particion, techo_log2,
)
from ej07_optimo import arbol_de_decision

AQUI = os.path.dirname(os.path.abspath(__file__))
AZUL, NARANJA, VERDE, GRIS, ROJO = "#1f6f8b", "#d1661a", "#3a8f5c", "#b8bec6", "#b3243c"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "figure.dpi": 130})


def guardar(fig, nombre):
    ruta = os.path.join(AQUI, nombre)
    fig.savefig(ruta, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("escrita", ruta)


# ---------------------------------------------------------------------------
# Figura 1: la traza del algoritmo 2 sobre un ejemplo con n = 8
# ---------------------------------------------------------------------------
def figura_traza():
    A = [2, 5, 9, 11, 13, 14, 20, 22]
    B = [1, 3, 4, 7, 8, 15, 16, 18]
    n = len(A)
    ventanas, traza, c = [], [], [0]
    res = mediana_descarte(A, B, c, traza=traza, ventanas=ventanas)
    assert res == mediana_oraculo(A, B) == 9 and c[0] == 4

    fig, ax = plt.subplots(figsize=(10.5, 8.2))
    ancho, alto, sep = 0.9, 0.9, 1.0
    for t, ((la, lb, m), (i, j, ok)) in enumerate(zip(ventanas, traza)):
        y0 = -t * 3.0
        for fila, (arr, l, color, nombre, yy, cmp_idx) in enumerate([
                (A, la, AZUL, "A", y0 + 1.1, i), (B, lb, NARANJA, "B", y0, j)]):
            ax.text(-0.9, yy + alto / 2, nombre, ha="center", va="center", fontweight="bold", color=color)
            for k, v in enumerate(arr):
                dentro = l <= k < l + m
                borde = 3.0 if k == cmp_idx else 0.8
                ax.add_patch(Rectangle((k * sep, yy), ancho, alto, facecolor=color if dentro else GRIS,
                                       alpha=0.85 if dentro else 0.35, edgecolor="black" if k == cmp_idx else "#555",
                                       lw=borde))
                ax.text(k * sep + ancho / 2, yy + alto / 2, str(v), ha="center", va="center",
                        color="white" if dentro else "#555", fontweight="bold" if dentro else "normal")
        a, b = A[i], B[j]
        ult = t == len(traza) - 1
        if ult:
            txt = (f"m = 1: queda un elemento por arreglo. Comparación {t + 1}: A[{i + 1}] = {a} ≤ B[{j + 1}] = {b}? "
                   f"{'sí' if ok else 'no'}  →  la mediana es min({a}, {b}) = {min(a, b)}")
        else:
            nuevo = ventanas[t + 1]
            txt = (f"m = {m}. Comparación {t + 1}: A[{i + 1}] = {a} ≤ B[{j + 1}] = {b}? {'sí' if ok else 'no'}  →  "
                   + ("se descartan A[1..%d] y los B posteriores a B[%d]" % (i + 1, j + 1) if ok else
                      "se descartan B[1..%d] y los A posteriores a A[%d]" % (j + 1, i + 1)) +
                   f"  →  nuevo m = {nuevo[2]}")
        ax.text(0, y0 + 2.25, txt, fontsize=9.3, va="bottom")
    # resaltar la mediana
    la, lb, m = ventanas[-1]
    ganador_en_a = A[la] <= B[lb]
    k = la if ganador_en_a else lb
    yy = (1.1 + -(len(traza) - 1) * 3.0) if ganador_en_a else -(len(traza) - 1) * 3.0
    ax.add_patch(Rectangle((k * sep - 0.06, yy - 0.06), ancho + 0.12, alto + 0.12, fill=False, edgecolor=VERDE, lw=4))
    ax.set_xlim(-1.5, n * sep + 0.3)
    ax.set_ylim(-3 * (len(traza) - 1) - 0.6, 3.5)
    ax.axis("off")
    ax.set_title("El algoritmo de descarte sobre n = 8: cuatro comparaciones, ⌈log₂ 16⌉ = 4\n"
                 "(colores = ventana que sigue viva; gris = descartado; borde grueso = elementos comparados)")
    guardar(fig, "ej07_fig1_traza.png")


# ---------------------------------------------------------------------------
# Figura 2: el árbol de decisión completo para n = 4
# ---------------------------------------------------------------------------
def figura_arbol(n=4):
    arbol = arbol_de_decision(n)
    pos = {}
    contador = [0]

    def colocar(nodo, prof, ident):
        if "salida" in nodo:
            x = contador[0]
            contador[0] += 1
            pos[ident] = (x, -prof)
            return x
        xs = colocar(nodo["si"], prof + 1, ident + "s")
        xn = colocar(nodo["no"], prof + 1, ident + "n")
        pos[ident] = ((xs + xn) / 2, -prof)
        return (xs + xn) / 2

    colocar(arbol, 0, "r")
    fig, ax = plt.subplots(figsize=(11, 5.6))

    def dibujar(nodo, ident):
        x, y = pos[ident]
        if "salida" in nodo:
            lado, i = nodo["salida"]
            ax.text(x, y, f"{lado}{i + 1}", ha="center", va="center", fontweight="bold", color="white",
                    bbox=dict(boxstyle="round,pad=0.35", fc=AZUL if lado == "A" else NARANJA, ec="none"))
            return
        i, j = nodo["cmp"]
        ax.text(x, y, f"A{i + 1} ≤ B{j + 1}", ha="center", va="center", fontsize=9,
                bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#444"))
        for rama, suf, et in [("si", "s", "sí"), ("no", "n", "no")]:
            xh, yh = pos[ident + suf]
            ax.plot([x, xh], [y - 0.12, yh + 0.14], color="#777", lw=1, zorder=0)
            ax.text((x + xh) / 2 + (-0.12 if suf == "s" else 0.12), (y + yh) / 2, et, fontsize=8,
                    color="#555", ha="center")
            dibujar(nodo[rama], ident + suf)

    dibujar(arbol, "r")
    ax.set_xlim(-0.7, contador[0] - 0.3)
    ax.set_ylim(-3.6, 0.5)
    ax.axis("off")
    ax.set_title(f"Árbol de decisión del algoritmo de descarte para n = {n}, obtenido corriéndolo sobre las "
                 f"{70} intercalaciones\n8 hojas a profundidad 3: una por cada elemento que puede ser la mediana "
                 "(A₁..A₄, B₁..B₄), ninguna desperdiciada")
    guardar(fig, "ej07_fig2_arbol_n4.png")


# ---------------------------------------------------------------------------
# Figura 3: comparaciones, los dos algoritmos contra la cota
# ---------------------------------------------------------------------------
def peores_exhaustivos(tope):
    p1, p2 = [], []
    for n in range(1, tope + 1):
        w1 = w2 = 0
        for pos in itertools.combinations(range(2 * n), n):
            s = set(pos)
            A = list(pos)
            B = [x for x in range(2 * n) if x not in s]
            c = [0]
            mediana_particion(A, B, c)
            w1 = max(w1, c[0])
            c = [0]
            mediana_descarte(A, B, c)
            w2 = max(w2, c[0])
        p1.append(w1)
        p2.append(w2)
    return p1, p2


def figura_cotas():
    tope = 10
    p1, p2 = peores_exhaustivos(tope)
    ns = list(range(1, tope + 1))
    cota = [cota_informacion(n) for n in ns]
    assert p2 == cota
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12.5, 4.8), gridspec_kw={"width_ratios": [1.1, 1]})
    w = 0.27
    a1.bar([n - w for n in ns], p1, w, color=NARANJA, label="algoritmo 1 (partición): ⌈log₂(n+1)⌉ + 1")
    a1.bar(ns, p2, w, color=AZUL, label="algoritmo 2 (descarte): ⌈log₂ n⌉ + 1")
    a1.bar([n + w for n in ns], cota, w, color=VERDE, label="cota de información ⌈log₂ 2n⌉")
    for n in ns:
        if n & (n - 1) == 0 and n > 1:
            a1.annotate("n potencia de 2:\n+1", xy=(n - w, p1[n - 1]), xytext=(n - 0.5, p1[n - 1] + 0.9),
                        fontsize=7.5, ha="center", color=ROJO, arrowprops=dict(arrowstyle="->", color=ROJO))
    a1.set_xticks(ns)
    a1.set_xlabel("n")
    a1.set_ylabel("comparaciones en el peor caso")
    a1.set_ylim(0, 7.3)
    a1.set_title(f"Peor caso EXACTO, recorriendo las C(2n, n) entradas (n ≤ {tope})")
    a1.legend(frameon=False, fontsize=8, loc="upper left")

    exps = list(range(0, 19))
    xs = [10 ** e for e in exps]
    alg2 = []
    for n in xs:
        A, B = a_antes_que_b(n)
        c = [0]
        mediana_descarte(A, B, c)
        alg2.append(c[0])
    a2.loglog(xs, xs, color=ROJO, lw=2, marker="o", ms=3.5, label="mezclar hasta el n-ésimo: n comparaciones")
    a2.loglog(xs, alg2, color=AZUL, lw=2, marker="o", ms=3.5, label="descarte (medido): ⌈log₂ n⌉ + 1")
    a2.loglog(xs, [cota_informacion(n) for n in xs], color=VERDE, lw=1.3, ls="--", label="cota de información")
    a2.set_xlabel("n")
    a2.set_ylabel("comparaciones")
    a2.set_title("Con n hasta 10¹⁸ (arreglos virtuales): 61 comparaciones")
    a2.annotate("61", xy=(1e18, alg2[-1]), xytext=(1e15, 3), color=AZUL, fontweight="bold",
                arrowprops=dict(arrowstyle="->", color=AZUL))
    a2.legend(frameon=False, fontsize=8, loc="upper left")
    for a in (a1, a2):
        a.grid(alpha=0.25)
    guardar(fig, "ej07_fig3_cotas.png")


if __name__ == "__main__":
    figura_traza()
    figura_arbol()
    figura_cotas()
