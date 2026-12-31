"""Ejercicio 7 (tema 2, clase 8): flujo factible con cotas inferiores.

Reducción: se agrega t -> s con capacidad INF; cada arista (u, v, lam, c) pasa a tener
capacidad c - lam; e(v) = (lo que entra de lam) - (lo que sale de lam); una superfuente S
manda e(v) a cada v con e(v) > 0 y cada v con e(v) < 0 manda -e(v) a un supersumidero T.
Hay flujo factible si y solo si el flujo máximo de S a T vale D = suma de los e(v) > 0.

- dinic del capítulo para el flujo máximo; f = lam + g se comprueba con assert.
- Fuerza bruta: enumera todos los flujos enteros con lam <= f <= c y conservación en los
  vértices internos (con t -> s, en todos), en 800 redes chicas al azar.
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

# Paleta: gris = arista de la red, morado = arista t->s, verde = superfuente S y sus aristas,
# rojo = supersumidero T y sus aristas, azul = flujo factible encontrado.
GRIS, MORADO, VERDE, ROJO, AZUL = "#555555", "#8e44ad", "#2e9e5b", "#d64545", "#2f6fdd"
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
def excesos(n, aristas):
    e = [0] * n
    for u, v, lam, c in aristas:
        e[v] += lam
        e[u] -= lam
    return e


def factible(n, aristas, s, t):
    """aristas: (u, v, lam, c). Devuelve (f o None, D, flujo máximo, red auxiliar, corte)."""
    if any(lam > c for _, _, lam, c in aristas):
        return None, None, None, None, None
    S, T = n, n + 1
    e = excesos(n, aristas)
    A = [(u, v, c - lam) for u, v, lam, c in aristas]
    A.append((t, s, INF))
    A += [(S, v, e[v]) for v in range(n) if e[v] > 0]
    A += [(v, T, -e[v]) for v in range(n) if e[v] < 0]
    D = sum(x for x in e if x > 0)
    val, (ady, hacia, cap) = dinic(n + 2, A, S, T)
    corte = sorted(alcanzables(ady, hacia, cap, S) - {S})
    if val < D:
        return None, D, val, A, corte
    f = [lam + cap[2 * i + 1] for i, (_, _, lam, _) in enumerate(aristas)]
    return f, D, val, A, corte


def es_factible(n, aristas, f, s, t):
    neto = [0] * n
    for (u, v, lam, c), x in zip(aristas, f):
        if not lam <= x <= c:
            return False
        neto[u] -= x; neto[v] += x
    return all(neto[v] == 0 for v in range(n) if v not in (s, t))


def bruto(n, aristas, s, t):
    rangos = [range(lam, c + 1) for _, _, lam, c in aristas]
    for f in itertools.product(*rangos):
        if es_factible(n, aristas, f, s, t):
            return list(f)
    return None


def red_al_azar(rng, n, m):
    pares = [(u, v) for u in range(n) for v in range(n) if u != v and v != 0 and u != n - 1]
    rng.shuffle(pares)
    A = []
    for u, v in pares[:m]:
        c = rng.randint(1, 4)
        lam = rng.randint(0, c) if rng.random() < .6 else 0
        A.append((u, v, lam, c))
    return A


# --- ejemplo -------------------------------------------------------------------------
NOM = "sabt"
s, a, b, t = range(4)
EJ = [(s, a, 1, 3), (s, b, 0, 2), (a, b, 2, 4), (a, t, 0, 2), (b, t, 1, 3)]
EJ_MALO = [(s, a, 0, 2), (a, b, 3, 4), (a, t, 0, 1), (b, t, 0, 2)]
POS = {s: (0, 0), a: (1.6, 1), b: (1.6, -1), t: (3.2, 0), 4: (-1, 2), 5: (4.2, -2)}


def flecha(ax, p, q, color, lw=1.8, rad=0.0, texto=None, desv=(0, 0), fs=9):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=14, color=color, lw=lw,
                                 shrinkA=17, shrinkB=17, connectionstyle=f"arc3,rad={rad}", zorder=2))
    if texto:
        mx, my = (p[0] + q[0]) / 2 + desv[0], (p[1] + q[1]) / 2 + desv[1]
        ax.text(mx, my, texto, ha="center", va="center", fontsize=fs, color=color,
                bbox=dict(fc="white", ec="none", pad=.3), zorder=4)


def nodo(ax, p, txt, color="#444"):
    ax.add_patch(plt.Circle(p, .22, color=color, zorder=5))
    ax.text(*p, txt, color="white", ha="center", va="center", fontsize=11, weight="bold", zorder=6)


DESV = {(s, a): (-.25, .2), (s, b): (-.25, -.2), (a, b): (.4, 0), (a, t): (.25, .2), (b, t): (.25, -.2)}


def fig1():
    e = excesos(4, EJ)
    f, D, val, A, _ = factible(4, EJ, s, t)
    fig, axs = plt.subplots(1, 2, figsize=(12.5, 4.6))
    ax = axs[0]
    for u, v, lam, c in EJ:
        flecha(ax, POS[u], POS[v], GRIS, texto=f"[{lam}, {c}]", desv=DESV[(u, v)])
    flecha(ax, POS[t], POS[s], MORADO, rad=-1.1, texto="t→s, ∞", desv=(0, -1.85))
    for v in range(4):
        nodo(ax, POS[v], NOMBRE(v))
        dy = -.42 if v == b else .38
        ax.text(POS[v][0] + (.45 if v == b else 0), POS[v][1] + dy, f"e = {e[v]:+d}", ha="center",
                fontsize=8.5, color="#333")
    ax.set_xlim(-.6, 3.8); ax.set_ylim(-2.9, 1.6); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("Red con cotas [λ, c] y la arista t→s;\ne(v) = λ que entra − λ que sale", fontsize=10)
    ax = axs[1]
    for u, v, lam, c in EJ:
        flecha(ax, POS[u], POS[v], GRIS, texto=f"{c - lam}", desv=DESV[(u, v)])
    flecha(ax, POS[t], POS[s], MORADO, rad=-1.1, texto="∞", desv=(0, -1.85))
    P2 = dict(POS); P2["S"] = (3.7, 1.9); P2["T"] = (-.5, 1.9)
    for v in range(4):
        if e[v] > 0:
            flecha(ax, P2["S"], POS[v], VERDE, texto=str(e[v]), desv=(.2, .15))
        if e[v] < 0:
            flecha(ax, POS[v], P2["T"], ROJO, texto=str(-e[v]), desv=(-.2, .15))
    for v in range(4):
        nodo(ax, POS[v], NOMBRE(v))
    nodo(ax, P2["S"], "S", VERDE); nodo(ax, P2["T"], "T", ROJO)
    ax.set_xlim(-.9, 4.1); ax.set_ylim(-2.9, 2.4); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(f"Red auxiliar: capacidades c − λ, S→v con e(v) > 0, v→T con e(v) < 0\n"
                 f"D = {D}; flujo máximo de S a T = {val}", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_construccion.png"), dpi=130)
    plt.close(fig)


def NOMBRE(v):
    return NOM[v]


def fig2():
    f, D, val, A, _ = factible(4, EJ, s, t)
    f2, D2, val2, A2, corte = factible(4, EJ_MALO, s, t)
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.2))
    ax = axs[0]
    for (u, v, lam, c), x in zip(EJ, f):
        flecha(ax, POS[u], POS[v], AZUL, lw=2.4, texto=f"{x} ∈ [{lam}, {c}]", desv=DESV[(u, v)])
    for v in range(4):
        nodo(ax, POS[v], NOMBRE(v))
    ax.set_xlim(-.6, 3.8); ax.set_ylim(-1.6, 1.6); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(f"Flujo factible f = λ + g (valor {f[0] + f[1]})", fontsize=10)
    ax = axs[1]
    DESV2 = {(s, a): (-.25, .2), (a, b): (.45, 0), (a, t): (.25, .2), (b, t): (.25, -.2)}
    for u, v, lam, c in EJ_MALO:
        flecha(ax, POS[u], POS[v], GRIS, texto=f"[{lam}, {c}]", desv=DESV2[(u, v)])
    for v in range(4):
        nodo(ax, POS[v], NOMBRE(v), ROJO if v == a else "#444")
    ax.set_xlim(-.6, 3.8); ax.set_ylim(-1.6, 1.6); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(f"Red sin flujo factible: a debe mandar ≥ 3 por a→b, y le entran ≤ 2\n"
                 f"D = {D2}, flujo máximo de S a T = {val2} < D", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_factible_y_no_factible.png"), dpi=130)
    plt.close(fig)


def fig3(tabla):
    fig, ax = plt.subplots(figsize=(6.4, 4))
    cats = ["factible\n(las dos)", "no factible\n(las dos)", "desacuerdo"]
    vals = [sum(1 for x in tabla if x == (True, True)), sum(1 for x in tabla if x == (False, False)),
            sum(1 for x in tabla if x[0] != x[1])]
    ax.bar(cats, vals, color=[AZUL, GRIS, ROJO])
    for i, v in enumerate(vals):
        ax.text(i, v + 5, str(v), ha="center", fontsize=10)
    ax.set_ylabel("redes")
    ax.set_title(f"Reducción contra fuerza bruta en {len(tabla)} redes chicas\n"
                 "(respalda la demostración, no la sustituye)", fontsize=10)
    ax.grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_comprobacion.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    e = excesos(4, EJ)
    f, D, val, A, _ = factible(4, EJ, s, t)
    print("Ejemplo: e(v) =", dict(zip(NOM, e)), "D =", D, "flujo máximo S->T =", val)
    print("  red auxiliar:", [(("S" if u == 4 else "T" if u == 5 else NOM[u]) + "->" +
                               ("S" if v == 4 else "T" if v == 5 else NOM[v]), c) for u, v, c in A])
    print("  flujo factible f =", dict(zip([NOM[u] + NOM[v] for u, v, _, _ in EJ], f)),
          "valor", f[0] + f[1])
    assert es_factible(4, EJ, f, s, t)
    f2, D2, val2, A2, corte2 = factible(4, EJ_MALO, s, t)
    print("Ejemplo sin solución: e(v) =", dict(zip(NOM, excesos(4, EJ_MALO))), "D =", D2,
          "flujo máximo =", val2, "| lado de S del corte:",
          ["S" if v == 4 else "T" if v == 5 else NOM[v] for v in corte2])
    assert f2 is None and bruto(4, EJ_MALO, s, t) is None
    rng = random.Random(7)
    tabla = []
    for _ in range(800):
        n = rng.randint(3, 5)
        A = red_al_azar(rng, n, rng.randint(2, 7))
        f, *_ = factible(n, A, 0, n - 1)
        fb = bruto(n, A, 0, n - 1)
        if f is not None:
            assert es_factible(n, A, f, 0, n - 1)
        tabla.append((f is not None, fb is not None))
        assert (f is None) == (fb is None)
    print(f"800 redes al azar: {sum(1 for x in tabla if x[0])} factibles y "
          f"{sum(1 for x in tabla if not x[0])} no factibles; la reducción coincide con la "
          f"fuerza bruta en todas y el f = lam + g que devuelve cumple las cotas y la conservación")
    fig1(); fig2(); fig3(tabla)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
