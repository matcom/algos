"""Ejercicio 2 (tema 2, clase 9): relabel global y gap en el paso 12 del ejemplo de la §2.

- Corre el `generico` del capítulo sobre EJEMPLO y toma el estado del paso 12 del diario.
- Calcula el relabel global como lo hace el capítulo (dos BFS hacia atrás en la residual:
  distancia a t, y si no llega a t, V más la distancia a s) y busca alturas vacías < V.
- Continúa el genérico desde el paso 12 con tres juegos de alturas: las del diario, las del
  relabel global y las del gap, y cuenta las operaciones que faltan en cada caso.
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

# Paleta: rojo = vértice activo, gris oscuro = inactivo, azul oscuro = arista saturada,
# celeste = arista con algo de flujo, gris claro = sin flujo; naranja = reetiquetados,
# azul = empujes; verde = alturas que cambió la heurística; línea roja = altura V.
ROJO, OSCURO, AZUL, CELESTE, CLARO, VERDE = "#d64545", "#444444", "#1f3f8f", "#7fb3e6", "#c8ced6", "#2e9e5b"
NARANJA = "#e08a1e"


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


NOMBRES = "sabct"
EJEMPLO = [(0, 1, 4), (0, 2, 2), (1, 3, 3), (1, 2, 1),
           (2, 3, 1), (2, 4, 1), (3, 4, 2)]
s, a, b, c, t = range(5)
V = 5
PASO = 12


def estado_del_paso(k):
    diario = []
    generico(red_de(V, EJEMPLO), s, t, diario=diario)
    return diario, diario[k]


def residuales(cap):
    R = red_de(V, EJEMPLO)
    return [(R.dst[k ^ 1], R.dst[k], cap[k], k % 2 == 1) for k in range(len(cap)) if cap[k] > 0]


def relabel_global(cap, h):
    """Igual que relabel_global de mayor_etiqueta (§10): BFS hacia atrás desde t con base 0 y
    desde s con base V; el que no llega a ninguno va a 2V - 1; nunca baja una altura."""
    R = red_de(V, EJEMPLO)
    R.cap = cap[:]
    nueva = [None] * V
    for raiz, base in ((t, 0), (s, V)):
        nueva[raiz] = base
        cola = deque([raiz])
        while cola:
            v = cola.popleft()
            for k in R.ady[v]:
                u = R.dst[k]
                if R.cap[k ^ 1] > 0 and nueva[u] is None:
                    nueva[u] = nueva[v] + 1
                    cola.append(u)
    h2 = h[:]
    for v in range(V):
        if v not in (s, t) and (nueva[v] or 2 * V - 1) > h[v]:
            h2[v] = nueva[v] or 2 * V - 1
    return h2, nueva


def huecos(h):
    """Alturas k < V sin ningún vértice distinto de s, con algún vértice entre k y V."""
    res = []
    for k in range(1, V):
        if not any(h[v] == k for v in range(V) if v != s) and any(k < h[v] < V for v in range(V) if v != s):
            res.append(k)
    return res


def aplicar_gap(h, k):
    return [V + 1 if (v != s and k < h[v] < V) else h[v] for v in range(V)]


def generico_desde(h, e, cap, registro=None):
    """El bucle de `generico` del capítulo, arrancando de un estado dado."""
    R = red_de(V, EJEMPLO)
    R.cap = cap[:]
    h, e = h[:], e[:]
    dst, cap = R.dst, R.cap
    cuenta = {"reetiquetar": 0, "saturante": 0, "no saturante": 0}
    while True:
        invariante(R, h)
        activos = [v for v in range(V) if v not in (s, t) and e[v] > 0]
        if not activos:
            return e[t], h, cuenta
        u = activos[0]
        for k in R.ady[u]:
            v = dst[k]
            if cap[k] > 0 and h[u] == h[v] + 1:
                d = min(e[u], cap[k])
                cap[k] -= d; cap[k ^ 1] += d
                e[u] -= d; e[v] += d
                op = "saturante" if cap[k] == 0 else "no saturante"
                txt = f"empujar {d} por {NOMBRES[u]}->{NOMBRES[v]}" + (" (inv)" if k % 2 else "") + f", {op}"
                break
        else:
            h[u] = 1 + min(h[dst[k]] for k in R.ady[u] if cap[k] > 0)
            op = "reetiquetar"
            txt = f"reetiquetar {NOMBRES[u]} a {h[u]}"
        cuenta[op] += 1
        if registro is not None:
            registro.append((txt, h[:], e[:]))


XS = {s: 0, a: 1.2, b: 2.4, c: 3.6, t: 4.8}


def dibujar(ax, h, e, cap, titulo, cambiados=()):
    f = [cap[2 * i + 1] for i in range(len(EJEMPLO))]
    ax.axhline(V, color=ROJO, lw=1, ls="--", alpha=.6)
    ax.text(5.45, V + .15, "V = 5", color=ROJO, fontsize=8)
    for (u, v, cc), x in zip(EJEMPLO, f):
        col = AZUL if x == cc else (CELESTE if x > 0 else CLARO)
        ax.add_patch(FancyArrowPatch((XS[u], h[u]), (XS[v], h[v]), arrowstyle="-|>", mutation_scale=12, color=col,
                                     lw=2.4 if x > 0 else 1.4, shrinkA=14, shrinkB=14,
                                     connectionstyle="arc3,rad=0.12", zorder=2))
        ax.text((XS[u] + XS[v]) / 2, (h[u] + h[v]) / 2 + .22, f"{x}/{cc}", fontsize=7, ha="center",
                bbox=dict(fc="white", ec="none", pad=.1, alpha=.8), zorder=3)
    for v in range(V):
        act = v not in (s, t) and e[v] > 0
        ax.scatter([XS[v]], [h[v]], s=620, c=ROJO if act else OSCURO,
                   edgecolors=VERDE if v in cambiados else "white", linewidths=3.5, zorder=5)
        ax.text(XS[v], h[v], NOMBRES[v], color="white", ha="center", va="center", fontsize=11, weight="bold", zorder=6)
        if act:
            ax.text(XS[v] - .42, h[v] - .42, f"e={e[v]}", color=ROJO, fontsize=8.5, ha="right", zorder=6)
    ax.set_xlim(-.6, 6); ax.set_ylim(-.7, 7.7); ax.set_xticks([]); ax.set_yticks(range(8))
    ax.set_ylabel("altura h"); ax.grid(alpha=.25, axis="y")
    ax.set_title(titulo, fontsize=10)


def fig1(est, hg, hgap, k):
    op, h, e, cap = est
    fig, axs = plt.subplots(1, 3, figsize=(16, 4.8))
    dibujar(axs[0], h, e, cap, f"Paso {PASO} del diario: h = {h}")
    dibujar(axs[1], hg, e, cap, f"Relabel global: h = {hg}", [v for v in range(V) if hg[v] != h[v]])
    dibujar(axs[2], hgap, e, cap, f"Gap (hueco en la altura {k}): h = {hgap}",
            [v for v in range(V) if hgap[v] != h[v]])
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_tres_alturas.png"), dpi=125)
    plt.close(fig)


def fig2(est, nueva):
    """La red residual del paso 12, con las distancias a t y a s del relabel global."""
    op, h, e, cap = est
    P = {s: (0, 0), a: (1.6, 1.1), b: (1.6, -1.1), c: (3.2, 1.1), t: (4.8, 0)}
    fig, ax = plt.subplots(figsize=(7.5, 4.4))
    for u, v, r, inv in residuales(cap):
        ax.add_patch(FancyArrowPatch(P[u], P[v], arrowstyle="-|>", mutation_scale=14,
                                     color=CELESTE if inv else OSCURO, lw=2, shrinkA=16, shrinkB=16,
                                     connectionstyle="arc3,rad=0.18", zorder=2))
        mx, my = (P[u][0] + P[v][0]) / 2, (P[u][1] + P[v][1]) / 2
        dx, dy = P[v][1] - P[u][1], P[u][0] - P[v][0]
        nrm = max(1e-9, (dx * dx + dy * dy) ** .5)
        ax.text(mx + .28 * dx / nrm, my + .28 * dy / nrm, str(r), fontsize=9, ha="center", va="center",
                bbox=dict(fc="white", ec="none", pad=.1), zorder=3)
    for v, p in P.items():
        ax.add_patch(plt.Circle(p, .25, color=OSCURO, zorder=5))
        ax.text(*p, NOMBRES[v], color="white", ha="center", va="center", fontsize=11, weight="bold", zorder=6)
        if v not in (s, t):
            if nueva[v] is not None and nueva[v] < V:
                lab = f"d→t = {nueva[v]}"
            else:
                lab = f"no llega a t; d→s = {nueva[v] - V}"
            ax.text(p[0], p[1] + .42 * (1 if p[1] >= 0 else -1.3), lab, ha="center", fontsize=8.5, color=VERDE)
    ax.set_xlim(-.5, 5.3); ax.set_ylim(-1.8, 1.8); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(f"Red residual del paso {PASO} (oscuras: hacia adelante; celestes: inversas)\n"
                 "y las distancias que usa el relabel global", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_residual_y_distancias.png"), dpi=130)
    plt.close(fig)


def fig3(cuentas):
    fig, ax = plt.subplots(figsize=(7.2, 4))
    nombres = list(cuentas)
    re = [cuentas[n]["reetiquetar"] for n in nombres]
    em = [cuentas[n]["saturante"] + cuentas[n]["no saturante"] for n in nombres]
    x = range(len(nombres))
    ax.bar(x, re, color=NARANJA, label="reetiquetados")
    ax.bar(x, em, bottom=re, color=AZUL, label="empujes")
    for i in x:
        ax.text(i, re[i] + em[i] + .15, f"{re[i]} + {em[i]} = {re[i] + em[i]}", ha="center", fontsize=9)
    ax.set_xticks(list(x)); ax.set_xticklabels(nombres)
    ax.set_ylabel(f"operaciones después del paso {PASO}")
    ax.set_ylim(0, max(r + m for r, m in zip(re, em)) + 1.5)
    ax.set_title("Lo que le falta al genérico según las alturas con que sigue", fontsize=10)
    ax.legend(fontsize=8.5); ax.grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_operaciones_ahorradas.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    diario, est = estado_del_paso(PASO)
    op, h, e, cap = est
    f = [cap[2 * i + 1] for i in range(len(EJEMPLO))]
    print(f"Paso {PASO} ({op}): alturas {dict(zip(NOMBRES, h))}, excesos {dict(zip(NOMBRES, e))}")
    print("  flujos:", dict(zip([NOMBRES[u] + NOMBRES[v] for u, v, _ in EJEMPLO], f)))
    print("  aristas residuales:", [f"{NOMBRES[u]}->{NOMBRES[v]}:{r}" + (" (inv)" if inv else "")
                                    for u, v, r, inv in residuales(cap)])
    hg, nueva = relabel_global(cap, h)
    print("  relabel global: distancias (t: base 0, s: base V) =", dict(zip(NOMBRES, nueva)),
          "-> alturas", dict(zip(NOMBRES, hg)))
    hs = huecos(h)
    print("  alturas vacías por debajo de V con alguien entre ellas y V:", hs)
    hgap = aplicar_gap(h, hs[0])
    assert all(aplicar_gap(h, k) == hgap for k in hs)
    print(f"  gap con el hueco {hs[0]} (cualquiera de {hs} da lo mismo): alturas {dict(zip(NOMBRES, hgap))}")
    cuentas, regs = {}, {}
    for nombre, hh in (("sin heurística", h), ("relabel global", hg), ("gap", hgap)):
        reg = []
        valor, hf, cu = generico_desde(hh, e, cap, reg)
        cuentas[nombre], regs[nombre] = cu, reg
        print(f"\n{nombre}: flujo final {valor}, operaciones después del paso {PASO}: {cu} "
              f"(empujes {cu['saturante'] + cu['no saturante']}, reetiquetados {cu['reetiquetar']})")
        for txt, h2, e2 in reg:
            print(f"    {txt:38} h = {h2}  e = {e2[1:4]}")
    base = cuentas["sin heurística"]
    for nombre in ("relabel global", "gap"):
        cu = cuentas[nombre]
        ahorro_e = (base["saturante"] + base["no saturante"]) - (cu["saturante"] + cu["no saturante"])
        ahorro_r = base["reetiquetar"] - cu["reetiquetar"]
        print(f"ahorro con {nombre}: {ahorro_e} empujes y {ahorro_r} reetiquetados")
    # en el código con gap del capítulo, el hueco aparece antes: cuando b sube de 2 a 4
    op11, h11, *_ = diario[11]
    print(f"\nen el paso 11 ({op11}) b sube de {diario[10][1][b]} a {h11[b]} y deja vacía la altura "
          f"{diario[10][1][b]}: huecos en ese momento {huecos(h11)}")
    fig1(est, hg, hgap, hs[0]); fig2(est, nueva); fig3(cuentas)
    guardar_salida()
