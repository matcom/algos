"""Ejercicio 3 (tema 2, clase 5): todas las bases miden lo mismo, y todos los
independientes maximales dentro de un X también.

Usa la enumeración del capítulo (§6) de los 167 sistemas de independencia sobre 4
elementos: en los 68 matroides, para todo X, los independientes maximales dentro de X
tienen el mismo tamaño; en los 99 que no son matroides, hay algún X donde no. Ejemplo
gráfico con el grafo de la §4 y contraejemplo con los emparejamientos del camino P4.
"""
import builtins
import itertools
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

_SALIDA = []


def print(*a, **k):                      # imprime y guarda en salida.txt
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: azul y naranja = dos independientes maximales distintos, gris = fuera de X,
# negro fino = en X pero no elegida, verde = matroide, rojo = no matroide.
AZUL, NARANJA, GRIS, VERDE, ROJO = "#2f6fdd", "#e08a1e", "#dde3ea", "#2e9e5b", "#d64545"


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


def es_emparejamiento(aristas):
    extremos = [x for e in aristas for x in e]
    return len(extremos) == len(set(extremos))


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


# --- lo del ejercicio ----------------------------------------------------------------
def maximales_en(I, X):
    """Los independientes contenidos en X que no se pueden agrandar dentro de X."""
    dentro = [A for A in I if A <= X]
    return [A for A in dentro if not any(A | {e} in I for e in X - A)]


def tamanos_iguales_en_todo_X(I, E):
    for r in range(len(E) + 1):
        for X in itertools.combinations(E, r):
            X = frozenset(X)
            if len({len(A) for A in maximales_en(I, X)}) > 1:
                return False, X
    return True, None


def barrido():
    U, sistemas = sistemas_sobre_4()
    cuenta = {(True, True): 0, (True, False): 0, (False, True): 0, (False, False): 0}
    bases_iguales_no_matroide = 0
    for I in sistemas:
        m = es_matroide(I)
        p, _ = tamanos_iguales_en_todo_X(I, U)
        cuenta[(m, p)] += 1
        if not m and len({len(A) for A in maximales_en(I, frozenset(U))}) == 1:
            bases_iguales_no_matroide += 1
    return len(sistemas), cuenta, bases_iguales_no_matroide


G6 = [(0, 1), (1, 2), (0, 3), (1, 4), (2, 5), (3, 4), (4, 5), (0, 4), (1, 5)]
POS6 = {0: (0, 0), 1: (1.6, 0), 2: (3.2, 0), 3: (0, 1.6), 4: (1.6, 1.6), 5: (3.2, 1.6)}
X6 = frozenset([(0, 1), (0, 3), (3, 4), (0, 4), (1, 4), (2, 5)])
P4 = [("a", "b"), ("b", "c"), ("c", "d")]


def dibujar(ax, pos, E, X, S, color, titulo):
    for e in E:
        (x1, y1), (x2, y2) = pos[e[0]], pos[e[1]]
        if e in S:
            ax.plot([x1, x2], [y1, y2], color=color, lw=5, zorder=1, solid_capstyle="round")
        elif e in X:
            ax.plot([x1, x2], [y1, y2], color="#333", lw=1.5, ls="--", zorder=1)
        else:
            ax.plot([x1, x2], [y1, y2], color=GRIS, lw=1.5, zorder=0)
    for v, (x, y) in pos.items():
        ax.add_patch(plt.Circle((x, y), .2, color="#333", zorder=2))
        ax.text(x, y, str(v), color="white", ha="center", va="center", zorder=3, fontsize=9)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(titulo, fontsize=10)


def fig1():
    I = familia(G6, es_bosque)
    M = sorted(maximales_en(I, X6), key=lambda A: sorted(A))
    a, b = M[0], M[-1]
    fig, axs = plt.subplots(1, 3, figsize=(13, 3.6))
    dibujar(axs[0], POS6, G6, X6, set(), "#333", "X: las 6 aristas punteadas")
    dibujar(axs[1], POS6, G6, X6, a, AZUL, f"un bosque maximal dentro de X: {len(a)} aristas")
    dibujar(axs[2], POS6, G6, X6, b, NARANJA, f"otro bosque maximal dentro de X: {len(b)} aristas")
    for ax in axs:
        ax.set_xlim(-.4, 3.6)
        ax.set_ylim(-.4, 2.0)
    fig.suptitle(f"Matroide gráfico: los {len(M)} bosques maximales dentro de X miden todos "
                 f"{len(a)} = 6 vértices − 2 componentes de X", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_maximales_en_X.png"), dpi=130)
    plt.close(fig)
    return len(M), {len(A) for A in M}


def fig2():
    I = familia(P4, es_emparejamiento)
    M = maximales_en(I, frozenset(P4))
    pos = {"a": (0, 0), "b": (1.3, 0), "c": (2.6, 0), "d": (3.9, 0)}
    fig, axs = plt.subplots(1, 2, figsize=(10, 2.3))
    a = next(A for A in M if len(A) == 1)
    b = next(A for A in M if len(A) == 2)
    dibujar(axs[0], pos, P4, set(P4), a, AZUL, "emparejamiento maximal de tamaño 1")
    dibujar(axs[1], pos, P4, set(P4), b, NARANJA, "emparejamiento maximal de tamaño 2")
    for ax in axs:
        ax.set_xlim(-.4, 4.3)
        ax.set_ylim(-.5, .5)
    fig.suptitle("Sin (I3) las bases pueden medir distinto: emparejamientos del camino P4",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_sin_intercambio.png"), dpi=130)
    plt.close(fig)
    return sorted(len(A) for A in M)


def fig3(total, cuenta):
    fig, ax = plt.subplots(figsize=(7.5, 3.6))
    etiquetas = ["matroide y\ntamaños iguales", "matroide y\ntamaños distintos",
                 "no matroide y\ntamaños iguales", "no matroide y\ntamaños distintos"]
    claves = [(True, True), (True, False), (False, True), (False, False)]
    vals = [cuenta[c] for c in claves]
    ax.bar(etiquetas, vals, color=[VERDE, ROJO, ROJO, VERDE])
    for i, v in enumerate(vals):
        ax.text(i, v + 1.5, str(v), ha="center")
    ax.set_ylabel("sistemas de independencia")
    ax.set_title(f"Los {total} sistemas sobre 4 elementos: 'para todo X, los maximales en X "
                 "miden igual'\nocurre exactamente en los matroides", fontsize=10)
    ax.tick_params(axis="x", labelsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_todos_los_sistemas.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    total, cuenta, bases_iguales = barrido()
    print("sistemas de independencia sobre 4 elementos:", total)
    print("  matroides, con tamaños iguales en todo X:", cuenta[(True, True)])
    print("  matroides, con algún X de tamaños distintos:", cuenta[(True, False)])
    print("  no matroides, con tamaños iguales en todo X:", cuenta[(False, True)])
    print("  no matroides, con algún X de tamaños distintos:", cuenta[(False, False)])
    print("  no matroides cuyas bases (X = E) miden todas lo mismo:", bases_iguales)
    nM, tam = fig1()
    print("grafo de la §4, X =", sorted(X6), ": bosques maximales en X:", nM, " tamaños:", tam)
    print("emparejamientos de P4: tamaños de las bases:", fig2())
    fig3(total, cuenta)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
