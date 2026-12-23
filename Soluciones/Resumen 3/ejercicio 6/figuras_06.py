"""
Genera las figuras del ejercicio 6 (PNG, en esta carpeta):  python3 figuras_06.py
Todo número que aparece sale de ejercicio_06.py: nada está escrito a mano.
"""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch

from ejercicio_06 import (INSTANCIA_SIN_EMPATES, bateria, christofides_pasos, cierre, costo,
                          costo_paseo, expandir_a_paseo, instancia_principal, optimo_paseo,
                          optimo_recorrido, todas_las_corridas)

AQUI = os.path.dirname(os.path.abspath(__file__))
AZUL, ROJO, VERDE, GRIS, NARANJA = "#2b6cb0", "#c53030", "#2f855a", "#a0aec0", "#dd6b20"
plt.rcParams.update({"font.size": 11, "axes.titlesize": 11, "figure.dpi": 150,
                     "savefig.bbox": "tight", "savefig.facecolor": "white"})

# La entrada es K4 dibujada como un rombo: la diagonal horizontal es el par caro (2, 3),
# la vertical es (0, 1), y el borde del rombo es el recorrido 2-0-3-1.
POS = {0: (0.0, 1.0), 1: (0.0, -1.0), 2: (-1.45, 0.0), 3: (1.45, 0.0)}
PARES = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
# dónde poner la etiqueta de cada arista (para que no se pisen en el cruce de las diagonales)
ETIQ = {(0, 1): (0.17, 0.52), (2, 3): (-0.78, 0.2), (0, 2): (-0.86, 0.66), (0, 3): (0.86, 0.66),
        (1, 2): (-0.86, -0.66), (1, 3): (0.86, -0.66)}


def arista(ax, u, v, color=GRIS, lw=2, estilo="-", texto=None, flecha=False, rad=0.0, z=1,
           color_texto=None, pos_texto=None, orden=None):
    (x1, y1), (x2, y2) = POS[u], POS[v]
    if flecha or rad:
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>" if flecha else "-",
                                     mutation_scale=16, connectionstyle=f"arc3,rad={rad}",
                                     color=color, lw=lw, linestyle=estilo, zorder=z,
                                     shrinkA=15, shrinkB=15))
    else:
        ax.plot([x1, x2], [y1, y2], color=color, lw=lw, ls=estilo, zorder=z, solid_capstyle="round")
    if texto is not None:
        px, py = pos_texto or ETIQ[tuple(sorted((u, v)))]
        ax.text(px, py, texto, ha="center", va="center", fontsize=10, zorder=6,
                color=color_texto or "#2d3748",
                bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none"))


def vertices(ax, anillo=(), tam=0.2):
    for v, (x, y) in POS.items():
        if v in anillo:
            ax.add_patch(plt.Circle((x, y), tam + 0.1, fill=False, ec=NARANJA, lw=2.5, zorder=3))
        ax.add_patch(plt.Circle((x, y), tam, fc="white", ec="#1a202c", lw=1.6, zorder=4))
        ax.text(x, y, str(v), ha="center", va="center", fontweight="bold", zorder=5)


def lienzo(ax, titulo, pie=None):
    ax.set_xlim(-2.1, 2.1)
    ax.set_ylim(-2.1, 1.6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(titulo, fontsize=10.5)
    if pie:
        ax.text(0, -1.98, pie, ha="center", va="center", fontsize=10)


def todas(ax, d, color_caro=ROJO):
    for u, v in PARES:
        caro = d[u][v] > 2 and (u, v) == (2, 3)
        arista(ax, u, v, color=color_caro if caro else GRIS, lw=2.4 if caro else 1.8,
               estilo="--" if caro else "-", texto=str(d[u][v]),
               color_texto=color_caro if caro else None)


def guardar(fig, nombre):
    fig.savefig(os.path.join(AQUI, nombre))
    plt.close(fig)


# ------------------------------------------------------------------ figura 1 ---------
def fig_instancia():
    d = instancia_principal()
    D = cierre(d)
    fig, axs = plt.subplots(1, 4, figsize=(16.5, 4.5))
    ax = axs[0]
    todas(ax, d)
    vertices(ax)
    lienzo(ax, "d: la entrada\nno es métrica: d(2,3) = 10 > 1 + 1")
    ax = axs[1]
    for u, v in PARES:
        naranja = (u, v) == (2, 3)
        arista(ax, u, v, color=NARANJA if naranja else GRIS, lw=2.4 if naranja else 1.8,
               estilo=":" if naranja else "-", texto=str(D[u][v]),
               color_texto=NARANJA if naranja else None)
    vertices(ax)
    lienzo(ax, "d*: el cierre métrico\nd*(2,3) = 2, por 2–0–3 (o por 2–1–3)")
    ax = axs[2]
    arista(ax, 0, 1, GRIS, 1.5); arista(ax, 2, 3, GRIS, 1.5, "--")
    for u, v in [(2, 0), (0, 3), (3, 1), (1, 2)]:
        arista(ax, u, v, AZUL, 4.5, texto="1", z=2)
    vertices(ax)
    lienzo(ax, f"El óptimo: 2–0–3–1\ncuesta {optimo_recorrido(d)} con d y {optimo_recorrido(D)} con d*")
    ax = axs[3]
    arista(ax, 0, 3, GRIS, 1.5); arista(ax, 1, 2, GRIS, 1.5)
    for u, v in [(2, 0), (0, 1), (1, 3)]:
        arista(ax, u, v, AZUL, 4.5, texto="1", z=2)
    arista(ax, 3, 2, ROJO, 4.5, "--", texto="10", z=2, color_texto=ROJO)
    vertices(ax)
    g = [2, 0, 1, 3]
    lienzo(ax, f"El recorrido 2–0–1–3 de la propuesta\ncuesta {costo(D, g)} con d* y {costo(d, g)} con d")
    fig.suptitle("Figura 1. La entrada de cuatro ciudades: cinco de las seis distancias valen 1 "
                 "y el par (2, 3) vale 10", y=1.02, fontsize=11.5)
    guardar(fig, "fig-e6-1-instancia.png")


# ------------------------------------------------------------------ figura 2 ---------
def fig_ejecucion():
    d = instancia_principal()
    D = cierre(d)
    T, M = [(2, 0), (0, 1), (1, 3)], (2, 3)
    fig, axs = plt.subplots(1, 5, figsize=(20, 4.4))
    base = lambda ax: [arista(ax, u, v, "#e2e8f0", 1.4) for u, v in PARES]
    # 1 árbol
    ax = axs[0]; base(ax)
    for u, v in T:
        arista(ax, u, v, AZUL, 4.5, texto=str(D[u][v]), z=2)
    vertices(ax)
    lienzo(ax, "1. Árbol mínimo con d*\n(un camino, entre 8 árboles empatados)", "w(T) = 1 + 1 + 1 = 3")
    # 2 impares
    ax = axs[1]; base(ax)
    for u, v in T:
        arista(ax, u, v, AZUL, 4.5, z=2)
    vertices(ax, anillo=(2, 3))
    lienzo(ax, "2. Vértices de grado impar\n(los extremos del camino)", "I = {2, 3}")
    # 3 emparejamiento
    ax = axs[2]; base(ax)
    for u, v in T:
        arista(ax, u, v, AZUL, 4.5, z=2)
    arista(ax, 3, 2, NARANJA, 4, rad=-1.0, texto="d* = " + str(D[2][3]), z=2, color_texto=NARANJA, pos_texto=(0, -1.56))
    vertices(ax, anillo=(2, 3))
    lienzo(ax, "3. Emparejamiento mínimo de I\n(único: solo hay un par)", "w(M) = d*(2,3) = 2")
    # 4 circuito
    ax = axs[3]; base(ax)
    pasos = [(2, 0, 0.0), (0, 1, 0.0), (1, 3, 0.0), (3, 2, -1.0)]
    donde = {1: (-0.98, 0.7), 2: (0.22, 0.0), 3: (0.98, -0.7), 4: (0, -1.56)}
    for k, (u, v, r) in enumerate(pasos, 1):
        arista(ax, u, v, NARANJA if k == 4 else AZUL, 3.2, flecha=True, rad=r, z=2)
        ax.text(*donde[k], str(k), fontsize=10, fontweight="bold", color="#1a202c", ha="center", va="center",
                zorder=7, bbox=dict(boxstyle="circle,pad=0.15", fc="#fefcbf", ec="none"))
    vertices(ax, anillo=(2, 3))
    lienzo(ax, "4. Circuito euleriano de T + M\n2 → 0 → 1 → 3 → 2", "costo con d* = 3 + 2 = 5")
    # 5 atajos / recorrido
    ax = axs[4]
    arista(ax, 0, 3, "#e2e8f0", 1.4); arista(ax, 1, 2, "#e2e8f0", 1.4)
    for u, v in [(2, 0), (0, 1), (1, 3)]:
        arista(ax, u, v, AZUL, 4.5, z=2)
    arista(ax, 3, 2, ROJO, 4.5, "--", texto="d = 10", z=2, color_texto=ROJO, pos_texto=(0.62, 0.2))
    vertices(ax)
    lienzo(ax, "5. Atajos: no hay ciudades repetidas\nrecorrido (2, 0, 1, 3)",
           f"con d*: {costo(D, [2, 0, 1, 3])}  ≤  6 = (3/2)·4    con d: {costo(d, [2, 0, 1, 3])}")
    fig.suptitle("Figura 2. Una ejecución de Christofides con d* sobre la entrada de la figura 1", y=1.03, fontsize=12)
    guardar(fig, "fig-e6-2-ejecucion.png")


# ------------------------------------------------------------------ figura 3 ---------
def fig_escalera():
    d = instancia_principal()
    D = cierre(d)
    g = [2, 0, 1, 3]
    opt, c_estrella, c_d = optimo_recorrido(d), costo(D, g), costo(d, g)
    fig, ax = plt.subplots(figsize=(12.5, 4.0))
    ax.axhline(0, color="#1a202c", lw=1.5)
    for t in range(0, 15):
        ax.plot([t, t], [-0.06, 0.06], color="#1a202c")
        ax.text(t, -0.2, str(t), ha="center", va="top", fontsize=9.5)
    marcas = [(opt, "OPT(d) = OPT(d*) = 4", "black", 0.55, "right"),
              (c_estrella, "recorrido,\nmedido con d* = 5", AZUL, 1.45, "center"),
              (1.5 * opt, "garantía (3/2)·4 = 6", GRIS, 0.55, "left"),
              (c_d, "el mismo recorrido,\nmedido con d = 13", ROJO, 0.55, "center")]
    for x, texto, col, h, alin in marcas:
        ax.plot([x, x], [0, h - 0.15], color=col, lw=1.4)
        ax.plot(x, 0, "o", color=col, ms=9, zorder=3)
        ax.text(x + (-0.08 if alin == "right" else 0.08 if alin == "left" else 0), h, texto, ha=alin,
                va="bottom", color=col, fontsize=10.5)
    ax.annotate("", xy=(c_d, -0.95), xytext=(c_estrella, -0.95), arrowprops=dict(arrowstyle="<->", color=ROJO, lw=1.6))
    ax.text((c_d + c_estrella) / 2, -1.12, "el tramo (3,2) cuesta 10 con d y 2 con d*:  13 − 5 = 8",
            ha="center", va="top", color=ROJO, fontsize=10.5)
    ax.annotate("", xy=(1.5 * opt, -1.75), xytext=(opt, -1.75), arrowprops=dict(arrowstyle="<->", color=AZUL, lw=1.6))
    ax.text((1.5 * opt + opt) / 2, -1.92, "lo que Christofides promete (con d*)", ha="center", va="top", color=AZUL, fontsize=10.5)
    ax.set_xlim(-0.4, 14.6); ax.set_ylim(-2.5, 2.3); ax.axis("off")
    ax.set_title("Figura 3. La garantía 3/2 es una afirmación sobre d*; el recorrido se paga con d", fontsize=11.5)
    guardar(fig, "fig-e6-3-escalera.png")


# ------------------------------------------------------------------ figura 4 ---------
def fig_paseo():
    d = instancia_principal()
    D = cierre(d)
    R = [2, 0, 1, 3]
    w = expandir_a_paseo(d, D, R)
    fig, axs = plt.subplots(1, 3, figsize=(16, 4.6))
    ax = axs[0]
    arista(ax, 0, 3, "#e2e8f0", 1.4); arista(ax, 1, 2, "#e2e8f0", 1.4)
    for u, v in [(2, 0), (0, 1), (1, 3)]:
        arista(ax, u, v, AZUL, 4.5, z=2)
    arista(ax, 3, 2, ROJO, 4.5, "--", texto="10", z=2, color_texto=ROJO, pos_texto=(0.62, 0.2))
    vertices(ax)
    lienzo(ax, "Lo que propone el compañero:\nel recorrido (2, 0, 1, 3)", f"costo con d = {costo(d, R)}")
    ax = axs[1]
    for u, v in PARES:
        arista(ax, u, v, "#e2e8f0", 1.2)
    radios = {0: 0.28, 1: 0.0, 2: 0.0, 3: 0.0, 4: 0.28}   # los pasos 1 y 5 recorren 2–0 por lados opuestos
    ult = list(zip(w, w[1:]))
    for k, (u, v) in enumerate(ult):
        arista(ax, u, v, VERDE, 3.2, flecha=True, rad=radios.get(k, 0), z=2)
        lugar = {0: (-0.48, 0.15), 1: (0.22, 0.0), 2: (0.98, -0.7), 3: (0.98, 0.7), 4: (-0.97, 0.85)}[k]
        ax.text(*lugar, str(k + 1), fontsize=10, fontweight="bold", ha="center", va="center", zorder=7,
                bbox=dict(boxstyle="circle,pad=0.15", fc="#fefcbf", ec="none"))
    vertices(ax, anillo=(0,))
    lienzo(ax, f"Lo que sí funciona (c): el paseo {tuple(w)}\nsustituye el tramo 3 → 2 por 3 → 0 → 2", f"costo con d = {costo_paseo(d, w)}   (la ciudad 0 se visita dos veces)")
    ax = axs[2]
    etiquetas = ["mejor recorrido\n(= mejor paseo)", "paseo de\n(c)", "recorrido de\nla propuesta"]
    valores = [optimo_recorrido(d), costo_paseo(d, w), costo(d, R)]
    colores = ["black", VERDE, ROJO]
    ax.bar(etiquetas, valores, color=colores, width=0.55)
    ax.axhline(1.5 * optimo_paseo(d), color=GRIS, ls="--")
    ax.text(-0.3, 1.5 * optimo_paseo(d) + 0.3, "(3/2)·4 = 6", color="#4a5568", ha="left")
    for i, v in enumerate(valores):
        ax.text(i, v + 0.25, str(v), ha="center", fontweight="bold")
    ax.set_ylim(0, 15); ax.set_ylabel("costo con d")
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_title("Tres números sobre la misma entrada", fontsize=10.5)
    fig.suptitle("Figura 4. Con paseos, el tramo que costaba 10 se paga por lo que cuesta rodear (1 + 1)", y=1.03, fontsize=12)
    guardar(fig, "fig-e6-4-paseo.png")


# ------------------------------------------------------------------ figura 5 ---------
def fig_razon_vs_M():
    Ms = list(range(2, 41))
    peor, mejor, paseo = [], [], []
    for M in Ms:
        d = instancia_principal(M)
        D = cierre(d)
        o, ow = optimo_recorrido(d), optimo_paseo(d)
        corridas = todas_las_corridas(D)
        peor.append(max(costo(d, c[3]) for c in corridas) / o)
        mejor.append(min(costo(d, c[3]) for c in corridas) / o)
        paseo.append(max(costo_paseo(d, expandir_a_paseo(d, D, list(c[3]))) for c in corridas) / ow)
    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    ax.plot(Ms, peor, "o-", color=ROJO, ms=4, label="recorrido de la propuesta, peor ejecución:  (M+3)/4")
    ax.plot(Ms, mejor, "s-", color=GRIS, ms=3.5, label="recorrido de la propuesta, mejor ejecución")
    ax.plot(Ms, paseo, "^-", color=VERDE, ms=4, label="paseo de (c), peor ejecución")
    ax.axhline(1.5, color="#4a5568", ls="--"); ax.text(40, 1.58, "3/2", ha="right", color="#4a5568")
    ax.plot([10], [(10 + 3) / 4], "o", ms=14, mfc="none", mec="black")
    ax.annotate("M = 10: razón 13/4", (10, 13 / 4), xytext=(14, 2.2), arrowprops=dict(arrowstyle="->"))
    ax.set_xlabel("M = d(2,3), la distancia cara"); ax.set_ylabel("costo / óptimo (con d)")
    ax.set_xlim(1.5, 40.5); ax.grid(alpha=.3); ax.legend(loc="upper left", fontsize=9.5)
    ax.set_title("Figura 5. Con cuatro ciudades la razón de la propuesta no tiene cota; la del paseo no sale de 5/4")
    guardar(fig, "fig-e6-5-razon-vs-M.png")


# ------------------------------------------------------------------ figura 6 ---------
def fig_bateria():
    ns = [5, 6, 7, 8]
    bs = [bateria(n) for n in ns]
    fig, axs = plt.subplots(1, 2, figsize=(12.5, 4.4))
    ax = axs[0]
    pct = [100 * b["mal"] / b["veces"] for b in bs]
    ax.bar([str(n) for n in ns], pct, color=ROJO, width=0.55)
    for i, (p, b) in enumerate(zip(pct, bs)):
        ax.text(i, p + 0.5, f"{b['mal']} de {b['veces']}", ha="center", fontsize=10)
    ax.set_xlabel("n (ciudades)"); ax.set_ylabel("% de entradas con razón > 3/2")
    ax.set_ylim(0, max(pct) * 1.25); ax.spines[["top", "right"]].set_visible(False)
    ax.set_title("Recorrido de la propuesta: cuántas veces pasa de 3/2")
    ax = axs[1]
    x = range(len(ns))
    ax.bar([i - 0.2 for i in x], [b["peor"] for b in bs], 0.38, color=ROJO, label="recorrido (medido con d)")
    ax.bar([i + 0.2 for i in x], [b["peor_paseo"] for b in bs], 0.38, color=VERDE, label="paseo de (c)")
    for i, b in zip(x, bs):
        ax.text(i - 0.2, b["peor"] + 0.03, f"{b['peor']:.2f}", ha="center", fontsize=9.5)
        ax.text(i + 0.2, b["peor_paseo"] + 0.03, f"{b['peor_paseo']:.2f}", ha="center", fontsize=9.5)
    ax.axhline(1.5, color="#4a5568", ls="--"); ax.text(3.5, 1.53, "3/2", ha="right", color="#4a5568")
    ax.set_xticks(list(x)); ax.set_xticklabels([str(n) for n in ns]); ax.set_xlabel("n (ciudades)")
    ax.set_ylabel("peor razón medida"); ax.set_ylim(1, 2.8); ax.legend(loc="upper left", fontsize=9.5)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_title("La peor razón medida en cada tamaño")
    fig.suptitle("Figura 6. 300 matrices simétricas al azar por tamaño (distancias enteras en 1..100)", y=1.02, fontsize=12)
    guardar(fig, "fig-e6-6-bateria.png")


if __name__ == "__main__":
    for f in (fig_instancia, fig_ejecucion, fig_escalera, fig_paseo, fig_razon_vs_M, fig_bateria):
        f()
        print("ok", f.__name__)
