"""Ejercicio 6 (tema 3, clase 6): búsqueda local para MAX-CUT.

- busqueda_local(n, aristas, lado): mientras un vértice tenga más vecinos de su lado que del otro, lo cambia.
  Cuenta los cambios y registra el corte después de cada uno (sube al menos 1 por cambio).
- En grafos al azar contra el óptimo por fuerza bruta: cambios <= m, corte final >= m/2, corte >= OPT/2.
- Entrada ajustada: el ciclo C4 con la partición {0,1} | {2,3} ya es un óptimo local con corte 2 = m/2 = OPT/2.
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
# Paleta: azul y naranja = los dos lados, rojo = aristas que cruzan, gris = aristas internas, verde = cota m/2.
AZUL, NARANJA, ROJO, GRIS, VERDE = "#2f6fdd", "#e08a1e", "#d64545", "#9aa5b1", "#2e9e5b"


def corte(aristas, lado):
    return sum(lado[u] != lado[v] for u, v in aristas)


def busqueda_local(n, aristas, lado):
    lado = list(lado)
    vec = [[] for _ in range(n)]
    for u, v in aristas:
        vec[u].append(v)
        vec[v].append(u)
    historia = [corte(aristas, lado)]
    cambio = True
    while cambio:
        cambio = False
        for v in range(n):
            igual = sum(lado[w] == lado[v] for w in vec[v])
            if igual > len(vec[v]) - igual:
                lado[v] ^= 1
                historia.append(corte(aristas, lado))
                assert historia[-1] - historia[-2] == 2 * igual - len(vec[v]) >= 1
                cambio = True
    return lado, historia


def corte_optimo(n, aristas):
    return max(corte(aristas, (0,) + bits) for bits in itertools.product([0, 1], repeat=n - 1))


def grafo(rng, n, p):
    return [(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < p]


def experimento():
    rng = random.Random(21)
    peor_razon, max_cambios_frac, n_inst = Fraction(1), Fraction(0), 0
    for _ in range(2000):
        n = rng.randint(3, 12)
        A = grafo(rng, n, rng.uniform(0.2, 0.9))
        m = len(A)
        if m == 0:
            continue
        ini = [0] * n                                   # el peor inicio: todos del mismo lado
        if rng.random() < 0.5:
            ini = [rng.randint(0, 1) for _ in range(n)]
        lado, hist = busqueda_local(n, A, ini)
        cambios = len(hist) - 1
        c = hist[-1]
        opt = corte_optimo(n, A)
        assert cambios <= m and 2 * c >= m and 2 * c >= opt and opt <= m
        peor_razon = min(peor_razon, Fraction(c, opt))
        max_cambios_frac = max(max_cambios_frac, Fraction(cambios, m))
        n_inst += 1
    print("%d grafos al azar (n de 3 a 12): cambios <= m, corte >= m/2 y corte >= OPT/2 en todos" % n_inst)
    print("  peor corte/OPT medido: %s (%.3f); mayor cambios/m: %s (%.3f)" % (
        peor_razon, float(peor_razon), max_cambios_frac, float(max_cambios_frac)))


def ajustada():
    A = [(0, 1), (1, 2), (2, 3), (3, 0)]
    lado, hist = busqueda_local(4, A, [0, 0, 1, 1])
    print("C4 con partición {0,1} | {2,3}: cambios %d, corte %d, m/2 = %d, OPT = %d, razón %s" % (
        len(hist) - 1, hist[-1], len(A) // 2, corte_optimo(4, A), Fraction(hist[-1], corte_optimo(4, A))))
    for k in range(2, 6):
        n = 4 * k
        # k copias disjuntas de C4, cada una en el óptimo local malo
        B = [(4 * i + a, 4 * i + b) for i in range(k) for a, b in A]
        lado, hist = busqueda_local(n, B, [0, 0, 1, 1] * k)
        print("  %d copias de C4: corte %d, OPT %d, razón %s" % (k, hist[-1], corte_optimo(n, B), Fraction(hist[-1], corte_optimo(n, B))))


def fig1():
    rng = random.Random(3)
    n = 14
    A = grafo(rng, n, 0.45)
    m = len(A)
    _, hist = busqueda_local(n, A, [0] * n)
    opt = corte_optimo(n, A)
    print("Figura 1: n = %d, m = %d, cambios %d, corte inicial %d -> final %d, m/2 = %s, OPT = %d" % (
        n, m, len(hist) - 1, hist[0], hist[-1], Fraction(m, 2), opt))
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    ax.step(range(len(hist)), hist, where="post", color=ROJO, marker="o", ms=4, label="aristas que cruzan")
    ax.axhline(m, color=GRIS, ls=":", label="m = %d (cota del óptimo)" % m)
    ax.axhline(opt, color=AZUL, ls="-.", label="OPT = %d" % opt)
    ax.axhline(m / 2, color=VERDE, ls="--", label="m/2 = %g" % (m / 2))
    ax.set_xlabel("cambios hechos")
    ax.set_ylabel("corte")
    ax.set_title("Cada cambio sube el corte al menos 1; empieza en 0, así que hay a lo sumo m cambios", fontsize=9.5)
    ax.legend(fontsize=8.5, loc="lower right")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_corte_por_cambio.png"), dpi=130)
    plt.close(fig)


def fig2():
    A = [(0, 1), (1, 2), (2, 3), (3, 0)]
    pos = {0: (0, 1), 1: (0, 0), 2: (1, 0), 3: (1, 1)}
    fig, axs = plt.subplots(1, 2, figsize=(8, 3.6))
    for ax, lado, tit in [(axs[0], [0, 0, 1, 1], "óptimo local: corte 2 = m/2"),
                          (axs[1], [0, 1, 0, 1], "óptimo: corte 4 = m")]:
        for u, v in A:
            cr = lado[u] != lado[v]
            ax.plot(*zip(pos[u], pos[v]), color=ROJO if cr else GRIS, lw=3 if cr else 1.5, zorder=1)
        for v, p in pos.items():
            ax.scatter(*p, s=700, color=AZUL if lado[v] == 0 else NARANJA, zorder=2)
            ax.text(*p, str(v), ha="center", va="center", color="white", weight="bold", zorder=3)
        ax.set_xlim(-0.4, 1.4)
        ax.set_ylim(-0.4, 1.4)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(tit, fontsize=10)
    fig.suptitle("C4: cada vértice tiene un vecino de cada lado, así que nadie cambia", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_c4_ajustado.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    experimento()
    ajustada()
    fig1()
    fig2()
    guardar_salida()
