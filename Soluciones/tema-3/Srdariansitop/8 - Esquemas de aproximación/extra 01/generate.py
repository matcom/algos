"""Ejercicio 1 (tema 3, clase 8): fptas_mochila a mano con eps = 1/2.

- Pesos 7, 1, 8, 4, 4; valores 46, 50, 54, 48, 9; W = 10. Objetos numerados 1..5.
- mu, valores redondeados, tabla por valores peso_i(x) después de cada objeto, conjunto devuelto, óptimo por
  fuerza bruta, razón, y cada eslabón de la cadena de la demostración del teorema 1 con lo que pierde.
"""
import builtins
import os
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
# Paleta: azul = mu v'_i (lo que ve el algoritmo), naranja = lo que tira el redondeo; barras de pérdida en rojo.
AZUL, NARANJA, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#d64545", "#9aa5b1"

p = [7, 1, 8, 4, 4]
v = [46, 50, 54, 48, 9]
W = 10
eps = Fraction(1, 2)


def mochila_valores(p, v, W, filas=None):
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
        if filas is not None:
            filas.append(list(peso))
    mejor = max(x for x in range(V + 1) if peso[x] <= W)
    S, x = [], mejor
    for i in reversed(range(len(p))):
        if mejoro[i][x]:
            S.append(i)
            x -= v[i]
    return mejor, S[::-1]


def fptas_mochila(p, v, W, eps, filas=None):
    caben = [i for i in range(len(p)) if p[i] <= W]
    if not caben:
        return 0, []
    n, vmax = len(caben), max(v[i] for i in caben)
    vr = [(v[i] * n * eps.denominator) // (eps.numerator * vmax) for i in caben]
    _, S = mochila_valores([p[i] for i in caben], vr, W, filas)
    S = [caben[j] for j in S]
    return sum(v[i] for i in S), S


def fuerza_bruta(p, v, W):
    n, mejor, arg = len(p), 0, []
    for mask in range(1 << n):
        S = [i for i in range(n) if mask >> i & 1]
        if sum(p[i] for i in S) <= W and sum(v[i] for i in S) > mejor:
            mejor, arg = sum(v[i] for i in S), S
    return mejor, arg


if __name__ == "__main__":
    n, vmax = len(p), max(v)
    mu = eps * vmax / n
    vr = [int(Fraction(x) / mu) for x in v]
    print("n = %d, vmax = %d, mu = eps vmax / n = %s = %.1f" % (n, vmax, mu, float(mu)))
    print("v / mu:", [str(Fraction(x) / mu) + " = %.3f" % float(Fraction(x) / mu) for x in v])
    print("redondeados v':", vr)
    filas = []
    valor, S = fptas_mochila(p, v, W, eps, filas)
    V = sum(vr)
    print("tabla por valores (peso mínimo para valor redondeado exacto x; '-' = imposible), x = 0..%d:" % V)
    print("     x: " + " ".join("%3d" % x for x in range(V + 1)))
    for i, fila in enumerate(filas):
        print("obj %d: " % (i + 1) + " ".join("  -" if c == float("inf") else "%3d" % c for c in fila))
    mejor_r = max(x for x in range(V + 1) if filas[-1][x] <= W)
    print("mayor x con peso <= 10: %d (peso %d); conjunto %s, valor real %d" % (
        mejor_r, filas[-1][mejor_r], [i + 1 for i in S], valor))
    opt, Sopt = fuerza_bruta(p, v, W)
    print("óptimo %d con %s (peso %d, redondeado %d); razón %s = %.4f; 1 - eps = %s" % (
        opt, [i + 1 for i in Sopt], sum(p[i] for i in Sopt), sum(vr[i] for i in Sopt), Fraction(valor, opt),
        valor / opt, 1 - eps))
    vrS, vrO = sum(vr[i] for i in S), sum(vr[i] for i in Sopt)
    cadena = [
        ("v(S)", Fraction(valor)),
        ("mu v'(S)", mu * vrS),
        ("mu v'(S*)", mu * vrO),
        ("v(S*) - |S*| mu", opt - len(Sopt) * mu),
        ("OPT - n mu", opt - n * mu),
        ("(1 - eps) OPT", (1 - eps) * opt),
    ]
    print("cadena del teorema 1:")
    for (a, x), (b, y) in zip(cadena, cadena[1:]):
        print("  %-16s = %7.2f  >=  %-16s = %7.2f   pierde %6.2f" % (a, float(x), b, float(y), float(x - y)))
    print("  pérdida total %.2f; la real del redondeo sobre S* es v(S*) - mu v'(S*) = %.2f (cota |S*| mu = %.2f)" % (
        float(cadena[0][1] - cadena[-1][1]), float(opt - mu * vrO), float(len(Sopt) * mu)))

    fig, axs = plt.subplots(1, 2, figsize=(12, 4.2))
    ax = axs[0]
    xs = range(1, n + 1)
    ax.bar(xs, [float(mu * r) for r in vr], color=AZUL, label="μ·v'ᵢ (lo que ve el algoritmo)")
    ax.bar(xs, [float(x - mu * r) for x, r in zip(v, vr)], bottom=[float(mu * r) for r in vr], color=NARANJA,
           label="lo que tira el redondeo (< μ = 5,4)")
    for i in range(n):
        ax.text(i + 1, v[i] + 1, "v=%d\nv'=%d" % (v[i], vr[i]), ha="center", fontsize=8.5)
    ax.set_xticks(list(xs))
    ax.set_xticklabels(["obj %d\np=%d" % (i + 1, p[i]) for i in range(n)])
    ax.set_ylim(0, 85)
    ax.set_title("Redondeo con μ = 27/5", fontsize=10)
    ax.legend(fontsize=8.5, loc="upper left")
    ax = axs[1]
    nombres = [c[0] for c in cadena]
    vals = [float(c[1]) for c in cadena]
    ax.plot(range(len(vals)), vals, "o-", color="#222")
    for k in range(len(vals) - 1):
        ax.text(k + 0.5, (vals[k] + vals[k + 1]) / 2 + 2, "−%.1f" % (vals[k] - vals[k + 1]), color=ROJO,
                ha="center", fontsize=9)
    ax.axhline(opt, color=GRIS, ls=":", label="OPT = %d" % opt)
    ax.set_xticks(range(len(vals)))
    ax.set_xticklabels(nombres, rotation=20, fontsize=8.5)
    ax.set_ylabel("valor")
    ax.set_title("La cadena del teorema 1: el último paso (v_max ≤ OPT) pierde más", fontsize=10)
    ax.legend(fontsize=8.5)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_fptas_a_mano.png"), dpi=130)
    plt.close(fig)
    guardar_salida()
