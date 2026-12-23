"""
Genera las figuras del ejercicio 5 (PNG, en esta carpeta):  python3 figuras_05.py
Los números de cada figura salen de ejercicio_05.py; ninguno está escrito a mano.
"""
import math
import os
from fractions import Fraction

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

from ejercicio_05 import (ALFAS, VEREDICTOS, bits, costo_no_arista, escalera_coherente, exponente)

AQUI = os.path.dirname(os.path.abspath(__file__))
AZUL, ROJO, VERDE, GRIS, NARANJA = "#2b6cb0", "#c53030", "#2f855a", "#718096", "#dd6b20"
C_PNE, C_ETH, C_SETH, C_NADA = "#fed7d7", "#feebc8", "#fefcbf", "#e2e8f0"
plt.rcParams.update({"font.size": 11, "axes.titlesize": 12, "figure.dpi": 150,
                     "savefig.bbox": "tight", "savefig.facecolor": "white"})

CORTO = {
    "a": "vertex cover en 1,1ᵏ(n+m)", "b": "independiente en 2^√N", "c": "3-SAT en 1,3ⁿ",
    "d": "∀k, k-SAT en 1,99ⁿ", "e": "FPTAS makespan, m libre", "f": "1,9-aprox. k-center",
    "g": "suma de subconjuntos, T ≤ n⁵", "h": "aprox. razón n del TSP", "i": "1,5-aprox. vertex cover",
    "j": "1,4-aprox. vertex cover",
}


def caja(ax, x, y, w, h, color, borde, texto=None, fs=11, lw=2.2, z=1, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.25",
                                fc=color, ec=borde, lw=lw, zorder=z))
    if texto:
        ax.text(x + w / 2, y + h / 2, texto, ha="center", va="center", fontsize=fs,
                fontweight="bold" if bold else "normal", zorder=z + 1)


# ----------------------------------------------------------------------- figura 1 ----------
def fig_escalera():
    assert escalera_coherente(VEREDICTOS)
    grupos = {g: [k for k, v in VEREDICTOS.items() if v["grupo"] == g] for g in ("pne", "eth", "seth", "nada")}
    fig, ax = plt.subplots(figsize=(13.5, 7.4))
    ax.set_xlim(0, 15.6); ax.set_ylim(0, 7.9); ax.axis("off")
    # tres cajas anidadas: la exterior es «refutaría la SETH»
    caja(ax, 0.2, 0.2, 10.4, 7.3, C_SETH, "#b7791f", z=1)
    caja(ax, 0.6, 0.55, 9.6, 5.15, C_ETH, "#c05621", z=2)
    caja(ax, 1.0, 0.9, 8.8, 2.9, C_PNE, ROJO, z=3)
    ax.text(0.45, 7.15, "refutaría la SETH   (zona exterior)", fontsize=11.5, color="#744210", fontweight="bold", va="center")
    ax.text(0.85, 5.4, "refutaría la ETH   (y por tanto la SETH)", fontsize=11.5, color="#7b341e", fontweight="bold", va="center")
    ax.text(1.25, 3.5, "refutaría P ≠ NP   (y por tanto la ETH y la SETH)", fontsize=11.5, color="#9b2c2c", fontweight="bold", va="center")

    def items(lista, x0, y0, ancho, alto, borde, columnas=2):
        for idx, k in enumerate(lista):
            c, f = idx % columnas, idx // columnas
            caja(ax, x0 + c * (ancho + 0.2), y0 - f * (alto + 0.15), ancho, alto, "white", borde,
                 f"({k}) {CORTO[k]}", fs=9.8, lw=1.6, z=6)
    items(grupos["pne"], 1.3, 2.35, 4.1, 0.85, ROJO)
    items(grupos["eth"], 1.3, 4.0, 4.1, 0.85, "#c05621")
    items(grupos["seth"], 1.0, 5.95, 4.4, 0.85, "#b7791f")
    ax.text(5.6, 6.38, "← solo la SETH: no toca la ETH", fontsize=9.5, color="#744210", va="center", style="italic")
    # ninguna de las tres
    caja(ax, 11.2, 0.2, 4.2, 7.3, C_NADA, GRIS, z=1)
    ax.text(13.3, 7.1, "ninguna de las tres", fontsize=11.5, color="#2d3748", fontweight="bold", ha="center")
    for idx, k in enumerate(grupos["nada"]):
        caja(ax, 11.5, 5.7 - idx * 1.3, 3.6, 0.85, "white", GRIS, f"({k}) {CORTO[k]}", fs=9.8, lw=1.6, z=6)
    ax.text(13.3, 0.7, "la zona dice lo que se puede demostrar,\nno qué es verdad en el mundo real", fontsize=9, color=GRIS, ha="center", style="italic")
    ax.set_title("Los diez resultados hipotéticos sobre la escalera  P = NP  ⇒  ¬ETH  ⇒  ¬SETH", pad=8)
    fig.savefig(os.path.join(AQUI, "fig-e5-1-escalera.png"))
    plt.close(fig)


# ----------------------------------------------------------------------- figura 2 ----------
def fig_vertex_cover():
    ds = 1.3606
    r2 = math.sqrt(2)
    fig, ax = plt.subplots(figsize=(12.5, 3.9))
    y0, h = 0.0, 0.5
    ax.add_patch(plt.Rectangle((1.0, y0), ds - 1.0, h, fc="#feb2b2", ec="none"))
    ax.add_patch(plt.Rectangle((ds, y0), r2 - ds, h, fc="#fc8181", ec="none"))
    ax.add_patch(plt.Rectangle((r2, y0), 2.0 - r2, h, fc="#cbd5e0", ec="none"))
    ax.plot([1.0, 2.0], [y0, y0], color="black", lw=1.2)
    for x, txt, baja in ((1.0, "1", 0.0), (ds, "1,3606", 0.0), (r2, "√2 ≈ 1,4142", 0.17), (2.0, "2", 0.0)):
        ax.plot([x, x], [y0 - 0.06, y0 + h + 0.06], color="black", lw=1.2)
        ax.text(x, y0 - 0.12 - baja, txt, ha="center", va="top", fontsize=10.5)
    ax.text((1.0 + ds) / 2, y0 + h / 2, "NP-duro", ha="center", va="center", fontsize=10)
    ax.text((r2 + 2.0) / 2, y0 + h / 2, "no se sabe\n(cap. 23, §12)", ha="center", va="center", fontsize=10)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(fc="#feb2b2", label="α < 1,3606: NP-duro (Dinur–Safra, 2005)"),
                       Patch(fc="#fc8181", label="α < √2: NP-duro (Khot–Minzer–Safra, 2023)"),
                       Patch(fc="#cbd5e0", label="√2 ≤ α < 2: no se sabe")],
              loc="lower center", bbox_to_anchor=(0.5, -0.22), ncol=3, frameon=False, fontsize=9.5)
    # marcas (i), (j) y el algoritmo del libro
    ax.annotate("(j) razón 1,4\n⇒ P = NP", xy=(1.4, y0 + h), xytext=(1.4, 1.35), ha="center", fontsize=10.5, color=ROJO,
                arrowprops=dict(arrowstyle="->", color=ROJO, lw=1.6))
    ax.annotate("(i) razón 1,5\nninguna de las tres", xy=(1.5, y0 + h), xytext=(1.58, 1.35), ha="center", fontsize=10.5, color=GRIS,
                arrowprops=dict(arrowstyle="->", color=GRIS, lw=1.6))
    ax.annotate("emparejamiento\nmaximal (cap. 21, §3)", xy=(2.0, y0 + h), xytext=(1.9, 1.35), ha="center", fontsize=10.5, color=VERDE,
                arrowprops=dict(arrowstyle="->", color=VERDE, lw=1.6))
    ax.annotate("1,36  (Dinur–Safra\nsí lo cubriría)", xy=(1.36, y0 + h), xytext=(1.17, 1.35), ha="center", fontsize=9.5, color="#9b2c2c",
                arrowprops=dict(arrowstyle="->", color="#9b2c2c", lw=1.2))
    ax.set_xlim(0.97, 2.05); ax.set_ylim(-0.75, 2.05); ax.axis("off")
    ax.set_title("Vertex cover: razón α que alcanzaría un algoritmo polinomial  (rojo: α < √2 es NP-duro; gris: zona abierta)")
    fig.savefig(os.path.join(AQUI, "fig-e5-2-vertex-cover.png"))
    plt.close(fig)


# ----------------------------------------------------------------------- figura 3 ----------
def fig_tsp():
    n = 5
    a = ALFAS["n"](n)
    c = costo_no_arista(n, a)
    c2 = costo_no_arista(n, ALFAS["2"](n))
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(14.5, 4.6), gridspec_kw=dict(width_ratios=[1.35, 1]))
    # izquierda: dónde caen los costos con α(n) = n y con el c de α = 2 (n = 5)
    top = int(a * n) + 15
    filas = (("c de α = 2\n(c = %d)" % c2, c2, GRIS, 2.2), ("c de α(n) = n\n(c = %d)" % c, c, ROJO, 0.0))
    for nombre, cc, col, y in filas:
        ax.add_patch(plt.Rectangle((n, y + 0.55), int(a * n) - n, 0.45, fc="#c6f6d5", ec=VERDE, lw=1.5))
        ax.text((n + int(a * n)) / 2, y + 0.775, f"si hay ciclo: costo ∈ [n, α·n] = [{n}, {int(a * n)}]", ha="center", va="center", fontsize=9.3)
        peor_no = (n - 1) + cc
        ax.add_patch(plt.Rectangle((peor_no, y), top - peor_no, 0.45, fc="#fed7d7", ec=ROJO, lw=1.5))
        ax.text(peor_no + 0.4, y + 0.225, f"sin ciclo: costo ≥ {peor_no}", ha="left", va="center", fontsize=9.3)
        ax.text(n - 0.6, y + 0.5, nombre, ha="right", va="center", fontsize=9.8, color=col)
    ax.plot([int(a * n), int(a * n)], [-0.25, 3.3], ls="--", color="black", lw=1)
    ax.text(int(a * n), 3.4, f"α·n = {int(a * n)}", ha="center", fontsize=10)
    ax.text(top - 0.3, 2.95, "rangos solapados:\nno separa", ha="right", va="center", fontsize=9.3, color=GRIS)
    ax.text(top - 0.3, 0.95, "rangos disjuntos:\nseparados", ha="right", va="center", fontsize=9.3, color=ROJO)
    ax.set_xlim(-8, top); ax.set_ylim(-0.4, 3.8); ax.set_yticks([]); ax.spines[["left", "right", "top"]].set_visible(False)
    ax.set_xticks(range(0, top, 5))
    ax.set_xlabel("costo del recorrido (n = 5, algoritmo de razón n)")
    ax.set_title("Con el c de α = 2 los rangos se solapan; con el c de α(n) = n quedan separados")
    # derecha: bits de c
    ns = list(range(2, 201))
    for nombre, col in (("2", AZUL), ("n", ROJO), ("n²", NARANJA), ("2ⁿ", VERDE)):
        ax2.plot(ns, [bits(costo_no_arista(m, ALFAS[nombre](m))) for m in ns], color=col, lw=2, label=f"α(n) = {nombre}")
    ax2.set_xlabel("n (ciudades)"); ax2.set_ylabel("bits de c"); ax2.grid(alpha=.3); ax2.legend(loc="upper left")
    ax2.set_title("c siempre cabe en pocos bits: la reducción es polinomial")
    fig.savefig(os.path.join(AQUI, "fig-e5-3-tsp.png"))
    plt.close(fig)


# ----------------------------------------------------------------------- figura 4 ----------
def fig_suma():
    ns = list(range(1, 31))
    T = [int("1" * n + "4" * n) for n in ns]               # meta de la reducción del cap. 19, §8 con k = n
    N5 = [(4 * n) ** 5 for n in ns]                         # N = 2n + 2k = 4n números
    fig, ax = plt.subplots(figsize=(9.2, 4.9))
    ax.plot(ns, [math.log10(t) for t in T], "o-", color=ROJO, ms=4, lw=2, label="T de la reducción de 3-SAT  (≈ 10^(2n−1))")
    ax.plot(ns, [math.log10(v) for v in N5], "s-", color=AZUL, ms=4, lw=2, label="N⁵,  N = 4n números")
    ax.plot(ns, [math.log10(4 * n * t) for n, t in zip(ns, T)], ls=":", color=NARANJA, lw=1.8, label="celdas de la tabla  N·T")
    cruce = next(n for n, t, v in zip(ns, T, N5) if t > v)
    ax.axvspan(0.5, cruce - 0.5, color="#c6f6d5", alpha=0.6)
    ax.text(cruce / 2 + 0.25, 30, "T ≤ N⁵:\nla tabla\nes polinomial", ha="center", va="center", fontsize=9.5, color=VERDE)
    ax.text(cruce + 2.5, 44, f"T > N⁵ desde n = {cruce}:\nla tabla es exponencial en n", ha="left", va="center", fontsize=10, color=ROJO)
    ax.set_xlabel("n = variables de la fórmula (con k = n cláusulas)"); ax.set_ylabel("log₁₀ del valor")
    ax.set_title("(g) La tabla O(NT) es polinomial en la zona T ≤ N⁵, y las instancias difíciles quedan fuera")
    ax.legend(loc="upper left"); ax.grid(alpha=.3)
    fig.savefig(os.path.join(AQUI, "fig-e5-4-suma-subconjuntos.png"))
    plt.close(fig)


# ----------------------------------------------------------------------- figura 5 ----------
def fig_exponentes():
    d_c, d_d = exponente(1.3), exponente(1.99)
    ks = list(range(3, 15))
    fig, ax = plt.subplots(figsize=(10.5, 5.2))
    ax.set_xlim(2.4, 14.6); ax.set_ylim(-0.04, 1.08)
    ax.axhline(1, color="black", lw=1)
    ax.text(14.5, 1.012, "s_k ≤ 1  (fuerza bruta)", ha="right", fontsize=9.5)
    # (d): techo uniforme para todo k
    ax.axhline(d_d, color=ROJO, lw=2)
    ax.fill_between([2.4, 14.6], d_d, 1, color="#fed7d7", alpha=0.6)
    ax.annotate("la SETH exige que s_k suba hasta 1 (franja roja):\nun techo uniforme 0,9928 < 1 para todo k la deja vacía", xy=(10.0, 0.996),
                xytext=(10.0, 0.78), ha="center", fontsize=9.6, color=ROJO, arrowprops=dict(arrowstyle="->", color=ROJO, lw=1.4))
    ax.text(3.0, d_d - 0.05, f"(d)  s_k ≤ log₂ 1,99 = {d_d:.4f}  para todo k", fontsize=10.2, color=ROJO)
    # (c): solo k = 3
    ax.plot([3], [d_c], "D", color=NARANJA, ms=10, zorder=5)
    ax.annotate(f"(c)  s₃ ≤ log₂ 1,3 = {d_c:.4f}\nsolo para k = 3: s₃ > 0 sigue siendo posible", xy=(3, d_c), xytext=(4.1, 0.42),
                fontsize=10, color=NARANJA, arrowprops=dict(arrowstyle="->", color=NARANJA))
    # (b): techo → 0
    ax.annotate("", xy=(3, 0.0), xytext=(3, 0.18), arrowprops=dict(arrowstyle="->", color=VERDE, lw=2.4))
    ax.text(3.25, 0.085, "(b)  s₃ = 0: techo menor que todo δ > 0  ⇒  ETH falsa", fontsize=10, color=VERDE, va="center")
    # (a): lineal en k
    ax.plot(ks, [exponente(1.1) * 0 + 0.0 for _ in ks], alpha=0)    # (solo para fijar el eje)
    ax.text(14.4, 0.56, "(a)  1,1ᵏ = 2^(0,1375 k), con k el parámetro\nde vertex cover (no el k de k-SAT):\nexponente Θ(k), no o(k); no toca nada", ha="right", fontsize=9.4, color=GRIS)
    ax.set_xlabel("k  (literales por cláusula)"); ax.set_ylabel("exponente δ en 2^(δ n)")
    ax.set_title("Qué techo pone cada hipótesis sobre s_k = ínf{δ : k-SAT en O(2^(δn))}   (esquema, no datos medidos)")
    ax.grid(alpha=.25)
    fig.savefig(os.path.join(AQUI, "fig-e5-5-exponentes.png"))
    plt.close(fig)


if __name__ == "__main__":
    for f in (fig_escalera, fig_vertex_cover, fig_tsp, fig_suma, fig_exponentes):
        f()
        print("ok", f.__name__)
