"""Ejercicio 4 (tema 3, clase 2): CIRCUIT-SAT <=p SAT con la transformación de Tseitin.

- Un circuito es una lista de compuertas en orden topológico: ('in',), ('no', a), ('y', a, b), ('o', a, b).
  La compuerta k tiene la variable k + 1.
- Tseitin: Y da 3 cláusulas, O da 3, NO da 2, entrada 0; más la cláusula unitaria de la salida.
- Comprobación: en circuitos al azar, la fórmula es satisfacible si y solo si el circuito lo es, y los modelos de la
  fórmula están en biyección con las entradas que hacen verdadera la salida.
- Medición sobre el circuito de (x1 ∧ y1) ∨ ... ∨ (xn ∧ yn), n = 2, 4, ..., 16, contra las 2^n de la distributividad.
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
# Paleta: azul = Tseitin, naranja = distributividad, verde = compuertas Y, rojo = compuertas O, gris = entradas.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"


def tseitin(circ):
    cl = []
    for k, g in enumerate(circ):
        v = k + 1
        if g[0] == "no":
            a = g[1] + 1
            cl += [[v, a], [-v, -a]]
        elif g[0] == "y":
            a, b = g[1] + 1, g[2] + 1
            cl += [[-v, a], [-v, b], [v, -a, -b]]
        elif g[0] == "o":
            a, b = g[1] + 1, g[2] + 1
            cl += [[v, -a], [v, -b], [-v, a, b]]
    cl.append([len(circ)])                    # la salida es la última compuerta
    return cl


def evalua(circ, entradas):
    val, it = [], iter(entradas)
    for g in circ:
        if g[0] == "in":
            val.append(next(it))
        elif g[0] == "no":
            val.append(not val[g[1]])
        elif g[0] == "y":
            val.append(val[g[1]] and val[g[2]])
        else:
            val.append(val[g[1]] or val[g[2]])
    return val


def circuito_pares(n):
    circ = [("in",) for _ in range(2 * n)]                 # x_i = 2i, y_i = 2i + 1
    ys = []
    for i in range(n):
        circ.append(("y", 2 * i, 2 * i + 1))
        ys.append(len(circ) - 1)
    acc = ys[0]
    for g in ys[1:]:
        circ.append(("o", acc, g))
        acc = len(circ) - 1
    return circ


def al_azar(k, m, rng):
    circ = [("in",) for _ in range(k)]
    for _ in range(m):
        t = rng.choice(["no", "y", "o", "y", "o"])
        a = rng.randrange(len(circ))
        if t == "no":
            circ.append(("no", a))
        else:
            circ.append((t, a, rng.randrange(len(circ))))
    return circ


def modelos(cl, nv):
    res = []
    for a in itertools.product((False, True), repeat=nv):
        if all(any(a[abs(l) - 1] == (l > 0) for l in c) for c in cl):
            res.append(a)
    return res


def fig1(datos):
    ns = [d[0] for d in datos]
    fig, ax = plt.subplots(figsize=(7.6, 3.8))
    ax.semilogy(ns, [2 ** n for n in ns], "o-", color=NARANJA, label="distributividad: 2ⁿ cláusulas")
    ax.semilogy(ns, [d[2] for d in datos], "s-", color=AZUL, label="Tseitin: 6n − 2 cláusulas")
    ax.semilogy(ns, [d[1] for d in datos], "^--", color=GRIS, label="variables (entradas y compuertas): 4n − 1")
    for n, g, c, v, l in datos:
        if n in (8, 16):
            ax.annotate(f"{c} contra {2 ** n}", (n, c), textcoords="offset points", xytext=(-10, -16), fontsize=8)
    ax.set_xlabel("n"); ax.set_ylabel("cantidad")
    ax.set_title("FNC de (x₁∧y₁) ∨ … ∨ (xₙ∧yₙ): Tseitin es lineal, la distributividad exponencial", fontsize=9)
    ax.legend(fontsize=8); ax.grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_clausulas.png"), dpi=130)
    plt.close(fig)


def fig2():
    n = 3
    circ = circuito_pares(n)
    nombres = {}
    for i in range(n):
        nombres[2 * i], nombres[2 * i + 1] = f"x{i + 1}", f"y{i + 1}"
    pos = {}
    for i in range(n):
        pos[2 * i] = (0, -2 * i * 1.0 - 0.0)
        pos[2 * i + 1] = (0, -2 * i - 0.8)
    k = 2 * n
    for i in range(n):
        pos[k + i] = (1.6, -2 * i - 0.4)
    for j in range(n - 1):
        pos[k + n + j] = (3.2 + 1.2 * j, -1.4 - 1.6 * j)
    fig, ax = plt.subplots(figsize=(8.4, 4.6))
    for g_idx, g in enumerate(circ):
        if g[0] == "in":
            continue
        for e in g[1:]:
            ax.annotate("", xy=pos[g_idx], xytext=pos[e],
                        arrowprops=dict(arrowstyle="-|>", color=GRIS, shrinkA=13, shrinkB=13))
    clausulas = {"y": "(¬g ∨ a)(¬g ∨ b)(g ∨ ¬a ∨ ¬b)", "o": "(g ∨ ¬a)(g ∨ ¬b)(¬g ∨ a ∨ b)"}
    for g_idx, g in enumerate(circ):
        x, y = pos[g_idx]
        if g[0] == "in":
            ax.scatter(x, y, s=500, color=GRIS, zorder=3)
            ax.text(x, y, nombres[g_idx], ha="center", va="center", color="white", zorder=4)
        else:
            c = VERDE if g[0] == "y" else ROJO
            ax.scatter(x, y, s=700, color=c, zorder=3, marker="s")
            ax.text(x, y, ("∧" if g[0] == "y" else "∨") + f"\ng{g_idx + 1 - 2 * n}", ha="center", va="center",
                    color="white", fontsize=8, zorder=4)
    ax.text(5.6, 0.0, "cada compuerta g = a ∧ b da\n" + clausulas["y"] +
            "\n\ncada compuerta g = a ∨ b da\n" + clausulas["o"] +
            f"\n\ny la salida g{2 * n - 1} da la cláusula (g{2 * n - 1})", fontsize=8, va="top")
    ax.set_xlim(-0.6, 9.4); ax.set_ylim(-5.4, 0.6); ax.axis("off")
    ax.set_title("El circuito de (x₁∧y₁) ∨ (x₂∧y₂) ∨ (x₃∧y₃): una variable nueva por compuerta", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_circuito.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    rng = random.Random(0)
    dif = biy = total = 0
    for _ in range(400):
        k = rng.randint(1, 5)
        circ = al_azar(k, rng.randint(1, 8), rng)
        if circ[-1][0] == "in":
            circ.append(("no", len(circ) - 1))
        buenas = [e for e in itertools.product((False, True), repeat=k) if evalua(circ, e)[-1]]
        cl = tseitin(circ)
        mods = modelos(cl, len(circ))
        dif += bool(buenas) != bool(mods)
        # biyección: cada modelo, restringido a las entradas, es una entrada buena, y hay uno por entrada
        entradas = [tuple(m[i] for i in range(k)) for m in mods]
        biy += sorted(entradas) != sorted(buenas) or any(list(m) != evalua(circ, m[:k]) for m in mods)
        total += 1
    print(f"{total} circuitos al azar (hasta 5 entradas y 8 compuertas): satisfacibilidad distinta en {dif}; "
          f"modelos que no son exactamente una extensión por entrada buena: {biy}")
    datos = []
    for n in range(2, 17, 2):
        circ = circuito_pares(n)
        cl = tseitin(circ)
        g = sum(1 for c in circ if c[0] != "in")
        datos.append((n, len(circ), len(cl), len(circ), sum(map(len, cl))))
        print(f"n = {n:2d}: {g} compuertas ({n} Y, {n - 1} O) y {2 * n} entradas; Tseitin {len(cl)} cláusulas, "
              f"{len(circ)} variables, {sum(map(len, cl))} literales; distributividad {2 ** n} cláusulas, "
              f"{n * 2 ** n} literales")
    for n in (2, 3, 4):
        circ = circuito_pares(n)
        cl = tseitin(circ)
        mods = modelos(cl, len(circ))
        buenas = sum(1 for e in itertools.product((False, True), repeat=2 * n) if evalua(circ, e)[-1])
        print(f"n = {n}: la fórmula de Tseitin tiene {len(mods)} modelos y el circuito {buenas} entradas buenas")
    fig1(datos)
    fig2()
    guardar_salida()
