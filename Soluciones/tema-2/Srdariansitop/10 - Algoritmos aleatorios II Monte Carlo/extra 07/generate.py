"""Ejercicio 7 (tema 2, clase 10): decidir P = Q evaluando en un punto al azar.

- Representa cada polinomio como un árbol de expresión (sumas, restas, productos) y lo evalúa
  en O(s) operaciones; para comprobar, también lo expande en un diccionario de monomios.
- Con el ejemplo del enunciado y con pares al azar (idénticos o no), compara la respuesta del
  algoritmo con la expansión.
- Calcula con enumeración exacta sobre S^m la fracción de puntos donde R = P - Q se anula, y la
  compara con d/|S|; la familia R = (x_1 - 1)(x_1 - 2)...(x_1 - d) alcanza la cota.
- Mide cuántos términos tiene la expansión de (x_1 + y_1)...(x_m + y_m) contra el costo de
  evaluarla.
- Calcula las rondas para error <= 10^-6 según |S|/d, con fracciones exactas.
"""
import builtins
import itertools
import math
import os
import random
import sys
import time
from collections import deque

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch
from PIL import Image

sys.setrecursionlimit(10_000)
_SALIDA = []


def print(*a, **k):
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


def guardar_salida():
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")



from fractions import Fraction

OUT = os.path.dirname(os.path.abspath(__file__))
# Paleta: azul = medido, rojo = cota d/|S|, naranja = la familia que alcanza la cota,
# gris = referencias.
AZUL, ROJO, NARANJA, GRIS = "#2f6fdd", "#d64545", "#e08a1e", "#9aa5b1"


# (este ejercicio no usa código del capítulo)


# Un polinomio es un árbol: ("x", i), ("c", k), ("+", A, B), ("-", A, B), ("*", A, B).
def X(i): return ("x", i)
def C(k): return ("c", k)
def suma(a, b): return ("+", a, b)
def resta(a, b): return ("-", a, b)
def prod(a, b): return ("*", a, b)


def largo(e):
    return 1 if e[0] in "xc" else 1 + largo(e[1]) + largo(e[2])


def evaluar(e, r, ops=None):
    """Valor exacto en el punto r: una operación aritmética por nodo interno."""
    if e[0] == "x":
        return r[e[1]]
    if e[0] == "c":
        return e[1]
    a, b = evaluar(e[1], r, ops), evaluar(e[2], r, ops)
    if ops is not None:
        ops[0] += 1
    return a + b if e[0] == "+" else a - b if e[0] == "-" else a * b


def expandir(e, m):
    """Diccionario monomio (tupla de exponentes) -> coeficiente, sin ceros."""
    if e[0] == "x":
        return {tuple(int(j == e[1]) for j in range(m)): 1}
    if e[0] == "c":
        return {tuple([0] * m): e[1]} if e[1] else {}
    A, B = expandir(e[1], m), expandir(e[2], m)
    R = dict(A)
    if e[0] in "+-":
        s = 1 if e[0] == "+" else -1
        for k, v in B.items():
            R[k] = R.get(k, 0) + s * v
    else:
        R = {}
        for ka, va in A.items():
            for kb, vb in B.items():
                k = tuple(x + y for x, y in zip(ka, kb))
                R[k] = R.get(k, 0) + va * vb
    return {k: v for k, v in R.items() if v}


def grado(e):
    if e[0] == "x":
        return 1
    if e[0] == "c":
        return 0
    a, b = grado(e[1]), grado(e[2])
    return a + b if e[0] == "*" else max(a, b)


def iguales(P, Q, m, d, N, rondas, rng):
    """Monte Carlo: "distintos" si alguna ronda encuentra P(r) != Q(r) con r uniforme en {1..N}^m."""
    for _ in range(rondas):
        r = [rng.randint(1, N) for _ in range(m)]
        if evaluar(P, r) != evaluar(Q, r):
            return False
    return True


def al_azar(m, prof, rng):
    if prof == 0 or rng.random() < 0.2:
        return X(rng.randrange(m)) if rng.random() < 0.8 else C(rng.randint(-3, 3))
    return (rng.choice("+-*"), al_azar(m, prof - 1, rng), al_azar(m, prof - 1, rng))


def desde_dict(D):
    """Árbol para el polinomio expandido (suma de monomios)."""
    e = C(0)
    for k, v in D.items():
        t = C(v)
        for j, x in enumerate(k):
            for _ in range(x):
                t = prod(t, X(j))
        e = suma(e, t)
    return e


def fraccion_ceros(R, m, N):
    """Fracción exacta de r en {1..N}^m con R(r) = 0."""
    ceros = sum(evaluar(R, r) == 0 for r in itertools.product(range(1, N + 1), repeat=m))
    return Fraction(ceros, N ** m)


def rondas_para(cota_ronda, delta=Fraction(1, 10 ** 6)):
    k = 1
    while cota_ronda ** k > delta:
        k += 1
    return k


def fig1(puntos, alcanza):
    fig, ax = plt.subplots(figsize=(6.6, 5))
    ax.scatter([float(c) for c, f in puntos], [float(f) for c, f in puntos], s=14, color=AZUL, alpha=.6,
               label="R = P − Q al azar (exacto sobre S^m)")
    ax.scatter([float(c) for c, f in alcanza], [float(f) for c, f in alcanza], s=40, color=NARANJA, marker="s",
               label="R = (x₁ − 1)···(x₁ − d)")
    ax.plot([0, 1], [0, 1], "--", color=ROJO, label="fracción = d/|S|")
    ax.set_xlim(0, 1.02); ax.set_ylim(0, 1.02)
    ax.set_xlabel("d/|S|"); ax.set_ylabel("fracción de puntos de S^m con R = 0")
    ax.set_title("Schwartz-Zippel: nadie pasa la diagonal, y la familia naranja la toca", fontsize=10)
    ax.legend(fontsize=8.5, loc="upper left"); ax.grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_ceros_vs_cota.png"), dpi=130)
    plt.close(fig)


def fig2(filas):
    fig, ax = plt.subplots(figsize=(7.6, 4.2))
    ms = [f[0] for f in filas]
    ax.semilogy(ms, [f[2] for f in filas], "o-", color=NARANJA, label="términos de la expansión (2ᵐ)")
    ax.semilogy(ms, [f[1] for f in filas], "s-", color=AZUL, label="largo s de la expresión")
    ax.semilogy(ms, [f[3] for f in filas], "^-", color=GRIS, label="operaciones para evaluar en un punto")
    ax.set_xlabel("m en (x₁ + y₁)···(x_m + y_m)"); ax.set_ylabel("cantidad")
    ax.set_title("Expandir es exponencial; evaluar es lineal en s", fontsize=10)
    ax.legend(fontsize=8.5); ax.grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_expandir_vs_evaluar.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    # el ejemplo del enunciado
    x1, x2, x3 = X(0), X(1), X(2)
    P = prod(suma(prod(suma(x1, x2), resta(x1, x3)), prod(x2, x3)), suma(suma(x1, x2), x3))
    E = expandir(P, 3)
    Q = desde_dict(E)
    Qmal = suma(Q, prod(prod(resta(x1, x2), resta(x2, x3)), x3))        # Q + (x1 - x2)(x2 - x3) x3
    print(f"ejemplo: s = {largo(P)}, d = {grado(P)}, la expansión tiene {len(E)} términos: "
          + " + ".join(f"{v}·x^{k}" for k, v in sorted(E.items(), reverse=True)))
    rng = random.Random(7)
    d, N = 3, 2 * 3
    print(f"   P contra su expansión: iguales en 20 de 20 corridas con |S| = {N}, 20 rondas: "
          f"{all(iguales(P, Q, 3, d, N, 20, rng) for _ in range(20))}")
    print(f"   P contra la expansión más (x1 - x2)(x2 - x3) x3: dice \"iguales\" en "
          f"{sum(iguales(P, Qmal, 3, d, N, 20, rng) for _ in range(1000))} de 1000 corridas")
    print(f"   una sola ronda contra esa Q mala, |S| = {N}: fracción exacta de r en S^3 que engaña = "
          f"{fraccion_ceros(resta(P, Qmal), 3, N)} (cota d/|S| = {Fraction(d, N)})")
    # pares al azar
    malos = 0
    for _ in range(400):
        m = rng.randint(1, 4)
        P = al_azar(m, 4, rng)
        Q = desde_dict(expandir(P, m)) if rng.random() < 0.5 else al_azar(m, 4, rng)
        dd = max(grado(P), grado(Q), 1)
        verdad = expandir(P, m) == expandir(Q, m)
        resp = iguales(P, Q, m, dd, 2 * dd, 20, rng)
        malos += resp != verdad
        assert verdad <= resp          # si P = Q, siempre dice "iguales"
    print(f"400 pares al azar (m <= 4), |S| = 2d y 20 rondas: respuestas equivocadas {malos}")
    # fracción exacta de ceros contra d/|S|
    puntos = []
    for _ in range(300):
        m = rng.randint(1, 3)
        R = al_azar(m, 4, rng)
        if not expandir(R, m):
            continue
        dd = grado(R)
        Dr = expandir(R, m)
        dd = max(sum(k) for k in Dr)                 # grado verdadero, tras cancelar
        if dd == 0:
            continue
        N = rng.randint(dd, 3 * dd + 6)
        if N ** m > 30000:
            continue
        f = fraccion_ceros(R, m, N)
        assert f <= Fraction(dd, N)
        puntos.append((Fraction(dd, N), f))
    print(f"{len(puntos)} polinomios no nulos al azar: la fracción exacta de ceros nunca pasa d/|S|; "
          f"la mayor razón fracción/(d/|S|) es {float(max(f / c for c, f in puntos)):.3f}")
    alcanza = []
    for dd in range(1, 7):
        R = C(1)
        for i in range(1, dd + 1):
            R = prod(R, resta(X(0), C(i)))
        for N in (dd, 2 * dd, 4 * dd, 10):
            if N >= dd:
                f = fraccion_ceros(R, 2, N)
                assert f == Fraction(dd, N)
                alcanza.append((Fraction(dd, N), f))
    print("R = (x1 - 1)...(x1 - d) en dos variables, S = {1..N}: fracción de ceros = d/N exactamente "
          f"({len(alcanza)} casos)")
    # expandir contra evaluar
    filas = []
    for m in range(1, 17):
        e = C(1)
        for i in range(m):
            e = prod(e, suma(X(2 * i), X(2 * i + 1)))
        ops = [0]
        evaluar(e, [1] * (2 * m), ops)
        terminos = len(expandir(e, 2 * m)) if m <= 12 else 2 ** m
        assert terminos == 2 ** m
        filas.append((m, largo(e), terminos, ops[0]))
    print("(x1+y1)...(xm+ym): (m, s, términos, operaciones al evaluar) = "
          + ", ".join(f"({a}, {b}, {c}, {o})" for a, b, c, o in filas[::3]))
    # rondas
    for razon in (2, 10, 100, 1000, 10 ** 6):
        k = rondas_para(Fraction(1, razon))
        print(f"|S| = {razon} d: cota por ronda 1/{razon}; rondas para 10^-6: k = {k} "
              f"((1/{razon})^k = {float(Fraction(1, razon) ** k):.3g}, (1/{razon})^(k-1) = {float(Fraction(1, razon) ** (k - 1)):.3g})")
    fig1(puntos, alcanza); fig2(filas)
    guardar_salida()
