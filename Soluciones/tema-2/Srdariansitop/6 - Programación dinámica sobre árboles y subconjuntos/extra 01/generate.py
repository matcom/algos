"""Ejercicio 1 (tema 2, clase 6): traza de tom y no en un árbol de 9 vértices.

Usa `hijos_de`, `conjunto_independiente`, `reconstruir`, `fuerza_bruta` y `dp_con_error`
del capítulo (§2, §3, §5) e imprime cada valor, el conjunto óptimo y lo que devuelve la
variante con error.
"""
import builtins
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

_SALIDA = []


def print(*a, **k):                      # imprime y guarda en salida.txt
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: verde = en el conjunto óptimo, gris = fuera, naranja = vértice que se está
# calculando, rojo = valor distinto en la variante con error, azul = valores ya hechos.
VERDE, GRIS, NARANJA, ROJO, AZUL = "#2e9e5b", "#9aa5b1", "#e08a1e", "#d64545", "#2f6fdd"

PADRE = [-1, 0, 0, 1, 1, 3, 4, 5, 7]
W = [7, 4, 2, 8, 1, 7, 7, 1, 8]


# --- código del capítulo -----------------------------------------------------------
def hijos_de(padre):
    hijos = [[] for _ in padre]
    for v in range(1, len(padre)):
        hijos[padre[v]].append(v)
    return hijos


def fuerza_bruta(padre, w):
    n, mejor = len(padre), 0
    for m in range(1 << n):
        if any(m >> v & 1 and m >> padre[v] & 1 for v in range(1, n)):
            continue
        mejor = max(mejor, sum(w[v] for v in range(n) if m >> v & 1))
    return mejor


def conjunto_independiente(padre, w):
    hijos = hijos_de(padre)
    tom, no = [0] * len(padre), [0] * len(padre)
    for v in reversed(range(len(padre))):
        tom[v] = w[v] + sum(no[c] for c in hijos[v])
        no[v] = sum(max(tom[c], no[c]) for c in hijos[v])
    return tom, no


def reconstruir(padre, tom, no):
    dentro = set()
    for v in range(len(padre)):
        libre = v == 0 or padre[v] not in dentro
        if libre and tom[v] > no[v]:
            dentro.add(v)
    return dentro


def tablas_con_error(p, ws):
    hijos = hijos_de(p)
    t, n_ = [0] * len(p), [0] * len(p)
    for v in reversed(range(len(p))):
        t[v] = ws[v] + sum(n_[c] for c in hijos[v])
        n_[v] = sum(t[c] for c in hijos[v])       # el error: el hijo no queda libre
    return t, n_


def dp_con_error(p, ws):
    t, n_ = tablas_con_error(p, ws)
    return max(t[0], n_[0])


# --- dibujo --------------------------------------------------------------------------
def posiciones(padre):
    hijos = hijos_de(padre)
    pos, siguiente = {}, [0]

    def ubicar(v, prof):
        if not hijos[v]:
            pos[v] = (1.7 * siguiente[0], -prof)
            siguiente[0] += 1
        else:
            for c in hijos[v]:
                ubicar(c, prof + 1)
            xs = [pos[c][0] for c in hijos[v]]
            pos[v] = (sum(xs) / len(xs), -prof)
    ubicar(0, 0)
    return pos


POS = posiciones(PADRE)


def dibujar(ax, etiquetas, colores, titulo, bordes=None):
    for v in range(1, len(PADRE)):
        (x1, y1), (x2, y2) = POS[v], POS[PADRE[v]]
        ax.plot([x1, x2], [y1, y2], color="#bbb", lw=1.5, zorder=1)
    for v, (x, y) in POS.items():
        ax.add_patch(plt.Circle((x, y), .26, color=colores.get(v, GRIS), zorder=2,
                                ec=(bordes or {}).get(v, "none"), lw=3))
        ax.text(x, y, f"{v}\nw={W[v]}", ha="center", va="center", color="white",
                fontsize=7, zorder=3)
        if v in etiquetas:
            ax.text(x + .32, y, etiquetas[v][0], ha="left", va="center", fontsize=8,
                    color=etiquetas[v][1])
    ax.set_xlim(-.6, max(p[0] for p in POS.values()) + 1.6)
    ax.set_ylim(min(p[1] for p in POS.values()) - .6, .6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(titulo, fontsize=10)


def fig1(tom, no, S):
    fig, ax = plt.subplots(figsize=(6.5, 6.5))
    dibujar(ax, {v: (f"{tom[v]} | {no[v]}", "#222") for v in POS},
            {v: VERDE for v in S},
            f"tom | no de cada vértice; en verde el conjunto óptimo,\n"
            f"peso {sum(W[v] for v in S)} = max(tom(0), no(0)) = max({tom[0]}, {no[0]})")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_tom_no.png"), dpi=130)
    plt.close(fig)


def fig2(tom, no):
    orden = list(reversed(range(len(PADRE))))
    fig, ax = plt.subplots(figsize=(6.5, 6.5))
    hijos = hijos_de(PADRE)

    def cuadro(q):
        q = min(q, len(orden) - 1)
        ax.clear()
        hechos = orden[:q + 1]
        v = orden[q]
        et = {u: (f"{tom[u]} | {no[u]}", AZUL if u != v else NARANJA) for u in hechos}
        dibujar(ax, et, {u: AZUL for u in hechos[:-1]} | {v: NARANJA},
                f"vértice {v}: tom = {W[v]}" +
                "".join(f" + {no[c]}" for c in hijos[v]) + f" = {tom[v]};  no = " +
                (" + ".join(f"max({tom[c]},{no[c]})" for c in hijos[v]) or "0") +
                f" = {no[v]}")

    anim = FuncAnimation(fig, cuadro, frames=list(range(len(orden))) + [len(orden)] * 2,
                         interval=1200)
    anim.save(os.path.join(OUT, "fig2_de_abajo_arriba.gif"), writer=PillowWriter(fps=.8))
    plt.close(fig)


def fig3(tom, no, te, ne):
    fig, axs = plt.subplots(1, 2, figsize=(11, 6))
    dibujar(axs[0], {v: (f"{tom[v]} | {no[v]}", "#222") for v in POS}, {},
            f"DP correcta: max = {max(tom[0], no[0])}")
    dif = {v for v in POS if (te[v], ne[v]) != (tom[v], no[v])}
    dibujar(axs[1], {v: (f"{te[v]} | {ne[v]}", ROJO if v in dif else "#222") for v in POS},
            {}, f"variante con error (no(v) = Σ tom(c)): max = {max(te[0], ne[0])}",
            bordes={v: ROJO for v in dif})
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_variante_con_error.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    hijos = hijos_de(PADRE)
    tom, no = conjunto_independiente(PADRE, W)
    print("hijos:", {v: hijos[v] for v in range(len(PADRE)) if hijos[v]})
    for v in reversed(range(len(PADRE))):
        print(f"  v = {v} (w = {W[v]}): tom = {tom[v]}, no = {no[v]}")
    S = reconstruir(PADRE, tom, no)
    print("conjunto óptimo:", sorted(S), " peso", sum(W[v] for v in S),
          " fuerza bruta:", fuerza_bruta(PADRE, W))
    empates = [v for v in range(len(PADRE)) if tom[v] == no[v]]
    print("vértices con tom = no:", empates)
    te, ne = tablas_con_error(PADRE, W)
    for v in reversed(range(len(PADRE))):
        print(f"  variante con error, v = {v}: tom = {te[v]}, no = {ne[v]}")
    print("variante con error devuelve:", dp_con_error(PADRE, W))
    fig1(tom, no, S); fig2(tom, no); fig3(tom, no, te, ne)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
