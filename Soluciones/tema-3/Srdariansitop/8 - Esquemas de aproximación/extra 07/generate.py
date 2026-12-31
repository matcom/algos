"""Ejercicio 7 (tema 3, clase 8): la versión "rápida" del FPTAS con mu = eps vmax (sin dividir por n).

- fptas_rapido: v'_i = piso(v_i / (eps vmax)); celdas de la tabla contra fptas_mochila.
- Contraejemplo con eps = 1/2 y todos los objetos cabiendo: un objeto (p = W, v = 100) y k objetos (p = 1, v = 49),
  W = k. Los de 49 se redondean a 0.
- Familia en n: razón exacta 100 / (49 (n - 1)) contra 1 - eps; batería aleatoria donde todo cabe.
- Cadena del teorema 1 en el contraejemplo: qué eslabón falla.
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
# Paleta: rojo = versión rápida (incorrecta), azul = fptas_mochila del capítulo, gris = cotas.
ROJO, AZUL, GRIS = "#d64545", "#2f6fdd", "#9aa5b1"


def mochila_valores(p, v, W):
    V = sum(v)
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


def fptas_rapido(p, v, W, eps):
    caben = [i for i in range(len(p)) if p[i] <= W]
    if not caben:
        return 0, [], 0
    vmax = max(v[i] for i in caben)
    vr = [(v[i] * eps.denominator) // (eps.numerator * vmax) for i in caben]  # piso(v_i / (eps vmax))
    _, S, celdas = mochila_valores([p[i] for i in caben], vr, W)
    S = [caben[j] for j in S]
    return sum(v[i] for i in S), S, celdas


def fuerza_bruta(p, v, W):
    n, mejor = len(p), 0
    for mask in range(1 << n):
        S = [i for i in range(n) if mask >> i & 1]
        if sum(p[i] for i in S) <= W:
            mejor = max(mejor, sum(v[i] for i in S))
    return mejor


def instancia(k):
    return [k] + [1] * k, [100] + [49] * k, k


if __name__ == "__main__":
    eps = Fraction(1, 2)
    # tiempo: celdas
    rng = random.Random(7)
    for n in [10, 20, 40, 80]:
        p = [rng.randint(1, 100) for _ in range(n)]
        v = [rng.randint(1, 10 ** 6) for _ in range(n)]
        W = sum(p) // 2
        _, _, c1 = fptas_mochila(p, v, W, eps)
        _, _, c2 = fptas_rapido(p, v, W, eps)
        print("n = %2d, eps = 1/2: celdas capítulo %6d, rápida %4d (cota n (n/eps + 1) = %d)" % (
            n, c1, c2, n * (n * 2 + 1)))

    # contraejemplo
    k = 5
    p, v, W = instancia(k)
    val, S, _ = fptas_rapido(p, v, W, eps)
    opt = fuerza_bruta(p, v, W)
    vr = [(x * 2) // 100 for x in v]
    print("contraejemplo k = %d: pesos %s, valores %s, W = %d (todos caben: %s)" % (k, p, v, W, max(p) <= W))
    print("  mu = eps vmax = 50, redondeados %s; devuelve %s con valor %d; óptimo %d; razón %s = %.3f < 1/2" % (
        vr, [i + 1 for i in S], val, opt, Fraction(val, opt), val / opt))
    print("  fptas_mochila del capítulo en la misma entrada: %d" % fptas_mochila(p, v, W, eps)[0])
    n = len(p)
    mu = eps * 100
    Sopt = list(range(1, n))
    print("  cadena: v(S) = %d >= mu v'(S) = %s >= mu v'(S*) = %s > v(S*) - |S*| mu = %s >= OPT - n mu = %s; "
          "eps OPT = %s pero n mu = %s" % (val, mu * vr[0], mu * sum(vr[i] for i in Sopt), opt - len(Sopt) * mu,
                                           opt - n * mu, eps * opt, n * mu))
    for kk in range(1, 8):
        pp, vv, WW = instancia(kk)
        a = fptas_rapido(pp, vv, WW, eps)[0]
        o = fuerza_bruta(pp, vv, WW)
        if a < (1 - eps) * o:
            print("  menor k con razón < 1/2: k = %d (devuelve %d, óptimo %d)" % (kk, a, o))
            break

    # familia en n
    filas = []
    for k in [2, 4, 8, 16, 32, 64]:
        pp, vv, WW = instancia(k)
        a = fptas_rapido(pp, vv, WW, eps)[0]
        o = max(100, 49 * k)  # los k objetos de 49 llenan W = k; o el de 100 solo
        assert k > 16 or o == fuerza_bruta(pp, vv, WW)
        c = fptas_mochila(pp, vv, WW, eps)[0]
        filas.append((k + 1, a / o, c / o))
        print("  n = %2d: rápida %d, óptimo %d, razón %.4f, predicha 100/max(100, 49(n-1)) = %.4f; capítulo %d (razón %.4f)" % (
            k + 1, a, o, a / o, 100 / max(100, 49 * k), c, c / o))

    # batería aleatoria donde todo cabe
    rng = random.Random(77)
    fallos, peor = 0, Fraction(1)
    for _ in range(1000):
        n = rng.randint(2, 10)
        p = [rng.randint(1, 20) for _ in range(n)]
        v = [rng.randint(1, 100) for _ in range(n)]
        W = rng.randint(max(p), sum(p))
        o = fuerza_bruta(p, v, W)
        a = fptas_rapido(p, v, W, eps)[0]
        fallos += a < (1 - eps) * o
        peor = min(peor, Fraction(a, o))
    print("batería: 1000 instancias con todo cabiendo, n de 2 a 10: razón < 1/2 en %d, peor razón %.3f" % (
        fallos, float(peor)))

    fig, ax = plt.subplots(figsize=(6.8, 4.2))
    ns = [f[0] for f in filas]
    ax.semilogx(ns, [f[1] for f in filas], "o-", color=ROJO, label="μ = ε v_max (sin dividir por n)")
    ax.semilogx(ns, [f[2] for f in filas], "s-", color=AZUL, label="fptas_mochila (μ = ε v_max / n)")
    ax.axhline(0.5, color=GRIS, ls="--", label="1 − ε = 1/2")
    ax.set_xlabel("n (un objeto de valor 100 y n − 1 de valor 49)")
    ax.set_ylabel("valor devuelto / OPT")
    ax.set_title("Sin dividir por n, la razón cae como 100/(49(n − 1)) desde n = 4", fontsize=10)
    ax.set_ylim(0, 1.08)
    ax.legend(fontsize=9)
    ax.grid(alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_razon_vs_n.png"), dpi=130)
    plt.close(fig)
    guardar_salida()
