"""Ejercicio 7 (tema 3, clase 9): números en unario.

- Largo en unario de la salida de a_suma (capítulo 19, §8) contra el largo de la fórmula: exponencial.
- Largo en unario de la salida de la reducción 3-PARTICIÓN -> makespan (capítulo 23, §8): lineal.
- Tabla de suma de subconjuntos O(nT) contra el largo unario de la entrada: polinomial.
- Mochila por valores (capítulo 23, §2): celdas contra el largo unario.
"""
import builtins
import math
import os
import random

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
# Paleta: rojo = 3-SAT -> suma (exponencial en unario), azul = 3-PARTICIÓN -> makespan (lineal), gris = entrada.
ROJO, AZUL, GRIS = "#d64545", "#2f6fdd", "#9aa5b1"


def a_suma(clausulas, n, base=10, meta_clausula=4):  # capítulo 19, §8
    k = len(clausulas)
    filas = []
    for i in range(1, n + 1):
        for nombre, l in ((f"y{i}", i), (f"z{i}", -i)):
            filas.append((nombre, [int(c == i - 1) for c in range(n)] + [int(l in cl) for cl in clausulas]))
    for j in range(k):
        for nombre, h in ((f"g{j + 1}", 1), (f"h{j + 1}", 2)):
            filas.append((nombre, [0] * n + [h * (c == j) for c in range(k)]))
    meta = [1] * n + [meta_clausula] * k
    valor = lambda digitos: sum(d * base ** e for e, d in enumerate(reversed(digitos)))
    return filas, [valor(d) for _, d in filas], valor(meta), meta


def formula(rng, n, k):
    return [[v * rng.choice([1, -1]) for v in rng.sample(range(1, n + 1), 3)] for _ in range(k)]


def suma_tabla(a, T):
    alcanza = [True] + [False] * T
    pasos = 0
    for x in a:
        for s in range(T, x - 1, -1):
            pasos += 1
            alcanza[s] = alcanza[s] or alcanza[s - x]
    return alcanza[T], pasos


if __name__ == "__main__":
    rng = random.Random(7)
    filas_red = []
    for n in range(3, 9):
        k = 2 * n
        phi = formula(rng, n, k)
        largo_formula = 3 * k                      # literales
        _, numeros, T, _ = a_suma(phi, n)
        unario = sum(numeros) + T
        decimal = sum(len(str(x)) for x in numeros) + len(str(T))
        filas_red.append((largo_formula, unario, decimal))
        print("3-SAT -> suma, n = %d, k = %d (%d literales): salida en decimal %d símbolos, en unario %d = %.2e" % (
            n, k, largo_formula, decimal, unario, unario))
    filas_part = []
    for q in [2, 4, 8, 16, 32]:
        B = 100
        a = []
        for _ in range(q):
            while True:
                x, y = rng.randint(26, 49), rng.randint(26, 49)
                z = B - x - y
                if 25 < z < 50:
                    a += [x, y, z]
                    break
        entrada_unaria = sum(a) + B
        salida_unaria = sum(a) + q + B           # duraciones t_i = a_i, m = q, meta B
        filas_part.append((entrada_unaria, salida_unaria))
        print("3-PARTICIÓN -> makespan, q = %2d: entrada unaria %5d símbolos, salida unaria %5d" % (
            q, entrada_unaria, salida_unaria))
    for n in [10, 20, 40]:
        a = [rng.randint(1, 50) for _ in range(n)]
        T = sum(a) // 2
        largo = sum(a) + T
        r, pasos = suma_tabla(a, T)
        print("suma de subconjuntos n = %d: largo unario %d, tabla %d pasos <= largo^2 = %d" % (
            n, largo, pasos, largo ** 2))

    fig, ax = plt.subplots(figsize=(6.6, 4.2))
    xs = [f[0] for f in filas_red]
    ax.semilogy(xs, [f[1] for f in filas_red], "o-", color=ROJO, label="3-SAT → suma: salida en unario")
    ax.semilogy(xs, [f[2] for f in filas_red], "s-", color=GRIS, label="3-SAT → suma: salida en decimal")
    ax.set_xlabel("literales de la fórmula (3k, con k = 2n)")
    ax.set_ylabel("símbolos de la salida")
    ax.set_title("En unario, la reducción a suma de subconjuntos deja de ser polinomial", fontsize=10)
    ax.legend(fontsize=9)
    ax.grid(alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_largo_unario.png"), dpi=130)
    plt.close(fig)
    guardar_salida()
