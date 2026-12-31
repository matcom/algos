"""Ejercicio 1 (tema 2, clase 9): traza del genérico de push-relabel.

Red s, a, b, c, t con s->a 3, s->b 3, a->b 2, a->c 2, b->c 1, b->t 2, c->t 3.
El `generico` del capítulo ya elige el activo de menor número (a, b, c) y la primera
arista admisible en el orden de creación, inversas incluidas, así que es exactamente la
regla del enunciado. Se reconstruye del `diario` qué vértice y qué arista tocó cada paso,
se imprime la tabla de la traza y se dibujan las alturas paso a paso.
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

# Paleta: rojo = vértice activo (con su exceso), gris oscuro = inactivo, azul oscuro =
# arista saturada, celeste = arista con algo de flujo, gris claro = sin flujo,
# verde = la arista o el vértice que tocó el paso, línea roja = altura V.
ROJO, OSCURO, AZUL, CELESTE, CLARO, VERDE = "#d64545", "#444444", "#1f3f8f", "#7fb3e6", "#c8ced6", "#2e9e5b"
NARANJA, MORADO = "#e08a1e", "#8e44ad"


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
s, a, b, c, t = range(5)
RED1 = [(s, a, 3), (s, b, 3), (a, b, 2), (a, c, 2), (b, c, 1), (b, t, 2), (c, t, 3)]


def reconstruir(R, diario):
    """Para cada paso: (operación, vértice, arista (u, v) o None, cantidad)."""
    pasos = []
    for (op0, h0, e0, c0), (op, h1, e1, c1) in zip(diario, diario[1:]):
        if op == "reetiquetar":
            u = next(v for v in range(R.n) if h1[v] != h0[v])
            pasos.append((op, u, None, h1[u] - h0[u]))
        else:
            k = next(k for k in range(len(c0)) if c1[k] < c0[k])
            u, v = R.dst[k ^ 1], R.dst[k]
            pasos.append((op, u, (u, v, k), c0[k] - c1[k]))
    return pasos


def flujo_de(diario_cap):
    """Flujo de cada arista original: lo que tiene su inversa (posición 2i + 1)."""
    return [diario_cap[2 * i + 1] for i in range(len(RED1))]


def correr():
    R = red_de(5, RED1)
    diario = []
    valor, h, cuenta = generico(R, s, t, vigilar=True, diario=diario)
    return R, diario, valor, h, cuenta


XS = {s: 0, a: 1.2, b: 2.4, c: 3.6, t: 4.8}


def dibujar_estado(ax, estado, paso=None, n_paso=0, total=0):
    op, h, e, cap = estado
    f = flujo_de(cap)
    ax.axhline(5, color=ROJO, lw=1, ls="--", alpha=.6)
    ax.text(5.45, 5.15, "V = 5", color=ROJO, fontsize=8, va="bottom")
    for (u, v, cc), x in zip(RED1, f):
        col = AZUL if x == cc else (CELESTE if x > 0 else CLARO)
        lw = 2.6 if x > 0 else 1.4
        if paso and paso[2] and {paso[2][0], paso[2][1]} == {u, v}:
            col, lw = VERDE, 3.4
        ax.add_patch(FancyArrowPatch((XS[u], h[u]), (XS[v], h[v]), arrowstyle="-|>", mutation_scale=12,
                                     color=col, lw=lw, shrinkA=14, shrinkB=14,
                                     connectionstyle="arc3,rad=0.12", zorder=2))
        mx, my = (XS[u] + XS[v]) / 2, (h[u] + h[v]) / 2
        ax.text(mx, my + .22, f"{x}/{cc}", fontsize=7, ha="center", color="#333", zorder=3,
                bbox=dict(fc="white", ec="none", pad=.1, alpha=.8))
    for v in range(5):
        activo = v not in (s, t) and e[v] > 0
        borde = VERDE if paso and paso[1] == v else "white"
        ax.scatter([XS[v]], [h[v]], s=620, c=ROJO if activo else OSCURO, edgecolors=borde, linewidths=3,
                   zorder=5)
        ax.text(XS[v], h[v], NOMBRES[v], color="white", ha="center", va="center", fontsize=11,
                weight="bold", zorder=6)
        if activo:
            ax.text(XS[v] + .36, h[v] - .32, f"e={e[v]}", color=ROJO, fontsize=8.5, zorder=6)
    ax.set_xlim(-.6, 5.9); ax.set_ylim(-.7, 7.2)
    ax.set_xticks([]); ax.set_ylabel("altura h")
    ax.set_yticks(range(8)); ax.grid(alpha=.25, axis="y")
    if paso is None:
        ax.set_title("Inicio: h(s) = 5, aristas de s saturadas", fontsize=10)
    else:
        opn, u, ar, d = paso
        if opn == "reetiquetar":
            txt = f"reetiquetar {NOMBRES[u]}: h({NOMBRES[u]}) = {h[u]}"
        else:
            txt = f"empujar {d} por {NOMBRES[ar[0]]}→{NOMBRES[ar[1]]} ({opn})"
        ax.set_title(f"Paso {n_paso} de {total}: {txt}", fontsize=10)


def fig1():
    fig, axs = plt.subplots(1, 2, figsize=(12, 4))
    P = {s: (0, 0), a: (1.6, 1.1), b: (1.6, -1.1), c: (3.2, 1.1), t: (4.8, 0)}
    R, diario, valor, h, cuenta = correr()
    ffin = flujo_de(diario[-1][3])
    for ax, tit, flujos in ((axs[0], "La red del ejercicio (capacidades)", None),
                            (axs[1], f"Flujo final, valor {valor} (flujo/capacidad)", ffin)):
        for i, (u, v, cc) in enumerate(RED1):
            x = None if flujos is None else flujos[i]
            col = OSCURO if x is None else (AZUL if x == cc else (CELESTE if x > 0 else CLARO))
            ax.add_patch(FancyArrowPatch(P[u], P[v], arrowstyle="-|>", mutation_scale=14, color=col, lw=2,
                                         shrinkA=15, shrinkB=15, zorder=2))
            mx, my = (P[u][0] + P[v][0]) / 2, (P[u][1] + P[v][1]) / 2
            ax.text(mx + .12, my + .12, str(cc) if x is None else f"{x}/{cc}", fontsize=9,
                    bbox=dict(fc="white", ec="none", pad=.15), zorder=3)
        for v, p in P.items():
            ax.add_patch(plt.Circle(p, .24, color=OSCURO, zorder=5))
            ax.text(*p, NOMBRES[v], color="white", ha="center", va="center", fontsize=11, weight="bold", zorder=6)
        ax.set_xlim(-.5, 5.3); ax.set_ylim(-1.6, 1.6); ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(tit, fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_red_y_flujo_final.png"), dpi=130)
    plt.close(fig)


def fig2():
    R, diario, valor, h, cuenta = correr()
    pasos = reconstruir(R, diario)
    cuadros = []
    for i, estado in enumerate(diario):
        fig, ax = plt.subplots(figsize=(7, 4.6))
        dibujar_estado(ax, estado, None if i == 0 else pasos[i - 1], i, len(pasos))
        fig.tight_layout()
        fig.savefig(os.path.join(OUT, "_tmp.png"), dpi=95)
        plt.close(fig)
        cuadros.append(Image.open(os.path.join(OUT, "_tmp.png")).convert("P", palette=Image.ADAPTIVE))
    cuadros[0].save(os.path.join(OUT, "fig2_traza.gif"), save_all=True, append_images=cuadros[1:],
                    duration=[1500] + [1100] * (len(cuadros) - 2) + [2500], loop=0)
    os.remove(os.path.join(OUT, "_tmp.png"))


def fig3():
    R, diario, valor, h, cuenta = correr()
    pasos = reconstruir(R, diario)
    phi = [sum(hh[v] for v in (a, b, c) if ee[v] > 0) for _, hh, ee, _ in diario]
    col = {"reetiquetar": NARANJA, "saturante": AZUL, "no saturante": VERDE}
    fig, axs = plt.subplots(1, 2, figsize=(11.5, 4), gridspec_kw={"width_ratios": [2.3, 1]})
    for i, (op, *_r) in enumerate(pasos):
        axs[0].plot([i, i + 1], [phi[i], phi[i + 1]], color=col[op], lw=2.5)
    for op, cc in col.items():
        axs[0].plot([], [], color=cc, lw=2.5, label=op)
    axs[0].scatter(range(len(phi)), phi, color="#333", s=10, zorder=3)
    axs[0].set_xlabel("paso"); axs[0].set_ylabel("Φ = suma de alturas de los activos")
    axs[0].set_title("El potencial Φ de la §8 durante la traza", fontsize=10)
    axs[0].legend(fontsize=8); axs[0].grid(alpha=.3)
    ops = list(col)
    axs[1].bar(range(3), [cuenta[o] for o in ops], color=[col[o] for o in ops])
    for i, o in enumerate(ops):
        axs[1].text(i, cuenta[o] + .15, str(cuenta[o]), ha="center")
    axs[1].set_xticks(range(3)); axs[1].set_xticklabels(ops, fontsize=8.5)
    axs[1].set_title(f"Operaciones: {sum(cuenta.values())} en total", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_potencial_y_cuentas.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    R, diario, valor, h, cuenta = correr()
    pasos = reconstruir(R, diario)
    print("Orden de las aristas de cada vértice (ady, con inversas):")
    for u in range(5):
        print(f"  {NOMBRES[u]}: " + ", ".join(f"{NOMBRES[u]}->{NOMBRES[R.dst[k]]}" + (" (inv)" if k % 2 else "")
                                             for k in R.ady[u]))
    print("paso | operación | alturas s a b c t | excesos a b c | recibido por t")
    _, h0, e0, _ = diario[0]
    print(f"   0 | inicio: saturar s->a, s->b | {h0} | {e0[1:4]} | {e0[4]}")
    for i, ((op, u, ar, d), (_, hh, ee, _)) in enumerate(zip(pasos, diario[1:]), start=1):
        if op == "reetiquetar":
            txt = f"reetiquetar {NOMBRES[u]} (sube {d})"
        else:
            txt = f"empujar {d} por {NOMBRES[ar[0]]}->{NOMBRES[ar[1]]}" + (" (inv)" if ar[2] % 2 else "") + f", {op}"
        print(f"  {i:2} | {txt} | {hh} | {ee[1:4]} | {ee[4]}")
    print("cuenta:", cuenta, "total", sum(cuenta.values()))
    print("flujo final:", valor, "| por arista:", dict(zip([NOMBRES[u] + NOMBRES[v] for u, v, _ in RED1],
                                                         flujo_de(diario[-1][3]))))
    print("alturas finales:", dict(zip(NOMBRES, h)), "| devuelto a s:", diario[-1][2][s])
    print("corte mínimo por fuerza bruta:", corte_minimo_bruto(5, RED1, s, t))
    fig1(); fig2(); fig3()
    guardar_salida()
