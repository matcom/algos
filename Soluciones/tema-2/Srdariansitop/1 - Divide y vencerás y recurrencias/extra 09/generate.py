"""Ejercicio 9 (tema 2, clase 1): el k-ésimo menor de la unión de dos arreglos ordenados.

`kesimo(A, B, k)` devuelve sorted(A + B)[k] (k = 0 es el mínimo, como en la §8) con
a lo sumo ceil(log2(k+1)) + 1 comparaciones entre elementos. En cada paso compara
A[i-1] con B[j-1], i = j = floor(t/2) (t = k + 1, recortados al largo que queda), y
descarta los i (o j) primeros del lado menor. Se compara contra sorted en forma
exhaustiva y al azar, y se cuenta el número de comparaciones.
"""
import functools
import itertools
import math
import os
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

print = functools.partial(print, flush=True)
OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: azul = A, naranja = B, gris = descartado, rojo = los dos comparados,
# verde = la respuesta.
AZUL, NARANJA, GRIS, ROJO, VERDE = "#2f6fdd", "#e08a1e", "#c9d0d6", "#d64545", "#2e9e5b"

A_EJ = [1, 4, 7, 9, 12, 15, 20, 22]
B_EJ = [2, 3, 8, 10, 11, 16, 18, 25]
K_EJ = 10


def kesimo(A, B, k, cuenta=None, traza=None):
    """sorted(A + B)[k], con A y B ordenadas. Sin copiar: a y b son los descartados."""
    assert 0 <= k < len(A) + len(B)
    a = b = 0
    t = k + 1                                # se busca el t-ésimo (contando desde 1) de lo que queda
    while True:
        if a == len(A):
            if traza is not None:
                traza.append(("fin", a, b, t, None, None, B[b + t - 1]))
            return B[b + t - 1]
        if b == len(B):
            if traza is not None:
                traza.append(("fin", a, b, t, None, None, A[a + t - 1]))
            return A[a + t - 1]
        if t == 1:
            if cuenta is not None:
                cuenta[0] += 1
            r = A[a] if A[a] <= B[b] else B[b]
            if traza is not None:
                traza.append(("min", a, b, t, 1, 1, r))
            return r
        i = min(len(A) - a, t // 2)
        j = min(len(B) - b, t // 2)
        if cuenta is not None:
            cuenta[0] += 1
        if A[a + i - 1] <= B[b + j - 1]:     # empate: se descarta del lado de A
            if traza is not None:
                traza.append(("A", a, b, t, i, j, None))
            a += i
            t -= i
        else:
            if traza is not None:
                traza.append(("B", a, b, t, i, j, None))
            b += j
            t -= j


def cota(k):
    """La cota demostrada: ceil(log2(k + 1)) + 1 comparaciones."""
    return math.ceil(math.log2(k + 1)) + 1


# ----------------------------------------------------------------------------
# Comprobaciones
# ----------------------------------------------------------------------------
def comprobar():
    # exhaustivo: todas las listas ordenadas con valores en {0..3} de largo <= 5 (con repetidos)
    total = 0
    peor = 0
    for la in range(0, 6):
        for lb in range(0, 6):
            if la + lb == 0:
                continue
            for A in itertools.combinations_with_replacement(range(4), la):
                for B in itertools.combinations_with_replacement(range(4), lb):
                    S = sorted(A + B)
                    for k in range(la + lb):
                        c = [0]
                        assert kesimo(list(A), list(B), k, c) == S[k]
                        assert c[0] <= cota(k)
                        total += 1
    print(f"exhaustivo (largos 0..5, valores 0..3, todos los k): {total} casos, "
          f"igual que sorted y dentro de la cota")
    rng = random.Random(9)
    for _ in range(20000):
        n = rng.randint(1, 300)
        m = rng.randint(0, 300)
        A = sorted(rng.randrange(rng.choice([5, 1000, 10 ** 9])) for _ in range(n))
        B = sorted(rng.randrange(rng.choice([5, 1000, 10 ** 9])) for _ in range(m))
        k = rng.randrange(n + m)
        c = [0]
        assert kesimo(A, B, k, c) == sorted(A + B)[k]
        assert c[0] <= cota(k)
    print("20000 pares al azar (largos distintos, con repetidos): igual que sorted y dentro de la cota")

    # el peor caso exacto con dos arreglos de largo n: máximo sobre k y sobre entradas
    # (distintos: todas las intercalaciones de A y B, para n chico)
    print(f"{'n':>3} {'peor (todas las intercalaciones, todos los k)':>46} "
          f"{'ceil(log2 2n) + 1':>18} {'peor con k = n-1':>17} {'ceil(log2 2n)':>14}")
    filas = []
    for n in range(1, 8):
        peor = 0
        peor_mediana = 0
        for pos in itertools.combinations(range(2 * n), n):   # posiciones de A en la unión
            s = set(pos)
            A = [v for v in range(2 * n) if v in s]
            B = [v for v in range(2 * n) if v not in s]
            for k in range(2 * n):
                c = [0]
                kesimo(A, B, k, c)
                peor = max(peor, c[0])
                if k == n - 1:
                    peor_mediana = max(peor_mediana, c[0])
        filas.append((n, peor, peor_mediana))
        print(f"{n:>3} {peor:>46} {cota(2 * n - 1):>18} {peor_mediana:>17} "
              f"{math.ceil(math.log2(2 * n)):>14}")
    return filas


def ejemplo():
    traza = []
    c = [0]
    r = kesimo(A_EJ, B_EJ, K_EJ, c, traza)
    print(f"A = {A_EJ}\nB = {B_EJ}\nk = {K_EJ}: sorted(A + B)[{K_EJ}] = {sorted(A_EJ + B_EJ)[K_EJ]}, "
          f"kesimo = {r}, comparaciones = {c[0]}, cota = {cota(K_EJ)}")
    for paso, (tipo, a, b, t, i, j, res) in enumerate(traza, 1):
        if tipo in ("A", "B"):
            x, y = A_EJ[a + i - 1], B_EJ[b + j - 1]
            print(f"  paso {paso}: t = {t}, i = {i}, j = {j}: A[{a + i - 1}] = {x} vs B[{b + j - 1}] = {y}"
                  f" -> descarta {i if tipo == 'A' else j} de {tipo}; t pasa a {t - (i if tipo == 'A' else j)}")
        elif tipo == "min":
            print(f"  paso {paso}: t = 1: min(A[{a}] = {A_EJ[a]}, B[{b}] = {B_EJ[b]}) = {res}")
        else:
            print(f"  paso {paso}: un arreglo se vació; respuesta {res}")
    return traza


def por_k():
    """Comparaciones en el peor caso para cada k, n = 64, sobre entradas al azar y extremas."""
    n = 64
    rng = random.Random(4)
    peor = [0] * (2 * n)
    for _ in range(300):
        pos = set(rng.sample(range(2 * n), n))
        A = [v for v in range(2 * n) if v in pos]
        B = [v for v in range(2 * n) if v not in pos]
        for k in range(2 * n):
            c = [0]
            kesimo(A, B, k, c)
            peor[k] = max(peor[k], c[0])
    for A, B in [(list(range(0, 2 * n, 2)), list(range(1, 2 * n, 2))),
                 (list(range(n)), list(range(n, 2 * n))), (list(range(n, 2 * n)), list(range(n)))]:
        for k in range(2 * n):
            c = [0]
            kesimo(A, B, k, c)
            peor[k] = max(peor[k], c[0])
    print(f"n = 64: máximo observado de comparaciones sobre todos los k = {max(peor)}; "
          f"cota para k = 127: {cota(127)}")
    return n, peor


# ----------------------------------------------------------------------------
# Figuras
# ----------------------------------------------------------------------------
def dibujar(ax, a, b, t, i=None, j=None, tipo=None, res=None, titulo=""):
    ax.clear()
    ax.set_xlim(-1.6, len(A_EJ) + 0.2)
    ax.set_ylim(-1.4, 2.6)
    ax.axis("off")
    ax.text(-1.4, 1.5, "A", fontsize=14, color=AZUL, weight="bold", va="center")
    ax.text(-1.4, 0.0, "B", fontsize=14, color=NARANJA, weight="bold", va="center")
    for arr, y, base, off, w in ((A_EJ, 1.5, AZUL, a, i), (B_EJ, 0.0, NARANJA, b, j)):
        for p, v in enumerate(arr):
            col = GRIS if p < off else base
            if w is not None and tipo in ("A", "B") and p == off + w - 1:
                col = ROJO
            if res is not None and v == res and p >= off:
                col = VERDE
            ax.add_patch(plt.Rectangle((p - 0.42, y - 0.42), 0.84, 0.84, color=col))
            ax.text(p, y, str(v), ha="center", va="center", color="white", fontsize=12)
            ax.text(p, y - 0.62, str(p), ha="center", fontsize=7, color="#777")
    ax.set_title(titulo, fontsize=10)


def fig1(traza):
    """GIF de la traza del ejemplo."""
    fig, ax = plt.subplots(figsize=(10, 4.4))
    cuadros = []
    for paso, (tipo, a, b, t, i, j, res) in enumerate(traza, 1):
        if tipo in ("A", "B"):
            x, y = A_EJ[a + i - 1], B_EJ[b + j - 1]
            quita = i if tipo == "A" else j
            txt = (f"paso {paso}: buscamos el {t}-ésimo de lo que queda; i = j = ⌊{t}/2⌋ (recortado) "
                   f"→ A[{a + i - 1}] = {x} {'≤' if tipo == 'A' else '>'} B[{b + j - 1}] = {y}\n"
                   f"se descartan los {quita} primeros que quedan de {tipo}; t pasa a {t - quita}")
            cuadros.append((a, b, t, i, j, tipo, None, txt))
        else:
            txt = (f"paso {paso}: t = 1 → la respuesta es min(A[{a}], B[{b}]) = {res}"
                   if tipo == "min" else f"paso {paso}: un arreglo se vació → respuesta {res}")
            cuadros.append((a, b, t, None, None, tipo, res, txt))
    cuadros.insert(0, (0, 0, K_EJ + 1, None, None, None, None,
                       f"Buscamos sorted(A + B)[{K_EJ}], el {K_EJ + 1}-ésimo menor de los 16"))

    def frame(q):
        a, b, t, i, j, tipo, res, txt = cuadros[q]
        dibujar(ax, a, b, t, i, j, tipo, res, txt)
        return []

    anim = FuncAnimation(fig, frame, frames=len(cuadros))
    anim.save(os.path.join(OUT, "fig1_traza.gif"), writer=PillowWriter(fps=0.6), dpi=80)
    plt.close(fig)


def fig2():
    """El lema del descarte: por qué A[0..i-1] no puede contener al t-ésimo."""
    fig, ax = plt.subplots(figsize=(11, 4.6))
    ax.axis("off")
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 4.6)
    i = j = 4
    for p in range(8):
        col = ROJO if p == i - 1 else (AZUL if p < i - 1 else "#9dbbf0")
        ax.add_patch(plt.Rectangle((1 + p, 3), 0.85, 0.7, color=col))
        ax.text(1.42 + p, 3.35, f"A[{p}]" if p != i - 1 else "A[i−1]", ha="center", va="center",
                color="white", fontsize=9)
        col = ROJO if p == j - 1 else (NARANJA if p < j - 1 else "#f2c58f")
        ax.add_patch(plt.Rectangle((1 + p, 1.8), 0.85, 0.7, color=col))
        ax.text(1.42 + p, 2.15, f"B[{p}]" if p != j - 1 else "B[j−1]", ha="center", va="center",
                color="white", fontsize=9)
    ax.annotate("", xy=(4.4, 2.55), xytext=(4.4, 2.95), arrowprops=dict(arrowstyle="-", color="black"))
    ax.text(5.0, 2.72, "A[i−1] ≤ B[j−1]", fontsize=10)
    ax.text(0.2, 1.1, "Antes de A[i−1] (desempatando a favor de A) solo pueden ir: los i−1 de A a su izquierda,\n"
                      "y elementos de B que van antes de B[j−1], es decir, a lo sumo j−1.  "
                      "Entonces rango(A[i−1]) ≤ i + j − 2 ≤ t − 2,", fontsize=10)
    ax.text(0.2, 0.35, "así que A[0], …, A[i−1] están todos antes del t-ésimo: se pueden descartar, "
                       "y se busca el (t − i)-ésimo de lo que queda.", fontsize=10)
    ax.set_title("El lema del descarte (i = j = ⌊t/2⌋ si alcanzan)", fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_lema_del_descarte.png"), dpi=130)
    plt.close(fig)


def fig3(n, peor, filas):
    fig, axs = plt.subplots(1, 2, figsize=(13, 4.6))
    ks = list(range(2 * n))
    axs[0].step(ks, peor, where="mid", color=AZUL, label="máximo observado")
    axs[0].plot(ks, [cota(k) for k in ks], color=ROJO, ls="--", label="cota ⌈log₂(k+1)⌉ + 1")
    axs[0].set_xlabel("k")
    axs[0].set_ylabel("comparaciones")
    axs[0].set_title(f"n = {n}: comparaciones según k (300 entradas al azar y 3 extremas)")
    axs[0].legend()
    ns = [f[0] for f in filas]
    axs[1].plot(ns, [f[1] for f in filas], "o-", color=AZUL, label="peor caso exacto (todo k)")
    axs[1].plot(ns, [cota(2 * x - 1) for x in ns], "--", color=ROJO, label="cota ⌈log₂ 2n⌉ + 1")
    axs[1].plot(ns, [f[2] for f in filas], "s-", color=VERDE, label="peor caso exacto con k = n−1")
    axs[1].plot(ns, [math.ceil(math.log2(2 * x)) for x in ns], ":", color="black",
                label="cota mínima ⌈log₂ 2n⌉ (k = n−1)")
    axs[1].set_xlabel("n")
    axs[1].set_ylabel("comparaciones")
    axs[1].set_title("Peor caso sobre todas las intercalaciones, n ≤ 7")
    axs[1].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_comparaciones.png"), dpi=130)
    plt.close(fig)


def fig4():
    """La recurrencia: t en cada paso para el peor k de varios n."""
    fig, ax = plt.subplots(figsize=(9, 4.6))
    rng = random.Random(2)
    for n, col in ((16, AZUL), (256, NARANJA), (4096, VERDE)):
        A = list(range(0, 2 * n, 2))
        B = list(range(1, 2 * n, 2))
        k = n - 1
        traza = []
        kesimo(A, B, k, [0], traza)
        ts = [s[3] for s in traza]
        ax.semilogy(range(len(ts)), ts, "o-", color=col, label=f"n = {n}, k = n − 1", base=2)
    ax.set_xlabel("paso (una comparación por paso)")
    ax.set_ylabel("t: el rango que se busca en lo que queda")
    ax.set_title("t pasa a ⌈t/2⌉ en cada comparación: C(t) = C(⌈t/2⌉) + 1")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig4_recurrencia.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    filas = comprobar()
    traza = ejemplo()
    n, peor = por_k()
    fig1(traza)
    fig2()
    fig3(n, peor, filas)
    fig4()
