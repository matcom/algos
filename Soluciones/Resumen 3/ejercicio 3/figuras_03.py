"""
Genera las figuras del ejercicio 3 (PNG, en esta misma carpeta):  python3 figuras_03.py
Todo número sale de las funciones de ejercicio_03.py; nada está escrito a mano.
"""
import itertools
import os
import random
from collections import Counter
from fractions import Fraction

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle

from ejercicio_03 import (alfa, bipartito_completo, bipartito_mas_aislado, emparejamiento_maximo,
                          grafo_al_azar, independiente_por_cubrimiento, mezcla, p3_disjuntos, perfecto,
                          tau, todos_los_grafos)

AQUI = os.path.dirname(os.path.abspath(__file__))
AZUL, VERDE, NARANJA, GRIS, ROJO = "#3b82c4", "#2f855a", "#e8892b", "#b8bec9", "#c53030"
plt.rcParams.update({"font.size": 11, "figure.dpi": 150, "savefig.bbox": "tight", "savefig.facecolor": "white"})


def dibujar(ax, pos, E, C, S, opt=(), etiquetas=None, resaltar=None, r=0.17):
    """C: azul (cubrimiento). S: verde (la salida). opt: anillo naranja (un independiente máximo)."""
    for i, (u, v) in enumerate(E):
        (x1, y1), (x2, y2) = pos[u], pos[v]
        ax.plot([x1, x2], [y1, y2], color=GRIS if not (resaltar and (u, v) in resaltar) else AZUL,
                lw=1.8 if not (resaltar and (u, v) in resaltar) else 4, zorder=1, solid_capstyle="round")
        if etiquetas and (u, v) in etiquetas:
            ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 0.17, etiquetas[(u, v)], ha="center", va="bottom",
                    fontsize=9.5, color="#4a5568")
    for v, (x, y) in pos.items():
        if v in opt:
            ax.add_patch(Circle((x, y), r + 0.085, fc="none", ec=NARANJA, lw=2.4, ls=(0, (3, 2)), zorder=3))
        col = AZUL if v in C else (VERDE if v in S else "white")
        ax.add_patch(Circle((x, y), r, fc=col, ec="#1a202c", lw=1.5, zorder=4))
        ax.text(x, y, str(v), ha="center", va="center", color="white" if col != "white" else "#1a202c",
                fontsize=10, fontweight="bold", zorder=5)
    ax.set_aspect("equal"); ax.axis("off")


def leyenda(fig, y=-0.02):
    from matplotlib.lines import Line2D
    h = [Line2D([], [], marker="o", ls="", mfc=AZUL, mec="#1a202c", ms=11, label="C: cubrimiento del algoritmo"),
         Line2D([], [], marker="o", ls="", mfc=VERDE, mec="#1a202c", ms=11, label="S = V − C: lo que devuelve"),
         Line2D([], [], marker="o", ls="", mfc="none", mec=NARANJA, mew=2.2, ms=15, label="un independiente máximo")]
    fig.legend(handles=h, loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, y))


# ------------------------------------------------------------------ figura 1 ---------
def fig_familias():
    fig, axs = plt.subplots(1, 3, figsize=(13.5, 4.2))
    # A: n/2 aristas disjuntas
    n, E = perfecto(6)
    S, C, M = independiente_por_cubrimiento(n, E)
    pos = {2 * i: (0, 2 - i) for i in range(3)} | {2 * i + 1: (1.3, 2 - i) for i in range(3)}
    dibujar(axs[0], pos, E, C, S, opt={0, 2, 4}, resaltar=set(E))
    axs[0].set_title(f"n/2 aristas disjuntas (n = {n})\nC = V,  S = ∅,  α = {alfa(n, E)}", fontsize=11)
    # B: K_{3,3}
    n, E = bipartito_completo(3)
    S, C, M = independiente_por_cubrimiento(n, E)
    pos = {i: (0, 2 - i) for i in range(3)} | {3 + i: (1.9, 2 - i) for i in range(3)}
    dibujar(axs[1], pos, E, C, S, opt={0, 1, 2})
    axs[1].set_title(f"K₃,₃: con CUALQUIER orden sale\nC = V,  S = ∅,  α = {alfa(n, E)}", fontsize=11)
    # C: K_{3,3} + aislado
    n, E = bipartito_mas_aislado(3)
    S, C, M = independiente_por_cubrimiento(n, E)
    pos = {i: (0, 2 - i) for i in range(3)} | {3 + i: (1.9, 2 - i) for i in range(3)} | {6: (0.95, -0.9)}
    dibujar(axs[2], pos, E, C, S, opt={0, 1, 2, 6})
    axs[2].set_title(f"K₃,₃ + un vértice aislado\nS = {{6}},  α = {alfa(n, E)}:  razón {Fraction(len(S), alfa(n, E))}", fontsize=11)
    for ax, c in zip(axs, (0.65, 0.95, 0.95)):
        ax.set_xlim(c - 1.3, c + 1.3); ax.set_ylim(-1.4, 2.5)
    leyenda(fig)
    fig.suptitle("(b) Con un cubrimiento de emparejamiento perfecto, V − C queda vacío", y=1.1, fontsize=12)
    fig.savefig(os.path.join(AQUI, "fig-e3-1-familias.png"))
    plt.close(fig)


# ------------------------------------------------------------------ figura 2 ---------
def fig_p3():
    t = 3
    n, E = p3_disjuntos(t)
    # copia 1: orden (a,b),(b,c);  copia 2: (b,c),(a,b);  copia 3: (a,b),(b,c)
    orden = []
    for i in range(t):
        a_b, b_c = (3 * i, 3 * i + 1), (3 * i + 1, 3 * i + 2)
        orden += [b_c, a_b] if i == 1 else [a_b, b_c]
    S, C, M = independiente_por_cubrimiento(n, orden)
    pos = {3 * i + j: (2.6 * i + 0.9 * j, 0) for i in range(t) for j in range(3)}
    etiquetas = {e: str(1 + (orden.index(e) % 2)) + "º" for e in orden}
    opt = {3 * i + j for i in range(t) for j in (0, 2)}
    fig, ax = plt.subplots(figsize=(11.5, 2.9))
    dibujar(ax, pos, orden, C, S, opt=opt, etiquetas=etiquetas, resaltar=set(M))
    ax.set_xlim(-0.5, 2.6 * (t - 1) + 2.3); ax.set_ylim(-0.6, 0.9)
    ax.set_title(f"(c) t = {t} copias de P₃: τ = {tau(n, E)} = n/3.   La primera arista examinada de cada copia mete el centro y una hoja;\n"
                 f"queda una hoja por copia:  |S| = {len(S)},  α = {alfa(n, E)}  →  razón exactamente {Fraction(len(S), alfa(n, E))}  (con cualquier orden)",
                 fontsize=10.5)
    leyenda(fig, y=-0.04)
    fig.savefig(os.path.join(AQUI, "fig-e3-2-p3.png"))
    plt.close(fig)


# ------------------------------------------------------------------ figura 3 ---------
def fig_curva():
    puntos = Counter()
    rng = random.Random(3)
    muestras = []
    for n in range(2, 6):                                   # exhaustivo n <= 5
        muestras += [(n, E) for E in todos_los_grafos(n)]
    for _ in range(3000):                                   # al azar 6..10
        n = rng.randint(6, 10)
        muestras.append((n, grafo_al_azar(n, rng.choice([0.15, 0.25, 0.4]), rng)))
    for n, E in muestras:
        if not E:
            continue
        t, a = tau(n, E), alfa(n, E)
        peor = Fraction(n - 2 * emparejamiento_maximo(n, E), a)        # el peor orden
        assert peor >= Fraction(n - 2 * t, n - t)                       # la curva es cota
        puntos[(round(t / n, 4), float(peor))] += 1
    xs = [i / 1000 for i in range(0, 501)]
    fig, ax = plt.subplots(figsize=(9.2, 5.2))
    ax.axvspan(0, 1 / 3, color="#e6fffa", zorder=0)
    ax.plot(xs, [(1 - 2 * x) / (1 - x) for x in xs], color=ROJO, lw=2.4, zorder=3,
            label="cota demostrada:  |S|/α ≥ (1 − 2c)/(1 − c),  c = τ/n")
    claves, cnt = zip(*puntos.items())
    px, py = [k[0] for k in claves], [k[1] for k in claves]
    ax.scatter(px, py, s=[18 + 3 * min(c, 60) for c in cnt], c=GRIS, edgecolor="#4a5568", lw=0.6, zorder=2,
               label="peor orden en cada grafo (n ≤ 5 exhaustivo; n = 6..10 al azar)")
    fam = {}
    for a_, b_, i_ in itertools.product(range(5), repeat=3):
        nn = 3 * a_ + 2 * b_ + i_
        if nn > 0:
            t_, al_ = a_ + b_, 2 * a_ + b_ + i_
            fam[(Fraction(t_, nn), Fraction(nn - 2 * t_, al_))] = 1
    ax.scatter([float(k[0]) for k in fam], [float(k[1]) for k in fam], s=34, c=NARANJA, zorder=4,
               label="uniones de P₃, K₂ y aislados: la cota se alcanza")
    ax.plot([0.5], [0], "s", color=ROJO, ms=9, zorder=5)
    ax.annotate("K$_{m,m}$ y n/2 aristas disjuntas:\nτ = n/2,  |S| = 0", (0.5, 0), xytext=(0.255, 0.05),
                arrowprops=dict(arrowstyle="->"), fontsize=9.5)
    ax.plot([1 / 3], [0.5], "o", color=ROJO, ms=9, zorder=5)
    ax.annotate("τ = n/3: razón 1/2\n(P₃ disjuntos)", (1 / 3, 0.5), xytext=(0.12, 0.3),
                arrowprops=dict(arrowstyle="->"), fontsize=9.5)
    ax.axvline(1 / 3, color=ROJO, ls="--", lw=1)
    ax.text(0.015, 0.03, "zona del apartado (c):\nτ ≤ n/3 ⇒ razón ≥ 1/2", fontsize=9.5, color="#276749")
    ax.set_xlim(-0.01, 0.52); ax.set_ylim(-0.04, 1.06)
    ax.set_xlabel("c = τ/n  (tamaño relativo del cubrimiento mínimo)")
    ax.set_ylabel("|S| / α  (razón del independiente)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), fontsize=9, frameon=False)
    ax.set_title("Lo que garantiza V − C según qué tan grande sea el cubrimiento mínimo")
    ax.grid(alpha=0.3)
    fig.savefig(os.path.join(AQUI, "fig-e3-3-curva.png"))
    plt.close(fig)


# ------------------------------------------------------------------ figura 4 ---------
def fig_reduccion():
    casos = [("K₃,₃ (cualquier orden)", bipartito_completo(3)),
             ("3 copias de P₃", p3_disjuntos(3)),
             ("2 copias de P₃ + 2 aislados", mezcla(2, 0, 2))]
    fig, axs = plt.subplots(1, 3, figsize=(15.5, 3.3))
    for ax, (nombre, (n, E)) in zip(axs, casos):
        S, C, M = independiente_por_cubrimiento(n, E)
        a = alfa(n, E)
        t = n - a
        filas = [("óptimo", t, a), ("algoritmo", len(C), len(S))]
        for fila, (lab, izq, der) in enumerate(filas):
            y = 1 - fila * 1.25
            ax.add_patch(Rectangle((0, y), izq, 0.8, fc=AZUL, ec="#1a202c"))
            ax.add_patch(Rectangle((izq, y), der, 0.8, fc=VERDE, ec="#1a202c"))
            ax.text(-0.2, y + 0.4, lab, ha="right", va="center", fontsize=10)
            ax.text(izq / 2, y + 0.4, f"{'τ' if fila == 0 else '|C|'} = {izq}", ha="center", va="center", color="white", fontsize=10)
            if der:
                ax.text(izq + der / 2, y + 0.4, f"{'α' if fila == 0 else '|S|'} = {der}", ha="center", va="center", color="white", fontsize=10)
            else:
                ax.text(izq + 0.1, y + 0.4, "|S| = 0", ha="left", va="center", color=VERDE, fontsize=10)
        g = len(C) - t
        if g:
            ax.add_patch(Rectangle((t, -0.35), g, 2.15, fc=NARANJA, alpha=0.28, ec=NARANJA, lw=1.5, ls="--", zorder=0))
            ax.text(t + g / 2, 1.95, f"g = {g}", ha="center", va="bottom", color=NARANJA, fontsize=10, fontweight="bold")
        ax.text(n / 2, -0.5, f"g = |C| − τ = {g}  =  α − |S| = {a - len(S)}\n"
                              f"|C|/τ = {Fraction(len(C), t)}   pero   |S|/α = {Fraction(len(S), a)}",
                ha="center", va="top", fontsize=9.5)
        ax.set_xlim(-n * 0.3, n + 0.9); ax.set_ylim(-1.7, 2.4)
        ax.set_title(f"{nombre}   (n = {n})", fontsize=10.5)
        ax.axis("off")
    fig.subplots_adjust(wspace=0.12)
    fig.suptitle("(d) La reducción V ↔ V − C conserva el óptimo (τ + α = n) y el error absoluto, pero no la razón", y=1.03, fontsize=12)
    fig.savefig(os.path.join(AQUI, "fig-e3-4-reduccion.png"))
    plt.close(fig)


if __name__ == "__main__":
    for f in (fig_familias, fig_p3, fig_curva, fig_reduccion):
        f()
        print("ok", f.__name__)
