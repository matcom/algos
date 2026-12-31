"""Ejercicio 2 (tema 3, clase 9): tres reducciones desde la misma fórmula.

phi = (x1 v x2 v ~x3) ^ (~x1 v x2 v x3); asignación x1 = x3 = falso, x2 = verdadero.
- a_independiente (capítulo 18, §2), a_coloracion con GADGET (§7-8), a_suma (capítulo 19, §8): código del libro.
- Tamaños; soluciones que corresponden a la asignación en cada instancia, y cuántas hay.
"""
import builtins
import itertools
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
# Paleta: azul = elegido (vértice del independiente / fila del subconjunto), rojo = arista de conflicto x ~ ¬x,
# gris = arista de triángulo y no elegido.
AZUL, ROJO, GRIS = "#2f6fdd", "#d64545", "#9aa5b1"

phi = [[1, 2, -3], [-1, 2, 3]]
n = 3
asig = {1: False, 2: True, 3: False}


def lit_verdadero(l):
    return asig[abs(l)] == (l > 0)


# capítulo 18, §2
def a_independiente(phi):
    V = [(j, i) for j in range(len(phi)) for i in range(3)]
    E = [(u, v) for u, v in itertools.combinations(V, 2) if u[0] == v[0] or phi[u[0]][u[1]] == -phi[v[0]][v[1]]]
    return V, E, len(phi)


# capítulo 18, §7-8
T, F, B = "T", "F", "B"
GADGET = [("p1", "q1"), ("q1", "r1"), ("p1", "r1"), ("p1", "a"), ("q1", "b"),
          ("p2", "q2"), ("q2", "r2"), ("p2", "r2"), ("p2", "r1"), ("q2", "c"),
          ("r2", "F"), ("r2", "B")]
INTERNOS = ["p1", "q1", "r1", "p2", "q2", "r2"]


def coloreos(gadget, a, b, c):
    fijo = {"a": a, "b": b, "c": c, "T": T, "F": F, "B": B}
    salida = []
    for cols in itertools.product("TFB", repeat=6):
        col = {**fijo, **dict(zip(INTERNOS, cols))}
        if all(col[u] != col[v] for u, v in gadget):
            salida.append(col)
    return salida


def a_coloracion(phi, n, gadget=GADGET):
    E = [(T, F), (F, B), (T, B)]
    for x in range(1, n + 1):
        E += [(x, -x), (x, B), (-x, B)]
    for j, (a, b, c) in enumerate(phi):
        nombre = {"a": a, "b": b, "c": c, "T": T, "F": F, "B": B}
        E += [tuple(nombre.get(v, (j, v)) for v in e) for e in gadget]
    return E


# capítulo 19, §8
def a_suma(clausulas, n, base=10, meta_clausula=4):
    k = len(clausulas)
    filas = []
    for i in range(1, n + 1):
        for nombre, l in ((f"y{i}", i), (f"z{i}", -i)):
            filas.append((nombre, [int(c == i - 1) for c in range(n)] + [int(l in cl) for cl in clausulas]))
    for j in range(k):
        for nombre, h in ((f"g{j + 1}", 1), (f"h{j + 1}", 2)):
            filas.append((nombre, [0] * n + [h * (c == j) for c in range(k)]))
    meta = [1] * n + [meta_clausula] * k
    valor = lambda digitos: sum(d * base ** e for e, d in enumerate(reversed(digitos)))
    return filas, [valor(d) for _, d in filas], valor(meta), meta


def nombre_lit(l):
    return ("x%d" if l > 0 else "¬x%d") % abs(l)


if __name__ == "__main__":
    # conjunto independiente
    V, E, k = a_independiente(phi)
    print("independiente: %d vértices, %d aristas (%d de triángulos, %d de conflicto), k = %d" % (
        len(V), len(E), sum(u[0] == v[0] for u, v in E), sum(u[0] != v[0] for u, v in E), k))
    print("  aristas de conflicto: %s" % [(nombre_lit(phi[u[0]][u[1]]) + "@C%d" % (u[0] + 1),
                                          nombre_lit(phi[v[0]][v[1]]) + "@C%d" % (v[0] + 1))
                                         for u, v in E if u[0] != v[0]])
    Eset = set(E)
    sols_ind = []
    for S in itertools.combinations(V, k):
        indep = all((a, b) not in Eset and (b, a) not in Eset for a, b in itertools.combinations(S, 2))
        if indep and all(lit_verdadero(phi[j][i]) for j, i in S):
            sols_ind.append(S)
    print("  independientes de tamaño 2 con literales verdaderos bajo la asignación: %d: %s" % (
        len(sols_ind), [[nombre_lit(phi[j][i]) + "@C%d" % (j + 1) for j, i in S] for S in sols_ind]))
    todos = sum(all((a, b) not in Eset and (b, a) not in Eset for a, b in itertools.combinations(S, 2))
                for S in itertools.combinations(V, k))
    print("  independientes de tamaño 2 en total (todas las asignaciones): %d" % todos)

    # 3-coloración
    Ec = a_coloracion(phi, n)
    verts = {v for e in Ec for v in e}
    print("3-coloración: %d vértices, %d aristas (3 + 2n + 6m = %d, 3 + 3n + 12m = %d)" % (
        len(verts), len(Ec), 3 + 2 * n + 6 * len(phi), 3 + 3 * n + 12 * len(phi)))
    color_lit = lambda l: T if lit_verdadero(l) else F
    cuentas = []
    for j, (a, b, c) in enumerate(phi):
        cs = coloreos(GADGET, color_lit(a), color_lit(b), color_lit(c))
        cuentas.append(len(cs))
        print("  cláusula %d: entradas %s = %s, %d coloreos de los 6 internos; el primero: %s" % (
            j + 1, [nombre_lit(l) for l in (a, b, c)], [color_lit(l) for l in (a, b, c)], len(cs),
            {v: cs[0][v] for v in INTERNOS}))
    print("  coloreos del grafo completo con la paleta nombrada T, F, B y los literales según la asignación: "
          "%d x %d = %d" % (cuentas[0], cuentas[1], cuentas[0] * cuentas[1]))
    # comprobación: el coloreo armado respeta todas las aristas
    col = {T: T, F: F, B: B}
    for x in range(1, n + 1):
        col[x] = color_lit(x)
        col[-x] = color_lit(-x)
    for j, (a, b, c) in enumerate(phi):
        cs = coloreos(GADGET, col[a], col[b], col[c])
        for v in INTERNOS:
            col[(j, v)] = cs[0][v]
    print("  el coloreo armado (primer coloreo de cada gadget) respeta las %d aristas: %s" % (
        len(Ec), all(col[u] != col[v] for u, v in Ec)))

    # suma de subconjuntos
    filas, numeros, Tm, meta = a_suma(phi, n)
    print("suma de subconjuntos: %d números de %d dígitos, meta T = %d" % (len(numeros), n + len(phi), Tm))
    for (nombre, dig), a in zip(filas, numeros):
        print("  %s: %s = %d" % (nombre, "".join(map(str, dig)), a))
    sols_suma = []
    for r in range(len(numeros) + 1):
        for S in itertools.combinations(range(len(numeros)), r):
            if sum(numeros[i] for i in S) == Tm:
                nombres = [filas[i][0] for i in S]
                ok = all(("y%d" % x in nombres) == asig[x] for x in range(1, n + 1))
                if ok:
                    sols_suma.append(nombres)
    print("  subconjuntos que suman T y codifican la asignación: %d: %s" % (len(sols_suma), sols_suma))
    t = [sum(lit_verdadero(l) for l in c) for c in phi]
    print("  literales verdaderos por cláusula t = %s; holguras 4 - t = %s" % (t, [4 - x for x in t]))
    total_suma = sum(1 for r in range(len(numeros) + 1) for S in itertools.combinations(range(len(numeros)), r)
                     if sum(numeros[i] for i in S) == Tm)
    sat = sum(all(any((bits[abs(l) - 1]) == (l > 0) for l in c) for c in phi)
              for bits in itertools.product([False, True], repeat=n))
    print("  subconjuntos que suman T en total: %d; asignaciones que cumplen phi: %d" % (total_suma, sat))

    # figura 1: el grafo del independiente con las soluciones
    pos = {(0, 0): (0, 1), (0, 1): (-0.8, -0.3), (0, 2): (0.8, -0.3),
           (1, 0): (3, 1), (1, 1): (2.2, -0.3), (1, 2): (3.8, -0.3)}
    fig, axs = plt.subplots(1, len(sols_ind), figsize=(3.4 * len(sols_ind), 3.4))
    for ax, S in zip(axs, sols_ind):
        for u, v in E:
            conf = u[0] != v[0]
            ax.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]], color=ROJO if conf else GRIS,
                    lw=1.6, ls="--" if conf else "-", zorder=1)
        for v in V:
            ax.scatter(*pos[v], s=650, color=AZUL if v in S else "white", edgecolor="#222", zorder=2)
            ax.text(*pos[v], nombre_lit(phi[v[0]][v[1]]), ha="center", va="center", fontsize=8.5,
                    color="white" if v in S else "#222", zorder=3)
        ax.text(0, -1.0, "C1", ha="center", fontsize=9)
        ax.text(3, -1.0, "C2", ha="center", fontsize=9)
        ax.set_xlim(-1.3, 4.3)
        ax.set_ylim(-1.3, 1.5)
        ax.set_aspect("equal")
        ax.axis("off")
    fig.suptitle("Los %d independientes de tamaño 2 que corresponden a x1 = x3 = falso, x2 = verdadero "
                 "(rojo punteado: aristas x ~ ¬x)" % len(sols_ind), fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(os.path.join(OUT, "fig1_independientes.png"), dpi=130)
    plt.close(fig)

    # figura 2: la tabla de suma de subconjuntos
    elegidas = set(sols_suma[0])
    fig, ax = plt.subplots(figsize=(6.4, 4.4))
    columnas = ["x1", "x2", "x3", "C1", "C2"]
    celdas = [dig for _, dig in filas] + [meta]
    nombres = [nm for nm, _ in filas] + ["T"]
    tabla = ax.table(cellText=[[str(d) for d in fila] + [str(a)] for fila, a in zip(celdas, numeros + [Tm])],
                     rowLabels=nombres, colLabels=columnas + ["número"], loc="center", cellLoc="center")
    tabla.scale(1, 1.25)
    for (r, c), cell in tabla.get_celld().items():
        if r >= 1 and r - 1 < len(filas) and filas[r - 1][0] in elegidas:
            cell.set_facecolor("#d6e4fb")
        if r == len(filas) + 1:
            cell.set_facecolor("#eeeeee")
    ax.axis("off")
    ax.set_title("Suma de subconjuntos: las filas marcadas (z1, y2, z3, h1, h2) suman T = %d" % Tm, fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_tabla_suma.png"), dpi=130)
    plt.close(fig)
    guardar_salida()
