"""Ejercicio 2 (tema 2, clase 3): en cuántas comparaciones participa el elemento de rango k.

P_k = número de comparaciones de quicksort aleatorio en que participa z_k (como pivote
o como comparado). Se comprueba la forma cerrada E[P_k] = 2(H_k + H_{n+1-k} - 2):
con fracciones exactas, enumerando todas las corridas para n <= 6, y con una
simulación del código de la §2 para n = 20. Se comprueba que sum_k E[P_k] es el doble
de 2(n+1)H_n - 4n.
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

_SALIDA = []


def print(*a, **k):                      # imprime y guarda en salida.txt
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: azul = forma cerrada, gris = simulación, verde = rango con más comparaciones,
# rojo = rango con menos, naranja = fórmula de la §5.
AZUL, GRIS, VERDE, ROJO, NARANJA = "#2f6fdd", "#7b8794", "#2e9e5b", "#d64545", "#e08a1e"


def H(n):
    return sum(Fraction(1, k) for k in range(1, n + 1))


def EP(n, k):
    """Forma cerrada, k de 1 a n."""
    return 2 * (H(k) + H(n + 1 - k) - 2)


def EP_pares(n, k):
    """Directo del lema de la §4: suma de 2/(|j-k|+1) sobre j != k."""
    return sum(Fraction(2, abs(j - k) + 1) for j in range(1, n + 1) if j != k)


def formula(n):
    return 2 * (n + 1) * H(n) - 4 * n


# ----------------------------------------------------------------------------
# Enumeración exacta de todas las corridas (independiente del lema)
# ----------------------------------------------------------------------------
def participaciones(A):
    """Lista de (probabilidad, dict elemento -> comparaciones en que participa)."""
    if len(A) <= 1:
        return [(Fraction(1), {})]
    res = []
    for x in A:
        base = {a: 1 for a in A if a != x}
        base[x] = len(A) - 1
        izq = participaciones([a for a in A if a < x])
        der = participaciones([a for a in A if a > x])
        for pi, ci in izq:
            for pd, cd in der:
                d = dict(base)
                for c in (ci, cd):
                    for a, v in c.items():
                        d[a] = d.get(a, 0) + v
                res.append((Fraction(1, len(A)) * pi * pd, d))
    return res


# ----------------------------------------------------------------------------
# El código de la §2, contando participaciones
# ----------------------------------------------------------------------------
def quicksort(A, rng, P):
    if len(A) <= 1:
        return list(A)
    x = rng.choice(A)
    P[x] += len(A) - 1                 # el pivote participa en len(A) - 1
    for a in A:
        if a != x:
            P[a] += 1                  # cada uno de los demás, en una
    menores = [a for a in A if a < x]
    mayores = [a for a in A if a > x]
    return quicksort(menores, rng, P) + [x] + quicksort(mayores, rng, P)


def comprobar():
    for n in range(1, 41):
        for k in range(1, n + 1):
            assert EP(n, k) == EP_pares(n, k)
    print("Forma cerrada contra el lema de la §4 (n = 1..40, todos los k): iguales")

    print("Enumeración de todas las corridas (n = 1..6):")
    for n in range(1, 7):
        lista = participaciones(list(range(1, n + 1)))
        esp = [sum(p * d.get(k, 0) for p, d in lista) for k in range(1, n + 1)]
        assert esp == [EP(n, k) for k in range(1, n + 1)]
        print(f"  n = {n}: E[P_k] = {', '.join(str(e) for e in esp)}")

    for n in range(1, 61):
        assert sum(EP(n, k) for k in range(1, n + 1)) == 2 * formula(n)
    print("\nSuma de E[P_k] contra el doble de 2(n+1)H_n - 4n (n = 1..60): iguales")

    print("\nMáximo y mínimo sobre k:")
    for n in [2, 3, 4, 5, 10, 11, 20, 100]:
        vals = [EP(n, k) for k in range(1, n + 1)]
        mx, mn = max(vals), min(vals)
        kmx = [k for k in range(1, n + 1) if vals[k - 1] == mx]
        kmn = [k for k in range(1, n + 1) if vals[k - 1] == mn]
        print(f"  n = {n:>3}: máximo {float(mx):7.4f} en k = {kmx}, "
              f"mínimo {float(mn):7.4f} en k = {kmn}")
        # el perfil sube estrictamente hasta el medio y baja después
        for k in range(1, n):
            dif = vals[k] - vals[k - 1]
            assert (dif > 0) == (k < n / 2) and (dif == 0) == (k == n / 2)

    n = 20
    print(f"\nn = {n}:")
    for k in [1, 2, 5, 10, 11, 20]:
        print(f"  E[P_{k}] = 2(H_{k} + H_{n + 1 - k} - 2) = {float(EP(n, k)):.4f}")
    print(f"  suma = {float(sum(EP(n, k) for k in range(1, n + 1))):.4f}, "
          f"2(2(n+1)H_n - 4n) = {float(2 * formula(n)):.4f}")

    rng = random.Random(0)
    R = 20_000
    acum = [0] * (n + 1)
    acum2 = [0] * (n + 1)
    total = 0
    for _ in range(R):
        P = [0] * (n + 1)
        A = rng.sample(range(1, n + 1), n)
        assert quicksort(A, rng, P) == list(range(1, n + 1))
        for k in range(1, n + 1):
            acum[k] += P[k]
            acum2[k] += P[k] ** 2
        total += sum(P)
    sim = [acum[k] / R for k in range(1, n + 1)]
    print(f"  simulación ({R} corridas): P_1 {sim[0]:.4f}, P_10 {sim[9]:.4f}, "
          f"P_20 {sim[19]:.4f}; suma media {total / R:.4f}")
    ee = [((acum2[k] / R - sim[k - 1] ** 2) * R / (R - 1) / R) ** 0.5 for k in range(1, n + 1)]
    z = max(abs(sim[k - 1] - float(EP(n, k))) / ee[k - 1] for k in range(1, n + 1))
    print(f"  error estándar de cada media: entre {min(ee):.3f} y {max(ee):.3f}; "
          f"la mayor diferencia con la forma cerrada es de {z:.2f} errores estándar")
    return sim


# ----------------------------------------------------------------------------
# Figuras
# ----------------------------------------------------------------------------
def fig1(sim):
    n = 20
    ks = list(range(1, n + 1))
    vals = [float(EP(n, k)) for k in ks]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.bar(ks, vals, color=AZUL, alpha=0.75, label="2(H_k + H_{n+1−k} − 2)")
    ax.plot(ks, sim, "o", color="black", ms=4, label="simulación, 20 000 corridas")
    mx, mn = max(vals), min(vals)
    for k, v in zip(ks, vals):
        if v == mx:
            ax.bar([k], [v], color=VERDE)
        if v == mn:
            ax.bar([k], [v], color=ROJO)
    ax.annotate(f"máximo {mx:.3f}\nk = 10 y 11", (10.5, mx), xytext=(10.5, mx + 1.2),
                ha="center", arrowprops=dict(arrowstyle="->"), fontsize=9)
    ax.annotate(f"mínimo {mn:.3f}\n(k = 1 y k = n)", (1, mn), xytext=(4, mn - 2.2),
                ha="center", arrowprops=dict(arrowstyle="->"), fontsize=9)
    ax.set_xticks(ks)
    ax.set_xlabel("rango k")
    ax.set_ylabel("E[P_k]")
    ax.set_ylim(0, mx + 2.5)
    ax.set_title("En cuántas comparaciones participa z_k (n = 20)")
    ax.legend(fontsize=8, loc="lower center")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_perfil_participacion.png"), dpi=130)
    plt.close(fig)


def fig2():
    """Matriz de E[X_ij] = 2/(|i-j|+1): las filas suman E[P_k], el total es 2 E[C]."""
    n = 10
    M = np.array([[2 / (abs(i - j) + 1) if i != j else 0 for j in range(n)]
                  for i in range(n)])
    fig, (ax, ax2) = plt.subplots(1, 2, figsize=(10, 4.6),
                                  gridspec_kw=dict(width_ratios=[1.25, 1]))
    im = ax.imshow(M, cmap="Blues", vmin=0, vmax=1)
    for i in range(n):
        for j in range(n):
            if i != j:
                ax.text(j, i, f"{M[i, j]:.2f}".lstrip("0"), ha="center", va="center",
                        fontsize=7, color="white" if M[i, j] > 0.6 else "black")
    ax.set_xticks(range(n), [f"z{j + 1}" for j in range(n)], fontsize=8)
    ax.set_yticks(range(n), [f"z{i + 1}" for i in range(n)], fontsize=8)
    ax.set_title("Pr[z_i y z_j se comparan] = 2/(|i−j|+1)", fontsize=10)
    fig.colorbar(im, ax=ax, fraction=0.046)
    filas = M.sum(axis=1)
    ax2.barh(range(n), filas, color=AZUL)
    for i, v in enumerate(filas):
        ax2.text(v + 0.05, i, f"{v:.3f}", va="center", fontsize=8)
    ax2.invert_yaxis()
    ax2.set_yticks(range(n), [f"E[P_{i + 1}]" for i in range(n)], fontsize=8)
    ax2.set_xlim(0, filas.max() + 1.3)
    tot = M.sum()
    ax2.set_title(f"suma de cada fila; total {tot:.3f}\n"
                  f"= 2 · (2(n+1)Hₙ − 4n) = 2 · {float(formula(n)):.3f}", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_matriz_de_pares.png"), dpi=130)
    plt.close(fig)


def fig3():
    ns = list(range(2, 201))
    mx = [max(float(EP(n, k)) for k in (n // 2, n // 2 + 1)) for n in ns]
    mn = [float(EP(n, 1)) for n in ns]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4))
    a1.plot(ns, mx, color=VERDE, label="máximo (el o los del medio)")
    a1.plot(ns, mn, color=ROJO, label="mínimo, 2(Hₙ − 1) (los extremos)")
    a1.plot(ns, [4 * math.log(n) for n in ns], ":", color=VERDE, label="4 ln n")
    a1.plot(ns, [2 * math.log(n) for n in ns], ":", color=ROJO, label="2 ln n")
    a1.set_xlabel("n")
    a1.set_ylabel("E[P_k]")
    a1.set_title("Medio ~ 4 ln n, extremos ~ 2 ln n (la razón tiende a 2)", fontsize=10)
    a1.legend(fontsize=8)
    ns2 = list(range(1, 61))
    a2.plot(ns2, [float(sum(EP(n, k) for k in range(1, n + 1))) for n in ns2], "o",
            color=AZUL, ms=3, label="Σ_k E[P_k]")
    a2.plot(ns2, [2 * float(formula(n)) for n in ns2], "-", color=NARANJA,
            label="2 · (2(n+1)Hₙ − 4n)")
    a2.plot(ns2, [float(formula(n)) for n in ns2], "--", color=GRIS,
            label="2(n+1)Hₙ − 4n")
    a2.set_xlabel("n")
    a2.set_title("La suma es el doble de la fórmula de la §5")
    a2.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_extremos_y_suma.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    sim = comprobar()
    fig1(sim)
    fig2()
    fig3()
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(_SALIDA) + "\n")
