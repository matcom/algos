"""Ejercicio 8 (tema 3, clase 9): ramificación y poda para vertex cover mínimo con dos cotas inferiores.

- vc_bb(n, aristas, cota): ramifica en la primera arista que queda (como cover_k, capítulo 20, §8); poda un nodo
  si |elegidos| + cota(grafo que queda) >= mejor. Mejor inicial: cubrimiento_emparejamiento (capítulo 21, §3).
- Cotas: tamaño de un emparejamiento maximal del grafo que queda (capítulo 21, lema 1), y techo del óptimo de
  relajacion (capítulo 22, §11, simplex exacto con fracciones).
- Comprueba: exactitud contra fuerza bruta; LP >= |M| para emparejamientos maximales; mide nodos y tiempo
  con cada cota en grafos al azar de 10 a 30 vértices.
"""
import builtins
import itertools
import math
import os
import random
import time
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
# Paleta: azul = cota del emparejamiento, naranja = cota de la relajación lineal.
AZUL, NARANJA = "#2f6fdd", "#e08a1e"


def cubrimiento_emparejamiento(aristas):  # capítulo 21, §3
    C, M = set(), []
    for u, v in aristas:
        if u not in C and v not in C:
            C |= {u, v}
            M.append((u, v))
    return C, M


def simplex(A, b, c):  # capítulo 22, §11
    m, n = len(A), len(c)
    T = [[Fraction(x) for x in A[i]] + [Fraction(int(i == k)) for k in range(m)] + [Fraction(b[i])]
         for i in range(m)]
    obj = [Fraction(-x) for x in c] + [Fraction(0)] * (m + 1)
    base = list(range(n, n + m))
    while (e := next((j for j in range(n + m) if obj[j] < 0), None)) is not None:
        r = min((i for i in range(m) if T[i][e] > 0), key=lambda i: (T[i][-1] / T[i][e], base[i]))
        T[r] = [x / T[r][e] for x in T[r]]
        for i in range(m):
            if i != r and T[i][e] != 0:
                T[i] = [a - T[i][e] * b for a, b in zip(T[i], T[r])]
        obj = [a - obj[e] * b for a, b in zip(obj, T[r])]
        base[r] = e
    z = [Fraction(0)] * n
    for i, v in enumerate(base):
        if v < n:
            z[v] = T[i][-1]
    return obj[-1], z


def relajacion(n, aristas, w):  # capítulo 22, §11
    A = ([[int(k in a) for k in range(n)] for a in aristas] + [[int(k == v) for k in range(n)] for v in range(n)])
    valor, z = simplex(A, [1] * (len(aristas) + n), w)
    return sum(w) - valor, [1 - zi for zi in z]


def cota_emparejamiento(aristas):
    return len(cubrimiento_emparejamiento(aristas)[1])


def cota_lp(aristas):
    if not aristas:
        return 0
    vs = sorted({u for e in aristas for u in e})
    idx = {v: i for i, v in enumerate(vs)}
    lp, _ = relajacion(len(vs), [(idx[u], idx[v]) for u, v in aristas], [1] * len(vs))
    return math.ceil(lp)


def vc_bb(n, aristas, cota):
    C0, _ = cubrimiento_emparejamiento(aristas)
    mejor = [len(C0), set(C0)]
    nodos = [0]

    def rec(resto, elegidos):
        nodos[0] += 1
        if not resto:
            if len(elegidos) < mejor[0]:
                mejor[0], mejor[1] = len(elegidos), set(elegidos)
            return
        if len(elegidos) + cota(resto) >= mejor[0]:
            return
        u, v = resto[0]
        for x in (u, v):
            elegidos.append(x)
            rec([(a, b) for a, b in resto if a != x and b != x], elegidos)
            elegidos.pop()

    rec(list(aristas), [])
    return mejor[0], mejor[1], nodos[0]


def tau_bruta(n, aristas):
    for k in range(n + 1):
        for S in itertools.combinations(range(n), k):
            s = set(S)
            if all(u in s or v in s for u, v in aristas):
                return k


def grafo(rng, n, p):
    return [(u, v) for u, v in itertools.combinations(range(n), 2) if rng.random() < p]


if __name__ == "__main__":
    rng = random.Random(8)
    malos = 0
    lp_vs_m = 0
    for _ in range(150):
        n = rng.randint(2, 11)
        E = grafo(rng, n, rng.choice([0.2, 0.35, 0.5]))
        t = tau_bruta(n, E)
        for cota in (cota_emparejamiento, cota_lp):
            val, C, _ = vc_bb(n, E, cota)
            malos += val != t or not all(u in C or v in C for u, v in E)
        if E:
            lp, _ = relajacion(n, E, [1] * n)
            M = cubrimiento_emparejamiento(E)[1]
            lp_vs_m += not (len(M) <= lp <= t)
    print("exactitud: 150 grafos con n <= 11, las dos cotas: fallos %d; |M| <= LP <= tau violado en %d" % (
        malos, lp_vs_m))

    filas = []
    for n in [10, 15, 20, 25, 30]:
        reg = {"M": [], "LP": []}
        for rep in range(5):
            E = grafo(rng, n, 4 / (n - 1))
            rng.shuffle(E)
            res = []
            for nombre, cota in (("M", cota_emparejamiento), ("LP", cota_lp)):
                t0 = time.perf_counter()
                val, C, nodos = vc_bb(n, E, cota)
                t = time.perf_counter() - t0
                reg[nombre].append((nodos, t, val))
                res.append(val)
            assert res[0] == res[1]
        nm = sum(x[0] for x in reg["M"]) / 5
        nl = sum(x[0] for x in reg["LP"]) / 5
        tm = sum(x[1] for x in reg["M"]) / 5
        tl = sum(x[1] for x in reg["LP"]) / 5
        filas.append((n, nm, nl, tm, tl))
        print("n = %2d (grado medio ~4, 5 grafos): nodos medios emparejamiento %8.1f, LP %6.1f; tiempo medio %.4f s "
              "contra %.4f s; costo por nodo %.2e s contra %.2e s" % (n, nm, nl, tm, tl, tm / nm, tl / nl))
    # una corrida más densa
    for n, p in [(20, 0.3), (25, 0.3)]:
        E = grafo(rng, n, p)
        out = []
        for nombre, cota in (("M", cota_emparejamiento), ("LP", cota_lp)):
            t0 = time.perf_counter()
            val, _, nodos = vc_bb(n, E, cota)
            out.append((nombre, val, nodos, time.perf_counter() - t0))
        print("denso n = %d, p = %.1f, %d aristas: %s" % (n, p, len(E), "; ".join(
            "%s: tau %d, %d nodos, %.3f s" % o for o in out)))

    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2))
    ns = [f[0] for f in filas]
    axs[0].semilogy(ns, [f[1] for f in filas], "o-", color=AZUL, label="cota: emparejamiento maximal")
    axs[0].semilogy(ns, [f[2] for f in filas], "s-", color=NARANJA, label="cota: ⌈relajación lineal⌉")
    axs[0].set_ylabel("nodos medios")
    axs[1].semilogy(ns, [f[3] for f in filas], "o-", color=AZUL, label="cota: emparejamiento maximal")
    axs[1].semilogy(ns, [f[4] for f in filas], "s-", color=NARANJA, label="cota: ⌈relajación lineal⌉")
    axs[1].set_ylabel("tiempo medio (s)")
    for ax, tit in zip(axs, ["Nodos del árbol", "Tiempo"]):
        ax.set_xlabel("n (grado medio ~4)")
        ax.set_title(tit, fontsize=10)
        ax.legend(fontsize=8.5)
        ax.grid(alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_nodos_y_tiempo.png"), dpi=130)
    plt.close(fig)
    guardar_salida()
