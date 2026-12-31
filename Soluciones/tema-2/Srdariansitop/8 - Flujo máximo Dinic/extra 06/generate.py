"""Ejercicio 6 (tema 2, clase 8): Menger, versión de vértices, con flujo máximo.

- Construye la red desdoblada: v_in -> v_out con capacidad 1 para cada v distinto de u y w,
  y out(x) -> in(y) con capacidad INF (o con otra capacidad, para comparar) por cada arista.
- Calcula el flujo máximo con el dinic del capítulo, descompone el flujo en caminos de G y
  lee el separador del corte de la residual final.
- Compara contra fuerza bruta: máximo de caminos internamente disjuntos (enumerando caminos
  simples) y mínimo separador (enumerando subconjuntos), en 600 grafos dirigidos al azar.
"""
import builtins
import itertools
import os
import random
import sys
from collections import deque

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch

sys.setrecursionlimit(10000)
_SALIDA = []


def print(*a, **k):
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: azul = arista de desdoblamiento (capacidad 1), gris = arista original (infinita),
# verde/morado = caminos disjuntos, rojo = vértices del separador (corte mínimo),
# sombreado amarillo = lado S del corte.
AZUL, GRIS, ROJO, AMARILLO = "#2f6fdd", "#9aa5b1", "#d64545", "#fff3c4"
CAMINOS = ["#2e9e5b", "#8e44ad", "#e08a1e", "#c2417a"]
INF = float("inf")


# --- código del capítulo ------------------------------------------------------------
def red(n, aristas):
    ady = [[] for _ in range(n)]
    hacia, cap = [], []
    for u, v, c in aristas:
        ady[u].append(len(hacia)); hacia.append(v); cap.append(c)
        ady[v].append(len(hacia)); hacia.append(u); cap.append(0)
    return ady, hacia, cap


def niveles(ady, hacia, cap, s):
    nivel = [-1] * len(ady)
    nivel[s] = 0
    cola = deque([s])
    while cola:
        u = cola.popleft()
        for e in ady[u]:
            if cap[e] > 0 and nivel[hacia[e]] < 0:
                nivel[hacia[e]] = nivel[u] + 1
                cola.append(hacia[e])
    return nivel


def empujar(u, x, t, ady, hacia, cap, nivel, it):
    if u == t:
        return x
    while it[u] < len(ady[u]):
        e = ady[u][it[u]]
        v = hacia[e]
        if cap[e] > 0 and nivel[v] == nivel[u] + 1:
            y = empujar(v, min(x, cap[e]), t, ady, hacia, cap, nivel, it)
            if y > 0:
                cap[e] -= y
                cap[e ^ 1] += y
                return y
        it[u] += 1
    return 0


def dinic(n, aristas, s, t):
    R = red(n, aristas)
    ady, hacia, cap = R
    total = 0
    while True:
        nivel = niveles(ady, hacia, cap, s)
        if nivel[t] < 0:
            return total, R
        it = [0] * n
        while (y := empujar(s, INF, t, ady, hacia, cap, nivel, it)) > 0:
            total += y


def alcanzables(ady, hacia, cap, s):
    vistos, pila = {s}, [s]
    while pila:
        x = pila.pop()
        for e in ady[x]:
            if cap[e] > 0 and hacia[e] not in vistos:
                vistos.add(hacia[e])
                pila.append(hacia[e])
    return vistos


# --- la reducción -------------------------------------------------------------------
def desdoblar(n, arcos, u, w, cap_original=INF):
    """Vértices de la red: v_in = 2v, v_out = 2v + 1. La fuente es u_out y el sumidero w_in.
    Devuelve (N, aristas de la red, cuántas son de desdoblamiento)."""
    A = [(2 * v, 2 * v + 1, 1) for v in range(n) if v not in (u, w)]
    k = len(A)
    A += [(2 * x + 1, 2 * y, cap_original) for x, y in arcos]
    return 2 * n, A, k


def menger_flujo(n, arcos, u, w, cap_original=INF):
    N, A, k = desdoblar(n, arcos, u, w, cap_original)
    val, (ady, hacia, cap) = dinic(N, A, 2 * u + 1, 2 * w)
    # descomposición en caminos (flujo entero)
    flujo = {}
    for i, (x, y, _) in enumerate(A):
        if cap[2 * i + 1] > 0:
            flujo[(x, y)] = cap[2 * i + 1]
    caminos = []
    for _ in range(int(val)):
        x, cam = 2 * u + 1, [u]
        while x != 2 * w:
            y = next(b for (a, b), f in flujo.items() if a == x and f > 0)
            flujo[(x, y)] -= 1
            if y % 2 == 0 and y != 2 * w and y + 1 != x:   # entramos a v_in: es un vértice de G
                cam.append(y // 2)
            x = y
        cam.append(w)
        caminos.append(cam)
    S = alcanzables(ady, hacia, cap, 2 * u + 1)
    corte = [(x, y, c) for x, y, c in A if x in S and y not in S]
    separador = sorted(x // 2 for x, y, c in corte if y == x + 1 and x % 2 == 0)
    usa_originales = any(not (y == x + 1 and x % 2 == 0) for x, y, c in corte)
    return val, caminos, separador, usa_originales, S, corte


# --- fuerza bruta -------------------------------------------------------------------
def caminos_simples(n, arcos, u, w):
    sal = {v: [] for v in range(n)}
    for x, y in arcos:
        sal[x].append(y)
    res = []

    def dfs(x, cam):
        if x == w:
            res.append(cam[:])
            return
        for y in sal[x]:
            if y not in cam:
                cam.append(y); dfs(y, cam); cam.pop()
    dfs(u, [u])
    return res


def max_disjuntos_bruto(n, arcos, u, w):
    cams = [frozenset(c[1:-1]) for c in caminos_simples(n, arcos, u, w)]
    cams = list(set(cams))          # solo importan los vértices internos
    mejor = 0

    def rec(i, usados, k):
        nonlocal mejor
        if k + (len(cams) - i) <= mejor:
            return
        if i == len(cams):
            mejor = max(mejor, k)
            return
        if not (cams[i] & usados):
            rec(i + 1, usados | cams[i], k + 1)
        rec(i + 1, usados, k)
    rec(0, frozenset(), 0)
    return mejor


def alcanza(n, arcos, u, w, quitados):
    vistos, pila = {u}, [u]
    while pila:
        x = pila.pop()
        for a, b in arcos:
            if a == x and b not in vistos and b not in quitados:
                vistos.add(b); pila.append(b)
    return w in vistos


def min_separador_bruto(n, arcos, u, w):
    otros = [v for v in range(n) if v not in (u, w)]
    for k in range(len(otros) + 1):
        for X in itertools.combinations(otros, k):
            if not alcanza(n, arcos, u, w, set(X)):
                return k
    raise AssertionError("no hay separador")


def grafo_al_azar(rng, n, p):
    u, w = 0, n - 1
    return [(x, y) for x in range(n) for y in range(n)
            if x != y and (x, y) != (u, w) and rng.random() < p]


# --- ejemplo -------------------------------------------------------------------------
NOM = ["u", "a", "b", "c", "d", "e", "w"]
_I = {x: i for i, x in enumerate(NOM)}
EJ = [(_I[x], _I[y]) for x, y in [("u", "a"), ("u", "b"), ("u", "c"), ("a", "d"), ("b", "d"),
                                   ("b", "e"), ("c", "e"), ("d", "w"), ("e", "w")]]
PG = {"u": (0, 0), "a": (1, 1), "b": (1, 0), "c": (1, -1), "d": (2.2, .6), "e": (2.2, -.6), "w": (3.2, 0)}


def flecha(ax, p, q, color, lw=1.8, ls="-", shrink=14):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=13, color=color, lw=lw,
                                 linestyle=ls, shrinkA=shrink, shrinkB=shrink, zorder=2))


def circulo(ax, p, txt, color="#444", r=.17, fs=10):
    ax.add_patch(plt.Circle(p, r, color=color, zorder=5))
    ax.text(*p, txt, color="white", ha="center", va="center", fontsize=fs, weight="bold", zorder=6)


def pos_desdoblada():
    P = {}
    for v, (x, y) in PG.items():
        i = _I[v]
        if v == "u":
            P[2 * i + 1] = (x * 2, y)
        elif v == "w":
            P[2 * i] = (x * 2, y)
        else:
            P[2 * i] = (x * 2 - .35, y)
            P[2 * i + 1] = (x * 2 + .35, y)
    return P


def nombre_desdoblado(z):
    v = NOM[z // 2]
    if v in ("u", "w"):
        return v
    return v + ("ᵢ" if z % 2 == 0 else "ₒ")


def fig1():
    fig, axs = plt.subplots(1, 2, figsize=(12.5, 4))
    ax = axs[0]
    for x, y in EJ:
        flecha(ax, PG[NOM[x]], PG[NOM[y]], "#555")
    for v, p in PG.items():
        circulo(ax, p, v, r=.2)
    ax.set_xlim(-.4, 3.6); ax.set_ylim(-1.4, 1.4); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("El grafo G (no hay arista u→w)", fontsize=10)
    ax = axs[1]
    P = pos_desdoblada()
    N, A, k = desdoblar(len(NOM), EJ, _I["u"], _I["w"])
    for x, y, c in A:
        if c == 1:
            flecha(ax, P[x], P[y], AZUL, lw=2.6, shrink=9)
            ax.text((P[x][0] + P[y][0]) / 2, P[x][1] + .2, "1", color=AZUL, ha="center", fontsize=9)
        else:
            flecha(ax, P[x], P[y], GRIS, lw=1.4, shrink=9)
    for z, p in P.items():
        circulo(ax, p, nombre_desdoblado(z), r=.15, fs=8)
    ax.text(3.3, -1.3, "azul: v_in→v_out, capacidad 1      gris: aristas de G, capacidad ∞",
            ha="center", fontsize=8.5)
    ax.set_xlim(-.4, 6.8); ax.set_ylim(-1.5, 1.4); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("La red desdoblada G' (fuente u, sumidero w)", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_desdoblamiento.png"), dpi=130)
    plt.close(fig)


def fig2():
    val, caminos, sep, _, S, corte = menger_flujo(len(NOM), EJ, _I["u"], _I["w"])
    fig, axs = plt.subplots(1, 2, figsize=(12, 4))
    ax = axs[0]
    for x, y in EJ:
        flecha(ax, PG[NOM[x]], PG[NOM[y]], GRIS, lw=1.2)
    for i, cam in enumerate(caminos):
        for x, y in zip(cam, cam[1:]):
            flecha(ax, PG[NOM[x]], PG[NOM[y]], CAMINOS[i], lw=3)
    for v, p in PG.items():
        circulo(ax, p, v, r=.2)
    ax.set_xlim(-.4, 3.6); ax.set_ylim(-1.4, 1.4); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(f"Flujo máximo = {val}: caminos " + ",  ".join(" ".join(NOM[v] for v in c) for c in caminos),
                 fontsize=10)
    ax = axs[1]
    P = pos_desdoblada()
    for z in S:
        ax.add_patch(plt.Circle(P[z], .3, color=AMARILLO, zorder=1))
    N, A, k = desdoblar(len(NOM), EJ, _I["u"], _I["w"])
    en_corte = {(x, y) for x, y, c in corte}
    for x, y, c in A:
        if (x, y) in en_corte:
            flecha(ax, P[x], P[y], ROJO, lw=3.2, shrink=9)
        else:
            flecha(ax, P[x], P[y], AZUL if c == 1 else GRIS, lw=1.6 if c == 1 else 1.1, shrink=9)
    for z, p in P.items():
        circulo(ax, p, nombre_desdoblado(z), color=ROJO if (z // 2) in sep and NOM[z // 2] not in "uw" else "#444",
                r=.15, fs=8)
    ax.set_xlim(-.4, 6.8); ax.set_ylim(-1.5, 1.4); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(f"Corte de la residual final (S sombreado): capacidad {len(corte)}, "
                 f"separador {{{', '.join(NOM[v] for v in sep)}}}", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_caminos_y_separador.png"), dpi=130)
    plt.close(fig)


def fig3(tabla):
    fig, axs = plt.subplots(1, 2, figsize=(11, 4))
    ks = sorted(set(x[0] for x in tabla))
    axs[0].bar(ks, [sum(1 for x in tabla if x[0] == k) for k in ks], color=AZUL)
    axs[0].set_xlabel("valor común: caminos disjuntos = separador mínimo = flujo")
    axs[0].set_ylabel("grafos")
    axs[0].set_title(f"{len(tabla)} grafos: las tres cantidades coinciden en todos", fontsize=10)
    axs[0].grid(alpha=.3, axis="y")
    cats = ["∞", "V − 1", "1"]
    vals = [sum(x[i] for x in tabla) for i in (1, 2, 3)]
    axs[1].bar(cats, vals, color=[AZUL, AZUL, ROJO])
    for i, v in enumerate(vals):
        axs[1].text(i, v + .5, str(v), ha="center", fontsize=10)
    axs[1].set_xlabel("capacidad de las aristas originales")
    axs[1].set_ylabel("grafos")
    axs[1].set_title("¿El corte de la residual usa aristas originales?", fontsize=10)
    axs[1].grid(alpha=.3, axis="y")
    fig.suptitle("Comprobación contra fuerza bruta (respalda la demostración, no la sustituye)", fontsize=10.5)
    fig.tight_layout(rect=[0, 0, 1, .92])
    fig.savefig(os.path.join(OUT, "fig3_comprobacion.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    val, caminos, sep, usa, S, corte = menger_flujo(len(NOM), EJ, _I["u"], _I["w"])
    print("Ejemplo: flujo", val, "| caminos", [" ".join(NOM[v] for v in c) for c in caminos],
          "| separador", [NOM[v] for v in sep], "| corte", [(nombre_desdoblado(x), nombre_desdoblado(y)) for x, y, c in corte])
    print("  fuerza bruta: caminos disjuntos", max_disjuntos_bruto(len(NOM), EJ, 0, 6),
          "separador mínimo", min_separador_bruto(len(NOM), EJ, 0, 6))
    rng = random.Random(6)
    tabla, ejemplo_1 = [], None
    for _ in range(600):
        n = rng.randint(3, 8)
        arcos = grafo_al_azar(rng, n, rng.choice([.2, .35, .5, .7]))
        u, w = 0, n - 1
        b1 = max_disjuntos_bruto(n, arcos, u, w)
        b2 = min_separador_bruto(n, arcos, u, w)
        v_inf, cams, sep, usa_inf, _, _ = menger_flujo(n, arcos, u, w)
        v_V, _, _, usa_V, _, _ = menger_flujo(n, arcos, u, w, cap_original=n - 1)
        v_1, _, _, usa_1, _, cor1 = menger_flujo(n, arcos, u, w, cap_original=1)
        assert b1 == b2 == v_inf == len(cams) == len(sep) == v_V == v_1
        # los caminos son caminos de G sin vértices internos comunes
        internos = [v for c in cams for v in c[1:-1]]
        assert len(internos) == len(set(internos))
        assert all((x, y) in arcos for c in cams for x, y in zip(c, c[1:]))
        assert not alcanza(n, arcos, u, w, set(sep))
        assert not usa_inf and not usa_V
        if usa_1 and ejemplo_1 is None:
            ejemplo_1 = (n, arcos, cor1)
        tabla.append((b1, usa_inf, usa_V, usa_1))
    print(f"600 grafos dirigidos al azar (3 a 8 vértices): caminos disjuntos (bruto) = separador "
          f"mínimo (bruto) = flujo con capacidad INF, V-1 y 1, en todos")
    print("  el corte de la residual usa aristas originales: con INF", sum(x[1] for x in tabla),
          ", con V-1", sum(x[2] for x in tabla), ", con 1", sum(x[3] for x in tabla))
    if ejemplo_1:
        n, arcos, cor1 = ejemplo_1
        print(f"  ejemplo con capacidad 1: n={n}, arcos={arcos}, corte (vértices de G': 2v = v_in, "
              f"2v+1 = v_out) = {[(x, y) for x, y, c in cor1]}")
    fig1(); fig2(); fig3(tabla)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
