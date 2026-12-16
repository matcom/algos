"""Genera las cuatro figuras de ejercicio-04.md.  Uso: python ejercicio_04_figuras.py

  ejercicio-04-fig-no-matroide.png   la instancia mínima de tres intervalos y sus conjuntos independientes
  ejercicio-04-fig-golosos.png       las dos reglas golosas fallando, cada una en su instancia, y el óptimo
  ejercicio-04-fig-dp.png            la traza de la DP: intervalos en orden de fin, p(j), opt(j) y la frontera
  ejercicio-04-fig-costo.png         operaciones medidas y variantes con error contra dos tipos de batería
"""
from __future__ import annotations

import random
from math import log2
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

import ejercicio_04 as E

AQUI = Path(__file__).resolve().parent
OSCURO, ALARMA, CALIDO, VERDE, GRIS = "#1f3a5f", "#c0392b", "#e08e0b", "#2e8b57", "#8a8f98"
CLARO = {OSCURO: "#dbe3ee", ALARMA: "#f5d9d5", VERDE: "#d5ebdf", GRIS: "#e8eaed", CALIDO: "#fbe8c8"}

plt.rcParams.update({
    "font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False,
    "axes.titleweight": "bold", "figure.dpi": 160, "savefig.dpi": 160,
})


def barra(ax, s, f, y, color, etiqueta=None, alto=0.56, relleno=None, borde=None, texto=None, lw=1.8):
    ax.add_patch(Rectangle((s, y - alto / 2), f - s, alto, facecolor=relleno or CLARO[color],
                           edgecolor=borde or color, lw=lw, zorder=2))
    if etiqueta:
        ax.text((s + f) / 2, y, etiqueta, ha="center", va="center", fontsize=9.5,
                color=texto or color, fontweight="bold", zorder=3)


# --------------------------------------------------------------------------- #
def figura_no_matroide():
    nombres = ["x", "y", "z"]
    ints = E.instancia_puente()
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(12.6, 4.2), gridspec_kw={"width_ratios": [1.15, 1]})
    colores = [CALIDO, OSCURO, OSCURO]
    for k, (s, f, _) in enumerate(ints):
        barra(ax, s, f, -k, colores[k], f"{nombres[k]} = [{s}, {f})")
    ax.axvspan(2, 4, color=ALARMA, alpha=0.13, lw=0)
    ax.axvspan(5, 8, color=ALARMA, alpha=0.13, lw=0)
    ax.text(3, -2.75, "x se solapa\ncon y", ha="center", fontsize=9, color=ALARMA)
    ax.text(6.5, -2.75, "x se solapa\ncon z", ha="center", fontsize=9, color=ALARMA)
    ax.text(6.6, -1.0, "$y$ y $z$ son disjuntos:\nhay un hueco en [4, 5)", ha="center", va="center", fontsize=9, color="#444")
    ax.set_xlim(-0.3, 10.5)
    ax.set_ylim(-3.4, 0.8)
    ax.set_xticks(range(0, 11))
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_title("Tres intervalos: $x$ tiende un puente sobre el hueco de $y$ y $z$", loc="left", fontsize=10.5)

    pos = {"∅": (0.5, 0), "{x}": (-0.3, 1), "{y}": (0.5, 1), "{z}": (1.3, 1), "{y, z}": (1.3, 2)}
    aristas = [("∅", "{x}"), ("∅", "{y}"), ("∅", "{z}"), ("{y}", "{y, z}"), ("{z}", "{y, z}")]
    for a, b in aristas:
        bx.plot([pos[a][0], pos[b][0]], [pos[a][1], pos[b][1]], color=GRIS, lw=1.6, zorder=1)
    for nombre, (px, py) in pos.items():
        color = ALARMA if nombre == "{x}" else VERDE if nombre == "{y, z}" else OSCURO
        bx.text(px, py, nombre, ha="center", va="center", fontsize=11.5, fontweight="bold", color=color, zorder=3,
                bbox=dict(boxstyle="round,pad=0.35", fc=CLARO[color], ec=color, lw=1.6))
    bx.annotate("", xy=(0.92, 1.93), xytext=(-0.12, 1.2), arrowprops=dict(arrowstyle="->", color=ALARMA, lw=1.4, ls="--"))
    bx.text(-0.95, 2.62, "(I3) falla: $A = \\{x\\}$ no se agranda\ncon ningún elemento de $B = \\{y, z\\}$",
            fontsize=9.4, color=ALARMA, ha="left", va="center")
    bx.text(-0.3, 0.48, "base de tamaño 1", fontsize=8.8, color=ALARMA, ha="center")
    bx.text(1.3, 2.43, "base de tamaño 2", fontsize=8.8, color=VERDE, ha="center")
    bx.set_xlim(-1.0, 2.1)
    bx.set_ylim(-0.4, 3.0)
    bx.axis("off")
    bx.set_title("Los conjuntos independientes", loc="left", fontsize=10.5)
    fig.tight_layout()
    fig.savefig(AQUI / "ejercicio-04-fig-no-matroide.png", bbox_inches="tight")
    plt.close(fig)


# --------------------------------------------------------------------------- #
def celda(ax, ints, nombres, elegidos, color, titulo, T):
    for k, (s, f, w) in enumerate(ints):
        activo = k in elegidos
        barra(ax, s, f, -k, color if activo else GRIS, f"{nombres[k]}  (peso {w})",
              relleno=CLARO[color] if activo else "#f4f5f7", lw=2.2 if activo else 1.2,
              texto=color if activo else "#666")
    ax.set_xlim(-0.3, T + 0.3)
    ax.set_ylim(-len(ints) + 0.4, 0.6)
    ax.set_xticks(range(0, T + 1, 2))
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_title(titulo, loc="left", fontsize=10)


def figura_golosos():
    A = E.con_pesos(E.instancia_puente(), [3, 2, 2])
    B = [(0, 4, 1), (2, 6, 5)]
    na, nb = ["x", "y", "z"], ["x", "y"]
    fig, ejes = plt.subplots(3, 2, figsize=(12.4, 7.0), gridspec_kw={"height_ratios": [3, 3, 3]})
    filas = [("goloso por peso", E.goloso_por_peso, ALARMA), ("termina primero", E.goloso_termina_primero, ALARMA),
             ("óptimo (DP)", lambda ints: E.dp(ints)[1], VERDE)]
    for col, (ints, nombres, T, rotulo) in enumerate([(A, na, 10, "Instancia A (pesos del Teorema 2)"),
                                                      (B, nb, 6, "Instancia B")]):
        optimo = E.optimo_fuerza_bruta(ints)[0]
        for fila, (nombre, regla, color) in enumerate(filas):
            S = regla(ints)
            v = E.peso_total(ints, S)
            ok = v == optimo
            c = VERDE if ok else ALARMA
            titulo = f"{rotulo}: {nombre} → peso {v}" + ("" if ok else f"  (óptimo {optimo})")
            celda(ejes[fila][col], ints, nombres, set(S), c, titulo, T)
    fig.tight_layout()
    fig.savefig(AQUI / "ejercicio-04-fig-golosos.png", bbox_inches="tight")
    plt.close(fig)


# --------------------------------------------------------------------------- #
def figura_dp():
    ej = E.EJEMPLO_DP
    orden, p, opt = E.tabla_dp(ej)
    elegidos = set(E.reconstruir(orden, p, opt))
    n = len(ej)
    fig, ax = plt.subplots(figsize=(11.6, 5.6))
    j_ref = n                                                     # la frontera se ilustra con la última decisión
    s_ref = ej[orden[j_ref - 1]][0]
    ax.add_patch(Rectangle((-0.3, -p[j_ref] - 0.5 + 1), 11.0, p[j_ref], facecolor=CLARO[VERDE], alpha=0.55, lw=0, zorder=0))
    ax.axvline(s_ref, color=VERDE, lw=1.6, ls="--", zorder=1)
    ax.text(s_ref + 0.08, 0.72, f"$s_{{{j_ref}}} = {s_ref}$", color=VERDE, fontsize=9.6, va="bottom")
    for j in range(1, n + 1):
        s, f, w = ej[orden[j - 1]]
        y = -j + 1
        activo = (orden[j - 1] in elegidos)
        color = VERDE if activo else GRIS
        etiqueta = f"{j}  ({w})"
        barra(ax, s, f, y, color, etiqueta, relleno=CLARO[color] if activo else "#f4f5f7",
              texto=VERDE if activo else "#555", lw=2.2 if activo else 1.2)
        ax.text(11.0, y, f"{p[j]}", ha="center", va="center", fontsize=10.5, color=OSCURO)
        ax.text(12.4, y, f"{opt[j]}", ha="center", va="center", fontsize=10.5, color=ALARMA if opt[j] > opt[j - 1] else "#555",
                fontweight="bold" if opt[j] > opt[j - 1] else None)
    ax.text(11.0, 1.05, "$p(j)$", ha="center", fontsize=10.5, color=OSCURO, fontweight="bold")
    ax.text(12.4, 1.05, "$\\mathrm{opt}(j)$", ha="center", fontsize=10.5, color="#333", fontweight="bold")
    ax.annotate(f"los {p[j_ref]} intervalos que terminan\nantes de $s_{{{j_ref}}}$: son los únicos\nque caben con el $j = {j_ref}$",
                xy=(0.6, -3.7), xytext=(0.1, -6.6), fontsize=9.2, color=VERDE, va="center",
                arrowprops=dict(arrowstyle="->", color=VERDE, lw=1.2))
    ax.set_xlim(-0.3, 13.2)
    ax.set_ylim(-n + 0.2 - 0.1, 1.5)
    ax.set_xticks(range(0, 11))
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("tiempo   (intervalos ordenados por fin, etiquetados «$j$ (peso)»; en verde, la solución que reconstruye la DP, peso 13)")
    ax.set_title("La DP sobre los intervalos del texto: $\\mathrm{opt}(j) = \\max(\\mathrm{opt}(j-1),\\ w_j + \\mathrm{opt}(p(j)))$",
                 loc="left", fontsize=10.5)
    fig.tight_layout()
    fig.savefig(AQUI / "ejercicio-04-fig-dp.png", bbox_inches="tight")
    plt.close(fig)


# --------------------------------------------------------------------------- #
def figura_costo():
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(12.6, 4.6), gridspec_kw={"width_ratios": [1.15, 1]})
    rng = random.Random(4)
    ks = list(range(8, 18))
    comp, prob, pas, tot = [], [], [], []
    for k in ks:
        n = 1 << k
        _, c = E.dp_contado(E.instancia_extremos_distintos(n, rng))
        nl = n * log2(n)
        comp.append(c["comparaciones"] / nl)
        prob.append(c["sondeos"] / nl)
        pas.append(c["pasos"] / nl)
        tot.append((c["comparaciones"] + c["sondeos"] + c["pasos"]) / nl)
    ns = [1 << k for k in ks]
    ax.plot(ns, tot, "o-", color=OSCURO, lw=2, ms=5, label="total")
    ax.plot(ns, comp, "s--", color=CALIDO, ms=4.5, label="comparaciones del ordenamiento")
    ax.plot(ns, prob, "^--", color=ALARMA, ms=4.5, label="sondeos de las búsquedas binarias")
    ax.plot(ns, pas, "d--", color=VERDE, ms=4.5, label="pasos de la tabla ($= n$)")
    ax.set_xscale("log", base=2)
    ax.set_ylim(0, 2.4)
    ax.set_xlabel("$n$ intervalos")
    ax.set_ylabel("operaciones / $(n \\log_2 n)$")
    ax.set_title("Operaciones medidas: ≈ 2 · $n \\log_2 n$ en todos los tamaños", loc="left", fontsize=10.5)
    ax.grid(color="#e3e5e8", lw=0.8)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.17), fontsize=8.8, frameon=False, ncol=2)

    res = E.baterias_de_error()
    nombres = {"borde": "borde:\ntocarse = solapar", "inicio": "ordena por\ninicio", "sin_descartar": "sin el max\ncon opt(j-1)"}
    xs = list(range(len(nombres)))
    ancho = 0.38
    d = [res["extremos distintos"][v] for v in nombres]
    g = [res["rejilla 0..8"][v] for v in nombres]
    bx.bar([x - ancho / 2 for x in xs], d, ancho, color=OSCURO, label="extremos todos distintos", zorder=3)
    bx.bar([x + ancho / 2 for x in xs], g, ancho, color=CALIDO, label="rejilla 0..8 (hay empates y bordes)", zorder=3)
    for x, a, b in zip(xs, d, g):
        bx.text(x - ancho / 2, a + 3, str(a), ha="center", fontsize=9.2)
        bx.text(x + ancho / 2, b + 3, str(b), ha="center", fontsize=9.2)
    bx.set_xticks(xs)
    bx.set_xticklabels(list(nombres.values()), fontsize=9.2)
    bx.set_ylim(0, 190)
    bx.set_ylabel("instancias detectadas, de 300")
    bx.set_title("Qué baterías atrapan cada variante con error", loc="left", fontsize=10.5)
    bx.grid(axis="y", color="#e3e5e8", lw=0.8, zorder=0)
    bx.legend(loc="upper left", fontsize=8.8, frameon=False)
    fig.tight_layout()
    fig.savefig(AQUI / "ejercicio-04-fig-costo.png", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    figura_no_matroide()
    figura_golosos()
    figura_dp()
    figura_costo()
    print("figuras escritas en", AQUI)
