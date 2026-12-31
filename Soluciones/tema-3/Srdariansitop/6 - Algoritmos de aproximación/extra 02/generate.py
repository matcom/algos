"""Ejercicio 2 (tema 3, clase 6): entradas ajustadas.

(a) n aristas disjuntas (n K_2): cubrimiento_emparejamiento devuelve 2n vértices en todo orden; el óptimo es n.
    Se prueban todos los órdenes (y ambas orientaciones de cada arista) para n <= 4, y 2000 órdenes al azar
    para n hasta 10; el óptimo por fuerza bruta.
(b) m(m - 1) tareas de duración 1 y después una de duración m: graham da 2m - 1, el óptimo es m
    (carga_optima del capítulo), razón 2 - 1/m, para m = 2..8.
"""
import builtins
import itertools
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
# Paleta: rojo = vértices del algoritmo, verde = cubrimiento óptimo, azul = tareas unitarias, naranja = tarea larga.
ROJO, VERDE, AZUL, NARANJA, GRIS = "#d64545", "#2e9e5b", "#2f6fdd", "#e08a1e", "#9aa5b1"


def cubrimiento_emparejamiento(aristas):
    C, M = set(), []
    for u, v in aristas:
        if u not in C and v not in C:
            C |= {u, v}
            M.append((u, v))
    return C, M


def cubrimiento_optimo(n, aristas):
    for k in range(n + 1):
        for S in itertools.combinations(range(n), k):
            if all(u in S or v in S for u, v in aristas):
                return k


def graham(t, m):
    carga, asign = [0] * m, []
    for x in t:
        i = min(range(m), key=lambda i: carga[i])
        carga[i] += x
        asign.append(i)
    return max(carga), asign


def carga_optima(t, m):
    mejor = sum(t)
    t = sorted(t, reverse=True)

    def poner(j, carga):
        nonlocal mejor
        if max(carga) >= mejor:
            return
        if j == len(t):
            mejor = max(carga)
            return
        for i in range(m):
            if carga[i] not in carga[:i]:
                carga[i] += t[j]
                poner(j + 1, carga)
                carga[i] -= t[j]

    poner(0, [0] * m)
    return mejor


def disjuntas(n):
    return [(2 * i, 2 * i + 1) for i in range(n)]


def parte_a():
    print("(a) n aristas disjuntas")
    for n in range(1, 5):
        A = disjuntas(n)
        tam = set()
        for perm in itertools.permutations(A):
            for ori in itertools.product([0, 1], repeat=n):
                orden = [(v, u) if o else (u, v) for (u, v), o in zip(perm, ori)]
                tam.add(len(cubrimiento_emparejamiento(orden)[0]))
        opt = cubrimiento_optimo(2 * n, A)
        print("  n = %d: %d órdenes y orientaciones, tamaños devueltos %s, óptimo %d" % (
            n, len(list(itertools.permutations(A))) * 2 ** n, sorted(tam), opt))
        assert tam == {2 * n} and opt == n
    rng = random.Random(0)
    for n in range(5, 11):
        A = disjuntas(n)
        tam = set()
        for _ in range(2000):
            B = A[:]
            rng.shuffle(B)
            tam.add(len(cubrimiento_emparejamiento(B)[0]))
        opt = cubrimiento_optimo(2 * n, A) if n <= 8 else None
        print("  n = %d: 2000 órdenes al azar, tamaños %s, óptimo %s" % (n, sorted(tam), opt if opt else "n (lema 1)"))
        assert tam == {2 * n} and (opt is None or opt == n)


def entrada_b(m):
    return [1] * (m * (m - 1)) + [m]


def parte_b():
    print("(b) m(m-1) tareas de 1 y una de m al final")
    for m in range(2, 9):
        t = entrada_b(m)
        L, asign = graham(t, m)
        opt = carga_optima(t, m)
        antes = [sum(1 for k in range(len(t) - 1) if asign[k] == i) for i in range(m)]
        print("  m = %d: cargas antes de la última %s, Graham %d, óptimo %d, razón %s = 2 - 1/m: %s" % (
            m, antes, L, opt, Fraction(L, opt), Fraction(L, opt) == 2 - Fraction(1, m)))
        assert L == 2 * m - 1 and opt == m


def fig1():
    n = 4
    A = disjuntas(n)
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.2))
    for ax, tit, marcados, col in [(axs[0], "cubrimiento_emparejamiento: %d vértices" % (2 * n), set(range(2 * n)), ROJO),
                                   (axs[1], "óptimo: %d vértices (un extremo por arista)" % n, set(range(0, 2 * n, 2)), VERDE)]:
        for i, (u, v) in enumerate(A):
            ax.plot([i, i], [0, 1], color="black", lw=2)
            for x, y in [(u, (i, 1)), (v, (i, 0))]:
                en = x in marcados
                ax.scatter(*y, s=500, fc="white", ec=col if en else GRIS, lw=2.5 if en else 1, zorder=3)
                ax.text(*y, str(x), ha="center", va="center", zorder=4)
        ax.set_xlim(-0.6, n - 0.4)
        ax.set_ylim(-0.4, 1.4)
        ax.axis("off")
        ax.set_title(tit, fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_aristas_disjuntas.png"), dpi=130)
    plt.close(fig)


def fig2():
    m = 4
    t = entrada_b(m)
    L, asign = graham(t, m)
    fig, axs = plt.subplots(2, 1, figsize=(8, 4.8), sharex=True)
    for ax, maquinas, tit in [
        (axs[0], [[t[k] for k in range(len(t)) if asign[k] == i] for i in range(m)],
         "Graham (orden de llegada: doce tareas de 1 y al final una de 4): makespan %d" % L),
        (axs[1], [[4], [1] * 4, [1] * 4, [1] * 4], "Óptimo: makespan %d = máx t_j = T/m" % m)]:
        for i, tareas in enumerate(maquinas):
            x = 0
            for d in tareas:
                ax.barh(i, d, left=x, color=NARANJA if d > 1 else AZUL, ec="white", height=0.6)
                x += d
            ax.text(x + 0.1, i, str(x), va="center", fontsize=9)
        ax.set_yticks(range(m))
        ax.set_yticklabels(["M%d" % (i + 1) for i in range(m)])
        ax.invert_yaxis()
        ax.set_title(tit, fontsize=10)
    axs[1].set_xlim(0, 8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_graham_ajustado.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    parte_a()
    parte_b()
    fig1()
    fig2()
    guardar_salida()
