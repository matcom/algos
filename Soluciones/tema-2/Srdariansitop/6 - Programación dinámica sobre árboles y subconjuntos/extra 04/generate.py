"""Ejercicio 4 (tema 2, clase 6): cobertura de vértices de peso mínimo en un árbol.

dentro(v) = w(v) + Σ min(dentro(c), fuera(c));  fuera(v) = Σ dentro(c).
Se compara con la fuerza bruta y con la identidad cobertura mínima = w(V) − conjunto
independiente máximo (la DP de §3).
"""
import builtins
import os
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

_SALIDA = []


def print(*a, **k):                      # imprime y guarda en salida.txt
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: rojo = en la cobertura, verde = en el independiente (el complemento),
# azul = datos experimentales.
ROJO, VERDE, AZUL, GRIS = "#d64545", "#2e9e5b", "#2f6fdd", "#9aa5b1"


# --- código del capítulo -----------------------------------------------------------
def hijos_de(padre):
    hijos = [[] for _ in padre]
    for v in range(1, len(padre)):
        hijos[padre[v]].append(v)
    return hijos


def conjunto_independiente(padre, w):
    hijos = hijos_de(padre)
    tom, no = [0] * len(padre), [0] * len(padre)
    for v in reversed(range(len(padre))):
        tom[v] = w[v] + sum(no[c] for c in hijos[v])
        no[v] = sum(max(tom[c], no[c]) for c in hijos[v])
    return tom, no


def forma(nombre, n, rng):
    if nombre == "azar":
        return [-1] + [rng.randrange(i) for i in range(1, n)]
    if nombre == "camino":
        return [-1] + list(range(n - 1))
    if nombre == "estrella":
        return [-1] + [0] * (n - 1)
    padre = [-1]
    for i in range(1, n):
        padre.append(rng.choice([0] + [j for j in range(1, i) if padre[j] == 0]))
    return padre


# --- cobertura ----------------------------------------------------------------------
def cobertura(padre, w):
    hijos = hijos_de(padre)
    den, fue = [0] * len(padre), [0] * len(padre)
    for v in reversed(range(len(padre))):
        den[v] = w[v] + sum(min(den[c], fue[c]) for c in hijos[v])
        fue[v] = sum(den[c] for c in hijos[v])
    return den, fue


def reconstruir_cobertura(padre, den, fue):
    C = set()
    for v in range(len(padre)):
        obligado = v != 0 and padre[v] not in C     # el padre no está: v tiene que estar
        if obligado or den[v] <= fue[v]:
            C.add(v)
    return C


def cobertura_bruta(padre, w):
    n, mejor = len(padre), float("inf")
    for m in range(1 << n):
        if all(m >> v & 1 or m >> padre[v] & 1 for v in range(1, n)):
            mejor = min(mejor, sum(w[v] for v in range(n) if m >> v & 1))
    return mejor


def comprobar(semilla=4):
    rng = random.Random(semilla)
    pares = []
    for nombre in ["azar", "camino", "estrella", "altura 2"]:
        for _ in range(150):
            n = rng.randint(1, 11)
            p = forma(nombre, n, rng)
            w = [rng.randint(1, 9) for _ in range(n)]
            den, fue = cobertura(p, w)
            c = min(den[0], fue[0])
            C = reconstruir_cobertura(p, den, fue)
            assert c == cobertura_bruta(p, w)
            assert sum(w[v] for v in C) == c and all(v in C or p[v] in C for v in range(1, n))
            tom, no = conjunto_independiente(p, w)
            assert c == sum(w) - max(tom[0], no[0])
            pares.append((c, sum(w) - max(tom[0], no[0])))
    return pares


# --- figuras -------------------------------------------------------------------------
PADRE = [-1, 0, 0, 1, 1, 3, 4, 5, 7]     # el árbol del ejercicio 1
W = [7, 4, 2, 8, 1, 7, 7, 1, 8]


def posiciones(padre):
    hijos = hijos_de(padre)
    pos, sig = {}, [0]

    def ubicar(v, prof):
        if not hijos[v]:
            pos[v] = (1.7 * sig[0], -prof)
            sig[0] += 1
        else:
            for c in hijos[v]:
                ubicar(c, prof + 1)
            xs = [pos[c][0] for c in hijos[v]]
            pos[v] = (sum(xs) / len(xs), -prof)
    ubicar(0, 0)
    return pos


def fig1(den, fue, C):
    pos = posiciones(PADRE)
    fig, axs = plt.subplots(1, 2, figsize=(11, 6))
    I = set(range(len(PADRE))) - C
    for ax, conj, col, tit in ((axs[0], C, ROJO,
                                f"cobertura mínima C, peso {sum(W[v] for v in C)}\n"
                                "(al lado: dentro | fuera)"),
                               (axs[1], I, VERDE,
                                f"V − C, independiente de peso {sum(W[v] for v in I)}"
                                f"\n= {sum(W)} − {sum(W[v] for v in C)}")):
        for v in range(1, len(PADRE)):
            (x1, y1), (x2, y2) = pos[v], pos[PADRE[v]]
            ax.plot([x1, x2], [y1, y2], color="#bbb", lw=1.5, zorder=1)
        for v, (x, y) in pos.items():
            ax.add_patch(plt.Circle((x, y), .26, color=col if v in conj else GRIS, zorder=2))
            ax.text(x, y, f"{v}\nw={W[v]}", ha="center", va="center", color="white",
                    fontsize=7, zorder=3)
            if ax is axs[0]:
                ax.text(x + .32, y, f"{den[v]} | {fue[v]}", va="center", fontsize=8)
        ax.set_xlim(-.6, 7.2)
        ax.set_ylim(-5.6, .6)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(tit, fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_cobertura_y_complemento.png"), dpi=130)
    plt.close(fig)


def fig2():
    fig, ax = plt.subplots(figsize=(9, 2.6))
    ax.axis("off")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3)
    ax.add_patch(plt.Rectangle((.3, .6), 4, 1.8, fc=ROJO, alpha=.2, ec=ROJO))
    ax.add_patch(plt.Rectangle((5.7, .6), 4, 1.8, fc=VERDE, alpha=.2, ec=VERDE))
    ax.text(2.3, 1.5, "C toca todas las aristas:\ntoda arista uv tiene u ∈ C o v ∈ C",
            ha="center", va="center")
    ax.text(7.7, 1.5, "V − C es independiente:\nninguna arista uv tiene u, v ∉ C",
            ha="center", va="center")
    ax.annotate("", xy=(5.6, 1.6), xytext=(4.4, 1.6), arrowprops=dict(arrowstyle="<->", lw=2))
    ax.text(5, 1.85, "⇔", ha="center", fontsize=14)
    ax.text(5, .15, "w(C) + w(V − C) = w(V): minimizar uno es maximizar el otro", ha="center")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_complemento.png"), dpi=130)
    plt.close(fig)


def fig3(pares):
    fig, ax = plt.subplots(figsize=(4.8, 4.6))
    ax.scatter([a for a, _ in pares], [b for _, b in pares], s=12, alpha=.4, color=AZUL)
    m = max(max(p) for p in pares)
    ax.plot([0, m], [0, m], color=GRIS, ls="--")
    ax.set_xlabel("cobertura mínima (DP)")
    ax.set_ylabel("w(V) − independiente máximo (§3)")
    ax.set_title(f"{len(pares)} árboles al azar: todos sobre la diagonal", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_identidad.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    den, fue = cobertura(PADRE, W)
    for v in reversed(range(len(PADRE))):
        print(f"  v = {v} (w = {W[v]}): dentro = {den[v]}, fuera = {fue[v]}")
    C = reconstruir_cobertura(PADRE, den, fue)
    tom, no = conjunto_independiente(PADRE, W)
    print("cobertura mínima:", min(den[0], fue[0]), " conjunto", sorted(C),
          " fuerza bruta:", cobertura_bruta(PADRE, W))
    print("w(V) =", sum(W), " independiente máximo =", max(tom[0], no[0]),
          " w(V) − independiente =", sum(W) - max(tom[0], no[0]))
    print("¿dentro = w(V_sub) − no y fuera = w(V_sub) − tom en cada vértice?")
    hijos = hijos_de(PADRE)

    def peso_sub(v):
        return W[v] + sum(peso_sub(c) for c in hijos[v])
    ok = all(den[v] == peso_sub(v) - no[v] and fue[v] == peso_sub(v) - tom[v]
             for v in range(len(PADRE)))
    print("  ", ok)
    pares = comprobar()
    print("árboles al azar (4 formas, 150 cada una): cobertura DP = fuerza bruta = "
          "w(V) − independiente en", len(pares))
    fig1(den, fue, C); fig2(); fig3(pares)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
