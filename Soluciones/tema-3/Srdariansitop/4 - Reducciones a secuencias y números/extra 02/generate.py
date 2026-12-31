"""Ejercicio 2 (tema 3, clase 4): la reducción de la §6 con dos vértices por vértice.

- Tres vértices por vértice (la §6): v -> 3v, 3v+1, 3v+2, aristas 3v—3v+1—3v+2, y (3u+2)—(3v) por cada arco u -> v.
- Dos vértices por vértice: v -> v0—v1, y u1—v0 por cada arco u -> v.
- Para todos los digrafos con 2, 3 y 4 vértices se compara "hay ciclo hamiltoniano dirigido" con "el grafo construido
  tiene ciclo hamiltoniano"; se busca el contraejemplo más chico para la versión de dos vértices.
"""
import builtins
import itertools
import math
import os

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
# Paleta: azul = aristas v0—v1, naranja = aristas de arco, rojo = ciclo hamiltoniano falso, gris = referencias.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"


def ciclo_dirigido(n, arcos):
    """Devuelve un ciclo hamiltoniano dirigido (lista de vértices) o None."""
    sal = {u: {v for a, v in arcos if a == u} for u in range(n)}
    for perm in itertools.permutations(range(1, n)):
        c = (0,) + perm
        if all(c[(i + 1) % n] in sal[c[i]] for i in range(n)):
            return list(c)
    return None


def ciclo_no_dirigido(N, aristas):
    ady = {v: set() for v in range(N)}
    for u, v in aristas:
        ady[u].add(v); ady[v].add(u)
    # DP sobre subconjuntos (Held-Karp de decisión), con reconstrucción
    if N == 1:
        return None
    if N == 2:
        return None
    alc = {(1 << 0, 0): None}
    for mask in range(1, 1 << N):
        if not mask & 1:
            continue
        for v in range(N):
            if (mask, v) not in alc:
                continue
            for w in ady[v]:
                if not mask >> w & 1:
                    clave = (mask | 1 << w, w)
                    if clave not in alc:
                        alc[clave] = v
    full = (1 << N) - 1
    for v in ady[0]:
        if (full, v) in alc and v != 0:
            camino = []
            mask, x = full, v
            while x is not None:
                camino.append(x)
                prev = alc[(mask, x)]
                mask ^= 1 << x
                x = prev
            return camino[::-1]
    return None


def triplica(n, arcos):
    E = []
    for v in range(n):
        E += [(3 * v, 3 * v + 1), (3 * v + 1, 3 * v + 2)]
    for u, v in arcos:
        E.append((3 * u + 2, 3 * v))
    return 3 * n, E


def duplica(n, arcos):
    E = [(2 * v, 2 * v + 1) for v in range(n)]
    for u, v in arcos:
        E.append((2 * u + 1, 2 * v))
    return 2 * n, E


def fig1(n, arcos, ciclo):
    fig, axs = plt.subplots(1, 2, figsize=(10.4, 4.4))
    ax = axs[0]
    pos = {v: (math.cos(math.pi / 2 - 2 * math.pi * v / n), math.sin(math.pi / 2 - 2 * math.pi * v / n))
           for v in range(n)}
    for u, v in arcos:
        ax.annotate("", xy=pos[v], xytext=pos[u],
                    arrowprops=dict(arrowstyle="-|>", color="black", lw=1.5, shrinkA=14, shrinkB=14,
                                    connectionstyle="arc3,rad=0.15"))
    for v in range(n):
        ax.scatter(*pos[v], s=500, color="white", edgecolor="black", zorder=2)
        ax.text(*pos[v], "abcd"[v], ha="center", va="center", fontsize=11, zorder=3)
    ax.set_aspect("equal"); ax.axis("off"); ax.set_xlim(-1.5, 1.5); ax.set_ylim(-1.5, 1.5)
    ax.set_title("Digrafo sin ciclo hamiltoniano", fontsize=10)
    ax = axs[1]
    N, E = duplica(n, arcos)
    P = {}
    for v in range(n):
        x, y = pos[v]
        P[2 * v] = (1.25 * x - .25 * y, 1.25 * y + .25 * x)
        P[2 * v + 1] = (1.25 * x + .25 * y, 1.25 * y - .25 * x)
    usadas = {frozenset((ciclo[i], ciclo[(i + 1) % N])) for i in range(N)}
    for u, v in E:
        col = AZUL if u // 2 == v // 2 else NARANJA
        lw = 3.2 if frozenset((u, v)) in usadas else 1.2
        ax.plot([P[u][0], P[v][0]], [P[u][1], P[v][1]], color=ROJO if lw > 2 else col, lw=lw, zorder=1,
                alpha=1 if lw > 2 else .6)
    for x in range(N):
        ax.scatter(*P[x], s=330, color="white", edgecolor="black", zorder=2)
        ax.text(*P[x], f"{'abcd'[x // 2]}{x % 2}", ha="center", va="center", fontsize=8, zorder=3)
    ax.set_aspect("equal"); ax.axis("off"); ax.set_xlim(-1.9, 1.9); ax.set_ylim(-1.9, 1.9)
    ax.set_title("Grafo con dos vértices por vértice: tiene ciclo (rojo)", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_contraejemplo.png"), dpi=130)
    plt.close(fig)


def fig2(datos):
    fig, ax = plt.subplots(figsize=(7.6, 3.6))
    ns = sorted(datos)
    w = .38
    ax.bar([n - w / 2 for n in ns], [datos[n][1] for n in ns], w, color=GRIS, label="tres vértices por vértice (§6)")
    ax.bar([n + w / 2 for n in ns], [datos[n][2] for n in ns], w, color=ROJO, label="dos vértices por vértice")
    for n in ns:
        ax.text(n - w / 2, datos[n][1] + 3, str(datos[n][1]), ha="center", fontsize=8)
        ax.text(n + w / 2, datos[n][2] + 3, str(datos[n][2]), ha="center", fontsize=8)
    ax.set_xticks(ns); ax.set_xticklabels([f"{n} vértices\n({datos[n][0]} digrafos)" for n in ns])
    ax.set_ylabel("respuestas distintas")
    ax.set_title("Todos los digrafos chicos: ¿difiere la respuesta del grafo construido?", fontsize=10)
    ax.legend(fontsize=8); ax.grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_conteo.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    datos = {}
    primero = None
    for n in (2, 3, 4):
        posibles = [(u, v) for u in range(n) for v in range(n) if u != v]
        total = d3 = d2 = falta = 0
        si = 0
        for r in range(len(posibles) + 1):
            for arcos in itertools.combinations(posibles, r):
                h = ciclo_dirigido(n, arcos) is not None
                h3 = ciclo_no_dirigido(*triplica(n, arcos)) is not None
                c2 = ciclo_no_dirigido(*duplica(n, arcos))
                total += 1
                si += h
                d3 += h != h3
                falta += h and c2 is None
                if h != (c2 is not None):
                    d2 += 1
                    if primero is None:
                        primero = (n, arcos, c2)
        datos[n] = (total, d3, d2)
        print(f"{n} vértices: {total} digrafos ({si} con ciclo hamiltoniano); respuesta distinta con tres vértices: "
              f"{d3}; con dos vértices: {d2} (de ellas, sin ciclo en el construido habiendo ciclo dirigido: {falta})")
    n, arcos, c2 = primero
    nombres = "abcd"
    print(f"contraejemplo más chico (menos vértices, luego menos arcos): {n} vértices, arcos "
          f"{[nombres[u] + '→' + nombres[v] for u, v in arcos]}")
    print(f"    ciclo hamiltoniano dirigido: {ciclo_dirigido(n, arcos)}")
    print(f"    ciclo en el grafo de dos vértices por vértice: "
          f"{' — '.join(nombres[x // 2] + str(x % 2) for x in c2)} — {nombres[c2[0] // 2]}{c2[0] % 2}")
    N3, E3 = triplica(n, arcos)
    print(f"    con tres vértices por vértice: ¿ciclo? {ciclo_no_dirigido(N3, E3) is not None}")
    # todos los ciclos falsos usan algún par v0, v1 sin la arista v0—v1
    usadas = {frozenset((c2[i], c2[(i + 1) % len(c2)])) for i in range(len(c2))}
    sin_par = [nombres[v] for v in range(n) if frozenset((2 * v, 2 * v + 1)) not in usadas]
    print(f"    vértices v cuyo par v0—v1 no usa el ciclo: {sin_par}")
    fig1(n, arcos, c2)
    fig2(datos)
    guardar_salida()
