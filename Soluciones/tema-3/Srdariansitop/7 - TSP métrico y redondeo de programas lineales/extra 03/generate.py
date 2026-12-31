"""Ejercicio 3 (tema 3, clase 7): familia métrica donde el doble árbol tiende a razón 2.

- Ciudades: centro c = 0 y hojas 1..L (n = L + 1). d = 1 entre c y cada hoja y entre hojas consecutivas i, i+1;
  d = 2 en todo lo demás. Distancias 1 y 2: métrica.
- Árbol mínimo elegido: la estrella con centro c (peso n - 1, que es el mínimo posible).
- Orden de los hijos: pares ascendentes y luego impares ascendentes (ningún par de hojas consecutivas en el orden
  es vecino en el camino si L >= 4). Recorrido: 2n - 2. Óptimo: n (held_karp hasta n = 13; por la prosa arriba).
- También el doble árbol del capítulo (Prim + hijos por índice) sobre la misma entrada, para comparar.
"""
import builtins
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
# Paleta: verde = aristas de distancia 1, rojo = recorrido del doble árbol, azul = óptimo, gris = cota 2.
VERDE, ROJO, AZUL, GRIS = "#2e9e5b", "#d64545", "#2f6fdd", "#9aa5b1"


def held_karp(d):
    n = len(d)
    todas = (1 << (n - 1)) - 1
    g = [[math.inf] * n for _ in range(todas + 1)]
    for j in range(1, n):
        g[1 << (j - 1)][j] = d[0][j]
    for S in range(1, todas + 1):
        for j in range(1, n):
            bit = 1 << (j - 1)
            if S & bit and S != bit:
                resto = S ^ bit
                g[S][j] = min(g[resto][i] + d[i][j] for i in range(1, n) if resto >> (i - 1) & 1)
    return min(g[todas][j] + d[j][0] for j in range(1, n))


def costo(d, gira):
    return sum(d[a][b] for a, b in zip(gira, gira[1:] + gira[:1]))


def prim(d):
    n = len(d)
    dentro, mejor, padre = [False] * n, [math.inf] * n, [None] * n
    mejor[0], arbol = 0, []
    for _ in range(n):
        u = min((v for v in range(n) if not dentro[v]), key=lambda v: mejor[v])
        dentro[u] = True
        if padre[u] is not None:
            arbol.append((padre[u], u))
        for v in range(n):
            if not dentro[v] and d[u][v] < mejor[v]:
                mejor[v], padre[v] = d[u][v], u
    return arbol


def preorden(n, arbol, raiz=0, clave=None):
    vecinos = [[] for _ in range(n)]
    for u, v in arbol:
        vecinos[u].append(v)
        vecinos[v].append(u)
    orden, visto = [], [False] * n

    def bajar(u):
        visto[u] = True
        orden.append(u)
        for v in sorted(vecinos[u], key=clave):
            if not visto[v]:
                bajar(v)

    bajar(raiz)
    return orden


def entrada(n):
    L = n - 1
    d = [[0 if i == j else 2 for j in range(n)] for i in range(n)]
    for i in range(1, n):
        d[0][i] = d[i][0] = 1
    for i in range(1, L):
        d[i][i + 1] = d[i + 1][i] = 1
    return d


def orden_malo(v):
    return (v % 2, v)          # pares primero, después impares, cada grupo ascendente


def es_metrica(d):
    n = len(d)
    return all(d[a][c] <= d[a][b] + d[b][c] for a in range(n) for b in range(n) for c in range(n))


if __name__ == "__main__":
    filas = []
    for n in list(range(5, 14)) + [20, 50, 100, 200]:
        d = entrada(n)
        estrella = [(0, i) for i in range(1, n)]
        wT = sum(d[u][v] for u, v in estrella)
        wprim = sum(d[u][v] for u, v in prim(d))
        R = preorden(n, estrella, 0, orden_malo)
        c = costo(d, R)
        opt = held_karp(d) if n <= 13 else n
        ciclo = list(range(n))
        assert costo(d, ciclo) == n and c == 2 * n - 2 and wT == wprim == n - 1
        assert n > 13 or opt == n
        assert n > 30 or es_metrica(d)
        Rc = preorden(n, prim(d))
        filas.append((n, c, opt, costo(d, Rc)))
        print("n = %3d: estrella peso %d (= Prim %d); orden de hojas %s; doble árbol %d = 2n - 2; óptimo %d%s; "
              "razón %.4f; doble árbol del capítulo (Prim, hijos por índice) %d" % (
                  n, wT, wprim, R[1:] if n <= 9 else "...", c, opt, " (held_karp)" if n <= 13 else " (prueba)",
                  c / opt, costo(d, Rc)))

    fig, axs = plt.subplots(1, 2, figsize=(12, 4.6))
    n = 9
    d = entrada(n)
    ang = {0: None}
    pos = {0: (0, 0)}
    for i in range(1, n):
        a = math.pi / 2 - 2 * math.pi * (i - 1) / (n - 1)
        pos[i] = (math.cos(a), math.sin(a))
    ax = axs[0]
    for i in range(n):
        for j in range(i + 1, n):
            if d[i][j] == 1:
                ax.plot(*zip(pos[i], pos[j]), color=VERDE, lw=1.5, alpha=0.6, zorder=1)
    R = preorden(n, [(0, i) for i in range(1, n)], 0, orden_malo)
    for a, b in zip(R, R[1:] + R[:1]):
        ax.annotate("", xy=pos[b], xytext=pos[a], arrowprops=dict(arrowstyle="-|>", color=ROJO, lw=1.8,
                                                                  shrinkA=11, shrinkB=11,
                                                                  connectionstyle="arc3,rad=0.12"))
    for v, p in pos.items():
        ax.scatter(*p, s=330, color=AZUL, zorder=3)
        ax.text(*p, "c" if v == 0 else str(v), color="white", ha="center", va="center", weight="bold", zorder=4)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("n = 9: verde = distancia 1 (estrella + camino 1-2-...-8), resto 2.\n"
                 "Doble árbol sobre la estrella, hijos 2,4,6,8,1,3,5,7: costo %d; óptimo %d" % (costo(d, R), n),
                 fontsize=9.5)
    ax = axs[1]
    ns = [f[0] for f in filas]
    ax.plot(ns, [f[1] / f[2] for f in filas], "o-", color=ROJO, label="doble árbol (estrella, orden malo)")
    ax.plot(ns, [f[3] / f[2] for f in filas], "s--", color=AZUL, label="doble árbol del capítulo (Prim)")
    ax.axhline(2, color=GRIS, ls=":", label="cota 2")
    ax.set_xscale("log")
    ax.set_xlabel("n (escala log)")
    ax.set_ylabel("costo / OPT")
    ax.set_title("La razón (2n - 2)/n tiende a 2", fontsize=10)
    ax.legend(fontsize=9)
    ax.grid(alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_familia.png"), dpi=130)
    plt.close(fig)
    guardar_salida()
