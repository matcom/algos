"""Ejercicio 11 (tema 3, clase 4): la reducción de la §8 en base 2 acepta fórmulas insatisfacibles.

- Los mismos dígitos (y_i, z_i, holguras 1 y 2, meta 1…1 4…4), leídos en base 2.
- Fórmula de la §10: las 8 cláusulas con todos los signos sobre x1, x2, x3 (insatisfacible).
- Se buscan, partiendo los números en dos mitades, todos los subconjuntos que suman T, y se muestra uno.
"""
import builtins
import itertools
import os
from collections import defaultdict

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
# Paleta: azul = filas elegidas, gris = filas no elegidas, naranja = sumas por columna, verde = meta T.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"

N = 3
PHI = [[s1 * 1, s2 * 2, s3 * 3] for s1 in (1, -1) for s2 in (1, -1) for s3 in (1, -1)]


def filas(clausulas, n):
    """Lista de (nombre, dígitos) y los dígitos de T, columnas x1..xn, C1..Ck (de izquierda a derecha)."""
    k = len(clausulas)
    res = []
    for i in range(1, n + 1):
        for signo, nom in ((1, "y"), (-1, "z")):
            d = [0] * (n + k)
            d[i - 1] = 1
            for j, c in enumerate(clausulas):
                if signo * i in c:
                    d[n + j] = 1
            res.append((f"{nom}{i}", d))
    for j in range(k):
        for h, nom in ((1, "g"), (2, "h")):
            d = [0] * (n + k)
            d[n + j] = h
            res.append((f"{nom}{j + 1}", d))
    return res, [1] * n + [4] * k


def valor(d, base):
    return sum(x * base ** (len(d) - 1 - i) for i, x in enumerate(d))


def subconjuntos_que_suman(vals, T):
    m = len(vals) // 2
    izq = defaultdict(list)
    for mask in range(1 << m):
        izq[sum(vals[i] for i in range(m) if mask >> i & 1)].append(mask)
    res = []
    r = len(vals) - m
    for mask in range(1 << r):
        s = sum(vals[m + i] for i in range(r) if mask >> i & 1)
        for mi in izq.get(T - s, []):
            res.append(mi | mask << m)
    return res


def satisfacible(n, cls):
    return any(all(any(b[abs(l) - 1] == (l > 0) for l in c) for c in cls)
               for b in itertools.product((False, True), repeat=n))


def lit(l):
    return ("" if l > 0 else "¬") + f"x{abs(l)}"


def fig1(F, T, elegidos, sumas, cols):
    fig, ax = plt.subplots(figsize=(9.6, 7.6))
    R = len(F)
    for r, (nom, d) in enumerate(F):
        y = R - r + 1
        col = AZUL if r in elegidos else GRIS
        ax.text(-.7, y, nom, ha="right", va="center", fontsize=9, color=col, weight="bold" if r in elegidos else None)
        for c, x in enumerate(d):
            if x:
                ax.text(c, y, str(x), ha="center", va="center", fontsize=9, color=col,
                        weight="bold" if r in elegidos else None)
        if r in elegidos:
            ax.add_patch(plt.Rectangle((-1.5, y - .4), len(d) + 1, .8, color=AZUL, alpha=.08))
    ax.text(-.7, 1, "suma", ha="right", va="center", fontsize=9, color=NARANJA, weight="bold")
    ax.text(-.7, 0, "T", ha="right", va="center", fontsize=9, color=VERDE, weight="bold")
    for c, (s, t) in enumerate(zip(sumas, T)):
        ax.text(c, 1, str(s), ha="center", va="center", fontsize=9, color=NARANJA, weight="bold")
        ax.text(c, 0, str(t), ha="center", va="center", fontsize=9, color=VERDE, weight="bold")
    ax.axhline(1.5, color="black", lw=.8)
    for c, nom in enumerate(cols):
        ax.text(c, R + 2.2, nom, ha="center", va="center", fontsize=8)
    ax.set_xlim(-2.4, len(T)); ax.set_ylim(-.8, R + 2.8); ax.axis("off")
    ax.set_title("Base 2: las filas azules suman T aunque la fórmula sea insatisfacible\n"
                 "(las sumas por columna no son las de T; los acarreos lo compensan)", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_tabla.png"), dpi=130)
    plt.close(fig)


def fig2(sumas, T, cols):
    fig, ax = plt.subplots(figsize=(9.0, 3.6))
    x = list(range(len(T)))
    w = .38
    ax.bar([i - w / 2 for i in x], sumas, w, color=NARANJA, label="suma de la columna en el subconjunto")
    ax.bar([i + w / 2 for i in x], T, w, color=VERDE, label="dígito de T")
    ax.set_xticks(x); ax.set_xticklabels(cols, fontsize=8)
    ax.set_ylabel("valor de la columna"); ax.set_ylim(0, max(max(sumas), max(T)) + 1.5)
    ax.set_title("Columnas distintas, mismo total en base 2: Σ (s_j − t_j)·2^j = 0", fontsize=10)
    ax.legend(fontsize=8, loc="upper left", ncol=2); ax.grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_columnas.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    print("φ = " + " ∧ ".join("(" + " ∨ ".join(lit(l) for l in c) + ")" for c in PHI))
    print(f"φ satisfacible: {satisfacible(N, PHI)}")
    F, T = filas(PHI, N)
    for base in (2, 10):
        vals = [valor(d, base) for _, d in F]
        Tv = valor(T, base)
        sols = subconjuntos_que_suman(vals, Tv)
        print(f"base {base}: {len(F)} números, T = {Tv}; subconjuntos que suman T: {len(sols)}")
        if base == 2:
            sols2, vals2, T2 = sols, vals, Tv
    # el subconjunto más chico
    mejor = min(sols2, key=lambda m: (bin(m).count("1"), m))
    elegidos = [i for i in range(len(F)) if mejor >> i & 1]
    cols = [f"x{i}" for i in range(1, N + 1)] + [f"C{j}" for j in range(1, len(PHI) + 1)]
    sumas = [sum(F[i][1][c] for i in elegidos) for c in range(len(T))]
    print(f"subconjunto con menos números: {[F[i][0] for i in elegidos]} ({len(elegidos)} números)")
    for i in elegidos:
        print(f"    {F[i][0]:>3}: dígitos {''.join(map(str, F[i][1]))} -> valor en base 2 = {vals2[i]}")
    print(f"    suma = {sum(vals2[i] for i in elegidos)} = T = {T2} (T en binario: {bin(T2)[2:]})")
    print(f"    sumas por columna ({', '.join(cols)}): {sumas}; dígitos de T: {T}")
    d = [s - t for s, t in zip(sumas, T)]
    print(f"    diferencias d = suma − T por columna: {d}; Σ d_j·2^j = "
          f"{sum(x * 2 ** (len(d) - 1 - i) for i, x in enumerate(d))}")
    usa_y_z = [i for i in range(1, N + 1) if sum(1 for j in elegidos if F[j][0][1:] == str(i) and F[j][0][0] in 'yz') != 1]
    print(f"    variables con un número de y/z distinto de 1 (no es una asignación): {['x%d' % i for i in usa_y_z]}")
    fig1(F, T, set(elegidos), sumas, cols)
    fig2(sumas, T, cols)
    guardar_salida()
