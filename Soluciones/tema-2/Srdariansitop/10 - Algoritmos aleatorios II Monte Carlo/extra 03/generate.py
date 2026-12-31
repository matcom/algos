"""Ejercicio 3 (tema 2, clase 10): a lo sumo n(n-1)/2 cortes mínimos, y el ciclo los alcanza.

- Cuenta por fuerza bruta (los 2^(n-1) - 1 cortes, como `corte_bruto` del capítulo) los
  cortes mínimos del ciclo C_n para n = 3..16: siempre n(n-1)/2, con valor 2.
- Lo mismo en otras familias (completo, camino, estrella, dos K4 unidos) y en multigrafos
  conexos al azar: ninguno pasa de n(n-1)/2.
- Recorre todos los grafos simples conexos de n = 4, 5 y 6 vértices y lista los que
  alcanzan la cota.
- Corre `karger` del capítulo sobre C_6: cada uno de los 15 cortes mínimos sale con
  frecuencia cercana a 2/(n(n-1)) = 1/15.
"""
import builtins
import itertools
import math
import os
import random
import sys
import time
from collections import deque

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch
from PIL import Image

sys.setrecursionlimit(10_000)
_SALIDA = []


def print(*a, **k):
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


def guardar_salida():
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")



from fractions import Fraction

OUT = os.path.dirname(os.path.abspath(__file__))
# Paleta: azul = ciclo, gris = otras familias, rojo = cota n(n-1)/2, naranja = aristas del
# corte, verde = frecuencia esperada 2/(n(n-1)).
AZUL, GRIS, ROJO, NARANJA, VERDE = "#2f6fdd", "#9aa5b1", "#d64545", "#e08a1e", "#2e9e5b"


# --- Del capítulo 15 (§8 y §9), sin cambios ---
def valor(aristas, lado):
    return sum(lado[u] != lado[v] for u, v in aristas)

def corte_bruto(n, aristas):
    return min(valor(aristas, [(S >> v) & 1 for v in range(n)])
               for S in range(1, 2 ** (n - 1)))

def karger(n, aristas, registro=None):
    padre, rango = list(range(n)), [0] * n
    def raiz(x):
        r = x
        while padre[r] != r:
            r = padre[r]
        while padre[x] != r:                       # compresión de caminos
            padre[x], x = r, padre[x]
        return r
    orden = aristas[:]
    random.shuffle(orden)
    vertices = n
    for u, v in orden:
        if vertices == 2:
            break
        a, b = raiz(u), raiz(v)
        if a == b:
            continue                               # un lazo: ya no existe
        if rango[a] < rango[b]:
            a, b = b, a
        padre[b] = a                               # contraer {u, v}
        rango[a] += rango[a] == rango[b]
        vertices -= 1
        if registro is not None:
            registro.append((u, v))
    return [(u, v) for u, v in aristas if raiz(u) != raiz(v)]
# --- fin de lo copiado ---


def cortes_minimos(n, aristas):
    """Lista de los cortes mínimos, cada uno como el conjunto del lado que no tiene a n - 1."""
    lam = corte_bruto(n, aristas)
    res = []
    for S in range(1, 2 ** (n - 1)):
        lado = [(S >> v) & 1 for v in range(n)]
        if valor(aristas, lado) == lam:
            res.append(frozenset(v for v in range(n) if lado[v]))
    return lam, res


def ciclo(n):
    return [(i, (i + 1) % n) for i in range(n)]


def conexo(n, aristas):
    padre = list(range(n))
    def raiz(x):
        while padre[x] != x:
            x = padre[x]
        return x
    for u, v in aristas:
        padre[raiz(u)] = raiz(v)
    return len({raiz(v) for v in range(n)}) == 1


FAMILIAS = {
    "ciclo C_n": ciclo,
    "completo K_n": lambda n: [(u, v) for u in range(n) for v in range(u + 1, n)],
    "camino": lambda n: [(i, i + 1) for i in range(n - 1)],
    "estrella": lambda n: [(0, v) for v in range(1, n)],
}


def fig1(tabla):
    ns = sorted({n for _, n, _ in tabla})
    fig, ax = plt.subplots(figsize=(7.6, 4.3))
    ax.plot(ns, [n * (n - 1) // 2 for n in ns], "s--", color=ROJO, label="cota n(n − 1)/2")
    marcas = {"ciclo C_n": ("o-", AZUL), "completo K_n": ("^-", GRIS), "camino": ("v-", "#6c7a89"),
              "estrella": ("d-", "#b8c2cc")}
    for fam, (m, col) in marcas.items():
        pts = sorted((n, c) for f, n, c in tabla if f == fam)
        ax.plot([p[0] for p in pts], [p[1] for p in pts], m, color=col, label=fam,
                lw=2.2 if fam == "ciclo C_n" else 1.2)
    ax.set_xlabel("n"); ax.set_ylabel("cortes mínimos distintos")
    ax.set_title("El ciclo alcanza la cota; las demás familias quedan lejos", fontsize=10)
    ax.legend(fontsize=8.5); ax.grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_cuantos_cortes.png"), dpi=130)
    plt.close(fig)


def fig2():
    """Los 10 cortes mínimos de C_5: cada par de aristas parte el ciclo en dos arcos."""
    n = 5
    A = ciclo(n)
    _, cortes = cortes_minimos(n, A)
    pos = {v: (math.cos(2 * math.pi * v / n + math.pi / 2), math.sin(2 * math.pi * v / n + math.pi / 2)) for v in range(n)}
    fig, axs = plt.subplots(2, 5, figsize=(13, 6.6))
    for ax, S in zip(axs.flat, cortes):
        for u, v in A:
            corta = (u in S) != (v in S)
            ax.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]], color=NARANJA if corta else GRIS,
                    lw=3 if corta else 1.5, ls="--" if corta else "-", zorder=1)
        for v in range(n):
            ax.scatter([pos[v][0]], [pos[v][1]], s=320, c=AZUL if v in S else "#444444", zorder=3)
            ax.text(*pos[v], str(v), color="white", ha="center", va="center", fontsize=9, zorder=4)
        ax.set_aspect("equal"); ax.axis("off"); ax.set_ylim(-1.2, 1.45)
        ax.set_title("S = {" + ", ".join(map(str, sorted(S))) + "}", fontsize=9)
    fig.suptitle(f"Los {len(cortes)} = 5·4/2 cortes mínimos de C_5: un corte por cada par de aristas (naranja)",
                 fontsize=10.5)
    fig.tight_layout(rect=(0, 0, 1, .93))
    fig.savefig(os.path.join(OUT, "fig2_cortes_de_C5.png"), dpi=130)
    plt.close(fig)


def fig3(frec, n, T):
    fig, ax = plt.subplots(figsize=(8, 3.8))
    ax.bar(range(len(frec)), frec, color=AZUL)
    ax.axhline(2 / (n * (n - 1)), color=VERDE, ls="--", label=f"2/(n(n − 1)) = 1/{n * (n - 1) // 2}")
    ax.set_xlabel(f"corte mínimo de C_{n} (en el orden de la enumeración)")
    ax.set_ylabel(f"frecuencia en {T} corridas")
    ax.set_title(f"Karger sobre C_{n}: cada corte mínimo sale con probabilidad 2/(n(n − 1)), ni más ni menos",
                 fontsize=10)
    ax.legend(fontsize=8.5); ax.grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_karger_en_el_ciclo.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    tabla = []
    for n in range(3, 17):
        lam, cs = cortes_minimos(n, ciclo(n))
        assert lam == 2 and len(cs) == n * (n - 1) // 2
        # cada corte mínimo cruza exactamente dos aristas, y pares distintos dan cortes distintos
        pares = {frozenset(e for e in ciclo(n) if (e[0] in S) != (e[1] in S)) for S in cs}
        assert len(pares) == len(cs) and all(len(p) == 2 for p in pares)
        tabla.append(("ciclo C_n", n, len(cs)))
    print("ciclo C_n, n = 3..16: lambda = 2 y exactamente n(n-1)/2 cortes mínimos, uno por cada par de "
          "aristas (los pares son todos distintos)")
    for fam, f in FAMILIAS.items():
        if fam == "ciclo C_n":
            continue
        fila = []
        for n in range(3, 13):
            lam, cs = cortes_minimos(n, f(n))
            tabla.append((fam, n, len(cs)))
            fila.append(f"{n}: {len(cs)} (λ = {lam})")
        print(f"{fam}: " + ", ".join(fila))
    G8 = ([(u, v) for u in range(4) for v in range(u + 1, 4)]
          + [(u, v) for u in range(4, 8) for v in range(u + 1, 8)] + [(0, 4), (3, 7)])
    lam, cs = cortes_minimos(8, G8)
    print(f"dos K4 unidos por dos aristas (§9): lambda = {lam}, {len(cs)} corte mínimo")
    r = random.Random(3)
    peor = 0
    for _ in range(3000):
        n = r.randint(3, 10)
        A = [(v, r.randrange(v)) for v in range(1, n)]
        A += [tuple(r.sample(range(n), 2)) for _ in range(r.randrange(2 * n))]
        lam, cs = cortes_minimos(n, A)
        assert len(cs) <= n * (n - 1) // 2
        peor = max(peor, len(cs) / (n * (n - 1) / 2))
    print(f"3000 multigrafos conexos al azar (n = 3..10): ninguno pasa de n(n-1)/2; "
          f"mayor fracción de la cota: {peor:.3f}")
    for n in (4, 5, 6):
        todas = [(u, v) for u in range(n) for v in range(u + 1, n)]
        alcanzan, conexos = [], 0
        for mask in range(1, 2 ** len(todas)):
            A = [todas[i] for i in range(len(todas)) if mask >> i & 1]
            if not conexo(n, A):
                continue
            conexos += 1
            lam, cs = cortes_minimos(n, A)
            if len(cs) == n * (n - 1) // 2:
                alcanzan.append(A)
        es_ciclo = all(len(A) == n and all(sum(v in e for e in A) == 2 for v in range(n)) for A in alcanzan)
        print(f"n = {n}: {conexos} grafos simples conexos (con vértices numerados); alcanzan la cota {len(alcanzan)}, "
              f"y todos son ciclos hamiltonianos: {es_ciclo} (hay (n-1)!/2 = {math.factorial(n - 1) // 2})")
    random.seed(15)
    n, T = 6, 30000
    _, cs = cortes_minimos(n, ciclo(n))
    cuenta = {S: 0 for S in cs}
    for _ in range(T):
        C = karger(n, ciclo(n))
        if len(C) == 2:
            # el lado sin el vértice n - 1: los alcanzables sin cruzar las aristas devueltas
            resto = [e for e in ciclo(n) if e not in C]
            lado = {0}
            cambio = True
            while cambio:
                cambio = False
                for u, v in resto:
                    if (u in lado) != (v in lado):
                        lado |= {u, v}; cambio = True
            S = frozenset(lado) if n - 1 not in lado else frozenset(set(range(n)) - lado)
            cuenta[S] += 1
    frec = [cuenta[S] / T for S in cs]
    print(f"karger sobre C_{n}, {T} corridas: siempre devuelve 2 aristas: {sum(cuenta.values()) == T}; "
          f"frecuencias de los {len(cs)} cortes entre {min(frec):.4f} y {max(frec):.4f} "
          f"(2/(n(n-1)) = {2 / (n * (n - 1)):.4f})")
    fig1(tabla); fig2(); fig3(frec, n, T)
    guardar_salida()
