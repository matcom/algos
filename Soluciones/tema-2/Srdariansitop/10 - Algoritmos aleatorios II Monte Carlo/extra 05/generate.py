"""Ejercicio 5 (tema 2, clase 10): el algoritmo de Karger y Stein.

- (a) Calcula con fracciones exactas la supervivencia t(t-1)/(n(n-1)) de una contracción de
  n a t = ceil(1 + n/sqrt 2) vértices, para n = 7..20 000, y comprueba que nunca baja de 1/2.
- Calcula la profundidad D(n) de la recursión y comprueba D(n) <= 2 log2 n + 7.
- (c) Itera la recurrencia de P(n) en el ciclo, donde es exacta, contra la cota 2/(D(n) + 2) y
  contra una sola corrida de la contracción básica, 2/(n(n-1)).
- Implementa Karger-Stein con el multigrafo como matriz de pesos (las aristas paralelas son un
  peso), para que contraer hasta t vértices cueste O(n^2), como pide el enunciado.
- Simula: en el ciclo, la frecuencia con que el corte fijado sobrevive hasta alguna hoja; en
  varios grafos, la frecuencia de devolver el valor mínimo; y cuenta operaciones contra n^2 log n.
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
# Paleta: azul = Karger-Stein, naranja = una corrida de la contracción básica, rojo = cotas
# demostradas, verde = valor exacto en el ciclo, gris = referencias.
AZUL, NARANJA, ROJO, VERDE, GRIS = "#2f6fdd", "#e08a1e", "#d64545", "#2e9e5b", "#9aa5b1"


# --- Del capítulo 15 (§8 y §9), sin cambios ---
def valor(aristas, lado):
    return sum(lado[u] != lado[v] for u, v in aristas)

def corte_bruto(n, aristas):
    return min(valor(aristas, [(S >> v) & 1 for v in range(n)])
               for S in range(1, 2 ** (n - 1)))

def karger(n, aristas, registro=None):
    padre, rango = list(range(n)), [0] * n
    def raiz(x):
        r = x
        while padre[r] != r:
            r = padre[r]
        while padre[x] != r:                       # compresión de caminos
            padre[x], x = r, padre[x]
        return r
    orden = aristas[:]
    random.shuffle(orden)
    vertices = n
    for u, v in orden:
        if vertices == 2:
            break
        a, b = raiz(u), raiz(v)
        if a == b:
            continue                               # un lazo: ya no existe
        if rango[a] < rango[b]:
            a, b = b, a
        padre[b] = a                               # contraer {u, v}
        rango[a] += rango[a] == rango[b]
        vertices -= 1
        if registro is not None:
            registro.append((u, v))
    return [(u, v) for u, v in aristas if raiz(u) != raiz(v)]
# --- fin de lo copiado ---


def objetivo(n):
    """t = ceil(1 + n / sqrt 2), con enteros: el menor t con 2 (t - 1)^2 >= n^2."""
    k = math.isqrt(n * n // 2)
    while 2 * k * k < n * n:
        k += 1
    return 1 + k


def supervivencia(n):
    t = objetivo(n)
    return Fraction(t * (t - 1), n * (n - 1))


def profundidad(n):
    d = 0
    while n > 6:
        n, d = objetivo(n), d + 1
    return d


def p_ciclo(n, memo={}):
    """P(n) exacta en el ciclo: en un ciclo cada nivel conserva el corte con t(t-1)/(n(n-1)).
    Se calcula en punto flotante: con fracciones los denominadores se elevan al cuadrado en
    cada nivel."""
    if n <= 6:
        return 1.0
    if n not in memo:
        q = float(supervivencia(n)) * p_ciclo(objetivo(n))
        memo[n] = 1 - (1 - q) ** 2
    return memo[n]


def cota(d):
    return Fraction(2, d + 2)


# ---- Karger-Stein sobre una matriz de pesos ----
OPS = [0]


def contraer(W, lado, t):
    """Contracción al azar de la matriz W hasta t vértices, en O(n^2): cada paso elige una
    arista uniforme entre las paralelas (primero un extremo con peso igual a su grado, después
    el otro con peso igual a la multiplicidad) y funde una fila en otra en O(n). lado[v] es el
    lado del corte fijado que contiene al grupo v, o None si el grupo mezcla los dos lados."""
    n = len(W)
    W = [fila[:] for fila in W]
    OPS[0] += n * n
    vivos = list(range(n))
    lado = lado[:]
    grado = [sum(fila) for fila in W]
    while len(vivos) > t:
        OPS[0] += 3 * len(vivos)
        u = random.choices(vivos, weights=[grado[x] for x in vivos])[0]
        v = random.choices(vivos, weights=[W[u][x] for x in vivos])[0]
        grado[u] += grado[v] - 2 * W[u][v]
        for x in vivos:                                    # fundir v en u
            W[u][x] += W[v][x]; W[x][u] = W[u][x]
        W[u][u] = 0
        if lado[u] != lado[v]:
            lado[u] = None
        vivos.remove(v)
    return [[W[a][b] for b in vivos] for a in vivos], [lado[a] for a in vivos]


def bruto(W):
    n = len(W)
    OPS[0] += 2 ** (n - 1) * n * n
    return min(sum(W[a][b] for a in range(n) for b in range(n) if (S >> a) & 1 and not (S >> b) & 1)
               for S in range(1, 2 ** (n - 1)))


def karger_stein(W, lado):
    """Devuelve (valor del corte encontrado, ¿el corte fijado llegó intacto a alguna hoja?)."""
    n = len(W)
    if n <= 6:
        return bruto(W), None not in lado and len(set(lado)) == 2
    t = objetivo(n)
    res = [karger_stein(*contraer(W, lado, t)) for _ in range(2)]
    return min(r[0] for r in res), any(r[1] for r in res)


def matriz(n, aristas):
    W = [[0] * n for _ in range(n)]
    for u, v in aristas:
        W[u][v] += 1; W[v][u] += 1
    return W


def ciclo(n):
    return [(i, (i + 1) % n) for i in range(n)]


def lado_ciclo(n):
    """El corte fijado del ciclo: aristas 01 y (n/2)(n/2 + 1); lado S = {1, ..., n/2}."""
    return [1 if 1 <= v <= n // 2 else 0 for v in range(n)]


def fig1():
    ns = list(range(7, 2001))
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(ns, [float(supervivencia(n)) for n in ns], color=AZUL, lw=1, label="t(t − 1)/(n(n − 1))")
    ax.axhline(0.5, color=ROJO, ls="--", label="1/2")
    ax.set_xscale("log"); ax.set_ylim(0.45, 0.85)
    ax.set_xlabel("n"); ax.set_ylabel("supervivencia de un corte fijado")
    ax.set_title("Contraer hasta t = ⌈1 + n/√2⌉ conserva un corte mínimo fijado con probabilidad ≥ 1/2",
                 fontsize=10)
    ax.legend(fontsize=8.5); ax.grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_supervivencia.png"), dpi=130)
    plt.close(fig)


def fig2(sim):
    ns = sorted(set(list(range(7, 200)) + [int(10 ** (x / 20)) for x in range(46, 81)]))
    fig, ax = plt.subplots(figsize=(8.4, 4.4))
    ax.loglog(ns, [float(p_ciclo(n)) for n in ns], color=VERDE, lw=2, label="P(n) exacta en el ciclo (recurrencia)")
    ax.loglog(ns, [float(cota(profundidad(n))) for n in ns], color=ROJO, ls="--",
              label="cota demostrada 2/(D(n) + 2)")
    ax.loglog(ns, [2 / (n * (n - 1)) for n in ns], color=NARANJA, label="una corrida básica: 2/(n(n − 1))")
    for n, f, T in sim:
        ax.errorbar([n], [f], yerr=[[1.96 * math.sqrt(f * (1 - f) / T)]] * 2, fmt="o", color=AZUL, ms=6, capsize=3)
    ax.plot([], [], "o", color=AZUL, label="Karger-Stein simulado en el ciclo (IC 95 %)")
    ax.set_xlim(6, 1.3e4)
    ax.set_xlabel("n"); ax.set_ylabel("probabilidad de conservar el corte fijado")
    ax.set_title("Karger-Stein cae como 1/log n; la contracción básica, como 1/n²", fontsize=10)
    ax.legend(fontsize=8); ax.grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_probabilidad.png"), dpi=130)
    plt.close(fig)


def fig3(costos):
    fig, ax = plt.subplots(figsize=(7.6, 4))
    ns = [c[0] for c in costos]
    ax.plot(ns, [c[1] / (c[0] ** 2 * math.log2(c[0])) for c in costos], "o-", color=AZUL)
    ax.set_xscale("log", base=2)
    ax.set_ylim(0, None)
    ax.set_xlabel("n (grafo completo K_n)"); ax.set_ylabel("operaciones / (n² log₂ n)")
    ax.set_title("Costo de una corrida dividido por n² log n: oscila, sin tendencia clara entre n = 8 y 128", fontsize=10)
    ax.grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_costo.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    # (a)
    peor = min((supervivencia(n), n) for n in range(7, 20001))
    print(f"(a) n = 7..20000: t < n siempre: {all(objetivo(n) < n for n in range(7, 20001))}; "
          f"supervivencia mínima {peor[0]} = {float(peor[0]):.4f} en n = {peor[1]}; nunca < 1/2: {peor[0] >= Fraction(1, 2)}")
    print("    n, t, supervivencia: " + ", ".join(f"({n}, {objetivo(n)}, {float(supervivencia(n)):.3f})"
                                                 for n in (7, 8, 10, 20, 50, 100, 1000)))
    # profundidad
    exceso = max((profundidad(n) - 2 * math.log2(n), n) for n in range(7, 10 ** 6, 7))
    print(f"D(n): mayor D(n) - 2 log2 n con n = 7..10^6 (paso 7): {exceso[0]:.3f} en n = {exceso[1]}; "
          f"D(100) = {profundidad(100)}, D(1000) = {profundidad(1000)}, D(10^6) = {profundidad(10 ** 6)}")
    m, cad = 100, [100]
    while m > 6:
        m = objetivo(m); cad.append(m)
    print("    cadena de tamaños desde 100: " + " -> ".join(map(str, cad)))
    # (c) recurrencia
    for n in (10, 100, 1000, 10 ** 4, 10 ** 5):
        d = profundidad(n)
        print(f"(c) n = {n}: D = {d}, P exacta en el ciclo = {float(p_ciclo(n)):.4f}, cota 2/(D+2) = {float(cota(d)):.4f}, "
              f"1/log2 n = {1 / math.log2(n):.4f}, una corrida básica 2/(n(n-1)) = {2 / (n * (n - 1)):.2e}")
    ok = all(p_ciclo(n) >= float(cota(profundidad(n))) for n in range(3, 3000))
    print(f"    P_ciclo(n) >= 2/(D(n)+2) para n = 3..2999: {ok}")
    # sucesión x_k
    x, okx = Fraction(1), True
    for k in range(13):
        okx &= x >= Fraction(2, k + 2)
        x = x - x * x / 4
    print(f"    x_0 = 1, x_(k+1) = x_k - x_k^2/4: x_k >= 2/(k+2) para k = 0..12, con fracciones exactas: {okx}")
    # (d)
    for n in (100, 1000, 10 ** 4):
        d = profundidad(n)
        N = math.ceil((d + 2) / 2 * math.log(n))
        print(f"(d) n = {n}: N = ceil((D+2)/2 ln n) = {N} repeticiones para error <= 1/n; "
              f"la básica (§11) pide ceil(C(n,2) ln n) = {math.ceil(math.comb(n, 2) * math.log(n))}")
    # simulación en el ciclo
    random.seed(5)
    sim = []
    for n, T in ((12, 20000), (24, 4000), (48, 600), (96, 150)):
        W, L = matriz(n, ciclo(n)), lado_ciclo(n)
        s = sum(karger_stein(W, L)[1] for _ in range(T))
        sim.append((n, s / T, T))
        print(f"ciclo C_{n}, {T} corridas de Karger-Stein: el corte fijado llegó a alguna hoja {s} veces = {s / T:.3f} "
              f"(exacta {float(p_ciclo(n)):.3f}; una corrida básica {2 / (n * (n - 1)):.4f})")
    # devolver el mínimo, en grafos con corte mínimo único
    for nombre, n, A, lam in (
            ("dos K_10 unidas por una arista", 20, [(u, v) for u in range(10) for v in range(u + 1, 10)]
             + [(u + 10, v + 10) for u in range(10) for v in range(u + 1, 10)] + [(0, 10)], 1),
            ("ciclo C_40 (todos sus cortes de 2 aristas son mínimos)", 40, ciclo(40), 2)):
        W = matriz(n, A)
        T = 300
        bien = sum(karger_stein(W, [0] * n)[0] == lam for _ in range(T))
        bas = sum(len(karger(n, A)) == lam for _ in range(3000))
        print(f"{nombre}: Karger-Stein devuelve el valor mínimo {lam} en {bien}/{T}; una corrida básica, en {bas}/3000")
    # costo
    costos = []
    for n in (8, 16, 32, 64, 128):
        OPS[0] = 0
        W = matriz(n, [(u, v) for u in range(n) for v in range(u + 1, n)])
        karger_stein(W, [0] * n)
        costos.append((n, OPS[0]))
        print(f"costo de una corrida en K_{n}: {OPS[0]} operaciones; / (n^2 log2 n) = {OPS[0] / (n * n * math.log2(n)):.1f}")
    fig1(); fig2(sim); fig3(costos)
    guardar_salida()
