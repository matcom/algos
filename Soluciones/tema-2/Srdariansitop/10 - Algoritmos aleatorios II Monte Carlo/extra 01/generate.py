"""Ejercicio 1 (tema 2, clase 10): Freivalds con r_j uniforme en {0, ..., q - 1}.

- Enumeración exacta (con fracciones): para toda D != 0 de 2 x 2 con entradas en {-2..2} y
  de 3 x 3 con entradas en {-1, 0, 1}, la fracción de vectores r con Dr = 0 es <= 1/q, y el
  máximo es exactamente 1/q.
- La matriz con una sola entrada no nula da exactamente 1/q para cada q (exacto para q <= 12).
- Módulo un primo p: con entradas de D no todas múltiplos de p y q <= p la cota sigue; con
  D = p E la ronda dice "sí" siempre; con q > p la cota 1/q se puede romper.
- Simulación con matrices de 30 x 30 y una entrada mala.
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
# Paleta: azul = medido, rojo = cota 1/q, gris = puntos de la grilla que no pasan, naranja =
# los que pasan (Dr = 0), verde = caso correcto módulo p.
AZUL, ROJO, GRIS, NARANJA, VERDE = "#2f6fdd", "#d64545", "#c8ced6", "#e08a1e", "#2e9e5b"


# --- Del capítulo 15 (§3), sin cambios ---
def matriz(n, M=9):
    return [[random.randint(-M, M) for _ in range(n)] for _ in range(n)]

def producto(A, B):                               # el escolar: n³ multiplicaciones
    columnas = list(zip(*B))
    return [[sum(a * b for a, b in zip(fila, col)) for col in columnas] for fila in A]

def por_vector(A, x):                             # n² multiplicaciones
    return [sum(a * b for a, b in zip(fila, x)) for fila in A]
# --- fin de lo copiado ---


def ronda_q(A, B, C, q):
    """Una ronda con r_j uniforme en {0, ..., q - 1}."""
    r = [random.randrange(q) for _ in range(len(A))]
    return por_vector(A, por_vector(B, r)) == por_vector(C, r)


def prob_exacta(D, q, p=None):
    """Fracción exacta de los q^n vectores r con Dr = 0 (o Dr = 0 módulo p)."""
    n = len(D[0])
    pasa = 0
    for r in itertools.product(range(q), repeat=n):
        Dr = por_vector(D, r)
        if all((x % p == 0) if p else (x == 0) for x in Dr):
            pasa += 1
    return Fraction(pasa, q ** n)


def peor_caso(m, valores, q, p=None):
    peor, testigo = Fraction(0), None
    for ent in itertools.product(valores, repeat=m * m):
        D = [list(ent[i * m:(i + 1) * m]) for i in range(m)]
        if p and all(x % p == 0 for x in ent):
            continue                       # D = 0 módulo p: se trata aparte
        if not p and not any(ent):
            continue
        pr = prob_exacta(D, q, p)
        if pr > peor:
            peor, testigo = pr, D
    return peor, testigo


def fig1(med):
    qs = sorted(med)
    fig, ax = plt.subplots(figsize=(7.2, 4))
    ax.plot(qs, [med[q] for q in qs], "o-", color=AZUL, label="fracción medida (una entrada mala)")
    ax.plot(qs, [1 / q for q in qs], "s--", color=ROJO, label="1/q")
    ax.set_xscale("log", base=2); ax.set_yscale("log")
    ax.set_xlabel("q"); ax.set_ylabel("fracción que pasa una ronda")
    ax.set_title("Freivalds con r en {0, …, q − 1}: la ronda pasa con probabilidad 1/q", fontsize=10)
    ax.legend(fontsize=8.5); ax.grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_medido_vs_1_sobre_q.png"), dpi=130)
    plt.close(fig)


def fig2():
    """La grilla de r = (r1, r2) para una fila de D: a lo sumo un punto por columna."""
    q = 7
    filas = [((2, -1), "d = (2, −1): pasa si r2 = 2 r1"), ((1, 0), "d = (1, 0): pasa si r1 = 0"),
             ((1, 1), "d = (1, 1): pasa si r2 = −r1")]
    fig, axs = plt.subplots(1, 3, figsize=(12, 4.2))
    for ax, (d, tit) in zip(axs, filas):
        pasa = 0
        for r1 in range(q):
            for r2 in range(q):
                ok = d[0] * r1 + d[1] * r2 == 0
                pasa += ok
                ax.scatter([r1], [r2], s=90 if ok else 40, color=NARANJA if ok else GRIS, zorder=3)
        ax.set_xticks(range(q)); ax.set_yticks(range(q)); ax.set_aspect("equal")
        ax.set_xlabel("r1")
        ax.set_ylabel("r2")
        ax.set_title(f"{tit}\n{pasa} de {q * q} puntos ≤ {q * q}/q = {q}", fontsize=9.5)
        ax.grid(alpha=.2)
    fig.suptitle(f"q = {q}: fijado lo demás, la ecuación deja a lo sumo un valor para la coordenada "
                 "con coeficiente no nulo", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, .93))
    fig.savefig(os.path.join(OUT, "fig2_un_valor_por_columna.png"), dpi=130)
    plt.close(fig)


def fig3(tabla_p):
    p = 5
    qs = sorted(tabla_p)
    fig, ax = plt.subplots(figsize=(7.4, 4))
    ax.plot(qs, [float(tabla_p[q]) for q in qs], "o-", color=AZUL,
            label="peor caso exacto módulo p, D con alguna entrada no múltiplo de p")
    ax.plot(qs, [1 / q for q in qs], "s--", color=ROJO, label="1/q")
    ax.axvline(p, color=VERDE, ls=":", lw=1.5, label=f"q = p = {p}")
    ax.axhline(1, color=GRIS, ls="-.", label="D = p·E: pasa siempre")
    ax.set_xlabel("q"); ax.set_ylabel("probabilidad de decir “sí”")
    ax.set_title(f"Cuentas módulo p = {p}: la cota 1/q vale hasta q = p", fontsize=10)
    ax.legend(fontsize=8); ax.grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_modulo_p.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    # 1. enumeración exacta del peor caso
    for q in range(2, 8):
        peor, D = peor_caso(2, range(-2, 3), q)
        assert peor == Fraction(1, q)
        print(f"2 x 2, entradas en -2..2, q = {q}: peor probabilidad exacta {peor} (= 1/q); un testigo D = {D}")
    for q in (2, 3):
        peor, D = peor_caso(3, (-1, 0, 1), q)
        assert peor == Fraction(1, q)
        print(f"3 x 3, entradas en -1..1, q = {q}: peor probabilidad exacta {peor} (= 1/q)")
    # 2. una sola entrada no nula: exactamente 1/q
    for q in range(2, 13):
        for n in (1, 2, 3):
            D = [[0] * n for _ in range(n)]
            D[0][n - 1] = 1
            assert prob_exacta(D, q) == Fraction(1, q)
    print("D con una sola entrada no nula (n = 1, 2, 3; q = 2..12): probabilidad exacta 1/q")
    # 3. módulo p
    p = 5
    tabla_p = {}
    for q in range(2, 11):
        peor, D = peor_caso(2, range(0, p), q, p=p)
        tabla_p[q] = peor
        print(f"módulo p = {p}, q = {q:2}: peor caso exacto sobre D de 2 x 2 no nulas módulo p: {peor} "
              f"(1/q = {Fraction(1, q)}){'  <- rompe la cota' if peor > Fraction(1, q) else ''}")
        if q <= p:
            assert peor == Fraction(1, q)
    D = [[p, 0], [0, 2 * p]]
    print(f"D = {D} (múltiplos de p = {p}): probabilidad de 'sí' módulo p con q = 4: {prob_exacta(D, 4, p)}")
    # cota de entradas: si |d| < p, D != 0 implica D no nula módulo p
    n, M = 30, 9
    cota_d = n * M * M + M
    print(f"con n = {n} y entradas de A, B, C en [-{M}, {M}]: |d_ij| <= n M^2 + M = {cota_d}; "
          f"basta un primo p > {cota_d}, por ejemplo {next(x for x in range(cota_d + 1, 10 ** 6) if all(x % y for y in range(2, int(x ** .5) + 1)))}")
    # 4. simulación
    random.seed(1)
    A, B = matriz(n), matriz(n)
    AB = producto(A, B)
    med = {}
    T = 20000
    for q in (2, 4, 8, 16, 32, 64):
        pasan = 0
        for _ in range(T):
            C = [fila[:] for fila in AB]
            C[random.randrange(n)][random.randrange(n)] += random.choice((-1, 1))
            pasan += ronda_q(A, B, C, q)
        med[q] = pasan / T
        print(f"n = {n}, una entrada mala, q = {q:2}: pasan {pasan} de {T} = {pasan / T:.4f} (1/q = {1 / q:.4f})")
    fig1(med); fig2(); fig3(tabla_p)
    guardar_salida()
