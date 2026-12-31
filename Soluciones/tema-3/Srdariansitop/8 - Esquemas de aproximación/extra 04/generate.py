"""Ejercicio 4 (tema 3, clase 8): clique y coloración sin FPTAS; coloración sin razón < 4/3.

- numero_cromatico por vuelta atrás (exacto) y clique_maximo por fuerza bruta en grafos chicos.
- Brecha: con razón rho < 4/3, un algoritmo devuelve <= 3 colores exactamente cuando chi <= 3. Se simula el
  "decisor" A(G) <= 3 con un algoritmo de razón rho hipotético (el peor permitido: piso(rho chi)) y se compara
  con 3-colorabilidad exacta.
- Goloso first-fit en orden aleatorio sobre grafos 3-colorables: cuántas veces usa 4 o más colores.
- Figura: rueda impar W5 (chi = 4) y un grafo 3-colorable con sus coloraciones óptimas; la recta de la brecha.
"""
import builtins
import itertools
import math
import os
import random
from fractions import Fraction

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
# Paleta: tres colores de la coloración (azul, naranja, verde) y un cuarto (rojo) que solo aparece si chi = 4;
# gris = aristas y regiones imposibles.
COLORES = ["#2f6fdd", "#e08a1e", "#3a9d5d", "#d64545", "#8e5cc4"]
GRIS = "#9aa5b1"


def colorear(n, ady, k):
    col = [-1] * n
    orden = sorted(range(n), key=lambda u: -len(ady[u]))

    def bt(t):
        if t == n:
            return True
        u = orden[t]
        usados = {col[w] for w in ady[u]}
        for c in range(k):
            if c not in usados:
                col[u] = c
                if bt(t + 1):
                    return True
                col[u] = -1
        return False

    return col[:] if bt(0) else None


def numero_cromatico(n, ady):
    for k in range(1, n + 1):
        c = colorear(n, ady, k)
        if c is not None:
            return k, c
    return 0, []


def clique_maximo(n, ady):
    mejor = 1 if n else 0
    for r in range(2, n + 1):
        for S in itertools.combinations(range(n), r):
            if all(b in ady[a] for a, b in itertools.combinations(S, 2)):
                mejor = r
                break
        else:
            break
    return mejor


def aleatorio(rng, n, prob):
    ady = [set() for _ in range(n)]
    for a, b in itertools.combinations(range(n), 2):
        if rng.random() < prob:
            ady[a].add(b)
            ady[b].add(a)
    return ady


def first_fit(n, ady, orden):
    col = [-1] * n
    for u in orden:
        usados = {col[w] for w in ady[u]}
        c = 0
        while c in usados:
            c += 1
        col[u] = c
    return max(col) + 1


if __name__ == "__main__":
    rng = random.Random(4)
    # 1. objetivos acotados: OPT <= n en clique y coloración
    cuenta = {}
    viol = 0
    for _ in range(300):
        n = rng.randint(3, 9)
        ady = aleatorio(rng, n, rng.choice([0.3, 0.5, 0.7]))
        chi, col = numero_cromatico(n, ady)
        w = clique_maximo(n, ady)
        viol += not (1 <= w <= chi <= n)
        cuenta[chi] = cuenta.get(chi, 0) + 1
    print("300 grafos de 3 a 9 vértices: 1 <= omega <= chi <= n siempre (violaciones %d); chi por grafo: %s" % (
        viol, dict(sorted(cuenta.items()))))

    # 2. la brecha: un algoritmo de razón rho < 4/3 decide 3-colorabilidad
    for rho in [Fraction(13, 10), Fraction(133, 100), Fraction(4, 3)]:
        aciertos = total = 0
        for _ in range(300):
            n = rng.randint(4, 9)
            ady = aleatorio(rng, n, rng.choice([0.3, 0.5, 0.7]))
            chi, _ = numero_cromatico(n, ady)
            peor_salida = math.floor(rho * chi)  # lo peor que se le permite devolver
            decide = peor_salida <= 3
            aciertos += decide == (chi <= 3)
            total += 1
        print("rho = %s: el peor algoritmo permitido devuelve piso(rho chi); 'A(G) <= 3' coincide con 'chi <= 3' "
              "en %d de %d grafos" % (rho, aciertos, total))
    print("con chi = 3: piso(rho 3) para rho = 13/10, 133/100, 4/3: %s" % [
        math.floor(r * 3) for r in [Fraction(13, 10), Fraction(133, 100), Fraction(4, 3)]])

    # 3. first-fit en grafos 3-colorables
    malos = total = peor = 0
    for _ in range(300):
        n = rng.randint(6, 12)
        # plantar una 3-coloración y poner aristas solo entre clases distintas
        clase = [rng.randrange(3) for _ in range(n)]
        ady = [set() for _ in range(n)]
        for a, b in itertools.combinations(range(n), 2):
            if clase[a] != clase[b] and rng.random() < 0.5:
                ady[a].add(b)
                ady[b].add(a)
        chi, _ = numero_cromatico(n, ady)
        orden = list(range(n))
        rng.shuffle(orden)
        k = first_fit(n, ady, orden)
        total += 1
        malos += k >= 4 and chi <= 3
        peor = max(peor, Fraction(k, chi))
    print("first-fit en orden aleatorio sobre 300 grafos 3-colorables plantados: usó 4 o más colores en %d; "
          "peor razón %.3f" % (malos, float(peor)))

    # figura
    W5 = [set() for _ in range(6)]
    for i in range(5):
        for a, b in [(i, (i + 1) % 5), (i, 5)]:
            W5[a].add(b)
            W5[b].add(a)
    chiW, colW = numero_cromatico(6, W5)
    posW = [(math.cos(2 * math.pi * i / 5 + math.pi / 2), math.sin(2 * math.pi * i / 5 + math.pi / 2))
            for i in range(5)] + [(0, 0)]
    W4 = [set() for _ in range(5)]  # rueda par: ciclo de 4 + centro
    for i in range(4):
        for a, b in [(i, (i + 1) % 4), (i, 4)]:
            W4[a].add(b)
            W4[b].add(a)
    chi4, col4 = numero_cromatico(5, W4)
    pos4 = [(math.cos(2 * math.pi * i / 4 + math.pi / 4), math.sin(2 * math.pi * i / 4 + math.pi / 4))
            for i in range(4)] + [(0, 0)]
    print("rueda par W4: chi = %d; rueda impar W5: chi = %d (clique máximo %d)" % (
        chi4, chiW, clique_maximo(6, W5)))

    fig, axs = plt.subplots(1, 3, figsize=(13, 4.2), gridspec_kw={"width_ratios": [1, 1, 1.5]})
    for ax, ady, pos, col, chi, nombre in [(axs[0], W4, pos4, col4, chi4, "rueda par W4"),
                                           (axs[1], W5, posW, colW, chiW, "rueda impar W5")]:
        for a in range(len(ady)):
            for b in ady[a]:
                if a < b:
                    ax.plot([pos[a][0], pos[b][0]], [pos[a][1], pos[b][1]], color=GRIS, zorder=1)
        for u, (x, y) in enumerate(pos):
            ax.scatter([x], [y], s=420, color=COLORES[col[u]], zorder=2, edgecolor="#222")
        ax.set_title("%s: χ = %d" % (nombre, chi), fontsize=10)
        ax.set_aspect("equal")
        ax.axis("off")
    ax = axs[2]
    ax.axvspan(3, 4, color=GRIS, alpha=0.25)
    ax.axvline(3, color=COLORES[0])
    ax.axvline(4, color=COLORES[3])
    for i, rho in enumerate([1.2, 1.3, 4 / 3]):
        ax.plot([3, 3 * rho], [i, i], "-", color="#222", lw=2)
        ax.plot([3 * rho], [i], "o", color="#222")
        ax.text(3 * rho + 0.05, i, "ρ = %s: hasta %.2f" % ({1.2: "1,2", 1.3: "1,3"}.get(rho, "4/3"), 3 * rho),
                va="center", fontsize=9)
    ax.text(3.02, 2.55, "χ = 3: salida en [3, 3ρ]", fontsize=9, color=COLORES[0])
    ax.text(4.02, -0.55, "χ ≥ 4: salida ≥ 4", fontsize=9, color=COLORES[3])
    ax.set_xlim(2.7, 5.0)
    ax.set_ylim(-0.9, 2.9)
    ax.set_yticks([])
    ax.set_xlabel("colores que devuelve un algoritmo de razón ρ")
    ax.set_title("Con ρ < 4/3 los dos casos no se tocan: '≤ 3' decide 3-coloración", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_brecha.png"), dpi=130)
    plt.close(fig)
    guardar_salida()
