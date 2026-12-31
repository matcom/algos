"""Ejercicio 8 (tema 2, clase 3): cuántas peticiones hasta que las n réplicas reciben una.

X = X_0 + X_1 + ... + X_{n-1}, donde X_i es el número de peticiones para pasar de i
réplicas vistas a i + 1, geométrica con éxito (n - i)/n. Entonces E[X] = n H_n.
Se comprueba con una fórmula independiente (inclusión-exclusión, con fracciones
exactas), se calcula la varianza y se compara con una simulación para n = 50.
"""
import builtins
import math
import os
import random
from fractions import Fraction
from math import comb

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation, PillowWriter

_SALIDA = []


def print(*a, **k):                      # imprime y guarda en salida.txt
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: azul = petición que llega a una réplica nueva, gris = a una ya vista,
# naranja = fórmula exacta n H_n, rojo = aproximación n ln n, verde = simulación.
AZUL, GRIS, NARANJA, ROJO, VERDE = "#2f6fdd", "#9aa5b1", "#e08a1e", "#d64545", "#2e9e5b"


def H(n):
    return sum(Fraction(1, k) for k in range(1, n + 1))


def esperanza_fases(n):
    """Suma de las esperanzas de las geométricas: sum_i n / (n - i) = n H_n."""
    return sum(Fraction(n, n - i) for i in range(n))


def esperanza_inclusion_exclusion(n):
    """E[X] = sum_{t >= 0} Pr[X > t], con Pr[X > t] = sum_j (-1)^(j+1) C(n,j) (1 - j/n)^t.

    Sumando la serie geométrica en t: E[X] = sum_{j=1}^n (-1)^(j+1) C(n, j) n / j.
    No usa la descomposición en fases.
    """
    return sum((-1) ** (j + 1) * comb(n, j) * Fraction(n, j) for j in range(1, n + 1))


def varianza(n):
    """Las X_i son independientes: Var = sum (1 - p_i)/p_i^2 = n^2 sum 1/k^2 - n H_n."""
    return sum((1 - Fraction(n - i, n)) / Fraction(n - i, n) ** 2 for i in range(n))


def simular(n, rng):
    """Devuelve el número de peticiones y la lista de fases (largo de cada X_i)."""
    vistas = set()
    peticiones = 0
    fases = []
    desde = 0
    while len(vistas) < n:
        peticiones += 1
        r = rng.randrange(n)
        if r not in vistas:
            vistas.add(r)
            fases.append(peticiones - desde)
            desde = peticiones
    return peticiones, fases


def comprobar():
    print("E[X] exacta para n pequeños (por fases y por inclusión-exclusión):")
    for n in range(1, 61):
        assert esperanza_fases(n) == n * H(n) == esperanza_inclusion_exclusion(n)
        assert varianza(n) == n * n * sum(Fraction(1, k * k) for k in range(1, n + 1)) - n * H(n)
    for n in [1, 2, 3, 4, 5, 10]:
        print(f"  n = {n:>2}: n H_n = {n * H(n)} = {float(n * H(n)):.4f}")
    print("  las dos fórmulas coinciden para n = 1..60: sí")

    n = 50
    E = n * H(n)
    V = varianza(n)
    print(f"\nn = {n}: H_n = {float(H(n)):.6f}, E[X] = n H_n = {float(E):.4f}, "
          f"n ln n = {n * math.log(n):.2f}, n ln n + 0,5772 n + 1/2 = "
          f"{n * math.log(n) + 0.5772156649 * n + 0.5:.4f}")
    print(f"  Var[X] = {float(V):.2f}, desviación estándar {math.sqrt(V):.2f} "
          f"(cota n·pi/sqrt(6) = {n * math.pi / math.sqrt(6):.2f})")
    print(f"  esperanza de las fases: X_0 = 1, X_{n // 2} = {n / (n - n // 2):.0f}, "
          f"X_{n - 1} = {n}; las últimas 10 suman {float(sum(Fraction(n, n - i) for i in range(n - 10, n))):.2f}")

    rng = random.Random(0)
    R = 100_000
    corridas = []
    suma_fases = np.zeros(n)
    for _ in range(R):
        x, fases = simular(n, rng)
        corridas.append(x)
        suma_fases += fases
    media = sum(corridas) / R
    s = (sum((c - media) ** 2 for c in corridas) / (R - 1)) ** 0.5
    ee = s / math.sqrt(R)
    print(f"\nsimulación, {R} corridas con n = {n}: media {media:.3f} ± {ee:.3f} "
          f"(error estándar), desviación {s:.2f}, mínimo {min(corridas)}, máximo {max(corridas)}")
    print(f"  diferencia con n H_n: {media - float(E):+.3f} = {(media - float(E)) / ee:+.2f} "
          f"errores estándar")
    fr = sum(c > 2 * float(E) for c in corridas) / R
    print(f"  fracción de corridas con más de 2 n H_n peticiones: {fr:.4f}")
    medias_fase = suma_fases / R
    print(f"  media medida de X_0, X_25, X_49: {medias_fase[0]:.3f}, {medias_fase[25]:.3f}, "
          f"{medias_fase[49]:.3f} (exactas 1, 2, 50)")
    return corridas, medias_fase


# ----------------------------------------------------------------------------
# Figuras
# ----------------------------------------------------------------------------
def fig1():
    """Una corrida con n = 10: las réplicas vistas contra las peticiones."""
    n = 10
    rng = random.Random(3)
    vistas, seq = set(), []
    while len(vistas) < n:
        r = rng.randrange(n)
        seq.append((r, r not in vistas))
        vistas.add(r)
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(10, 5.6), sharex=True,
                                 gridspec_kw=dict(height_ratios=[1.4, 1]))
    cuenta, xs, ys = 0, [0], [0]
    for t, (r, nueva) in enumerate(seq, start=1):
        cuenta += nueva
        xs.append(t)
        ys.append(cuenta)
        a2.scatter([t], [r], color=AZUL if nueva else GRIS, s=30, zorder=3)
    a1.step(xs, ys, where="post", color=AZUL)
    inicio = 0
    for i in range(n):
        fin = next(t for t in range(1, len(xs)) if ys[t] == i + 1)
        a1.axvspan(inicio + 0.5, fin + 0.5, color=AZUL if i % 2 == 0 else "#cfe0fb", alpha=0.25)
        a1.text((inicio + fin) / 2 + 0.5, i + 0.35, f"X_{i}={fin - inicio}", ha="center",
                fontsize=7)
        inicio = fin
    a1.set_ylabel("réplicas vistas")
    a1.set_title(f"Una corrida con n = {n}: {len(seq)} peticiones "
                 f"(E[X] = n Hₙ = {float(n * H(n)):.2f})", fontsize=11)
    a2.set_ylabel("réplica elegida")
    a2.set_xlabel("petición")
    a2.set_yticks(range(n))
    a2.text(len(seq) * 0.98, n - 0.5, "azul: réplica nueva   gris: ya vista", ha="right",
            fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_una_corrida.png"), dpi=130)
    plt.close(fig)


def fig2(medias_fase):
    n = 50
    i = np.arange(n)
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    ax.bar(i, n / (n - i), color=NARANJA, alpha=0.8, label="E[X_i] = n/(n − i)")
    ax.plot(i, medias_fase, "o", color="black", ms=3, label="media medida (100 000 corridas)")
    ax.set_yscale("log")
    ax.set_xlabel("i (réplicas ya vistas)")
    ax.set_ylabel("peticiones de la fase i")
    ax.set_title("n = 50: la primera fase cuesta 1 petición; la última, 50 en promedio",
                 fontsize=10)
    ax.legend(fontsize=8, loc="upper left")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_esperanza_por_fase.png"), dpi=130)
    plt.close(fig)


def fig3(corridas):
    n = 50
    E = float(n * H(n))
    media = sum(corridas) / len(corridas)
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.hist(corridas, bins=range(min(corridas), max(corridas) + 2, 5), color=VERDE, alpha=0.7)
    ax.axvline(E, color=NARANJA, lw=2.5, label=f"n Hₙ = {E:.2f}")
    ax.axvline(media, color="black", lw=1, ls="--", label=f"media simulada = {media:.2f}")
    ax.axvline(n * math.log(n), color=ROJO, lw=1.5, ls=":", label=f"n ln n = {n * math.log(n):.1f}")
    ax.set_xlabel("peticiones hasta ver las 50 réplicas")
    ax.set_ylabel("corridas")
    ax.set_title("100 000 simulaciones con n = 50")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_simulacion_n50.png"), dpi=130)
    plt.close(fig)


def fig4():
    rng = random.Random(1)
    ns = [2, 5, 10, 20, 50, 100, 200, 500]
    sims = [sum(simular(n, rng)[0] for _ in range(2000)) / 2000 for n in ns]
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    grid = np.arange(1, 501)
    ax.plot(grid, [float(n * H(n)) / n for n in grid], color=NARANJA, lw=2, label="Hₙ (exacta)")
    ax.plot(grid, [math.log(n) for n in grid], color=ROJO, ls=":", label="ln n")
    ax.plot(ns, [s / n for s, n in zip(sims, ns)], "o", color=VERDE,
            label="simulación (2000 corridas)")
    ax.set_xscale("log")
    ax.set_xlabel("n")
    ax.set_ylabel("E[X] / n")
    ax.set_title("Peticiones por réplica: crece como ln n")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig4_por_replica.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    corridas, medias_fase = comprobar()
    fig1()
    fig2(medias_fase)
    fig3(corridas)
    fig4()
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
