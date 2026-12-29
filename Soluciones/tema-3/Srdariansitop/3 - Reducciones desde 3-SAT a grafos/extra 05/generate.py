"""Ejercicio 5 (tema 3, clase 3): DOMINANTE es NP-completo, desde VERTEX-COVER.

- G' = G sin sus vértices aislados, más un vértice w_uv por arista uv, unido a u y a v. Mismo k.
- (⇐) Un dominante se transforma en uno dentro de V sin crecer (cambiar w_uv por u), y entonces es un vertex cover.
- Versión ingenua (sin quitar los aislados, mismo k): falla, porque cada aislado debe estar en el dominante.
  Arreglo alternativo: dejar los aislados y usar k + (número de aislados).
- Comprobación por fuerza bruta: mínimo vertex cover de G contra mínimo dominante de G'.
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
# Paleta: azul = vértices de G, naranja = vértices nuevos w_uv, verde = elegidos, rojo = aislados, gris = referencias.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"


def reduccion(n, E, quitar_aislados=True):
    """Devuelve (vértices, aristas) de G'. Vértices de G: enteros; nuevos: ('w', u, v)."""
    con = {u for e in E for u in e}
    V = [v for v in range(n) if v in con or not quitar_aislados]
    A = list(E)
    for u, v in E:
        V.append(("w", u, v))
        A += [(("w", u, v), u), (("w", u, v), v)]
    return V, A


def min_vc(n, E):
    for k in range(n + 1):
        for C in itertools.combinations(range(n), k):
            if all(u in C or v in C for u, v in E):
                return k, C


def min_dom(V, A):
    vec = {v: {v} for v in V}
    for u, v in A:
        vec[u].add(v); vec[v].add(u)
    for k in range(len(V) + 1):
        for D in itertools.combinations(V, k):
            cub = set().union(*(vec[d] for d in D)) if D else set()
            if len(cub) == len(V):
                return k, D


def sin_w(D, E):
    """La transformación de (⇐): cada w_uv se cambia por u."""
    return {x[1] if isinstance(x, tuple) else x for x in D}


def al_azar(n, p, rng):
    return [(u, v) for u, v in itertools.combinations(range(n), 2) if rng.random() < p]


def fig1(n, E, C):
    V, A = reduccion(n, E, quitar_aislados=False)
    pos = {v: (2 * math.cos(2 * math.pi * v / n + .3), 2 * math.sin(2 * math.pi * v / n + .3)) for v in range(n)}
    for u, v in E:
        (x1, y1), (x2, y2) = pos[u], pos[v]
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        d = math.hypot(mx, my) or 1
        pos[("w", u, v)] = (mx + .55 * mx / d, my + .55 * my / d)
    aislados = [v for v in range(n) if all(v not in e for e in E)]
    fig, ax = plt.subplots(figsize=(6.6, 5.4))
    for u, v in A:
        ax.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]],
                color=GRIS if isinstance(u, tuple) or isinstance(v, tuple) else "black",
                lw=1 if isinstance(u, tuple) or isinstance(v, tuple) else 1.8, zorder=1)
    for v in V:
        if isinstance(v, tuple):
            ax.scatter(*pos[v], s=110, color=NARANJA, edgecolor="black", zorder=2, marker="s")
        else:
            col = ROJO if v in aislados else (VERDE if v in C else AZUL)
            ax.scatter(*pos[v], s=420, color=col, edgecolor="black", zorder=2)
            ax.text(*pos[v], str(v), ha="center", va="center", color="white", fontsize=9, zorder=3)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("G' : un cuadrado naranja w_uv por arista. Verde: vertex cover = dominante.\n"
                 "Rojo: vértice aislado de G, que se quita (o se paga con k + 1)", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_construccion.png"), dpi=130)
    plt.close(fig)


def fig2(dif_bien, dif_mal, dif_arreglo, total_aisl):
    fig, ax = plt.subplots(figsize=(7.6, 3.6))
    et = ["quitando aislados", "sin quitarlos, mismo k", "sin quitarlos, k + |I|"]
    vals = dif_bien, dif_mal, dif_arreglo
    ax.bar(et, vals, color=[VERDE, ROJO, VERDE])
    for i, v in enumerate(vals):
        ax.text(i, v + 2, str(v), ha="center", fontsize=9)
    ax.set_ylabel("grafos con mínimos distintos")
    ax.set_ylim(0, max(vals) * 1.25 + 5)
    ax.set_title(f"300 grafos al azar ({total_aisl} con vértices aislados): ¿coinciden los mínimos?", fontsize=10)
    ax.grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_aislados.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    rng = random.Random(5)
    dif_bien = dif_mal = dif_arreglo = con_aisl = 0
    pares = si = 0
    trans_mal = 0
    for _ in range(300):
        n = rng.randint(1, 7)
        E = al_azar(n, rng.choice([0.15, 0.3, 0.5]), rng)
        aisl = sum(all(v not in e for e in E) for v in range(n))
        con_aisl += aisl > 0
        vc, _ = min_vc(n, E)
        V, A = reduccion(n, E)
        d, D = min_dom(V, A)
        dif_bien += vc != d
        V2, A2 = reduccion(n, E, quitar_aislados=False)
        d2, _ = min_dom(V2, A2)
        dif_mal += vc != d2
        dif_arreglo += vc + aisl != d2
        # la transformación de (⇐) da un vertex cover del mismo tamaño o menor
        C = sin_w(D, E)
        trans_mal += not (len(C) <= d and all(u in C or v in C for u, v in E))
        for k in range(n + 1):
            pares += 1
            si += vc <= k
    print(f"300 grafos al azar con 1 a 7 vértices ({con_aisl} con algún vértice aislado), {pares} pares (G, k), "
          f"{si} sí:")
    print(f"    quitando los aislados: mínimo vertex cover ≠ mínimo dominante en {dif_bien}")
    print(f"    sin quitarlos y con el mismo k: distintos en {dif_mal}")
    print(f"    sin quitarlos y con k + (número de aislados): distintos en {dif_arreglo}")
    print(f"    la transformación w_uv -> u no da un vertex cover de tamaño <= |D| en {trans_mal}")
    # ejemplo de la figura
    n = 6
    E = [(0, 1), (1, 2), (2, 0), (2, 3), (3, 4)]
    vc, C = min_vc(n, E)
    V, A = reduccion(n, E)
    d, D = min_dom(V, A)
    V2, A2 = reduccion(n, E, quitar_aislados=False)
    d2, D2 = min_dom(V2, A2)
    print(f"ejemplo: 6 vértices, aristas {E}, el 5 aislado; mínimo vertex cover {vc} {C}; "
          f"G' tiene {len(V)} vértices y {len(A)} aristas, mínimo dominante {d} {D}; "
          f"sin quitar el 5: {d2} {D2}")
    # el caso más chico: un vértice solo
    V, A = reduccion(1, [], quitar_aislados=False)
    print(f"un solo vértice sin aristas: vertex cover mínimo 0, dominante mínimo sin quitarlo {min_dom(V, A)[0]}")
    # por qué hace falta w_uv: sin vértices nuevos, el dominante puede ser menor que el vertex cover
    E = [(0, 1), (1, 2), (2, 0)]
    print(f"triángulo sin los w_uv: vertex cover mínimo {min_vc(3, E)[0]}, dominante mínimo "
          f"{min_dom([0, 1, 2], E)[0]}; con los w_uv: {min_dom(*reduccion(3, E))[0]}")
    fig1(6, [(0, 1), (1, 2), (2, 0), (2, 3), (3, 4)], C)
    fig2(dif_bien, dif_mal, dif_arreglo, con_aisl)
    guardar_salida()
