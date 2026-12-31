"""Ejercicio 10 (tema 2, clase 5): sobre la intersección de dos matroides el goloso
obtiene al menos la mitad del óptimo.

Para todos los pares de matroides sobre 4 elementos (68 x 68) y pesos al azar (con
empates), se comprueba w(G) >= OPT/2 y el lema de la demostración: si O_t son los
elementos del óptimo que el goloso rechazó por el matroide t, entonces
w((O ∩ G) ∪ O_t) <= w(G) para t = 1, 2. También la cota justa en el camino de 3 aristas.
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

# Paleta: naranja = goloso, azul = rechazado por el matroide 1, morado = por el 2,
# verde = óptimo, gris = cotas.
NARANJA, AZUL, MORADO, VERDE, GRIS = "#e08a1e", "#2f6fdd", "#8e44ad", "#2e9e5b", "#7b8794"


# --- código del capítulo -----------------------------------------------------------
def goloso(E, w, independiente):
    S = []
    for e in sorted(E, key=lambda e: -w[e]):
        if independiente(S + [e]):
            S.append(e)
    return S


def peso(S, w):
    return sum(w[e] for e in S)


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


# --- goloso con registro del motivo de cada rechazo ---------------------------------
def goloso_con_motivos(E, w, I1, I2):
    S, en_el_momento = [], {}
    for e in sorted(E, key=lambda e: -w[e]):
        en_el_momento[e] = frozenset(S)
        if frozenset(S + [e]) in I1 and frozenset(S + [e]) in I2:
            S.append(e)
    return S, en_el_momento


def reparto(O, G, en_el_momento, I1):
    """O_1: rechazados porque S + o no está en I1; O_2: el resto de O \\ G."""
    O1 = {o for o in O if o not in G and en_el_momento[o] | {o} not in I1}
    O2 = {o for o in O if o not in G and o not in O1}
    return O1, O2


def barrido(rondas=3, semilla=10):
    U, sistemas = sistemas_sobre_4()
    M = [I for I in sistemas if es_matroide(I)]
    rng = random.Random(semilla)
    razones, lemas = [], []
    casos = 0
    for I1 in M:
        for I2 in M:
            I = I1 & I2
            for _ in range(rondas):
                w = {e: rng.randint(0, 5) for e in U}
                G, momento = goloso_con_motivos(U, w, I1, I2)
                assert G == goloso(U, w, lambda S: frozenset(S) in I)
                O = max(I, key=lambda X: peso(X, w))
                wG, wO = peso(G, w), peso(O, w)
                assert 2 * wG >= wO
                O1, O2 = reparto(O, G, momento, I1)
                comun = set(O) & set(G)
                for t, Ot, It in ((1, O1, I1), (2, O2, I2)):
                    assert frozenset(comun | Ot) in It          # es independiente en M_t
                    assert peso(comun | Ot, w) <= wG             # el lema
                    for o in Ot:                                 # y fue rechazado por M_t
                        assert momento[o] | {o} not in It
                if wO > 0:
                    razones.append(wG / wO)
                    lemas.append((peso(comun | O1, w) / max(wG, 1e-9),
                                  peso(comun | O2, w) / max(wG, 1e-9)))
                casos += 1
    return len(M), casos, razones, lemas


# --- el camino de 3 aristas como intersección de dos particiones ------------------------
P4 = [("a", "b"), ("b", "c"), ("c", "d")]          # lado izquierdo {a, c}, derecho {b, d}
IZQ = {"a", "c"}


def p4_particiones():
    E = P4

    def lado(S, cual):
        vs = [x for e in S for x in e if (x in IZQ) == cual]
        return len(vs) == len(set(vs))
    fam = {frozenset(C) for r in range(4) for C in itertools.combinations(E, r)}
    I1 = {X for X in fam if lado(X, True)}
    I2 = {X for X in fam if lado(X, False)}
    return E, I1, I2


def justa(delta):
    E, I1, I2 = p4_particiones()
    w = {("a", "b"): 1, ("b", "c"): 1 + delta, ("c", "d"): 1}
    G, momento = goloso_con_motivos(E, w, I1, I2)
    O = max(I1 & I2, key=lambda X: peso(X, w))
    O1, O2 = reparto(O, G, momento, I1)
    return peso(G, w), peso(O, w), G, O, O1, O2


# --- figuras -------------------------------------------------------------------------
def fig1():
    _, _, G, O, O1, O2 = justa(.5)
    E, I1, I2 = p4_particiones()
    print("camino de 3 aristas (izquierdo {a, c}, derecho {b, d}), pesos 1, 1.5, 1:")
    print("  ¿cada partición es matroide?", es_matroide(I1), es_matroide(I2),
          " ¿la intersección?", es_matroide(I1 & I2))
    print("  goloso", G, " óptimo", sorted(O), " O_1 (por el lado izquierdo)", sorted(O1),
          " O_2 (por el derecho)", sorted(O2))
    pos = {"a": (0, 0), "b": (1.4, 0), "c": (2.8, 0), "d": (4.2, 0)}
    w = {("a", "b"): "1", ("b", "c"): "1,5", ("c", "d"): "1"}
    fig, ax = plt.subplots(figsize=(8, 2.6))
    for e in P4:
        c = NARANJA if e in G else AZUL if e in O1 else MORADO
        (x1, y1), (x2, y2) = pos[e[0]], pos[e[1]]
        ax.plot([x1, x2], [y1, y2], color=c, lw=6)
        etiqueta = {NARANJA: "goloso", AZUL: "O₁: choca en el lado izquierdo (c)",
                    MORADO: "O₂: choca en el lado derecho (b)"}[c]
        ax.text((x1 + x2) / 2, .28, f"w = {w[e]}", ha="center", fontsize=9)
        ax.text((x1 + x2) / 2, -.42, etiqueta, ha="center", fontsize=8, color=c)
    for v, (x, y) in pos.items():
        ax.add_patch(plt.Circle((x, y), .2, color="#333" if v in IZQ else "#777", zorder=3))
        ax.text(x, y, v, color="white", ha="center", va="center", zorder=4)
    ax.set_xlim(-.6, 4.8)
    ax.set_ylim(-.8, .7)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Cada parte del óptimo pesa a lo sumo w(G) = 1,5; juntas, 2 ≤ 2·1,5. "
                 "Con w(bc) → 1, la razón → 1/2", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_reparto.png"), dpi=130)
    plt.close(fig)


def fig2(razones):
    fig, ax = plt.subplots(figsize=(7.5, 3.4))
    ax.hist(razones, bins=[.475 + .05 * i for i in range(12)], color=AZUL, edgecolor="white")
    ax.set_yscale("log")
    ax.axvline(.5, color="#d64545", ls="--")
    ax.set_xlabel("peso del goloso / peso óptimo")
    ax.set_ylabel("instancias (escala log)")
    ax.set_title(f"{len(razones)} instancias (pares de matroides sobre 4 elementos, pesos "
                 f"0 a 5): mínimo {min(razones):.2f}", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_razones.png"), dpi=130)
    plt.close(fig)


def fig3(lemas):
    fig, ax = plt.subplots(figsize=(4.8, 4.6))
    xs = [a for a, _ in lemas]
    ys = [b for _, b in lemas]
    ax.scatter(xs, ys, s=10, alpha=.25, color=MORADO)
    ax.plot([0, 1, 1], [1, 1, 0], color=GRIS, ls="--")
    ax.text(1.02, .5, "w(O′₁) = w(G)", rotation=90, fontsize=8, color=GRIS, va="center")
    ax.set_xlim(0, 1.15)
    ax.set_ylim(0, 1.15)
    ax.set_xlabel("w(O′₁) / w(G)")
    ax.set_ylabel("w(O′₂) / w(G)")
    ax.set_title("El lema: las dos partes del óptimo\nquedan dentro del cuadrado", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_lema.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    nM, casos, razones, lemas = barrido()
    print("matroides sobre 4 elementos:", nM, "; pares:", nM * nM, "; instancias con pesos:",
          casos)
    print("  goloso >= óptimo/2 en todas; lema w((O∩G) ∪ O_t) <= w(G) en todas")
    print("  instancias con óptimo > 0:", len(razones))
    print("  razón mínima:", round(min(razones), 3), " instancias con razón exactamente 1/2:",
          sum(abs(r - .5) < 1e-12 for r in razones), " con goloso < óptimo:",
          sum(r < 1 for r in razones))
    print("  máximo de w(O'_t)/w(G):", round(max(max(a, b) for a, b in lemas), 3))
    for d in (.5, .1, .01):
        g, o, *_ = justa(d)
        print(f"camino de 3 aristas, w(bc) = 1 + {d}: goloso {g}, óptimo {o}, razón {g/o:.3f}")
    fig1(); fig2(razones); fig3(lemas)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
