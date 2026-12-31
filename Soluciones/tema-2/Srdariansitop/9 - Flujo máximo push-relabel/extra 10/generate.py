"""Ejercicio 10 (tema 2, clase 9): inicializar con h(s) = k en lugar de V.

- Explora con el `generico` del capítulo (parámetro h_s) y el oráculo de la §4: en redes al
  azar de 3 a 8 vértices, para cada k de 0 a 2V, cuántas veces el flujo no es máximo.
- Comprueba en cada estado el lema de la demostración: si (s, w) es residual y w != t,
  entonces h(w) >= k + 1; y que con k >= V - 2 nunca queda un camino residual de s a t.
- Verifica redes (encontradas con búsquedas al azar) en que k = V - 3 falla, para V = 3..7,
  y que agregarles vértices aislados no cambia nada.
- Mide cómo crecen las operaciones con k en un embudo.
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

# Paleta: rojo = fallos / k incorrecto, verde = k correcto, azul = operaciones medidas,
# naranja = cota de la §6 con h(s) = k, gris = referencia.
ROJO, VERDE, AZUL, NARANJA, GRIS = "#d64545", "#2e9e5b", "#2f6fdd", "#e08a1e", "#9aa5b1"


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


# Redes en que h(s) = V - 3 da un flujo menor que el máximo. Las de V = 3..6 son las más
# chicas que encontraron búsquedas al azar; la de V = 7 es la primera que apareció.
CONTRAEJEMPLOS = {
    3: [(0, 1, 1), (1, 2, 1)],
    4: [(1, 0, 1), (2, 1, 1), (0, 2, 1), (2, 3, 1)],
    5: [(0, 3, 1), (2, 3, 1), (3, 1, 1), (2, 3, 1), (1, 0, 1), (1, 2, 1), (1, 4, 1), (3, 2, 1)],
    6: [(1, 5, 1), (3, 0, 1), (2, 4, 2), (2, 3, 1), (1, 2, 2), (4, 1, 2), (0, 2, 2), (4, 5, 1)],
    7: [(1, 0, 2), (3, 4, 2), (2, 6, 1), (0, 1, 2), (3, 6, 2), (1, 5, 2), (6, 2, 1), (1, 4, 1), (1, 3, 1),
        (4, 5, 3), (1, 6, 3), (0, 2, 3), (6, 0, 3), (5, 6, 1), (4, 3, 1), (0, 6, 3), (0, 1, 1), (4, 3, 3),
        (6, 5, 3), (2, 3, 2), (0, 6, 3), (2, 6, 3), (6, 1, 3), (3, 4, 3), (0, 1, 3)],
}


def hay_camino(R, cap, s, t):
    vistos, cola = {s}, deque([s])
    while cola:
        u = cola.popleft()
        for k in R.ady[u]:
            if cap[k] > 0 and R.dst[k] not in vistos:
                vistos.add(R.dst[k]); cola.append(R.dst[k])
    return t in vistos


def vigilar_lema(n, A, k):
    """Corre el genérico con h(s) = k y comprueba en cada estado el lema: toda arista residual
    (s, w) con w != t tiene h(w) >= k + 1. Devuelve el valor y si quedó camino de s a t."""
    R = red_de(n, A)
    diario = []
    valor, _, _ = generico(R, 0, n - 1, h_s=k, diario=diario)
    for op, h, e, cap in diario:
        for kk in R.ady[0]:
            w = R.dst[kk]
            if cap[kk] > 0 and w != n - 1:
                assert h[w] >= k + 1, "arista residual (s, w) con h(w) <= k"
    return valor, hay_camino(R, diario[-1][3], 0, n - 1)


def con_aislados(A, extra, V):
    """El mismo problema con `extra` vértices aislados más: t pasa de V - 1 a V - 1 + extra."""
    t, t2 = V - 1, V - 1 + extra
    return [(t2 if u == t else u, t2 if v == t else v, c) for u, v, c in A]


def fig1(fallos, totales):
    Vs = sorted({V for V, _ in totales})
    ds = list(range(-8, 9))
    M = [[(fallos.get((V, d), 0) / totales[(V, d)]) if (V, d) in totales else float("nan") for d in ds] for V in Vs]
    fig, ax = plt.subplots(figsize=(10, 3.8))
    im = ax.imshow(M, cmap="Reds", aspect="auto", vmin=0, vmax=.3)
    for i, V in enumerate(Vs):
        for j, d in enumerate(ds):
            if (V, d) in totales:
                f = fallos.get((V, d), 0)
                ax.text(j, i, str(f), ha="center", va="center", fontsize=7.5,
                        color="white" if f / totales[(V, d)] > .15 else "black")
    ax.set_xticks(range(len(ds))); ax.set_xticklabels([f"V{d:+d}" if d else "V" for d in ds], fontsize=8)
    ax.set_yticks(range(len(Vs))); ax.set_yticklabels([f"V = {V}" for V in Vs])
    j0 = ds.index(-2) - .5
    ax.axvline(j0, color=VERDE, lw=2.5)
    ax.text(j0 + .15, -.75, "k ≥ V − 2: correcto (teorema)", color=VERDE, fontsize=9, va="bottom")
    ax.set_xlabel("k = h(s)")
    ax.set_title("Redes en que el flujo no fue máximo, de las probadas para cada (V, k)", fontsize=10, pad=18)
    fig.colorbar(im, ax=ax, label="fracción")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_fallos_por_k.png"), dpi=130)
    plt.close(fig)


def fig2():
    """El contraejemplo de 4 vértices al terminar con k = 1."""
    V, A = 4, CONTRAEJEMPLOS[4]
    R = red_de(V, A)
    diario = []
    valor, h, _ = generico(R, 0, V - 1, h_s=V - 3, diario=diario)
    cap = diario[-1][3]
    nom = ["s", "a", "b", "t"]
    xs = {0: 0, 1: 1.3, 2: 2.6, 3: 3.9}
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2))
    ax = axs[0]
    for (u, v, c) in A:
        ax.add_patch(FancyArrowPatch((xs[u], h[u]), (xs[v], h[v]), arrowstyle="-|>", mutation_scale=14, color=GRIS,
                                     lw=1.8, shrinkA=15, shrinkB=15, connectionstyle="arc3,rad=0.25"))
    for v in range(V):
        ax.scatter([xs[v]], [h[v]], s=600, c="#444444", zorder=5, edgecolors="white", linewidths=2)
        ax.text(xs[v], h[v], nom[v], color="white", ha="center", va="center", fontsize=11, weight="bold", zorder=6)
    ax.set_title(f"La red (aristas de capacidad 1) a las alturas finales con k = 1:\n"
                 f"el genérico termina con flujo {valor}", fontsize=9.5)
    ax = axs[1]
    for k in range(len(cap)):
        if cap[k] > 0:
            u, v = R.dst[k ^ 1], R.dst[k]
            camino = (u, v) in ((0, 1), (1, 2), (2, 3))
            ax.add_patch(FancyArrowPatch((xs[u], h[u]), (xs[v], h[v]), arrowstyle="-|>", mutation_scale=14,
                                         color=ROJO if camino else GRIS, lw=2.8 if camino else 1.3,
                                         shrinkA=15, shrinkB=15, connectionstyle="arc3,rad=0.25"))
    for v in range(V):
        ax.scatter([xs[v]], [h[v]], s=600, c="#444444", zorder=5, edgecolors="white", linewidths=2)
        ax.text(xs[v], h[v], nom[v], color="white", ha="center", va="center", fontsize=11, weight="bold", zorder=6)
    ax.set_title("Red residual final: camino de aumento s → a → b → t (rojo);\n"
                 "a está en k + 1 = 2 porque devolvió su exceso a s", fontsize=9.5)
    for ax in axs:
        ax.set_xlim(-.5, 4.4); ax.set_ylim(-.6, 2.8); ax.set_xticks([]); ax.set_yticks(range(3))
        ax.set_ylabel("altura"); ax.grid(alpha=.25, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_contraejemplo.png"), dpi=130)
    plt.close(fig)


def fig3(ks, opsk, n):
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.plot(ks, [o["reetiquetar"] for o in opsk], "o-", color=AZUL, label="reetiquetados medidos")
    ax.plot(ks, [(k + n - 1) * (n - 2) for k in ks], "--", color=NARANJA, label="cota (k + V − 1)(V − 2)")
    ax.axvline(n, color=GRIS, ls=":", label=f"k = V = {n}")
    ax.axvline(n - 2, color=VERDE, ls=":", label=f"k = V − 2 = {n - 2}")
    ax.set_xlabel("k = h(s)"); ax.set_ylabel("reetiquetados")
    ax.set_title(f"Embudo con V = {n}: devolver el exceso cuesta más cuanto más alto está s", fontsize=10)
    ax.legend(fontsize=8); ax.grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_costo_segun_k.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    r = random.Random(10)
    fallos, totales, redes = {}, {}, 0
    for _ in range(3000):
        n = r.randint(3, 8)
        A = aleatoria(n, r.randint(1, 3 * n), r.choice([1, 2, 3, 10]), r)
        o = corte_minimo_bruto(n, A, 0, n - 1)
        redes += 1
        for k in range(0, 2 * n + 1):
            valor, camino = vigilar_lema(n, A, k)
            assert (valor == o) == (not camino)
            if k >= n - 2:
                assert valor == o, ("k >= V - 2 falló", n, A, k)
            key = (n, k - n)
            totales[key] = totales.get(key, 0) + 1
            if valor != o:
                fallos[key] = fallos.get(key, 0) + 1
    print(f"{redes} redes al azar (V = 3..8), k = 0..2V: el lema (toda arista residual (s, w) con w != t tiene "
          f"h(w) >= k + 1) se cumplió en todos los estados; el flujo es máximo exactamente cuando no queda "
          f"camino residual de s a t; con k >= V - 2 nunca falló")
    for n in range(3, 9):
        print(f"  V = {n}: fallos por k = " + ", ".join(f"{k}: {fallos.get((n, k - n), 0)}" for k in range(0, n - 1)))
    for V, A in CONTRAEJEMPLOS.items():
        o = corte_minimo_bruto(V, A, 0, V - 1)
        vals = [generico(red_de(V, A), 0, V - 1, h_s=k)[0] for k in range(0, V + 1)]
        assert vals[V - 3] < o and all(v == o for v in vals[V - 2:])
        for extra in range(1, 13 - V):
            A2 = con_aislados(A, extra, V)
            assert generico(red_de(V + extra, A2), 0, V + extra - 1, h_s=V - 3)[0] == vals[V - 3]
        print(f"contraejemplo V = {V}, {len(A)} aristas: máximo {o}; con k = 0..{V}: {vals} "
              f"(falla con k = V - 3 = {V - 3}; igual con hasta {12 - V} vértices aislados más)")
    r = random.Random(4)
    n = 30
    A = embudo(n, r)
    ks = sorted(set(range(n - 2, 5 * n + 1, 4)) | {n, 2 * n, 5 * n})
    opsk = []
    for k in ks:
        valor, _, c = generico(red_de(n, A), 0, n - 1, h_s=k)
        opsk.append(c)
    print(f"embudo V = {n}: reetiquetados con k = V - 2, V, 2V, 5V: " +
          ", ".join(f"{k}: {opsk[ks.index(k)]['reetiquetar']}" for k in (n - 2, n, 2 * n, 5 * n) if k in ks))
    print("  (k, reetiquetados, saturantes, no saturantes): " +
          ", ".join(f"({k}, {o['reetiquetar']}, {o['saturante']}, {o['no saturante']})" for k, o in zip(ks, opsk)))
    fig1(fallos, totales); fig2(); fig3(ks, opsk, n)
    guardar_salida()
