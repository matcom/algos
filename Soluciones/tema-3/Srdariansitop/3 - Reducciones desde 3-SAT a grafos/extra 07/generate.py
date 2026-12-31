"""Ejercicio 7 (tema 3, clase 3): el gadget con r2 unido a T y a B (en lugar de a F y a B).

- Enumeración de los 8 casos (a, b, c): coloreos de los 6 internos con el gadget correcto y con el cambiado.
- Qué casos se equivocan, y si colorean de más (sí cuando debería ser no) o de menos (no cuando debería ser sí).
- La reducción completa con el gadget cambiado sobre fórmulas con todos los literales positivos, y sobre fórmulas
  generales, con un 3-coloreo por vuelta atrás.
"""
import builtins
import itertools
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
# Paleta: verde = respuesta correcta, rojo = colorea de más, naranja = colorea de menos, gris = referencias.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"

INTERNOS = ["p1", "q1", "r1", "p2", "q2", "r2"]
BASE = [("p1", "q1"), ("q1", "r1"), ("p1", "r1"), ("p1", "a"), ("q1", "b"),
        ("p2", "q2"), ("q2", "r2"), ("p2", "r2"), ("p2", "r1"), ("q2", "c")]
GADGET = BASE + [("r2", "F"), ("r2", "B")]
CAMBIADO = BASE + [("r2", "T"), ("r2", "B")]
CASOS = list(itertools.product("TF", repeat=3))


def coloreos(gadget, a, b, c):
    fijo = {"T": "T", "F": "F", "B": "B", "a": a, "b": b, "c": c}
    n = 0
    for cols in itertools.product("TFB", repeat=6):
        col = dict(fijo); col.update(zip(INTERNOS, cols))
        n += all(col[u] != col[v] for u, v in gadget)
    return n


def a_coloracion(phi, n, gadget):
    E = [("T", "F"), ("F", "B"), ("T", "B")]
    for x in range(1, n + 1):
        E += [(x, -x), (x, "B"), (-x, "B")]
    for j, cl in enumerate(phi):
        ren = {"a": cl[0], "b": cl[1], "c": cl[2], "T": "T", "F": "F", "B": "B"}
        for u, v in gadget:
            E.append((ren.get(u, (j, u)), ren.get(v, (j, v))))
    return E


def tres_colorear(E):
    V = sorted({u for e in E for u in e}, key=str)
    ady = {v: set() for v in V}
    for u, v in E:
        ady[u].add(v); ady[v].add(u)
    col = {"T": 0, "F": 1, "B": 2}
    orden = sorted((v for v in V if v not in col), key=lambda v: -len(ady[v]))

    def ir(i):
        if i == len(orden):
            return True
        v = orden[i]
        usados = {col[w] for w in ady[v] if w in col}
        for c in range(3):
            if c not in usados:
                col[v] = c
                if ir(i + 1):
                    return True
        col.pop(v, None)
        return False
    return dict(col) if ir(0) else None


def satisfacible(phi, n):
    return any(all(any(a[abs(l) - 1] == (l > 0) for l in c) for c in phi)
               for a in itertools.product((False, True), repeat=n))


def fig1(base, camb):
    fig, ax = plt.subplots(figsize=(10, 3.8))
    x = range(8)
    w = .38
    ax.bar([i - w / 2 for i in x], base, w, color=GRIS, label="gadget correcto: r2 con F y B")
    cols = []
    for (a, b, c), n0, n1 in zip(CASOS, base, camb):
        if (n0 > 0) == (n1 > 0):
            cols.append(VERDE)
        elif n1 > 0:
            cols.append(ROJO)
        else:
            cols.append(NARANJA)
    ax.bar([i + w / 2 for i in x], camb, w, color=cols, label="cambiado: r2 con T y B")
    for i, (n0, n1) in enumerate(zip(base, camb)):
        if n1 == 0:
            ax.text(i + w / 2, .15, "0", ha="center", fontsize=8, color=NARANJA)
        if n0 == 0:
            ax.text(i - w / 2, .15, "0", ha="center", fontsize=8, color=GRIS)
    ax.set_xticks(list(x)); ax.set_xticklabels(["".join(c) for c in CASOS])
    ax.set_xlabel("caso (a b c)"); ax.set_ylabel("coloreos de 729")
    ax.set_title("Rojo: colorea de más; naranja: colorea de menos; verde: acierta", fontsize=10)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=GRIS, label="gadget correcto: r2 con F y B"),
                       Patch(color=VERDE, label="cambiado: r2 con T y B (acierta)"),
                       Patch(color=ROJO, label="cambiado: colorea de más"),
                       Patch(color=NARANJA, label="cambiado: colorea de menos (0 coloreos)")],
              fontsize=8, loc="upper left", bbox_to_anchor=(1.01, 1))
    ax.grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_casos.png"), dpi=130)
    plt.close(fig)


def fig2(datos):
    fig, ax = plt.subplots(figsize=(7.6, 3.6))
    et = list(datos)
    bien = [datos[k][0] for k in et]
    mal = [datos[k][1] for k in et]
    ax.bar(et, bien, color=VERDE, label="respuesta correcta")
    ax.bar(et, mal, bottom=bien, color=ROJO, label="respuesta equivocada")
    ax.set_ylabel("fórmulas"); ax.legend(fontsize=8, loc="lower left", framealpha=1)
    ax.set_title("La reducción con el gadget cambiado", fontsize=10)
    ax.grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_reduccion.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    base = [coloreos(GADGET, *c) for c in CASOS]
    camb = [coloreos(CAMBIADO, *c) for c in CASOS]
    print("gadget correcto: " + ", ".join(f"{''.join(c)}:{n}" for c, n in zip(CASOS, base)))
    print("gadget cambiado: " + ", ".join(f"{''.join(c)}:{n}" for c, n in zip(CASOS, camb)))
    for c, n0, n1 in zip(CASOS, base, camb):
        debe = any(x == "T" for x in c)
        if (n1 > 0) != debe:
            print(f"    {''.join(c)}: debería {'colorearse' if debe else 'no colorearse'} y "
                  f"{'se colorea' if n1 else 'no se colorea'} -> colorea de {'más' if n1 else 'menos'}")
    print(f"el gadget cambiado se colorea en los casos: {[''.join(c) for c, n in zip(CASOS, camb) if n]}")
    # r2 forzado
    r2 = {}
    for c in CASOS:
        fijo = {"T": "T", "F": "F", "B": "B", "a": c[0], "b": c[1], "c": c[2]}
        vals = set()
        for cols in itertools.product("TFB", repeat=6):
            col = dict(fijo); col.update(zip(INTERNOS, cols))
            if all(col[u] != col[v] for u, v in BASE):
                vals.add(col["r2"])
        r2["".join(c)] = "".join(sorted(vals))
    print("colores posibles de r2 sin las dos aristas finales: " + ", ".join(f"{k}:{v}" for k, v in r2.items()))
    # la reducción sobre fórmulas con todos los literales positivos
    rng = random.Random(7)
    datos = {}
    bien = mal = 0
    for _ in range(100):
        n = rng.randint(3, 6)
        phi = [rng.sample(range(1, n + 1), 3) for _ in range(rng.randint(1, 8))]
        col = tres_colorear(a_coloracion(phi, n, CAMBIADO))
        ok = (col is not None) == satisfacible(phi, n)
        bien += ok; mal += not ok
    datos["solo positivos"] = (bien, mal)
    print(f"fórmulas con todos los literales positivos: 100; la reducción cambiada responde bien en {bien}")
    # el coloreo que encuentra: todos los literales positivos en F
    phi = [[1, 2, 3], [2, 3, 4], [1, 3, 4]]
    E = a_coloracion(phi, 4, CAMBIADO)
    col = tres_colorear(E)
    nombres = {0: "T", 1: "F", 2: "B"}
    print(f"ejemplo (x1 ∨ x2 ∨ x3)(x2 ∨ x3 ∨ x4)(x1 ∨ x3 ∨ x4): ¿hay coloreo con todos los positivos en F? "
          f"{tres_colorear(E + [(x, 'T') for x in range(1, 5)]) is not None}; ¿y con alguno en T? "
          f"{any(tres_colorear(E + [(x, 'F')]) is not None for x in range(1, 5))}")
    # fórmulas generales
    bien = mal = de_mas = de_menos = insat = 0
    for i in range(150):
        n = 3
        phi = [[v if rng.random() < .5 else -v for v in rng.sample(range(1, n + 1), 3)] for _ in range(rng.randint(1, 8))]
        if i % 3 == 0:
            phi = [[s1 * 1, s2 * 2, s3 * 3] for s1 in (1, -1) for s2 in (1, -1) for s3 in (1, -1)]
            rng.shuffle(phi)
            phi = phi[:rng.choice([7, 8])]
        r = tres_colorear(a_coloracion(phi, n, CAMBIADO)) is not None
        s = satisfacible(phi, n)
        insat += not s
        bien += r == s; mal += r != s
        de_mas += r and not s; de_menos += s and not r
    datos["generales, n = 3"] = (bien, mal)
    print(f"150 fórmulas generales con 3 variables ({insat} insatisfacibles): bien {bien}, mal {mal} ({de_mas} 'sí' equivocados, {de_menos} 'no' equivocados)")
    # el gadget cambiado es el correcto con los nombres T y F intercambiados
    swap = {"T": "F", "F": "T"}
    print(f"el gadget cambiado es el correcto con T y F intercambiados: "
          f"{sorted(CAMBIADO) == sorted((swap.get(u, u), swap.get(v, v)) for u, v in GADGET)}")
    # y la reducción completa también: mismo grafo con T y F intercambiados, en fórmulas más grandes
    bien = insat = 0
    for _ in range(100):
        n = rng.randint(3, 5)
        phi = [[v if rng.random() < .5 else -v for v in rng.sample(range(1, n + 1), 3)]
               for _ in range(rng.randint(4, 14))]
        s = satisfacible(phi, n)
        insat += not s
        bien += (tres_colorear(a_coloracion(phi, n, CAMBIADO)) is not None) == s
    datos["generales, n = 3..5"] = (bien, 100 - bien)
    print(f"100 fórmulas al azar con 3 a 5 variables y 4 a 14 cláusulas ({insat} insatisfacibles): "
          f"la reducción cambiada acierta en {bien}")
    fig1(base, camb)
    fig2(datos)
    guardar_salida()
