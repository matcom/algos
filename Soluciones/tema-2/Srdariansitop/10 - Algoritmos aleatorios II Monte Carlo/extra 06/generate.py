"""Ejercicio 6 (tema 2, clase 10): la prueba de Fermat y los números de Carmichael.

- Comprueba que a^(n-1) = 1 (mod n) para todo primo impar n < 2000 y todo a en 1..n-1.
- Para 561 recorre los 560 valores de a y calcula la probabilidad exacta de "primo".
- Busca, recorriendo todos los a, los compuestos impares < 20 000 con a^(n-1) = 1 para todo a
  coprimo con n, y calcula para cada uno la probabilidad phi(n)/(n-1).
- Para los compuestos impares < 3000 que no tienen la propiedad, cuenta los a que mienten y
  comprueba que son a lo sumo la mitad.
- Números de Chernick (6k+1)(12k+1)(18k+1): la probabilidad de error se acerca a 1 y las rondas
  necesarias para error < 10^-9 crecen sin cota.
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
# Paleta: azul = números de Carmichael menores que 20 000, naranja = números de Chernick,
# rojo = el umbral 1/2 de un compuesto común, gris = compuestos no Carmichael.
AZUL, NARANJA, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#d64545", "#9aa5b1"


# (este ejercicio no usa código del capítulo)


def factores(n):
    f, p = [], 2
    while p * p <= n:
        while n % p == 0:
            f.append(p); n //= p
        p += 1
    if n > 1:
        f.append(n)
    return f


def es_primo(n):
    return n > 1 and factores(n) == [n]


def phi(n):
    r = n
    for p in set(factores(n)):
        r = r // p * (p - 1)
    return r


def mentirosos(n):
    """Cuántos a en 1..n-1 cumplen a^(n-1) = 1 (mod n)."""
    return sum(pow(a, n - 1, n) == 1 for a in range(1, n))


def carmichael_directo(n):
    """¿a^(n-1) = 1 (mod n) para todo a coprimo con n? Recorre los a y corta al primer fallo."""
    for a in range(2, n):
        if math.gcd(a, n) == 1 and pow(a, n - 1, n) != 1:
            return False
    return True


def korselt(n):
    """Libre de cuadrados y p - 1 | n - 1 para cada primo p | n (la condición suficiente)."""
    f = factores(n)
    return len(f) > 1 and len(set(f)) == len(f) and all((n - 1) % (p - 1) == 0 for p in f)


def rondas(eps, delta=1e-9):
    """El menor r con eps^r < delta."""
    return math.floor(math.log(delta) / math.log(eps)) + 1


def chernick(cuantos):
    res, k = [], 1
    while len(res) < cuantos:
        a, b, c = 6 * k + 1, 12 * k + 1, 18 * k + 1
        if es_primo(a) and es_primo(b) and es_primo(c):
            res.append((k, a * b * c, (a, b, c)))
        k += 1
    return res


def fig1(carm, otros):
    fig, ax = plt.subplots(figsize=(8.2, 4.3))
    ax.scatter([n for n, f in otros], [f for n, f in otros], s=6, color=GRIS, label="compuestos impares no Carmichael (< 3000)")
    ax.scatter([n for n, *_ in carm], [float(p) for n, p, *_ in carm], s=40, color=AZUL, zorder=3,
               label="Carmichael < 20 000: φ(n)/(n − 1)")
    ax.axhline(0.5, color=ROJO, ls="--", label="1/2")
    ax.set_xscale("log"); ax.set_ylim(0, 1)
    ax.set_xlabel("n"); ax.set_ylabel("probabilidad de responder \"primo\"")
    ax.set_title("Un compuesto común engaña a lo sumo la mitad de las veces; un Carmichael, mucho más", fontsize=10)
    ax.legend(fontsize=8, loc="lower right"); ax.grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_probabilidad_de_engano.png"), dpi=130)
    plt.close(fig)


def fig2(carm, chern):
    fig, ax = plt.subplots(figsize=(8.2, 4.3))
    es = [1 - 10 ** (-x / 50) for x in range(10, 260)]
    ax.loglog([1 - e for e in es], [rondas(e) for e in es], color=GRIS, label="rondas para error < 10⁻⁹ con error por ronda ε")
    ax.scatter([1 - float(p) for n, p, f in carm], [rondas(float(p)) for n, p, f in carm], color=AZUL, zorder=3,
               label="Carmichael < 20 000")
    ax.scatter([1 - e for k, n, e in chern], [rondas(e) for k, n, e in chern], color=NARANJA, marker="s", zorder=3,
               label="Chernick (6k+1)(12k+1)(18k+1)")
    ax.scatter([0.5], [rondas(0.5)], color=ROJO, marker="*", s=120, zorder=4, label="ε = 1/2: 30 rondas")
    ax.invert_xaxis()
    ax.set_xlabel("1 − ε (probabilidad de detectar el compuesto en una ronda)")
    ax.set_ylabel("rondas")
    ax.set_title("Si ε se acerca a 1, las rondas crecen como 20.7/(1 − ε): no hay número fijo", fontsize=10)
    ax.legend(fontsize=8); ax.grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_rondas.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    primos = [n for n in range(3, 2000, 2) if es_primo(n)]
    assert all(pow(a, n - 1, n) == 1 for n in primos for a in range(1, n))
    print(f"(a) los {len(primos)} primos impares < 2000 responden \"primo\" con todo a en 1..n-1")
    n = 561
    cop = [a for a in range(1, n) if math.gcd(a, n) == 1]
    assert all(pow(a, 560, n) == 1 for a in cop)
    m = mentirosos(n)
    print(f"(b) 561 = {factores(561)}: los {len(cop)} a coprimos cumplen a^560 = 1; los {560 - len(cop)} no coprimos, "
          f"ninguno; probabilidad de \"primo\" = {Fraction(m, 560)} = {m / 560:.4f}")
    carm = []
    for n in range(9, 20000, 2):
        if not es_primo(n) and carmichael_directo(n):
            assert korselt(n) and mentirosos(n) == phi(n)
            carm.append((n, Fraction(phi(n), n - 1), factores(n)))
    print(f"(c) {len(carm)} compuestos impares < 20 000 con la propiedad (verificada con todos los a), "
          "todos libres de cuadrados con p - 1 | n - 1:")
    for n, p, f in carm:
        print(f"    {n} = {'·'.join(map(str, f))}: phi(n)/(n-1) = {p} = {float(p):.4f}; rondas para 1e-9: {rondas(float(p))}")
    otros, peor = [], (0, 0)
    for n in range(9, 3000, 2):
        if not es_primo(n) and n not in {c[0] for c in carm}:
            fr = mentirosos(n) / (n - 1)
            otros.append((n, fr)); peor = max(peor, (fr, n))
    print(f"compuestos impares no Carmichael < 3000: {len(otros)}; mayor fracción de a que mienten: "
          f"{peor[0]:.4f} (n = {peor[1]} = {'·'.join(map(str, factores(peor[1])))}); nunca > 1/2: {peor[0] <= 0.5}")
    chern = []
    for k, n, f in chernick(8):
        assert korselt(n)
        eps = Fraction(phi(n), n - 1)
        assert eps == Fraction(36 * k * k, 36 * k * k + 11 * k + 1)
        chern.append((k, n, float(eps)))
        print(f"Chernick k = {k}: {'·'.join(map(str, f))} = {n}; epsilon = 36k^2/(36k^2+11k+1) = {float(eps):.6f}; "
              f"rondas para 1e-9: {rondas(float(eps))}")
    n = chernick(2)[1][1]
    assert carmichael_directo(n)
    print(f"verificación directa (todos los a) de {n}: a^(n-1) = 1 para todo a coprimo")
    print(f"con epsilon = 1/2: {rondas(0.5)} rondas; ln(10^9) = {math.log(1e9):.3f}")
    fig1(carm, otros); fig2(carm, chern)
    guardar_salida()
