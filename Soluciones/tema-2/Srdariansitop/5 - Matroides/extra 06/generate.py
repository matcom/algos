"""Ejercicio 6 (tema 2, clase 5): sistemas de independencia donde el goloso obtiene
menos de la mitad, y menos de epsilon veces, el óptimo.

La familia: E = {a, b_1, ..., b_m}, independientes = subconjuntos de {b_1..b_m} y {a}.
Con w(a) = 2 y w(b_i) = 1 el goloso toma a (peso 2) y el óptimo es m. Además se
comprueba la cota inferior "goloso >= óptimo / r" (r = tamaño del mayor independiente)
en todos los sistemas sobre 4 elementos con pesos al azar.
"""
import builtins
import itertools
import os
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

_SALIDA = []


def print(*a, **k):                      # imprime y guarda en salida.txt
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: naranja = lo que toma el goloso, verde = el óptimo, gris = cotas y resto,
# azul = datos experimentales.
NARANJA, VERDE, GRIS, AZUL = "#e08a1e", "#2e9e5b", "#7b8794", "#2f6fdd"


# --- código del capítulo -----------------------------------------------------------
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


def sistemas_sobre_4():
    U = [0, 1, 2, 3]
    no_vacios = [frozenset(C) for r in range(1, 5) for C in itertools.combinations(U, r)]
    sistemas = []
    for mascara in range(1 << len(no_vacios)):
        I = {frozenset()} | {X for j, X in enumerate(no_vacios) if mascara >> j & 1}
        if all(X - {x} in I for X in I for x in X):
            sistemas.append(I)
    return U, sistemas


# --- la familia del ejercicio ---------------------------------------------------------
def instancia(m, wa=2, wb=1):
    E = ["a"] + [f"b{i}" for i in range(1, m + 1)]
    w = {"a": wa, **{f"b{i}": wb for i in range(1, m + 1)}}

    def ind(S):
        return "a" not in S or len(S) == 1
    return E, w, ind


def razon(m, wa=2, wb=1):
    E, w, ind = instancia(m, wa, wb)
    return peso(goloso(E, w, ind), w), optimo(E, w, ind)


def cota_rango(N=20000, semilla=6):
    """En sistemas sobre 4 elementos con pesos al azar: goloso >= óptimo / r."""
    U, sistemas = sistemas_sobre_4()
    rng = random.Random(semilla)
    peor = {r: 1.0 for r in range(1, 5)}
    for _ in range(N):
        I = rng.choice(sistemas)
        r = max(len(X) for X in I)
        if r == 0:
            continue
        w = {e: rng.randint(1, 20) for e in U}
        g = peso(goloso(U, w, lambda S: frozenset(S) in I), w)
        o = optimo(U, w, lambda S: frozenset(S) in I)
        assert g * r >= o
        peor[r] = min(peor[r], g / o)
    return peor


# --- figuras -------------------------------------------------------------------------
def fig1():
    m = 3
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.2))
    for ax, elegido, titulo, col in ((axs[0], ["a"], "goloso: toma a y se bloquea", NARANJA),
                                    (axs[1], ["b1", "b2", "b3"], "óptimo: b1, b2, b3", VERDE)):
        E, w, _ = instancia(m, 11, 10)
        ax.bar(range(len(E)), [w[e] for e in E],
               color=[col if e in elegido else "#dde3ea" for e in E])
        ax.set_xticks(range(len(E)))
        ax.set_xticklabels(E)
        ax.set_ylim(0, 13)
        ax.set_ylabel("peso")
        tot = sum(w[e] for e in elegido)
        ax.set_title(f"{titulo}  (peso {tot})", fontsize=10)
    fig.suptitle("Independientes: {a} y los subconjuntos de {b1, b2, b3}.  "
                 "w(a) = 11, w(b_i) = 10.  Goloso 11, óptimo 30: razón 11/30 < 1/2", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_estrella_de_tres.png"), dpi=130)
    plt.close(fig)


def fig2(datos):
    fig, ax = plt.subplots(figsize=(8, 3.8))
    ms = [m for m, _, _ in datos]
    ax.plot(ms, [g / o for _, g, o in datos], "o-", color=AZUL, label="goloso / óptimo")
    ax.axhline(.5, color=GRIS, ls="--", lw=1)
    ax.text(ms[-1], .52, "1/2", ha="right", color=GRIS)
    ax.axhline(.1, color=GRIS, ls=":", lw=1)
    ax.text(ms[-1], .12, "ε = 0,1", ha="right", color=GRIS)
    ax.set_xlabel("m (cantidad de elementos b)")
    ax.set_ylabel("razón")
    ax.set_xticks(ms)
    ax.set_ylim(0, 1.05)
    ax.legend()
    ax.set_title("Con w(a) = 2 y w(b_i) = 1, la razón es 2/m (m ≥ 2): baja de 1/2 en m = 5 y de 0,1 "
                 "en m = 21", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_razon_contra_m.png"), dpi=130)
    plt.close(fig)


def fig3(peor):
    fig, ax = plt.subplots(figsize=(7, 3.6))
    rs = sorted(peor)
    ax.bar([r - .17 for r in rs], [peor[r] for r in rs], width=.34, color=AZUL,
           label="peor razón observada")
    ax.bar([r + .17 for r in rs], [1 / r for r in rs], width=.34, color=GRIS,
           label="cota 1/r")
    for r in rs:
        ax.text(r - .17, peor[r] + .02, f"{peor[r]:.2f}", ha="center", fontsize=8)
    ax.set_xticks(rs)
    ax.set_xlabel("r = tamaño del mayor independiente")
    ax.set_ylabel("goloso / óptimo")
    ax.legend(fontsize=8)
    ax.set_title("Sistemas sobre 4 elementos con pesos al azar: nunca bajo 1/r", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_cota_por_rango.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    E, w, ind = instancia(3)
    print("¿la familia con m = 3 es matroide?", es_matroide(familia(E, ind)))
    datos = []
    for m in range(1, 25):
        g, o = razon(m)
        datos.append((m, g, o))
    for m, g, o in datos[:6]:
        print(f"m = {m}: goloso {g}, óptimo {o}, razón {g/o:.3f}")
    print("primer m con razón < 1/2:", next(m for m, g, o in datos if 2 * g < o))
    print("primer m con razón < 0,1:", next(m for m, g, o in datos if 10 * g < o))
    g, o = razon(3, wa=11, wb=10)
    print("con w(a) = 11, w(b) = 10, m = 3: goloso", g, "óptimo", o)
    peor = cota_rango()
    print("peor razón observada por rango r (20000 sistemas con pesos al azar):",
          {r: round(v, 3) for r, v in peor.items()})
    fig1(); fig2(datos); fig3(peor)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
