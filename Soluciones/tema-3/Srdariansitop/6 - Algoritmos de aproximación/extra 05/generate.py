"""Ejercicio 5 (tema 3, clase 6): set cover sin pesos con frecuencia f; tomar todos los conjuntos de un elemento.

- todos_los_conjuntos(U, conjuntos): mientras falte algo, toma el primer elemento sin cubrir (en el orden dado)
  y elige todos los conjuntos que lo contienen. Registra los elementos "testigo", disjuntos dos a dos en conjuntos.
- Comprobación contra el óptimo por fuerza bruta: resultado <= f * OPT y testigos <= OPT.
- Reducción vertex cover -> set cover: elementos = aristas, conjunto S_v = aristas incidentes a v (f = 2).
  En todo orden de aristas el algoritmo coincide con cubrimiento_emparejamiento del capítulo.
- Familia ajustada: U = {0..k-1}, el conjunto G = U y, para cada elemento, f - 1 copias de {i}. La frecuencia
  es f, OPT = 1 (G) y el algoritmo toma G y las f - 1 copias de {0}: razón exactamente f.
"""
import builtins
import itertools
import os
import random
from fractions import Fraction

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

_SALIDA = []


def print(*a, **k):
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


def guardar_salida():
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")


OUT = os.path.dirname(os.path.abspath(__file__))
# Paleta: rojo = conjuntos del algoritmo, verde = óptimo, azul = cota f, naranja = testigos, gris = resto.
ROJO, VERDE, AZUL, NARANJA, GRIS = "#d64545", "#2e9e5b", "#2f6fdd", "#e08a1e", "#9aa5b1"


def todos_los_conjuntos(U, conjuntos, orden=None):
    falta, elegidos, testigos = set(U), [], []
    for e in (orden if orden is not None else sorted(U)):
        if e not in falta:
            continue
        testigos.append(e)
        for j, S in enumerate(conjuntos):
            if e in S and j not in elegidos:
                elegidos.append(j)
                falta -= S
    assert not falta
    return elegidos, testigos


def set_cover_optimo(U, conjuntos):
    for r in range(1, len(conjuntos) + 1):
        for T in itertools.combinations(range(len(conjuntos)), r):
            if set().union(*(conjuntos[j] for j in T)) >= U:
                return r


def cubrimiento_emparejamiento(aristas):
    C, M = set(), []
    for u, v in aristas:
        if u not in C and v not in C:
            C |= {u, v}
            M.append((u, v))
    return C, M


def frecuencia(U, conjuntos):
    return max(sum(e in S for S in conjuntos) for e in U)


def azar():
    rng = random.Random(21)
    peor = {}
    n_inst = 0
    for _ in range(3000):
        n = rng.randint(3, 10)
        U = set(range(n))
        S = [s for s in (set(e for e in U if rng.random() < 0.35) for _ in range(rng.randint(3, 9))) if s]
        if not S or set().union(*S) != U:
            continue
        f = frecuencia(U, S)
        orden = list(U)
        rng.shuffle(orden)
        eleg, test = todos_los_conjuntos(U, S, orden)
        opt = set_cover_optimo(U, S)
        assert len(eleg) <= f * opt and len(test) <= opt
        for a, b in itertools.combinations(test, 2):
            assert not any(a in X and b in X for X in S)
        peor[f] = max(peor.get(f, 0), Fraction(len(eleg), opt))
        n_inst += 1
    print("%d entradas al azar (n de 3 a 10): resultado <= f OPT y testigos <= OPT en todas" % n_inst)
    for f in sorted(peor):
        print("  f = %d: peor razón %s (%.2f)" % (f, peor[f], float(peor[f])))
    return peor


def reduccion_vc():
    rng = random.Random(5)
    casos = 0
    for _ in range(400):
        nv = rng.randint(3, 8)
        A = [(u, v) for u in range(nv) for v in range(u + 1, nv) if rng.random() < 0.4]
        if not A:
            continue
        rng.shuffle(A)
        U = set(range(len(A)))                                  # elemento i = arista A[i]
        S = [{i for i, (a, b) in enumerate(A) if v in (a, b)} for v in range(nv)]
        eleg, test = todos_los_conjuntos(U, S, list(range(len(A))))
        C, M = cubrimiento_emparejamiento(A)
        assert set(eleg) == C and [A[i] for i in test] == M
        casos += 1
    print("Reducción vertex cover -> set cover, %d grafos al azar con aristas barajadas: los vértices elegidos "
          "y el emparejamiento coinciden con cubrimiento_emparejamiento en todos" % casos)


def ajustada():
    print("Familia ajustada (k = 4): G = U y f - 1 copias de {i} para cada elemento i")
    for f in range(2, 7):
        k = 4
        U = set(range(k))
        S = [set(U)] + [{0} for _ in range(f - 1)] + [{i} for i in range(1, k) for _ in range(f - 1)]
        assert frecuencia(U, S) == f
        eleg, _ = todos_los_conjuntos(U, S)
        opt = set_cover_optimo(U, S)
        print("  f = %d: algoritmo %d conjuntos, OPT %d, razón %s" % (f, len(eleg), opt, Fraction(len(eleg), opt)))
        assert len(eleg) == f and opt == 1


def fig1(peor):
    fs = [f for f in sorted(peor) if f <= 7]
    fig, ax = plt.subplots(figsize=(6.5, 4))
    ax.bar(fs, [float(peor[f]) for f in fs], color=ROJO, width=0.5, label="peor razón medida (al azar)")
    ax.plot(fs, fs, "o--", color=AZUL, label="cota f (teorema A)")
    ax.set_xlabel("frecuencia f de la entrada")
    ax.set_ylabel("|algoritmo| / OPT")
    ax.set_xticks(fs)
    ax.legend(fontsize=9)
    ax.set_title("Razón medida contra la cota f", fontsize=10)
    ax.grid(alpha=0.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_razon_vs_f.png"), dpi=130)
    plt.close(fig)


def fig2():
    """Un grafo pequeño visto como set cover: cada arista-elemento testigo arrastra sus dos conjuntos-vértice."""
    pos = {0: (0, 1), 1: (1, 1.6), 2: (2, 1), 3: (1, 0.2), 4: (3, 1.6), 5: (3, 0.2)}
    A = [(0, 1), (1, 2), (0, 3), (2, 3), (2, 4), (4, 5), (2, 5)]
    U = set(range(len(A)))
    S = [{i for i, (a, b) in enumerate(A) if v in (a, b)} for v in range(6)]
    eleg, test = todos_los_conjuntos(U, S, list(range(len(A))))
    fig, ax = plt.subplots(figsize=(6.5, 3.8))
    for i, (a, b) in enumerate(A):
        es = i in test
        ax.plot(*zip(pos[a], pos[b]), color=NARANJA if es else GRIS, lw=4 if es else 1.5, zorder=1)
        mx, my = (pos[a][0] + pos[b][0]) / 2, (pos[a][1] + pos[b][1]) / 2
        ax.text(mx, my + 0.08, "e%d" % i, fontsize=8, color="#555")
    for v, p in pos.items():
        ax.scatter(*p, s=650, fc="white", ec=ROJO if v in eleg else GRIS, lw=3 if v in eleg else 1, zorder=2)
        ax.text(*p, "S%d" % v, ha="center", va="center", zorder=3, fontsize=9)
    ax.set_title("Vertex cover como set cover (f = 2): testigos en naranja, conjuntos tomados en rojo\n"
                 "= el emparejamiento y los extremos de cubrimiento_emparejamiento", fontsize=9)
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_vertex_cover.png"), dpi=130)
    plt.close(fig)
    print("Figura 2: testigos", [A[i] for i in test], "; vértices tomados", sorted(eleg),
          "; cubrimiento_emparejamiento", sorted(cubrimiento_emparejamiento(A)[0]))


if __name__ == "__main__":
    peor = azar()
    reduccion_vc()
    ajustada()
    fig1(peor)
    fig2()
    guardar_salida()
