"""Ejercicio 8 (tema 2, clase 9): FIFO con cola y arista actual, contra dinic y mayor_etiqueta.

- `fifo` sigue la §9: descarga con la arista actual, cola FIFO de activos, un vértice
  reetiquetado vuelve al final de la cola; cuenta las pasadas. Opcionalmente hace el relabel
  global del capítulo cada `global_cada * V` reetiquetados.
- Comprueba `fifo` (con y sin relabel global) contra el corte mínimo por fuerza bruta (§4).
- Mide operaciones y tiempo (el mejor de tres) contra `dinic` y `mayor_etiqueta` (sin y con
  heurísticas) en embudos y en redes al azar con E = 4V.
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

# Paleta (un color por método, el mismo en todas las figuras): gris = Dinic, azules = mayor
# etiqueta (oscuro sin heurísticas, medio con relabel global, claro con relabel global y
# gap), naranja = FIFO, rojo = FIFO con relabel global. En el reparto por tipo de operación:
# gris oscuro = reetiquetar, verde = saturante, verde claro = no saturante.
COLORES = {"Dinic": "#7f8c8d", "mayor etiqueta": "#1f3f8f", "m. e. + global": "#4a78c2",
           "m. e. + heur.": "#7fb3e6", "FIFO": "#e08a1e", "FIFO + global": "#d64545"}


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


def fifo(R, s, t, global_cada=None):
    n, dst, cap, ady = R.n, R.dst, R.cap, R.ady
    h, e, actual = [0] * n, [0] * n, [0] * n
    h[s] = n
    cola, en_cola = deque(), [False] * n
    cuenta = {"reetiquetar": 0, "saturante": 0, "no saturante": 0, "global": 0, "pasadas": 0}

    def encolar(v):
        if not en_cola[v] and v != s and v != t and e[v] > 0:
            cola.append(v); en_cola[v] = True

    def empujar(u, k, d):
        v = dst[k]
        cap[k] -= d; cap[k ^ 1] += d
        e[u] -= d; e[v] += d
        encolar(v)

    def relabel_global():            # el mismo cálculo que en mayor_etiqueta (§10)
        nueva = [None] * n
        for raiz, base in ((t, 0), (s, n)):
            nueva[raiz] = base
            q = deque([raiz])
            while q:
                v = q.popleft()
                for k in ady[v]:
                    u = dst[k]
                    if cap[k ^ 1] > 0 and nueva[u] is None:
                        nueva[u] = nueva[v] + 1
                        q.append(u)
        for v in range(n):
            if v not in (s, t) and (nueva[v] or 2 * n - 1) > h[v]:
                h[v] = nueva[v] or 2 * n - 1
                actual[v] = 0
        cuenta["global"] += 1

    for k in ady[s]:
        empujar(s, k, cap[k])
    if global_cada:
        relabel_global()
    desde_global = 0
    fin_de_pasada = len(cola)        # cuántos quedan por descargar en la pasada actual
    if cola:
        cuenta["pasadas"] = 1
    while cola:
        if fin_de_pasada == 0:       # empieza una pasada nueva con los que están en la cola
            fin_de_pasada = len(cola)
            cuenta["pasadas"] += 1
        u = cola.popleft(); en_cola[u] = False
        fin_de_pasada -= 1
        while e[u] > 0:
            if actual[u] == len(ady[u]):
                h[u] = 1 + min(h[dst[k]] for k in ady[u] if cap[k] > 0)
                actual[u] = 0
                cuenta["reetiquetar"] += 1
                desde_global += 1
                encolar(u)           # vuelve al final de la cola, con su exceso
                break
            k = ady[u][actual[u]]
            if cap[k] > 0 and h[u] == h[dst[k]] + 1:
                empujar(u, k, min(e[u], cap[k]))
                cuenta["saturante" if cap[k] == 0 else "no saturante"] += 1
            else:
                actual[u] += 1
        if global_cada and desde_global >= global_cada * n:
            relabel_global()
            desde_global = 0
    return e[t], cuenta


METODOS = {
    "Dinic": lambda R, s, t: (dinic(R, s, t), None),
    "mayor etiqueta": mayor_etiqueta,
    "m. e. + global": lambda R, s, t: mayor_etiqueta(R, s, t, False, 1),
    "m. e. + heur.": lambda R, s, t: mayor_etiqueta(R, s, t, True, 1),
    "FIFO": fifo,
    "FIFO + global": lambda R, s, t: fifo(R, s, t, 1),
}


def ops(c):
    return c["reetiquetar"] + c["saturante"] + c["no saturante"]


def medir(n, A):
    fila = {}
    for m, f in METODOS.items():
        mejor = math.inf
        for _ in range(3):
            R = red_de(n, A)
            t0 = time.perf_counter()
            valor, c = f(R, 0, n - 1)
            mejor = min(mejor, time.perf_counter() - t0)
        fila[m] = (valor, c, mejor * 1000)
    assert len({v for v, _, _ in fila.values()}) == 1, "los métodos no coinciden"
    return fila


def sumar(c1, c2):
    if c1 is None:
        return None
    return {k: c1.get(k, 0) + c2.get(k, 0) for k in set(c1) | set(c2)}


def tabla(nombre, generar, tamanos, r, redes=3):
    print(f"\n{nombre} (promedios sobre {redes} redes de cada tamaño):")
    print(f"    V     E  {'método':>15}  {'ms':>8}  {'operaciones':>11}  {'op./V²':>7}  {'op./V':>6}  "
          f"{'no sat.':>8}  {'pasadas':>7}  {'globales':>8}")
    res = {m: [] for m in METODOS}
    for n in tamanos:
        fila, E = None, 0
        for _ in range(redes):
            A = generar(n, r)
            E += len(A)
            una = medir(n, A)
            fila = una if fila is None else {m: (fila[m][0] + una[m][0], sumar(fila[m][1], una[m][1]),
                                                 fila[m][2] + una[m][2]) for m in una}
        A = [None] * round(E / redes)
        for m, (v, c, ms) in fila.items():
            ms = ms / redes
            c = None if c is None else {k: x / redes for k, x in c.items()}
            res[m].append((n, ms, None if c is None else ops(c), c))
            if c is None:
                print(f"{n:5} {len(A):5}  {m:>15}  {ms:8.1f}  {'':>11}  {'':>7}  {'':>6}  {'':>8}  {'':>7}  {'':>8}")
            else:
                o = ops(c)
                print(f"{n:5} {len(A):5}  {m:>15}  {ms:8.1f}  {o:11.0f}  {o / n ** 2:7.2f}  {o / n:6.1f}  "
                      f"{c['no saturante']:8.0f}  {format(c['pasadas'], '7.0f') if 'pasadas' in c else '':>7}  {c.get('global', 0):8.1f}")
    return res


def fig_ops(res_emb, res_az):
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.4))
    for ax, res, tit in ((axs[0], res_emb, "embudo"), (axs[1], res_az, "al azar, E = 4V")):
        for m, pts in res.items():
            if m == "Dinic":
                continue
            ax.plot([p[0] for p in pts], [p[2] / p[0] ** 2 for p in pts], "o-", color=COLORES[m], label=m)
        ax.set_xlabel("V"); ax.set_ylabel("operaciones / V²"); ax.set_yscale("log")
        ax.set_title(f"Operaciones de push-relabel ({tit})", fontsize=10); ax.grid(alpha=.3)
        ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_operaciones.png"), dpi=130)
    plt.close(fig)


def fig_tiempos(res_emb, res_az):
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.4))
    for ax, res, tit in ((axs[0], res_emb, "embudo"), (axs[1], res_az, "al azar, E = 4V")):
        for m, pts in res.items():
            ax.plot([p[0] for p in pts], [p[1] for p in pts], "o-", color=COLORES[m], label=m)
        ax.set_xscale("log"); ax.set_yscale("log")
        ax.set_xlabel("V"); ax.set_ylabel("ms (el mejor de tres)")
        ax.set_title(f"Tiempo ({tit})", fontsize=10); ax.grid(alpha=.3, which="both"); ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_tiempos.png"), dpi=130)
    plt.close(fig)


def fig_reparto(res_emb):
    """Cómo se reparten las operaciones en el embudo más grande."""
    n = res_emb["FIFO"][-1][0]
    ms = [m for m in METODOS if m != "Dinic"]
    tipos = [("reetiquetar", "#555555"), ("saturante", "#2e9e5b"), ("no saturante", "#a7d7b8")]
    fig, ax = plt.subplots(figsize=(8, 4))
    izq = [0] * len(ms)
    for tipo, col in tipos:
        vals = [res_emb[m][-1][3][tipo] for m in ms]
        ax.barh(ms, vals, left=izq, color=col, label=tipo)
        izq = [a + b for a, b in zip(izq, vals)]
    ax.set_xlabel("operaciones"); ax.legend(fontsize=8.5); ax.grid(alpha=.3, axis="x")
    ax.invert_yaxis()
    ax.set_title(f"Embudo con V = {n}: reparto de las operaciones", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_reparto.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    r = random.Random(8)
    for _ in range(800):
        n = r.randint(2, 8)
        A = aleatoria(n, r.randint(0, 16), r.choice([1, 3, 10]), r)
        o = corte_minimo_bruto(n, A, 0, n - 1)
        v1, c1 = fifo(red_de(n, A), 0, n - 1)
        v2, _ = fifo(red_de(n, A), 0, n - 1, 1)
        assert v1 == o and v2 == o, A
        assert c1["no saturante"] <= 4 * n ** 3 and c1["pasadas"] <= 4 * n * n
    print("fifo, con y sin relabel global: 800 redes al azar, todas coinciden con el oráculo; "
          "pasadas < 4V^2 y no saturantes <= 4V^3")
    r = random.Random(4)
    res_emb = tabla("embudo", embudo, (50, 100, 200, 300), r)
    r = random.Random(4)
    res_az = tabla("al azar, E = 4V, capacidades 1..100",
                   lambda n, r: aleatoria(n, 4 * n, 100, r), (50, 100, 200, 300), r)
    for nom, res in (("embudo", res_emb), ("al azar", res_az)):
        n = res["FIFO"][-1][0]
        f, me = res["FIFO"][-1][2], res["mayor etiqueta"][-1][2]
        nf, nme = res["FIFO"][-1][3]["no saturante"], res["mayor etiqueta"][-1][3]["no saturante"]
        meg = res["m. e. + global"][-1][2]
        print(f"{nom}, V = {n}: no saturantes FIFO / mayor etiqueta = {nf / nme:.2f}; "
              f"FIFO + global / m. e. + global = {res['FIFO + global'][-1][2] / meg:.2f} en operaciones")
        fg, meh = res["FIFO + global"][-1][2], res["m. e. + heur."][-1][2]
        print(f"{nom}, V = {n}: FIFO / mayor etiqueta = {f / me:.2f} en operaciones; "
              f"FIFO + global / FIFO = {fg / f:.3f}; FIFO + global / m. e. + heur. = {fg / meh:.2f}")
    n = res_emb["FIFO"][-1][0]
    for m in METODOS:
        if m != "Dinic":
            c = res_emb[m][-1][3]
            print(f"embudo V = {n}, {m:15}: reetiquetar {c['reetiquetar']:8.0f}, saturantes "
                  f"{c['saturante']:8.0f}, no saturantes {c['no saturante']:8.0f} (promedio de 3 redes)")
    fig_ops(res_emb, res_az); fig_tiempos(res_emb, res_az); fig_reparto(res_emb)
    guardar_salida()
