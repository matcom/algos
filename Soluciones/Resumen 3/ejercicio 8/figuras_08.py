"""
Figuras del ejercicio 8 (PNG en esta carpeta):  python3 figuras_08.py
Los árboles salen de vc_bb con `registro`; las curvas, de datos_08.json
(que genera experimento_08.py).  Ningún número está escrito a mano.
"""
import itertools
import json
import math
import os
import statistics

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

from ejercicio_08 import COTAS, cota_emparejamiento, cota_lp, cota_mala_doble, vc_bb

AQUI = os.path.dirname(os.path.abspath(__file__))
AZUL, ROJO, VERDE, GRIS, NARANJA = "#2b6cb0", "#c53030", "#2f855a", "#a0aec0", "#dd6b20"
plt.rcParams.update({"font.size": 11, "figure.dpi": 150, "savefig.bbox": "tight", "savefig.facecolor": "white"})
COLOR = {"cero": GRIS, "emparejamiento": NARANJA, "LP": ROJO}
ETIQ = {"cero": "sin cota (solo |S|)", "emparejamiento": "emparejamiento maximal", "LP": "relajación lineal"}


def conjunto(S):
    return "{" + ",".join(map(str, sorted(S))) + "}" if S else "∅"


# ------------------------------------------------------------- árboles de B&B ------
def dibujar(ax, reg, titulo):
    hijos = {n["id"]: [] for n in reg}
    for n in reg:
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
    colocar(1)
    x = {i: 1.7 * v for i, v in x.items()}
    prof = {1: 0}
    for n in reg:
        if n["padre"] is not None:
            prof[n["id"]] = prof[n["padre"]] + 1
    W, H, DY = 1.6, 1.2, 1.9
    for n in reg:
        i = n["id"]
        if n["padre"] is not None:
            p = n["padre"]
            ax.plot([x[p], x[i]], [-prof[p] * DY - H / 2, -prof[i] * DY + H / 2], color="#4a5568", lw=1.5, zorder=1)
            ax.text((x[p] + x[i]) / 2 + (-0.16 if x[i] < x[p] else 0.16),
                    (-prof[p] * DY - H / 2 - prof[i] * DY + H / 2) / 2, f"mete {n['etiqueta']}", fontsize=8.5,
                    color=AZUL, ha="center", va="center",
                    bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none"), zorder=3)
    for n in reg:
        i, S, E, c = n["id"], n["S"], n["quedan"], n["cota"]
        mej = "∞" if math.isinf(n["mejor_antes"]) else str(n["mejor_antes"])
        if n["estado"] == "hoja":
            fc, ec = "#c6f6d5", VERDE
            txt = f"S = {conjunto(S)}\nhoja: cubre todo\n|S| = {len(S)}"
        elif n["estado"] == "poda":
            fc, ec = "#fed7d7", ROJO
            txt = (f"S = {conjunto(S)}\nquedan {len(E)}\n{len(S)}+{c} = {len(S) + c} ≥ {mej}\nPODA")
        else:
            fc, ec = "#edf2f7", "#4a5568"
            txt = (f"S = {conjunto(S)}\nquedan {len(E)}\n{len(S)}+{c} = {len(S) + c} < {mej}")
        ax.add_patch(FancyBboxPatch((x[i] - W / 2, -prof[i] * DY - H / 2), W, H,
                                    boxstyle="round,pad=0.02,rounding_size=0.08", fc=fc, ec=ec, lw=1.7, zorder=2))
        ax.text(x[i], -prof[i] * DY, txt, ha="center", va="center", fontsize=8.2, zorder=4, linespacing=1.25)
    ax.set_xlim(-1.0, 1.7 * (hojas[0] - 1) + 1.0)
    ax.set_ylim(-max(prof.values()) * DY - 0.9, 0.9)
    ax.axis("off")
    ax.set_title(titulo, fontsize=11.5)


def registro(E, cota):
    reg = []
    r = vc_bb(E, cota, registro=reg)
    return reg, r


def fig_arboles_k4():
    K4 = list(itertools.combinations(range(4), 2))
    r1, a = registro(K4, cota_emparejamiento)
    r2, b = registro(K4, cota_lp)
    fig, axs = plt.subplots(1, 2, figsize=(17, 7.2), gridspec_kw=dict(width_ratios=[len(r1), len(r2)]))
    dibujar(axs[0], r1, f"Cota del emparejamiento maximal: {a[2]} nodos")
    dibujar(axs[1], r2, f"Cota de la relajación lineal (con techo): {b[2]} nodos")
    fig.suptitle("Branch and bound sobre $K_4$ (aristas 01, 02, 03, 12, 13, 23). Cada nodo: |S| + cota, "
                 "comparado con el mejor visto.  Óptimo = 3. Distinto solo en el nodo S = {1}: "
                 "queda un triángulo, el emparejamiento da 1 y el LP da techo(3/2) = 2", y=1.0, fontsize=11.5)
    fig.savefig(os.path.join(AQUI, "fig-08-1-arboles-k4.png"))
    plt.close(fig)


def fig_cota_falsa():
    E = [(0, 1), (1, 2), (3, 4)]
    r1, a = registro(E, cota_mala_doble)
    r2, b = registro(E, cota_emparejamiento)
    fig, axs = plt.subplots(1, 2, figsize=(15, 6.2), gridspec_kw=dict(width_ratios=[len(r1), len(r2)]))
    dibujar(axs[0], r1, f"Cota FALSA 2|M|: devuelve {a[0]} (el óptimo es 2)")
    dibujar(axs[1], r2, f"Cota correcta |M|: devuelve {b[0]}")
    fig.suptitle("Error plantado: grafo con aristas 01, 12, 34.  Con 2|M| el nodo S = {1} se poda "
                 "(1+2 ≥ 3) y con él se pierde {1,3}", y=1.0, fontsize=11.5)
    fig.savefig(os.path.join(AQUI, "fig-08-2-cota-falsa.png"))
    plt.close(fig)


# ---------------------------------------------------------------- experimentos -----
def cargar():
    return json.load(open(os.path.join(AQUI, "datos_08.json")))


def serie(datos, fam, variante, campo):
    xs, ys = [], []
    for clave, c in datos.items():
        f, n = clave.split("|")
        if f == fam and variante in c["resultados"]:
            xs.append(int(n)); ys.append(statistics.mean(c["resultados"][variante][campo]))
    o = sorted(zip(xs, ys))
    return [a for a, _ in o], [b for _, b in o]


NOMBRE_FAM = {"ralo": "G(n, p), grado medio ≈ 3", "medio": "G(n, 0,2)", "arbol": "árboles al azar"}


def fig_curvas(campo, archivo, ylabel, titulo):
    d = cargar()
    fig, axs = plt.subplots(1, 3, figsize=(15.5, 4.3), sharey=(campo == "nodos"))
    for ax, fam in zip(axs, ("ralo", "medio", "arbol")):
        for v in ("cero", "emparejamiento", "LP"):
            xs, ys = serie(d, fam, v, campo)
            if xs:
                ax.plot(xs, ys, "o-", color=COLOR[v], label=ETIQ[v])
        ax.set_yscale("log"); ax.set_xlabel("n (vértices)"); ax.grid(alpha=.3, which="both")
        ax.set_title(NOMBRE_FAM[fam])
    axs[0].set_ylabel(ylabel); axs[0].legend(fontsize=9)
    fig.suptitle(titulo, y=1.03, fontsize=12)
    fig.savefig(os.path.join(AQUI, archivo))
    plt.close(fig)


def fig_p4():
    d = cargar()
    fig, axs = plt.subplots(1, 2, figsize=(13, 4.4))
    for campo, ax, yl in (("nodos", axs[0], "nodos visitados"), ("tiempos", axs[1], "tiempo (s)")):
        for v in ("cero", "emparejamiento", "LP"):
            xs, ys = serie(d, "p4", v, campo)
            if xs:
                ax.plot([4 * x for x in xs], ys, "o-", color=COLOR[v], label=ETIQ[v], ms=4)
        ax.set_yscale("log"); ax.set_xlabel("n = 4c vértices"); ax.set_ylabel(yl); ax.grid(alpha=.3, which="both")
    xe, te = serie(d, "p4", "emparejamiento", "tiempos")
    xl, tl = serie(d, "p4", "LP", "tiempos")
    cruce = next(c for c, a, b in zip(xe, te, tl) if b < a)
    axs[1].axvline(4 * cruce, color="black", ls="--", lw=1)
    axs[1].text(4 * cruce + 1.5, 2.5e-4, f"empatan hacia c = {cruce}\n(n = {4 * cruce}); desde ahí\ngana el LP", ha="left", fontsize=9.5)
    axs[0].legend(fontsize=9)
    fig.suptitle("c copias disjuntas de $P_4$ con la arista del medio primero: el emparejamiento maximal da la mitad "
                 "del óptimo y el LP lo da exacto", y=1.03, fontsize=11.5)
    fig.savefig(os.path.join(AQUI, "fig-08-5-p4.png"))
    plt.close(fig)


def fig_equilibrio():
    d = cargar()
    fig, ax = plt.subplots(figsize=(9, 5))
    colores = {"ralo": "#2b6cb0", "medio": "#805ad5", "arbol": "#2f855a", "p4": ROJO}
    nombres = {**NOMBRE_FAM, "p4": "copias de $P_4$"}
    for fam in ("ralo", "medio", "arbol", "p4"):
        xn_e, n_e = serie(d, fam, "emparejamiento", "nodos")
        _, n_l = serie(d, fam, "LP", "nodos")
        _, t_e = serie(d, fam, "emparejamiento", "tiempos")
        _, t_l = serie(d, fam, "LP", "tiempos")
        xs = [(4 * x if fam == "p4" else x) for x in xn_e]
        ganancia = [a / b for a, b in zip(n_e, n_l)]                         # cuántos nodos menos
        costo = [(tl / nl) / (te / ne) for tl, nl, te, ne in zip(t_l, n_l, t_e, n_e)]   # cuánto más cuesta cada nodo
        if fam == "p4":                                                       # solo desde c = 6, donde ya hay tiempos medibles
            k = [i for i, x in enumerate(xn_e) if x >= 6]
            xs, ganancia, costo = [xs[i] for i in k], [ganancia[i] for i in k], [costo[i] for i in k]
        ax.plot(xs, ganancia, "o-", color=colores[fam], label=f"{nombres[fam]}: nodos menos (×)")
        ax.plot(xs, costo, "s--", color=colores[fam], alpha=.7, label=f"{nombres[fam]}: costo por nodo (×)")
    ax.set_yscale("log"); ax.set_xlabel("n (vértices)"); ax.grid(alpha=.3, which="both")
    ax.set_ylabel("factor LP / emparejamiento")
    ax.legend(fontsize=7.8, ncol=2, loc="lower right")
    ax.set_title("El LP compensa cuando la línea continua (nodos que se ahorra)\nqueda por encima de la discontinua (lo que cuesta cada nodo)")
    fig.savefig(os.path.join(AQUI, "fig-08-6-equilibrio.png"))
    plt.close(fig)


if __name__ == "__main__":
    for f in (fig_arboles_k4, fig_cota_falsa):
        f(); print("ok", f.__name__)
    if os.path.exists(os.path.join(AQUI, "datos_08.json")):
        fig_curvas("nodos", "fig-08-3-nodos.png", "nodos visitados (media de 8 instancias; 4 en n=30 medio)",
                   "Nodos visitados según la cota (escala logarítmica)")
        fig_curvas("tiempos", "fig-08-4-tiempos.png", "segundos (media)", "Tiempo de pared según la cota (escala logarítmica)")
        fig_p4(); fig_equilibrio()
        print("ok curvas")
