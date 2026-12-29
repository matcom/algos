"""Ejercicio 7 (tema 2, clase 11): el goloso "toma el más pesado y borra a sus vecinos" en árboles.

- (a) El camino de tres vértices: el par A, B donde falla (I3), los pesos del Teorema 2 del capítulo 10,
  el goloso y la recurrencia tom/no del capítulo 11, §3.
- (b) Las estrellas K_{1,k} con centro de peso 2 y hojas de peso 1: el goloso da 2, el óptimo k.
  Se comprueba además la cota goloso >= óptimo / Δ en árboles al azar.
- (c) Las ocho baterías de la §5 del capítulo 11 (cuatro formas por dos clases de pesos, 100 árboles de
  hasta 10 vértices cada una) contra el goloso y contra la variante plantada no(v) = Σ tom(hijo).
"""
import builtins
import itertools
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
# Paleta: naranja = goloso, azul = programación dinámica (óptimo), rojo = variante plantada, gris = no elegido.
NARANJA, AZUL, ROJO, GRIS, VERDE = "#e08a1e", "#2f6fdd", "#d64545", "#9aa5b1", "#2e9e5b"


def hijos_de(padre):
    h = [[] for _ in padre]
    for v, p in enumerate(padre):
        if p >= 0:
            h[p].append(v)
    return h


def conjunto_independiente(padre, w, plantado=False):
    """Capítulo 11, §3 (padre[v] < v). Con plantado=True, la variante de la §5: no(v) = Σ tom(hijo)."""
    hijos = hijos_de(padre)
    tom, no = [0] * len(padre), [0] * len(padre)
    for v in reversed(range(len(padre))):
        tom[v] = w[v] + sum(no[c] for c in hijos[v])
        if plantado:
            no[v] = sum(tom[c] for c in hijos[v])
        else:
            no[v] = sum(max(tom[c], no[c]) for c in hijos[v])
    return tom, no


def valor_dp(padre, w, plantado=False):
    if not padre:
        return 0
    tom, no = conjunto_independiente(padre, w, plantado)
    return max(tom[0], no[0])


def vecinos(padre):
    N = [set() for _ in padre]
    for v, p in enumerate(padre):
        if p >= 0:
            N[v].add(p)
            N[p].add(v)
    return N


def goloso(padre, w):
    """Toma el vértice vivo de mayor peso (desempate: menor índice), borra a sus vecinos y repite."""
    N = vecinos(padre)
    vivos = set(range(len(padre)))
    S = []
    while vivos:
        v = min(vivos, key=lambda x: (-w[x], x))
        S.append(v)
        vivos -= N[v] | {v}
    return S


def fuerza_bruta(padre, w):
    N = vecinos(padre)
    mejor = 0
    for r in range(len(padre) + 1):
        for S in itertools.combinations(range(len(padre)), r):
            if all(u not in N[v] for u, v in itertools.combinations(S, 2)):
                mejor = max(mejor, sum(w[v] for v in S))
    return mejor


def forma(nombre, n, rng):
    if nombre == "azar":
        return [-1] + [rng.randrange(v) for v in range(1, n)]
    if nombre == "camino":
        return [-1] + list(range(n - 1))
    if nombre == "estrella":
        return [-1] + [0] * (n - 1)
    # altura 2: la raíz, unos hijos y los demás cuelgan de alguno de esos hijos
    a = rng.randint(1, n - 1)
    return [-1] + [0] * a + [rng.randint(1, a) for _ in range(n - 1 - a)]


def fig1(k_max=12):
    ks = list(range(2, k_max + 1))
    gol, opt = [], []
    for k in ks:
        padre = [-1] + [0] * k
        w = [2] + [1] * k
        gol.append(sum(w[v] for v in goloso(padre, w)))
        opt.append(valor_dp(padre, w))
    fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.8), gridspec_kw={"width_ratios": [1, 1.4]})
    ax = axs[0]
    k = 6
    import math
    for i in range(k):
        x, y = math.cos(2 * math.pi * i / k), math.sin(2 * math.pi * i / k)
        ax.plot([0, x], [0, y], color=GRIS, lw=1.5, zorder=1)
        ax.scatter([x], [y], s=500, color=AZUL, zorder=2)
        ax.text(x, y, "1", ha="center", va="center", color="white", weight="bold", zorder=3)
    ax.scatter([0], [0], s=600, color=NARANJA, zorder=2)
    ax.text(0, 0, "2", ha="center", va="center", color="white", weight="bold", zorder=3)
    ax.set_title("K₁,₆: el goloso toma el centro (naranja, 2),\nel óptimo las hojas (azul, 6)", fontsize=9)
    ax.axis("equal"); ax.axis("off")
    ax = axs[1]
    ax.plot(ks, [g / o for g, o in zip(gol, opt)], "o-", color=NARANJA, label="goloso / óptimo medido")
    ax.plot(ks, [2 / k for k in ks], "--", color=ROJO, label="2/k")
    ax.plot(ks, [1 / k for k in ks], ":", color=GRIS, label="1/Δ = 1/k (cota inferior)")
    ax.set_xlabel("hojas k"); ax.set_ylabel("fracción del óptimo")
    ax.set_ylim(0, 1.05)
    ax.set_title("(b) En la estrella, la fracción baja como 2/k", fontsize=9)
    ax.legend(fontsize=8); ax.grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_estrellas.png"), dpi=130)
    plt.close(fig)
    return ks, gol, opt


def fig2(tabla):
    etiquetas = [f"{f}\n{p}" for f, p in tabla]
    gol = [tabla[c][0] for c in tabla]
    pla = [tabla[c][1] for c in tabla]
    xs = range(len(tabla))
    fig, ax = plt.subplots(figsize=(9.6, 3.8))
    ax.bar([x - 0.2 for x in xs], gol, 0.4, color=NARANJA, label="goloso")
    ax.bar([x + 0.2 for x in xs], pla, 0.4, color=ROJO, label="variante plantada de la §5")
    for x, g, p in zip(xs, gol, pla):
        ax.text(x - 0.2, g + 1, str(g), ha="center", fontsize=8)
        ax.text(x + 0.2, p + 1, str(p), ha="center", fontsize=8)
    ax.set_xticks(list(xs)); ax.set_xticklabels(etiquetas, fontsize=8)
    ax.set_ylabel("fallos en 100 árboles")
    ax.set_ylim(0, max(gol + pla) * 1.15 + 2)
    ax.set_title("(c) Las estrellas no atrapan a la variante plantada, pero sí al goloso", fontsize=10)
    ax.legend(fontsize=8); ax.grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_baterias.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    # (a) el camino a - b - c, como árbol con raíz a: padre = [-1, 0, 1]
    nombres = ["a", "b", "c"]
    padre = [-1, 0, 1]
    N = vecinos(padre)
    indep = [set(S) for r in range(4) for S in itertools.combinations(range(3), r)
             if all(u not in N[v] for u, v in itertools.combinations(S, 2))]
    print(f"(a) independientes del camino a-b-c: {[sorted(nombres[v] for v in S) for S in indep]}")
    A, B = next((A, B) for A in indep for B in indep
                if len(A) < len(B) and not any(A | {e} in indep for e in B - A))
    w = [len(A) + 2 if v in A else len(A) + 1 if v in B else 0 for v in range(3)]
    print(f"    (I3) falla con A = {sorted(nombres[v] for v in A)}, B = {sorted(nombres[v] for v in B)}; "
          f"pesos del Teorema 2: {dict(zip(nombres, w))}")
    g = goloso(padre, w)
    tom, no = conjunto_independiente(padre, w)
    print(f"    goloso: {[nombres[v] for v in g]}, peso {sum(w[v] for v in g)}")
    print(f"    recurrencia (raíz a): tom = {dict(zip(nombres, tom))}, no = {dict(zip(nombres, no))}; "
          f"max(tom(a), no(a)) = {max(tom[0], no[0])}")
    # (b) estrellas
    ks, gol, opt = fig1()
    print("(b) estrella K_{1,k}, centro 2 y hojas 1: " + "; ".join(f"k={k}: {g}/{o}" for k, g, o in zip(ks, gol, opt)))
    rng = random.Random(0)
    peor, viol = 1.0, 0
    for _ in range(3000):
        n = rng.randint(1, 11)
        padre = forma("azar", n, rng)
        w = [rng.randint(1, 9) for _ in range(n)]
        o = fuerza_bruta(padre, w)
        gg = sum(w[v] for v in goloso(padre, w))
        delta = max([len(x) for x in vecinos(padre)] + [1])
        viol += gg * delta < o
        peor = min(peor, gg * delta / o)
        assert valor_dp(padre, w) == o
    print(f"    cota óptimo <= Δ · goloso en 3000 árboles al azar (hasta 11 vértices, pesos 1..9): "
          f"{viol} violaciones; menor Δ·goloso/óptimo = {peor:.3f}; la DP coincide con fuerza bruta en todos")
    # (c) las baterías de la §5
    tabla = {}
    for f in ("azar", "camino", "estrella", "altura 2"):
        for clase in ("unos", "al azar"):
            fg = fp = 0
            for _ in range(100):
                n = rng.randint(2, 10)
                padre = forma(f, n, rng)
                w = [1] * n if clase == "unos" else [rng.randint(1, 9) for _ in range(n)]
                o = valor_dp(padre, w)
                fg += sum(w[v] for v in goloso(padre, w)) != o
                fp += valor_dp(padre, w, plantado=True) != o
            tabla[(f, clase)] = (fg, fp)
            print(f"(c) {f:9s} {clase:8s}: goloso falla en {fg:3d} de 100, variante plantada en {fp:3d} de 100")
    # el goloso con pesos 1 en la estrella, desempatando al revés (hojas antes que el centro)
    padre = [-1] + [0] * 5
    w = [1] * 6
    N = vecinos(padre)
    vivos, S = set(range(6)), []
    while vivos:
        v = max(vivos)
        S.append(v)
        vivos -= N[v] | {v}
    print(f"    estrella K_1,5 con pesos 1 desempatando por mayor índice: toma {len(S)} (óptimo 5); "
          f"por menor índice toma {len(goloso(padre, w))}")
    fig2(tabla)
    guardar_salida()
