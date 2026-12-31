"""Ejercicio 9 (tema 2, clase 5): el matroide transversal.

X ⊆ L es independiente si algún emparejamiento cubre X. Se comprueba (I3) por fuerza
bruta en bipartitos al azar, y se implementa el intercambio de la demostración: en la
diferencia simétrica de M_X y M_Y se busca un camino con más aristas de M_Y, y se
alterna. Se verifica que el vértice ganado está en Y \\ X y que el nuevo emparejamiento
cubre X ∪ {l}.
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

# Paleta: azul = M_X, naranja = M_Y, verde = el nuevo emparejamiento,
# gris = aristas no usadas, morado = el vértice ganado.
AZUL, NARANJA, VERDE, GRIS, MORADO = "#2f6fdd", "#e08a1e", "#2e9e5b", "#c9d1da", "#8e44ad"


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


# --- transversal --------------------------------------------------------------------
def emparejamiento_que_cubre(X, aristas):
    """Un emparejamiento con exactamente una arista por vértice de X, o None
    (fuerza bruta: a cada l de X un vecino distinto)."""
    X = sorted(X)
    vecinos = [[r for (l, r) in aristas if l == x] for x in X]
    for elec in itertools.product(*vecinos):
        if len(set(elec)) == len(elec):
            return {(x, r) for x, r in zip(X, elec)}
    return None


def cubrible(aristas):
    return lambda X: emparejamiento_que_cubre(X, aristas) is not None


def intercambio(MX, MY):
    """Demostración: componente de MX Δ MY con más aristas de MY; alterna sobre ella.
    Devuelve (l, nuevo emparejamiento, el camino)."""
    dif = MX ^ MY
    ady = {}
    for (l, r) in dif:
        ady.setdefault(("L", l), []).append((("R", r), (l, r)))
        ady.setdefault(("R", r), []).append((("L", l), (l, r)))
    vistos = set()
    for inicio in ady:
        if inicio in vistos:
            continue
        pila, comp_v, comp_e = [inicio], set(), set()
        while pila:
            v = pila.pop()
            if v in comp_v:
                continue
            comp_v.add(v)
            for w, e in ady[v]:
                comp_e.add(e)
                pila.append(w)
        vistos |= comp_v
        if len(comp_e & MY) > len(comp_e & MX):
            nuevo = MX ^ comp_e
            extremos_L = [v[1] for v in comp_v if v[0] == "L" and len(ady[v]) == 1]
            l = [x for x in extremos_L if x not in {a for a, _ in MX}]
            assert len(l) == 1
            return l[0], nuevo, comp_e
    raise AssertionError("no hay componente con más aristas de M_Y")


def es_emp(M):
    ls = [l for l, _ in M]
    rs = [r for _, r in M]
    return len(ls) == len(set(ls)) and len(rs) == len(set(rs))


def comprobar(N=400, semilla=9):
    rng = random.Random(semilla)
    pares = 0
    for _ in range(N):
        nl, nr = rng.randint(1, 5), rng.randint(1, 5)
        aristas = [(l, r) for l in range(nl) for r in range(nr) if rng.random() < .45]
        L = list(range(nl))
        I = familia(L, cubrible(aristas))
        assert es_matroide(I)
        for X in I:
            for Y in I:
                if len(X) < len(Y):
                    MX = emparejamiento_que_cubre(X, aristas)
                    MY = emparejamiento_que_cubre(Y, aristas)
                    l, nuevo, _ = intercambio(MX, MY)
                    assert l in Y - X and es_emp(nuevo) and nuevo <= set(aristas)
                    assert {a for a, _ in nuevo} == set(X) | {l}
                    pares += 1
    return N, pares


def goloso_transversal(N=300, semilla=19):
    """Pesos en los vértices de L: el goloso da el máximo (Teorema 1)."""
    rng = random.Random(semilla)
    for _ in range(N):
        nl, nr = rng.randint(1, 5), rng.randint(1, 4)
        aristas = [(l, r) for l in range(nl) for r in range(nr) if rng.random() < .45]
        L = list(range(nl))
        w = {l: rng.randint(0, 9) for l in L}
        ind = cubrible(aristas)
        assert peso(goloso(L, w, ind), w) == optimo(L, w, ind)
    return N


# Ejemplo de la figura
L_EJ = ["l1", "l2", "l3", "l4", "l5"]
R_EJ = ["r1", "r2", "r3", "r4", "r5"]
MX_EJ = {("l1", "r1"), ("l2", "r2"), ("l4", "r4"), ("l5", "r5")}
MY_EJ = {("l1", "r2"), ("l2", "r3"), ("l3", "r1"), ("l4", "r5"), ("l5", "r4")}
EXTRA_EJ = {("l3", "r3"), ("l5", "r3")}
ARISTAS_EJ = MX_EJ | MY_EJ | EXTRA_EJ
POS = {**{l: (0, -i) for i, l in enumerate(L_EJ)}, **{r: (3, -i) for i, r in enumerate(R_EJ)}}


def dibujar(ax, aristas_color, titulo, ganado=None):
    for (l, r) in ARISTAS_EJ:
        c, lw = aristas_color.get((l, r), (GRIS, 1.2))
        (x1, y1), (x2, y2) = POS[l], POS[r]
        ax.plot([x1, x2], [y1, y2], color=c, lw=lw, zorder=1)
    for v, (x, y) in POS.items():
        col = MORADO if v == ganado else "#333"
        ax.add_patch(plt.Circle((x, y), .22, color=col, zorder=2))
        ax.text(x, y, v, color="white", ha="center", va="center", fontsize=8, zorder=3)
    ax.text(0, .6, "L", ha="center", fontsize=11)
    ax.text(3, .6, "R", ha="center", fontsize=11)
    ax.set_xlim(-.6, 3.6)
    ax.set_ylim(-4.6, 1.0)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(titulo, fontsize=10)


def fig1():
    fig, axs = plt.subplots(1, 2, figsize=(8, 4.6))
    dibujar(axs[0], {e: (AZUL, 4) for e in MX_EJ}, "M_X cubre X = {l1, l2, l4, l5}")
    dibujar(axs[1], {e: (NARANJA, 4) for e in MY_EJ}, "M_Y cubre Y = {l1, ..., l5}")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_dos_emparejamientos.png"), dpi=130)
    plt.close(fig)


def fig2(l, nuevo, camino):
    fig, axs = plt.subplots(1, 2, figsize=(8, 4.6))
    col = {}
    for e in MX_EJ ^ MY_EJ:
        en_camino = e in camino
        col[e] = (AZUL if e in MX_EJ else NARANJA, 4 if en_camino else 2)
    dibujar(axs[0], col, "M_X Δ M_Y: un ciclo (l4, l5: fino)\ny un camino con 3 de M_Y "
                         "y 2 de M_X (grueso)")
    dibujar(axs[1], {e: (VERDE, 4) for e in nuevo},
            f"M_X Δ camino: cubre X ∪ {{{l}}}", ganado=l)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_diferencia_simetrica.png"), dpi=130)
    plt.close(fig)


def fig3(n, pares, ng):
    fig, ax = plt.subplots(figsize=(8, 2.8))
    ax.axis("off")
    filas = [["bipartitos al azar (hasta 5 + 5 vértices): la familia es un matroide",
              f"{n} de {n}"],
             ["pares X, Y con |X| < |Y|: el intercambio da l ∈ Y \\ X y cubre X ∪ {l}",
              f"{pares} de {pares}"],
             ["pesos en L: el goloso da el óptimo", f"{ng} de {ng}"]]
    t = ax.table(cellText=filas, colLabels=["comprobación (con assert)", "resultado"],
                 loc="center", colWidths=[.78, .18])
    t.auto_set_font_size(False)
    t.set_fontsize(9)
    t.scale(1, 1.6)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_comprobaciones.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    l, nuevo, camino = intercambio(MX_EJ, MY_EJ)
    print("ejemplo: M_X =", sorted(MX_EJ), " M_Y =", sorted(MY_EJ))
    print("  componente usada:", sorted(camino), " de M_Y:", len(camino & MY_EJ),
          " de M_X:", len(camino & MX_EJ))
    print("  vértice ganado:", l, " nuevo emparejamiento:", sorted(nuevo))
    n, pares = comprobar()
    print("bipartitos al azar:", n, "; todos dan matroide; pares X, Y comprobados:", pares)
    ng = goloso_transversal()
    print("goloso con pesos en L = óptimo en", ng, "instancias")
    fig1(); fig2(l, nuevo, camino); fig3(n, pares, ng)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
