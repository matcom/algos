"""Ejercicio 3 (tema 3, clase 4): la tabla de la §8 para
(x1 ∨ ¬x2 ∨ ¬x3) ∧ (x2 ∨ x3 ∨ ¬x4) ∧ (¬x1 ∨ x3 ∨ x4).

- Números y_i, z_i (columna de x_i y columnas de las cláusulas del literal), holguras g_j = 1 y h_j = 2 en la columna
  de C_j, meta T con 1 en cada variable y 4 en cada cláusula; base 10.
- Una asignación que cumple, su subconjunto con holguras, y la comprobación de la suma.
- Todas las asignaciones que cumplen y todos los subconjuntos que suman T.
"""
import builtins
import itertools
import os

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
# Paleta: verde = número elegido, azul = literales, naranja = holguras, gris = no elegido.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"

PHI = [[1, -2, -3], [2, 3, -4], [-1, 3, 4]]
N = 4


def a_suma(clausulas, n, base=10, meta_clausula=4):
    """Como en la §8: devuelve (nombres, dígitos por número, T en dígitos)."""
    k = len(clausulas)
    cols = n + k
    filas, nums = [], []
    for i in range(1, n + 1):
        for signo, nom in ((1, "y"), (-1, "z")):
            d = [0] * cols
            d[i - 1] = 1
            for j, c in enumerate(clausulas):
                if signo * i in c:
                    d[n + j] = 1
            filas.append(f"{nom}{i}"); nums.append(d)
    for j in range(k):
        for val, nom in ((1, "g"), (2, "h")):
            d = [0] * cols
            d[n + j] = val
            filas.append(f"{nom}{j + 1}"); nums.append(d)
    T = [1] * n + [meta_clausula] * k
    return filas, nums, T


def valor(d, base=10):
    v = 0
    for x in d:
        v = v * base + x
    return v


def texto(d):
    return "".join(str(x) for x in d)


def fig1(filas, nums, T, elegidos):
    cols = len(T)
    fig, ax = plt.subplots(figsize=(7.4, 6.4))
    cab = [f"x{i}" for i in range(1, N + 1)] + [f"C{j}" for j in range(1, len(PHI) + 1)]
    for c, t in enumerate(cab):
        ax.text(c + .5, 1.4, t, ha="center", fontsize=10, color=AZUL if c < N else NARANJA)
    for r, (f, d) in enumerate(zip(filas, nums)):
        sel = f in elegidos
        for c in range(cols):
            col = (VERDE if sel else "#eef2f7") if d[c] else "white"
            ax.add_patch(plt.Rectangle((c, -r), 1, 1, facecolor=col, edgecolor=GRIS))
            if d[c]:
                ax.text(c + .5, -r + .5, str(d[c]), ha="center", va="center", fontsize=9,
                        color="white" if sel else "black")
        ax.text(-.2, -r + .5, f, ha="right", va="center", fontsize=9, color=VERDE if sel else "black",
                fontweight="bold" if sel else "normal")
    r = len(filas) + .3
    for c in range(cols):
        ax.add_patch(plt.Rectangle((c, -r), 1, 1, facecolor="#fde9cf", edgecolor="black"))
        ax.text(c + .5, -r + .5, str(T[c]), ha="center", va="center", fontsize=10, fontweight="bold")
    ax.text(-.2, -r + .5, "T", ha="right", va="center", fontsize=10, fontweight="bold")
    ax.set_xlim(-1.2, cols + .2); ax.set_ylim(-r - .3, 2); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("La tabla de la §8. En verde, el subconjunto de x1 = x2 = x3 = x4 = 1", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_tabla.png"), dpi=130)
    plt.close(fig)


def fig2(sumas):
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    et = [f"C{j}" for j in range(1, len(PHI) + 1)]
    lit = [s[0] for s in sumas]
    hol = [s[1] for s in sumas]
    ax.bar(et, lit, color=AZUL, label="literales verdaderos")
    ax.bar(et, hol, bottom=lit, color=NARANJA, label="holguras elegidas")
    ax.axhline(4, color=ROJO, ls="--", label="meta 4")
    ax.set_ylim(0, 5); ax.set_ylabel("suma de la columna")
    ax.set_title("Columnas de cláusula: literales verdaderos + holgura = 4", fontsize=10)
    ax.legend(fontsize=8, loc="lower right"); ax.grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_columnas.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    filas, nums, T = a_suma(PHI, N)
    print("columnas: x1 x2 x3 x4 C1 C2 C3")
    for f, d in zip(filas, nums):
        print(f"    {f}: {texto(d)}  = {valor(d)}")
    print(f"    T:  {texto(T)}  = {valor(T)}")
    # la asignación elegida
    a = {1: True, 2: True, 3: True, 4: True}
    elegidos = [f"{'y' if a[i] else 'z'}{i}" for i in range(1, N + 1)]
    sumas = []
    for j, c in enumerate(PHI, 1):
        t = sum(a[abs(l)] == (l > 0) for l in c)
        falta = 4 - t
        hol = {1: [f"g{j}"], 2: [f"h{j}"], 3: [f"g{j}", f"h{j}"]}[falta]
        elegidos += hol
        sumas.append((t, falta))
        verd = [("¬" if l < 0 else "") + f"x{abs(l)}" for l in c if a[abs(l)] == (l > 0)]
        print(f"C{j}: literales verdaderos {verd} ({t}); falta {falta}: holguras {hol}")
    total = sum(valor(d) for f, d in zip(filas, nums) if f in elegidos)
    print(f"subconjunto: {elegidos}; suma {total}; T = {valor(T)}; igual: {total == valor(T)}")
    # todas
    modelos = [bits for bits in itertools.product((False, True), repeat=N)
               if all(any(bits[abs(l) - 1] == (l > 0) for l in c) for c in PHI)]
    cuenta = 0
    vals = [valor(d) for d in nums]
    for r in range(len(vals) + 1):
        for S in itertools.combinations(range(len(vals)), r):
            cuenta += sum(vals[i] for i in S) == valor(T)
    print(f"asignaciones que cumplen φ: {len(modelos)} de 16; subconjuntos que suman T: {cuenta} de 2^{len(vals)}")
    print("asignaciones que cumplen (x1 x2 x3 x4): " + ", ".join("".join(str(int(b)) for b in m) for m in modelos))
    fig1(filas, nums, T, set(elegidos))
    fig2(sumas)
    guardar_salida()
