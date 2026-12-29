"""Ejercicio 4 (tema 3, clase 4): en qué bases funciona la reducción de la §8.

- Sin acarreos: la columna más cargada suma a lo sumo 6 (3 literales + holguras 1 y 2), así que basta base 7.
- Correcta aunque haya acarreos: si Σ d_j b^j = 0 con d_j = (suma de la columna) - (meta de la columna) y
  |d_j| <= 4 < b, todos los d_j son 0 (mirando la columna de la derecha primero). Base 5 y 6.
- Base 4, 3 y 2: se buscan fórmulas insatisfacibles cuya instancia tenga un subconjunto que suma T.
- Las sumas de subconjuntos se cuentan partiendo los números en dos mitades (meet in the middle).
"""
import builtins
import itertools
import os
import random
from collections import Counter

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
# Paleta: verde = correcta, rojo = falla, naranja = puede haber acarreos, gris = referencias.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"


def a_suma(clausulas, n, meta=4):
    k = len(clausulas)
    filas, nums = [], []
    for i in range(1, n + 1):
        for signo, nom in ((1, "y"), (-1, "z")):
            d = [0] * (n + k)
            d[i - 1] = 1
            for j, c in enumerate(clausulas):
                if signo * i in c:
                    d[n + j] = 1
            filas.append(f"{nom}{i}"); nums.append(d)
    for j in range(k):
        for val, nom in ((1, "g"), (2, "h")):
            d = [0] * (n + k)
            d[n + j] = val
            filas.append(f"{nom}{j + 1}"); nums.append(d)
    return filas, nums, [1] * n + [meta] * k


def valor(d, base):
    v = 0
    for x in d:
        v = v * base + x
    return v


def subconjuntos_que_suman(vals, T, uno=False):
    """Cuenta (o devuelve uno) los subconjuntos de vals que suman T, por mitades."""
    m = len(vals) // 2
    A, B = vals[:m], vals[m:]
    izq = Counter()
    testigo = {}
    for mask in range(1 << len(A)):
        s = sum(A[i] for i in range(len(A)) if mask >> i & 1)
        izq[s] += 1
        testigo.setdefault(s, mask)
    total = 0
    for mask in range(1 << len(B)):
        s = sum(B[i] for i in range(len(B)) if mask >> i & 1)
        if T - s in izq:
            if uno:
                ma = testigo[T - s]
                return [i for i in range(len(A)) if ma >> i & 1] + [m + i for i in range(len(B)) if mask >> i & 1]
            total += izq[T - s]
    return None if uno else total


def satisfacible(n, cls):
    return any(all(any(b[abs(l) - 1] == (l > 0) for l in c) for c in cls)
               for b in itertools.product((False, True), repeat=n))


def ocho(n=3):
    return [[s1 * 1, s2 * 2, s3 * 3] for s1 in (1, -1) for s2 in (1, -1) for s3 in (1, -1)]


def insatisfacible(n, extra, rng):
    """Como la §10: las 8 cláusulas sobre tres variables, más cláusulas al azar, en orden al azar."""
    vs = rng.sample(range(1, n + 1), 3)
    cls = [[s1 * vs[0], s2 * vs[1], s3 * vs[2]] for s1 in (1, -1) for s2 in (1, -1) for s3 in (1, -1)]
    for _ in range(extra):
        cls.append([v if rng.random() < .5 else -v for v in rng.sample(range(1, n + 1), 3)])
    rng.shuffle(cls)
    return cls


def fig1(res):
    from matplotlib.patches import Patch
    fig, ax = plt.subplots(figsize=(8.2, 3.6))
    bases = sorted(res)
    cols = [ROJO if res[b][1] else (NARANJA if b < 7 else VERDE) for b in bases]
    ax.bar([str(b) for b in bases], [res[b][1] for b in bases], color=cols)
    for i, b in enumerate(bases):
        ax.text(i, res[b][1] + 2, f"{res[b][1]} de {res[b][0]}", ha="center", fontsize=8, color=cols[i],
                fontweight="bold")
        if not res[b][1]:
            ax.add_patch(plt.Rectangle((i - .4, 0), .8, 1.2, color=cols[i]))
    ax.set_xlabel("base"); ax.set_ylabel("insatisfacibles con subconjunto que suma T")
    ax.set_ylim(0, max(r[0] for r in res.values()) * 1.3)
    ax.set_title("Fórmulas insatisfacibles en las que la reducción dice \"sí\", por base", fontsize=10)
    ax.legend(handles=[Patch(color=ROJO, label="falla"), Patch(color=NARANJA, label="correcta, con acarreos posibles"),
                       Patch(color=VERDE, label="correcta, sin acarreos")], fontsize=8, loc="upper right")
    ax.grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_bases.png"), dpi=130)
    plt.close(fig)


def fig2(diffs):
    fig, ax = plt.subplots(figsize=(7.6, 3.4))
    ax.bar(["columna de variable", "columna de cláusula"], [2, 6], color=[AZUL, NARANJA], alpha=.35,
           label="suma máxima de la columna")
    ax.errorbar([0, 1], [1, 4], yerr=[[1, 4], [1, 2]], fmt="o", color="black", capsize=8,
                label="meta y rango de la suma (0..2, 0..6)")
    ax.axhline(4, color=GRIS, ls=":")
    ax.text(1.32, 4.1, "d = suma − meta ∈ [−4, 2]", fontsize=9)
    ax.text(0.32, 1.1, "d ∈ [−1, 1]", fontsize=9)
    ax.set_ylim(0, 7.2); ax.set_xlim(-.6, 1.9); ax.set_ylabel("valor")
    ax.set_title("|d| ≤ 4: en base ≥ 5, d ≡ 0 (mod b) obliga a d = 0", fontsize=10)
    ax.legend(fontsize=8, loc="upper left"); ax.grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_diferencias.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    rng = random.Random(4)
    formulas = []
    for _ in range(60):
        n = rng.randint(3, 4)
        formulas.append((n, insatisfacible(n, rng.randint(0, 2), rng)))
    for perm_seed in range(40):
        r2 = random.Random(perm_seed)
        cls = ocho()
        r2.shuffle(cls)
        formulas.append((3, cls))
    assert not any(satisfacible(n, c) for n, c in formulas)
    res = {}
    ejemplo = {}
    for b in range(2, 11):
        fallas = 0
        for n, cls in formulas:
            filas, nums, T = a_suma(cls, n)
            vals = [valor(d, b) for d in nums]
            S = subconjuntos_que_suman(vals, valor(T, b), uno=True)
            if S is not None:
                fallas += 1
                if b not in ejemplo or len(cls) < len(ejemplo[b][1]):
                    ejemplo[b] = (n, cls, [filas[i] for i in S], filas, nums, T)
        res[b] = (len(formulas), fallas)
        print(f"base {b}: {len(formulas)} fórmulas insatisfacibles; con un subconjunto que suma T: {fallas}")
    # columnas: suma máxima 6 en cláusula, 2 en variable
    print("suma máxima de una columna: variable 2 (y_i + z_i), cláusula 3 + 1 + 2 = 6 -> sin acarreos desde base 7")
    # satisfacibles: el subconjunto de la asignación funciona en cualquier base
    ok = 0
    for _ in range(100):
        n = rng.randint(3, 5)
        cls = [[v if rng.random() < .5 else -v for v in rng.sample(range(1, n + 1), 3)] for _ in range(rng.randint(1, 6))]
        s = satisfacible(n, cls)
        filas, nums, T = a_suma(cls, n)
        bien = all((subconjuntos_que_suman([valor(d, b) for d in nums], valor(T, b), uno=True) is not None) == s
                   for b in (5, 6))
        ok += bien
    print(f"100 fórmulas al azar con 3 a 5 variables: la respuesta en base 5 y 6 coincide con SAT en {ok}")
    # contraejemplos de bases 2, 3, 4 con columnas
    for b in (4, 3, 2):
        n, cls, S, filas, nums, T = ejemplo[b]
        cols = len(T)
        sumas = [sum(nums[filas.index(f)][c] for f in S) for c in range(cols)]
        print(f"base {b}: fórmula de {len(cls)} cláusulas con {n} variables: "
              + " ∧ ".join("(" + " ∨ ".join(("¬" if l < 0 else "") + f"x{abs(l)}" for l in c) + ")" for c in cls))
        print(f"    subconjunto: {S}")
        print(f"    sumas por columna (x..., C...): {sumas}; meta {T}; d = {[s - t for s, t in zip(sumas, T)]}")
    fig1(res)
    fig2(None)
    guardar_salida()
