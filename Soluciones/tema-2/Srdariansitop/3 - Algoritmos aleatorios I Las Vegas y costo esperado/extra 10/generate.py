"""Ejercicio 10 (tema 2, clase 3): el adversario que ve las monedas de quicksort.

1. Dada una sucesión fija de monedas (un random.Random(semilla)), el adversario calcula
   qué índice devolverá random.choice en las llamadas con subarreglos de largo
   n, n-1, ..., 2, y construye la entrada en la que cada pivote es el mínimo de su
   subarreglo: n(n-1)/2 comparaciones. La misma entrada con otras monedas es buena.
2. Quicksort que baraja con random.seed(0) y usa el primer elemento como pivote: es
   determinista, y la entrada que el barajado convierte en la lista ordenada cuesta
   n(n-1)/2.
"""
import builtins
import math
import os
import random
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

sys.setrecursionlimit(20_000)
_SALIDA = []


def print(*a, **k):                      # imprime y guarda en salida.txt
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: rojo = entrada del adversario con las monedas que vio, azul = otras monedas
# o entrada al azar, verde = ya en su lugar, naranja = fórmula 2(n+1)H_n - 4n,
# gris = n(n-1)/2.
ROJO, AZUL, VERDE, NARANJA, GRIS = "#d64545", "#2f6fdd", "#2e9e5b", "#e08a1e", "#7b8794"
SEMILLA = 2026


# ----------------------------------------------------------------------------
# El código de la §2
# ----------------------------------------------------------------------------
def quicksort(A, pivote, cuenta, registro=None):
    if len(A) <= 1:
        return list(A)
    x = pivote(A)
    cuenta[0] += len(A) - 1
    if registro is not None:
        registro.append((x, list(A)))
    menores = [a for a in A if a < x]
    iguales = [a for a in A if a == x]
    mayores = [a for a in A if a > x]
    return (quicksort(menores, pivote, cuenta, registro) + iguales
            + quicksort(mayores, pivote, cuenta, registro))


def comparaciones(A, pivote):
    cuenta = [0]
    assert quicksort(A, pivote, cuenta) == sorted(A)
    return cuenta[0]


def formula(n):
    return 2 * (n + 1) * sum(1 / k for k in range(1, n + 1)) - 4 * n


# ----------------------------------------------------------------------------
# 1. El adversario que ve las monedas
# ----------------------------------------------------------------------------
def indices_de_las_monedas(semilla, n):
    """El índice que random.choice devolverá en la llamada con un subarreglo de largo m,
    si las llamadas llegan con largos n, n-1, ..., 2 en ese orden."""
    rng = random.Random(semilla)
    return {m: rng.choice(range(m)) for m in range(n, 1, -1)}


def entrada_del_adversario(semilla, n):
    """A_1 = [0]; A_m = A_{m-1} + 1 con el 0 insertado en el índice que tocará con largo m."""
    if n == 0:
        return []
    idx = indices_de_las_monedas(semilla, n)
    A = [0]
    for m in range(2, n + 1):
        A = [x + 1 for x in A]
        A.insert(idx[m], 0)
    return A


def con_monedas(semilla):
    return random.Random(semilla).choice


# ----------------------------------------------------------------------------
# 2. Barajar con random.seed(0) y pivote el primero
# ----------------------------------------------------------------------------
def quicksort_barajado(A, cuenta):
    random.seed(0)                       # escrito en el código
    B = list(A)
    random.shuffle(B)
    return quicksort(B, lambda C: C[0], cuenta)


def permutacion_del_barajado(n):
    random.seed(0)
    P = list(range(n))
    random.shuffle(P)                    # B[j] = A[P[j]]
    return P


def entrada_contra_el_barajado(n):
    """La entrada que el barajado deja ordenada: A[P[j]] = j."""
    P = permutacion_del_barajado(n)
    A = [0] * n
    for j, p in enumerate(P):
        A[p] = j
    return A


def comparaciones_barajado(A):
    cuenta = [0]
    assert quicksort_barajado(A, cuenta) == sorted(A)
    return cuenta[0]


def comprobar():
    n = 10
    idx = indices_de_las_monedas(SEMILLA, n)
    A = entrada_del_adversario(SEMILLA, n)
    print(f"monedas random.Random({SEMILLA}), n = {n}: índices que devolverá choice "
          f"con largos 10..2: {[idx[m] for m in range(n, 1, -1)]}")
    print(f"  entrada del adversario: {A}")
    reg = []
    quicksort(A, con_monedas(SEMILLA), [0], reg)
    print(f"  pivotes elegidos: {[x for x, _ in reg]} (cada uno el mínimo de su subarreglo)")
    print(f"  comparaciones: {comparaciones(A, con_monedas(SEMILLA))} = n(n-1)/2 = {n * (n - 1) // 2}")

    for semilla in range(50):
        for n in list(range(0, 60)) + [100, 500, 1000]:
            A = entrada_del_adversario(semilla, n)
            assert sorted(A) == list(range(n))
            assert comparaciones(A, con_monedas(semilla)) == n * (n - 1) // 2
    print("50 semillas, n = 0..59, 100, 500, 1000: siempre n(n-1)/2 comparaciones")

    print("\nla misma entrada del adversario con otras monedas (media de 200 semillas):")
    filas = []
    for n in [10, 100, 1000]:
        A = entrada_del_adversario(SEMILLA, n)
        otras = sum(comparaciones(A, con_monedas(10 ** 6 + s)) for s in range(200)) / 200
        filas.append((n, otras))
        print(f"  n = {n:>4}: con las monedas que vio {n * (n - 1) // 2:>6}; con otras "
              f"{otras:9.1f}; 2(n+1)H_n - 4n = {formula(n):9.1f}")

    print("\nquicksort que baraja con random.seed(0) y usa el primer pivote:")
    rng = random.Random(7)
    for n in [10, 100, 1000]:
        mala = entrada_contra_el_barajado(n)
        assert sorted(mala) == list(range(n))
        c_mala = comparaciones_barajado(mala)
        c_ord = comparaciones_barajado(list(range(n)))
        c_inv = comparaciones_barajado(list(range(n))[::-1])
        c_azar = sum(comparaciones_barajado(rng.sample(range(n), n)) for _ in range(20)) / 20
        print(f"  n = {n:>4}: ordenada {c_ord:>6}, invertida {c_inv:>6}, al azar (media 20) "
              f"{c_azar:9.1f}, entrada del adversario {c_mala:>6} = n(n-1)/2")
        assert c_mala == n * (n - 1) // 2
    print(f"  la entrada del adversario con n = 10: {entrada_contra_el_barajado(10)}")
    for n in range(0, 301):
        assert comparaciones_barajado(entrada_contra_el_barajado(n)) == n * (n - 1) // 2
    print("  n = 0..300: la entrada del adversario siempre cuesta n(n-1)/2")
    return filas


# ----------------------------------------------------------------------------
# Figuras
# ----------------------------------------------------------------------------
def fig1():
    n = 9
    idx = indices_de_las_monedas(SEMILLA, n)
    fig, ax = plt.subplots(figsize=(10.5, 5.2))
    ax.set_xlim(-2.2, n + 3.5)
    ax.set_ylim(-0.8, n - 0.2)
    ax.axis("off")
    A = [0]
    filas = [(1, [0], 0)]
    for m in range(2, n + 1):
        A = [x + 1 for x in A]
        A.insert(idx[m], 0)
        filas.append((m, list(A), idx[m]))
    for m, B, i in filas:
        y = n - m
        ax.text(-0.3, y, f"A_{m}", ha="right", va="center", fontsize=10, weight="bold")
        for j, v in enumerate(B):
            rojo = j == i
            ax.add_patch(plt.Rectangle((j, y - 0.38), 0.92, 0.76, fc=ROJO if rojo else "#dbe7fb",
                                       ec="black", lw=0.8))
            ax.text(j + 0.46, y, str(v), ha="center", va="center", fontsize=9,
                    color="white" if rojo else "black")
        if m >= 2:
            ax.text(n + 0.3, y, f"choice con largo {m} → índice {i}", va="center",
                    fontsize=8, color="#444")
    ax.set_title(f"La entrada del adversario para las monedas random.Random({SEMILLA}): "
                 f"el 0 (rojo) va donde caerá el pivote", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_construccion.png"), dpi=130)
    plt.close(fig)


def fig2():
    n = 10
    A = entrada_del_adversario(SEMILLA, n)
    reg = []
    quicksort(A, con_monedas(SEMILLA), [0], reg)
    fig, ax = plt.subplots(figsize=(8, 3.6))

    def dibujar(t):
        ax.clear()
        ax.set_xlim(-0.5, n + 0.5)
        ax.set_ylim(-1.3, n + 1.6)
        ax.axis("off")
        if t < len(reg):
            x, B = reg[t]
            hechos = set(range(n)) - set(B)
            c = sum(len(Bj) - 1 for _, Bj in reg[:t + 1])
            texto = (f"largo {len(B)}: las monedas eligen el índice {B.index(x)}, "
                     f"donde está {x}, el mínimo  →  total {c}")
        else:
            x, B, hechos = None, [], set(range(n))
            texto = f"terminado: {n * (n - 1) // 2} = n(n−1)/2 comparaciones"
        for j, v in enumerate(sorted(hechos)):
            ax.bar(j, v + 1, color=VERDE, width=0.8)
        for i, v in enumerate(B):
            ax.bar(i + len(hechos), v + 1, color=ROJO if v == x else AZUL, width=0.8)
            ax.text(i + len(hechos), v + 1.2, str(v), ha="center", fontsize=8)
        ax.text(n / 2, -0.8, texto, ha="center", fontsize=9)
        ax.set_title(f"Quicksort con las monedas random.Random({SEMILLA}) sobre {A}",
                     fontsize=9)

    anim = FuncAnimation(fig, dibujar, frames=len(reg) + 2, interval=900)
    anim.save(os.path.join(OUT, "fig2_traza.gif"), writer=PillowWriter(fps=1))
    plt.close(fig)


def fig3():
    ns = list(range(10, 1001, 30))
    fig, ax = plt.subplots(figsize=(8, 4.4))
    ax.plot(ns, [n * (n - 1) / 2 for n in ns], color=GRIS, lw=4, alpha=0.5, label="n(n−1)/2")
    ax.plot(ns, [comparaciones(entrada_del_adversario(SEMILLA, n), con_monedas(SEMILLA))
                 for n in ns], "o", color=ROJO, ms=4,
            label="entrada del adversario, con las monedas que vio")
    ax.plot(ns, [comparaciones(entrada_del_adversario(SEMILLA, n), con_monedas(n + 1))
                 for n in ns], "s", color=AZUL, ms=3,
            label="la misma entrada, con otras monedas")
    ax.plot(ns, [formula(n) for n in ns], color=NARANJA, label="2(n+1)Hₙ − 4n")
    ax.set_yscale("log")
    ax.set_xlabel("n")
    ax.set_ylabel("comparaciones")
    ax.set_title("Si el adversario ve las monedas, vuelve el peor caso", fontsize=11)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_monedas_vistas.png"), dpi=130)
    plt.close(fig)


def fig4():
    ns = list(range(10, 1001, 30))
    rng = random.Random(3)
    fig, ax = plt.subplots(figsize=(8, 4.4))
    ax.plot(ns, [n * (n - 1) / 2 for n in ns], color=GRIS, lw=4, alpha=0.5, label="n(n−1)/2")
    ax.plot(ns, [comparaciones_barajado(entrada_contra_el_barajado(n)) for n in ns], "o",
            color=ROJO, ms=4, label="entrada que el barajado deja ordenada")
    ax.plot(ns, [comparaciones_barajado(list(range(n))) for n in ns], "^", color=VERDE, ms=4,
            label="lista ordenada")
    ax.plot(ns, [comparaciones_barajado(rng.sample(range(n), n)) for n in ns], "s",
            color=AZUL, ms=3, label="permutación al azar")
    ax.plot(ns, [formula(n) for n in ns], color=NARANJA, label="2(n+1)Hₙ − 4n")
    ax.set_yscale("log")
    ax.set_xlabel("n")
    ax.set_ylabel("comparaciones")
    ax.set_title("Barajar con random.seed(0): bien en las entradas obvias, "
                 "cuadrático en la del adversario", fontsize=10)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig4_barajado_semilla_fija.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    comprobar()
    fig1()
    fig2()
    fig3()
    fig4()
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
