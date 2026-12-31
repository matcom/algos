"""Ejercicio 10 (tema 2, clase 10): error de dos lados y la regla de la mayoría.

- (a) Calcula con fracciones exactas el error de "no si alguna ronda dice no" cuando cada ronda
  se equivoca con probabilidad 1/3 en una instancia "sí", y lo simula.
- (b) Compara la cola exacta de la binomial Pr[Bin(k, 1/3) >= (k+1)/2] con la cota
  (1/2)(sqrt(8)/3)^k, para k impar.
- (c) Busca el menor k impar con cota < 10^-9 (y el menor con la cola exacta < 10^-9),
  comprobando k y k - 2 con aritmética exacta.
- (d) Repite con error por ronda 1/2 - eps para varios eps.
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
# Paleta: naranja = regla "no si alguna dice no", azul = mayoría (exacta), rojo = cota
# demostrada, gris = referencias.
NARANJA, AZUL, ROJO, GRIS = "#e08a1e", "#2f6fdd", "#d64545", "#9aa5b1"


# (este ejercicio no usa código del capítulo)


def cola(k, p):
    """Pr[Bin(k, p) >= (k + 1)/2], exacta si p es Fraction."""
    m = (k + 1) // 2
    return sum(math.comb(k, j) * p ** j * (1 - p) ** (k - j) for j in range(m, k + 1))


def cota2(k, p):
    """El cuadrado de la cota (1/2)(4p(1-p))^(k/2), para compararla con racionales: (1/4)(4pq)^k."""
    return Fraction(1, 4) * (4 * p * (1 - p)) ** k


def menor_k_cota(p, delta):
    """El menor k impar con (1/2)(4pq)^(k/2) < delta, es decir (1/4)(4pq)^k < delta^2. Se estima con
    logaritmos y se decide con aritmética exacta en el k encontrado y en k - 2."""
    r = 4 * p * (1 - p)
    k = math.ceil(math.log(4 * float(delta) ** 2) / math.log(float(r)))
    k = max(1, k - 6) | 1
    while cota2(k, p) >= delta ** 2:
        k += 2
    assert k == 1 or cota2(k - 2, p) >= delta ** 2
    return k


def menor_k_cola(p, delta, desde=1):
    k = desde
    while cola(k, p) >= delta:
        k += 2
    return k


def cola_flotante(k, p):
    """La misma cola en punto flotante, sumando los términos en escala logarítmica (lgamma)."""
    m = (k + 1) // 2
    lp, lq = math.log(p), math.log(1 - p)
    lc = math.lgamma(k + 1)
    t = [lc - math.lgamma(j + 1) - math.lgamma(k - j + 1) + j * lp + (k - j) * lq for j in range(m, k + 1)]
    M = max(t)
    return math.exp(M) * sum(math.exp(x - M) for x in t)


def menor_k_cola_flotante(p, delta, hi):
    """Búsqueda binaria sobre k impar en [1, hi] (la cola baja con k impar); devuelve k."""
    lo = 0                                     # índices: k = 2i + 1
    hi_i = (hi - 1) // 2
    while lo < hi_i:
        mid = (lo + hi_i) // 2
        if cola_flotante(2 * mid + 1, p) < delta:
            hi_i = mid
        else:
            lo = mid + 1
    return 2 * lo + 1


def fig1():
    ks = list(range(1, 402, 2))
    p = Fraction(1, 3)
    fig, ax = plt.subplots(figsize=(8, 4.3))
    ax.semilogy(ks, [1 - (2 / 3) ** k for k in ks], color=NARANJA, lw=2, label="\"no si alguna dice no\" (instancia sí): 1 − (2/3)ᵏ")
    ax.semilogy(ks, [float(cola(k, p)) for k in ks], color=AZUL, lw=2, label="mayoría: cola exacta de Bin(k, 1/3)")
    ax.semilogy(ks, [0.5 * (math.sqrt(8) / 3) ** k for k in ks], "--", color=ROJO, label="cota demostrada (1/2)(√8/3)ᵏ")
    ax.axhline(1e-9, color=GRIS, ls=":", label="10⁻⁹")
    ax.set_xlabel("rondas k (impar)"); ax.set_ylabel("probabilidad de error")
    ax.set_title("Con error de dos lados, \"alguna dice no\" empeora con k; la mayoría mejora", fontsize=10)
    ax.legend(fontsize=8); ax.grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_dos_reglas.png"), dpi=130)
    plt.close(fig)


def fig2(filas):
    fig, ax = plt.subplots(figsize=(8, 4.3))
    es = [f[0] for f in filas]
    ax.loglog(es, [f[1] for f in filas], "o-", color=ROJO, label="rondas que pide la cota")
    ax.loglog(es, [f[2] for f in filas], "s-", color=AZUL, label="rondas que pide la cola de la binomial (sin cota)")
    ax.loglog(es, [math.log(1 / (2e-9)) / (2 * e * e) for e in es], ":", color=GRIS, label="ln(1/(2·10⁻⁹)) / (2ε²)")
    ax.set_xlabel("ε (error por ronda 1/2 − ε)"); ax.set_ylabel("rondas para error < 10⁻⁹")
    ax.set_title("Las rondas crecen como 1/ε²: con ε → 0 no hay amplificación", fontsize=10)
    ax.legend(fontsize=8.5); ax.grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_rondas_segun_eps.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    p = Fraction(1, 3)
    # (a)
    print("(a) instancia \"sí\", cada ronda dice \"no\" con probabilidad 1/3: error de \"no si alguna dice no\" = 1 - (2/3)^k")
    print("    " + ", ".join(f"k = {k}: {float(1 - (1 - p) ** k):.4f}" for k in (1, 3, 5, 10, 20, 50)))
    random.seed(10)
    T = 20000
    for k in (5, 21):
        alguna = sum(any(random.random() < 1 / 3 for _ in range(k)) for _ in range(T))
        mayoria = sum(sum(random.random() < 1 / 3 for _ in range(k)) >= (k + 1) // 2 for _ in range(T))
        print(f"    simulación k = {k}, {T} repeticiones: \"alguna dice no\" se equivoca {alguna / T:.4f} "
              f"(exacto {float(1 - (1 - p) ** k):.4f}); mayoría {mayoria / T:.4f} (exacto {float(cola(k, p)):.4f})")
    # (b)
    ok = all(cola(k, p) ** 2 <= cota2(k, p) for k in range(1, 402, 2))
    print(f"(b) cola exacta <= (1/2)(sqrt 8/3)^k para todo k impar 1..401 (comparando cuadrados exactos): {ok}; "
          f"c = sqrt(8)/3 = {math.sqrt(8) / 3:.4f}")
    print("    " + ", ".join(f"k = {k}: cola {float(cola(k, p)):.3e}, cota {0.5 * (math.sqrt(8) / 3) ** k:.3e}"
                             for k in (1, 11, 51, 101)))
    # (c)
    d = Fraction(1, 10 ** 9)
    kc = menor_k_cota(p, d)
    print(f"(c) menor k impar con cota < 1e-9: k = {kc}; cota(k) = {0.5 * (math.sqrt(8) / 3) ** kc:.3e}, "
          f"cota(k - 2) = {0.5 * (math.sqrt(8) / 3) ** (kc - 2):.3e} (decidido con (1/4)(8/9)^k contra 10^-18, exacto)")
    kx = menor_k_cola(p, d)
    print(f"    menor k impar con la cola exacta < 1e-9: k = {kx}; cola(k) = {float(cola(kx, p)):.3e}, "
          f"cola(k - 2) = {float(cola(kx - 2, p)):.3e}")
    k1 = 1
    while p ** k1 >= d:
        k1 += 1
    print(f"    comparación: con error de un solo lado 1/3 y la regla de §5 bastan {k1} rondas "
          f"((1/3)^{k1} = {float(p ** k1):.2e}); la cota de la mayoría pide {kc / kx:.3f} veces lo que pide la cola")
    # (d)
    filas = []
    for e in (Fraction(1, 6), Fraction(1, 10), Fraction(1, 20), Fraction(1, 50), Fraction(1, 100)):
        q = Fraction(1, 2) - e
        k1 = menor_k_cota(q, d)
        k2 = menor_k_cola_flotante(float(q), 1e-9, k1)
        assert cola_flotante(k2, float(q)) < 1e-9 <= cola_flotante(k2 - 2, float(q))
        filas.append((float(e), k1, k2))
        print(f"(d) eps = {e}: error por ronda {q}; rondas por la cota {k1} (exacto), por la cola {k2} "
              f"(punto flotante; cola(k) = {cola_flotante(k2, float(q)):.3e}, cola(k-2) = {cola_flotante(k2 - 2, float(q)):.3e}); "
              f"ln(1/(2e-9))/(2 eps^2) = {math.log(1 / 2e-9) / (2 * float(e) ** 2):.0f}")
    assert abs(cola_flotante(305, 1 / 3) - float(cola(305, p))) < 1e-20
    fig1(); fig2(filas)
    guardar_salida()
