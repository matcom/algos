"""Ejercicio 3 (tema 2, clase 7): cuántas evaluaciones hacen la DP cúbica y Knuth.

- La DP cúbica hace exactamente n(n+1)(n+2)/6 en cualquier instancia.
- Knuth hace al menos n(n-1)/2 (de hecho al menos (n-1)(n+2)/2) y a lo sumo
  (3n^2 - 5n + 2)/2.
- Con frecuencias todas iguales hace exactamente n(n-1).
"""
import builtins
import itertools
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


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: rojo = DP cúbica, gris = cotas, azul = Knuth al azar, verde = frecuencias iguales,
# naranja = mínimo encontrado.
ROJO, GRIS, AZUL, VERDE, NARANJA = "#d64545", "#7b8794", "#2f6fdd", "#2e9e5b", "#e08a1e"


# --- código del capítulo -----------------------------------------------------------
def abb_optimo(f):
    n = len(f)
    pre = [0]
    for x in f:
        pre.append(pre[-1] + x)
    c = [[0] * (n + 1) for _ in range(n + 1)]
    K = [[0] * (n + 1) for _ in range(n + 1)]
    evaluaciones = 0
    for d in range(1, n + 1):
        for i in range(n - d + 1):
            j = i + d
            mejor = None
            for k in range(i + 1, j + 1):
                evaluaciones += 1
                v = c[i][k - 1] + c[k][j]
                if mejor is None or v <= mejor:
                    mejor, K[i][j] = v, k
            c[i][j] = mejor + pre[j] - pre[i]
    return c, K, evaluaciones


def abb_knuth(f):
    n = len(f)
    pre = [0]
    for x in f:
        pre.append(pre[-1] + x)
    c = [[0] * (n + 1) for _ in range(n + 1)]
    K = [[0] * (n + 1) for _ in range(n + 1)]
    evaluaciones = 0
    for i in range(n):
        c[i][i + 1], K[i][i + 1] = f[i], i + 1
    for d in range(2, n + 1):
        for i in range(n - d + 1):
            j = i + d
            mejor = None
            for k in range(K[i][j - 1], K[i + 1][j] + 1):
                evaluaciones += 1
                v = c[i][k - 1] + c[k][j]
                if mejor is None or v <= mejor:
                    mejor, K[i][j] = v, k
            c[i][j] = mejor + pre[j] - pre[i]
    return c, K, evaluaciones


cubica = lambda n: n * (n + 1) * (n + 2) // 6
cota_sup = lambda n: (3 * n * n - 5 * n + 2) // 2
cota_inf = lambda n: n * (n - 1) // 2
cota_inf2 = lambda n: (n - 1) * (n + 2) // 2


def fig1(ns, rnd, iguales):
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2))
    ax = axs[0]
    ax.plot(ns, [cubica(n) for n in ns], color=ROJO, label="DP cúbica  n(n+1)(n+2)/6")
    ax.plot(ns, [cota_sup(n) for n in ns], color=GRIS, ls="--", label="cota  (3n²−5n+2)/2")
    ax.plot(ns, rnd, "o", ms=3, color=AZUL, label="Knuth, frecuencias al azar")
    ax.plot(ns, iguales, color=VERDE, lw=2, label="Knuth, frecuencias iguales = n(n−1)")
    ax.plot(ns, [cota_inf(n) for n in ns], color=GRIS, ls=":", label="cota inferior  n(n−1)/2")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel("número de claves n"); ax.set_ylabel("evaluaciones")
    ax.legend(fontsize=8)
    ax.set_title("Evaluaciones contadas", fontsize=10)
    ax = axs[1]
    ax.plot(ns, [r / cota_sup(n) for r, n in zip(rnd, ns)], "o", ms=3, color=AZUL,
            label="al azar / cota")
    ax.plot(ns, [e / cota_sup(n) for e, n in zip(iguales, ns)], color=VERDE, lw=2,
            label="iguales / cota = 2n/(3n−2)")
    ax.plot(ns, [cota_inf(n) / cota_sup(n) for n in ns], color=GRIS, ls=":",
            label="n(n−1)/2 / cota = n/(3n−2)")
    ax.axhline(2 / 3, color=VERDE, lw=.8, ls="--")
    ax.axhline(1 / 3, color=GRIS, lw=.8, ls="--")
    ax.set_xscale("log")
    ax.set_ylim(0, 1.05)
    ax.set_xlabel("número de claves n"); ax.set_ylabel("fracción de la cota")
    ax.legend(fontsize=8, loc="lower right")
    ax.set_title("Comparado con la cota de la suma telescópica", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_evaluaciones.png"), dpi=130)
    plt.close(fig)


def fig2():
    """Tabla K para 8 claves iguales: la diagonal d es K(i, i+d) = i + g(d)."""
    n = 8
    _, K, _ = abb_knuth([1] * n)
    fig, ax = plt.subplots(figsize=(6.2, 5))
    ax.set_xlim(.5, n + .5); ax.set_ylim(n - .5, -.5)
    for i in range(n):
        for j in range(i + 1, n + 1):
            d = j - i
            ax.add_patch(plt.Rectangle((j - .5, i - .5), 1, 1, ec="#555", lw=.8,
                                       fc=plt.cm.Greens(.15 + .08 * d)))
            ax.text(j, i - .08, str(K[i][j]), ha="center", va="center", fontsize=11)
            if d >= 2:
                ax.text(j, i + .3, f"[{K[i][j - 1]},{K[i + 1][j]}]", ha="center",
                        va="center", fontsize=6.5, color="#333")
    ax.set_xticks(range(1, n + 1)); ax.set_xticklabels([f"j={j}" for j in range(1, n + 1)], fontsize=8)
    ax.set_yticks(range(n)); ax.set_yticklabels([f"i={i}" for i in range(n)], fontsize=8)
    ax.xaxis.tick_top(); ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_title("8 claves con la misma frecuencia: K(i, j) y su franja.\n"
                 "Cada diagonal sube de 1 en 1, así que cada franja tiene 2 raíces", fontsize=9.5)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_tabla_iguales.png"), dpi=130)
    plt.close(fig)


def fig3(minimos):
    ns = [m[0] for m in minimos]
    fig, ax = plt.subplots(figsize=(6.5, 3.8))
    ax.plot(ns, [cota_sup(n) for n in ns], "--", color=GRIS, label="cota superior")
    ax.plot(ns, [n * (n - 1) for n in ns], color=VERDE, label="frecuencias iguales n(n−1)")
    ax.plot(ns, [m[1] for m in minimos], "o-", color=NARANJA, label="mínimo encontrado")
    ax.plot(ns, [cota_inf2(n) for n in ns], ":", color=AZUL, label="(n−1)(n+2)/2")
    ax.plot(ns, [cota_inf(n) for n in ns], ":", color=GRIS, label="n(n−1)/2")
    ax.set_xlabel("n"); ax.set_ylabel("evaluaciones de Knuth")
    ax.legend(fontsize=8)
    ax.set_title("Búsqueda exhaustiva del mínimo (frecuencias pequeñas)", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_minimo_exhaustivo.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    # DP cúbica: exacto, en cualquier instancia.
    random.seed(1)
    for n in range(1, 61):
        f = [random.randint(0, 50) for _ in range(n)]
        assert abb_optimo(f)[2] == cubica(n) == sum(d * (n - d + 1) for d in range(1, n + 1))
    print("DP cúbica: evaluaciones = n(n+1)(n+2)/6 para n = 1..60 (frecuencias al azar)")

    # Knuth: entre las cotas, en instancias al azar con muchos empates.
    random.seed(3)
    casos = [[random.randint(0, 4) for _ in range(random.randint(1, 30))] for _ in range(3000)]
    lo = min(abb_knuth(f)[2] - cota_inf2(len(f)) for f in casos)
    hi = max(abb_knuth(f)[2] - cota_sup(len(f)) for f in casos)
    print("3000 instancias al azar: min(evaluaciones - (n-1)(n+2)/2) =", lo,
          "  max(evaluaciones - cota superior) =", hi)

    # Frecuencias iguales: exactamente n(n-1), para varias constantes.
    for valor in (0, 1, 7):
        ok = all(abb_knuth([valor] * n)[2] == n * (n - 1) for n in range(1, 201))
        print(f"frecuencias todas iguales a {valor}: evaluaciones = n(n-1) para n = 1..200: {ok}")
    for n in (10, 20, 40, 80, 160):
        e = abb_knuth([1] * n)[2]
        print(f"  n={n:3d}: iguales {e:6d}  cota {cota_sup(n):6d}  razón {e / cota_sup(n):.3f}"
              f"  n(n-1)/2 {cota_inf(n):5d}  cúbica {cubica(n):7d}")

    # Mínimo por búsqueda exhaustiva.
    minimos = []
    for n in range(2, 9):
        vals = range(0, 6) if n <= 6 else range(0, 4)
        e, f = min((abb_knuth(list(g))[2], g) for g in itertools.product(vals, repeat=n))
        minimos.append((n, e, f))
        print(f"n={n}: mínimo {e} con f={f}   (n-1)(n+2)/2 = {cota_inf2(n)}   n(n-1)/2 = {cota_inf(n)}")

    # Datos de la figura 1: el experimento de la §4.
    ns = [2, 3, 4, 6, 8, 10, 14, 20, 28, 40, 56, 80, 113, 160]
    random.seed(4)
    rnd = [abb_knuth([random.randint(1, 100) for _ in range(n)])[2] for n in ns]
    iguales = [abb_knuth([1] * n)[2] for n in ns]
    fig1(ns, rnd, iguales); fig2(); fig3(minimos)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
