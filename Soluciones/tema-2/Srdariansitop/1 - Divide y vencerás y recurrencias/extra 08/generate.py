"""Ejercicio 8 (tema 2, clase 1): contar inversiones en O(n log n).

`contar` es mergesort que, al mezclar, suma len(L) - i cada vez que sale un elemento
de la mitad derecha. Se compara contra la fuerza bruta O(n^2) en todas las
permutaciones (y listas con repetidos) chicas y en miles de listas al azar, se traza
la mezcla del ejemplo y se mide el costo contra n log n.
"""
import functools
import itertools
import math
import os
import random
import sys
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

print = functools.partial(print, flush=True)
OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: azul = mitad izquierda, naranja = mitad derecha, rojo = inversión que cruza,
# verde = ya mezclado, gris = sin usar.
AZUL, NARANJA, ROJO, VERDE, GRIS = "#2f6fdd", "#e08a1e", "#d64545", "#2e9e5b", "#b8c0c8"

EJEMPLO = [5, 2, 8, 3, 6, 3, 7, 1]


# ----------------------------------------------------------------------------
# Algoritmo
# ----------------------------------------------------------------------------
def mezclar(L, R, traza=None):
    """Mezcla L y R ordenadas; devuelve (mezcla, inversiones que cruzan)."""
    S, i, j, cruzan = [], 0, 0, 0
    while i < len(L) and j < len(R):
        if L[i] <= R[j]:                 # empate: sale el de la izquierda, no es inversión
            S.append(L[i])
            if traza is not None:
                traza.append(("L", i, j, 0, cruzan))
            i += 1
        else:                            # R[j] < L[i] <= L[i+1] <= ...: cruza con len(L) - i
            S.append(R[j])
            cruzan += len(L) - i
            if traza is not None:
                traza.append(("R", i, j, len(L) - i, cruzan))
            j += 1
    if traza is not None:
        for k in range(i, len(L)):
            traza.append(("L", k, j, 0, cruzan))
        for k in range(j, len(R)):
            traza.append(("R", len(L), k, 0, cruzan))
    S += L[i:] + R[j:]
    return S, cruzan


def contar(A, nodos=None, prof=0):
    """Devuelve (A ordenada, inversiones de A)."""
    if len(A) <= 1:
        if nodos is not None:
            nodos.append((prof, list(A), 0, 0))
        return list(A), 0
    m = len(A) // 2
    L, a = contar(A[:m], nodos, prof + 1)
    R, b = contar(A[m:], nodos, prof + 1)
    S, c = mezclar(L, R)
    if nodos is not None:
        nodos.append((prof, list(A), c, a + b + c))
    return S, a + b + c


def bruta(A):
    return sum(1 for i in range(len(A)) for j in range(i + 1, len(A)) if A[i] > A[j])


def cruzan_bruta(L0, R0):
    return sum(1 for x in L0 for y in R0 if x > y)


# ----------------------------------------------------------------------------
# Comprobaciones
# ----------------------------------------------------------------------------
def comprobar():
    total = 0
    for n in range(0, 8):
        for p in itertools.permutations(range(n)):
            assert contar(list(p))[1] == bruta(p)
            total += 1
    print(f"todas las permutaciones de largo 0..7: {total} listas, igual que la fuerza bruta")
    total = 0
    for n in range(0, 7):
        for p in itertools.product(range(3), repeat=n):
            assert contar(list(p))[1] == bruta(p)
            total += 1
    print(f"todas las listas de largo 0..6 con valores en {{0,1,2}}: {total}, igual que la fuerza bruta")
    rng = random.Random(8)
    for _ in range(3000):
        n = rng.randint(0, 200)
        A = [rng.randrange(rng.choice([3, 20, 10 ** 6])) for _ in range(n)]
        S, c = contar(A)
        assert S == sorted(A) and c == bruta(A)
    print("3000 listas al azar con repetidos (n <= 200): igual que la fuerza bruta y sorted")
    # el lema de la mezcla, por separado: cualquier par de listas ordenadas
    for _ in range(3000):
        L = sorted(rng.randrange(10) for _ in range(rng.randint(0, 12)))
        R = sorted(rng.randrange(10) for _ in range(rng.randint(0, 12)))
        assert mezclar(L, R)[1] == cruzan_bruta(L, R)
    print("3000 pares de listas ordenadas: mezclar cuenta exactamente los pares x > y")
    # casos extremos: n(n-1)/2 en la lista al revés, 0 en la ordenada
    for n in [1, 2, 10, 1000]:
        assert contar(list(range(n, 0, -1)))[1] == n * (n - 1) // 2
        assert contar(list(range(n)))[1] == 0
    print("al revés: n(n-1)/2; ordenada: 0 (n = 1, 2, 10, 1000)")
    # con < en lugar de <=, los empates se cuentan como inversiones
    A = [1, 1]
    print(f"[1, 1]: inversiones = {contar(A)[1]}")


def ejemplo():
    A = EJEMPLO
    S, c = contar(A)
    print(f"ejemplo {A}: inversiones = {c} (fuerza bruta {bruta(A)}), ordenado {S}")
    pares = [(i, j) for i in range(len(A)) for j in range(i + 1, len(A)) if A[i] > A[j]]
    print("pares (i, j) con A[i] > A[j]:", pares)
    nodos = []
    contar(A, nodos)
    for prof, B, cz, tot in sorted(nodos, key=lambda t: t[0]):
        if len(B) > 1:
            print(f"  nivel {prof}: {B}  cruzan = {cz}, total del subarreglo = {tot}")
    L, R = sorted(A[:4]), sorted(A[4:])
    traza = []
    Sm, cm = mezclar(L, R, traza)
    print(f"mezcla de la raíz: L = {L}, R = {R}")
    for k, (lado, i, j, suma, acum) in enumerate(traza):
        x = L[i] if lado == "L" else R[j]
        print(f"  paso {k + 1}: sale {x} de {'L' if lado == 'L' else 'R'}"
              + (f", quedan {suma} en L mayores que él: +{suma}" if lado == "R" else "")
              + f"  (acumulado {acum})")
    print(f"cruzan en la raíz: {cm}; pares cruzados por fuerza bruta: "
          f"{cruzan_bruta(A[:4], A[4:])}")
    return nodos, traza, L, R


def medir():
    rng = random.Random(1)
    filas = []
    for n in [2 ** k for k in range(10, 18)]:
        A = [rng.random() for _ in range(n)]
        mejor = float("inf")
        for _ in range(3):
            t = time.perf_counter()
            contar(A)
            mejor = min(mejor, time.perf_counter() - t)
        filas.append((n, mejor))
    print(f"{'n':>7} {'segundos':>9} {'µs / (n log2 n)':>16}")
    for n, s in filas:
        print(f"{n:>7} {s:>9.4f} {s / (n * math.log2(n)) * 1e6:>16.3f}")
    return filas


# ----------------------------------------------------------------------------
# Figuras
# ----------------------------------------------------------------------------
def fig1():
    A = EJEMPLO
    fig, ax = plt.subplots(figsize=(11, 4.4))
    n = len(A)
    m = n // 2
    for i, v in enumerate(A):
        col = AZUL if i < m else NARANJA
        ax.add_patch(plt.Rectangle((i - 0.4, -0.4), 0.8, 0.8, color=col))
        ax.text(i, 0, str(v), ha="center", va="center", color="white", fontsize=14, weight="bold")
        ax.text(i, -0.7, f"i={i}", ha="center", fontsize=9, color="#555")
    k = 0
    for i in range(n):
        for j in range(i + 1, n):
            if A[i] > A[j]:
                cruza = i < m <= j
                h = 0.5 + 0.18 * (j - i)
                xs = [i, (i + j) / 2, j]
                t = [k / 100 for k in range(101)]
                ax.plot([i + (j - i) * s for s in t], [0.45 + h * 4 * s * (1 - s) for s in t],
                        color=ROJO if cruza else "#555", lw=1.6 if cruza else 1.1,
                        ls="-" if cruza else "--")
                k += 1
    ax.axvline(m - 0.5, color="#444", ls=":")
    ax.text(m - 0.5, 2.25, "corte", ha="center", fontsize=9)
    ax.set_xlim(-0.8, n - 0.2)
    ax.set_ylim(-1.0, 2.4)
    ax.axis("off")
    c = bruta(A)
    cz = cruzan_bruta(A[:m], A[m:])
    ax.set_title(f"A = {A}: {c} inversiones. Rojas: las {cz} que cruzan el corte; "
                 f"punteadas: las {c - cz} dentro de una mitad", fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_inversiones_del_ejemplo.png"), dpi=130)
    plt.close(fig)


def fig2(nodos):
    """Árbol de recursión del ejemplo con los conteos de cada nodo."""
    fig, ax = plt.subplots(figsize=(12, 5.4))
    por_nivel = {}
    for prof, B, cz, tot in nodos:
        por_nivel.setdefault(prof, []).append((B, cz, tot))
    # los nodos se agregaron en postorden: dentro de un nivel, de izquierda a derecha
    H = max(por_nivel)
    for prof, lista in por_nivel.items():
        k = len(lista)
        for idx, (B, cz, tot) in enumerate(lista):
            x = (idx + 0.5) / k
            y = H - prof
            ax.text(x, y + 0.12, "[" + ", ".join(map(str, B)) + "]", ha="center", va="center",
                    fontsize=10, bbox=dict(boxstyle="round", fc="#eef3fb", ec=AZUL))
            if len(B) > 1:
                ax.text(x, y - 0.22, f"cruzan {cz} · total {tot}", ha="center", fontsize=8.5,
                        color=ROJO)
            if prof > 0:
                px = (idx // 2 + 0.5) / len(por_nivel[prof - 1])
                ax.plot([x, px], [y + 0.3, y + 0.66], color="#aaa", lw=0.8, zorder=0)
    ax.set_xlim(0, 1)
    ax.set_ylim(-0.5, H + 0.5)
    ax.axis("off")
    ax.set_title("El árbol de recursión de contar(A): cada nodo suma las de sus dos hijos "
                 "más las que cruzan su corte", fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_arbol_de_recursion.png"), dpi=130)
    plt.close(fig)


def fig3(traza, L, R):
    """GIF: la mezcla de la raíz, un elemento por fotograma."""
    fig, ax = plt.subplots(figsize=(10, 4.6))
    S = []

    def frame(t):
        ax.clear()
        ax.set_xlim(-1.5, 8.5)
        ax.set_ylim(-2.6, 2.2)
        ax.axis("off")
        salidos_L = {s[1] for s in traza[:t] if s[0] == "L"}
        salidos_R = {s[2] for s in traza[:t] if s[0] == "R"}
        if t < len(traza):
            lado, i, j, suma, acum = traza[t]
        else:
            lado, i, j, suma, acum = None, len(L), len(R), 0, traza[-1][4]
        ax.text(-1.4, 1.2, "L", fontsize=13, color=AZUL, weight="bold", va="center")
        ax.text(-1.4, 0.0, "R", fontsize=13, color=NARANJA, weight="bold", va="center")
        ax.text(-1.4, -1.6, "S", fontsize=13, color=VERDE, weight="bold", va="center")
        for k, v in enumerate(L):
            col = GRIS if k in salidos_L else AZUL
            if lado == "R" and k >= i:
                col = ROJO
            ax.add_patch(plt.Rectangle((k - 0.4, 0.8), 0.8, 0.8, color=col))
            ax.text(k, 1.2, str(v), ha="center", va="center", color="white", fontsize=13)
        for k, v in enumerate(R):
            col = GRIS if k in salidos_R else NARANJA
            ax.add_patch(plt.Rectangle((k - 0.4, -0.4), 0.8, 0.8, color=col,
                                       ec="black" if (lado == "R" and k == j) else None, lw=2))
            ax.text(k, 0, str(v), ha="center", va="center", color="white", fontsize=13)
        merged = []
        for s in traza[:t]:
            merged.append(L[s[1]] if s[0] == "L" else R[s[2]])
        for k, v in enumerate(merged):
            ax.add_patch(plt.Rectangle((k - 0.4, -2.0), 0.8, 0.8, color=VERDE))
            ax.text(k, -1.6, str(v), ha="center", va="center", color="white", fontsize=13)
        if lado == "L":
            msg = f"sale L[{i}] = {L[i]} (≤ R[{j}]" + (f" = {R[j]}" if j < len(R) else "") + "): no suma nada"
        elif lado == "R":
            msg = (f"sale R[{j}] = {R[j]} < L[{i}]" + (f" = {L[i]}" if i < len(L) else "")
                   + f": los {suma} que quedan en L (rojos) son mayores → +{suma}")
        else:
            msg = "mezcla terminada"
        ax.set_title(f"Mezcla de la raíz.  {msg}\ninversiones que cruzan, acumuladas: {acum}",
                     fontsize=10)
        return []

    anim = FuncAnimation(fig, frame, frames=len(traza) + 1)
    anim.save(os.path.join(OUT, "fig3_traza_mezcla.gif"), writer=PillowWriter(fps=0.8), dpi=80)
    plt.close(fig)


def fig4(filas):
    fig, axs = plt.subplots(1, 2, figsize=(13, 4.6))
    rng = random.Random(3)
    ns, inv = [], []
    for _ in range(400):
        n = rng.randint(2, 60)
        A = [rng.randrange(rng.choice([4, 1000])) for _ in range(n)]
        ns.append(bruta(A))
        inv.append(contar(A)[1])
    axs[0].scatter(ns, inv, s=12, color=AZUL, alpha=.6)
    mx = max(ns)
    axs[0].plot([0, mx], [0, mx], color=ROJO, lw=1)
    axs[0].set_xlabel("fuerza bruta O(n²)")
    axs[0].set_ylabel("contar (mergesort)")
    axs[0].set_title("400 listas al azar con repetidos: todas sobre la diagonal")
    n_, s_ = zip(*filas)
    axs[1].semilogx(n_, [s / (n * math.log2(n)) * 1e6 for n, s in filas], "o-", color=VERDE, base=2)
    axs[1].set_ylim(0, max(s / (n * math.log2(n)) * 1e6 for n, s in filas) * 1.5)
    axs[1].set_xlabel("n")
    axs[1].set_ylabel("µs / (n log₂ n)")
    axs[1].set_title("Tiempo de contar dividido por n log₂ n: se queda casi quieto")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig4_comprobacion_y_costo.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    comprobar()
    nodos, traza, L, R = ejemplo()
    filas = medir()
    fig1()
    fig2(nodos)
    fig3(traza, L, R)
    fig4(filas)
