"""Ejercicio 3 (tema 3, clase 6): set cover con costos 1 donde el óptimo usa 2 conjuntos y el goloso k.

- Construcción: grupos G_1, ..., G_k con |G_i| = 2^i, cada uno partido en mitades A_i y B_i de 2^(i-1) elementos.
  Conjuntos: A = unión de los A_i, B = unión de los B_i (2^k - 1 elementos cada uno) y S_i = G_i.
  n = 2^(k+1) - 2 elementos.
- set_cover_goloso del capítulo (§10), con un registro de cada paso que comprueba que el mínimo del precio es único.
- Óptimo por fuerza bruta (hay k + 2 conjuntos), razón k / 2, comparada con H_n y ln n.
"""
import builtins
import itertools
import math
import os
from fractions import Fraction

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

_SALIDA = []


def print(*a, **k):
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


def guardar_salida():
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")


OUT = os.path.dirname(os.path.abspath(__file__))
# Paleta: verde = los dos conjuntos del óptimo (A arriba, B abajo), naranja = los S_i del goloso, gris = guías.
VERDE, NARANJA, AZUL, GRIS, ROJO = "#2e9e5b", "#e08a1e", "#2f6fdd", "#9aa5b1", "#d64545"


def set_cover_goloso(U, conjuntos, costo, pasos=None):
    falta, elegidos, precio = set(U), [], {}
    while falta:
        cand = [j for j in range(len(conjuntos)) if conjuntos[j] & falta]
        precios = {j: Fraction(costo[j], len(conjuntos[j] & falta)) for j in cand}
        j = min(cand, key=lambda j: precios[j])
        if pasos is not None:
            mejor = precios[j]
            pasos.append(dict(elegido=j, nuevos={i: len(conjuntos[i] & falta) for i in cand},
                              empate=sum(p == mejor for p in precios.values()) > 1))
        nuevos = conjuntos[j] & falta
        for e in nuevos:
            precio[e] = Fraction(costo[j], len(nuevos))
        falta -= nuevos
        elegidos.append(j)
    return elegidos, precio


def set_cover_optimo(U, conjuntos, costo):
    return min(sum(costo[j] for j in T)
               for r in range(1, len(conjuntos) + 1)
               for T in itertools.combinations(range(len(conjuntos)), r)
               if set().union(*(conjuntos[j] for j in T)) >= U)


def instancia(k):
    """Elementos ('A', i, x) y ('B', i, x). Conjuntos: 0 = A, 1 = B, 1 + i = S_i (i = 1..k)."""
    A = {("A", i, x) for i in range(1, k + 1) for x in range(2 ** (i - 1))}
    B = {("B", i, x) for i in range(1, k + 1) for x in range(2 ** (i - 1))}
    S = [{e for e in A | B if e[1] == i} for i in range(1, k + 1)]
    return A | B, [A, B] + S


def nombre(j):
    return "A" if j == 0 else ("B" if j == 1 else "S%d" % (j - 1))


def H(d):
    return sum(Fraction(1, i) for i in range(1, d + 1))


def informe():
    filas = []
    for k in range(2, 13):
        U, C = instancia(k)
        costo = [1] * len(C)
        pasos = []
        eleg, _ = set_cover_goloso(U, C, costo, pasos)
        opt = set_cover_optimo(U, C, costo)
        n = len(U)
        assert n == 2 ** (k + 1) - 2 and len(eleg) == k and opt == 2 and not any(p["empate"] for p in pasos)
        filas.append((k, n, len(eleg), opt))
        if k == 4:
            print("k = 4, paso a paso (elementos nuevos que ofrece cada conjunto):")
            for t, p in enumerate(pasos, 1):
                print("  paso %d: %s -> elige %s" % (
                    t, ", ".join("%s:%d" % (nombre(j), c) for j, c in sorted(p["nuevos"].items())), nombre(p["elegido"])))
        print("k = %2d: n = %5d, goloso %2d conjuntos %s, óptimo %d, razón %s, H_n = %.2f, ln n = %.2f, empates: no" % (
            k, n, len(eleg), [nombre(j) for j in eleg] if k <= 5 else "", opt, Fraction(len(eleg), opt),
            float(H(n)), math.log(n)))
    return filas


def fig1():
    k = 4
    fig, ax = plt.subplots(figsize=(10, 3.6))
    x = 0
    for i in range(k, 0, -1):
        w = 2 ** (i - 1)
        ax.add_patch(Rectangle((x, 1), w, 1, fc="#d7f0df", ec="white", lw=1))
        ax.add_patch(Rectangle((x, 0), w, 1, fc="#d7f0df", ec="white", lw=1))
        ax.add_patch(Rectangle((x + 0.05, -0.05), w - 0.1, 2.1, fill=False, ec=NARANJA, lw=2.5))
        ax.text(x + w / 2, 2.2 + (0.55 if i == 1 else 0), "S%d (%d)\npaso %d" % (i, 2 ** i, k - i + 1),
                ha="center", fontsize=8.5, color=NARANJA)
        for y in (0, 1):
            ax.text(x + w / 2, y + 0.5, str(w), ha="center", va="center", fontsize=9)
        x += w
    ax.add_patch(Rectangle((0, 1), x, 1, fill=False, ec=VERDE, lw=2.5, ls="--"))
    ax.add_patch(Rectangle((0, 0), x, 1, fill=False, ec=VERDE, lw=2.5, ls="--"))
    ax.text(-0.3, 1.5, "A (%d)" % (2 ** k - 1), ha="right", va="center", color=VERDE, fontsize=10)
    ax.text(-0.3, 0.5, "B (%d)" % (2 ** k - 1), ha="right", va="center", color=VERDE, fontsize=10)
    ax.set_xlim(-2.5, x + 0.5)
    ax.set_ylim(-0.4, 3.5)
    ax.axis("off")
    ax.set_title("k = 4, n = %d: el óptimo usa A y B (verde); el goloso toma S4, S3, S2, S1 (naranja), "
                 "porque 2^i > 2^i - 1" % (2 ** (k + 1) - 2), fontsize=9.5)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_construccion.png"), dpi=130)
    plt.close(fig)


def fig2(filas):
    fig, ax = plt.subplots(figsize=(7.5, 4.3))
    ns = [f[1] for f in filas]
    ax.semilogx(ns, [f[2] / f[3] for f in filas], "o-", color=NARANJA, label="razón del goloso = k / 2")
    ax.semilogx(ns, [float(H(n)) for n in ns], "s--", color=AZUL, label="H_n (teorema 9)")
    ax.semilogx(ns, [math.log2(n + 2) / 2 - 0.5 for n in ns], ":", color=GRIS, label="(log2(n + 2) - 1) / 2")
    ax.set_xlabel("n = 2^(k+1) - 2 (escala log)")
    ax.set_ylabel("razón")
    ax.set_title("La razón crece como log n: no la acota ninguna constante", fontsize=10)
    ax.legend(fontsize=9)
    ax.grid(alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_razon.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    filas = informe()
    fig1()
    fig2(filas)
    guardar_salida()
