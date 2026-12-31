"""Ejercicio 9 (tema 2, clase 6): F(S) = suma de f(T) sobre los T ⊆ S, para todo S.

(a) Recorrer los subconjuntos de cada S: se cuentan las sumas, que son 3^n − 2^n.
(b) Un elemento a la vez: después de procesar 0..i-1, F[S] suma f(T) sobre los T ⊆ S
que coinciden con S fuera de {0..i-1}. Se comprueba el invariante en cada paso, se
cuentan las sumas (n 2^(n-1)) y se miden los tiempos.
"""
import builtins
import gc
import math
import os
import random
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

_SALIDA = []


def print(*a, **k):                      # imprime y guarda en salida.txt
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: naranja = recorrer subconjuntos, azul = un elemento a la vez, verde = T que ya
# suman en F[S], gris = resto.
NARANJA, AZUL, VERDE, GRIS = "#e08a1e", "#2f6fdd", "#2e9e5b", "#dde3ea"


def segundos(f, *args, veces=1):
    mejor = math.inf
    gc.disable()
    for _ in range(veces):
        inicio = time.perf_counter()
        f(*args)
        mejor = min(mejor, time.perf_counter() - inicio)
    gc.enable()
    return mejor


# --- (a) recorrer los subconjuntos de cada S -----------------------------------------
def por_subconjuntos(f, n):
    F, sumas = [0] * (1 << n), 0
    for S in range(1 << n):
        T, total = S, f[S]                  # recorre los T ⊆ S, de S hacia abajo
        while T:
            T = (T - 1) & S
            total += f[T]
            sumas += 1
        F[S] = total
    return F, sumas


# --- (b) un elemento a la vez ---------------------------------------------------------
def un_elemento_a_la_vez(f, n, verificar=False):
    F, sumas = list(f), 0
    for i in range(n):
        bit = 1 << i
        for S in range(1 << n):
            if S & bit:
                F[S] += F[S ^ bit]
                sumas += 1
        if verificar:                        # el invariante después de procesar 0..i
            bajos = (1 << (i + 1)) - 1
            for S in range(1 << n):
                esperado = sum(f[T] for T in range(1 << n)
                               if T & ~S == 0 and (T & ~bajos) == (S & ~bajos))
                assert F[S] == esperado
    return F, sumas


def comprobar():
    rng = random.Random(9)
    filas = []
    for n in range(0, 13):
        f = [rng.randint(-50, 50) for _ in range(1 << n)]
        Fa, sa = por_subconjuntos(f, n)
        Fb, sb = un_elemento_a_la_vez(f, n, verificar=n <= 6)
        assert Fa == Fb
        assert sa == 3 ** n - 2 ** n and sb == n * 2 ** (n - 1) if n else sb == 0
        filas.append((n, sa, sb))
    return filas


def medir():
    rng = random.Random(10)
    filas = []
    for n in range(8, 17, 2):
        f = [rng.randint(0, 9) for _ in range(1 << n)]
        ta = segundos(por_subconjuntos, f, n, veces=1)
        tb = segundos(un_elemento_a_la_vez, f, n, veces=3)
        filas.append((n, ta, tb))
    return filas


# --- figuras -------------------------------------------------------------------------
def fig1():
    n, S = 3, 0b111
    fig, axs = plt.subplots(1, 4, figsize=(13, 3.2))
    for i, ax in enumerate(axs):
        bajos = (1 << i) - 1
        ax.axis("off")
        ax.set_xlim(0, 4)
        ax.set_ylim(-.3, 2.3)
        for k, T in enumerate(range(1 << n)):
            x, y = (k % 4) + .5, 1.6 - (k // 4) * 1.1
            dentro = T & ~S == 0 and (T & ~bajos) == (S & ~bajos)
            ax.add_patch(plt.Rectangle((x - .42, y - .3), .84, .6,
                                       color=VERDE if dentro else GRIS))
            nombre = "{" + ",".join(str(b) for b in range(n) if T >> b & 1) + "}"
            ax.text(x, y, nombre, ha="center", va="center",
                    color="white" if dentro else "#555", fontsize=9)
        ax.set_title(f"después de procesar {i} elemento(s)\nF[{{0,1,2}}] suma "
                     f"{sum(1 for T in range(8) if (T & ~bajos) == (S & ~bajos))} términos",
                     fontsize=9)
    fig.suptitle("Invariante para S = {0, 1, 2}: los T ⊆ S que coinciden con S fuera de "
                 "los elementos ya procesados (verde)", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_invariante.png"), dpi=130)
    plt.close(fig)


def fig2(filas):
    fig, ax = plt.subplots(figsize=(7.5, 3.6))
    ns = [n for n, *_ in filas if n >= 1]
    ax.semilogy(ns, [a for n, a, _ in filas if n >= 1], "o-", color=NARANJA,
                label="recorrer subconjuntos: 3ⁿ − 2ⁿ")
    ax.semilogy(ns, [b for n, _, b in filas if n >= 1], "s-", color=AZUL,
                label="un elemento a la vez: n·2ⁿ⁻¹")
    ax.set_xlabel("n")
    ax.set_ylabel("sumas (escala log)")
    ax.legend(fontsize=8)
    ax.set_title("Sumas contadas por el script (coinciden con las fórmulas)", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_sumas.png"), dpi=130)
    plt.close(fig)


def fig3(filas):
    fig, ax = plt.subplots(figsize=(7.5, 3.6))
    ns = [n for n, *_ in filas]
    ax.semilogy(ns, [a for _, a, _ in filas], "o-", color=NARANJA, label="recorrer subconjuntos")
    ax.semilogy(ns, [b for _, _, b in filas], "s-", color=AZUL, label="un elemento a la vez")
    ax.set_xlabel("n")
    ax.set_ylabel("segundos (escala log)")
    ax.legend(fontsize=8)
    ax.set_title("Tiempos medidos", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_tiempos.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    filas = comprobar()
    for n, a, b in filas:
        print(f"n = {n:2d}: recorrer subconjuntos {a:7d} sumas (3^n − 2^n = {3**n - 2**n}),"
              f" un elemento a la vez {b:6d} (n 2^(n-1) = {n * 2**(n-1) if n else 0})")
    print("F igual en las dos versiones para n = 0..12; invariante comprobado tras cada "
          "elemento para n <= 6")
    tiempos = medir()
    for n, a, b in tiempos:
        print(f"n = {n}: recorrer {a:.4f} s, un elemento a la vez {b:.4f} s, razón {a/b:.1f}")
    fig1(); fig2(filas); fig3(tiempos)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
