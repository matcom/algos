"""Ejercicio 1 (tema 3, clase 3): el grafo de conjunto independiente de la §2 para una fórmula concreta.

φ = (x1 ∨ x2 ∨ x3) ∧ (x1 ∨ ¬x2 ∨ x4) ∧ (¬x1 ∨ x3 ∨ ¬x4) ∧ (x2 ∨ x3 ∨ x4).

- Grafo de la §2: un vértice por aparición, triángulo por cláusula, arista entre apariciones opuestas; k = 4.
- Un independiente de tamaño 4 y la asignación que se lee de él; todos los independientes de tamaño 4.
- Primer intento: un vértice por literal, aristas entre literales de una misma cláusula y entre x y ¬x.
  Su mayor independiente.
"""
import builtins
import itertools
import math
import os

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
# Paleta: negro = aristas de triángulo, naranja = aristas de conflicto, verde = vértices elegidos, gris = resto.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"

PHI = [[1, 2, 3], [1, -2, 4], [-1, 3, -4], [2, 3, 4]]
N = 4


def nombre(l):
    return ("¬" if l < 0 else "") + f"x{abs(l)}"


def a_independiente(phi):
    """Como en el capítulo: vértices (j, i), aristas en el triángulo o entre literales opuestos."""
    V = [(j, i) for j in range(len(phi)) for i in range(3)]
    E = [(u, v) for u, v in itertools.combinations(V, 2)
         if u[0] == v[0] or phi[u[0]][u[1]] == -phi[v[0]][v[1]]]
    return V, E, len(phi)


def primer_intento(phi):
    V = sorted({l for c in phi for l in c}, key=lambda l: (abs(l), l < 0))
    E = set()
    for c in phi:
        for u, v in itertools.combinations(c, 2):
            E.add(frozenset((u, v)))
    for l in V:
        if -l in V:
            E.add(frozenset((l, -l)))
    return V, [tuple(e) for e in E], len(phi)


def independientes(V, E, k):
    ady = {frozenset(e) for e in E}
    return [S for S in itertools.combinations(V, k)
            if all(frozenset((u, v)) not in ady for u, v in itertools.combinations(S, 2))]


def mayor(V, E):
    for k in range(len(V), 0, -1):
        s = independientes(V, E, k)
        if s:
            return k, s
    return 0, []


def cumple(phi, a):
    return all(any(a[abs(l)] == (l > 0) for l in c) for c in phi)


def fig1(V, E, S):
    fig, ax = plt.subplots(figsize=(9, 4.4))
    pos = {}
    for j in range(4):
        cx = 2.6 * j
        for i in range(3):
            ang = math.pi / 2 + 2 * math.pi * i / 3
            pos[(j, i)] = (cx + .8 * math.cos(ang), .8 * math.sin(ang))
    for u, v in E:
        tri = u[0] == v[0]
        (x1, y1), (x2, y2) = pos[u], pos[v]
        if tri:
            ax.plot([x1, x2], [y1, y2], color="black", lw=1.3, zorder=1)
        else:
            ax.annotate("", xy=(x2, y2), xytext=(x1, y1), zorder=1,
                        arrowprops=dict(arrowstyle="-", color=NARANJA, lw=1.5,
                                        connectionstyle="arc3,rad=-0.35"))
    for v, (x, y) in pos.items():
        ax.scatter([x], [y], s=650, color=VERDE if v in S else "white", edgecolor="black", zorder=2)
        ax.text(x, y, nombre(PHI[v[0]][v[1]]), ha="center", va="center", fontsize=9, zorder=3,
                color="white" if v in S else "black")
    for j in range(4):
        ax.text(2.6 * j, -1.35, f"cláusula {j + 1}", ha="center", fontsize=9)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-1.3, 9.1); ax.set_ylim(-1.7, 2.4)
    ax.set_title("Grafo de la §2: 12 vértices; triángulos en negro, conflictos en naranja; independiente en verde",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_grafo_apariciones.png"), dpi=130)
    plt.close(fig)


def fig2(V, E, S):
    fig, ax = plt.subplots(figsize=(6.4, 4.6))
    pos = {}
    for i, l in enumerate(V):
        ang = math.pi / 2 - 2 * math.pi * i / len(V)
        pos[l] = (math.cos(ang), math.sin(ang))
    for u, v in E:
        (x1, y1), (x2, y2) = pos[u], pos[v]
        ax.plot([x1, x2], [y1, y2], color=NARANJA if u == -v else "black", lw=1.3, zorder=1)
    for l, (x, y) in pos.items():
        ax.scatter([x], [y], s=650, color=VERDE if l in S else "white", edgecolor="black", zorder=2)
        ax.text(x, y, nombre(l), ha="center", va="center", fontsize=9, zorder=3,
                color="white" if l in S else "black")
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-1.4, 1.4); ax.set_ylim(-1.3, 1.3)
    ax.set_title(f"Primer intento: un vértice por literal. El mayor independiente tiene {len(S)}, no 4", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_primer_intento.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    V, E, k = a_independiente(PHI)
    tri = [e for e in E if e[0][0] == e[1][0]]
    conf = [e for e in E if e[0][0] != e[1][0]]
    print(f"grafo de la §2: {len(V)} vértices, {len(E)} aristas ({len(tri)} de triángulo, {len(conf)} de conflicto), "
          f"k = {k}")
    for u, v in conf:
        print(f"    conflicto: {nombre(PHI[u[0]][u[1]])} de la cláusula {u[0] + 1} — "
              f"{nombre(PHI[v[0]][v[1]])} de la cláusula {v[0] + 1}")
    S = ((0, 2), (1, 0), (2, 1), (3, 1))
    print(f"independiente elegido a mano: {[f'{nombre(PHI[j][i])} (cláusula {j + 1})' for j, i in S]}; "
          f"es independiente: {S in independientes(V, E, 4)}")
    a = {1: True, 2: False, 3: True, 4: False}
    print(f"asignación leída: x1 = 1, x3 = 1, x2 y x4 libres (en 0): satisface φ: {cumple(PHI, a)}")
    libres = sum(cumple(PHI, {1: True, 2: b2, 3: True, 4: b4}) for b2 in (False, True) for b4 in (False, True))
    print(f"    con x1 = x3 = 1, las 4 elecciones de x2 y x4 satisfacen φ: {libres} de 4")
    todos = independientes(V, E, 4)
    print(f"independientes de tamaño 4 en el grafo de la §2: {len(todos)}; de tamaño 5: {len(independientes(V, E, 5))}")
    modelos = sum(cumple(PHI, dict(zip(range(1, 5), b))) for b in itertools.product((False, True), repeat=4))
    print(f"asignaciones que satisfacen φ: {modelos} de 16")
    fig1(V, E, S)
    V2, E2, k2 = primer_intento(PHI)
    m, sols = mayor(V2, E2)
    print(f"primer intento: {len(V2)} vértices ({', '.join(nombre(l) for l in V2)}), {len(E2)} aristas; "
          f"mayor independiente: {m}; ejemplos: {[[nombre(l) for l in s] for s in sols]}")
    sin = [e for e in E2 if e[0] != -e[1]]
    m3, _ = mayor(V2, sin)
    print(f"    sin las aristas x–¬x el mayor independiente es {m3}")
    vec3 = sorted({nombre(u if v == 3 else v) for u, v in E2 if 3 in (u, v)})
    print(f"    vecinos de x3 en el primer intento: {vec3}")
    fig2(V2, E2, sols[0])
    guardar_salida()
