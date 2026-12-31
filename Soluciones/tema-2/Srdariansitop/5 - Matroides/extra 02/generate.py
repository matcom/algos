"""Ejercicio 2 (tema 2, clase 5): el grafo con menos aristas cuyos emparejamientos no
forman un matroide.

Enumera todos los multigrafos (con lazos y aristas paralelas) con a lo sumo 3 aristas
sobre a lo sumo 6 vértices, clasifica los de 3 aristas por isomorfismo y comprueba con
`es_matroide` del capítulo cuáles fallan. Encuentra pesos donde el goloso falla en el
camino de 3 aristas.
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

# Paleta: rojo = A (el independiente chico), azul = B (el grande), verde = matroide,
# naranja = toma del goloso, gris = resto.
ROJO, AZUL, VERDE, NARANJA, GRIS = "#d64545", "#2f6fdd", "#2e9e5b", "#e08a1e", "#9aa5b1"


# --- código del capítulo (§1, §2 y §4) -------------------------------------------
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


# --- multigrafos con aristas etiquetadas -------------------------------------------
def multigrafos(m, nv):
    """Todas las listas de m aristas (con nombre) sobre nv vértices, con lazos y paralelas."""
    pares = [(u, v) for u in range(nv) for v in range(u, nv)]
    for combo in itertools.combinations_with_replacement(pares, m):
        yield [(u, v, f"e{i}") for i, (u, v) in enumerate(combo)]


def extremos(e):
    return (e[0], e[1])


def es_emp(S):
    xs = [x for e in S for x in extremos(e)]
    return len(xs) == len(set(xs))


def forma_canonica(aristas):
    """Invariante por isomorfismo: la menor lista ordenada de pares bajo permutaciones de
    los vértices usados."""
    vs = sorted({x for e in aristas for x in extremos(e)})
    mejor = None
    for p in itertools.permutations(range(len(vs))):
        f = dict(zip(vs, p))
        c = tuple(sorted(tuple(sorted((f[u], f[v]))) for u, v, _ in aristas))
        if mejor is None or c < mejor:
            mejor = c
    return mejor


NOMBRES = {
    ((0, 1), (0, 2), (0, 3)): "estrella K1,3",
    ((0, 1), (0, 2), (1, 2)): "triángulo",
    ((0, 1), (0, 2), (1, 3)): "camino P4",
    ((0, 1), (0, 2), (3, 4)): "P3 + arista",
    ((0, 1), (2, 3), (4, 5)): "3 aristas disjuntas",
}


def nombre(c):
    return NOMBRES.get(c, "con lazo o paralela")


def barrido():
    resultado = {}
    for m in range(0, 4):
        clases = {}
        for G in multigrafos(m, 6 if m == 3 else 4):
            I = familia(G, es_emp)
            c = forma_canonica(G) if G else ()
            ok = es_matroide(I)
            if c in clases:
                assert clases[c] == ok           # el invariante es consistente
            clases[c] = ok
        resultado[m] = clases
    return resultado


def tiene_camino_de_tres(E):
    """¿Hay aristas distintas xy, yz, zw con x, y, z, w distintos? (P4 como subgrafo)."""
    for e1, e2, e3 in itertools.permutations(E, 3):
        for (x, y) in (e1, e1[::-1]):
            for (y2, z) in (e2, e2[::-1]):
                for (z2, w) in (e3, e3[::-1]):
                    if y == y2 and z == z2 and len({x, y, z, w}) == 4:
                        return True
    return False


def caracterizacion(nmax=5, extra6=3000, semilla=0):
    """Matroide <=> sin camino de 3 aristas, en todos los grafos simples con <= nmax
    vértices y en grafos al azar de 6 vértices."""
    import random
    total = 0
    for n in range(1, nmax + 1):
        K = list(itertools.combinations(range(n), 2))
        for mascara in range(1 << len(K)):
            E = [K[j] for j in range(len(K)) if mascara >> j & 1]
            assert es_matroide(familia(E, es_emparejamiento)) == (not tiene_camino_de_tres(E))
            total += 1
    rng = random.Random(semilla)
    K6 = list(itertools.combinations(range(6), 2))
    for _ in range(extra6):
        E = [e for e in K6 if rng.random() < .3]
        assert es_matroide(familia(E, es_emparejamiento)) == (not tiene_camino_de_tres(E))
        total += 1
    print("  de ellos, con a lo sumo 5 vértices:", total - extra6, "; al azar con 6:", extra6)
    return total


P4 = [("a", "b"), ("b", "c"), ("c", "d")]
W_P4 = {("a", "b"): 2, ("b", "c"): 3, ("c", "d"): 2}


# --- figuras ------------------------------------------------------------------------
def dibujar(ax, pos, aristas, colores, titulo, etiquetas=None, anchos=None):
    for e in aristas:
        (x1, y1), (x2, y2) = pos[e[0]], pos[e[1]]
        c = colores.get(e, GRIS)
        ax.plot([x1, x2], [y1, y2], color=c, lw=(anchos or {}).get(e, 5 if c != GRIS else 2),
                zorder=1, solid_capstyle="round")
        if etiquetas and e in etiquetas:
            ax.text((x1 + x2) / 2, (y1 + y2) / 2 + .22, etiquetas[e], ha="center",
                    fontsize=11, color="#222")
    for v, (x, y) in pos.items():
        ax.add_patch(plt.Circle((x, y), .2, color="#333", zorder=2))
        ax.text(x, y, str(v), color="white", ha="center", va="center", zorder=3, fontsize=9)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(titulo, fontsize=10)


POS_P4 = {"a": (0, 0), "b": (1.3, 0), "c": (2.6, 0), "d": (3.9, 0)}


def fig1():
    fig, axs = plt.subplots(1, 2, figsize=(10, 2.4))
    dibujar(axs[0], POS_P4, P4, {("b", "c"): ROJO}, "A = {bc}: un emparejamiento de tamaño 1")
    dibujar(axs[1], POS_P4, P4, {("a", "b"): AZUL, ("c", "d"): AZUL},
            "B = {ab, cd}: de tamaño 2")
    for ax in axs:
        ax.set_xlim(-.4, 4.3)
        ax.set_ylim(-.5, .6)
    fig.suptitle("Camino de 3 aristas: ab y cd tocan cada una un extremo de bc, así que "
                 "ninguna se puede agregar a A", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_camino_de_tres.png"), dpi=130)
    plt.close(fig)


def fig2(clases3):
    formas = [c for c in NOMBRES if c in clases3]
    fig, axs = plt.subplots(1, len(formas), figsize=(3 * len(formas), 2.8))
    for ax, c in zip(axs, formas):
        vs = sorted({x for e in c for x in e})
        import math
        pos = {v: (math.cos(2 * math.pi * k / len(vs)), math.sin(2 * math.pi * k / len(vs)))
               for k, v in enumerate(vs)}
        if c == ((0, 1), (0, 2), (1, 3)):
            pos = {2: (0, 0), 0: (1, 0), 1: (2, 0), 3: (3, 0)}
        if c == ((0, 1), (2, 3), (4, 5)):
            pos = {0: (0, 0), 1: (0, 1), 2: (1, 0), 3: (1, 1), 4: (2, 0), 5: (2, 1)}
        if c == ((0, 1), (0, 2), (3, 4)):
            pos = {1: (0, 0), 0: (1, 0), 2: (2, 0), 3: (0, 1), 4: (2, 1)}
        ok = clases3[c]
        dibujar(ax, pos, list(c), {e: VERDE if ok else ROJO for e in c},
                f"{NOMBRES[c]}\n{'matroide' if ok else 'NO es matroide'}")
        xs = [p[0] for p in pos.values()]
        ys = [p[1] for p in pos.values()]
        ax.set_xlim(min(xs) - .5, max(xs) + .5)
        ax.set_ylim(min(ys) - .5, max(ys) + .5)
    fig.suptitle("Los 5 grafos simples de 3 aristas (sin vértices aislados), salvo "
                 "isomorfismo", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_grafos_de_tres_aristas.png"), dpi=130)
    plt.close(fig)


def fig3():
    G = goloso(P4, W_P4, es_emparejamiento)
    fig, axs = plt.subplots(1, 2, figsize=(10, 2.6))
    dibujar(axs[0], POS_P4, P4, {e: NARANJA for e in G},
            f"Goloso: toma bc (3) y se bloquea: peso {peso(G, W_P4)}",
            etiquetas={e: str(W_P4[e]) for e in P4})
    dibujar(axs[1], POS_P4, P4, {("a", "b"): VERDE, ("c", "d"): VERDE},
            f"Óptimo: ab + cd, peso {optimo(P4, W_P4, es_emparejamiento)}",
            etiquetas={e: str(W_P4[e]) for e in P4})
    for ax in axs:
        ax.set_xlim(-.4, 4.3)
        ax.set_ylim(-.5, .8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_goloso_falla.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    I = familia(P4, es_emparejamiento)
    print("camino P4: emparejamientos =", sorted([sorted(X) for X in I], key=len))
    print("es matroide:", es_matroide(I))
    A, B = frozenset([("b", "c")]), frozenset([("a", "b"), ("c", "d")])
    print("A =", sorted(A), " B =", sorted(B), " ¿A + e es emparejamiento? ",
          {e: (A | {e}) in I for e in B - A})
    r = barrido()
    for m in range(4):
        malos = [c for c, ok in r[m].items() if not ok]
        print(f"multigrafos con {m} aristas: {len(r[m])} clases de isomorfismo; "
              f"no matroides: {len(malos)}", [nombre(c) for c in malos])
    print("clases simples con 3 aristas:", {nombre(c): ok for c, ok in r[3].items()
                                             if c in NOMBRES})
    print("pesos", [W_P4[e] for e in P4], " goloso", peso(goloso(P4, W_P4, es_emparejamiento),
          W_P4), " óptimo", optimo(P4, W_P4, es_emparejamiento))
    print("grafos simples comprobados (matroide <=> sin camino de 3 aristas):",
          caracterizacion())
    fig1(); fig2(r[3]); fig3()
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
