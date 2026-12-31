"""Ejercicio 8 (tema 3, clase 8): k-center sin PTAS, k-center exacto con k fijo, makespan con m fijo.

- (a) Reducción del teorema 7 del capítulo 21: grafo -> métrica 1/2. OPT = 1 si hay conjunto dominante de tamaño
  <= k, y 2 si no. Se comprueba en grafos chicos, y se mide el más lejano (razón 2) en esas entradas.
- (b) k_center_exacto: prueba los C(n, k) subconjuntos; coincide con radio_optimo del capítulo; operaciones
  contadas contra n^(k+1).
- (c) Makespan con m = 2 es PARTICIÓN: se cuentan soluciones candidatas C(n, k) (k-center) contra m^n (makespan).
"""
import builtins
import itertools
import math
import os
import random
import time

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
# Paleta: azul = k-center (subconjuntos de k centros), naranja = makespan (asignaciones m^n), gris = referencias.
AZUL, NARANJA, GRIS = "#2f6fdd", "#e08a1e", "#9aa5b1"


# del capítulo 21, §8
def mas_lejano(P, k):
    C = [0]
    while len(C) < k:
        C.append(max(range(len(P)), key=lambda j: min(math.dist(P[j], P[c]) for c in C)))
    return C


def radio(P, C):
    return max(min(math.dist(p, P[c]) for c in C) for p in P)


def radio_optimo(P, k):
    return min(radio(P, S) for S in itertools.combinations(range(len(P)), k))


# versiones sobre una matriz de distancias (para la métrica 1/2)
def radio_d(d, C):
    return max(min(d[p][c] for c in C) for p in range(len(d)))


def k_center_exacto(d, k):
    """Exacto para k fijo: los C(n, k) conjuntos de centros, cada uno evaluado en O(nk)."""
    n = len(d)
    mejor, arg, ops = math.inf, None, 0
    for C in itertools.combinations(range(n), k):
        r = radio_d(d, C)
        ops += n * k
        if r < mejor:
            mejor, arg = r, C
    return mejor, arg, ops


def mas_lejano_d(d, k):
    C = [0]
    while len(C) < k:
        C.append(max(range(len(d)), key=lambda j: min(d[j][c] for c in C)))
    return C


def dominante(ady, n, k):
    for r in range(1, k + 1):
        for D in itertools.combinations(range(n), r):
            cub = set(D)
            for u in D:
                cub |= ady[u]
            if len(cub) == n:
                return True
    return False


if __name__ == "__main__":
    rng = random.Random(8)
    # (a)
    coinc = total = mas2 = 0
    for _ in range(300):
        n = rng.randint(4, 10)
        ady = [set() for _ in range(n)]
        for a, b in itertools.combinations(range(n), 2):
            if rng.random() < 0.3:
                ady[a].add(b)
                ady[b].add(a)
        k = rng.randint(1, max(1, n // 3))
        d = [[0 if u == v else (1 if v in ady[u] else 2) for v in range(n)] for u in range(n)]
        opt, _, _ = k_center_exacto(d, k)
        dom = dominante(ady, n, k)
        coinc += (opt <= 1) == dom
        total += 1
        if dom:
            mas2 += radio_d(d, mas_lejano_d(d, k)) == 2
    print("(a) 300 grafos: 'OPT <= 1' == 'hay dominante de tamaño <= k' en %d; en los que lo hay, el más lejano "
          "devolvió radio 2 (razón 2) en %d" % (coinc, mas2))

    # (b)
    malos = 0
    for _ in range(100):
        n = rng.randint(3, 10)
        P = [(rng.random(), rng.random()) for _ in range(n)]
        k = rng.randint(1, min(3, n))
        d = [[math.dist(a, b) for b in P] for a in P]
        malos += abs(k_center_exacto(d, k)[0] - radio_optimo(P, k)) > 1e-12
    print("(b) 100 instancias en el plano: k_center_exacto == radio_optimo del capítulo, fallos %d" % malos)
    medidas = {}
    for k in [1, 2, 3]:
        fila = []
        for n in [10, 20, 40, 80]:
            P = [(rng.random(), rng.random()) for _ in range(n)]
            d = [[math.dist(a, b) for b in P] for a in P]
            t0 = time.perf_counter()
            _, _, ops = k_center_exacto(d, k)
            t = time.perf_counter() - t0
            fila.append((n, ops, t))
        medidas[k] = fila
        (n1, o1, _), (n2, o2, _) = fila[1], fila[-1]
        print("    k = %d: operaciones %s; pendiente log-log entre n = 20 y 80: %.2f (k + 1 = %d)" % (
            k, [o for _, o, _ in fila], math.log(o2 / o1) / math.log(n2 / n1), k + 1))

    # (c)
    for n in [10, 20, 40]:
        print("(c) n = %d: k-center con k = 3 prueba C(n,3) = %d conjuntos; makespan con m = 2 tiene 2^n = %d "
              "asignaciones (2^(n-1) = %d sin simetría)" % (n, math.comb(n, 3), 2 ** n, 2 ** (n - 1)))
    a = [3, 1, 1, 2, 2, 1]
    mk = min(max(sum(x for x, b in zip(a, bits) if b), sum(x for x, b in zip(a, bits) if not b))
             for bits in itertools.product([0, 1], repeat=len(a)))
    hay = any(2 * sum(S) == sum(a) for r in range(len(a) + 1) for S in itertools.combinations(a, r))
    print("    PARTICIÓN %s (suma %d): hay partición = %s; makespan óptimo con m = 2 = %d = suma/2: %s" % (
        a, sum(a), hay, mk, 2 * mk == sum(a)))
    iguales = 0
    for _ in range(200):
        a = [rng.randint(1, 20) for _ in range(rng.randint(2, 10))]
        mk = min(max(sum(x for x, b in zip(a, bits) if b), sum(x for x, b in zip(a, bits) if not b))
                 for bits in itertools.product([0, 1], repeat=len(a)))
        hay = any(2 * sum(S) == sum(a) for r in range(len(a) + 1) for S in itertools.combinations(a, r))
        iguales += hay == (2 * mk == sum(a))
    print("    200 instancias aleatorias: 'hay partición' == 'makespan óptimo con m = 2 es suma/2' en %d" % iguales)

    fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.2))
    ax = axs[0]
    for k, mk in zip([1, 2, 3], ["o", "s", "^"]):
        ns = [f[0] for f in medidas[k]]
        ax.loglog(ns, [f[1] for f in medidas[k]], mk + "-", color=AZUL, alpha=0.4 + 0.2 * k, label="k = %d" % k)
    ax.set_xlabel("n")
    ax.set_ylabel("operaciones (C(n,k)·n·k)")
    ax.set_title("(b) k-center exacto: polinomio de grado k + 1", fontsize=10)
    ax.legend(fontsize=9)
    ax.grid(alpha=0.3, which="both")
    ax = axs[1]
    ns = list(range(4, 41, 2))
    ax.semilogy(ns, [math.comb(n, 3) for n in ns], "o-", color=AZUL, ms=3, label="k-center, k = 3: C(n, 3)")
    ax.semilogy(ns, [2 ** (n - 1) for n in ns], "s-", color=NARANJA, ms=3, label="makespan, m = 2: 2^(n−1)")
    ax.set_xlabel("n")
    ax.set_ylabel("soluciones candidatas")
    ax.set_title("(c) Fijar k deja n^k candidatos; fijar m deja m^n", fontsize=10)
    ax.legend(fontsize=9)
    ax.grid(alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_k_fijo_vs_m_fijo.png"), dpi=130)
    plt.close(fig)
    guardar_salida()
