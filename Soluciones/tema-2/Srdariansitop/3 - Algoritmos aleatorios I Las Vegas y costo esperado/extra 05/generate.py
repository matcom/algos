"""Ejercicio 5 (tema 2, clase 3): la familia sin el término b, h_a(x) = (ax mod p) mod m.

Para p en {5, 7, 11, 13} y m de 2 a p-1 enumera, para cada par de claves de
{0, ..., p-1}, la probabilidad de colisión sobre a en {1, ..., p-1}. Decide si la
familia es universal, da el par que lo rompe y la mayor razón Pr / (1/m). Comprueba
los lemas de la solución: los pares con el 0, la dependencia solo de la razón y/x, la
universalidad para m = p-1 y m = (p-1)/2, y el par (x, p-x) con m = p-2.
"""
import builtins
import os
from fractions import Fraction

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

# Paleta: rojo = pasa de 1/m (rompe la universalidad), azul = no pasa, verde =
# universal, gris = referencias.
ROJO, AZUL, VERDE, GRIS = "#d64545", "#2f6fdd", "#2e9e5b", "#7b8794"
PRIMOS = [5, 7, 11, 13]


def h(a, x, p, m):
    return ((a * x) % p) % m


def prob(x, y, p, m):
    return Fraction(sum(h(a, x, p, m) == h(a, y, p, m) for a in range(1, p)), p - 1)


def matriz(p, m):
    return {(x, y): prob(x, y, p, m) for x in range(p) for y in range(x + 1, p)}


def comprobar():
    resultados = {}
    print("p   m   universal   peor par   Pr        Pr/(1/m)")
    for p in PRIMOS:
        for m in range(2, p):
            M = matriz(p, m)
            peor = max(M, key=lambda par: (M[par] * m, -par[0], -par[1]))
            razon = M[peor] * m
            univ = razon <= 1
            resultados[(p, m)] = (univ, peor, M[peor], razon, M)
            print(f"{p:>2}  {m:>2}   {'sí' if univ else 'no':<9}  {str(peor):<9}  "
                  f"{str(M[peor]):<8}  {float(razon):.4f}")
    univ = [(p, m) for (p, m), r in resultados.items() if r[0]]
    print(f"\ncombinaciones (p, m): {len(resultados)}, universales: {len(univ)}: {univ}")
    assert all(m in (p - 1, (p - 1) // 2) for p, m in univ)
    assert all((p, m) in univ for p in PRIMOS for m in (p - 1, (p - 1) // 2))
    print("  las universales son exactamente m = p-1 y m = (p-1)/2: sí")
    mejor = max(resultados, key=lambda k: resultados[k][3])
    u, par, pr, raz, _ = resultados[mejor]
    print(f"mayor razón: {raz} = {float(raz):.4f} con p = {mejor[0]}, m = {mejor[1]}, "
          f"par {par}, Pr = {pr} contra 1/m = 1/{mejor[1]}")

    # Lema 1: los pares con el 0
    for p in PRIMOS:
        for m in range(2, p):
            for y in range(1, p):
                assert prob(0, y, p, m) == Fraction((p - 1) // m, p - 1)
    print("\nLema 1: Pr[h(0) = h(y)] = floor((p-1)/m)/(p-1) <= 1/m: sí")

    # Lema 2: depende solo de c = y / x mod p
    for p in PRIMOS:
        for m in range(2, p):
            por_c = {}
            for x in range(1, p):
                for y in range(1, p):
                    if x != y:
                        c = y * pow(x, p - 2, p) % p
                        por_c.setdefault(c, set()).add(prob(x, y, p, m))
            assert all(len(v) == 1 for v in por_c.values())
    print("Lema 2: para x, y != 0 la probabilidad depende solo de c = y x^(-1) mod p: sí")

    # El par (x, p - x) con m = p - 2
    print("\nEl par (1, p-1) con m = p-2:")
    for p in PRIMOS:
        m = p - 2
        a_choca = [a for a in range(1, p) if h(a, 1, p, m) == h(a, p - 1, p, m)]
        pr = prob(1, p - 1, p, m)
        assert pr == Fraction(2, p - 1) and a_choca == [1, p - 1]
        print(f"  p = {p:>2}, m = {m:>2}: chocan a = {a_choca}, Pr = {pr}, "
              f"razón {float(pr * m):.4f} = 2(p-2)/(p-1)")
        for x in range(1, p):
            assert prob(x, p - x, p, m) == Fraction(2, p - 1)
    print("  y lo mismo para todo par (x, p-x): sí")

    # El ejemplo más pequeño, a mano
    p, m = 5, 3
    print(f"\nEjemplo p = {p}, m = {m}, par (1, 4):")
    for a in range(1, p):
        print(f"  a = {a}: a·1 mod 5 = {a % p}, a·4 mod 5 = {4 * a % p}; "
              f"h = {h(a, 1, p, m)}, {h(a, 4, p, m)}"
              f"{'  choca' if h(a, 1, p, m) == h(a, 4, p, m) else ''}")
    print(f"  Pr = {prob(1, 4, p, m)} > 1/m = 1/3")
    return resultados


# ----------------------------------------------------------------------------
# Figuras
# ----------------------------------------------------------------------------
def fig1(res):
    """Matrices de Pr · m para p = 13 y tres valores de m."""
    p = 13
    ms = [6, 4, 11]
    fig, axs = plt.subplots(1, 3, figsize=(14, 4.9))
    cmap = plt.matplotlib.colors.LinearSegmentedColormap.from_list(
        "r", [(0, "#ffffff"), (0.5, "#9ec5ff"), (0.5, "#f7c6c6"), (1, ROJO)])
    for ax, m in zip(axs, ms):
        M = res[(p, m)][4]
        A = np.full((p, p), np.nan)
        for (x, y), v in M.items():
            A[x, y] = A[y, x] = float(v * m)
        im = ax.imshow(A - 1e-9, cmap=cmap, vmin=0, vmax=2)   # el 1 exacto, en azul
        for x in range(p):
            for y in range(p):
                if x != y and A[x, y] > 1:
                    ax.text(y, x, f"{A[x, y]:.2f}".rstrip("0").rstrip("."), ha="center",
                            va="center", fontsize=5.5)
        univ = res[(p, m)][0]
        ax.set_title(f"m = {m}: {'universal' if univ else 'no universal'}"
                     f" (máx. {float(res[(p, m)][3]):.3f})", fontsize=10,
                     color=VERDE if univ else ROJO)
        ax.set_xticks(range(p))
        ax.set_yticks(range(p))
        ax.tick_params(labelsize=7)
        ax.set_xlabel("y")
        ax.set_ylabel("x")
    fig.colorbar(im, ax=axs, fraction=0.02, label="Pr[h(x) = h(y)] · m  (rojo: > 1)")
    fig.suptitle(f"p = {p}: probabilidad de colisión de cada par, multiplicada por m",
                 fontsize=12)
    fig.savefig(os.path.join(OUT, "fig1_matrices_p13.png"), dpi=130, bbox_inches="tight")
    plt.close(fig)


def fig2(res):
    """Tabla p x m con la mayor razón Pr / (1/m)."""
    mmax = max(PRIMOS) - 1
    A = np.full((len(PRIMOS), mmax - 1), np.nan)
    for i, p in enumerate(PRIMOS):
        for m in range(2, p):
            A[i, m - 2] = float(res[(p, m)][3])
    fig, ax = plt.subplots(figsize=(10, 3.4))
    cmap = plt.matplotlib.colors.LinearSegmentedColormap.from_list(
        "r", [(0, "#d9f0e0"), (0.001, "#fbe3e3"), (1, ROJO)])
    ax.imshow(A - 1, cmap=cmap, vmin=0, vmax=1, aspect="auto")
    for i, p in enumerate(PRIMOS):
        for m in range(2, p):
            univ, par, pr, raz, _ = res[(p, m)]
            ax.text(m - 2, i, f"{float(raz):.2f}\n{par[0]},{par[1]}", ha="center",
                    va="center", fontsize=7, color=VERDE if univ else "black",
                    weight="bold" if univ else "normal")
    ax.set_xticks(range(mmax - 1), [str(m) for m in range(2, mmax + 1)])
    ax.set_yticks(range(len(PRIMOS)), [f"p = {p}" for p in PRIMOS])
    ax.set_xlabel("m")
    ax.set_title("Mayor Pr / (1/m) sobre todos los pares, y el par que la alcanza "
                 "(verde: universal)", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_tabla_de_razones.png"), dpi=130)
    plt.close(fig)


def fig3():
    """El par (1, p-1) con m = p-2: h_a(1) y h_a(p-1) para cada a."""
    p = 13
    m = p - 2
    a_s = list(range(1, p))
    h1 = [h(a, 1, p, m) for a in a_s]
    h2 = [h(a, p - 1, p, m) for a in a_s]
    fig, ax = plt.subplots(figsize=(9, 4))
    w = 0.38
    choca = [u == v for u, v in zip(h1, h2)]
    ax.bar([a - w / 2 for a in a_s], h1, width=w, color=AZUL, label="h_a(1) = a mod 11")
    ax.bar([a + w / 2 for a in a_s], h2, width=w, color=GRIS,
           label="h_a(12) = (13 − a) mod 11")
    for a, c in zip(a_s, choca):
        if c:
            ax.text(a, max(h1[a - 1], h2[a - 1]) + 0.4, "choca", ha="center", color=ROJO,
                    weight="bold")
    ax.set_xticks(a_s)
    ax.set_xlabel("a")
    ax.set_ylabel("cubeta")
    ax.set_ylim(0, 12.5)
    ax.set_title(f"p = {p}, m = {m}, par (1, 12): chocan 2 de 12 valores de a, "
                 f"Pr = 1/6 > 1/m = 1/11", fontsize=10)
    ax.legend(fontsize=8, loc="upper center")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_par_opuesto.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    res = comprobar()
    fig1(res)
    fig2(res)
    fig3()
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
