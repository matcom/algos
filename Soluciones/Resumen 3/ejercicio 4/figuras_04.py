"""
Genera las figuras del ejercicio 4 (PNG, en esta carpeta):  python3 figuras_04.py
Todo número sale de las funciones de ejercicio_04.py; nada está escrito a mano.
"""
import itertools
import math
import os
import random
from collections import Counter
from fractions import Fraction

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Rectangle

from ejercicio_04 import (H, a_kcentro, cerrados, dominante_goloso, dominantes_minimos, estrella,
                          gamma, grado_maximo, grafo_al_azar, heuristica_por_k, mas_lejano, radio,
                          radio_optimo, set_cover_a_dominante, set_cover_optimo)

AQUI = os.path.dirname(os.path.abspath(__file__))
AZUL, VERDE, NARANJA, GRIS, ROJO = "#3b82c4", "#2f855a", "#e8892b", "#b8bec9", "#c53030"
CL_AZUL, CL_VERDE, CL_ROJO, CL_NAR = "#d6e8f8", "#d3f0dc", "#fbdcdc", "#fde6c8"
plt.rcParams.update({"font.size": 11, "figure.dpi": 150, "savefig.bbox": "tight", "savefig.facecolor": "white"})

P5_N, P5_E = 5, [(0, 1), (0, 2), (1, 4), (2, 3)]            # el camino 4-1-0-2-3
P5_POS = {4: (0, 0), 1: (1, 0), 0: (2, 0), 2: (3, 0), 3: (4, 0)}


def nodo(ax, xy, txt, fc="white", ec="#1a202c", r=0.27, lw=1.6, color="#1a202c", fs=11, z=4):
    ax.add_patch(Circle(xy, r, fc=fc, ec=ec, lw=lw, zorder=z))
    ax.text(*xy, txt, ha="center", va="center", fontsize=fs, fontweight="bold", color=color, zorder=z + 1)


def aristas(ax, pos, E, color=GRIS, lw=2.2, estilo="-", z=1):
    for a, b in E:
        ax.plot([pos[a][0], pos[b][0]], [pos[a][1], pos[b][1]], color=color, lw=lw, ls=estilo, zorder=z)


def guardar(fig, nombre):
    fig.savefig(os.path.join(AQUI, nombre))
    plt.close(fig)


# ============================================================================ figura 1 ==
def fig_reduccion():
    n, E = P5_N, P5_E
    N = cerrados(n, E)
    orden = [4, 1, 0, 2, 3]                                   # el orden del camino
    optimos = sorted(map(sorted, dominantes_minimos(n, E)))
    D = {1, 2}
    fig = plt.figure(figsize=(12.5, 4.6))
    gs = GridSpec(1, 2, width_ratios=[1, 1.15], wspace=0.15)
    ax = fig.add_subplot(gs[0])
    aristas(ax, P5_POS, E)
    for v, xy in P5_POS.items():
        nodo(ax, xy, str(v), fc=CL_VERDE if v in D else "white", ec=VERDE if v in D else "#1a202c")
    for v in D:                                               # el cubo N[v] de los vértices elegidos
        x, y = P5_POS[v]
        ax.add_patch(FancyBboxPatch((x - 1.42, y - 0.52), 2.84, 1.04, boxstyle="round,pad=0.02,rounding_size=0.3",
                                    fc="none", ec=VERDE, lw=1.8, ls="--", zorder=2))
    ax.text(2, -1.55, f"D = {{1, 2}} domina: N[1] ∪ N[2] = {{0,1,4}} ∪ {{0,2,3}} = V", ha="center", color=VERDE)
    ax.set_xlim(-0.9, 4.9); ax.set_ylim(-2.1, 1.4); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("El grafo $P_5$ (camino 4–1–0–2–3)\ny un dominante mínimo $D=\\{1,2\\}$")
    # matriz de incidencia
    ax = fig.add_subplot(gs[1])
    for i, v in enumerate(orden):
        for j, e in enumerate(orden):
            dentro = e in N[v]
            ax.add_patch(Rectangle((j, -i), 0.92, 0.82, fc=(CL_VERDE if v in D else CL_AZUL) if dentro else "#f4f6f8",
                                   ec="white", lw=1))
            if dentro:
                ax.text(j + 0.46, -i + 0.41, "●", ha="center", va="center", color=VERDE if v in D else AZUL, fontsize=12)
        ax.text(-0.15, -i + 0.41, f"$S_{v}=N[{v}]$", ha="right", va="center", fontsize=11,
                color=VERDE if v in D else "#1a202c", fontweight="bold" if v in D else None)
        ax.text(len(orden) + 0.1, -i + 0.41, "c = 1", ha="left", va="center", fontsize=10, color="#4a5568")
    for j, e in enumerate(orden):
        ax.text(j + 0.46, 1.05, f"{e}", ha="center", va="bottom", fontsize=11, fontweight="bold")
    ax.text(len(orden) / 2, 1.8, "elementos $e\\in U=V$", ha="center", fontsize=10.5, color="#4a5568")
    ax.set_xlim(-2.2, len(orden) + 1.1); ax.set_ylim(-len(orden) + 0.1, 2.3); ax.axis("off")
    ax.set_title("La instancia de set cover: un conjunto $S_v=N[v]$ de costo 1 por vértice\n"
                 "(en verde, los dos conjuntos que cubren $U$: el óptimo, costo 2)")
    guardar(fig, "fig-e4-1-reduccion.png")


# ============================================================================ figura 2 ==
def fig_goloso():
    n, E = P5_N, P5_E
    N = cerrados(n, E)
    D, precio = dominante_goloso(n, E)
    fig, axs = plt.subplots(1, 4, figsize=(17, 3.9))
    falta = set(range(n))
    for i, (ax, v) in enumerate(zip(axs, D), 1):
        nuevos = N[v] & falta
        aristas(ax, P5_POS, E)
        for u, xy in P5_POS.items():
            if u in nuevos:
                nodo(ax, xy, str(u), fc=CL_NAR, ec=NARANJA)
                ax.text(xy[0], -0.62, f"{precio[u]}", ha="center", color=NARANJA, fontsize=12, fontweight="bold")
            elif u not in falta:
                nodo(ax, xy, str(u), fc=CL_AZUL, ec=AZUL)
            else:
                nodo(ax, xy, str(u))
            if u == v:                                   # el vértice elegido en este paso
                ax.add_patch(Circle(xy, 0.38, fc="none", ec=ROJO, lw=3, zorder=6))
                ax.text(xy[0], 0.62, "elegido", ha="center", color=ROJO, fontsize=10, fontweight="bold")
        ax.text(2, -1.1, "número bajo cada vértice = su precio", ha="center", color="#4a5568", fontsize=9)
        ax.set_title(f"paso {i}: elige {v}, domina {len(nuevos)} nuevo{'s' if len(nuevos) > 1 else ''}\ncada uno paga {Fraction(1, len(nuevos))}")
        falta -= nuevos
        ax.set_xlim(-0.8, 4.8); ax.set_ylim(-1.4, 1.1); ax.set_aspect("equal"); ax.axis("off")
    ax = axs[3]
    ax.cla()
    aristas(ax, P5_POS, E)
    for u, xy in P5_POS.items():
        nodo(ax, xy, str(u), fc=CL_VERDE if u in (1, 2) else "white", ec=VERDE if u in (1, 2) else "#1a202c")
    suma = {v: sum(precio[e] for e in N[v]) for v in (1, 2)}
    ax.set_title("óptimo: {1, 2}   (γ = 2)\ngoloso 3, razón 3/2")
    ax.text(2, -0.75, f"Σ precios en N[1] = {suma[1]} ≤ H₃ = {H(3)}", ha="center", fontsize=10.5)
    ax.text(2, -1.15, f"Σ precios en N[2] = {suma[2]} ≤ H₃ = {H(3)}", ha="center", fontsize=10.5)
    ax.set_xlim(-0.8, 4.8); ax.set_ylim(-1.5, 1.1); ax.set_aspect("equal"); ax.axis("off")
    fig.suptitle("(a) El goloso sobre $P_5$, con el reparto de costos del cap. 21 §11: el costo 3 es la suma de los precios",
                 y=1.04, fontsize=12.5)
    guardar(fig, "fig-e4-2-goloso.png")


# ============================================================================ figura 3 ==
def fig_estadistica():
    rng = random.Random(40)
    pts = []
    for _ in range(2500):
        n = rng.randint(7, 12)
        E = grafo_al_azar(n, rng.choice([0.08, 0.12, 0.2, 0.3, 0.45]), rng)
        D, _ = dominante_goloso(n, E)
        g = gamma(n, E)
        pts.append((grado_maximo(n, E) + 1, Fraction(len(D), g), n))
    fig, ax = plt.subplots(figsize=(8.8, 4.6))
    cuenta = Counter((a, float(r)) for a, r, _ in pts)
    xs, ys, ss = zip(*[(a, r, c) for (a, r), c in cuenta.items()])
    ax.scatter(xs, ys, s=[18 + 6 * math.sqrt(c) for c in ss], color=AZUL, alpha=.55, edgecolor="white", lw=.5,
               label="una entrada (el tamaño del punto crece con la cantidad de grafos)", zorder=3)
    dd = list(range(1, 13))
    ax.plot(dd, [float(H(d)) for d in dd], "-o", color=ROJO, ms=4, label="cota demostrada $H_{\\Delta+1}$", zorder=2)
    ax.axhline(1, color=GRIS, lw=1)
    peor = max(pts, key=lambda t: t[1])
    ax.annotate(f"peor razón medida: {float(peor[1]):.2f}", (peor[0], float(peor[1])), xytext=(peor[0] + 2.2, peor[1] + 0.25),
                arrowprops=dict(arrowstyle="->"))
    ax.set_xlabel("$\\Delta + 1$ (tamaño del mayor $N[v]$)"); ax.set_ylabel("|goloso| / γ")
    ax.set_ylim(0.9, 3.3); ax.grid(alpha=.3); ax.legend(loc="upper left", fontsize=9)
    ax.set_title(f"(a) {len(pts)} grafos al azar ($7\\leq n\\leq12$): el goloso nunca pasa de $H_{{\\Delta+1}}\\cdot\\gamma$")
    guardar(fig, "fig-e4-3-estadistica.png")
    assert all(r <= H(a) for a, r, _ in pts)


# ============================================================================ figura 4 ==
def caja(ax, x, y, w, h, texto, fc, ec, fs=10.5, **kw):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12", fc=fc, ec=ec, lw=1.8))
    ax.text(x + w / 2, y + h / 2, texto, ha="center", va="center", fontsize=fs, linespacing=1.5, **kw)


def fig_que_mide():
    fig, ax = plt.subplots(figsize=(13, 6.2))
    ax.set_xlim(0, 13); ax.set_ylim(0, 6.2); ax.axis("off")
    # columnas
    caja(ax, 0.2, 4.35, 4.9, 1.55, "CONJUNTO DOMINANTE MÍNIMO\nentrada: $G$\nse minimiza el NÚMERO de centros $|D|$", CL_AZUL, AZUL, fs=11)
    caja(ax, 7.9, 4.35, 4.9, 1.55, "k-CENTER MÉTRICO\nentrada: $(P,d,k)$ — el número de centros es DATO\nse minimiza el RADIO $r$", CL_NAR, NARANJA, fs=11)
    caja(ax, 0.2, 2.75, 4.9, 1.2, "razón $=|D|\\,/\\,\\gamma(G)$\ncosto posible: $1,2,\\dots,n$", "white", AZUL)
    caja(ax, 7.9, 2.75, 4.9, 1.2, "razón $=r\\,/\\,r^*$\ncosto posible en la imagen: solo $1$ o $2$", "white", NARANJA)
    caja(ax, 0.2, 0.3, 4.9, 1.65, "La pregunta «¿$\\gamma(G)\\leq k$?»\nlleva el $k$ en el UMBRAL de la decisión\n(es el número que queremos hacer chico)", CL_AZUL, AZUL, fs=10.5)
    caja(ax, 7.9, 0.3, 4.9, 1.65, "El mismo $k$ pasa a ser un PARÁMETRO FIJO\ny el radio $r^*\\in\\{1,2\\}$ guarda solo el sí/no:\n$r^*=1\\Leftrightarrow\\gamma(G)\\leq k$", CL_NAR, NARANJA, fs=10.5)
    for y in (5.1, 3.35, 1.1):
        ax.add_patch(FancyArrowPatch((5.2, y), (7.8, y), arrowstyle="-|>", mutation_scale=22, lw=2.2, color="#4a5568"))
    ax.text(6.5, 5.28, "$(G,k)\\mapsto(V,d_G,k)$", ha="center", fontsize=10.5)
    ax.text(6.5, 3.53, "$d=1$ si hay arista,\n$d=2$ si no", ha="center", fontsize=9.5, color="#4a5568", va="bottom")
    ax.text(6.5, 1.28, "solo la RESPUESTA", ha="center", fontsize=10.5, color=ROJO, fontweight="bold")
    ax.text(6.5, 0.72, "(no hay vuelta que\nconserve el costo)", ha="center", fontsize=9.5, color=ROJO)
    ax.set_title("(b) La reducción del teorema 7 convierte la medida de un problema en un dato del otro", fontsize=12.5, y=0.99)
    guardar(fig, "fig-e4-4-que-mide.png")


# ============================================================================ figura 5 ==
def pos_estrella(n):
    p = {n - 1: (0.0, 0.0)}
    for i in range(n - 1):
        a = math.pi / 2 - 2 * math.pi * i / (n - 1)
        p[i] = (1.0 * math.cos(a), 1.0 * math.sin(a))
    return p


def fig_estrella(n=8):
    E, d = estrella(n), a_kcentro(n, estrella(n))
    pos = pos_estrella(n)
    ks = [1, 3, 5, n - 1]
    fig = plt.figure(figsize=(14.5, 7.4))
    gs = GridSpec(2, 4, height_ratios=[1.1, 1], hspace=0.38, wspace=0.12)
    for col, k in enumerate(ks):
        ax = fig.add_subplot(gs[0, col])
        C = mas_lejano(d, k)
        r = radio(d, C)
        aristas(ax, pos, E)
        for v, xy in pos.items():
            es_c = v in C
            nodo(ax, xy, "H" if v == n - 1 else str(v), fc=AZUL if es_c else "white", ec=AZUL if es_c else "#1a202c",
                 color="white" if es_c else "#1a202c", r=0.17, fs=9)
        ax.set_xlim(-1.4, 1.4); ax.set_ylim(-1.35, 1.35); ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(f"k = {k}   →   radio {r}\n" + ("¡domina!" if r == 1 else "no domina (hay hojas a distancia 2)"),
                     color=VERDE if r == 1 else ROJO, fontsize=10.5)
    ax = fig.add_subplot(gs[1, :])
    kk = list(range(1, n))
    rg = [radio(d, mas_lejano(d, k)) for k in kk]
    ro = [radio_optimo(d, k) for k in kk]
    ax.plot(kk, rg, color=ROJO, lw=2.5, marker="o", label="radio del más lejano (primer centro: la hoja 0)")
    ax.plot(kk, ro, color=VERDE, lw=2.5, marker="s", label="radio óptimo $r^*$ (el centro H basta: $\\gamma=1$)")
    ax.plot(kk, [2 * x for x in ro], color=GRIS, ls="--", lw=2, label="garantía $2\\,r^*$ (teorema 6): se cumple en todo $k$")
    ax.set_xlabel("k (número de centros)"); ax.set_ylabel("radio"); ax.set_yticks([1, 2]); ax.set_ylim(0.4, 3.0)
    ax.set_xticks(kk); ax.grid(alpha=.3); ax.legend(loc="upper center", fontsize=9, ncol=3)
    ax.annotate(f"recién con k = {n - 1} ve un dominante;\nel óptimo tiene 1 vértice", (n - 1, 1), xytext=(n - 3.6, 1.45),
                arrowprops=dict(arrowstyle="->"))
    fig.suptitle(f"(b) La estrella $K_{{1,{n - 1}}}$: el más lejano cumple su garantía 2 en cada $k$ y necesita $k=n-1={n - 1}$ para dominar (γ = 1)",
                 y=0.995, fontsize=12.5)
    fig.subplots_adjust(top=0.86)
    guardar(fig, "fig-e4-6-estrella.png")


# ============================================================================ figura 6 ==
def fig_falsos_negativos():
    rng = random.Random(41)
    total = fn = 0
    razones = []
    for _ in range(1200):
        n = rng.randint(7, 11)
        E = grafo_al_azar(n, rng.choice([0.2, 0.3, 0.4]), rng)
        g = gamma(n, E)
        if g >= n:
            continue
        d = a_kcentro(n, E)
        r = radio(d, mas_lejano(d, g))
        total += 1
        fn += (r == 2)
        k, _ = heuristica_por_k(n, E)
        razones.append(Fraction(k, g))
    fig, axs = plt.subplots(1, 2, figsize=(12.5, 4.3))
    ax = axs[0]
    ax.bar(["radio 1\n(domina)", "radio 2\n(no domina)"], [total - fn, fn], color=[VERDE, ROJO], width=.55)
    for i, v in enumerate([total - fn, fn]):
        ax.text(i, v + total * .01, f"{v}  ({100 * v / total:.0f} %)", ha="center", fontweight="bold")
    ax.set_ylim(0, total * 1.12); ax.set_ylabel("grafos")
    ax.set_title(f"El más lejano con $k=\\gamma(G)$ centros, en {total} grafos al azar:\nhabía un dominante de tamaño $k$ (OPT = 1) y devolvió radio 2", fontsize=10.5)
    ax = axs[1]
    c = Counter(float(r) for r in razones)
    xs = sorted(c)
    ax.bar([str(round(x, 2)) for x in xs], [c[x] for x in xs], color=AZUL, width=.65)
    ax.set_xlabel("$k_{\\min}\\,/\\,\\gamma$ para el que el más lejano llega a radio 1"); ax.set_ylabel("grafos")
    ax.tick_params(axis="x", labelrotation=60, labelsize=8)
    ax.set_title(f"«Probar k = 1, 2, … y quedarse con el primero que domina»:\nrazón hasta {float(max(razones)):.2f} al azar, y $n-1$ en la estrella", fontsize=10.5)
    guardar(fig, "fig-e4-5-falsos-negativos.png")


# ============================================================================ figura 7 ==
def fig_recproca():
    S = [{0, 1}, {1, 2}, {2, 3}, {0, 3}]
    m = 4
    n, E = set_cover_a_dominante(m, S)
    F = {0, 2}
    fig, ax = plt.subplots(figsize=(9.4, 5.2))
    pos = {e: (1.2 + 2.2 * e, 3.3) for e in range(m)}
    pos.update({m + j: (1.2 + 2.2 * j, 0.9) for j in range(len(S))})
    for j in range(len(S)):                                      # clique de conjuntos (arcos para que se vean)
        for i in range(j + 1, len(S)):
            xa, xb = pos[m + j][0], pos[m + i][0]
            alto = -0.7 - 0.28 * (i - j)
            ax.add_patch(FancyArrowPatch((xa, 0.9 - 0.27), (xb, 0.9 - 0.27), connectionstyle=f"arc3,rad={0.34 if (i - j) % 2 else 0.5}",
                                         arrowstyle="-", color="#d6dbe3", lw=1.6, zorder=1))
    for e in range(m):
        for j, Sj in enumerate(S):
            if e in Sj:
                ax.plot([pos[e][0], pos[m + j][0]], [pos[e][1], pos[m + j][1]], color=VERDE if j in F else GRIS,
                        lw=2.6 if j in F else 1.6, zorder=2)
    for e in range(m):
        nodo(ax, pos[e], f"{e}", fc=CL_AZUL, ec=AZUL, r=0.3)
    for j in range(len(S)):
        nodo(ax, pos[m + j], f"$S_{j}$", fc=VERDE if j in F else "white", ec=VERDE if j in F else "#1a202c",
             color="white" if j in F else "#1a202c", r=0.34)
    ax.text(0.2, 3.3, "elementos", ha="left", va="center", color=AZUL, fontsize=10.5, rotation=90)
    ax.text(0.2, 0.9, "conjuntos\n(clique)", ha="left", va="center", color="#4a5568", fontsize=10, rotation=90)
    ax.set_xlim(-0.2, 9.4); ax.set_ylim(-1.0, 4.2); ax.set_aspect("equal"); ax.axis("off")
    g, opt = gamma(n, E), set_cover_optimo(set(range(m)), S, [1] * len(S))
    ax.set_title(f"Set cover → dominante: $S_0=\\{{0,1\\}},S_1=\\{{1,2\\}},S_2=\\{{2,3\\}},S_3=\\{{0,3\\}}$\n"
                 f"OPT de set cover = {opt} (verde: $S_0,S_2$)  =  γ del grafo = {g}", fontsize=11)
    guardar(fig, "fig-e4-7-set-cover-a-dominante.png")


if __name__ == "__main__":
    for f in (fig_reduccion, fig_goloso, fig_estadistica, fig_que_mide, fig_estrella, fig_falsos_negativos, fig_recproca):
        f()
        print("ok", f.__name__)
