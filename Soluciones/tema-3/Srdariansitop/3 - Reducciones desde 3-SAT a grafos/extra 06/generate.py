"""Ejercicio 6 (tema 3, clase 3): dos cambios de hipótesis.

(a) 2-COLORACIÓN: con dos colores, una arista es la ecuación c(u) + c(v) = 1 (mod 2). El conjunto de entradas (a, b, c)
    para las que un gadget se puede colorear es un subespacio afín de GF(2)^3 (o vacío): tiene 0, 1, 2, 4 u 8
    elementos. El "o" de tres literales necesita 7. Se comprueba enumerando todos los gadgets con hasta 3 vértices
    internos y muestreando gadgets más grandes.
(b) Conjunto independiente en bipartitos: α(G) = n - ν(G) por König. Comparación con fuerza bruta. Los grafos de la §2
    tienen triángulos, así que no son bipartitos.
"""
import builtins
import itertools
import os
import random
from collections import Counter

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
# Paleta: azul = (a), naranja = (b), verde = coincide / posible, rojo = imposible, gris = referencias.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"

INTERFAZ = ["T", "F", "a", "b", "c"]


def entradas_coloreables(k, aristas):
    """Conjunto de (a, b, c) en {0,1}^3 (1 = T) para los que hay un 2-coloreo de los k internos.
    Paleta: T = 1, F = 0. Vértices: 0..4 interfaz (T, F, a, b, c), 5.. internos."""
    res = set()
    for abc in itertools.product((0, 1), repeat=3):
        fijo = (1, 0) + abc
        for interno in itertools.product((0, 1), repeat=k):
            col = fijo + interno
            if all(col[u] != col[v] for u, v in aristas):
                res.add(abc)
                break
    return frozenset(res)


def es_afin(S):
    if not S:
        return True
    s0 = next(iter(S))
    D = {tuple(x ^ y for x, y in zip(s, s0)) for s in S}
    return all(tuple(x ^ y for x, y in zip(d1, d2)) in D for d1 in D for d2 in D)


O3 = frozenset(abc for abc in itertools.product((0, 1), repeat=3) if any(abc))


def pares_gadget(k):
    """Aristas posibles: con al menos un extremo interno, o entre a, b, c y T, F (no entre T y F, que ya es arista)."""
    V = list(range(5 + k))
    return [(u, v) for u, v in itertools.combinations(V, 2) if (u, v) != (0, 1)]


def max_emparejamiento(izq, der, E):
    ady = {u: [v for (x, v) in E if x == u] for u in izq}
    pareja = {}

    def aumenta(u, vistos):
        for v in ady[u]:
            if v in vistos:
                continue
            vistos.add(v)
            if v not in pareja or aumenta(pareja[v], vistos):
                pareja[v] = u
                return True
        return False
    return sum(aumenta(u, set()) for u in izq)


def max_independiente(V, E):
    ady = {frozenset(e) for e in E}
    for k in range(len(V), -1, -1):
        for S in itertools.combinations(V, k):
            if all(frozenset((u, v)) not in ady for u, v in itertools.combinations(S, 2)):
                return k


def tiene_ciclo_impar(V, E):
    ady = {v: [] for v in V}
    for u, v in E:
        ady[u].append(v); ady[v].append(u)
    col = {}
    for s in V:
        if s in col:
            continue
        col[s] = 0
        pila = [s]
        while pila:
            u = pila.pop()
            for w in ady[u]:
                if w not in col:
                    col[w] = 1 - col[u]; pila.append(w)
                elif col[w] == col[u]:
                    return True
    return False


def fig1(tam):
    fig, ax = plt.subplots(figsize=(7.6, 3.6))
    xs = list(range(9))
    ys = [tam.get(s, 0) for s in xs]
    cols = [VERDE if s in (0, 1, 2, 4, 8) else ROJO for s in xs]
    ax.bar(xs, ys, color=cols)
    ax.set_yscale("symlog", linthresh=1)
    for x, y in zip(xs, ys):
        ax.text(x, (y if y else 0) * 1.15 + .3, str(y), ha="center", fontsize=8)
    ax.annotate("el \"o\" necesita 7", xy=(7, 1), xytext=(5.2, 30), fontsize=9, color=ROJO,
                arrowprops=dict(arrowstyle="->", color=ROJO))
    ax.set_xticks(xs)
    ax.set_xlabel("cantidad de casos (a, b, c) en que el gadget se colorea con 2 colores")
    ax.set_ylabel("gadgets (escala log)")
    ax.set_title("Gadgets con 0 a 2 internos (todos) y 3 (al azar): solo hay 0, 1, 2, 4 u 8 casos", fontsize=10)
    ax.grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_dos_colores.png"), dpi=130)
    plt.close(fig)


def fig2(puntos):
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    c = Counter(puntos)
    for (x, y), w in c.items():
        ax.scatter([x], [y], s=20 + 8 * w, color=NARANJA, alpha=.7, edgecolor="black")
    m = max(max(p) for p in puntos)
    ax.plot([0, m], [0, m], "--", color=GRIS)
    ax.set_xlabel("mayor independiente, fuerza bruta"); ax.set_ylabel("n − emparejamiento máximo")
    ax.set_title("Bipartitos al azar: α(G) = n − ν(G) (König)", fontsize=10)
    ax.grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_konig.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    # (a) exhaustivo con k internos
    tam = Counter()
    no_afines = o_encontrado = total = 0
    for k in range(0, 4):
        pares = pares_gadget(k)
        cuenta = 0
        if k <= 2:
            familia = itertools.chain.from_iterable(itertools.combinations(pares, r) for r in range(len(pares) + 1))
        else:
            rng = random.Random(6)
            familia = (tuple(p for p in pares if rng.random() < rng.choice([.15, .3, .5])) for _ in range(30000))
        for aristas in familia:
            S = entradas_coloreables(k, ((0, 1),) + tuple(aristas))
            tam[len(S)] += 1
            no_afines += not es_afin(S)
            o_encontrado += S == O3
            cuenta += 1
        total += cuenta
        print(f"(a) {k} vértices internos: {cuenta} gadgets {'(todos)' if k <= 2 else '(al azar)'}")
    print(f"(a) en total {total} gadgets; tamaños del conjunto de casos coloreables: {dict(sorted(tam.items()))}")
    print(f"(a) conjuntos que no son afines: {no_afines}; gadgets que se colorean exactamente cuando a ∨ b ∨ c: "
          f"{o_encontrado}")
    rng = random.Random(7)
    grandes = o_g = no_af = 0
    for _ in range(20000):
        k = rng.randint(4, 7)
        pares = pares_gadget(k)
        aristas = tuple(p for p in pares if rng.random() < rng.choice([.1, .2, .35]))
        S = entradas_coloreables(k, ((0, 1),) + aristas)
        grandes += 1
        o_g += S == O3
        no_af += not es_afin(S)
    print(f"(a) {grandes} gadgets al azar con 4 a 7 internos: no afines {no_af}; iguales al o: {o_g}")
    # (b)
    rng = random.Random(8)
    dif = 0
    puntos = []
    for _ in range(300):
        p, q = rng.randint(1, 6), rng.randint(1, 6)
        izq = [("L", i) for i in range(p)]
        der = [("R", j) for j in range(q)]
        E = [(u, v) for u in izq for v in der if rng.random() < rng.choice([.2, .4, .7])]
        a = max_independiente(izq + der, E)
        b = p + q - max_emparejamiento(izq, der, E)
        dif += a != b
        puntos.append((a, b))
    print(f"(b) 300 bipartitos al azar con 2 a 12 vértices: α(G) ≠ n − ν(G) en {dif}")
    # un grafo no bipartito: el triángulo
    T3 = [(0, 1), (1, 2), (0, 2)]
    print(f"(b) en el triángulo, α = {max_independiente([0, 1, 2], T3)}, pero n − ν = 3 − 1 = 2")
    # los grafos de la §2
    impares = 0
    for _ in range(100):
        n = rng.randint(3, 6)
        m = rng.randint(1, 6)
        phi = [[v if rng.random() < .5 else -v for v in rng.sample(range(1, n + 1), 3)] for _ in range(m)]
        V = [(j, i) for j in range(m) for i in range(3)]
        E = [(u, v) for u, v in itertools.combinations(V, 2) if u[0] == v[0] or phi[u[0]][u[1]] == -phi[v[0]][v[1]]]
        impares += tiene_ciclo_impar(V, E)
    print(f"(b) grafos de la §2 de 100 fórmulas al azar: con un ciclo impar (no bipartitos) {impares} de 100")
    fig1(tam)
    fig2(puntos)
    guardar_salida()
