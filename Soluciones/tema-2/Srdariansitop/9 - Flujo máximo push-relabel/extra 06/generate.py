"""Ejercicio 6 (tema 2, clase 9): la heurística gap no cambia la respuesta.

- `generico_con_gap` es el bucle del `generico` del capítulo (activo de menor número) y,
  después de cada operación, aplica el gap siempre que haya un hueco: el caso más exigente,
  porque lo aplica todas las veces que se puede.
- En redes al azar comprueba en cada paso el invariante, que ninguna altura baja y que
  ninguna pasa de 2V - 1, y al final que el flujo coincide con el corte mínimo por fuerza
  bruta. También corre `mayor_etiqueta(gap=True)` del capítulo contra el oráculo.
- Prueba dos variantes: subir a V en lugar de V + 1 (también es correcta) y subir solo a
  los activos (rompe el invariante), y busca el contraejemplo más chico de la segunda.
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

# Paleta: azul = vértices que sube el gap, gris oscuro = los demás, rojo = arista que viola
# el invariante, verde = arista residual que lo cumple, naranja = genérico con gap,
# gris = genérico sin gap; banda amarilla = el hueco.
AZUL, OSCURO, ROJO, VERDE, NARANJA, GRIS, AMARILLO = "#2f6fdd", "#444444", "#d64545", "#2e9e5b", "#e08a1e", "#9aa5b1", "#f4d35e"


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


class Violacion(Exception):
    pass


def huecos(h, n, s):
    """Alturas k < V sin ningún vértice distinto de s, con alguien entre k y V."""
    return [k for k in range(1, n)
            if not any(h[v] == k for v in range(n) if v != s)
            and any(k < h[v] < n for v in range(n) if v != s)]


def generico_con_gap(n, A, modo="V+1", registro=None):
    """Genérico del capítulo con gap tras cada operación. modo: 'V+1', 'V' o 'activos'."""
    R = red_de(n, A)
    s, t = 0, n - 1
    dst, cap = R.dst, R.cap
    h, e = [0] * n, [0] * n
    h[s] = n
    for k in R.ady[s]:
        d = cap[k]
        cap[k] -= d; cap[k ^ 1] += d
        e[dst[k]] += d; e[s] -= d
    cuenta = {"reetiquetar": 0, "saturante": 0, "no saturante": 0, "gap": 0}

    def revisar(antes, causa):
        try:
            invariante(R, h)
        except AssertionError:
            raise Violacion(causa)
        assert all(h[v] >= antes[v] for v in range(n)), "una altura bajó"
        assert all(h[v] <= 2 * n - 1 for v in range(n)), "una altura pasó de 2V - 1"

    while True:
        hs = huecos(h, n, s)
        if hs:
            k0 = hs[0]
            nueva = n + 1 if modo in ("V+1", "activos") else n
            suben = [w for w in range(n) if w != s and k0 < h[w] < n
                     and (modo != "activos" or (e[w] > 0 and w != t))]
        if hs and suben:                    # en la variante 'activos' puede no haber nadie
            antes = h[:]
            for w in suben:
                h[w] = nueva
            cuenta["gap"] += 1
            if registro is not None:
                registro.append(("gap", k0, antes, h[:], cap[:], e[:]))
            revisar(antes, ("gap", k0, antes, h[:], cap[:], e[:]))
            continue
        activos = [v for v in range(n) if v not in (s, t) and e[v] > 0]
        if not activos:
            return e[t], h, cuenta
        u = activos[0]
        antes = h[:]
        for k in R.ady[u]:
            v = dst[k]
            if cap[k] > 0 and h[u] == h[v] + 1:
                d = min(e[u], cap[k])
                cap[k] -= d; cap[k ^ 1] += d
                e[u] -= d; e[v] += d
                cuenta["saturante" if cap[k] == 0 else "no saturante"] += 1
                break
        else:
            h[u] = 1 + min(h[dst[k]] for k in R.ady[u] if cap[k] > 0)
            cuenta["reetiquetar"] += 1
        revisar(antes, ("op",))


def buscar_contraejemplo():
    """La red más chica (por V y luego por número de aristas) donde subir solo a los activos
    rompe el invariante."""
    r = random.Random(6)
    for n in range(4, 8):
        for m in range(2, 9):
            for _ in range(3000):
                A = aleatoria(n, m, r.choice([1, 2, 3]), r)
                try:
                    generico_con_gap(n, A, "activos")
                except Violacion as ex:
                    return n, A, ex.args[0]
    return None


P = None


def fig1():
    """Los casos de la demostración sobre un eje de alturas."""
    fig, ax = plt.subplots(figsize=(9.5, 5))
    V = 6
    ax.axhspan(1.75, 2.25, color=AMARILLO, alpha=.6)
    ax.text(5.55, 2, "hueco k = 2\n(nadie aquí)", va="center", fontsize=8.5)
    ax.axhline(V, color=GRIS, ls=":", lw=1)
    ax.text(5.55, V, "V", va="center", fontsize=9)
    ax.axhline(V + 1, color=AZUL, ls=":", lw=1)
    ax.text(5.55, V + 1, "V + 1", va="center", fontsize=9, color=AZUL)
    pts = {"t": (0.3, 0, OSCURO), "a": (1.3, 1, OSCURO), "x": (2.3, 3, AZUL), "y": (3.3, 5, AZUL),
           "s": (4.3, V, OSCURO), "z": (1.3, 8, OSCURO)}
    for nom, (x, y, c) in pts.items():
        ax.scatter([x], [y], s=520, c=c, zorder=5, edgecolors="white", linewidths=2)
        ax.text(x, y, nom, color="white", ha="center", va="center", fontsize=11, weight="bold", zorder=6)
        if c == AZUL:
            ax.scatter([x + .35], [V + 1], s=520, c=AZUL, alpha=.35, zorder=4)
            ax.add_patch(FancyArrowPatch((x + .08, y + .3), (x + .33, V + .7), arrowstyle="-|>", ls="--",
                                         color=AZUL, mutation_scale=12, lw=1.2))
    def flecha(p, q, col, txt, rad=.15, dx=0, dy=0):
        ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=14, color=col, lw=2,
                                     shrinkA=15, shrinkB=15, connectionstyle=f"arc3,rad={rad}", zorder=3))
        ax.text((p[0] + q[0]) / 2 + dx, (p[1] + q[1]) / 2 + dy, txt, fontsize=8, color=col,
                bbox=dict(fc="white", ec="none", pad=.2))
    flecha((2.3, 3), (1.3, 1), ROJO, "x → a: imposible\n(bajaría 2 escalones)", rad=.0, dx=-.95, dy=.2)
    flecha((3.3, 5), (2.3, 3), VERDE, "suben los dos:\nV+1 ≤ (V+1) + 1", rad=.2, dx=.1, dy=-.6)
    flecha((3.3, 5), (4.3, V), VERDE, "y → s:\nV+1 ≤ h(s) + 1", rad=-.2, dx=.55, dy=-1.3)
    flecha((1.3, 8), (2.3, 3), VERDE, "z → x: x sube,\nla cota mejora", rad=.0, dx=-1.55, dy=.3)
    ax.set_xlim(-.2, 6.3); ax.set_ylim(-.7, 9); ax.set_xticks([]); ax.set_yticks(range(10))
    ax.set_ylabel("altura"); ax.grid(alpha=.25, axis="y")
    ax.set_title("Gap con V = 6: los vértices entre el hueco y V (azules) suben a V + 1", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_casos_del_invariante.png"), dpi=130)
    plt.close(fig)


def fig2(pares):
    fig, ax = plt.subplots(figsize=(7, 4.4))
    sin = [p[0] for p in pares]; con = [p[1] for p in pares]
    ax.scatter(sin, con, s=12, color=NARANJA, alpha=.5)
    m = max(sin + con)
    ax.plot([0, m], [0, m], color=GRIS, ls="--", label="igual número de operaciones")
    ax.set_xlabel("operaciones del genérico sin gap"); ax.set_ylabel("operaciones del genérico con gap")
    ax.set_title("Mismo flujo, menos operaciones (redes al azar)", fontsize=10)
    ax.legend(fontsize=8.5); ax.grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_operaciones.png"), dpi=130)
    plt.close(fig)


def fig3(n, A, info):
    _, k0, antes, despues, cap, e = info
    R = red_de(n, A)
    s, t = 0, n - 1
    fig, axs = plt.subplots(1, 2, figsize=(11.5, 4.6), sharey=True)
    xs = {v: 0.4 + 1.1 * v for v in range(n)}
    nombres = ["s"] + [f"v{i}" for i in range(1, n - 1)] + ["t"]
    for ax, h, tit in ((axs[0], antes, f"Antes del gap (hueco en {k0})"),
                       (axs[1], despues, "Después de subir solo a los activos")):
        ax.axhspan(k0 - .25, k0 + .25, color=AMARILLO, alpha=.6)
        for k in range(len(cap)):
            if cap[k] > 0:
                u, v = R.dst[k ^ 1], R.dst[k]
                malo = h[u] > h[v] + 1
                ax.add_patch(FancyArrowPatch((xs[u], h[u]), (xs[v], h[v]), arrowstyle="-|>", mutation_scale=13,
                                             color=ROJO if malo else VERDE, lw=2.6 if malo else 1.3,
                                             shrinkA=14, shrinkB=14, connectionstyle="arc3,rad=0.15", zorder=2))
        for v in range(n):
            act = v not in (s, t) and e[v] > 0
            col = AZUL if despues[v] != antes[v] else OSCURO
            ax.scatter([xs[v]], [h[v]], s=560, c=col, zorder=5, edgecolors="white", linewidths=2)
            ax.text(xs[v], h[v], nombres[v], color="white", ha="center", va="center", fontsize=9.5,
                    weight="bold", zorder=6)
            if act:
                ax.text(xs[v] + .3, h[v] - .5, f"e={e[v]}", fontsize=8, color=ROJO)
        ax.axhline(n, color=GRIS, ls=":", lw=1)
        ax.set_xticks([]); ax.set_yticks(range(0, n + 3)); ax.grid(alpha=.25, axis="y")
        ax.set_xlim(-.2, xs[n - 1] + .7); ax.set_ylim(-.8, n + 2.2)
        ax.set_title(tit, fontsize=10)
    axs[0].set_ylabel("altura")
    fig.suptitle("Variante incorrecta: un vértice inactivo entre el hueco y V se queda abajo, "
                 "y la arista roja baja más de un escalón", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, .95))
    fig.savefig(os.path.join(OUT, "fig3_variante_incorrecta.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    r = random.Random(6)
    probadas, gaps, pares, ahorro = 0, 0, [], 0
    for _ in range(3000):
        n = r.randint(3, 8)
        A = aleatoria(n, r.randint(1, 16), r.choice([1, 2, 5, 10]), r)
        oraculo = corte_minimo_bruto(n, A, 0, n - 1)
        valor, h, cu = generico_con_gap(n, A, "V+1")
        assert valor == oraculo
        v2, _, cu2 = generico(red_de(n, A), 0, n - 1)
        assert v2 == oraculo
        valor_V, _, _ = generico_con_gap(n, A, "V")
        assert valor_V == oraculo
        gaps += cu["gap"]
        ops = lambda c: c["reetiquetar"] + c["saturante"] + c["no saturante"]
        pares.append((ops(cu2), ops(cu)))
        probadas += 1
    print(f"{probadas} redes al azar (V = 3..8): genérico con gap tras cada operación (subiendo a V + 1); "
          f"{gaps} gaps aplicados; en cada paso se cumplió el invariante, ninguna altura bajó ni pasó de "
          f"2V - 1, y el flujo coincidió con el corte mínimo. Con la variante 'subir a V' también.")
    menos = sum(1 for a, b in pares if b < a); mas = sum(1 for a, b in pares if b > a)
    print(f"  operaciones (sin contar los gaps): con gap {sum(b for a, b in pares)}, sin gap {sum(a for a, b in pares)}; "
          f"menos en {menos} redes, más en {mas}, iguales en {len(pares) - menos - mas}")
    r2 = random.Random(1)
    for _ in range(1000):
        n = r2.randint(2, 8)
        A = aleatoria(n, r2.randint(0, 16), 10, r2)
        assert mayor_etiqueta(red_de(n, A), 0, n - 1, gap=True)[0] == corte_minimo_bruto(n, A, 0, n - 1)
    print("mayor_etiqueta(gap=True) del capítulo: 1000 redes al azar, coincide con el oráculo")
    ce = buscar_contraejemplo()
    n, A, info = ce
    _, k0, antes, despues, cap, e = info
    R = red_de(n, A)
    malas = [(R.dst[k ^ 1], R.dst[k]) for k in range(len(cap)) if cap[k] > 0 and despues[R.dst[k ^ 1]] > despues[R.dst[k]] + 1]
    print(f"subir solo a los activos: contraejemplo con V = {n}, aristas {A}")
    print(f"  hueco en {k0}; alturas antes {antes}, después {despues}; excesos {e}")
    print(f"  aristas residuales que violan el invariante: {malas}")
    fig1(); fig2(pares); fig3(n, A, info)
    guardar_salida()
