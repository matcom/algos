"""Ejercicio 2 (tema 3, clase 8): suma de subconjuntos con recorte, contra fptas_mochila con p = v = a.

- suma_recortada(a, T, eps): lista ordenada de sumas <= T; después de cada número se mezcla con la lista + a_i y se
  recorta con delta = eps/(2n): se borra y si quedó un z con y/(1+delta) <= z < y. Comparaciones enteras exactas.
- Se comprueba la invariante (toda suma y <= T de los i primeros tiene un z en la lista con y/(1+delta)^i <= z <= y)
  contra todas las sumas, en instancias chicas; la longitud contra la cota 2 + ln T / ln(1+delta); y la razón contra
  la fuerza bruta.
- Comparación con fptas_mochila (p = v = a, W = T): razón, longitud máxima de la lista contra celdas de la tabla,
  y tiempo, en instancias grandes (n = 40 y 80, a_i hasta 10^6 y 10^9).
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
# Paleta: azul = recorte, naranja = fptas_mochila, gris = cotas.
AZUL, NARANJA, GRIS = "#2f6fdd", "#e08a1e", "#9aa5b1"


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
    return mejor, S[::-1]


def fptas_mochila(p, v, W, eps):
    caben = [i for i in range(len(p)) if p[i] <= W]
    if not caben:
        return 0, [], 0
    n, vmax = len(caben), max(v[i] for i in caben)
    vr = [(v[i] * n * eps.denominator) // (eps.numerator * vmax) for i in caben]
    _, S = mochila_valores([p[i] for i in caben], vr, W)
    S = [caben[j] for j in S]
    return sum(v[i] for i in S), S, n * (sum(vr) + 1)


def recortar(L, delta):
    """L ordenada; borra y si el último conservado z cumple y <= z (1 + delta). Comparación entera:
    con delta = N/D, y > z (1 + delta)  <=>  y D > z (D + N)."""
    N, D = delta.numerator, delta.denominator
    R = [L[0]]
    for y in L[1:]:
        if y * D > R[-1] * (D + N):
            R.append(y)
    return R


def suma_recortada(a, T, eps, historia=None):
    n = len(a)
    delta = eps / (2 * n)
    L = [0]
    largo_max = 1
    for x in a:
        nuevos = [y + x for y in L if y + x <= T]
        L = recortar(sorted(set(L) | set(nuevos)), delta)
        largo_max = max(largo_max, len(L))
        if historia is not None:
            historia.append(list(L))
    return L[-1], largo_max


def exacto(a, T):
    L = {0}
    for x in a:
        L |= {y + x for y in L if y + x <= T}
    return max(L)


def invariante(rng):
    malos = casos = 0
    for _ in range(400):
        n = rng.randint(2, 10)
        a = [rng.randint(1, 200) for _ in range(n)]
        T = rng.randint(max(a), sum(a))
        eps = Fraction(1, rng.choice([1, 2, 4]))
        delta = eps / (2 * n)
        hist = []
        suma_recortada(a, T, eps, hist)
        for i in range(1, n + 1):
            sumas = {sum(c) for r in range(i + 1) for c in itertools.combinations(a[:i], r)}
            for y in sumas:
                if y <= T:
                    ok = any(Fraction(y) / (1 + delta) ** i <= z <= y for z in hist[i - 1])
                    malos += not ok
        casos += 1
    print("invariante 'toda suma y <= T de los i primeros tiene z en L_i con y/(1+delta)^i <= z <= y': "
          "%d instancias, fallos %d" % (casos, malos))


def razon_chicas(rng):
    peor = {}
    for eps in [Fraction(1), Fraction(1, 2), Fraction(1, 4), Fraction(1, 10)]:
        pr, pf = Fraction(1), Fraction(1)
        for _ in range(400):
            n = rng.randint(4, 14)
            a = [rng.randint(1, 10 ** 4) for _ in range(n)]
            T = rng.randint(max(a), sum(a))
            opt = exacto(a, T)
            r, _ = suma_recortada(a, T, eps)
            f, _, _ = fptas_mochila(a, a, T, eps)
            assert r <= opt and r >= (1 - eps) * opt and f >= (1 - eps) * opt
            pr, pf = min(pr, Fraction(r, opt)), min(pf, Fraction(f, opt))
        peor[eps] = (pr, pf)
        print("eps = %-4s: peor razón recorte %.5f, FPTAS %.5f, cota %.3f (400 instancias, n de 4 a 14)" % (
            eps, float(pr), float(pf), float(1 - eps)))


def grandes(rng):
    filas = []
    for n, amax in [(40, 10 ** 6), (80, 10 ** 9)]:
        a = [rng.randint(1, amax) for _ in range(n)]
        T = sum(a) // 3
        for k in [2, 4, 8, 16]:
            eps = Fraction(1, k)
            t0 = time.perf_counter()
            r, largo = suma_recortada(a, T, eps)
            tr = time.perf_counter() - t0
            t0 = time.perf_counter()
            f, _, celdas = fptas_mochila(a, a, T, eps)
            tf = time.perf_counter() - t0
            cota = 2 + math.log(T) / math.log(1 + 1 / (2 * n * k))
            filas.append((n, k, largo, celdas, tr, tf))
            print("n = %d, a_i <= %.0e, 1/eps = %2d: recorte %d (lista máx. %d, cota %.0f) en %.3f s; FPTAS %d "
                  "(%d celdas) en %.3f s; recorte - FPTAS = %d" % (n, amax, k, r, largo, cota, tr, f, celdas, tf, r - f))
    return filas


if __name__ == "__main__":
    rng = random.Random(2)
    invariante(rng)
    razon_chicas(rng)
    filas = grandes(rng)

    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2))
    for ax, n in zip(axs, [40, 80]):
        fs = [f for f in filas if f[0] == n]
        ks = [f[1] for f in fs]
        ax.loglog(ks, [f[4] for f in fs], "o-", color=AZUL, label="recorte (lista ~ n log T / ε)")
        ax.loglog(ks, [f[5] for f in fs], "s-", color=NARANJA, label="fptas_mochila (tabla ~ n³/ε)")
        ax.set_xlabel("1/ε")
        ax.set_ylabel("tiempo (s)")
        ax.set_title("n = %d, a_i hasta %s" % (n, "10⁶" if n == 40 else "10⁹"), fontsize=10)
        ax.legend(fontsize=8.5)
        ax.grid(alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_tiempos.png"), dpi=130)
    plt.close(fig)
    guardar_salida()
