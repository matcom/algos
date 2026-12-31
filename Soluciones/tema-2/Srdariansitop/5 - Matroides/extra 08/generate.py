"""Ejercicio 8 (tema 2, clase 5): las ramificaciones como intersección de dos matroides.

Ramificación = sin ciclos ignorando la dirección (matroide gráfico del grafo sin
dirección) y a lo sumo un arco que entra a cada vértice (partición por la cabeza, cupo 1).
Busca por fuerza bruta el menor número de arcos donde no son un matroide, con y sin
arcos antiparalelos, y mide el goloso contra el óptimo en digrafos al azar.
"""
import builtins
import itertools
import os
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

_SALIDA = []


def print(*a, **k):                      # imprime y guarda en salida.txt
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: azul = A, naranja = B (o lo que toma el goloso), verde = óptimo,
# gris = arcos no elegidos, rojo = conflicto.
AZUL, NARANJA, VERDE, GRIS, ROJO = "#2f6fdd", "#e08a1e", "#2e9e5b", "#9aa5b1", "#d64545"


# --- código del capítulo -----------------------------------------------------------
def goloso(E, w, independiente):
    S = []
    for e in sorted(E, key=lambda e: -w[e]):
        if independiente(S + [e]):
            S.append(e)
    return S


def peso(S, w):
    return sum(w[e] for e in S)


def optimo(E, w, independiente):
    return max(peso(C, w) for r in range(len(E) + 1)
               for C in itertools.combinations(E, r) if independiente(list(C)))


def es_bosque(aristas):
    padre = {}

    def raiz(x):
        while padre.get(x, x) != x:
            x = padre[x]
        return x
    for u, v in aristas:
        a, b = raiz(u), raiz(v)
        if a == b:
            return False
        padre[a] = b
    return True


def familia(E, independiente):
    return {frozenset(C) for r in range(len(E) + 1)
            for C in itertools.combinations(E, r) if independiente(list(C))}


def es_matroide(I):
    if frozenset() not in I:
        return False
    if any(A - {x} not in I for A in I for x in A):
        return False
    return all(any(A | {e} in I for e in B - A)
               for A in I for B in I if len(A) < len(B))


# --- ramificaciones ---------------------------------------------------------------------
# Un arco es (cola, cabeza); no hay arcos repetidos, pero sí puede haber u->v y v->u.
def sin_ciclos(S):
    return es_bosque([(u, v) for u, v in S])


def entra_uno(S):
    cabezas = [v for _, v in S]
    return len(cabezas) == len(set(cabezas))


def es_ramificacion(S):
    return sin_ciclos(S) and entra_uno(S)


def minimo_que_falla(nv, antiparalelos):
    arcos = [(u, v) for u in range(nv) for v in range(nv) if u != v]
    for m in range(0, len(arcos) + 1):
        for E in itertools.combinations(arcos, m):
            if not antiparalelos and any((v, u) in E for u, v in E):
                continue
            if not es_matroide(familia(list(E), es_ramificacion)):
                return m, list(E)
    return None, None


def testigo(E):
    I = familia(E, es_ramificacion)
    for A in sorted(I, key=len):
        for B in I:
            if len(A) < len(B) and not any(A | {e} in I for e in B - A):
                return sorted(A), sorted(B)


def experimento(N=1500, semilla=8):
    rng = random.Random(semilla)
    razones = []
    for _ in range(N):
        nv = rng.randint(2, 4)
        E = [(u, v) for u in range(nv) for v in range(nv) if u != v and rng.random() < .5]
        if not E:
            continue
        w = {e: rng.randint(1, 20) for e in E}
        razones.append(peso(goloso(E, w, es_ramificacion), w) / optimo(E, w, es_ramificacion))
    return razones


# Contraejemplo de 3 arcos
U, V, W_ = "u", "v", "x"
E3 = [("u", "v"), ("x", "v"), ("v", "u")]
POS3 = {"u": (0, 0), "v": (2, 0), "x": (2, 1.6)}
PESOS3 = {("u", "v"): 3, ("x", "v"): 2, ("v", "u"): 2}


def flecha(ax, p, q, color, lw, curva=0.0, texto=None):
    ax.annotate("", xy=q, xytext=p, arrowprops=dict(arrowstyle="-|>", color=color, lw=lw,
                shrinkA=14, shrinkB=14, mutation_scale=18,
                connectionstyle=f"arc3,rad={curva}"))
    if texto:
        mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        dx, dy = q[1] - p[1], p[0] - q[0]
        ax.text(mx + curva * dx * .6, my + curva * dy * .6, texto, ha="center",
                va="center", fontsize=10, bbox=dict(fc="white", ec="none", pad=1))


def dibujar(ax, pos, E, colores, titulo, pesos=None):
    for e in E:
        curva = .35 if (e[1], e[0]) in E else 0
        c = colores.get(e, GRIS)
        flecha(ax, pos[e[0]], pos[e[1]], c, 3.5 if c != GRIS else 1.5, curva,
               str(pesos[e]) if pesos else None)
    for v, (x, y) in pos.items():
        ax.add_patch(plt.Circle((x, y), .2, color="#333", zorder=3))
        ax.text(x, y, v, color="white", ha="center", va="center", zorder=4)
    xs = [p[0] for p in pos.values()]
    ys = [p[1] for p in pos.values()]
    ax.set_xlim(min(xs) - .6, max(xs) + .6)
    ax.set_ylim(min(ys) - .8, max(ys) + .5)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(titulo, fontsize=10)


def fig1():
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.6))
    dibujar(axs[0], POS3, E3, {("u", "v"): AZUL}, "A = {u→v}")
    dibujar(axs[1], POS3, E3, {("x", "v"): NARANJA, ("v", "u"): NARANJA},
            "B = {x→v, v→u}")
    fig.suptitle("x→v entra a v, que ya tiene a u→v;  v→u cierra un ciclo con u→v "
                 "(sin dirección)", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_tres_arcos.png"), dpi=130)
    plt.close(fig)


def fig2():
    G = goloso(E3, PESOS3, es_ramificacion)
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.6))
    dibujar(axs[0], POS3, E3, {e: NARANJA for e in G},
            f"goloso: toma u→v y se bloquea, peso {peso(G, PESOS3)}", PESOS3)
    dibujar(axs[1], POS3, E3, {("x", "v"): VERDE, ("v", "u"): VERDE},
            f"óptimo: x→v y v→u, peso {optimo(E3, PESOS3, es_ramificacion)}", PESOS3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_goloso_falla.png"), dpi=130)
    plt.close(fig)


def fig3(razones):
    fig, ax = plt.subplots(figsize=(7.5, 3.4))
    ax.hist(razones, bins=[.45 + .05 * i for i in range(12)], color=AZUL, edgecolor="white")
    ax.axvline(.5, color=ROJO, ls="--")
    ax.text(.505, ax.get_ylim()[1] * .9, "1/2", color=ROJO)
    ax.set_yscale("log")
    ax.set_xlabel("peso del goloso / peso óptimo")
    ax.set_ylabel("digrafos (escala log)")
    ax.set_title(f"{len(razones)} digrafos al azar (2 a 4 vértices): el goloso a veces falla, "
                 "pero nunca baja de 1/2", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_experimento.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    I3 = familia(E3, es_ramificacion)
    print("digrafo de 3 arcos", E3, "→ ramificaciones:", sorted(sorted(X) for X in I3))
    print("  ¿matroide?", es_matroide(I3))
    print("  ¿bosques sin dirección son matroide?", es_matroide(familia(E3, sin_ciclos)),
          " ¿cabeza con cupo 1 es matroide?", es_matroide(familia(E3, entra_uno)))
    m, E = minimo_que_falla(4, True)
    print("menor número de arcos donde falla (con antiparalelos, hasta 4 vértices):", m, E)
    m2, E2 = minimo_que_falla(4, False)
    print("menor número de arcos donde falla (sin antiparalelos, hasta 4 vértices):", m2, E2,
          " testigo A, B =", testigo(E2))
    print("pesos", PESOS3, " goloso", peso(goloso(E3, PESOS3, es_ramificacion), PESOS3),
          " óptimo", optimo(E3, PESOS3, es_ramificacion))
    r = experimento()
    print("digrafos al azar:", len(r), " goloso < óptimo en", sum(x < 1 for x in r),
          " razón mínima", round(min(r), 3))
    fig1(); fig2(); fig3(r)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
