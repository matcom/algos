"""Ejercicio 3 (tema 3, clase 9): independiente = V - cubrimiento_emparejamiento.

- Comprueba (a) en grafos al azar, (b) en la familia de n/2 aristas disjuntas, (c) la cota |V - C| >= alfa/2
  cuando tau <= n/3, y mide la razón |V - C| / alfa contra tau/n con la curva (n - 2 tau)/(n - tau).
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
# Paleta: azul = grafos al azar, rojo = familia de aristas disjuntas, gris = cotas.
AZUL, ROJO, GRIS = "#2f6fdd", "#d64545", "#555555"


def cubrimiento_emparejamiento(aristas):  # capítulo 21, §3
    C, M = set(), []
    for u, v in aristas:
        if u not in C and v not in C:
            C |= {u, v}
            M.append((u, v))
    return C, M


def es_independiente(S, aristas):
    return all(not (u in S and v in S) for u, v in aristas)


def tau(n, aristas):
    for k in range(n + 1):
        for S in itertools.combinations(range(n), k):
            if all(u in S or v in S for u, v in aristas):
                return k


def independiente_por_cover(n, aristas):
    C, _ = cubrimiento_emparejamiento(aristas)
    return set(range(n)) - C


if __name__ == "__main__":
    rng = random.Random(3)
    puntos = []
    malos_a = malos_c = casos_c = 0
    peor_c = Fraction(10)
    for _ in range(600):
        n = rng.randint(4, 12)
        p = rng.choice([0.08, 0.15, 0.3, 0.5])
        E = [(u, v) for u, v in itertools.combinations(range(n), 2) if rng.random() < p]
        rng.shuffle(E)
        S = independiente_por_cover(n, E)
        malos_a += not es_independiente(S, E)
        t = tau(n, E)
        alfa = n - t                       # lema 5 del capítulo 16
        r = Fraction(len(S), alfa)
        puntos.append((t / n, float(r)))
        if 3 * t <= n:
            casos_c += 1
            malos_c += 2 * len(S) < alfa
            peor_c = min(peor_c, r)
    print("(a) 600 grafos al azar (n de 4 a 12): V - C no es independiente en %d" % malos_a)
    print("(c) grafos con tau <= n/3: %d; |V - C| < alfa/2 en %d; peor razón %s = %.3f" % (
        casos_c, malos_c, peor_c, float(peor_c)))
    print("    razón |V - C| / alfa en todos: mínima %.3f, media %.3f; veces que V - C es vacío: %d" % (
        min(r for _, r in puntos), sum(r for _, r in puntos) / len(puntos), sum(r == 0 for _, r in puntos)))
    fam = []
    for n in [2, 4, 8, 16, 32]:
        E = [(2 * i, 2 * i + 1) for i in range(n // 2)]
        S = independiente_por_cover(n, E)
        if n <= 12:
            alfa = n - tau(n, E)
        else:
            alfa = n // 2   # tau = n/2: n/2 aristas disjuntas necesitan un extremo cada una
        fam.append((n, len(S), alfa))
        print("(b) n = %2d, %d aristas disjuntas: V - C = %s (tamaño %d), independiente máximo %d" % (
            n, n // 2, sorted(S), len(S), alfa))
    # un ejemplo con tau = n/3 donde |V - C| = alfa/2 exactamente
    E = [(0, 1), (2, 3), (4, 5), (0, 2)]  # n = 9 con 3 vértices aislados
    n = 9
    S = independiente_por_cover(n, E)
    t = tau(n, E)
    print("    ejemplo: n = %d, aristas %s: tau = %d, |V - C| = %d, alfa = %d, cota n - 2 tau = %d" % (
        n, E, t, len(S), n - t, n - 2 * t))

    fig, ax = plt.subplots(figsize=(6.8, 4.4))
    xs = [x for x, _ in puntos]
    ys = [y for _, y in puntos]
    ax.scatter(xs, ys, s=10, color=AZUL, alpha=0.45, label="grafos al azar (n de 4 a 12)")
    grid = [i / 200 for i in range(0, 100)]
    ax.plot(grid, [(1 - 2 * g) / (1 - g) if g <= 0.5 else 0 for g in grid], color=GRIS,
            label="cota (n − 2τ)/(n − τ)")
    ax.axvline(1 / 3, color=GRIS, ls=":", lw=1)
    ax.axhline(0.5, color=GRIS, ls=":", lw=1)
    ax.text(1 / 3 + 0.005, 0.95, "τ = n/3", fontsize=8.5, color=GRIS)
    ax.scatter([0.5], [0], s=60, color=ROJO, marker="s", zorder=3, label="n/2 aristas disjuntas")
    ax.set_xlabel("τ / n (cubrimiento mínimo sobre n)")
    ax.set_ylabel("|V − C| / α")
    ax.set_title("V − C contra el independiente máximo", fontsize=10)
    ax.legend(fontsize=8.5, loc="lower left")
    ax.set_ylim(-0.05, 1.05)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_razon_vs_tau.png"), dpi=130)
    plt.close(fig)
    guardar_salida()
