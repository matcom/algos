"""Ejercicio 3 (tema 2, clase 9): en el genérico sin heurísticas, ninguna altura llega a 2V - 1.

- En 6 000 redes al azar, después de cada operación del `generico` del capítulo, para cada
  activo u calcula en la residual d_t(u) (distancia a t) y d'(u) (distancia a s sin pasar por
  t), y comprueba los dos casos de la demostración: si u llega a t, h(u) <= d_t(u) <= V - 2;
  si no, h(u) <= V + d'(u) <= 2V - 2.
- La cadena s -> x1 (k), x_i -> x_{i+1} (k - i), con t aislado y k = V - 2, alcanza 2V - 2.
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


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: azul = alturas medidas, naranja = cota 2V - 2 de este ejercicio, rojo = cota
# 2V - 1 de la §6, verde = camino que llega a t, morado = camino que llega a s sin pasar por t.
AZUL, NARANJA, ROJO, VERDE, MORADO, GRIS = "#2f6fdd", "#e08a1e", "#d64545", "#2e9e5b", "#8e44ad", "#9aa5b1"


# --- código del capítulo 14 (copiado sin cambios) ------------------------------------
class Red:
    """Red residual. La arista k llega a dst[k] con capacidad residual cap[k].
    Se guardan en pares: la inversa de k es k ^ 1, con capacidad residual 0 al
    principio."""

    def __init__(self, n):
        self.n = n
        self.ady = [[] for _ in range(n)]   # aristas que salen de cada vértice
        self.dst, self.cap = [], []

    def arista(self, u, v, c):
        for a, b, x in ((u, v, c), (v, u, 0)):
            self.ady[a].append(len(self.dst))
            self.dst.append(b)
            self.cap.append(x)


def red_de(n, aristas):
    R = Red(n)
    for u, v, c in aristas:
        R.arista(u, v, c)
    return R


def invariante(R, h):
    for u in range(R.n):
        for k in R.ady[u]:
            if R.cap[k] > 0:
                assert h[u] <= h[R.dst[k]] + 1, f"arista residual ({u}, {R.dst[k]})"


def generico(R, s, t, h_s=None, vigilar=False, diario=None):
    n, dst, cap = R.n, R.dst, R.cap
    h, e = [0] * n, [0] * n
    h[s] = n if h_s is None else h_s
    for k in R.ady[s]:                       # saturar todo lo que sale de s
        e[dst[k]] += cap[k]
        cap[k ^ 1] += cap[k]
        cap[k] = 0
    cuenta = {"reetiquetar": 0, "saturante": 0, "no saturante": 0}
    op = "inicio"
    while True:
        if vigilar:
            invariante(R, h)
        if diario is not None:
            diario.append((op, h[:], e[:], cap[:]))
        activos = [v for v in range(n) if v not in (s, t) and e[v] > 0]
        if not activos:
            return e[t], h, cuenta
        u = activos[0]
        for k in R.ady[u]:
            v = dst[k]
            if cap[k] > 0 and h[u] == h[v] + 1:          # admisible: empujar
                d = min(e[u], cap[k])
                cap[k] -= d; cap[k ^ 1] += d
                e[u] -= d; e[v] += d
                op = "saturante" if cap[k] == 0 else "no saturante"
                break
        else:                                            # ninguna: reetiquetar
            h[u] = 1 + min(h[dst[k]] for k in R.ady[u] if cap[k] > 0)
            op = "reetiquetar"
        cuenta[op] += 1


def corte_minimo_bruto(n, aristas, s, t):
    otros = [v for v in range(n) if v not in (s, t)]
    return min(sum(c for u, v, c in aristas if u in S and v not in S)
               for k in range(len(otros) + 1)
               for S in ({s, *X} for X in itertools.combinations(otros, k)))


def aleatoria(n, m, cmax, rng):
    return [(*rng.sample(range(n), 2), rng.randint(1, cmax)) for _ in range(m)]


def distancia(n, aristas, s, t):
    """La distancia de s a t en la red original, por BFS (n si no hay camino)."""
    vecinos = [[] for _ in range(n)]
    for u, v, c in aristas:
        vecinos[u].append(v)
    d = {s: 0}
    cola = deque([s])
    while cola:
        u = cola.popleft()
        for v in vecinos[u]:
            if v not in d:
                d[v] = d[u] + 1
                cola.append(v)
    return d.get(t, n)


def capas(k, w, cmax, rng):
    """s, k capas de w vértices con aristas solo de una capa a la siguiente, t."""
    n, A = 2 + k * w, []
    capa = lambda i: range(1 + i * w, 1 + (i + 1) * w)
    A += [(0, v, rng.randint(1, cmax)) for v in capa(0)]
    A += [(u, v, rng.randint(1, cmax)) for i in range(k - 1)
          for u in capa(i) for v in capa(i + 1) if rng.random() < 0.5]
    A += [(u, n - 1, rng.randint(1, cmax)) for u in capa(k - 1)]
    return n, A


def mayor_etiqueta(R, s, t, gap=False, global_cada=None):
    n, dst, cap, ady = R.n, R.dst, R.cap, R.ady
    h, e, actual = [0] * n, [0] * n, [0] * n
    h[s] = n
    cubeta = [[] for _ in range(2 * n)]      # cubeta[k]: activos con altura k
    en_altura = [0] * (2 * n)                # vértices distintos de s con altura k
    cuenta = {"reetiquetar": 0, "saturante": 0, "no saturante": 0, "global": 0}

    def empujar(u, k, d):
        v = dst[k]
        cap[k] -= d; cap[k ^ 1] += d
        if e[v] == 0 and v != s and v != t:
            cubeta[h[v]].append(v)
        e[u] -= d; e[v] += d

    def mover(v, nueva):                     # cambia la altura y lleva la cuenta
        if h[v] < n: en_altura[h[v]] -= 1
        h[v] = nueva
        if nueva < n: en_altura[nueva] += 1
        actual[v] = 0
        if e[v] > 0 and v != t:
            cubeta[nueva].append(v)

    def relabel_global():            # h(v) = distancia residual a t, o a s más n
        nueva = [None] * n
        for raiz, base in ((t, 0), (s, n)):
            nueva[raiz] = base
            cola = deque([raiz])
            while cola:
                v = cola.popleft()
                for k in ady[v]:
                    u = dst[k]               # la arista residual es u -> v: k ^ 1
                    if cap[k ^ 1] > 0 and nueva[u] is None:
                        nueva[u] = nueva[v] + 1
                        cola.append(u)
        for v in range(n):                   # el que no llega a nadie: 2n - 1
            if v not in (s, t) and (nueva[v] or 2 * n - 1) > h[v]:
                mover(v, nueva[v] or 2 * n - 1)
        cuenta["global"] += 1

    en_altura[0] = n - 1
    for k in ady[s]:
        empujar(s, k, cap[k])
    if global_cada:
        relabel_global()
    alto, desde_global = 2 * n - 1, 0
    while alto >= 0:
        if not cubeta[alto]:
            alto -= 1
            continue
        u = cubeta[alto].pop()
        if h[u] != alto or e[u] == 0:        # entrada vieja: ya se movió
            continue
        while e[u] > 0:
            if actual[u] == len(ady[u]):
                viejo = h[u]
                mover(u, 1 + min(h[dst[k]] for k in ady[u] if cap[k] > 0))
                cuenta["reetiquetar"] += 1
                desde_global += 1
                if gap and viejo < n and en_altura[viejo] == 0:   # el hueco
                    for w in range(n):
                        if w != s and viejo < h[w] < n:
                            mover(w, n + 1)
                alto = max(alto, h[u])
                break
            k = ady[u][actual[u]]
            if cap[k] > 0 and h[u] == h[dst[k]] + 1:
                empujar(u, k, min(e[u], cap[k]))
                cuenta["saturante" if cap[k] == 0 else "no saturante"] += 1
            else:
                actual[u] += 1
        if global_cada and desde_global >= global_cada * n:
            relabel_global()
            desde_global, alto = 0, 2 * n - 1
    return e[t], cuenta


def dinic(R, s, t):                          # el del capítulo 13, sobre esta Red
    n, dst, cap, ady = R.n, R.dst, R.cap, R.ady
    total = 0
    while True:
        nivel = [-1] * n
        nivel[s] = 0
        cola = deque([s])
        while cola:
            u = cola.popleft()
            for k in ady[u]:
                if cap[k] > 0 and nivel[dst[k]] < 0:
                    nivel[dst[k]] = nivel[u] + 1
                    cola.append(dst[k])
        if nivel[t] < 0:
            return total
        actual = [0] * n

        def bloquear(u, f):
            if u == t:
                return f
            while actual[u] < len(ady[u]):
                k = ady[u][actual[u]]
                v = dst[k]
                if cap[k] > 0 and nivel[v] == nivel[u] + 1:
                    d = bloquear(v, min(f, cap[k]))
                    if d:
                        cap[k] -= d; cap[k ^ 1] += d
                        return d
                actual[u] += 1
            return 0

        while (f := bloquear(s, math.inf)):
            total += f


def embudo(n, r):
    A = [(u, v, c) for u, v, c in aleatoria(n, 4 * n, 100, r)
         if v != 0 and u != n - 1]       # nada entra a s ni sale de t
    A += [(0, v, 100) for v in r.sample(range(1, n - 1), n // 4)]
    A += [(u, n - 1, r.randint(1, 100)) for u in r.sample(range(1, n - 1), 5)]
    return A


def distancias_residuales(R, cap, destino, prohibido=None):
    """Distancia residual de cada vértice a `destino`, sin pasar por `prohibido`."""
    n = R.n
    d = [None] * n
    d[destino] = 0
    cola = deque([destino])
    while cola:
        v = cola.popleft()
        for k in R.ady[v]:
            u = R.dst[k]                  # la arista residual es u -> v, posición k ^ 1
            if cap[k ^ 1] > 0 and d[u] is None and u != prohibido:
                d[u] = d[v] + 1
                cola.append(u)
    return d


def revisar(n, A):
    """Corre el genérico y comprueba los dos casos en cada estado. Devuelve (altura máxima,
    estados del caso 'llega a t', estados del caso 'no llega a t')."""
    R = red_de(n, A)
    diario = []
    generico(R, 0, n - 1, diario=diario)
    s, t = 0, n - 1
    maxh, caso_t, caso_s = 0, 0, 0
    for op, h, e, cap in diario:
        dt = distancias_residuales(R, cap, t)
        ds = distancias_residuales(R, cap, s, prohibido=t)
        for u in range(n):
            if u in (s, t):
                continue
            maxh = max(maxh, h[u])
            if e[u] > 0:
                if dt[u] is not None:              # caso 1: llega a t
                    assert h[u] <= dt[u] <= n - 2
                    caso_t += 1
                else:                              # caso 2: no llega a t, llega a s sin t
                    assert ds[u] is not None, "un activo sin camino a s"
                    assert h[u] <= n + ds[u] <= 2 * n - 2
                    caso_s += 1
        assert all(h[u] <= 2 * n - 2 for u in range(n))
    return maxh, caso_t, caso_s, diario


def cadena(V):
    k = V - 2
    return [(0, 1, k)] + [(i, i + 1, k - i) for i in range(1, k)]


def fig1():
    fig, axs = plt.subplots(1, 2, figsize=(12, 3.8))
    for ax, caso in zip(axs, (1, 2)):
        if caso == 1:
            xs = [0, 1, 2, 3, 4, 5.2]
            nom = ["u", "", "", "", "t", "s"]
            cam = list(range(5))
            col = VERDE
            tit = "Caso 1: el camino a s pasa por t.\nEl tramo de u a t no toca s: ≤ V − 2 aristas, h(u) ≤ h(t) + V − 2 = V − 2"
        else:
            xs = [0, 1, 2, 3, 4, 5.2]
            nom = ["u", "", "", "", "s", "t"]
            cam = list(range(5))
            col = MORADO
            tit = "Caso 2: el camino a s no pasa por t.\nNo toca t: ≤ V − 2 aristas, h(u) ≤ h(s) + V − 2 = 2V − 2"
        for i in cam[:-1]:
            ax.add_patch(FancyArrowPatch((xs[i], 0), (xs[i + 1], 0), arrowstyle="-|>", mutation_scale=14,
                                         color=col, lw=2.5, shrinkA=13, shrinkB=13))
        if caso == 1:
            ax.add_patch(FancyArrowPatch((xs[4], 0), (xs[5], 0), arrowstyle="-|>", mutation_scale=14,
                                         color=GRIS, lw=2, ls="--", shrinkA=13, shrinkB=13))
        for i, x in enumerate(xs):
            esp = nom[i] in ("s", "t", "u")
            ax.add_patch(plt.Circle((x, 0), .26, color="#444" if esp else "#888", zorder=5,
                                    alpha=1 if (caso == 1 or i < 5) else .35))
            ax.text(x, 0, nom[i], color="white", ha="center", va="center", fontsize=11, weight="bold", zorder=6)
        ax.text(2, -.6, "vértices distintos entre sí y del que falta: a lo sumo V − 1, luego ≤ V − 2 aristas",
                ha="center", fontsize=8.5)
        ax.set_xlim(-.5, 5.7); ax.set_ylim(-.9, .6); ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(tit, fontsize=9.5)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_dos_casos.png"), dpi=130)
    plt.close(fig)


def fig2(peor, cad):
    Vs = sorted(set(peor) | set(cad))
    fig, ax = plt.subplots(figsize=(7.4, 4.3))
    ax.bar([V - .2 for V in sorted(peor)], [peor[V] for V in sorted(peor)], width=.4, color=AZUL,
           label="mayor altura, redes al azar")
    ax.bar([V + .2 for V in sorted(cad)], [cad[V] for V in sorted(cad)], width=.4, color=VERDE,
           label="mayor altura, cadena decreciente")
    ax.plot(Vs, [2 * V - 2 for V in Vs], "o-", color=NARANJA, label="2V − 2 (este ejercicio)")
    ax.plot(Vs, [2 * V - 1 for V in Vs], "s--", color=ROJO, label="2V − 1 (lema de la §6)")
    ax.set_xlabel("V"); ax.set_ylabel("altura")
    ax.set_title("Ninguna altura llega a 2V − 1, y 2V − 2 se alcanza", fontsize=10)
    ax.legend(fontsize=8); ax.grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_alturas_maximas.png"), dpi=130)
    plt.close(fig)


def fig3(V):
    _, _, _, diario = revisar(V, cadena(V))
    fig, ax = plt.subplots(figsize=(8, 4.3))
    colores = plt.cm.viridis([i / (V - 2) for i in range(V - 2)])
    for v in range(1, V - 1):
        ax.plot([h[v] for _, h, _, _ in diario], color=colores[v - 1], lw=1.8, label=f"x{v}")
    ax.axhline(2 * V - 2, color=NARANJA, ls="-", lw=1.5, label=f"2V − 2 = {2 * V - 2}")
    ax.axhline(2 * V - 1, color=ROJO, ls="--", lw=1.5, label=f"2V − 1 = {2 * V - 1}")
    ax.axhline(V, color=GRIS, ls=":", lw=1.2, label=f"V = {V} = h(s)")
    ax.set_xlabel("operación"); ax.set_ylabel("altura")
    ax.set_title(f"Cadena decreciente con V = {V}: el último vértice llega a 2V − 2", fontsize=10)
    ax.legend(fontsize=7.5, ncol=2, loc="upper left"); ax.grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_cadena.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    r = random.Random(3)
    peor, total_t, total_s, redes = {}, 0, 0, 0
    for _ in range(6000):
        n = r.randint(3, 8)
        A = aleatoria(n, r.randint(1, 16), r.choice([1, 2, 5]), r)
        m, ct, cs, _ = revisar(n, A)
        peor[n] = max(peor.get(n, 0), m)
        total_t += ct; total_s += cs; redes += 1
    print(f"{redes} redes al azar (V = 3..8): en cada estado, cada activo cumple el caso 1 "
          f"(llega a t, h <= d_t <= V - 2; {total_t} veces) o el caso 2 (h <= V + d' <= 2V - 2; "
          f"{total_s} veces). Ninguna altura pasó de 2V - 2.")
    for n in sorted(peor):
        print(f"  V = {n}: mayor altura vista {peor[n]:2}, 2V - 2 = {2 * n - 2}, 2V - 1 = {2 * n - 1}")
    cad = {}
    for V in range(3, 13):
        m, _, _, diario = revisar(V, cadena(V))
        cad[V] = m
        print(f"cadena decreciente V = {V:2}: mayor altura {m:2} = 2V - 2: {m == 2 * V - 2}, "
              f"{len(diario) - 1} operaciones")
    fig1(); fig2(peor, cad); fig3(8)
    guardar_salida()
