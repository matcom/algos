"""Genera las figuras de ejercicio-05.md.  Uso: python ejercicio_05_figuras.py

  ejercicio-05-fig-maximal.png     (a) la fase 1 deja un emparejamiento maximal; el caso ajustado
  ejercicio-05-fig-caminos.png     (b) el ejemplo resuelto: la residual y sus caminos de aumento
  ejercicio-05-fig-distancias.png  (c) la distancia por fase: Lema 3 solo contra Lema 3 + paridad
  ejercicio-05-fig-garantia.png    (c) fracción de |M*| tras p fases: cota, medido y goloso
"""
from __future__ import annotations

import random
from fractions import Fraction
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch

import ejercicio_05 as E

AQUI = Path(__file__).resolve().parent
OSCURO, ALARMA, CALIDO, VERDE, AZUL, GRIS = "#1f3a5f", "#c0392b", "#e08e0b", "#2e8b57", "#2f6fb3", "#8a8f98"

plt.rcParams.update({
    "font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False,
    "axes.titleweight": "bold", "figure.dpi": 160, "savefig.dpi": 160,
})


# --------------------------------------------------------------------------- #
# Dibujo de un grafo bipartito
# --------------------------------------------------------------------------- #
def dibujar_bipartito(ax, L, R, aristas, M, Mstar=None, titulo=""):
    pos_x = {x: (0.0, -x) for x in range(L)}
    pos_y = {y: (1.0, -y) for y in range(R)}
    xs_m = {x for x, _ in M}
    ys_m = {y for _, y in M}
    for x, y in aristas:
        (x0, y0), (x1, y1) = pos_x[x], pos_y[y]
        if (x, y) in M:
            ax.plot([x0, x1], [y0, y1], color=CALIDO, lw=4.2, zorder=3, solid_capstyle="round")
        elif Mstar is not None and (x, y) in Mstar:
            ax.plot([x0, x1], [y0, y1], color=AZUL, lw=2.0, ls=(0, (4, 3)), zorder=2)
        else:
            ax.plot([x0, x1], [y0, y1], color="#b9bec6", lw=1.3, zorder=1)
    for x, (px, py) in pos_x.items():
        ax.scatter([px], [py], s=230, zorder=4, edgecolor=OSCURO, lw=1.8,
                   facecolor=CALIDO if x in xs_m else "white")
        ax.text(px - 0.09, py, f"$x_{{{x}}}$", ha="right", va="center", fontsize=10)
    for y, (px, py) in pos_y.items():
        ax.scatter([px], [py], s=230, zorder=4, edgecolor=OSCURO, lw=1.8,
                   facecolor=CALIDO if y in ys_m else "white")
        ax.text(px + 0.09, py, f"$y_{{{y}}}$", ha="left", va="center", fontsize=10)
    ax.set_xlim(-0.45, 1.45)
    ax.set_ylim(-max(L, R) + 0.2, 0.7)
    ax.axis("off")
    ax.set_title(titulo, loc="left", fontsize=10.3)


def figura_maximal():
    # el grafo de la semilla 131 (13 aristas, 3 fases)
    rng = random.Random(131)
    L = R = 6
    A = [(x, y) for x in range(L) for y in range(R) if rng.random() < 0.3]
    orden = list(range(L))
    rng.shuffle(orden)
    fs = E.fases_con_valor(L, R, A, orden)
    M1 = fs[0][2]
    Mstar = E.maximo_kuhn(L, R, A)
    assert E.es_maximal(M1, A) and len(fs) == 3 and len(Mstar) == 6

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.4, 4.7), gridspec_kw={"width_ratios": [1.15, 1]})
    dibujar_bipartito(ax1, L, R, A, M1, Mstar,
                      f"Un grafo al azar tras la fase 1: $|M| = {len(M1)}$, $|M^*| = {len(Mstar)}$")
    ax1.text(0.5, -5.95, "ninguna arista une dos vértices blancos (libres):\n"
                         "$M$ es maximal, y $2|M| = 8 \\geq 6 = |M^*|$",
             ha="center", va="top", fontsize=9.6, color=OSCURO)
    # el caso ajustado: camino de 3 aristas
    E2 = [(0, 0), (1, 0), (1, 1)]
    M2 = frozenset({(1, 0)})
    dibujar_bipartito(ax2, 2, 2, E2, M2, E.maximo_kuhn(2, 2, E2),
                      "El caso ajustado: $|M| = 1$, $|M^*| = 2$")
    ax2.text(0.5, -1.55, "es maximal y vale exactamente la mitad;\nla fase 2 lo arregla con un camino de 5 aristas",
             ha="center", va="top", fontsize=9.6, color=OSCURO)
    ax2.set_ylim(-3.1, 0.7)
    # leyenda
    from matplotlib.lines import Line2D
    marcas = [Line2D([0], [0], color=CALIDO, lw=4.2, label="$M$ tras la fase 1"),
              Line2D([0], [0], color=AZUL, lw=2, ls=(0, (4, 3)), label="aristas de $M^*$ fuera de $M$"),
              Line2D([0], [0], color="#b9bec6", lw=1.3, label="otras aristas"),
              Line2D([0], [0], marker="o", color="w", markerfacecolor=CALIDO, markeredgecolor=OSCURO,
                     markersize=10, label="vértice emparejado"),
              Line2D([0], [0], marker="o", color="w", markerfacecolor="white", markeredgecolor=OSCURO,
                     markersize=10, label="vértice libre")]
    fig.legend(handles=marcas, loc="lower center", ncol=5, frameon=False, fontsize=9.2, bbox_to_anchor=(0.5, -0.02))
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(AQUI / "ejercicio-05-fig-maximal.png", bbox_inches="tight")
    plt.close(fig)


# --------------------------------------------------------------------------- #
# (b) El ejemplo resuelto
# --------------------------------------------------------------------------- #
def figura_caminos():
    filas = [("camino 1", 2), ("camino 2", 3)]
    fig, ax = plt.subplots(figsize=(11.5, 5.6))
    ax.set_xlim(-1.3, 10.2)
    ax.set_ylim(-3.9, 0.9)
    ax.axis("off")
    colores = [AZUL, VERDE]
    ys = [0.0, -1.5, -3.0]
    for fila, ((nombre, j), y0, col) in enumerate(zip(filas, ys, colores)):
        nv = 2 * j + 2                                  # vértices x_0 y_0 x_1 y_1 ... x_j y_j
        pos = {k: 1.0 + k for k in range(nv)}
        ax.text(-0.95, y0 + 0.02, "$s$", ha="center", va="center", fontsize=12, color=OSCURO)
        ax.text(pos[nv - 1] + 1.05, y0 + 0.05, "$t$", ha="center", va="center", fontsize=12, color=OSCURO)
        # aristas de M (naranja grueso) bajo el camino: las que unen y_{i-1} con x_i
        for i in range(1, j + 1):
            xa, xb = pos[2 * i - 1], pos[2 * i]
            ax.plot([xa, xb], [y0, y0], color=CALIDO, lw=7.5, solid_capstyle="round", zorder=1, alpha=0.9)
        # flechas del camino en la residual
        etiquetas = ["libre"] + [""] * (nv - 2) + ["libre"]
        pares = [(-0.72, pos[0] - 0.14)] + [(pos[k] + 0.14, pos[k + 1] - 0.14) for k in range(nv - 1)] \
            + [(pos[nv - 1] + 0.14, pos[nv - 1] + 0.82)]
        for a, b in pares:
            ax.add_patch(FancyArrowPatch((a, y0 + 0.001), (b, y0 + 0.001), arrowstyle="-|>", mutation_scale=15,
                                         color=col, lw=2.0, zorder=3, shrinkA=0, shrinkB=0))
        for k in range(nv):
            es_x = k % 2 == 0
            ax.scatter([pos[k]], [y0], s=330, zorder=5, edgecolor=OSCURO, lw=1.8,
                       facecolor="white" if k in (0, nv - 1) else CALIDO)
            ax.text(pos[k], y0 - 0.42, f"${'x' if es_x else 'y'}_{{{k // 2}}}$", ha="center", va="center", fontsize=9.6)
        ax.text(pos[nv - 1] / 2 + 0.5, y0 + 0.42,
                f"{nombre}: $k = {j}$ aristas de $M$, $2k + 3 = {2 * j + 3}$ aristas en $G_f$",
                ha="center", va="bottom", fontsize=10.4, color=col, fontweight="bold")
    # la arista suelta
    y0 = ys[2]
    ax.plot([1.0, 2.0], [y0, y0], color=CALIDO, lw=7.5, solid_capstyle="round", zorder=1, alpha=0.9)
    for k, (nombre) in enumerate(["x", "y"]):
        ax.scatter([1.0 + k], [y0], s=330, zorder=5, edgecolor=OSCURO, lw=1.8, facecolor=CALIDO)
        ax.text(1.0 + k, y0 - 0.42, f"${nombre}$", ha="center", va="center", fontsize=9.6)
    ax.text(3.0, y0, "arista suelta de $M$: ningún camino de aumento la toca",
            ha="left", va="center", fontsize=10.2, color=GRIS)
    ax.text(5.1, -3.75,
            "$|M| = 2 + 3 + 1 = 6$,   $|M^*| = 3 + 4 + 1 = 8$,   $j = 2$,   "
            "$|M| \\geq j\\,(|M^*| - |M|) = 2 \\cdot 2$:   $6 \\geq 4$,   "
            "$6 \\geq \\frac{2}{3} \\cdot 8 = 5{,}33$",
            ha="center", va="center", fontsize=10.2, color=OSCURO)
    from matplotlib.lines import Line2D
    marcas = [Line2D([0], [0], color=CALIDO, lw=7, label="arista de $M$ (en $G_f$ se recorre al revés, de $y$ a $x$)"),
              Line2D([0], [0], color=AZUL, lw=2, label="flecha de un camino de $s$ a $t$ en $G_f$")]
    ax.legend(handles=marcas, loc="upper right", frameon=False, fontsize=9.2, bbox_to_anchor=(1.0, 1.04))
    fig.tight_layout()
    fig.savefig(AQUI / "ejercicio-05-fig-caminos.png", bbox_inches="tight")
    plt.close(fig)


# --------------------------------------------------------------------------- #
# (c) Distancias y garantía
# --------------------------------------------------------------------------- #
def corridas_ralas(semilla, n):
    rng = random.Random(semilla)
    return [E.grafo_ralo(rng) for _ in range(n)]


def figura_distancias():
    fig, ax = plt.subplots(figsize=(8.4, 5.3))
    qs = list(range(1, 11))
    ax.plot(qs, [q + 2 for q in qs], "-", color=GRIS, lw=2, label="lo que da el Lema 3 solo: $d_{q+1} \\geq d_q + 1$")
    ax.plot(qs, [2 * q + 1 for q in qs], "-", color=CALIDO, lw=2.4,
            label="con la paridad: $d_{q+1} \\geq d_q + 2$, o sea $d_q \\geq 2q + 1$")
    # medido: grafos ralos al azar (con jitter) y la familia adversaria
    rng = random.Random(5)
    primero = True
    for L, R, A, orden in corridas_ralas(31, 1500):
        ds = [d for d, _, _ in E.fases(L, R, A, orden)]
        for q, d in enumerate(ds, 1):
            ax.scatter([q + rng.uniform(-0.12, 0.12)], [d + rng.uniform(-0.12, 0.12)], s=14, color=OSCURO, alpha=0.30,
                       zorder=3, label="medido: 1 500 grafos ralos al azar" if primero else None)
            primero = False
    L, R, A, orden = E.familia_adversaria(9, 3)
    ds = [d for d, _, _ in E.fases(L, R, A, orden)]
    ax.plot(range(1, len(ds) + 1), ds, "o", color=ALARMA, ms=8, zorder=5,
            label="medido: la familia adversaria ($p = 9$): justo $2q + 1$")
    ax.set_xlabel("fase $q$")
    ax.set_ylabel("distancia $d_q$ de $s$ a $t$ al empezar la fase")
    ax.set_xticks(qs)
    ax.set_yticks(range(3, 24, 2))
    ax.set_ylim(2, 22.5)
    ax.grid(color="#e3e5e8", lw=0.8)
    ax.set_title("La distancia sube de 2 en 2: las distancias de la red bipartita son impares", loc="left", fontsize=10.8)
    ax.legend(loc="upper left", frameon=False, fontsize=9.2)
    fig.tight_layout()
    fig.savefig(AQUI / "ejercicio-05-fig-distancias.png", bbox_inches="tight")
    plt.close(fig)


def figura_garantia():
    ps = list(range(1, 9))
    # medido en grafos ralos: razón mínima tras p fases (1 si el algoritmo ya terminó)
    minimo = {p: 1.0 for p in ps}
    for L, R, A, orden in corridas_ralas(32, 4000):
        fs = E.fases_con_valor(L, R, A, orden)
        if not fs:
            continue
        opt = len(E.maximo_kuhn(L, R, A))
        for p in ps:
            v = fs[min(p, len(fs)) - 1][1]
            minimo[p] = min(minimo[p], v / opt)
    # familia adversaria
    adv = {}
    for p in ps:
        L, R, A, orden = E.familia_adversaria(p, 2000)
        fs = E.fases_con_valor(L, R, A, orden)
        adv[p] = fs[p - 1][1] / len(E.maximo_kuhn(L, R, A))
    # goloso del cap. 10 (sin pesos): razón mínima en los mismos grafos ralos, y en t caminos de 3 aristas
    gmin = 1.0
    rng = random.Random(33)
    for L, R, A, orden in corridas_ralas(32, 4000):
        opt = len(E.maximo_kuhn(L, R, A))
        if opt:
            for _ in range(3):
                B = A[:]
                rng.shuffle(B)
                gmin = min(gmin, len(E.goloso(B)) / opt)
    fig, ax = plt.subplots(figsize=(8.6, 5.9))
    xs = [p + 0.0 for p in ps]
    ax.plot(xs, [p / (p + 1) for p in ps], "-o", color=CALIDO, lw=2.2, ms=6,
            label="lo garantizado: $p/(p+1)$")
    ax.plot(xs, [adv[p] for p in ps], "D", color=ALARMA, ms=8,
            label="familia adversaria (2 000 copias): la cota casi se toca")
    ax.plot(xs, [minimo[p] for p in ps], "s", color=OSCURO, ms=6,
            label="peor caso medido en 4 000 grafos ralos al azar (1,0: ya había terminado)")
    ax.axhline(0.5, color=VERDE, lw=1.6, ls="--")
    ax.text(8.0, 0.53, "el goloso del cap. 10: la mitad, y no mejora", color=VERDE, va="bottom", ha="right", fontsize=9.4)
    ax.plot([1], [gmin], "x", color=VERDE, ms=9, mew=2.2,
            label="goloso del cap. 10, peor caso medido en los mismos grafos (" + f"{gmin:.2f}".replace(".", ",") + ")")
    ax.set_xlim(0.6, 8.4)
    ax.set_ylim(0.45, 1.03)
    ax.set_xticks(ps)
    ax.set_xlabel("fases $p$")
    ax.set_ylabel("$|M|\\,/\\,|M^*|$ tras $p$ fases")
    ax.grid(color="#e3e5e8", lw=0.8)
    ax.set_title("Cuánto de $|M^*|$ garantiza Dinic si se detiene tras $p$ fases", loc="left", fontsize=10.8)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), frameon=False, fontsize=9)
    fig.tight_layout()
    fig.savefig(AQUI / "ejercicio-05-fig-garantia.png", bbox_inches="tight")
    plt.close(fig)
    return minimo, adv, gmin


if __name__ == "__main__":
    figura_maximal()
    figura_caminos()
    figura_distancias()
    minimo, adv, gmin = figura_garantia()
    print("figuras escritas en", AQUI)
    print("peor razón medida (grafos ralos):", {p: round(v, 4) for p, v in minimo.items()})
    print("familia adversaria:              ", {p: round(v, 4) for p, v in adv.items()})
    print("cota p/(p+1):                    ", {p: round(p / (p + 1), 4) for p in minimo})
    print("goloso, peor razón medida:", round(gmin, 4))
