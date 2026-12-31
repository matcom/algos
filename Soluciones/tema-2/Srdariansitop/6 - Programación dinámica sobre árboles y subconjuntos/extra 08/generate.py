"""Ejercicio 8 (tema 2, clase 6): estados y transiciones exactos de Held-Karp, y memoria
guardando solo dos capas.

Comprueba con el contador del `held_karp` del capítulo que hay (n-1) 2^(n-2) estados y
(n-1)(n-2) 2^(n-3) transiciones, y calcula el máximo de dos capas consecutivas,
comparándolo con 2^n sqrt(n).
"""
import builtins
import math
import os
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

_SALIDA = []


def print(*a, **k):                      # imprime y guarda en salida.txt
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: azul = medido, naranja = fórmula, gris = cotas, verde = dos capas,
# morado = tabla completa.
AZUL, NARANJA, GRIS, VERDE, MORADO = "#2f6fdd", "#e08a1e", "#7b8794", "#2e9e5b", "#8e44ad"


# --- código del capítulo -----------------------------------------------------------
def held_karp(d):
    n, INF = len(d), math.inf
    todas = (1 << (n - 1)) - 1
    g = [[INF] * n for _ in range(todas + 1)]
    estados = transiciones = 0
    for j in range(1, n):
        g[1 << (j - 1)][j] = d[0][j]
    for S in range(1, todas + 1):
        for j in range(1, n):
            bit = 1 << (j - 1)
            if not S & bit:
                continue
            estados += 1
            resto = S ^ bit
            if resto == 0:
                continue
            mejor = INF
            for i in range(1, n):
                if resto >> (i - 1) & 1:
                    transiciones += 1
                    mejor = min(mejor, g[resto][i] + d[i][j])
            g[S][j] = mejor
    costo = min(g[todas][j] + d[j][0] for j in range(1, n))
    return costo, estados, transiciones


def distancias(n, rng):
    return [[0 if i == j else rng.randint(1, 50) for j in range(n)] for i in range(n)]


# --- fórmulas -------------------------------------------------------------------------
def estados_formula(n):
    return (n - 1) * 2 ** (n - 2)


def transiciones_formula(n):
    return (n - 1) * (n - 2) * 2 ** (n - 3) if n >= 3 else 0


def capa(n, k):
    """Números en la capa de los conjuntos de tamaño k: C(n-1, k) conjuntos por k finales."""
    return math.comb(n - 1, k) * k


def dos_capas(n):
    return max(capa(n, k - 1) + capa(n, k) for k in range(1, n))


def comprobar():
    rng = random.Random(8)
    filas = []
    for n in range(2, 14):
        _, e, t = held_karp(distancias(n, rng))
        assert e == estados_formula(n) and t == transiciones_formula(n)
        assert t == sum(math.comb(n - 1, k) * k * (k - 1) for k in range(1, n))
        assert e == sum(capa(n, k) for k in range(1, n))
        filas.append((n, e, t, t / (2 ** (n - 1) * (n - 1) ** 2)))
    return filas


# --- figuras -------------------------------------------------------------------------
def fig1(filas):
    fig, ax = plt.subplots(figsize=(7.5, 3.6))
    ns = [n for n, *_ in filas]
    ax.plot(ns, [r for *_, r in filas], "o", color=AZUL, label="medido (contador del capítulo)")
    xs = [x / 10 for x in range(25, 201)]
    ax.plot(xs, [(x - 2) / (4 * (x - 1)) for x in xs], color=NARANJA,
            label="(n − 2) / (4 (n − 1))")
    ax.axhline(.25, color=GRIS, ls="--")
    ax.text(19.5, .255, "1/4", color=GRIS, ha="right")
    ax.set_xlabel("n")
    ax.set_ylabel("transiciones / cota")
    ax.set_ylim(0, .3)
    ax.legend(fontsize=8, loc="lower right")
    ax.set_title("Transiciones exactas divididas por la cota 2^(n−1) (n−1)²", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_razon.png"), dpi=130)
    plt.close(fig)


def fig2(n=20):
    ks = list(range(1, n))
    vals = [capa(n, k) for k in ks]
    kmax = max(range(1, n), key=lambda k: capa(n, k - 1) + capa(n, k))
    fig, ax = plt.subplots(figsize=(7.5, 3.6))
    ax.bar(ks, vals, color=[VERDE if k in (kmax - 1, kmax) else GRIS for k in ks])
    ax.set_xlabel("tamaño k del conjunto")
    ax.set_ylabel("números en la capa")
    fmt = lambda x: f"{x:,}".replace(",", ".")
    ax.set_title(f"n = {n}: la tabla tiene {fmt(sum(vals))} números; las dos capas más "
                 f"pesadas ({kmax-1} y {kmax}), {fmt(dos_capas(n))}", fontsize=10)
    ax.set_xticks(ks)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_capas.png"), dpi=130)
    plt.close(fig)


def fig3():
    ns = list(range(4, 31))
    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    ax.plot(ns, [dos_capas(n) / (2 ** n * math.sqrt(n)) for n in ns], "o-", color=VERDE,
            label="dos capas / (2ⁿ √n)")
    ax.plot(ns, [estados_formula(n) / (2 ** n * n) for n in ns], "s-", color=MORADO,
            label="tabla completa / (2ⁿ n)")
    ax.axhline(1 / math.sqrt(2 * math.pi), color=GRIS, ls="--")
    ax.text(30, 1 / math.sqrt(2 * math.pi) + .01, "1/√(2π) ≈ 0,399", ha="right", color=GRIS,
            fontsize=8)
    ax.axhline(.25, color=GRIS, ls=":")
    ax.text(30, .26, "1/4", ha="right", color=GRIS, fontsize=8)
    ax.set_ylim(0, .55)
    ax.set_xlabel("n")
    ax.legend(fontsize=8, loc="lower right")
    ax.set_title("Las dos razones se estabilizan: Θ(2ⁿ √n) contra Θ(2ⁿ n)", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_memoria.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    filas = comprobar()
    for n, e, t, r in filas:
        print(f"n = {n:2d}: estados {e:6d}  transiciones {t:7d}  transiciones/cota {r:.4f}"
              f"  (n-2)/(4(n-1)) = {(n-2)/(4*(n-1)):.4f}")
    print("las fórmulas coinciden con el contador del capítulo para n = 2..13")
    for n in (10, 20, 30, 40):
        k = max(range(1, n), key=lambda k: capa(n, k - 1) + capa(n, k))
        print(f"n = {n}: tabla {estados_formula(n)} números, dos capas (k = {k-1}, {k}) "
              f"{dos_capas(n)}, razón {dos_capas(n)/estados_formula(n):.3f}; "
              f"dos capas / (2^n sqrt n) = {dos_capas(n)/(2**n*math.sqrt(n)):.4f}")
    print("1/sqrt(2 pi) =", round(1 / math.sqrt(2 * math.pi), 4))
    fig1(filas); fig2(); fig3()
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
