"""Ejercicio 5 (tema 2, clase 9): mayor etiqueta hace O(V^3) empujes no saturantes, por fases.

- `mayor_etiqueta_vigilada` es el `mayor_etiqueta` del capítulo sin heurísticas, con un
  registro después de cada operación: H (la mayor altura de un activo), las fases (tramos con
  H constante), de qué altura sale cada empuje y cuántos no saturantes hace cada vértice en
  una fase. Se comprueba que cuenta lo mismo que la función del capítulo.
- Comprueba en redes al azar, en capas y en embudos: fases < 4V^2, todos los empujes de una
  fase salen de altura H, a lo sumo un no saturante por vértice y fase, total <= 4V^3.
- Para ver el papel de la regla, mide lo mismo en el `generico` del capítulo (activo de
  menor número) sobre redes al azar y sobre un "peine" (k aristas paralelas y -> x): ahí x
  hace k - 2 no saturantes con H constante.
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

# Paleta: azul = mayor etiqueta, naranja = genérico (activo de menor número), rojo = cotas
# de la demostración, gris = referencia, verde = vértices a altura H.
AZUL, NARANJA, ROJO, GRIS, VERDE = "#2f6fdd", "#e08a1e", "#d64545", "#9aa5b1", "#2e9e5b"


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


def mayor_etiqueta_vigilada(R, s, t):
    """El bucle de mayor_etiqueta (§10) sin heurísticas, con un registro por operación."""
    n, dst, cap, ady = R.n, R.dst, R.cap, R.ady
    h, e, actual = [0] * n, [0] * n, [0] * n
    h[s] = n
    cubeta = [[] for _ in range(2 * n)]
    cuenta = {"reetiquetar": 0, "saturante": 0, "no saturante": 0}
    fases = []                       # por fase: [H, no saturantes, vértices distintos de s a altura H]
    nosat_en_fase = {}               # vértice -> no saturantes en la fase actual

    def H_actual():
        return max((h[v] for v in range(n) if v not in (s, t) and e[v] > 0), default=None)

    def registrar(op, u):
        Hn = H_actual()
        if op != "reetiquetar":
            assert h[u] == fases[-1][0], "un empuje que no sale de la altura H"
        if op == "no saturante":
            nosat_en_fase[u] = nosat_en_fase.get(u, 0) + 1
            assert nosat_en_fase[u] == 1, "dos no saturantes del mismo vértice en una fase"
            fases[-1][1] += 1
        if Hn is not None and Hn != fases[-1][0]:
            abrir(Hn)

    def abrir(H):
        fases.append([H, 0, sum(1 for v in range(n) if v != s and h[v] == H)])
        nosat_en_fase.clear()

    def empujar(u, k, d):
        v = dst[k]
        cap[k] -= d; cap[k ^ 1] += d
        if e[v] == 0 and v != s and v != t:
            cubeta[h[v]].append(v)
        e[u] -= d; e[v] += d

    def mover(v, nueva):
        h[v] = nueva
        actual[v] = 0
        if e[v] > 0 and v != t:
            cubeta[nueva].append(v)

    for k in ady[s]:
        empujar(s, k, cap[k])
    if H_actual() is not None:
        abrir(H_actual())
    alto = 2 * n - 1
    while alto >= 0:
        if not cubeta[alto]:
            alto -= 1
            continue
        u = cubeta[alto].pop()
        if h[u] != alto or e[u] == 0:
            continue
        assert h[u] == H_actual(), "la regla no eligió al más alto"
        while e[u] > 0:
            if actual[u] == len(ady[u]):
                mover(u, 1 + min(h[dst[k]] for k in ady[u] if cap[k] > 0))
                cuenta["reetiquetar"] += 1
                registrar("reetiquetar", u)
                alto = max(alto, h[u])
                break
            k = ady[u][actual[u]]
            if cap[k] > 0 and h[u] == h[dst[k]] + 1:
                empujar(u, k, min(e[u], cap[k]))
                op = "saturante" if cap[k] == 0 else "no saturante"
                cuenta[op] += 1
                registrar(op, u)
            else:
                actual[u] += 1
    return e[t], cuenta, fases


def generico_por_tramos(n, A):
    """En el genérico del capítulo, el máximo de no saturantes de un mismo vértice dentro de
    un tramo con H constante."""
    diario = []
    generico(red_de(n, A), 0, n - 1, diario=diario)
    s, t = 0, n - 1
    peor, H_prev, por_vertice = 0, None, {}
    for i in range(1, len(diario)):
        op, h, e, cap = diario[i]
        h0, e0 = diario[i - 1][1], diario[i - 1][2]
        H0 = max((h0[v] for v in range(n) if v not in (s, t) and e0[v] > 0), default=None)
        if H0 != H_prev:
            por_vertice, H_prev = {}, H0
        if op == "no saturante":
            u = next(v for v in range(n) if v not in (s, t) and e[v] < e0[v])
            por_vertice[u] = por_vertice.get(u, 0) + 1
            peor = max(peor, por_vertice[u])
    return peor


def familias():
    r = random.Random(5)
    for _ in range(400):
        n = r.randint(3, 9)
        yield "al azar", n, aleatoria(n, r.randint(1, 3 * n), r.choice([1, 3, 10, 100]), r)
    for k in range(2, 9):
        for w in range(1, 6):
            n, A = capas(k, w, 100, r)
            yield "en capas", n, A
    for n in range(10, 81, 5):
        for _ in range(3):
            yield "embudo", n, embudo(n, r)


def fig1(datos):
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.2))
    marc = {"al azar": "o", "en capas": "s", "embudo": "^"}
    for fam in marc:
        d = [x for x in datos if x["fam"] == fam]
        axs[0].scatter([x["n"] for x in d], [x["fases"] / (4 * x["n"] ** 2) for x in d], s=14,
                       marker=marc[fam], alpha=.6, label=fam)
        axs[1].scatter([x["n"] for x in d], [x["nosat"] / (4 * x["n"] ** 3) for x in d], s=14,
                       marker=marc[fam], alpha=.6, label=fam)
    axs[0].set_title("Fases / 4V² (la demostración dice < 1)", fontsize=10)
    axs[1].set_title("No saturantes / 4V³ (la demostración dice ≤ 1)", fontsize=10)
    for ax in axs:
        ax.set_xlabel("V"); ax.set_yscale("log"); ax.axhline(1, color=ROJO, ls="--", lw=1.5)
        ax.grid(alpha=.3); ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_cocientes.png"), dpi=130)
    plt.close(fig)


def fig2(n, A):
    _, cu, fases = mayor_etiqueta_vigilada(red_de(n, A), 0, n - 1)
    fig, axs = plt.subplots(2, 1, figsize=(10, 5.6), sharex=True)
    x = range(len(fases))
    axs[0].step(x, [f[0] for f in fases], where="post", color=AZUL, lw=1.5)
    axs[0].axhline(n, color=GRIS, ls=":", label=f"V = {n}")
    axs[0].set_ylabel("H de la fase"); axs[0].legend(fontsize=8); axs[0].grid(alpha=.3)
    axs[0].set_title(f"Mayor etiqueta en un embudo con V = {n}: {len(fases)} fases, "
                     f"{cu['no saturante']} no saturantes", fontsize=10)
    axs[1].bar(x, [f[2] for f in fases], color=VERDE, alpha=.45, width=1, label="vértices a altura H")
    axs[1].bar(x, [f[1] for f in fases], color=AZUL, width=1, label="no saturantes en la fase")
    axs[1].set_xlabel("fase"); axs[1].set_ylabel("cantidad"); axs[1].legend(fontsize=8)
    axs[1].grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_fases_de_una_corrida.png"), dpi=130)
    plt.close(fig)


def peine(k):
    """s = 0, x = 1, y = 2, t = 3: s -> y (k), k aristas paralelas y -> x de capacidad 1, x -> t (k)."""
    return [(0, 2, k)] + [(2, 1, 1)] * k + [(1, 3, k)]


def traza_generico(n, A):
    """(H antes de cada operación, operación, vértice que empuja) del genérico del capítulo."""
    diario = []
    generico(red_de(n, A), 0, n - 1, diario=diario)
    res = []
    for i in range(1, len(diario)):
        op, h, e, _ = diario[i]
        h0, e0 = diario[i - 1][1], diario[i - 1][2]
        H0 = max(h0[v] for v in range(1, n - 1) if e0[v] > 0)
        u = next((v for v in range(1, n - 1) if e[v] < e0[v]), None) if op != "reetiquetar" else None
        res.append((H0, op, u))
    return res


def fig3(k):
    n, A = 4, peine(k)
    tr = traza_generico(n, A)
    fig, ax = plt.subplots(figsize=(8.4, 4))
    ax.step(range(len(tr)), [x[0] for x in tr], where="post", color=GRIS, lw=1.5, label="H antes de la operación")
    xs = [i for i, x in enumerate(tr) if x[1] == "no saturante" and x[2] == 1]
    ax.scatter(xs, [tr[i][0] for i in xs], color=NARANJA, s=60, zorder=5, label="no saturante de x")
    sat = [i for i, x in enumerate(tr) if x[1] == "saturante"]
    ax.scatter(sat, [tr[i][0] for i in sat], color=AZUL, marker="s", s=30, zorder=4, label="saturante")
    re = [i for i, x in enumerate(tr) if x[1] == "reetiquetar"]
    ax.scatter(re, [tr[i][0] for i in re], color=ROJO, marker="^", s=40, zorder=4, label="reetiquetar")
    ax.set_xlabel("operación del genérico"); ax.set_ylabel("H"); ax.set_ylim(-.3, 3)
    ax.set_title(f"Genérico (activo de menor número) en el peine con k = {k}: "
                 f"x hace {sum(1 for i in xs if tr[i][0] == 2)} no saturantes con H = 2", fontsize=10)
    ax.legend(fontsize=8, loc="lower right"); ax.grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_papel_de_la_regla.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    datos, peor_gen, ejemplo = [], [], None
    for fam, n, A in familias():
        valor, cu, fases = mayor_etiqueta_vigilada(red_de(n, A), 0, n - 1)
        v2, cu2 = mayor_etiqueta(red_de(n, A), 0, n - 1)
        assert valor == v2 and cu == {k: cu2[k] for k in cu}, "no cuenta lo mismo que el capítulo"
        if n <= 9:
            assert valor == corte_minimo_bruto(n, A, 0, n - 1)
        assert len(fases) < 4 * n * n and cu["no saturante"] <= 4 * n ** 3
        assert all(f[1] <= f[2] for f in fases)
        datos.append(dict(fam=fam, n=n, fases=len(fases), nosat=cu["no saturante"]))
        if fam == "al azar":
            peor_gen.append(max(1, generico_por_tramos(n, A)))
        if fam == "embudo" and n == 40 and ejemplo is None:
            ejemplo = (n, A)
    print(f"{len(datos)} redes (al azar V = 3..9, en capas, embudos V = 10..80): mayor_etiqueta_vigilada "
          "cuenta lo mismo que mayor_etiqueta del capítulo; en cada fase todos los empujes salen de "
          "altura H y ningún vértice hace dos no saturantes; fases < 4V^2; no saturantes <= 4V^3")
    for fam in ("al azar", "en capas", "embudo"):
        d = [x for x in datos if x["fam"] == fam]
        print(f"  {fam:9}: {len(d)} redes, máx fases/(4V^2) = {max(x['fases'] / (4 * x['n'] ** 2) for x in d):.3f}, "
              f"máx no saturantes/(4V^3) = {max(x['nosat'] / (4 * x['n'] ** 3) for x in d):.4f}")
    rep = sum(1 for p in peor_gen if p >= 2)
    print(f"genérico, {len(peor_gen)} redes al azar: en {rep} un vértice hizo 2 o más no saturantes "
          f"con H constante (máximo {max(peor_gen)}); con mayor etiqueta, nunca")
    n, A = ejemplo
    _, cu, fases = mayor_etiqueta_vigilada(red_de(n, A), 0, n - 1)
    print(f"embudo V = {n}: {len(fases)} fases (4V^2 = {4 * n * n}), {cu['no saturante']} no saturantes "
          f"(4V^3 = {4 * n ** 3}); fases con algún no saturante: {sum(1 for f in fases if f[1])}")
    for k in (3, 5, 8, 20):
        tr = traza_generico(4, peine(k))
        nx = sum(1 for H, op, u in tr if op == "no saturante" and u == 1 and H == 2)
        _, cu, fases = mayor_etiqueta_vigilada(red_de(4, peine(k)), 0, 3)
        print(f"peine k = {k:2}: genérico, x hace {nx} no saturantes con H = 2 (k - 2 = {k - 2}); "
              f"mayor etiqueta: {cu['no saturante']} no saturantes, {len(fases)} fases, cuentas {cu}")
    fig1(datos); fig2(n, A); fig3(8)
    guardar_salida()
