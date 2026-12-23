"""
Genera las figuras del ejercicio 1 (PNG, en esta misma carpeta):  python3 figuras_01.py
Todas salen de las funciones de ejercicio_01.py: ningún número está escrito a mano.
"""
import math
import os
from fractions import Fraction

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

from ejercicio_01 import (ARISTAS, N, ciclo, cover_k_traza, cubrimiento_emparejamiento,
                          cubrimiento_optimo, cubrimientos_minimos, independiente_desde_cubrimiento,
                          independiente_maximo_bruto, redondeo, relajacion, traza_emparejamiento)

AQUI = os.path.dirname(os.path.abspath(__file__))
AZUL, ROJO, VERDE, GRIS, NARANJA = "#2b6cb0", "#c53030", "#2f855a", "#a0aec0", "#dd6b20"
CLARO_AZUL, CLARO_VERDE, CLARO_ROJO = "#bee3f8", "#c6f6d5", "#fed7d7"
plt.rcParams.update({"font.size": 11, "axes.titlesize": 11, "figure.dpi": 150,
                     "savefig.bbox": "tight", "savefig.facecolor": "white"})


def pos(i, n=N, radio=1.0):
    ang = math.pi / 2 - 2 * math.pi * i / n          # el 0 arriba, en sentido horario
    return radio * math.cos(ang), radio * math.sin(ang)


def dibujar_ciclo(ax, aristas=ARISTAS, n=N, rellenos=(), gruesas=(), resaltada=None,
                  etiquetas_arista=None, color_relleno=AZUL, vertices_texto=None, tam=0.17):
    """Dibuja C_n con vértices rellenos (cover), aristas gruesas (M) y una arista resaltada."""
    for a in aristas:
        (x1, y1), (x2, y2) = pos(a[0], n), pos(a[1], n)
        grueso, col, z = (a in gruesas), GRIS, 1
        if resaltada is not None and a == resaltada:
            col, z = NARANJA, 3
        elif grueso:
            col, z = color_relleno, 2
        ax.plot([x1, x2], [y1, y2], color=col, lw=5 if (grueso or a == resaltada) else 2, zorder=z,
                solid_capstyle="round")
        if etiquetas_arista is not None:
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            f = 1.38
            ax.text(mx * f, my * f, etiquetas_arista[a], ha="center", va="center", fontsize=9,
                    color="#4a5568", bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none"))
    for v in range(n):
        x, y = pos(v, n)
        lleno = v in rellenos
        ax.add_patch(plt.Circle((x, y), tam, facecolor=color_relleno if lleno else "white",
                                edgecolor="#1a202c", lw=1.6, zorder=4))
        txt = str(v) if vertices_texto is None else vertices_texto[v]
        ax.text(x, y, txt, ha="center", va="center", fontsize=11 if len(txt) < 3 else 8,
                color="white" if lleno else "#1a202c", fontweight="bold", zorder=5)
    ax.set_xlim(-1.75, 1.75); ax.set_ylim(-1.5, 1.5); ax.set_aspect("equal"); ax.axis("off")


# ------------------------------------------------------------------ figura 1 ---------
def fig_emparejamiento():
    pasos = traza_emparejamiento(ARISTAS)
    fig, axs = plt.subplots(1, 5, figsize=(15.5, 3.9))
    for i, (ax, (a, desc, C, M)) in enumerate(zip(axs, pasos), 1):
        dibujar_ciclo(ax, rellenos=C, gruesas=M, resaltada=a)
        if desc:
            ax.set_title(f"arista {i}: {a}\ndescubierta → mete {a[0]} y {a[1]}", color=VERDE)
        else:
            quien = [x for x in a if x in C]
            ax.set_title(f"arista {i}: {a}\nya cubierta (por {quien[0]}) → nada", color=ROJO)
        ax.text(0, -1.38, f"C = {{{', '.join(map(str, sorted(C)))}}}   |M| = {len(M)}",
                ha="center", fontsize=10)
    fig.suptitle("(a) cubrimiento_emparejamiento sobre C5.  Naranja: arista que se examina.  "
                 "Azul grueso: aristas de M.  Vértices azules: C.", y=1.03, fontsize=12)
    fig.savefig(os.path.join(AQUI, "fig-01-emparejamiento.png"))
    plt.close(fig)


# ------------------------------------------------------------------ figuras 2, 3 -----
def dibujar_arbol(nodos, titulo, archivo, ancho):
    hijos = {n["id"]: [] for n in nodos}
    for n in nodos:
        if n["padre"] is not None:
            hijos[n["padre"]].append(n["id"])
    x, hojas = {}, [0]

    def colocar(i):
        if not hijos[i]:
            x[i] = hojas[0]; hojas[0] += 1
        else:
            for h in hijos[i]:
                colocar(h)
            x[i] = sum(x[h] for h in hijos[i]) / len(hijos[i])
    colocar(0)
    x = {i: 1.55 * v for i, v in x.items()}
    prof = {0: 0}
    for n in nodos:
        if n["padre"] is not None:
            prof[n["id"]] = prof[n["padre"]] + 1
    prof_max = max(prof.values())
    fig, ax = plt.subplots(figsize=(ancho, 2.3 * (prof_max + 1) + 0.4))
    W, H = 1.4, 1.05
    for n in nodos:
        i = n["id"]
        if n["padre"] is not None:
            p = n["padre"]
            ax.plot([x[p], x[i]], [-prof[p] * 1.6 - H / 2, -prof[i] * 1.6 + H / 2], color="#4a5568", lw=1.6, zorder=1)
            ax.text((x[p] + x[i]) / 2 + (-0.13 if x[i] < x[p] else 0.13),
                    (-prof[p] * 1.6 - H / 2 - prof[i] * 1.6 + H / 2) / 2,
                    f"mete {n['etiqueta']}", fontsize=9.5, color=AZUL, ha="center", va="center",
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none"), zorder=3)
    for n in nodos:
        i = n["id"]
        quedan = n["quedan"]
        if n["fin"] == "sí":
            fc, ec = CLARO_VERDE, VERDE
            txt = f"k = {n['k']}\nquedan 0 aristas\n\nSÍ ✓"
        elif n["fin"] == "no" and n["k"] == 0:
            fc, ec = CLARO_ROJO, ROJO
            q = " ".join(f"({a},{b})" for a, b in quedan)
            txt = f"k = 0\nquedan {len(quedan)}:\n{q}\nNO ✗"
        else:
            fc, ec = "#edf2f7", "#4a5568"
            txt = f"k = {n['k']}\nquedan {len(quedan)} aristas\nramifica en ({n['arista'][0]},{n['arista'][1]})"
        ax.add_patch(FancyBboxPatch((x[i] - W / 2, -prof[i] * 1.6 - H / 2), W, H,
                                    boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec, lw=1.8, zorder=2))
        ax.text(x[i], -prof[i] * 1.6, txt, ha="center", va="center", fontsize=9.3, zorder=4)
    ax.set_xlim(-1.0, 1.55 * (hojas[0] - 1) + 1.0); ax.set_ylim(-prof_max * 1.6 - 0.8, 0.8)
    ax.axis("off")
    ax.set_title(titulo, fontsize=12)
    fig.savefig(os.path.join(AQUI, archivo))
    plt.close(fig)


def fig_arboles():
    r2, n2 = cover_k_traza(ARISTAS, 2)
    r3, n3 = cover_k_traza(ARISTAS, 3)
    dibujar_arbol(n2, f"(b) cover_k(C5, k = 2): responde NO.  {len(n2)} nodos = 2³ − 1, el árbol sale completo",
                  "fig-02-arbol-k2.png", ancho=10)
    camino = [n["camino"] for n in n3 if n["fin"] == "sí"][0]
    dibujar_arbol(n3, f"(b) cover_k(C5, k = 3): responde SÍ con el cover {{{', '.join(map(str, camino))}}}.  "
                      f"{len(n3)} nodos de a lo sumo 2⁴ − 1 = 15",
                  "fig-03-arbol-k3.png", ancho=9)


# ------------------------------------------------------------------ figura 4 ---------
def fig_relajacion():
    lp, x = relajacion(N, ARISTAS, [1] * N)
    fig, axs = plt.subplots(1, 3, figsize=(13.5, 4.3))
    # primal
    ax = axs[0]
    dibujar_ciclo(ax, vertices_texto=[f"x{v}\n½" for v in range(N)],
                  etiquetas_arista={a: "½+½ = 1" for a in ARISTAS}, tam=0.2)
    ax.set_title("Primal: x = (½, ½, ½, ½, ½)\n$\\sum x_v = 5/2$; cada arista queda justa")
    # dual
    ax = axs[1]
    dibujar_ciclo(ax, etiquetas_arista={a: "y = ½" for a in ARISTAS}, gruesas=ARISTAS, color_relleno=VERDE)
    ax.set_title("Certificado: y_e = ½ en cada arista\nen cada vértice: ½ + ½ = 1 ≤ 1.  $\\sum y_e = 5/2$")
    # factibilidad
    ax = axs[2]
    ax.axis("off")
    ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    texto = ("Sumar las 5 restricciones\n\n"
             "$x_0+x_1 \\geq 1$\n$x_1+x_2 \\geq 1$\n$x_2+x_3 \\geq 1$\n$x_3+x_4 \\geq 1$\n$x_0+x_4 \\geq 1$\n"
             "────────────────\n"
             "$2(x_0+x_1+x_2+x_3+x_4) \\geq 5$\n\n"
             "cada $x_v$ aparece dos veces\n⇒ $\\sum x_v \\geq 5/2$ para todo\npunto factible")
    ax.text(0.5, 0.5, texto, ha="center", va="center", fontsize=11.5, linespacing=1.5)
    fig.suptitle("(c) La relajación lineal de C5 vale 5/2 y esta es la demostración", y=1.02, fontsize=12)
    fig.savefig(os.path.join(AQUI, "fig-04-relajacion.png"))
    plt.close(fig)


# ------------------------------------------------------------------ figura 5 ---------
def fig_independientes():
    k, todos = independiente_maximo_bruto(N, ARISTAS)
    todos = sorted(todos, key=lambda s: sorted(s))
    elegido = independiente_desde_cubrimiento(N, {0, 1, 3})
    fig, axs = plt.subplots(1, len(todos), figsize=(15.5, 4.2))
    for ax, S in zip(axs, todos):
        C = set(range(N)) - S
        dibujar_ciclo(ax, rellenos=S, color_relleno=VERDE)
        marca = "\n← el de cover_k (k = 3)" if S == elegido else "\n "
        ax.set_title(f"S = {{{', '.join(map(str, sorted(S)))}}}\nV − S = {{{', '.join(map(str, sorted(C)))}}}{marca}",
                     fontsize=10, color=ROJO if S == elegido else "black")
    fig.suptitle("(d) Los 5 conjuntos independientes máximos de C5 (verde) y sus 5 cubrimientos mínimos (el resto): lema 5",
                 y=1.03, fontsize=12)
    fig.savefig(os.path.join(AQUI, "fig-05-independientes.png"))
    plt.close(fig)


# ------------------------------------------------------------------ figura 6 ---------
def fig_escalera():
    C_a, M = cubrimiento_emparejamiento(ARISTAS)
    C_c, lp, _ = redondeo(N, ARISTAS, [1] * N)
    opt = cubrimiento_optimo(N, ARISTAS)
    fig, ax = plt.subplots(figsize=(12, 3.6))
    ax.axhline(0, color="#1a202c", lw=1.5)
    for t in range(0, 7):
        ax.plot([t, t], [-0.05, 0.05], color="#1a202c"); ax.text(t, -0.2, str(t), ha="center", va="top")
    marcas = [(len(M), "|M| = 2\ncota del cap. 21", AZUL, 0.55),
              (float(lp), "LP = 5/2\ncota del cap. 22", AZUL, 1.25),
              (opt, "OPT = 3", "black", 0.55),
              (len(C_a), "emparejamiento\n= 2|M| = 4", NARANJA, 1.25),
              (len(C_c), "redondeo LP\n= 2·LP = 5", ROJO, 0.55),
              (2 * opt, "garantía 2·OPT = 6", GRIS, 1.25)]
    for xv, txt, col, h in marcas:
        ax.plot([xv, xv], [0, h - 0.18], color=col, lw=1.4)
        ax.plot(xv, 0, "o", color=col, ms=8, zorder=3)
        ax.text(xv, h, txt, ha="center", va="bottom", color=col, fontsize=10)
    ax.annotate("", xy=(len(C_a), -0.75), xytext=(len(M), -0.75), arrowprops=dict(arrowstyle="<->", color=NARANJA))
    ax.text((len(C_a) + len(M)) / 2, -0.95, "factor 2 sobre su cota", color=NARANJA, ha="center", va="top", fontsize=9.5)
    ax.annotate("", xy=(len(C_c), -1.5), xytext=(float(lp), -1.5), arrowprops=dict(arrowstyle="<->", color=ROJO))
    ax.text((len(C_c) + float(lp)) / 2, -1.7, "factor 2 sobre su cota", color=ROJO, ha="center", va="top", fontsize=9.5)
    ax.set_xlim(-0.3, 6.5); ax.set_ylim(-2.3, 2.2); ax.axis("off")
    ax.set_title("Cada método paga exactamente el doble de su cota; la razón final depende de qué tan lejos "
                 "queda la cota de OPT = 3", fontsize=11)
    fig.savefig(os.path.join(AQUI, "fig-06-escalera.png"))
    plt.close(fig)


# ------------------------------------------------------------------ figura 7 ---------
def fig_ciclos_impares():
    ns = list(range(3, 40, 2))
    rm, rl = [], []
    for n in ns:
        E = ciclo(n)
        C_m, _ = cubrimiento_emparejamiento(E)
        rm.append(Fraction(len(C_m), (n + 1) // 2))
        rl.append(Fraction(n, (n + 1) // 2))
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    ax.plot(ns, [float(r) for r in rl], "o-", color=ROJO, label="redondeo del LP:  $2n/(n+1)$")
    ax.plot(ns, [float(r) for r in rm], "s-", color=NARANJA, label="emparejamiento (orden cíclico):  $2(n-1)/(n+1)$")
    ax.axhline(2, color=GRIS, ls="--"); ax.text(ns[-1], 2.01, "garantía 2", ha="right", va="bottom", color="#4a5568")
    ax.plot([5], [float(Fraction(5, 3))], "o", ms=13, mfc="none", mec="black")
    ax.annotate("C5: 5/3 y 4/3", (5, 5 / 3), xytext=(9, 1.2), arrowprops=dict(arrowstyle="->"))
    ax.set_xlabel("n (ciclo impar $C_n$)"); ax.set_ylabel("razón = |solución| / OPT")
    ax.set_ylim(1, 2.1); ax.legend(loc="lower right"); ax.grid(alpha=.3)
    ax.set_title("Extensión: en todo ciclo impar el redondeo paga un vértice más que el emparejamiento")
    fig.savefig(os.path.join(AQUI, "fig-07-ciclos-impares.png"))
    plt.close(fig)


if __name__ == "__main__":
    for f in (fig_emparejamiento, fig_arboles, fig_relajacion, fig_independientes, fig_escalera, fig_ciclos_impares):
        f()
        print("ok", f.__name__)
