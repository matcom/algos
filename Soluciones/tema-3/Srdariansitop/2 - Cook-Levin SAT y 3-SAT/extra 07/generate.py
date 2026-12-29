"""Ejercicio 7 (tema 3, clase 2): por qué (a ∨ b ∨ c) no se parte en cláusulas de dos literales.

- Intentos naturales de partir (a ∨ b ∨ c) con variables nuevas y cláusulas de 2 literales: para cada uno, las
  asignaciones de (a, b, c) en que la proyección (¿hay extensión?) difiere de la cláusula.
- Exhaustivo: todas las relaciones sobre (a, b, c) que se obtienen proyectando una 2-FNC con 0, 1 o 2 variables
  nuevas (clausura por intersección de los conjuntos de modelos de las cláusulas). (a ∨ b ∨ c) no está entre ellas.
- La razón: los modelos de una 2-FNC son cerrados bajo la mayoría coordenada a coordenada, la proyección conserva
  esa propiedad, y los modelos 100, 010, 001 de (a ∨ b ∨ c) tienen mayoría 000, que no es modelo.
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
# Paleta: verde = modelo, rojo = no modelo, azul = relaciones alcanzables, naranja = la mayoría, gris = referencias.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"


def clausulas_2(V):
    """Todas las cláusulas de 1 o 2 literales no tautológicas sobre V variables (literales ±(i+1))."""
    lits = [s * (i + 1) for i in range(V) for s in (1, -1)]
    res = [[l] for l in lits]
    res += [[l, m] for l, m in itertools.combinations(lits, 2) if l != -m]
    return res


def mascara(cl, V):
    """Conjunto de modelos como entero de 2^V bits."""
    m = 0
    for a in range(1 << V):
        if any((a >> (abs(l) - 1) & 1) == (l > 0) for l in cl):
            m |= 1 << a
    return m


def proyecta(mod, V, keep=3):
    r = 0
    for a in range(1 << V):
        if mod >> a & 1:
            r |= 1 << (a & ((1 << keep) - 1))
    return r


def clausura(V):
    masks = sorted({mascara(c, V) for c in clausulas_2(V)})
    todo = (1 << (1 << V)) - 1
    vistos = {todo}
    frontera = [todo]
    while frontera:
        nueva = []
        for S in frontera:
            for M in masks:
                T = S & M
                if T not in vistos:
                    vistos.add(T)
                    nueva.append(T)
        frontera = nueva
    return vistos


def mayoria(u, v, w):
    return (u & v) | (u & w) | (v & w)


def cerrado_mayoria(rel):
    ms = [a for a in range(8) if rel >> a & 1]
    return all(rel >> mayoria(u, v, w) & 1 for u in ms for v in ms for w in ms)


OBJETIVO = sum(1 << a for a in range(8) if a != 0)        # (a ∨ b ∨ c): todo salvo 000


def verdad(rel):
    return "".join("1" if rel >> a & 1 else "0" for a in range(8))


def fig1():
    fig, ax = plt.subplots(figsize=(8.2, 2.9))
    filas = [("100", "a"), ("010", "b"), ("001", "c")]
    for r, (bits, _) in enumerate(filas):
        for k, b in enumerate(bits):
            ax.text(k, -r, b, ha="center", va="center", fontsize=13, color="white",
                    bbox=dict(boxstyle="round", fc=VERDE))
        ax.text(3.3, -r, "modelo de (a ∨ b ∨ c)", va="center", fontsize=9)
    ax.plot([-0.5, 2.5], [-2.55, -2.55], color="black", lw=1)
    for k in range(3):
        ax.text(k, -3.2, "0", ha="center", va="center", fontsize=13, color="white", bbox=dict(boxstyle="round", fc=ROJO))
    ax.text(3.3, -3.2, "mayoría columna a columna: 000, no es modelo", va="center", fontsize=9, color=ROJO)
    for k, n in enumerate("abc"):
        ax.text(k, 0.8, n, ha="center", fontsize=11)
    ax.set_xlim(-0.8, 8); ax.set_ylim(-3.7, 1.2); ax.axis("off")
    ax.set_title("Los modelos de una 2-FNC son cerrados bajo la mayoría; los de (a ∨ b ∨ c) no", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_mayoria.png"), dpi=130)
    plt.close(fig)


def fig2(alcanzables, cerradas):
    fig, ax = plt.subplots(figsize=(7.6, 3.6))
    etiquetas = ["relaciones sobre\n(a, b, c)", "cerradas bajo\nla mayoría", "proyección de 2-FNC\ncon 0 nuevas",
                 "… con 1 nueva", "… con 2 nuevas"]
    valores = [256, cerradas] + alcanzables
    ax.bar(etiquetas, valores, color=[GRIS, NARANJA, AZUL, AZUL, AZUL])
    for i, v in enumerate(valores):
        ax.text(i, v + 4, str(v), ha="center", fontsize=9)
    ax.set_ylabel("relaciones"); ax.set_ylim(0, 290)
    ax.set_title("Con 0, 1 o 2 variables nuevas se obtienen las mismas 166 relaciones; (a ∨ b ∨ c) no está",
                 fontsize=9)
    ax.tick_params(axis="x", labelsize=8); ax.grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_alcanzables.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    rng = random.Random(0)
    # intentos naturales: a = 1, b = 2, c = 3, nuevas 4 y 5
    intentos = {
        "(a ∨ y)(¬y ∨ b)(¬y ∨ c)": [[1, 4], [-4, 2], [-4, 3]],
        "(a ∨ y)(¬y ∨ b)(b ∨ c)": [[1, 4], [-4, 2], [2, 3]],
        "(a ∨ y)(¬y ∨ z)(¬z ∨ b)(¬z ∨ c)": [[1, 4], [-4, 5], [-5, 2], [-5, 3]],
        "(a ∨ b)(b ∨ c)(a ∨ c)": [[1, 2], [2, 3], [1, 3]],
        "(a ∨ y)(b ∨ ¬y)(c ∨ y)": [[1, 4], [2, -4], [3, 4]],
    }
    for nombre, cl in intentos.items():
        V = max(abs(l) for c in cl for l in c)
        modelos = (1 << (1 << V)) - 1
        for c in cl:
            modelos &= mascara(c, V)
        proj = proyecta(modelos, V)
        malas = [format(a, "03b")[::-1] for a in range(8) if (proj >> a & 1) != (OBJETIVO >> a & 1)]
        print(f"intento {nombre}: difiere de (a ∨ b ∨ c) en abc = {malas}")
    # exhaustivo
    alc = []
    for V in (3, 4, 5):
        rels = {proyecta(S, V) for S in clausura(V)}
        alc.append(len(rels))
        print(f"2-FNC sobre (a, b, c) y {V - 3} variables nuevas: {len(rels)} relaciones distintas sobre (a, b, c); "
              f"(a ∨ b ∨ c) entre ellas: {OBJETIVO in rels}; todas cerradas bajo la mayoría: "
              f"{all(cerrado_mayoria(r) for r in rels)}")
    cerradas = sum(cerrado_mayoria(r) for r in range(256))
    print(f"relaciones sobre 3 variables cerradas bajo la mayoría: {cerradas} de 256; (a ∨ b ∨ c) cerrada: "
          f"{cerrado_mayoria(OBJETIVO)}")
    # comprobación al azar: modelos de 2-FNC cerrados bajo la mayoría
    malas = 0
    for _ in range(300):
        V = rng.randint(3, 7)
        cs = clausulas_2(V)
        phi = rng.sample(cs, rng.randint(1, 8))
        mods = [a for a in range(1 << V) if all(any((a >> (abs(l) - 1) & 1) == (l > 0) for l in c) for c in phi)]
        S = set(mods)
        malas += any(mayoria(u, v, w) not in S for u in mods[:12] for v in mods[:12] for w in mods[:12])
    print(f"300 2-FNC al azar con 3 a 7 variables: modelos no cerrados bajo la mayoría en {malas}")
    fig1()
    fig2(alc, cerradas)
    guardar_salida()
