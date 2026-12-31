"""Ejercicio 4 (tema 2, clase 9): si h(u) >= V, u no tiene camino residual a t.

- En 6 000 redes al azar, en cada estado del `generico` del capítulo: ningún vértice con
  h >= V - 1 (más fuerte que h >= V) llega a t en la residual; nunca hay camino residual de s
  a t; cada empuje que sale de un vértice N (que no llega a t) llega a N o a s; y cuenta las
  veces que un vértice de N vuelve a llegar a t (siempre con h <= V - 2).
- Mide la mayor altura de un vértice que sí llega a t, contra la cota V - 2.
- En el ejemplo de la §2, sigue el exceso que está en N: nunca llega a t y vuelve a s.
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

# Paleta: verde = llega a t en la residual, rojo = no llega a t (conjunto N), naranja =
# umbral V - 1, gris = neutro, azul = flujo recibido por t, morado = exceso devuelto a s.
VERDE, ROJO, NARANJA, GRIS, AZUL, MORADO = "#2e9e5b", "#d64545", "#e08a1e", "#9aa5b1", "#2f6fdd", "#8e44ad"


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


def llegan_a(R, cap, destino):
    """Vértices con camino residual a `destino` (BFS hacia atrás)."""
    vistos = {destino}
    cola = deque([destino])
    while cola:
        v = cola.popleft()
        for k in R.ady[v]:
            u = R.dst[k]
            if cap[k ^ 1] > 0 and u not in vistos:
                vistos.add(u)
                cola.append(u)
    return vistos


def revisar(n, A):
    R = red_de(n, A)
    diario = []
    generico(R, 0, n - 1, diario=diario)
    s, t = 0, n - 1
    obs = []                    # (altura, llega a t) para cada vértice interno y estado
    N_previo = set()
    vuelven = []
    for i, (op, h, e, cap) in enumerate(diario):
        L = llegan_a(R, cap, t)
        assert s not in L, "camino residual de s a t"
        N = {u for u in range(n) if u not in L and u != s}
        for u in N_previo - N:            # vuelve a llegar a t: solo si nunca pasó de V - 2
            assert max(d[1][u] for d in diario[:i + 1]) <= n - 2
            vuelven.append(u)
        for u in range(n):
            if u in (s, t):
                continue
            if h[u] >= n - 1:
                assert u not in L, f"h({u}) = {h[u]} >= V - 1 y llega a t"
            obs.append((h[u], u in L))
        if i > 0 and op != "reetiquetar":
            # el empuje de este paso: la posición que perdió capacidad
            c0 = diario[i - 1][3]
            k = next(k for k in range(len(cap)) if cap[k] < c0[k])
            u, v = R.dst[k ^ 1], R.dst[k]
            if u in N_previo:
                assert v in N_previo or v == s, "un empuje salió de N hacia afuera"
        N_previo = N
    revisar.vuelven = len(vuelven)
    return obs, diario, R


def fig1(obs_por_V, V):
    obs = obs_por_V[V]
    hs = range(0, 2 * V - 1)
    si = [sum(1 for h, l in obs if h == x and l) for x in hs]
    no = [sum(1 for h, l in obs if h == x and not l) for x in hs]
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.bar([x - .2 for x in hs], si, width=.4, color=VERDE, label="llega a t")
    ax.bar([x + .2 for x in hs], no, width=.4, color=ROJO, label="no llega a t")
    ax.axvline(V - 1.5, color=NARANJA, lw=2, ls="--", label=f"entre V − 2 y V − 1 (V = {V})")
    ax.set_yscale("log")
    ax.set_xlabel("altura h(u)"); ax.set_ylabel("estados (vértice, momento)")
    ax.set_title(f"Redes al azar con V = {V}: nadie con h ≥ V − 1 llega a t", fontsize=10)
    ax.set_xticks(list(hs)); ax.legend(fontsize=8.5); ax.grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_altura_vs_llega_a_t.png"), dpi=130)
    plt.close(fig)


def fig2(maxh_llega):
    Vs = sorted(maxh_llega)
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar(Vs, [maxh_llega[V] for V in Vs], color=VERDE, label="mayor altura de un vértice que llega a t")
    ax.plot(Vs, [V - 2 for V in Vs], "o-", color=NARANJA, label="V − 2")
    ax.plot(Vs, [V for V in Vs], "s--", color=ROJO, label="V (el umbral del enunciado)")
    ax.set_xlabel("V"); ax.set_ylabel("altura")
    ax.set_title("Los que llegan a t: mayor altura vista contra la cota V − 2", fontsize=10)
    ax.legend(fontsize=8.5); ax.grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_mayor_altura_que_llega.png"), dpi=130)
    plt.close(fig)


def fig3():
    """Ejemplo de la §2: el exceso dentro de N, lo que llega a t y lo devuelto a s."""
    EJ = [(0, 1, 4), (0, 2, 2), (1, 3, 3), (1, 2, 1), (2, 3, 1), (2, 4, 1), (3, 4, 2)]
    obs, diario, R = revisar(5, EJ)
    enN, at, as_ = [], [], []
    for op, h, e, cap in diario:
        L = llegan_a(R, cap, 4)
        enN.append(sum(e[u] for u in (1, 2, 3) if u not in L))
        at.append(e[4]); as_.append(e[0])
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.step(range(len(diario)), enN, where="post", color=ROJO, lw=2, label="exceso en vértices que no llegan a t (N)")
    ax.step(range(len(diario)), at, where="post", color=AZUL, lw=2, label="recibido por t")
    ax.step(range(len(diario)), as_, where="post", color=MORADO, lw=2, label="devuelto a s")
    ax.set_xlabel("operación del genérico"); ax.set_ylabel("unidades")
    ax.set_title("Ejemplo de la §2: el exceso en N no llega a t; termina en s", fontsize=10)
    ax.legend(fontsize=8.5); ax.grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_exceso_en_N.png"), dpi=130)
    plt.close(fig)
    return diario, R


if __name__ == "__main__":
    r = random.Random(4)
    obs_por_V, maxh_llega, estados, vuelven = {}, {}, 0, 0
    for _ in range(6000):
        n = r.randint(3, 8)
        A = aleatoria(n, r.randint(1, 16), r.choice([1, 2, 5]), r)
        obs, diario, _ = revisar(n, A)
        obs_por_V.setdefault(n, []).extend(obs)
        estados += len(diario)
        vuelven += revisar.vuelven
        m = max((h for h, l in obs if l), default=0)
        maxh_llega[n] = max(maxh_llega.get(n, 0), m)
    print(f"6000 redes al azar (V = 3..8), {estados} estados: nunca hay camino residual de s a t; "
          f"ningún vértice con h >= V - 1 llega a t; ningún empuje sale de N hacia un vértice que llega a t")
    print(f"  {vuelven} veces un vértice de N volvió a llegar a t (por un empuje que le llegó); "
          f"en todas, ese vértice nunca había pasado de V - 2")
    for n in sorted(maxh_llega):
        c = sum(1 for h, l in obs_por_V[n] if h >= n - 1)
        print(f"  V = {n}: mayor altura de un vértice que llega a t = {maxh_llega[n]} (V - 2 = {n - 2}); "
              f"estados con h >= V - 1: {c}")
    fig1(obs_por_V, 7); fig2(maxh_llega)
    diario, R = fig3()
    print("Ejemplo de la §2: (paso, alturas, N, exceso en N, recibido por t, devuelto a s)")
    for i, (op, h, e, cap) in enumerate(diario):
        L = llegan_a(R, cap, 4)
        N = sorted("sabct"[u] for u in (1, 2, 3) if u not in L)
        print(f"  {i:2} {op:13} h={h} N={N} exceso en N={sum(e[u] for u in (1, 2, 3) if u not in L)} "
              f"t={e[4]} s={e[0]}")
    guardar_salida()
