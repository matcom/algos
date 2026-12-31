"""Ejercicio 4 (tema 2, clase 5): el matroide dual.

I* = {X : E \\ X contiene una base}. Se comprueba en los 68 matroides sobre 4 elementos
y en matroides gráficos de grafos al azar que I* es un matroide, que sus bases son los
complementos de las bases, que r* = |E| - r y que el dual del dual es el original. En
grafos conexos, las bases del dual son los complementos de los árboles generadores, y
los independientes del dual son los conjuntos cuya eliminación deja el grafo conexo.
En el diamante, que es plano, se compara con los árboles de su grafo dual.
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

# Paleta: azul = árbol generador (base), rojo = su complemento (base del dual),
# verde = vértices / aristas del grafo dual, gris = resto.
AZUL, ROJO, VERDE, GRIS = "#2f6fdd", "#d64545", "#2e9e5b", "#c9d1da"


# --- código del capítulo -----------------------------------------------------------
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


def sistemas_sobre_4():
    U = [0, 1, 2, 3]
    no_vacios = [frozenset(C) for r in range(1, 5) for C in itertools.combinations(U, r)]
    sistemas = []
    for mascara in range(1 << len(no_vacios)):
        I = {frozenset()} | {X for j, X in enumerate(no_vacios) if mascara >> j & 1}
        if all(X - {x} in I for X in I for x in X):
            sistemas.append(I)
    return U, sistemas


# --- el dual ----------------------------------------------------------------------------
def bases(I):
    return {A for A in I if not any(A < B for B in I)}


def dual(E, I):
    E = frozenset(E)
    Bs = bases(I)
    return {frozenset(X) for r in range(len(E) + 1) for X in itertools.combinations(E, r)
            if any(B <= E - frozenset(X) for B in Bs)}


def comprobar_dual(E, I):
    E = frozenset(E)
    D = dual(E, I)
    assert es_matroide(D)
    assert bases(D) == {E - B for B in bases(I)}
    r = len(next(iter(bases(I))))
    assert len(next(iter(bases(D)))) == len(E) - r
    assert dual(E, D) == I
    return D


def conexo(n, aristas):
    padre = list(range(n))

    def f(x):
        while padre[x] != x:
            x = padre[x]
        return x
    comps = n
    for u, v in aristas:
        a, b = f(u), f(v)
        if a != b:
            padre[a] = b
            comps -= 1
    return comps == 1


def grafos_al_azar(N=300, semilla=0):
    rng = random.Random(semilla)
    hechos = 0
    while hechos < N:
        n = rng.randint(2, 5)
        E = [(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < .7]
        if rng.random() < .3 and E:
            E.append(E[0])                       # una arista paralela
        E = [(u, v, i) for i, (u, v) in enumerate(E)]    # aristas con nombre
        if not conexo(n, [(u, v) for u, v, _ in E]) or len(E) > 8:
            continue
        I = familia(E, lambda S: es_bosque([(u, v) for u, v, _ in S]))
        D = comprobar_dual(E, I)
        # independientes del dual = quitarlos deja el grafo conexo
        for X in itertools.chain.from_iterable(itertools.combinations(E, r)
                                               for r in range(len(E) + 1)):
            resto = [(u, v) for u, v, i in E if (u, v, i) not in X]
            assert (frozenset(X) in D) == conexo(n, resto)
        hechos += 1
    return N


# Diamante y su dual plano
D_ARISTAS = [("a", "b"), ("b", "c"), ("c", "d"), ("d", "a"), ("a", "c")]
POS_D = {"a": (0, 0), "b": (2, 0), "c": (2, 2), "d": (0, 2)}
# caras: F1 = triángulo abc, F2 = triángulo acd, F0 = la exterior
DUAL_DE = {("a", "b"): ("F1", "F0"), ("b", "c"): ("F1", "F0"), ("c", "d"): ("F2", "F0"),
           ("d", "a"): ("F2", "F0"), ("a", "c"): ("F1", "F2")}
POS_F = {"F1": (1.45, .55), "F2": (.55, 1.45), "F0": (3.0, 3.0)}


def diamante():
    arboles = [frozenset(T) for T in itertools.combinations(D_ARISTAS, 3) if es_bosque(T)]
    E = frozenset(D_ARISTAS)
    cotrees = {E - T for T in arboles}
    # árboles del dual plano: 2 aristas sin ciclo entre las 3 caras (multigrafo)
    arboles_dual = set()
    for S in itertools.combinations(D_ARISTAS, 2):
        u1, v1 = DUAL_DE[S[0]]
        u2, v2 = DUAL_DE[S[1]]
        if {u1, v1} != {u2, v2}:                  # dos aristas paralelas formarían ciclo
            arboles_dual.add(frozenset(S))
    return arboles, cotrees, arboles_dual


def dibujar_diamante(ax, rojas, azules, titulo, con_dual=False):
    for e in D_ARISTAS:
        (x1, y1), (x2, y2) = POS_D[e[0]], POS_D[e[1]]
        c = AZUL if e in azules else ROJO if e in rojas else GRIS
        ax.plot([x1, x2], [y1, y2], color=c, lw=5 if c != GRIS else 2, zorder=1)
        ax.text((x1 + x2) / 2 + .12, (y1 + y2) / 2 - .2, f"{e[0]}{e[1]}", fontsize=8)
    for v, (x, y) in POS_D.items():
        ax.add_patch(plt.Circle((x, y), .2, color="#333", zorder=3))
        ax.text(x, y, v, color="white", ha="center", va="center", zorder=4)
    if con_dual:
        for e, (f, g) in DUAL_DE.items():
            (x1, y1), (x2, y2) = POS_F[f], POS_F[g]
            mx = (POS_D[e[0]][0] + POS_D[e[1]][0]) / 2
            my = (POS_D[e[0]][1] + POS_D[e[1]][1]) / 2
            ax.plot([x1, mx, x2], [y1, my, y2], color=VERDE, lw=3 if e in rojas else 1,
                    ls="-" if e in rojas else ":", zorder=2)
        for f, (x, y) in POS_F.items():
            ax.add_patch(plt.Circle((x, y), .2, color=VERDE, zorder=3))
            ax.text(x, y, f, color="white", ha="center", va="center", fontsize=7, zorder=4)
    ax.set_xlim(-.5, 3.5)
    ax.set_ylim(-.5, 3.5)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(titulo, fontsize=10)


def fig1(arboles):
    E = frozenset(D_ARISTAS)
    fig, axs = plt.subplots(2, 4, figsize=(13, 6.6))
    for ax, T in zip(axs.flat, sorted(arboles, key=lambda T: sorted(T))):
        dibujar_diamante(ax, E - T, T, "árbol (azul) / complemento (rojo)")
    fig.suptitle("Los 8 árboles generadores del diamante y sus complementos: los "
                 "complementos son las bases del dual (2 aristas cada uno)", fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_arboles_y_complementos.png"), dpi=130)
    plt.close(fig)


def fig2(arboles):
    E = frozenset(D_ARISTAS)
    T = sorted(arboles, key=lambda T: sorted(T))[0]
    fig, ax = plt.subplots(figsize=(5.5, 5.5))
    dibujar_diamante(ax, E - T, T, "Diamante (negro) y su dual plano (verde):\nel complemento"
                     " rojo del árbol azul cruza\nun árbol del dual (verde grueso)", True)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_dual_plano.png"), dpi=130)
    plt.close(fig)


def fig3(filas):
    fig, ax = plt.subplots(figsize=(8, 3.4))
    ax.axis("off")
    tabla = ax.table(cellText=[[a, str(b)] for a, b in filas],
                     colLabels=["comprobación", "resultado"], loc="center",
                     colWidths=[.75, .2])
    tabla.auto_set_font_size(False)
    tabla.set_fontsize(9)
    tabla.scale(1, 1.5)
    ax.set_title("Comprobaciones del dual (todas con assert)", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_comprobaciones.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    U, sistemas = sistemas_sobre_4()
    matroides = [I for I in sistemas if es_matroide(I)]
    for I in matroides:
        comprobar_dual(U, I)
    print("matroides sobre 4 elementos:", len(matroides),
          "; en todos: I* es matroide, bases* = complementos, r* = 4 - r, (I*)* = I")
    autoduales = sum(dual(U, I) == I for I in matroides)
    print("  de ellos, iguales a su dual:", autoduales)
    no_m = [I for I in sistemas if not es_matroide(I)]
    dual_no_matroide = sum(not es_matroide(dual(U, I)) for I in no_m)
    print("sistemas que no son matroides:", len(no_m), "; su I* no es matroide en",
          dual_no_matroide)
    print("matroides gráficos de grafos conexos al azar comprobados (con paralelas):",
          grafos_al_azar())
    arboles, cotrees, arboles_dual = diamante()
    print("diamante: árboles generadores", len(arboles), "; complementos de 2 aristas:",
          sorted(sorted(c) for c in cotrees))
    print("  complementos de árboles = árboles del dual plano:", cotrees == arboles_dual)
    filas = [("matroides sobre 4 elementos: I* es matroide", f"{len(matroides)} de {len(matroides)}"),
             ("bases de I* = complementos de las bases", "sí, en todos"),
             ("rango del dual = |E| − rango", "sí, en todos"),
             ("dual del dual = original", "sí, en todos"),
             ("gráficos conexos al azar: independiente del dual ⇔ G − X conexo", "300 grafos"),
             ("diamante: complementos de árboles = árboles del dual plano", "sí" if cotrees == arboles_dual else "no"),
             (f"no matroides (99): I* deja de ser matroide", f"{dual_no_matroide} de {len(no_m)}")]
    fig1(arboles); fig2(arboles); fig3(filas)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
