"""Ejercicio 3 (tema 3, clase 2): toda FNC de (x1 ∧ y1) ∨ ... ∨ (xn ∧ yn) tiene al menos 2^n cláusulas.

- Distributividad: una cláusula (z1 ∨ ... ∨ zn) por cada elección zi ∈ {xi, yi}; se comprueba la equivalencia.
- Para n <= 4: se enumeran todas las cláusulas (3^(2n)) que la fórmula implica, se comprueba que toda cláusula
  implicada que falla en la asignación alfa_c contiene a todos los z_i(c), y se calcula por fuerza bruta el
  mínimo número de cláusulas implicadas que cubre todas las asignaciones que hacen falsa la fórmula.
- Variables: x_i es 2i, y_i es 2i + 1. Una cláusula es un par (positivos, negativos) de máscaras de bits.
"""
import builtins
import itertools
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

_SALIDA = []


def print(*a, **k):
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


def guardar_salida():
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")


OUT = os.path.dirname(os.path.abspath(__file__))
# Paleta: azul = la fórmula, naranja = la FNC, rojo = cláusula falsa, gris = referencias.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"


def phi(n, a):
    return any(a >> (2 * i) & 1 and a >> (2 * i + 1) & 1 for i in range(n))


def clausula_vale(pos, neg, a):
    return (pos & a) != 0 or (neg & ~a) != 0


def distributiva(n):
    """Una cláusula por elección c en {0, 1}^n: c_i = 0 elige x_i, c_i = 1 elige y_i."""
    return [(sum(1 << (2 * i + c[i]) for i in range(n)), 0) for c in itertools.product((0, 1), repeat=n)]


def alfa(n, c):
    """Lo elegido falso, lo otro verdadero."""
    return sum(1 << (2 * i + 1 - c[i]) for i in range(n))


def fig1(ns_exh, minimos):
    ns = list(range(1, 17))
    fig, ax = plt.subplots(figsize=(7.6, 3.8))
    ax.semilogy(ns, [2 ** n for n in ns], "o-", color=NARANJA, ms=4, label="cláusulas de la FNC: 2ⁿ (cada una con n literales)")
    ax.semilogy(ns, [2 * n for n in ns], "s-", color=AZUL, ms=4, label="literales de la fórmula: 2n")
    ax.scatter(ns_exh, minimos, s=140, facecolors="none", edgecolors=ROJO, lw=2, label="mínimo por fuerza bruta (n ≤ 4)", zorder=3)
    ax.set_xlabel("n"); ax.set_ylabel("cantidad")
    ax.set_title("Toda FNC equivalente es exponencialmente más grande que la fórmula", fontsize=10)
    ax.legend(fontsize=8); ax.grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_tamano.png"), dpi=130)
    plt.close(fig)


def fig2(n=3):
    cs = list(itertools.product((0, 1), repeat=n))
    D = distributiva(n)
    M = np.array([[0 if clausula_vale(p, q, alfa(n, c)) else 1 for (p, q) in D] for c in cs])
    nombre = lambda c: "".join("xy"[b] + str(i + 1) for i, b in enumerate(c))
    fig, ax = plt.subplots(figsize=(6.6, 5))
    ax.imshow(M, cmap=plt.matplotlib.colors.ListedColormap(["#f2f2f2", ROJO]))
    ax.set_xticks(range(len(D))); ax.set_yticks(range(len(cs)))
    ax.set_xticklabels(["(" + " ∨ ".join(("x", "y")[b] + str(i + 1) for i, b in enumerate(c)) + ")" for c in cs],
                       rotation=60, ha="right", fontsize=7)
    ax.set_yticklabels([f"α: {nombre(c)} falsas" for c in cs], fontsize=7)
    ax.set_title("n = 3: la asignación α_c hace falsa exactamente una cláusula, D_c", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_asignaciones.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    for n in range(1, 11):
        D = distributiva(n)
        eq = all(phi(n, a) == all(clausula_vale(p, q, a) for p, q in D) for a in range(1 << (2 * n))) if n <= 8 else None
        if n in (1, 2, 3, 4, 8, 10):
            print(f"n = {n}: la distributividad da {len(D)} cláusulas de {n} literales"
                  + (f"; equivalente a la fórmula en las {1 << (2 * n)} asignaciones: {eq}" if eq is not None else ""))
    ns_exh, minimos = [], []
    for n in range(1, 5):
        V = 2 * n
        todas = range(1 << V)
        falsas = [a for a in todas if not phi(n, a)]
        verdaderas = [a for a in todas if phi(n, a)]
        implicadas = []
        for signos in itertools.product((0, 1, 2), repeat=V):        # 0: no está, 1: positiva, 2: negativa
            pos = sum(1 << v for v in range(V) if signos[v] == 1)
            neg = sum(1 << v for v in range(V) if signos[v] == 2)
            if pos == 0 and neg == 0:
                continue
            if all(clausula_vale(pos, neg, a) for a in verdaderas):
                implicadas.append((pos, neg))
        # el lema: toda implicada que falla en alfa_c contiene positivos a todos los z_i(c)
        malas = 0
        for c in itertools.product((0, 1), repeat=n):
            ac = alfa(n, c)
            z = sum(1 << (2 * i + c[i]) for i in range(n))
            for pos, neg in implicadas:
                if not clausula_vale(pos, neg, ac) and (pos & z) != z:
                    malas += 1
        # primas: implicadas minimales
        minimales = [d for d in implicadas
                     if not any(e != d and (e[0] & d[0]) == e[0] and (e[1] & d[1]) == e[1] for e in implicadas)]
        # mínimo de cláusulas implicadas que cubren todas las asignaciones falsas (cubrir con primas basta)
        cubre = [frozenset(i for i, a in enumerate(falsas) if not clausula_vale(p, q, a)) for p, q in minimales]
        objetivo = frozenset(range(len(falsas)))
        minimo = None
        for r in range(1, len(cubre) + 1):
            if any(frozenset().union(*comb) == objetivo for comb in itertools.combinations(cubre, r)):
                minimo = r
                break
        ns_exh.append(n); minimos.append(minimo)
        print(f"n = {n}: {len(implicadas)} cláusulas implicadas de {3 ** V - 1}; {len(minimales)} minimales "
              f"(todas positivas con un literal de cada par: "
              f"{sorted(minimales) == sorted(distributiva(n))}); implicadas que fallan en algún α_c sin contener "
              f"todos los z_i: {malas}; asignaciones falsas {len(falsas)} = 3^n; FNC mínima: {minimo} cláusulas")
    fig1(ns_exh, minimos)
    fig2(3)
    guardar_salida()
