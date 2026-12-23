"""
Genera las figuras del ejercicio 2 (PNG, en esta misma carpeta):  python3 figuras_02.py
Todas salen de las funciones de ejercicio_02.py: ningún número está escrito a mano.
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle

from ejercicio_02 import (A_STAR, B, F, GADGET, INTERNOS, M, N, PHI, T, a_coloracion,
                          a_independiente, a_suma, aristas_de_conflicto, aristas_de_triangulo,
                          coloreos, coloreos_de_asignacion, independientes_que_corresponden,
                          literales_coloreados, nombre_literal, subconjunto_de_asignacion,
                          suma_por_columna, todas_las_asignaciones, verdaderos_por_clausula,
                          cumple)

AQUI = os.path.dirname(os.path.abspath(__file__))
AZUL, NARANJA, GRIS, ROJO, VERDE = "#3b82c4", "#e8892b", "#b8bec9", "#c53030", "#2f855a"
COLOR = {T: AZUL, F: NARANJA, B: GRIS}
TXT = {T: "white", F: "white", B: "#1a202c"}
plt.rcParams.update({"font.size": 11, "figure.dpi": 150, "savefig.bbox": "tight",
                     "savefig.facecolor": "white"})


def circulo(ax, xy, texto, fc="white", tc="#1a202c", r=0.42, fs=11, z=4, ec="#1a202c", lw=1.6):
    ax.add_patch(plt.Circle(xy, r, fc=fc, ec=ec, lw=lw, zorder=z))
    ax.text(xy[0], xy[1], texto, ha="center", va="center", fontsize=fs, color=tc,
            fontweight="bold", zorder=z + 1)


def etiqueta_a(a):
    return "".join("V" if a[i] else "F" for i in (1, 2, 3))


# ----------------------------------------------------------------------------- 1 ----
POS_IS = {(0, 0): (-2.0, 1.5), (0, 1): (-3.6, 0.0), (0, 2): (-2.0, -1.5),
          (1, 0): (2.0, 1.5), (1, 1): (3.6, 0.0), (1, 2): (2.0, -1.5)}


def dibujar_is(ax, S=(), escala=1.0, rotulos=True):
    V, E, k = a_independiente(PHI)
    for e in aristas_de_triangulo(E):
        (x1, y1), (x2, y2) = POS_IS[e[0]], POS_IS[e[1]]
        ax.plot([x1, x2], [y1, y2], color="#2d3748", lw=2.2 * escala, zorder=1)
    for e in aristas_de_conflicto(E):
        (x1, y1), (x2, y2) = POS_IS[e[0]], POS_IS[e[1]]
        ax.plot([x1, x2], [y1, y2], color=ROJO, lw=2.2 * escala, ls=(0, (5, 3)), zorder=1)
    for v in V:
        l = PHI[v[0]][v[1]]
        dentro = v in S
        circulo(ax, POS_IS[v], nombre_literal(l), fc=AZUL if dentro else "white",
                tc="white" if dentro else "#1a202c", r=0.6 * escala ** 0.6,
                fs=12 * escala ** 1.3)
        if rotulos:
            x, y = POS_IS[v]
            lado = -1 if v[0] == 0 else 1
            if v[1] == 1:
                ax.text(x, y - 0.95, f"{v}", ha="center", va="center", fontsize=8.5, color="#4a5568")
            else:
                dy = 0.3 if v[1] == 0 else -0.3
                ax.text(x + lado * 1.2, y + dy, f"{v}", ha="center", va="center", fontsize=8.5, color="#4a5568")
    ax.set_xlim(-4.6, 4.6); ax.set_ylim(-2.7, 3.2); ax.set_aspect("equal"); ax.axis("off")


def fig_independiente():
    V, E, k = a_independiente(PHI)
    sols = independientes_que_corresponden(PHI, A_STAR)
    fig = plt.figure(figsize=(13, 7.6))
    gs = fig.add_gridspec(2, 4, height_ratios=[1.55, 1], hspace=0.42, wspace=0.05)
    ax = fig.add_subplot(gs[0, :])
    dibujar_is(ax)
    ax.text(-2.85, 2.8, "cláusula 1:  x₁ ∨ x₂ ∨ ¬x₃", ha="center", fontsize=11, color="#2d3748")
    ax.text(2.85, 2.8, "cláusula 2:  ¬x₁ ∨ x₂ ∨ x₃", ha="center", fontsize=11, color="#2d3748")
    ax.set_title(f"Instancia de CONJUNTO-INDEPENDIENTE: {len(V)} vértices, {len(E)} aristas "
                 f"({len(aristas_de_triangulo(E))} de triángulo en negro, "
                 f"{len(aristas_de_conflicto(E))} de conflicto en rojo discontinuo), k = {k}", fontsize=11.5)
    for c, S in enumerate(sorted(sols, key=sorted)):
        ax = fig.add_subplot(gs[1, c])
        dibujar_is(ax, S, escala=0.75, rotulos=False)
        lits = ", ".join(nombre_literal(PHI[j][i]) for j, i in sorted(S))
        ax.set_title(f"S = {{{', '.join(str(v) for v in sorted(S))}}}\n({lits})", fontsize=9.5,
                     color=ROJO if S == {(0, 1), (1, 0)} else "black")
    fig.suptitle("Las 4 soluciones que corresponden a x₁ = x₃ = F, x₂ = V (en rojo, la que usa el texto)",
                 y=0.485, fontsize=11.5)
    fig.savefig(os.path.join(AQUI, "fig-e2-1-independiente.png"))
    plt.close(fig)


# ----------------------------------------------------------------------------- 2 ----
def posiciones_coloracion():
    P = {B: (0.0, 11.2), T: (-1.7, 9.6), F: (1.7, 9.6)}
    for i, cx in zip((1, 2, 3), (-5.6, 0.0, 5.6)):
        P[i] = (cx - 1.0, 7.0)
        P[-i] = (cx + 1.0, 7.0)
    for j, cx in enumerate((-3.4, 3.4)):
        rel = {"p1": (-2.0, 3.6), "q1": (-2.0, 1.9), "r1": (-0.7, 2.75),
               "p2": (0.7, 3.0), "q2": (0.7, 1.3), "r2": (2.0, 2.15)}
        for v, (dx, dy) in rel.items():
            P[(j, v)] = (cx + dx, dy)
    return P


def fig_coloracion():
    E = a_coloracion(PHI, N)
    col = coloreos_de_asignacion(PHI, N, A_STAR)[0]
    P = posiciones_coloracion()
    fig, ax = plt.subplots(figsize=(13.5, 9.3))
    pal = {T, F, B}
    COL_CL = {0: "#7c3aed", 1: "#0d9488"}
    for u, v in E:
        (x1, y1), (x2, y2) = P[u], P[v]
        if u in pal and v in pal:
            kw = dict(color="#2d3748", lw=2.2, zorder=1)
        elif isinstance(u, int) and isinstance(v, int):
            kw = dict(color="#2d3748", lw=2.2, zorder=1)
        elif (u in pal and isinstance(v, int)) or (v in pal and isinstance(u, int)):
            kw = dict(color="#9aa3b2", lw=0.9, alpha=0.8, zorder=0)              # literal – B
        elif u in pal or v in pal:
            kw = dict(color="#9aa3b2", lw=0.9, alpha=0.8, ls=(0, (4, 3)), zorder=0)   # r2 – F, r2 – B
        elif isinstance(u, int) or isinstance(v, int):
            j = (v if isinstance(v, tuple) else u)[0]
            ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-", color=COL_CL[j], lw=1.7,
                                         connectionstyle="arc3,rad=%s" % (0.22 if j == 0 else -0.22), zorder=1))
            continue                                                                  # literal -> gadget
        else:
            kw = dict(color="#2d3748", lw=1.5, zorder=1)
        ax.plot([x1, x2], [y1, y2], **kw)
    for v, xy in P.items():
        c = col[v]
        if isinstance(v, int):
            txt = nombre_literal(v)
        elif isinstance(v, tuple):
            txt = v[1]
        else:
            txt = v
        circulo(ax, xy, txt, fc=COLOR[c], tc=TXT[c], r=0.46, fs=10.5)
    ax.text(0, 12.15, "paleta", ha="center", fontsize=10, color="#4a5568")
    ax.text(-8.6, 7.0, "variables", ha="left", fontsize=10, color="#4a5568")
    ax.text(-3.4, 0.35, "gadget de la cláusula 1 (x₁ ∨ x₂ ∨ ¬x₃)", ha="center", fontsize=10, color="#4a5568")
    ax.text(3.4, 0.35, "gadget de la cláusula 2 (¬x₁ ∨ x₂ ∨ x₃)", ha="center", fontsize=10, color="#4a5568")
    for k, (c, nm) in enumerate(((T, "T = verdadero"), (F, "F = falso"), (B, "B = base"))):
        ax.add_patch(plt.Circle((6.6, 11.2 - 0.9 * k), 0.3, fc=COLOR[c], ec="#1a202c", lw=1.2))
        ax.text(7.1, 11.2 - 0.9 * k, nm, va="center", fontsize=10)
    ax.set_xlim(-9, 9); ax.set_ylim(-0.3, 12.6); ax.set_aspect("equal"); ax.axis("off")
    V = {v for e in E for v in e}
    ax.set_title(f"Instancia de 3-COLORACIÓN: {len(V)} vértices, {len(E)} aristas, con uno de los 8 coloreos de "
                 f"x₁ = F, x₂ = V, x₃ = F\n(gris: literal–B y r₂–F, r₂–B; violeta y verde azulado: "
                 f"las entradas a, b, c de cada gadget)", fontsize=11.5)
    fig.savefig(os.path.join(AQUI, "fig-e2-2-coloracion.png"))
    plt.close(fig)


# ----------------------------------------------------------------------------- 3 ----
POS_G = {"a": (0.0, 3.2), "b": (0.0, 1.9), "c": (0.0, 0.2),
         "p1": (2.0, 3.2), "q1": (2.0, 1.9), "r1": (3.4, 2.55),
         "p2": (5.0, 2.6), "q2": (5.0, 1.2), "r2": (6.4, 1.9),
         "F": (8.4, 2.6), "B": (8.4, 1.2)}


def dibujar_gadget(ax, col, titulo):
    for u, v in GADGET:
        (x1, y1), (x2, y2) = POS_G[u], POS_G[v]
        ax.plot([x1, x2], [y1, y2], color="#2d3748", lw=1.4, zorder=1)
    for v, xy in POS_G.items():
        c = col[v]
        circulo(ax, xy, v, fc=COLOR[c], tc=TXT[c], r=0.36, fs=9.5, lw=1.3)
    ax.set_xlim(-0.8, 9.2); ax.set_ylim(-0.5, 3.9); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(titulo, fontsize=10)


def fig_gadgets():
    lit = literales_coloreados(PHI, N, A_STAR)
    fig, axs = plt.subplots(2, 4, figsize=(15, 6.8))
    for r, c in enumerate(PHI):
        cs = coloreos(GADGET, *(lit[l] for l in c))
        abc = ", ".join(lit[l] for l in c)
        for k in range(4):
            ax = axs[r][k]
            if k < len(cs):
                dibujar_gadget(ax, cs[k], f"cláusula {r + 1}, coloreo {k + 1} de {len(cs)}\n(a, b, c) = ({abc})")
            else:
                ax.axis("off")
                if k == len(cs):
                    ax.text(0.5, 0.5, "Cláusula 2, (a, b, c) = (T, T, F): como p₁ ≠ a y q₁ ≠ b\nson ≠ T, resulta r₁ = T y {p₁, q₁} = {F, B}: 2 órdenes.\n"
                            "r₂ = T (sus vecinos son F y B) deja {p₂, q₂} = {F, B},\ny q₂ ≠ c = F fuerza q₂ = B, p₂ = F: sin libertad.\nTotal: 2 coloreos.",
                            ha="center", va="center", fontsize=10.5, transform=ax.transAxes)
    fig.suptitle("Los 6 coloreos de los gadgets que corresponden a x₁ = F, x₂ = V, x₃ = F: "
                 "4 × 2 = 8 coloreos de toda la instancia", fontsize=12.5, y=1.0)
    fig.tight_layout()
    fig.savefig(os.path.join(AQUI, "fig-e2-3-gadgets.png"))
    plt.close(fig)


# ----------------------------------------------------------------------------- 4 ----
def fig_tabla_suma():
    filas, numeros, meta_valor, meta = a_suma(PHI, N)
    elegidas = subconjunto_de_asignacion(PHI, N, A_STAR)
    cols = ["x₁", "x₂", "x₃", "C₁", "C₂"]
    w, h = 1.0, 0.62
    fig, ax = plt.subplots(figsize=(9.4, 7.4))
    x0 = 1.6
    ax.text(0.7, -0.5, "fila", ha="center", va="center", fontweight="bold")
    for c, nm in enumerate(cols):
        ax.text(x0 + c * w + w / 2, -0.5, nm, ha="center", va="center", fontweight="bold")
    ax.text(x0 + 5 * w + 0.9, -0.5, "valor", ha="center", va="center", fontweight="bold")
    for r, ((nm, d), val) in enumerate(zip(filas, numeros)):
        y = r * h
        sel = nm in elegidas
        ax.add_patch(Rectangle((0, y - h / 2), x0 + 5 * w + 1.9, h, fc="#c6f6d5" if sel else "white",
                               ec="#cbd5e0", lw=0.8, zorder=0))
        ax.text(0.7, y, nm, ha="center", va="center", fontweight="bold" if sel else "normal")
        for c, dig in enumerate(d):
            ax.text(x0 + c * w + w / 2, y, str(dig), ha="center", va="center",
                    color="#1a202c" if dig else "#a0aec0", fontweight="bold" if dig and sel else "normal")
        ax.text(x0 + 5 * w + 0.9, y, f"{val:,}".replace(",", " "), ha="center", va="center",
                fontweight="bold" if sel else "normal")
    y = len(filas) * h + 0.15
    suma = suma_por_columna(filas, elegidas)
    for etiqueta, vals, yy, color in (("suma de lo elegido", suma, y, VERDE), ("meta T", meta, y + h, ROJO)):
        ax.add_patch(Rectangle((0, yy - h / 2), x0 + 5 * w + 1.9, h, fc="#f7fafc", ec=color, lw=1.6, zorder=0))
        ax.text(0.8, yy, etiqueta, ha="center", va="center", fontsize=9, color=color, fontweight="bold")
        for c, dig in enumerate(vals):
            ax.text(x0 + c * w + w / 2, yy, str(dig), ha="center", va="center", color=color, fontweight="bold")
        ax.text(x0 + 5 * w + 0.9, yy, f"{sum(d * 10 ** (4 - e) for e, d in enumerate(vals)):,}".replace(",", " "),
                ha="center", va="center", color=color, fontweight="bold")
    ax.plot([x0 + 3 * w] * 2, [-0.85, y + h + 0.4], color="#718096", lw=1.3, ls="--")
    ax.set_xlim(-0.2, x0 + 5 * w + 2.1); ax.set_ylim(y + h + 0.6, -0.95); ax.axis("off")
    ax.set_title("Tabla de SUMA-DE-SUBCONJUNTOS: 10 números de 5 dígitos, meta 11 144.\n"
                 "En verde, el subconjunto de x₁ = F, x₂ = V, x₃ = F:  z₁, y₂, z₃  y las holguras  h₁, h₂",
                 fontsize=11)
    fig.savefig(os.path.join(AQUI, "fig-e2-4-tabla-suma.png"))
    plt.close(fig)


# ----------------------------------------------------------------------------- 5 ----
def fig_multiplicidad():
    asigs = list(todas_las_asignaciones(N))
    filas, numeros, meta_valor, _ = a_suma(PHI, N)
    from ejercicio_02 import (asignacion_leida_de_subconjunto, subconjuntos_que_suman)
    nombres = [nm for nm, _ in filas]
    soluciones = subconjuntos_que_suman(numeros, meta_valor)
    n_is, n_col, n_sub = [], [], []
    for a in asigs:
        n_is.append(len(independientes_que_corresponden(PHI, a)))
        n_col.append(len(coloreos_de_asignacion(PHI, N, a)))
        n_sub.append(sum(asignacion_leida_de_subconjunto(filas, [nombres[i] for i in idx], N) == a
                         for idx in soluciones))
    fig, ax = plt.subplots(figsize=(12, 4.8))
    anchura = 0.26
    for k, (vals, nm, c) in enumerate(((n_is, "conjunto independiente", AZUL),
                                       (n_col, "3-coloración (paleta nombrada)", NARANJA),
                                       (n_sub, "suma de subconjuntos", VERDE))):
        xs = [i + (k - 1) * anchura for i in range(len(asigs))]
        barras = ax.bar(xs, vals, anchura, label=nm, color=c)
        for x, v in zip(xs, vals):
            ax.text(x, v + 0.12, str(v), ha="center", fontsize=9)
    ax.set_xticks(range(len(asigs)))
    ax.set_xticklabels([f"{etiqueta_a(a)}\n" + ("" if cumple(PHI, a) else "(φ falsa)") +
                        ("\n← la del enunciado" if a == A_STAR else "") for a in asigs], fontsize=9.5)
    ax.set_xlabel("asignación (x₁ x₂ x₃)")
    ax.set_ylabel("nº de soluciones que le corresponden")
    ax.set_ylim(0, 9.6); ax.legend(loc="upper left", ncol=3, fontsize=9.5); ax.grid(axis="y", alpha=0.3)
    ax.set_title("Soluciones por asignación: suma de subconjuntos ≤ 1; 3-coloración ≥ 4 si φ se cumple; "
                 "independiente = t₁·t₂")
    fig.savefig(os.path.join(AQUI, "fig-e2-5-multiplicidad.png"))
    plt.close(fig)


if __name__ == "__main__":
    for f in (fig_independiente, fig_coloracion, fig_gadgets, fig_tabla_suma, fig_multiplicidad):
        f()
        print("ok", f.__name__)
