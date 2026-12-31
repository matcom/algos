"""Ejercicio 9 (tema 2, clase 3): la lista más larga con n claves en n cubetas al azar.

Cada clave va a una cubeta uniforme e independiente. Se mide la lista más larga para
n = 10^3, ..., 10^6 (y 10^7), 20 repeticiones cada una, y se compara con
ln n / ln ln n, con la cota demostrada 3 ln n / ln ln n, y con dos predicciones del
modelo de Poisson (cargas independientes Poisson(1)): la esperanza del máximo y el k*
con n Pr[Poisson(1) >= k*] = 1 aproximadamente (k*! = n/e), que se puede evaluar para
n astronómicos.
"""
import builtins
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

_SALIDA = []


def print(*a, **k):                      # imprime y guarda en salida.txt
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: azul = medido, naranja = predicción de Poisson, rojo = ln n / ln ln n,
# gris = cota demostrada, verde = Poisson(1) en el histograma.
AZUL, NARANJA, ROJO, GRIS, VERDE = "#2f6fdd", "#e08a1e", "#d64545", "#7b8794", "#2e9e5b"

EXPONENTES = [3, 4, 5, 6, 7]
REPETICIONES = 20


def f(n):
    return math.log(n) / math.log(math.log(n))


def cota(n):
    return math.ceil(3 * math.log(n) / math.log(math.log(n)))


def esperanza_max_poisson(n):
    """E[max] si las n cargas fueran Poisson(1) independientes: sum_j (1 - F(j)^n)."""
    p, F, tot, j = math.exp(-1), 0.0, 0.0, 0
    while True:
        F += p
        tot += 1 - min(1.0, F) ** n
        if 1 - F < 1e-17:
            return tot
        j += 1
        p /= j


def k_estrella(ln_n):
    """La solución real de ln Gamma(k + 1) = ln n - 1, es decir, k! = n/e."""
    lo, hi = 1.0, 1e9
    for _ in range(200):
        mid = (lo + hi) / 2
        if math.lgamma(mid + 1) < ln_n - 1:
            lo = mid
        else:
            hi = mid
    return lo


def medir():
    rng = np.random.default_rng(0)
    datos = {}
    print(f"{'n':>9} {'máximos (20 corridas, ordenados)':<62} {'media':>6} "
          f"{'ln n/ln ln n':>12} {'razón':>6} {'Poisson':>7} {'cota':>5}")
    for e in EXPONENTES:
        n = 10 ** e
        maximos = []
        for _ in range(REPETICIONES):
            cargas = np.bincount(rng.integers(0, n, n), minlength=n)
            assert cargas.sum() == n
            maximos.append(int(cargas.max()))
            if e == 6 and "hist" not in datos:
                datos["hist"] = np.bincount(cargas)
        media = sum(maximos) / REPETICIONES
        datos[n] = maximos
        print(f"{n:>9} {str(sorted(maximos)):<62} {media:>6.2f} {f(n):>12.3f} "
              f"{media / f(n):>6.3f} {esperanza_max_poisson(n):>7.2f} {cota(n):>5}")
    return datos


def comprobar_cota():
    """La desigualdad del Teorema: k ln(k/e) >= 2 ln n para k = 3 ln n / ln ln n."""
    for e10 in range(2, 400):
        ln_n = e10 * math.log(10) / 2              # n = 10^(e10/2), de 10 a 10^200
        ll = math.log(ln_n)
        k = 3 * ln_n / ll
        assert k * math.log(k / math.e) >= 2 * ln_n - 1e-9
    g = [(math.log(l) + 1 - math.log(3)) / l for l in np.linspace(0.05, 50, 100000)]
    print(f"\nmáximo de (ln l + 1 - ln 3)/l para l en (0, 50]: {max(g):.6f} (1/3 = {1 / 3:.6f})")
    print("k ln(k/e) >= 2 ln n con k = 3 ln n / ln ln n, n = 10^1 .. 10^200: sí")
    rng = np.random.default_rng(1)
    for n in [16, 100, 1000]:
        k = cota(n)
        R = 20000
        malas = sum(np.bincount(rng.integers(0, n, n)).max() >= k for _ in range(R))
        print(f"  n = {n:>4}: k = {k}, Pr[máximo >= k] medida {malas / R:.5f} "
              f"<= cota n/k! = {n / math.factorial(k):.5f} <= 1/n = {1 / n:.5f}")


def asintotico():
    print("\nk* (con k*! = n/e) frente a ln n / ln ln n, para n enormes:")
    filas = []
    for e in [3, 4, 5, 6, 7, 10, 20, 50, 100, 1000, 10 ** 4, 10 ** 6]:
        ln_n = e * math.log(10)
        ks = k_estrella(ln_n)
        fn = ln_n / math.log(ln_n)
        filas.append((e, ks / fn))
        print(f"  n = 10^{e:<8} k* = {ks:12.2f}   ln n/ln ln n = {fn:12.2f}   razón {ks / fn:.3f}")
    return filas


# ----------------------------------------------------------------------------
# Figuras
# ----------------------------------------------------------------------------
def fig1(datos):
    hist = datos["hist"]
    n = 10 ** 6
    ks = np.arange(len(hist))
    pois = [n * math.exp(-1) / math.factorial(k) for k in ks]
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.bar(ks, hist, color=AZUL, alpha=0.8, label="cubetas con k claves (una corrida)")
    ax.plot(ks, pois, "o-", color=VERDE, ms=4, label="n · e⁻¹/k! (Poisson(1))")
    for k, c in zip(ks, hist):
        ax.text(k, c * 1.15, str(c), ha="center", fontsize=7)
    ax.set_yscale("log")
    ax.set_xticks(ks)
    ax.set_xlabel("claves en la cubeta (largo de la lista)")
    ax.set_ylabel("número de cubetas")
    ax.set_title(f"n = 10⁶ claves en 10⁶ cubetas: la lista más larga mide {len(hist) - 1}",
                 fontsize=10)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_cargas_n1e6.png"), dpi=130)
    plt.close(fig)


def fig2(datos):
    ns = [10 ** e for e in EXPONENTES]
    grid = np.logspace(2.5, 7.2, 200)
    fig, ax = plt.subplots(figsize=(8, 4.6))
    for n in ns:
        vals, cuentas = np.unique(datos[n], return_counts=True)
        ax.scatter([n] * len(vals), vals, s=25 * cuentas, color=AZUL, alpha=0.5)
    ax.plot(ns, [sum(datos[n]) / REPETICIONES for n in ns], "D-", color=AZUL,
            label="media medida (área = repeticiones)")
    ax.plot(grid, [esperanza_max_poisson(int(n)) for n in grid], color=NARANJA,
            label="E[máx] con cargas Poisson(1)")
    ax.plot(grid, [f(n) for n in grid], color=ROJO, label="ln n / ln ln n")
    ax.plot(grid, [cota(n) for n in grid], color=GRIS, ls="--",
            label="cota ⌈3 ln n / ln ln n⌉ (Pr ≥ 1 − 1/n)")
    ax.set_xscale("log")
    ax.set_xlabel("n")
    ax.set_ylabel("lista más larga")
    ax.set_title("La lista más larga, 20 corridas por tamaño", fontsize=11)
    ax.legend(fontsize=8, loc="upper left")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_lista_mas_larga.png"), dpi=130)
    plt.close(fig)


def fig3(datos, filas):
    ns = [10 ** e for e in EXPONENTES]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.2))
    a1.plot(EXPONENTES, [sum(datos[n]) / REPETICIONES / f(n) for n in ns], "D-",
            color=AZUL, label="medido / (ln n / ln ln n)")
    a1.plot(EXPONENTES, [esperanza_max_poisson(n) / f(n) for n in ns], "o--",
            color=NARANJA, label="Poisson / (ln n / ln ln n)")
    a1.set_xlabel("log₁₀ n")
    a1.set_ylabel("razón")
    a1.set_ylim(1, 2)
    a1.set_title("En los tamaños medidos la razón no se estabiliza", fontsize=10)
    a1.legend(fontsize=8)
    xs = list(range(len(filas)))          # una posición por tamaño (escala de la etiqueta)
    a2.plot(xs, [r for _, r in filas], "o-", color=NARANJA)
    a2.axhline(1, color=ROJO, ls=":", label="límite 1")
    a2.set_xticks(xs, [f"10^{e}" if e < 10 ** 4 else f"10^(10^{int(math.log10(e))})"
                       for e, _ in filas], rotation=45, fontsize=7)
    a2.set_xlabel("n")
    a2.set_ylabel("k* / (ln n / ln ln n)")
    a2.set_ylim(0.9, 1.9)
    a2.set_title("La predicción k*: sube hasta 1,74 y baja hacia 1 muy despacio",
                 fontsize=10)
    a2.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_razon.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    datos = medir()
    comprobar_cota()
    filas = asintotico()
    fig1(datos)
    fig2(datos)
    fig3(datos, filas)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
