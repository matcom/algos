"""Ejercicio 4 (tema 2, clase 3): la familia ((ax + b) mod p) mod m permitiendo a = 0.

Enumera la familia con a en {0, ..., p-1} y b en {0, ..., p-1} (p^2 funciones), cuenta
las colisiones de cada par de claves de {0, ..., p-1} y comprueba:
  * que la probabilidad de colisión es la misma para todos los pares, sum_c n_c^2 / p^2,
    donde n_c es cuántos de 0..p-1 son congruentes con c módulo m;
  * que es a lo sumo 1/m + 1/p - 1/(pm) < 1/m + 1/p;
  * que la familia es universal solo si m = 1 o m = p.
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

# Paleta: rojo = choque (o lo que pasa de 1/m), azul = familia con a = 0 permitido,
# verde = familia del capítulo (a != 0), gris = 1/m, naranja = cota 1/m + 1/p.
ROJO, AZUL, VERDE, GRIS, NARANJA = "#d64545", "#2f6fdd", "#2e9e5b", "#7b8794", "#e08a1e"


def es_primo(q):
    return q > 1 and all(q % d for d in range(2, int(q ** 0.5) + 1))


def h(a, b, x, p, m):
    return ((a * x + b) % p) % m


def choques(x, y, p, m, a_desde):
    return sum(h(a, b, x, p, m) == h(a, b, y, p, m)
               for a in range(a_desde, p) for b in range(p))


def suma_cuadrados(p, m):
    n = [0] * m
    for v in range(p):
        n[v % m] += 1
    return sum(c * c for c in n)


def comprobar():
    # 1. El ejemplo pequeño
    p, m, x, y = 3, 2, 0, 1
    c0 = choques(x, y, p, m, 0)
    print(f"p = {p}, m = {m}, x = {x}, y = {y}: chocan {c0} de {p * p} funciones, "
          f"Pr = {Fraction(c0, p * p)} = {c0 / p / p:.4f} > 1/m = {1 / m}")
    for a in range(p):
        fila = []
        for b in range(p):
            fila.append(f"(a={a},b={b}): h(0)={h(a, b, 0, p, m)} h(1)={h(a, b, 1, p, m)}"
                        f"{' choca' if h(a, b, 0, p, m) == h(a, b, 1, p, m) else ''}")
        print("  " + "; ".join(fila))
    print(f"  cota 1/m + 1/p = {Fraction(1, m) + Fraction(1, p)}")

    # 2. El ejemplo del capítulo (u = 32 < p = 37, m = 8), y con todo U = Z_p
    p, m = 37, 8
    con0 = Fraction(choques(0, 1, p, m, 0), p * p)
    sin0 = Fraction(choques(0, 1, p, m, 1), p * (p - 1))
    print(f"\np = {p}, m = {m}: con a = 0, Pr = {con0} = {float(con0):.5f}; "
          f"sin a = 0 (capítulo), Pr = {sin0} = {float(sin0):.5f}; 1/m = {1 / m}; "
          f"1/m + 1/p = {1 / m + 1 / p:.5f}")
    print(f"  sum_c n_c^2 = {suma_cuadrados(p, m)}")

    # 3. Barrido: todos los pares, primos p < 30, m de 1 a p + 5
    peor_razon = (0, None)
    for p in [q for q in range(2, 30) if es_primo(q)]:
        for m in range(1, p + 6):
            sc = suma_cuadrados(p, m)
            vals = set()
            for x in range(p):
                for y in range(x + 1, p):
                    vals.add(Fraction(choques(x, y, p, m, 0), p * p))
            assert vals <= {Fraction(sc, p * p)}, (p, m, vals)
            if p > 2:
                pr = Fraction(sc, p * p)
                assert pr <= Fraction(1, m) + Fraction(1, p) - Fraction(1, p * m)
                assert (pr <= Fraction(1, m)) == (m in (1, p)), (p, m)
                razon = pr * m
                if 2 <= m <= p - 1 and razon > peor_razon[0]:
                    peor_razon = (razon, (p, m))
    print("\nprimos p < 30, m = 1..p+5, todos los pares de 0..p-1:")
    print("  la probabilidad es la misma para todos los pares y vale sum_c n_c^2 / p^2: sí")
    print("  es <= 1/m + 1/p - 1/(pm): sí")
    print("  es <= 1/m (universal) exactamente cuando m = 1 o m = p: sí")
    print(f"  mayor Pr / (1/m) con 2 <= m <= p-1: {float(peor_razon[0]):.4f} con (p, m) = "
          f"{peor_razon[1]}")



# ----------------------------------------------------------------------------
# Figuras
# ----------------------------------------------------------------------------
def fig1():
    """Las 9 funciones con p = 3, m = 2, y el par (0, 1)."""
    p, m = 3, 2
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    ax.set_xlim(-1.3, 3)
    ax.set_ylim(-0.9, 3.3)
    ax.axis("off")
    for a in range(p):
        ax.text(-0.6, 2 - a + 0.0, f"a = {a}", ha="center", va="center", fontsize=11,
                weight="bold", color=AZUL if a == 0 else "black")
        for b in range(p):
            h0, h1 = h(a, b, 0, p, m), h(a, b, 1, p, m)
            col = "#f7d4d4" if h0 == h1 else "#eef3fb"
            ax.add_patch(plt.Rectangle((b - 0.45, 2 - a - 0.4), 0.9, 0.8, fc=col,
                                       ec=ROJO if h0 == h1 else GRIS, lw=1.5))
            ax.text(b, 2 - a + 0.12, f"h(0)={h0}  h(1)={h1}", ha="center", fontsize=9)
            ax.text(b, 2 - a - 0.18, "choca" if h0 == h1 else "no choca", ha="center",
                    fontsize=9, color=ROJO if h0 == h1 else GRIS)
    for b in range(p):
        ax.text(b, 2.75, f"b = {b}", ha="center", fontsize=11, weight="bold")
    ax.add_patch(plt.Rectangle((-1.15, 1.55), 3.75, 0.9, fc="none", ec=AZUL, lw=2, ls="--"))
    ax.text(1, -0.75, "chocan 5 de 9: Pr = 5/9 ≈ 0,556 > 1/m = 1/2   (cota 1/m + 1/p = 5/6)",
            ha="center", fontsize=10.5)
    ax.set_title("p = 3, m = 2, claves x = 0 e y = 1: la fila a = 0 choca entera",
                 fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_ejemplo_p3_m2.png"), dpi=130)
    plt.close(fig)


def fig2():
    """Tablero a x b de p = 37, m = 8 para el par (0, 1)."""
    p, m = 37, 8
    M = np.array([[1 if h(a, b, 0, p, m) == h(a, b, 1, p, m) else 0 for b in range(p)]
                  for a in range(p)])
    fig, ax = plt.subplots(figsize=(7.5, 6.6))
    ax.imshow(M, cmap=plt.matplotlib.colors.ListedColormap(["#eef3fb", ROJO]),
              aspect="equal")
    ax.add_patch(plt.Rectangle((-0.5, -0.5), p, 1, fc="none", ec=AZUL, lw=2.5))
    ax.set_xlabel("b")
    ax.set_ylabel("a")
    ax.set_xticks(range(0, p, 4))
    ax.set_yticks(range(0, p, 4))
    fila0 = int(M[0].sum())
    resto = int(M[1:].sum())
    ax.set_title(f"p = {p}, m = {m}, par (0, 1): en rojo, las funciones que chocan\n"
                 f"a = 0 (recuadro azul): {fila0} de {p};  a ≠ 0: {resto} de {p * (p - 1)} "
                 f"≤ p(p−1)/m = {p * (p - 1) / m:.1f}\n"
                 f"total {fila0 + resto}/{p * p} = {(fila0 + resto) / p / p:.4f} "
                 f"> 1/m = {1 / m}", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_tablero_p37_m8.png"), dpi=130)
    plt.close(fig)


def fig3():
    """Pr de choque contra m, con a = 0 y sin a = 0, para p = 37."""
    p = 37
    ms = list(range(2, 51))
    con0 = [suma_cuadrados(p, m) / p / p for m in ms]
    sin0 = [(suma_cuadrados(p, m) - p) / (p * (p - 1)) for m in ms]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.2))
    a1.plot(ms, [1 / m + 1 / p for m in ms], color=NARANJA, label="1/m + 1/p")
    a1.plot(ms, con0, "o", color=AZUL, ms=4, label="con a = 0")
    a1.plot(ms, sin0, "s", color=VERDE, ms=3, label="sin a = 0 (capítulo)")
    a1.plot(ms, [1 / m for m in ms], color=GRIS, ls="--", label="1/m")
    a1.set_yscale("log")
    a1.set_xlabel("m")
    a1.set_ylabel("Pr[h(x) = h(y)] (igual para todo par)")
    a1.set_title(f"p = {p}")
    a1.legend(fontsize=8)
    a2.axhline(1, color=GRIS, ls="--", label="universal (≤ 1)")
    a2.plot(ms, [c * m for c, m in zip(con0, ms)], "o-", color=AZUL, ms=4,
            label="con a = 0")
    a2.plot(ms, [c * m for c, m in zip(sin0, ms)], "s-", color=VERDE, ms=3,
            label="sin a = 0")
    a2.plot(ms, [(1 / m + 1 / p) * m for m in ms], color=NARANJA, label="(1/m + 1/p) · m")
    a2.axvline(p, color="black", lw=0.8, ls=":")
    a2.text(p + 0.5, 0.1, "m = p", fontsize=8)
    a2.set_xlabel("m")
    a2.set_ylabel("Pr · m")
    a2.set_ylim(0, 2.45)
    a2.set_title("Con a = 0 pasa de 1/m para todo m ≠ 1, p")
    a2.legend(fontsize=8, loc="upper left")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_barrido_en_m.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    comprobar()
    fig1()
    fig2()
    fig3()
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
