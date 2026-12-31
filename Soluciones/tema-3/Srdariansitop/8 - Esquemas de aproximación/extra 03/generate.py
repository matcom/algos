"""Ejercicio 3 (tema 3, clase 8): FPTAS de mochila en O(n^2/eps) con L = max(G, vmax).

- goloso_G: objetos que caben, por v/p decreciente, hasta el primero que no entra.
- fptas_rapido: mu = eps L / n, tabla por valores truncada en X = piso(2n/eps).
- Se comprueba L <= OPT <= 2L, la razón 1 - eps y que la tabla truncada pierde nada frente a la completa.
- Se cuentan celdas contra fptas_mochila del capítulo (n^3/eps).
- Variante sin vmax (L = G): la instancia (p=1, v=2), (p=W, v=W) rompe OPT <= 2L y la tabla truncada pierde el óptimo.
"""
import builtins
import os
import random
from fractions import Fraction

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
# Paleta: azul = versión rápida O(n^2/eps), naranja = fptas_mochila del capítulo O(n^3/eps), gris = cotas.
AZUL, NARANJA, GRIS = "#2f6fdd", "#e08a1e", "#9aa5b1"


def mochila_valores(p, v, W, X=None):
    """Tabla por valores del capítulo; si X no es None, solo valores 0..X (los mayores se ignoran)."""
    V = sum(v) if X is None else X
    INF = float("inf")
    peso = [0] + [INF] * V
    mejoro = []
    for i in range(len(p)):
        fila = bytearray(V + 1)
        for x in range(V, v[i] - 1, -1):
            if peso[x - v[i]] + p[i] < peso[x]:
                peso[x] = peso[x - v[i]] + p[i]
                fila[x] = 1
        mejoro.append(fila)
    mejor = max(x for x in range(V + 1) if peso[x] <= W)
    S, x = [], mejor
    for i in reversed(range(len(p))):
        if mejoro[i][x]:
            S.append(i)
            x -= v[i]
    return mejor, S[::-1], len(p) * (V + 1)


def fptas_mochila(p, v, W, eps):
    caben = [i for i in range(len(p)) if p[i] <= W]
    if not caben:
        return 0, [], 0
    n, vmax = len(caben), max(v[i] for i in caben)
    vr = [(v[i] * n * eps.denominator) // (eps.numerator * vmax) for i in caben]
    _, S, celdas = mochila_valores([p[i] for i in caben], vr, W)
    S = [caben[j] for j in S]
    return sum(v[i] for i in S), S, celdas


def goloso_G(p, v, W, caben):
    orden = sorted(caben, key=lambda i: Fraction(v[i], p[i]), reverse=True)
    G = carga = 0
    for i in orden:
        if carga + p[i] > W:
            break
        carga += p[i]
        G += v[i]
    return G


def fptas_rapido(p, v, W, eps, con_vmax=True):
    caben = [i for i in range(len(p)) if p[i] <= W]
    if not caben:
        return 0, [], 0, 0
    n = len(caben)
    G = goloso_G(p, v, W, caben)
    L = max(G, max(v[i] for i in caben)) if con_vmax else G
    # mu = eps L / n; v'_i = piso(n v_i / (eps L)); X = piso(2n/eps)
    vr = [(v[i] * n * eps.denominator) // (eps.numerator * L) for i in caben]
    X = (2 * n * eps.denominator) // eps.numerator
    pr = [p[i] for i in caben]
    # los objetos con v'_i > X no pueden entrar en la tabla truncada: se dejan con valor imposible
    usables = [j for j in range(n) if vr[j] <= X]
    _, S, celdas = mochila_valores([pr[j] for j in usables], [vr[j] for j in usables], W, X)
    S = [caben[usables[j]] for j in S]
    return sum(v[i] for i in S), S, celdas, L


def fuerza_bruta(p, v, W):
    n, mejor = len(p), 0
    for mask in range(1 << n):
        S = [i for i in range(n) if mask >> i & 1]
        if sum(p[i] for i in S) <= W:
            mejor = max(mejor, sum(v[i] for i in S))
    return mejor


if __name__ == "__main__":
    rng = random.Random(3)
    peor_cota = {}
    for eps in [Fraction(1), Fraction(1, 2), Fraction(1, 4), Fraction(1, 10)]:
        peor, peor_L_lo, peor_L_hi = Fraction(1), Fraction(10), Fraction(0)
        for _ in range(500):
            n = rng.randint(1, 12)
            p = [rng.randint(1, 40) for _ in range(n)]
            v = [rng.randint(1, 1000) for _ in range(n)]
            W = rng.randint(1, sum(p))
            opt = fuerza_bruta(p, v, W)
            val, S, _, L = fptas_rapido(p, v, W, eps)
            if opt == 0:
                continue
            assert sum(p[i] for i in S) <= W
            assert L <= opt <= 2 * L, (p, v, W)
            assert val >= (1 - eps) * opt
            peor = min(peor, Fraction(val, opt))
            peor_L_lo = min(peor_L_lo, Fraction(opt, L))
            peor_L_hi = max(peor_L_hi, Fraction(opt, L))
        print("eps = %-4s: 500 instancias, L <= OPT <= 2L siempre (OPT/L entre %.3f y %.3f); peor razón %.4f, "
              "cota %.2f" % (eps, float(peor_L_lo), float(peor_L_hi), float(peor), float(1 - eps)))

    # la truncación no cambia el resultado: comparar con la tabla completa sobre los mismos v'
    rng = random.Random(33)
    iguales = 0
    for _ in range(500):
        n = rng.randint(1, 12)
        p = [rng.randint(1, 40) for _ in range(n)]
        v = [rng.randint(1, 1000) for _ in range(n)]
        W = rng.randint(max(p), sum(p))
        eps = Fraction(1, rng.choice([2, 4, 8]))
        val, _, _, L = fptas_rapido(p, v, W, eps)
        vr = [(x * n * eps.denominator) // (eps.numerator * L) for x in v]
        mejor_r, S, _ = mochila_valores(p, vr, W)
        _, Sr, _, _ = fptas_rapido(p, v, W, eps)
        iguales += sum(vr[i] for i in Sr) == mejor_r
    print("tabla truncada en 2n/eps contra tabla completa con los mismos v': mismo valor redondeado en %d de 500"
          % iguales)

    # celdas: rápido contra capítulo
    rng = random.Random(4)
    filas = []
    for n in [10, 20, 40, 80, 160]:
        p = [rng.randint(1, 1000) for _ in range(n)]
        v = [rng.randint(1, 10 ** 6) for _ in range(n)]
        W = sum(p) // 2
        eps = Fraction(1, 4)
        f1, _, c1 = fptas_mochila(p, v, W, eps)
        f2, _, c2, L = fptas_rapido(p, v, W, eps)
        filas.append((n, c1, c2))
        print("n = %3d, eps = 1/4: capítulo %8d celdas (valor %d); rápido %6d celdas (valor %d); cociente %.1f" % (
            n, c1, f1, c2, f2, c1 / c2))

    # por qué vmax
    Wg = 1000
    p = [1, Wg]
    v = [2, Wg]
    eps = Fraction(1, 2)
    opt = fuerza_bruta(p, v, Wg)
    G = goloso_G(p, v, Wg, [0, 1])
    sin, _, _, Ls = fptas_rapido(p, v, Wg, eps, con_vmax=False)
    con, _, _, Lc = fptas_rapido(p, v, Wg, eps)
    print("sin vmax: p = %s, v = %s, W = %d: G = %d, OPT = %d = %d G; sin vmax L = %d, devuelve %d (razón %.3f); "
          "con vmax L = %d, devuelve %d" % (p, v, Wg, G, opt, opt // G, Ls, sin, sin / opt, Lc, con))
    n = 2
    print("  sin vmax: mu = eps G / n = %s, v' del objeto grande = %d > X = 2n/eps = %d: queda fuera de la tabla" % (
        eps * G / n, (Wg * n * 2) // G, 2 * n * 2))

    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    ns = [f[0] for f in filas]
    ax.loglog(ns, [f[1] for f in filas], "s-", color=NARANJA, label="fptas_mochila (capítulo), ~ n³/ε")
    ax.loglog(ns, [f[2] for f in filas], "o-", color=AZUL, label="tabla truncada en 2n/ε, ~ n²/ε")
    ax.set_xlabel("n")
    ax.set_ylabel("celdas de la tabla (ε = 1/4)")
    ax.set_title("Celdas llenadas: el exponente de n baja de 3 a 2", fontsize=10)
    ax.legend(fontsize=9)
    ax.grid(alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_celdas.png"), dpi=130)
    plt.close(fig)
    guardar_salida()
