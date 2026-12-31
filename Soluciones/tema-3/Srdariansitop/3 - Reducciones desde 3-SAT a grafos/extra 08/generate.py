"""Ejercicio 8 (tema 3, clase 3): exámenes en 3 franjas como 3-coloración.

- Modelo (EXÁMENES -> 3-COL): un vértice por asignatura, una arista si comparten un estudiante.
- Reducción que hace falta para la dificultad (3-COL -> EXÁMENES): un estudiante por arista, matriculado en sus dos
  asignaturas. El grafo de conflictos de esa matrícula es exactamente G.
- Comprobación: ida y vuelta da el mismo grafo; las respuestas coinciden; tamaños.
"""
import builtins
import itertools
import math
import os
import random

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
# Paleta: las tres franjas (azul, naranja, verde); gris = estudiantes y aristas de matrícula.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"
FRANJAS = [AZUL, NARANJA, VERDE]


def conflictos(n_asig, matricula):
    """matricula: lista de conjuntos de asignaturas, uno por estudiante. Devuelve las aristas del grafo."""
    E = set()
    for A in matricula:
        for u, v in itertools.combinations(sorted(A), 2):
            E.add((u, v))
    return sorted(E)


def de_grafo(n, E):
    """La reducción 3-COL -> EXÁMENES: un estudiante por arista."""
    return n, [{u, v} for u, v in E]


def colorear(n, E, k=3):
    ady = [set() for _ in range(n)]
    for u, v in E:
        ady[u].add(v); ady[v].add(u)
    orden = sorted(range(n), key=lambda v: -len(ady[v]))
    col = [-1] * n

    def ir(i):
        if i == n:
            return True
        v = orden[i]
        usados = {col[w] for w in ady[v]}
        for c in range(k):
            if c not in usados:
                col[v] = c
                if ir(i + 1):
                    return True
        col[v] = -1
        return False
    return list(col) if ir(0) else None


def fig1(asig, matricula, col):
    n = len(asig)
    E = conflictos(n, matricula)
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.4))
    ax = axs[0]
    for i, A in enumerate(matricula):
        for a in A:
            ax.plot([0, 1], [-i * 1.0, -a * len(matricula) / n], color=GRIS, lw=1)
        ax.scatter([0], [-i], s=140, color="white", edgecolor="black", zorder=2)
        ax.text(-.06, -i, f"e{i + 1}", ha="right", va="center", fontsize=8)
    for a in range(n):
        y = -a * len(matricula) / n
        ax.scatter([1], [y], s=300, color=FRANJAS[col[a]], edgecolor="black", zorder=2)
        ax.text(1.07, y, asig[a], ha="left", va="center", fontsize=9)
    ax.set_xlim(-.4, 1.7); ax.axis("off")
    ax.set_title("Matrícula: estudiantes (izquierda) y asignaturas", fontsize=10)
    ax = axs[1]
    pos = {a: (math.cos(2 * math.pi * a / n), math.sin(2 * math.pi * a / n)) for a in range(n)}
    for u, v in E:
        ax.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]], color="black", lw=1.4, zorder=1)
    for a in range(n):
        ax.scatter(*pos[a], s=420, color=FRANJAS[col[a]], edgecolor="black", zorder=2)
        x, y = pos[a]
        ax.text(1.32 * x, 1.32 * y, asig[a], ha="center", va="center", fontsize=9, zorder=3)
    ax.set_xlim(-1.6, 1.6); ax.set_ylim(-1.4, 1.4)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Grafo de conflictos, coloreado con 3 franjas", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_modelo.png"), dpi=130)
    plt.close(fig)


def fig2():
    fig, ax = plt.subplots(figsize=(8.6, 3.0))
    cajas = {"3-COLORACIÓN\n(NP-completo)": (0, 0), "EXÁMENES\nen 3 franjas": (6, 0)}
    for t, (x, y) in cajas.items():
        ax.add_patch(plt.Rectangle((x - 1.4, y - .6), 2.8, 1.2, facecolor="#eef2f7", edgecolor="black"))
        ax.text(x, y, t, ha="center", va="center", fontsize=10)
    ax.annotate("", xy=(4.5, .25), xytext=(1.5, .25), arrowprops=dict(arrowstyle="->", color=VERDE, lw=2))
    ax.text(3, .55, "un estudiante por arista\n(la que hace falta: existe)", ha="center", fontsize=8, color=VERDE)
    ax.annotate("", xy=(1.5, -.25), xytext=(4.5, -.25), arrowprops=dict(arrowstyle="->", color=ROJO, lw=2))
    ax.text(3, -.85, "el modelo del colega\n(solo dice que no es más difícil)", ha="center", fontsize=8, color=ROJO)
    ax.set_xlim(-1.8, 7.8); ax.set_ylim(-1.3, 1.2); ax.axis("off")
    ax.set_title("A ≤p B pasa la dificultad de A a B: hay que reducir 3-COLORACIÓN a EXÁMENES", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_direccion.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    rng = random.Random(8)
    igual = coinciden = total = si = 0
    for _ in range(300):
        n = rng.randint(1, 9)
        E = [(u, v) for u, v in itertools.combinations(range(n), 2) if rng.random() < rng.choice([.3, .5, .7])]
        nn, mat = de_grafo(n, E)
        E2 = conflictos(nn, mat)
        igual += E2 == sorted(E)
        a = colorear(n, E) is not None
        b = colorear(nn, E2) is not None
        coinciden += a == b
        si += a
        total += 1
    print(f"3-COL -> EXÁMENES en {total} grafos al azar ({si} 3-coloreables): el grafo de conflictos es G en {igual}; "
          f"respuestas iguales en {coinciden}")
    # tamaño: n asignaturas, m estudiantes de 2 asignaturas
    print("tamaño: un grafo con n vértices y m aristas da n asignaturas y m estudiantes, 2m matrículas")
    # el ejemplo de la figura: una matrícula con estudiantes de 1 a 3 asignaturas
    asig = ["Álgebra", "Análisis", "Física", "Lógica", "Progr.", "Datos"]
    matricula = [{0, 1}, {1, 2, 3}, {0, 4}, {3, 5}, {2, 4}, {4, 5}, {0, 2}]
    E = conflictos(6, matricula)
    col = colorear(6, E)
    print(f"ejemplo: 6 asignaturas, {len(matricula)} estudiantes, {len(E)} conflictos; 3 franjas: "
          + ", ".join(f"{asig[a]} -> {col[a] + 1}" for a in range(6)))
    # un estudiante con 4 asignaturas basta para que 3 franjas no alcancen
    matricula2 = matricula + [{0, 1, 2, 3}]
    E2 = conflictos(6, matricula2)
    print(f"con un estudiante más en Álgebra, Análisis, Física y Lógica: {len(E2)} conflictos; "
          f"3 franjas alcanzan: {colorear(6, E2) is not None}")
    fig1(asig, matricula, col)
    fig2()
    guardar_salida()
