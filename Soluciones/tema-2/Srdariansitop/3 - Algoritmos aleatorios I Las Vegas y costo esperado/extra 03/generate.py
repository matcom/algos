"""Ejercicio 3 (tema 2, clase 3): quickselect hace a lo sumo 4n comparaciones esperadas.

Calcula exacto f(m, k), la esperanza de comparaciones de quickselect (código de la §8)
sobre m elementos distintos buscando el de posición k, y T(m) = max_k f(m, k). Comprueba
la recurrencia, la suma S(m) = sum_r max(r, m-1-r) = floor(m(3m-2)/4) y la cota
T(m) <= 4m - 3. Calcula también la solución U(m) de la recurrencia con el máximo de los
dos lados, que muestra que con esa recurrencia no se puede bajar de 4n.
"""
import builtins
import math
import os
import random
from fractions import Fraction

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

# Paleta: azul = valor exacto de quickselect, naranja = recurrencia con el lado mayor,
# rojo = cota 4n, gris = cota 8n del capítulo, verde = lado por el que se sigue.
AZUL, NARANJA, ROJO, GRIS, VERDE = "#2f6fdd", "#e08a1e", "#d64545", "#7b8794", "#2e9e5b"


# ----------------------------------------------------------------------------
# El código de la §8
# ----------------------------------------------------------------------------
def quickselect(A, k, cuenta, rng):
    while True:
        x = rng.choice(A)
        cuenta[0] += len(A) - 1
        menores = [a for a in A if a < x]
        iguales = sum(1 for a in A if a == x)
        if k < len(menores):
            A = menores
        elif k < len(menores) + iguales:
            return x
        else:
            k -= len(menores) + iguales
            A = [a for a in A if a > x]


# ----------------------------------------------------------------------------
# Esperanza exacta
# ----------------------------------------------------------------------------
def tabla_exacta(N, exacto=False):
    """f[m][k] para 0 <= k < m <= N.

    f(m, k) = (m - 1) + (1/m) [ sum_{r>k} f(r, k) + sum_{r<k} f(m-1-r, k-1-r) ].
    La primera suma recorre la columna k; la segunda, la diagonal m - k constante.
    Se acumulan con sumas parciales, en O(N^2).
    """
    cero = Fraction(0) if exacto else 0.0
    f = [[cero] * max(m, 1) for m in range(N + 1)]
    col = [cero] * (N + 1)          # col[k] = sum_{r = k+1}^{m-1} f(r, k)
    diag = {}                       # diag[(d, k)] = sum de f(d + j, j) con j < k
    for m in range(1, N + 1):
        for k in range(m):
            d = m - k               # la diagonal de f(m-1-r, k-1-r) tiene m'-k' = d
            s2 = diag.get((d, k), cero)
            s1 = col[k]
            f[m][k] = (m - 1) + (s1 + s2) / m
        # actualizar las sumas para el siguiente m
        for k in range(m):
            col[k] += f[m][k]       # f(m, k) entra en la columna k para m' > m
            d = m - k
            diag[(d, k + 1)] = diag.get((d, k), cero) + f[m][k]
    return f


def S(m):
    return sum(max(r, m - 1 - r) for r in range(m))


def cota_recurrencia(N):
    """U(m) = m - 1 + (1/m) sum_r max(U(r), U(m-1-r)), U(0) = U(1) = 0."""
    U = [0.0] * (N + 1)
    for m in range(2, N + 1):
        U[m] = m - 1 + sum(max(U[r], U[m - 1 - r]) for r in range(m)) / m
    return U


def comprobar():
    # 1. La fórmula de S(m)
    for m in range(1, 5001):
        assert S(m) == m * (3 * m - 2) // 4
        q = m // 2
        assert S(m) == (q * (3 * q - 1) if m % 2 == 0 else q * (3 * q + 2))
        assert 4 * S(m) <= 3 * m * m - 2 * m
    print("S(m) = sum_r max(r, m-1-r) = floor(m(3m-2)/4) para m = 1..5000: sí")
    print("  S(2) =", S(2), " S(3) =", S(3), " S(4) =", S(4), " S(5) =", S(5),
          " S(10) =", S(10))

    # 2. Esperanza exacta con fracciones, contra enumeración de la definición
    fe = tabla_exacta(40, exacto=True)

    def directo(A, k):
        """Esperanza por la definición, recorriendo los pivotes (n pequeño)."""
        if len(A) == 1:
            return Fraction(0)
        tot = Fraction(0)
        for x in A:
            men = [a for a in A if a < x]
            if k < len(men):
                tot += directo(men, k)
            elif k > len(men):
                tot += directo([a for a in A if a > x], k - len(men) - 1)
        return len(A) - 1 + tot / len(A)

    for m in range(1, 9):
        for k in range(m):
            assert fe[m][k] == directo(list(range(m)), k)
    print("tabla exacta = esperanza por la definición, m <= 8: sí")
    for m in [1, 2, 3, 4, 5]:
        print(f"  f({m}, k) = {', '.join(str(v) for v in fe[m])}")

    # 3. La recurrencia con el lado mayor acota a la exacta, y T(m) <= 4m - 3
    T = [Fraction(0)] + [max(fe[m]) for m in range(1, 41)]
    for m in range(1, 41):
        rhs = m - 1 + sum(max(T[r], T[m - 1 - r]) for r in range(m)) / Fraction(m)
        assert T[m] <= rhs
        assert T[m] <= 4 * m - 3
    print("T(m) <= m-1 + (1/m) sum_r max(T(r), T(m-1-r)) y T(m) <= 4m-3, m <= 40: sí")
    print("  T(1..8) =", ", ".join(str(T[m]) for m in range(1, 9)))

    # 4. Tamaños grandes en flotante
    N = 1000
    f = tabla_exacta(N)
    Tf = [0.0] + [max(f[m]) for m in range(1, N + 1)]
    U = cota_recurrencia(N)
    ok = all(Tf[m] <= 4 * m - 3 + 1e-9 for m in range(1, N + 1))
    print(f"T(m) <= 4m - 3 para m = 1..{N}: {'sí' if ok else 'NO'}")
    ok = all(U[m] <= 4 * m - 3 + 1e-9 for m in range(1, N + 1))
    print(f"U(m) <= 4m - 3 para m = 1..{N}: {'sí' if ok else 'NO'}")
    for m in [10, 100, 1000]:
        kmx = max(range(m), key=lambda k: f[m][k])
        print(f"  m = {m:>4}: T(m)/m = {Tf[m] / m:.4f} (en k = {kmx}), "
              f"f(m, 0)/m = {f[m][0] / m:.4f}, U(m)/m = {U[m] / m:.4f}")
    print(f"  2 + 2 ln 2 = {2 + 2 * math.log(2):.4f}")

    # 5. Simulación del código de la §8 con m = 1000
    rng = random.Random(0)
    A = rng.sample(range(10 ** 6), N)
    print(f"simulación, n = {N}, 2000 corridas por k (comparaciones / n):")
    sims = {}
    for k in [0, 250, 499, 750, 999]:
        cs = []
        for _ in range(2000):
            c = [0]
            quickselect(A, k, c, rng)
            cs.append(c[0])
        media = sum(cs) / len(cs)
        ee = (sum((x - media) ** 2 for x in cs) / (len(cs) - 1)) ** 0.5 / len(cs) ** 0.5
        sims[k] = (media / N, ee / N)
        print(f"  k = {k:>3}: medido {media / N:.4f} ± {ee / N:.4f}, exacto {f[N][k] / N:.4f}")
    return f, Tf, U, sims


# ----------------------------------------------------------------------------
# Figuras
# ----------------------------------------------------------------------------
def fig1():
    """La recurrencia: se sigue por un lado, acotado por el mayor."""
    m = 12
    fig, ax = plt.subplots(figsize=(10, 3.8))
    ax.set_xlim(-1, m + 6.5)
    ax.set_ylim(-2.4, 2.2)
    ax.axis("off")
    r, k = 3, 7
    for i in range(m):
        col = AZUL if i == r else (VERDE if i > r else "#cfd6de")
        ax.add_patch(plt.Rectangle((i, 0), 0.9, 0.9, fc=col, ec="black"))
        ax.text(i + 0.45, 0.45, str(i), ha="center", va="center", fontsize=9,
                color="white" if col != "#cfd6de" else "black")
    ax.text(r + 0.45, 1.25, "pivote\nrango r", ha="center", fontsize=9, color=AZUL)
    ax.text(k + 0.45, -0.5, "▲ k", ha="center", fontsize=10)
    ax.annotate("", xy=(0, -1.0), xytext=(r, -1.0),
                arrowprops=dict(arrowstyle="<->", color="#555"))
    ax.text(r / 2, -1.4, "r menores", ha="center", fontsize=9)
    ax.annotate("", xy=(r + 1, -1.0), xytext=(m - 0.1, -1.0),
                arrowprops=dict(arrowstyle="<->", color=VERDE))
    ax.text((r + 1 + m) / 2, -1.4, "m − 1 − r mayores (aquí está k)", ha="center",
            fontsize=9, color=VERDE)
    ax.text(m + 0.5, 1.1, "costo de la vuelta: m − 1", fontsize=10)
    ax.text(m + 0.5, 0.4, "se sigue por un lado,\ncuyo costo es a lo sumo", fontsize=10)
    ax.text(m + 0.5, -0.5, "max(T(r), T(m−1−r))", fontsize=11, weight="bold",
            color=NARANJA)
    ax.text((m + 5) / 2, -2.1,
            "T(m) ≤ m − 1 + (1/m) · Σ_{r=0}^{m−1} max(T(r), T(m−1−r))",
            ha="center", fontsize=12)
    ax.set_title(f"Una vuelta de quickselect con m = {m}: r uniforme en 0..m−1", fontsize=12)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_recurrencia.png"), dpi=130)
    plt.close(fig)


def fig2(f):
    """f(n, k)/n contra k para varios n."""
    fig, ax = plt.subplots(figsize=(8, 4.4))
    for n, c in [(10, "#9ec5ff"), (100, "#5a95ee"), (1000, AZUL)]:
        ks = np.arange(n)
        ax.plot(ks / (n - 1), [f[n][k] / n for k in ks], color=c, lw=2,
                label=f"n = {n}")
    ax.axhline(4, color=ROJO, ls="--", label="cota 4 (este ejercicio)")
    ax.axhline(2 + 2 * math.log(2), color="black", ls=":", lw=1,
               label=f"2 + 2 ln 2 ≈ {2 + 2 * math.log(2):.3f}")
    ax.set_xlabel("k / (n − 1)")
    ax.set_ylabel("comparaciones esperadas / n")
    ax.set_ylim(0, 4.5)
    ax.set_title("Esperanza exacta de quickselect para cada k")
    ax.legend(fontsize=8, loc="lower center")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_esperanza_por_k.png"), dpi=130)
    plt.close(fig)


def fig3(Tf, U, sims):
    N = len(Tf) - 1
    ms = np.arange(1, N + 1)
    fig, ax = plt.subplots(figsize=(8, 4.4))
    ax.plot(ms, [8.0] * N, color=GRIS, ls="--", label="8 (cota de fases, §9)")
    ax.plot(ms, [(4 * m - 3) / m for m in ms], color=ROJO, label="(4m − 3)/m (demostrada)")
    ax.plot(ms, [U[m] / m for m in ms], color=NARANJA,
            label="U(m)/m (recurrencia con el lado mayor)")
    ax.plot(ms, [Tf[m] / m for m in ms], color=AZUL, lw=2, label="T(m)/m exacto")
    med, ee = sims[499]
    ax.errorbar([N], [med], yerr=[2 * ee], fmt="o", color="black", ms=4,
                label="simulación, mediana, n = 1000")
    ax.set_xscale("log")
    ax.set_ylim(0, 8.5)
    ax.set_xlabel("m")
    ax.set_ylabel("comparaciones / m")
    ax.set_title("T(m) ≤ 4m − 3; la recurrencia con el lado mayor se acerca a 4")
    ax.legend(fontsize=8, loc="center left", bbox_to_anchor=(0.01, 0.7))
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_cotas.png"), dpi=130)
    plt.close(fig)


def fig4():
    """Animación del paso inductivo: S(m) contra 3m²/4 − m/2."""
    ms = list(range(2, 17))
    fig, ax = plt.subplots(figsize=(7, 4))

    def dibujar(i):
        ax.clear()
        m = ms[i]
        vals = [max(r, m - 1 - r) for r in range(m)]
        ax.bar(range(m), vals, color=[VERDE if r >= (m - 1) / 2 else AZUL for r in range(m)])
        ax.plot([-0.5, m - 0.5], [3 * m / 4 - 0.5] * 2, color=ROJO, ls="--",
                label="promedio permitido (3m/4 − 1/2)")
        ax.set_xlim(-0.6, 16)
        ax.set_ylim(0, 17)
        ax.set_xlabel("rango r del pivote")
        ax.set_ylabel("max(r, m − 1 − r)")
        ax.set_title(f"m = {m}: S(m) = {S(m)},  (3m² − 2m)/4 = {(3 * m * m - 2 * m) / 4:g}")
        ax.legend(fontsize=8, loc="upper right")

    anim = FuncAnimation(fig, dibujar, frames=len(ms), interval=900)
    anim.save(os.path.join(OUT, "fig4_suma_del_lado_mayor.gif"), writer=PillowWriter(fps=1))
    plt.close(fig)


if __name__ == "__main__":
    f, Tf, U, sims = comprobar()
    fig1()
    fig2(f)
    fig3(Tf, U, sims)
    fig4()
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
