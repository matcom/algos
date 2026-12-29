"""Ejercicio 2 (tema 3, clase 3): quitar cada una de las 12 aristas del gadget de cláusula.

El gadget de la §7: dos O encadenados, p1 q1 r1 (entradas a, b) y p2 q2 r2 (entradas r1, c), con r2 unido a F y a B.
Para cada arista se construye el gadget sin ella, y en los 8 casos de (a, b, c) en {T, F}^3 se cuentan los coloreos
de los 6 vértices internos (3^6 = 729) con la paleta y las entradas fijas. Un caso "cambia" si pasa de colorearse a
no colorearse o al revés.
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
# Paleta: verde = el caso se colorea, rojo = no se colorea, naranja = cambia respecto del gadget completo, gris = resto.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"

INTERNOS = ["p1", "q1", "r1", "p2", "q2", "r2"]
GADGET = [("p1", "q1"), ("q1", "r1"), ("p1", "r1"), ("p1", "a"), ("q1", "b"),
          ("p2", "q2"), ("q2", "r2"), ("p2", "r2"), ("p2", "r1"), ("q2", "c"),
          ("r2", "F"), ("r2", "B")]
CASOS = list(itertools.product("TF", repeat=3))


def coloreos(gadget, a, b, c):
    fijo = {"T": "T", "F": "F", "B": "B", "a": a, "b": b, "c": c}
    n = 0
    for cols in itertools.product("TFB", repeat=6):
        col = dict(fijo)
        col.update(zip(INTERNOS, cols))
        n += all(col[u] != col[v] for u, v in gadget)
    return n


def fig1(tabla, base):
    fig, ax = plt.subplots(figsize=(9.2, 5.4))
    for i, (arista, cnt) in enumerate(tabla):
        for j, caso in enumerate(CASOS):
            ok = cnt[j] > 0
            cambia = ok != (base[j] > 0)
            col = NARANJA if cambia else (VERDE if ok else ROJO)
            ax.add_patch(plt.Rectangle((j, -i), 1, 1, facecolor=col, edgecolor="white"))
            ax.text(j + .5, -i + .5, str(cnt[j]), ha="center", va="center", fontsize=8, color="white")
    for j, caso in enumerate(CASOS):
        ax.text(j + .5, 1.3, "".join(caso), ha="center", fontsize=9)
    for i, (arista, _) in enumerate(tabla):
        ax.text(-.15, -i + .5, arista, ha="right", va="center", fontsize=9)
    ax.set_xlim(-2.2, 8.2); ax.set_ylim(-len(tabla) + 1 - .2, 1.8); ax.axis("off")
    ax.set_title("Coloreos de 729 por caso (a b c). Verde: se colorea; rojo: no; naranja: cambia al quitar la arista",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_tabla.png"), dpi=130)
    plt.close(fig)


def fig2(base, sin_r2B, sin_r2F):
    fig, ax = plt.subplots(figsize=(8.4, 3.6))
    x = range(8)
    w = .27
    ax.bar([i - w for i in x], base, w, color=GRIS, label="gadget completo")
    ax.bar(list(x), sin_r2B, w, color=AZUL, label="sin (r2, B)")
    ax.bar([i + w for i in x], sin_r2F, w, color=ROJO, label="sin (r2, F)")
    ax.set_xticks(list(x)); ax.set_xticklabels(["".join(c) for c in CASOS])
    ax.set_xlabel("caso (a b c)"); ax.set_ylabel("coloreos de 729")
    ax.set_title("Quitar (r2, B) no cambia ningún caso; quitar (r2, F) deja colorear FFF", fontsize=10)
    ax.legend(fontsize=8); ax.grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_r2.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    base = [coloreos(GADGET, *c) for c in CASOS]
    print("gadget completo: " + ", ".join(f"{''.join(c)}:{n}" for c, n in zip(CASOS, base)))
    tabla = []
    sobran = []
    por_arista = {}
    for e in GADGET:
        g = [x for x in GADGET if x != e]
        cnt = [coloreos(g, *c) for c in CASOS]
        cambian = ["".join(c) for c, n, n0 in zip(CASOS, cnt, base) if (n > 0) != (n0 > 0)]
        nombre = f"({e[0]}, {e[1]})"
        tabla.append((nombre, cnt))
        por_arista[e] = cnt
        if not cambian:
            sobran.append(nombre)
        print(f"sin {nombre:9s}: " + ", ".join(f"{''.join(c)}:{n}" for c, n in zip(CASOS, cnt))
              + f"  -> cambian: {cambian if cambian else 'ninguno'}")
    print(f"aristas que sobran (ningún caso cambia): {sobran}")
    # ¿se pueden quitar dos a la vez?
    pares = []
    for e1, e2 in itertools.combinations(GADGET, 2):
        g = [x for x in GADGET if x not in (e1, e2)]
        if all((coloreos(g, *c) > 0) == (n0 > 0) for c, n0 in zip(CASOS, base)):
            pares.append((e1, e2))
    print(f"pares de aristas que se pueden quitar juntas sin cambiar ningún caso: {pares}")
    # sin (r2, B): qué colores puede tomar r2 en el caso FFF antes de la arista (r2, F)
    g = [x for x in GADGET if x not in (("r2", "B"), ("r2", "F"))]
    fijo = {"T": "T", "F": "F", "B": "B", "a": "F", "b": "F", "c": "F"}
    r2s = set()
    for cols in itertools.product("TFB", repeat=6):
        col = dict(fijo); col.update(zip(INTERNOS, cols))
        if all(col[u] != col[v] for u, v in g):
            r2s.add(col["r2"])
    print(f"en el caso FFF, sin las dos aristas de r2, r2 solo puede ser: {sorted(r2s)}")
    fig1(tabla, base)
    fig2(base, por_arista[("r2", "B")], por_arista[("r2", "F")])
    guardar_salida()
