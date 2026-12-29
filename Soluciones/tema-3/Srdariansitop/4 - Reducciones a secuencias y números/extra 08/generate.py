"""Ejercicio 8 (tema 3, clase 4): SAT -> suma de subconjuntos con cláusulas de cualquier largo.

- Columna de una cláusula de m literales: meta m; holguras 1, 2, 4, ..., 2^(s-2) y m - 2^(s-1), con s = ⌈log2 m⌉.
  Sus sumas de subconjuntos cubren exactamente 0..m-1, así que t literales verdaderos se completan si y solo si t >= 1.
- Mínimo: hacen falta al menos ⌈log2 m⌉ holguras (las sumas deben tomar m valores distintos).
- Base sin acarreos: la columna suma a lo sumo m + (m - 1) = 2m - 1; las de variable, 2. Base max(3, 2·m_max).
- Comprobación: fórmulas al azar con cláusulas de 1 a 7 literales contra fuerza bruta; búsqueda exhaustiva del
  mínimo de holguras para m chicos.
"""
import builtins
import itertools
import math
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
# Paleta: azul = literales, naranja = holguras, verde = coincide, gris = referencias.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"


def holguras(m):
    if m <= 1:
        return []
    s = math.ceil(math.log2(m))
    return [2 ** i for i in range(s - 1)] + [m - 2 ** (s - 1)]


def sumas(H):
    return Counter(sum(S) for r in range(len(H) + 1) for S in itertools.combinations(H, r))


def a_suma(clausulas, n):
    k = len(clausulas)
    mmax = max(len(c) for c in clausulas)
    base = max(3, 2 * mmax)
    nums = []
    for i in range(1, n + 1):
        for signo in (1, -1):
            d = [0] * (n + k)
            d[i - 1] = 1
            for j, c in enumerate(clausulas):
                if signo * i in c:
                    d[n + j] = 1
            nums.append(d)
    for j, c in enumerate(clausulas):
        for h in holguras(len(c)):
            d = [0] * (n + k)
            d[n + j] = h
            nums.append(d)
    T = [1] * n + [len(c) for c in clausulas]
    val = lambda d: sum(x * base ** (len(d) - 1 - i) for i, x in enumerate(d))
    maxcol = max([2] + [len(c) + sum(holguras(len(c))) for c in clausulas])
    return [val(d) for d in nums], val(T), base, maxcol


def cuenta(vals, T):
    m = len(vals) // 2
    A, B = vals[:m], vals[m:]
    izq = Counter(sum(A[i] for i in range(len(A)) if mask >> i & 1) for mask in range(1 << len(A)))
    return sum(izq[T - sum(B[i] for i in range(len(B)) if mask >> i & 1)] for mask in range(1 << len(B)))


def satisfacible(n, cls):
    return any(all(any(b[abs(l) - 1] == (l > 0) for l in c) for c in cls)
               for b in itertools.product((False, True), repeat=n))


def minimo_holguras(m, maxval=None):
    """Menor cantidad de enteros positivos cuyas sumas de subconjuntos, junto con una meta M, completan exactamente
    t = 1..m (M - t es suma de algún subconjunto) y no t = 0. Búsqueda exhaustiva con M = m."""
    maxval = maxval or m
    for s in range(0, m + 1):
        for H in itertools.combinations_with_replacement(range(1, maxval + 1), s):
            S = set(sumas(list(H)))
            if all(m - t in S for t in range(1, m + 1)) and m not in S:
                return s, H
    return None


def fig1(datos):
    fig, ax = plt.subplots(figsize=(7.6, 3.6))
    ms = list(range(1, 33))
    ax.step(ms, [len(holguras(m)) for m in ms], where="mid", color=NARANJA, label="holguras usadas ⌈log2 m⌉")
    ax.plot(ms, [len(holguras(m)) for m in ms], "o", color=NARANJA, ms=3)
    for m, (s, H) in datos.items():
        ax.scatter([m], [s], s=80, facecolor="none", edgecolor=AZUL, zorder=3)
    ax.scatter([], [], s=80, facecolor="none", edgecolor=AZUL, label="mínimo por búsqueda exhaustiva")
    ax.set_xlabel("m (literales de la cláusula)"); ax.set_ylabel("números de holgura")
    ax.set_title("Holguras por cláusula: ⌈log2 m⌉, y no se puede con menos", fontsize=10)
    ax.legend(fontsize=8); ax.grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_holguras.png"), dpi=130)
    plt.close(fig)


def fig2(si, no, fallos):
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    ax.bar(["satisfacibles", "insatisfacibles"], [si, no], color=[VERDE, GRIS])
    for i, v in enumerate((si, no)):
        ax.text(i, v + 3, str(v), ha="center", fontsize=9)
    ax.set_ylabel("fórmulas"); ax.set_ylim(0, max(si, no) * 1.2)
    ax.set_title(f"SAT con cláusulas de 1 a 7 literales contra suma de subconjuntos: {fallos} fallos", fontsize=10)
    ax.grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_comprobacion.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    for m in (1, 2, 3, 4, 5, 6, 7, 8, 9, 16, 17):
        H = holguras(m)
        print(f"m = {m}: holguras {H}; sumas posibles {sorted(sumas(H))}")
    bien = all(sorted(sumas(holguras(m))) == list(range(m)) for m in range(1, 200))
    print(f"para m = 1..199 las sumas de las holguras son exactamente 0..m-1: {bien}")
    datos = {}
    for m in range(1, 9):
        s, H = minimo_holguras(m)
        datos[m] = (s, H)
    print("mínimo de holguras por búsqueda exhaustiva (meta m, valores <= m): "
          + ", ".join(f"m = {m}: {s} {list(H)}" for m, (s, H) in datos.items()))
    print("⌈log2 m⌉ para m = 1..8: " + ", ".join(str(len(holguras(m))) for m in range(1, 9)))
    rng = random.Random(8)
    si = no = fallos = carry = 0
    nums_tot = []
    for i in range(300):
        n = rng.randint(2, 5)
        k = rng.randint(1, 5)
        cls = []
        for _ in range(k):
            m = rng.randint(1, min(7, 2 * n))
            lits = set()
            while len(lits) < m:
                v = rng.randint(1, n)
                lits.add(v if rng.random() < .5 else -v)
            cls.append(sorted(lits, key=abs))
        if i % 3 == 0:                      # un núcleo insatisfacible con cláusulas de largos distintos
            cls += rng.choice([[[1], [-1, 2], [-2]], [[1, 2], [1, -2], [-1, 2], [-1, -2]],
                               [[1, 2], [-1], [-2, 1]]])
            rng.shuffle(cls)
        vals, T, base, maxcol = a_suma(cls, n)
        carry += maxcol >= base
        c = cuenta(vals, T)
        s = satisfacible(n, cls)
        fallos += (c > 0) != s
        si += s; no += not s
        nums_tot.append(len(vals))
    print(f"300 fórmulas al azar con 2 a 5 variables y cláusulas de 1 a 7 literales ({si} satisfacibles, {no} no): "
          f"respuesta distinta en {fallos}; columnas que podrían acarrear: {carry}; números por instancia hasta "
          f"{max(nums_tot)}")
    cls = [[1, -2, 3, 4, -5], [-1, 2], [3]]
    vals, T, base, maxcol = a_suma(cls, 5)
    print(f"ejemplo (x1 ∨ ¬x2 ∨ x3 ∨ x4 ∨ ¬x5)(¬x1 ∨ x2)(x3): base {base}, holguras por cláusula "
          f"{[holguras(len(c)) for c in cls]}, metas {[len(c) for c in cls]}, columna más cargada {maxcol}; "
          f"subconjuntos que suman T: {cuenta(vals, T)}")
    fig1(datos)
    fig2(si, no, fallos)
    guardar_salida()
