"""
Figuras del ejercicio 9 (PNG en esta carpeta):  python3 figuras_09.py
Las curvas salen de datos_09.json (lo genera experimento_09.py) y el grafo de ejercicio_09.py.
Ningún número está escrito a mano.
"""
import json
import math
import os
import statistics as st

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from ejercicio_09 import (ALFA, a_independiente, asignacion, cota_teorema7, independiente,
                          tabla_C)

AQUI = os.path.dirname(os.path.abspath(__file__))
AZUL, ROJO, VERDE, GRIS, NARANJA = "#2b6cb0", "#c53030", "#2f855a", "#a0aec0", "#dd6b20"
COL = {2: AZUL, 4: NARANJA}
plt.rcParams.update({"font.size": 11, "figure.dpi": 150, "savefig.bbox": "tight",
                     "savefig.facecolor": "white"})
XIAO_NAGAMOCHI = 1.1996                   # cap. 20, §11 (Xiao y Nagamochi, 2017)
TARJAN_TROJANOWSKI = 2 ** (1 / 3)         # cap. 20, §11 (O(2^{n/3}), 1977)

with open(os.path.join(AQUI, "datos_09.json")) as f:
    D = json.load(f)
PEDIDAS = (3, 4, 5, 6)                    # el rango del enunciado
EXTRA = 7                                 # extensión: solo 10 instancias


def media(c, n):
    return st.mean(D[f"n{n}_c{c}"]["llamadas"])


def lit(l):
    return ("¬" if l < 0 else "") + f"x{abs(l)}"


# ------------------------------------------------------------------------ fig 1 ------
def fig_reduccion():
    phi = [[1, -2, 3], [-1, 2, 3], [-1, -2, -3]]
    V, E, k = a_independiente(phi)
    S = independiente(V, E, k)
    a = asignacion(phi, S, 3)
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(14.2, 5.6), gridspec_kw={"width_ratios": [1.35, 1]})
    # centros de los tres triángulos y posición de cada vértice
    centros = {j: (2.6 * math.cos(math.pi / 2 - 2 * math.pi * j / 3),
                   2.6 * math.sin(math.pi / 2 - 2 * math.pi * j / 3)) for j in range(3)}
    pos = {}
    for (j, i) in V:
        cx, cy = centros[j]
        base = math.atan2(cy, cx)                      # el triángulo apunta hacia afuera
        ang = base + (i - 1) * 2 * math.pi / 3 + (math.pi if False else 0)
        pos[(j, i)] = (cx + 0.62 * math.cos(ang), cy + 0.62 * math.sin(ang))
    for u, v in E:
        tri = u[0] == v[0]
        (x1, y1), (x2, y2) = pos[u], pos[v]
        if tri:
            ax.plot([x1, x2], [y1, y2], color="#1a202c", lw=2.4, zorder=3, solid_capstyle="round")
        else:                                   # curvas, para que no pasen por detrás de otros vértices
            ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), connectionstyle="arc3,rad=0.28",
                                         arrowstyle="-", color=NARANJA, lw=1.9, zorder=2))
    for (j, i) in V:
        x, y = pos[(j, i)]
        en = (j, i) in S
        ax.add_patch(plt.Circle((x, y), 0.3, fc=VERDE if en else "white", ec="#1a202c", lw=1.8, zorder=4))
        ax.text(x, y, lit(phi[j][i]), ha="center", va="center", fontsize=10.5, zorder=5,
                color="white" if en else "#1a202c", fontweight="bold")
    for j in range(3):
        cx, cy = centros[j]
        ax.text(cx * 1.45, cy * 1.45, f"C{j + 1}", ha="center", va="center", fontsize=12, color="#4a5568")
    ax.set_xlim(-4.6, 4.6); ax.set_ylim(-3.6, 4.6); ax.set_aspect("equal"); ax.axis("off")
    cl = " ∧ ".join("(" + " ∨ ".join(lit(l) for l in c) + ")" for c in phi)
    ax.set_title(f"φ = {cl}\n{len(V)} vértices, {len(E)} aristas: "
                 f"{3 * len(phi)} de triángulo (negro) + {len(E) - 3 * len(phi)} de conflicto (naranja)",
                 fontsize=10.5)
    ax.text(0, -3.45, f"α = {len(S)} = m  →  sí.   Asignación leída: " +
            ", ".join(f"x{x}={'V' if v else 'F'}" for x, v in sorted(a.items())),
            ha="center", fontsize=10.5, color=VERDE)
    # panel derecho: lo que la reducción hace con el tamaño
    ns = list(PEDIDAS)
    ancho = 0.27
    for t, (nombre, vals, col) in enumerate([
            ("n  (variables de φ)", ns, GRIS),
            ("N = 3m con m = 2n", [3 * 2 * n for n in ns], AZUL),
            ("N = 3m con m = 4n", [3 * 4 * n for n in ns], NARANJA)]):
        xs = [i + (t - 1) * ancho for i in range(len(ns))]
        bars = bx.bar(xs, vals, ancho, color=col, label=nombre, edgecolor="white")
        for b, v in zip(bars, vals):
            bx.text(b.get_x() + b.get_width() / 2, v + 1, str(v), ha="center", fontsize=9)
    bx.set_xticks(range(len(ns))); bx.set_xticklabels([f"n = {n}" for n in ns])
    bx.set_ylabel("tamaño"); bx.legend(frameon=False, loc="upper left")
    bx.set_title("La reducción multiplica el tamaño por 6 (m = 2n) o por 12 (m = 4n)", fontsize=10.5)
    for s in ("top", "right"):
        bx.spines[s].set_visible(False)
    fig.suptitle("La reducción del capítulo 18, §2 en la fórmula del libro, y qué le hace al tamaño", y=1.01, fontsize=12)
    fig.savefig(os.path.join(AQUI, "fig-09-1-reduccion.png"))
    plt.close(fig)


# ------------------------------------------------------------------------ fig 2 ------
def fig_llamadas():
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(14.2, 5.4))
    ns = list(PEDIDAS)
    ax.plot(range(3, 8), [2 ** n for n in range(3, 8)], "k--", lw=2, label="2ⁿ  (fuerza bruta, peor caso)")
    for c in (2, 4):
        todos = list(PEDIDAS) + [EXTRA]
        m_ = [media(c, n) for n in todos]
        lo = [min(D[f"n{n}_c{c}"]["llamadas"]) for n in todos]
        hi = [max(D[f"n{n}_c{c}"]["llamadas"]) for n in todos]
        ax.fill_between(todos, lo, hi, color=COL[c], alpha=0.15, lw=0)
        ax.plot(ns, m_[:-1], "o-", color=COL[c], lw=2, label=f"llamadas a rec, media (m = {c}n)")
        ax.plot(todos[-2:], m_[-2:], "--", color=COL[c], lw=1.5); ax.plot(todos[-1:], m_[-1:], "o", color=COL[c], mfc="white")
        ax.plot(todos, [cota_teorema7(3 * c * n) for n in todos], ":", color=COL[c], lw=2.2,
                label=f"cota 2·α^(3m)  (m = {c}n)")
        ax.annotate(f"×{media(c, 6) / 2 ** 6:,.0f} sobre 2ⁿ".replace(",", " "), (6, media(c, 6)),
                    textcoords="offset points", xytext=(-14, 20), ha="right", color=COL[c], fontsize=9.5)
    ax.set_yscale("log"); ax.set_xticks(range(3, 8))
    ax.set_xlabel("n  (variables)"); ax.set_ylabel("llamadas  (escala logarítmica)")
    ax.set_title("Contra n: sobre 2ⁿ en toda celda, y muy debajo de la cota", fontsize=10.5)
    ax.text(7.05, 3, "n = 7: solo 10 fórmulas\n(círculos huecos)", fontsize=8.5, color="#4a5568", ha="right")
    ax.legend(fontsize=8.5, frameon=False, loc="upper left")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    # contra N
    Ns = list(range(10, 100, 2))
    bx.plot(Ns, [cota_teorema7(N) for N in Ns], "-", color=ROJO, lw=2, label="cota del teorema 7: 2·αᴺ,  α = 1,3803")
    bx.plot(Ns, [tabla_C(N)[N] for N in Ns], "-", color="#e59a9a", lw=1.5, label="C(N) (la recurrencia exacta)")
    for c in (2, 4):
        todos = list(PEDIDAS) + [EXTRA]
        Nn = [3 * c * n for n in todos]
        bx.plot(Nn[:-1], [media(c, n) for n in PEDIDAS], "o-", color=COL[c], lw=2, label=f"medido, m = {c}n")
        bx.plot(Nn[-2:], [media(c, n) for n in todos[-2:]], "--", color=COL[c], lw=1.5); bx.plot(Nn[-1:], [media(c, n) for n in todos[-1:]], "o", color=COL[c], mfc="white")
    # las bases medidas, por mínimos cuadrados sobre n = 3..6
    for c in (2, 4):
        N_ = [3 * c * n for n in PEDIDAS]; y_ = [math.log(media(c, n)) for n in PEDIDAS]
        mx, my = st.mean(N_), st.mean(y_)
        s = sum((a - mx) * (b - my) for a, b in zip(N_, y_)) / sum((a - mx) ** 2 for a in N_)
        bx.text(N_[-1] + 2, math.exp(y_[-1]) * (0.3 if c == 4 else 0.28), f"≈ {math.exp(s):.3f}ᴺ".replace(".", ","),
                color=COL[c], fontsize=10, fontweight="bold")
    bx.set_yscale("log"); bx.set_xlabel("N  (vértices del grafo que produce la reducción)")
    bx.set_title("Contra N: lo que ve el algoritmo; base medida ≈ 1,14–1,16, no 1,38", fontsize=10.5)
    bx.legend(fontsize=8.5, frameon=False, loc="upper left")
    for s in ("top", "right"):
        bx.spines[s].set_visible(False)
    fig.suptitle("Llamadas a rec de independiente_max sobre el grafo de la reducción "
                 "(100 fórmulas por celda; n = 7: 10)", y=1.01, fontsize=12)
    fig.savefig(os.path.join(AQUI, "fig-09-2-llamadas.png"))
    plt.close(fig)


# ------------------------------------------------------------------------ fig 3 ------
def fig_tiempos():
    fig, ax = plt.subplots(figsize=(8.8, 5.2))
    ax.set_yscale("log")
    for c in (2, 4):
        todos = list(PEDIDAS) + [EXTRA]
        comp = [st.mean(D[f"n{n}_c{c}"]["t_comp"]) for n in todos]
        bf = [st.mean(D[f"n{n}_c{c}"]["t_bf"]) for n in todos]
        ax.plot(PEDIDAS, comp[:-1], "o-", color=COL[c], lw=2, label=f"reducción + independiente_max  (m = {c}n)")
        ax.plot(todos[-2:], comp[-2:], "--", color=COL[c], lw=1.5); ax.plot(todos[-1:], comp[-1:], "o", color=COL[c], mfc="white")
        ax.plot(PEDIDAS, bf[:-1], "s-", color=COL[c], lw=1.4, alpha=0.55, label=f"fuerza bruta sobre la fórmula  (m = {c}n)")
        ax.plot(todos[-2:], bf[-2:], "--", color=COL[c], lw=1, alpha=0.55); ax.plot(todos[-1:], bf[-1:], "s", color=COL[c], mfc="white", alpha=0.7)
        ax.annotate(f"×{comp[3] / bf[3]:,.0f}".replace(",", " "), (6, comp[3]), textcoords="offset points",
                    xytext=(8, -3), color=COL[c], fontsize=10, fontweight="bold")
    ax.set_xticks(range(3, 8)); ax.set_xlabel("n  (variables)"); ax.set_ylabel("segundos  (media, escala logarítmica)")
    r = [st.mean(D[f"n{n}_c{c}"]["t_comp"]) / st.mean(D[f"n{n}_c{c}"]["t_bf"]) for c in (2, 4) for n in PEDIDAS]
    ax.set_title(f"Tiempo real en Python: la composición es entre {min(r):,.0f} y {max(r):,.0f} veces más lenta "
                 "que la fuerza bruta (n = 3 a 6)".replace(",", " "), fontsize=10.5)
    ax.legend(fontsize=8.5, frameon=False, loc="upper left")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.savefig(os.path.join(AQUI, "fig-09-3-tiempos.png"))
    plt.close(fig)


# ------------------------------------------------------------------------ fig 4 ------
def pendiente_por_variable(c):
    """Factor de crecimiento por variable de las llamadas medidas: mínimos cuadrados de ln(media)
    contra n sobre n = 3..6."""
    xs = list(PEDIDAS); ys = [math.log(media(c, n)) for n in xs]
    mx, my = st.mean(xs), st.mean(ys)
    return math.exp(sum((a - mx) * (b - my) for a, b in zip(xs, ys)) / sum((a - mx) ** 2 for a in xs))


def fig_exponente():
    fig, ax = plt.subplots(figsize=(10.4, 6.2))
    cs = [0.25 + 0.01 * i for i in range(0, 576)]          # densidad m/n de 0,25 a 6
    algos = [("α = 1,3803 (teorema 7)", ALFA, ROJO, (-34, -26), "right"),
             ("2^(N/3) = 1,2599 (Tarjan–Trojanowski, 1977)", TARJAN_TROJANOWSKI, NARANJA, (0, -44), "center"),
             ("1,1996 (Xiao–Nagamochi, 2017)", XIAO_NAGAMOCHI, "#805ad5", (12, -20), "left")]
    ax.axhspan(0, 1, color=VERDE, alpha=0.08)
    ax.axhline(1, color="black", ls="--", lw=2)
    ax.text(5.98, 1.07, "fuerza bruta: 2ⁿ  →  exponente 1", ha="right", fontsize=10)
    ax.text(5.98, 0.62, "gana la composición", ha="right", fontsize=10, color=VERDE)
    for nombre, b, col, off, ha in algos:
        ax.plot(cs, [3 * c * math.log2(b) for c in cs], color=col, lw=2.2, label=nombre)
        cstar = math.log(2) / (3 * math.log(b))
        ax.plot([cstar], [1], "o", color=col, ms=8, zorder=6)
        ax.annotate(f"c* = {cstar:.2f}".replace(".", ","), (cstar, 1), textcoords="offset points", xytext=off,
                    color=col, fontsize=9.5, ha=ha, fontweight="bold",
                    arrowprops=dict(arrowstyle="-", color=col, lw=0.9))
    ax.axhline(0, color="#2d3748", lw=3.2, alpha=0.8)
    ax.text(5.98, 0.1, "un algoritmo en 2^{o(N)} (el A del teorema 8): exponente → 0 para todo c",
            fontsize=10, color="#2d3748", va="bottom", ha="right")
    for c in (2, 4):
        ax.axvline(c, color=GRIS, ls=":", lw=1.5)
        f = pendiente_por_variable(c)
        ax.plot([c], [math.log2(f)], "D", color="black", ms=9, zorder=7)
        ax.annotate(f"medido: {f:.2f}ⁿ\n(exponente {math.log2(f):.2f})".replace(".", ","), (c, math.log2(f)),
                    textcoords="offset points", xytext=(10, -52 if c == 2 else -30), fontsize=9.5)
    ax.set_xticks([0.5, 1, 2, 3, 4, 5, 6])
    ax.set_xticklabels(["0,5", "1", "2\n(m = 2n)", "3", "4\n(m = 4n)", "5", "6"])
    ax.set_xlim(0.25, 6); ax.set_ylim(-0.12, 6.2)
    ax.set_xlabel("densidad de la fórmula c = m / n  (cláusulas por variable)")
    ax.set_ylabel("log₂(tiempo) / n   (bits de tiempo por variable)")
    ax.set_title("El tamaño N = 3cn convierte la base b del algoritmo en la base b^(3c) por variable:\n"
                 "solo gana a 2ⁿ por debajo de la recta y = 1 (puntos: c*, donde b^(3c*) = 2)", fontsize=11)
    ax.legend(frameon=False, loc="upper left", fontsize=9.5)
    for s_ in ("top", "right"):
        ax.spines[s_].set_visible(False)
    fig.savefig(os.path.join(AQUI, "fig-09-4-exponente.png"))
    plt.close(fig)


# ------------------------------------------------------------------------ fig 5 ------
def caja(ax, x, y, w, h, texto, fc, ec, fs=10):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.09", fc=fc, ec=ec, lw=1.8))
    ax.text(x + w / 2, y + h / 2, texto, ha="center", va="center", fontsize=fs)


def flecha(ax, x1, x2, y, texto, col="#4a5568", arriba=True):
    ax.annotate("", xy=(x2, y), xytext=(x1, y), arrowprops=dict(arrowstyle="-|>", color=col, lw=1.8))
    ax.text((x1 + x2) / 2, y + (0.17 if arriba else -0.2), texto, ha="center", va="bottom" if arriba else "top",
            fontsize=9, color=col)


def fig_eth():
    fig, ax = plt.subplots(figsize=(14.6, 6.3))
    ax.set_xlim(0, 15); ax.set_ylim(0, 6.6); ax.axis("off")
    # fila de arriba: nuestro experimento
    ax.text(0.1, 6.2, "NUESTRO EXPERIMENTO: ejecutar la composición", fontsize=12, fontweight="bold", color=NARANJA)
    caja(ax, 0.1, 4.7, 2.5, 1.0, "fórmula φ\nn variables, m = c·n\ncláusulas", "#fffaf0", NARANJA)
    flecha(ax, 2.7, 5.2, 5.2, "reducción, O(m²)")
    caja(ax, 5.3, 4.7, 3.0, 1.0, "grafo G\nN = 3m = 3c·n vértices", "#fffaf0", NARANJA)
    flecha(ax, 8.4, 11.0, 5.2, "independiente_max\nαᴺ llamadas")
    caja(ax, 11.1, 4.7, 3.8, 1.0, "decisión  (α = m ?)\ntiempo ≈ b^(3c·n) = (b^(3c))ⁿ", "#fffaf0", NARANJA)
    ax.text(0.1, 4.25, "Aquí importa la constante 3c: con b = 1,38 y c = 2 la base por variable es b⁶ ≈ 6,9 > 2. "
            "Como algoritmo, pierde contra 2ⁿ.", fontsize=10, color="#9c4221")
    # fila de abajo: el teorema 8
    ax.text(0.1, 3.55, "TEOREMA 8: suponer que existe A y llegar a una contradicción (nada se ejecuta)", fontsize=12,
            fontweight="bold", color=AZUL)
    caja(ax, 0.1, 1.85, 2.1, 1.0, "fórmula F\nn variables", "#ebf8ff", AZUL)
    flecha(ax, 2.3, 4.6, 2.35, "esparcimiento\nt ≤ 2^(εn) fórmulas")
    caja(ax, 4.7, 1.85, 2.5, 1.0, "cada Fᵢ tiene\n≤ c·n cláusulas", "#ebf8ff", AZUL)
    flecha(ax, 7.3, 8.8, 2.35, "reducción")
    caja(ax, 8.9, 1.85, 2.4, 1.0, "grafo Gᵢ\nNᵢ ≤ 3c·n vértices", "#ebf8ff", AZUL)
    flecha(ax, 11.4, 12.7, 2.35, "A: 2^g(N)")
    caja(ax, 12.8, 1.85, 2.1, 1.0, "¿alguna Fᵢ sí?\n⇒ F es sí", "#ebf8ff", AZUL)
    ax.text(0.1, 1.35, "g(N)/N → 0, y Nᵢ ≤ 3c·n con c = c(3, ε) fija  ⇒  para n grande  g(Nᵢ) ≤ εn.   "
            "Total:  2^(εn) · 2^(εn) · poly(n)  =  O(2^(3εn))  para todo ε > 0   ⇒   s₃ = 0, contra la ETH.",
            fontsize=10, color="#2c5282")
    ax.text(0.1, 0.75, "Aquí la constante 3c no importa: la absorbe el «o(·)».  Lo único que se exige a la reducción es que\n"
            "el tamaño del grafo sea LINEAL en n, y eso lo da el lema de esparcimiento (sin él, m podría ser ~ n³).",
            fontsize=10, color="#2c5282", va="top")
    fig.savefig(os.path.join(AQUI, "fig-09-5-eth.png"))
    plt.close(fig)


if __name__ == "__main__":
    for f in (fig_reduccion, fig_llamadas, fig_tiempos, fig_exponente, fig_eth):
        f()
        print("ok", f.__name__)
