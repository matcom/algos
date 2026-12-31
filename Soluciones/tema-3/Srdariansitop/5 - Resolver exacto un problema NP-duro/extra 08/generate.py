"""Ejercicio 8 (tema 3, clase 5): el esquema del teorema 4 para conjunto independiente con parámetro k.

- El paso que se rompe: en vertex cover, toda solución toca a u o a v en cada arista. En conjunto independiente
  no hay un conjunto acotado que toda solución toque: ejemplo de una arista {u, v} cuyo único independiente
  máximo evita a u y a v, y grafo sin aristas (ningún X con |X| <= n - k es tocado por todas las soluciones).
- Lo que sí vale: algún independiente de tamaño k toca N[v] (intercambio). Ramificar en N[v] da un árbol de
  hasta (grado + 1)^k nodos, que no está acotado por una función de k. Se mide en grafos densos al azar y se
  compara con C(n, k) (fuerza bruta) y con (Δ + 1)^k.
- La reducción (G, k) -> (G, n - k): el parámetro pasa a ser n - k. Números del teorema 4 aplicado así,
  2^(n - k), frente a C(n, k).
"""
import builtins
import itertools
import math
import os
import random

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
# Paleta: verde = en la solución, rojo = la arista / el conjunto que el esquema querría forzar,
# azul = ramificación en N[v], naranja = fuerza bruta C(n, k), gris = guías.
VERDE, ROJO, AZUL, NARANJA, GRIS = "#2e9e5b", "#d64545", "#2f6fdd", "#e08a1e", "#9aa5b1"


def vecinos(n, aristas):
    g = [0] * n
    for a, b in aristas:
        g[a] |= 1 << b
        g[b] |= 1 << a
    return g


def independientes_max(n, aristas):
    g = vecinos(n, aristas)
    ind = [S for S in range(1 << n) if all(not (g[x] & S) for x in range(n) if S >> x & 1)]
    a = max(bin(S).count("1") for S in ind)
    return a, [S for S in ind if bin(S).count("1") == a]


def ind_k(g, S, k, cuenta):
    """¿Hay un independiente de tamaño >= k dentro de S? Ramifica en N[v] con v de grado mínimo."""
    cuenta[0] += 1
    if k <= 0:
        return True
    if not S:
        return False
    v = min((x for x in range(len(g)) if S >> x & 1), key=lambda x: bin(g[x] & S).count("1"))
    N = (g[v] & S) | 1 << v
    while N:
        u = (N & -N).bit_length() - 1
        N &= N - 1
        if ind_k(g, S & ~(g[u] | 1 << u), k - 1, cuenta):
            return True
    return False


def bruta_k(n, aristas, k):
    g = vecinos(n, aristas)
    return any(all(not (g[x] & sum(1 << y for y in C)) for x in C) for C in itertools.combinations(range(n), k))


EJ = [(0, 1), (0, 2), (0, 3), (1, 4), (1, 5)]   # u = 0, v = 1, hojas a1 = 2, a2 = 3, b1 = 4, b2 = 5
NOMBRES = ["u", "v", "a1", "a2", "b1", "b2"]


def ejemplo():
    a, M = independientes_max(6, EJ)
    print("Ejemplo: arista {u, v} con dos hojas en cada extremo. Independiente máximo de tamaño", a, ":",
          [[NOMBRES[x] for x in range(6) if S >> x & 1] for S in M])
    print("  ¿algún independiente máximo contiene a u o a v?", any(S & 0b11 for S in M))
    # grafo sin aristas: para todo X con |X| <= n - k hay un independiente de tamaño k que lo evita
    n, k = 8, 3
    peor = max(len(X) for s in range(n + 1) for X in itertools.combinations(range(n), s)
               if all(set(C) & set(X) for C in itertools.combinations(range(n), k)))
    print("Grafo sin aristas, n = %d, k = %d: el menor X tocado por todo independiente de tamaño k tiene" % (n, k),
          min(len(X) for s in range(n + 1) for X in itertools.combinations(range(n), s)
              if all(set(C) & set(X) for C in itertools.combinations(range(n), k))), "vértices (= n - k + 1)")


def comprobar():
    rng = random.Random(0)
    malos = 0
    for _ in range(1500):
        n = rng.randint(1, 10)
        A = [(a, b) for a in range(n) for b in range(a + 1, n) if rng.random() < rng.choice([0.2, 0.5, 0.8])]
        g = vecinos(n, A)
        for k in range(0, 5):
            malos += ind_k(g, (1 << n) - 1, k, [0]) != bruta_k(n, A, k)
    print("Ramificar en N[v] contra la fuerza bruta, 1500 grafos con n <= 10, k = 0..4: fallos =", malos)


def medir():
    """Instancias con respuesta no (el árbol se recorre entero): p se elige para que el número esperado de
    independientes de tamaño k sea 1/2, y se descartan los grafos que sí tienen uno."""
    rng = random.Random(3)
    filas = []
    print("k | n | p | nodos ramificando en N[v] (peor de 5 instancias 'no') | C(n, k) | (Δ+1)^k del peor")
    for k in (3, 4):
        for n in range(10, 61, 10):
            q = (0.5 / math.comb(n, k)) ** (1 / math.comb(k, 2))
            pr = 1 - q
            peor, dpeor, hechas = 0, 0, 0
            while hechas < 5:
                A = [(a, b) for a in range(n) for b in range(a + 1, n) if rng.random() < pr]
                g = vecinos(n, A)
                c = [0]
                if ind_k(g, (1 << n) - 1, k, c):
                    continue
                hechas += 1
                if c[0] > peor:
                    peor = c[0]
                    dpeor = max(bin(x).count("1") for x in g)
            filas.append((k, n, peor, math.comb(n, k), (dpeor + 1) ** k))
            print("%d | %d | %.3f | %d | %d | %d" % (k, n, pr, peor, math.comb(n, k), (dpeor + 1) ** k))
    return filas


def reduccion():
    print("Reducción (G, k) -> (G, n - k): el teorema 4 aplicado al resultado cuesta 2^(n-k)(n+m)")
    for n, k in [(30, 3), (100, 5), (1000, 5)]:
        print("  n = %d, k = %d: parámetro de vertex cover n - k = %d; 2^(n-k) = %.3g; C(n, k) = %.3g; 2^k = %d" % (
            n, k, n - k, 2.0 ** (n - k), math.comb(n, k), 2 ** k))


def fig1():
    pos = {0: (0, 0), 1: (1.4, 0), 2: (-0.9, 0.8), 3: (-0.9, -0.8), 4: (2.3, 0.8), 5: (2.3, -0.8)}
    _, M = independientes_max(6, EJ)
    S = M[0]
    fig, axs = plt.subplots(1, 2, figsize=(11, 3.8))
    ax = axs[0]
    for a, b in EJ:
        col, lw = (ROJO, 3) if (a, b) == (0, 1) else ("black", 1.3)
        ax.plot([pos[a][0], pos[b][0]], [pos[a][1], pos[b][1]], color=col, lw=lw)
    for x, (px, py) in pos.items():
        en = S >> x & 1
        ax.scatter(px, py, s=650, fc="#d7f0df" if en else "white", ec=VERDE if en else "black", lw=2, zorder=3)
        ax.text(px, py, NOMBRES[x], ha="center", va="center", fontsize=10, zorder=4)
    ax.set_title("Independiente: el único máximo {a1, a2, b1, b2} (verde)\nno toca la arista {u, v} (rojo)",
                 fontsize=9.5)
    ax.set_aspect("equal")
    ax.set_xlim(-1.3, 2.7)
    ax.set_ylim(-1.25, 1.25)
    ax.axis("off")
    ax = axs[1]
    pos2 = {0: (0, 0), 1: (1.4, 0)}
    ax.plot([0, 1.4], [0, 0], color=ROJO, lw=3)
    for x, (px, py) in pos2.items():
        ax.scatter(px, py, s=650, fc="white", ec="black", lw=2, zorder=3)
        ax.text(px, py, NOMBRES[x], ha="center", va="center", fontsize=10, zorder=4)
    ax.text(0.7, -0.7, "vertex cover: todo cover contiene a u o a v\n(se ramifica en 2 y k baja en 1)",
            ha="center", fontsize=9.5)
    ax.text(0.7, 0.75, "independiente: algún máximo toca N[v],\npero |N[v]| = grado(v) + 1 no depende de k",
            ha="center", fontsize=9.5, color=AZUL)
    ax.set_xlim(-1.2, 2.6)
    ax.set_ylim(-1.2, 1.3)
    ax.axis("off")
    ax.set_title("El paso del teorema 4 que se rompe", fontsize=9.5)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_paso_que_se_rompe.png"), dpi=130)
    plt.close(fig)


def fig2(filas):
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.3))
    for ax, k in zip(axs, (3, 4)):
        fs = [f for f in filas if f[0] == k]
        ns = [f[1] for f in fs]
        ax.semilogy(ns, [f[2] for f in fs], "o-", color=AZUL, label="ramificar en N[v] (peor de 5, respuesta no)")
        ax.semilogy(ns, [f[3] for f in fs], "s--", color=NARANJA, label="C(n, k)")
        ax.semilogy(ns, [f[4] for f in fs], ":", color=GRIS, label="(Δ + 1)^k")
        ax.semilogy(ns, [2 ** (n - k) for n in ns], "-", color=ROJO, lw=1, label="2^(n - k) (teorema 4 tras la reducción)")
        ax.axhline(2 ** k, color=VERDE, lw=1, label="2^k")
        ax.set_title("k = %d, grafos densos al azar sin independiente de tamaño k" % k, fontsize=10)
        ax.set_xlabel("n")
        ax.grid(alpha=0.3, which="both")
        ax.legend(fontsize=8)
    axs[0].set_ylabel("nodos")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_crecimiento_en_n.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    ejemplo()
    comprobar()
    filas = medir()
    reduccion()
    fig1()
    fig2(filas)
    guardar_salida()
