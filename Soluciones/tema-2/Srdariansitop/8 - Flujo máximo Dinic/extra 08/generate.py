"""Ejercicio 8 (tema 2, clase 8): selección de proyectos (clausura de peso máximo) como
corte mínimo.

Red: s -> i con capacidad p_i si p_i > 0; i -> t con capacidad -p_i si p_i < 0;
i -> j con capacidad INF si el proyecto i exige el j. Ganancia máxima = P - corte mínimo,
con P = suma de las ganancias positivas; el conjunto óptimo es el lado de s del corte de
la residual final (sin s).

- dinic del capítulo contra la enumeración de los 2^n conjuntos, n <= 12.
- Comprueba también, por enumeración, que los cortes de capacidad finita son exactamente los
  conjuntos cerrados y que su capacidad es P - ganancia.
"""
import builtins
import os
import random
import sys
import time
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

# Paleta: verde = proyecto con ganancia positiva / arista s->i, rojo = ganancia negativa /
# arista i->t, gris = prerrequisito (capacidad INF), amarillo = conjunto elegido,
# naranja = aristas del corte mínimo, azul/morado = las dos curvas de tiempo.
VERDE, ROJO, GRIS, AMARILLO, NARANJA = "#2e9e5b", "#d64545", "#777777", "#fff3c4", "#e08a1e"
AZUL, MORADO = "#2f6fdd", "#8e44ad"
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
def red_proyectos(p, exige):
    """Proyectos 0..n-1, s = n, t = n + 1. exige: lista de pares (i, j): i exige j."""
    n = len(p)
    s, t = n, n + 1
    A = [(s, i, p[i]) for i in range(n) if p[i] > 0]
    A += [(i, t, -p[i]) for i in range(n) if p[i] < 0]
    A += [(i, j, INF) for i, j in exige]
    return n + 2, A, s, t


def mejor_por_corte(p, exige):
    N, A, s, t = red_proyectos(p, exige)
    corte, (ady, hacia, cap) = dinic(N, A, s, t)
    P = sum(x for x in p if x > 0)
    elegido = sorted(alcanzables(ady, hacia, cap, s) - {s})
    return P - corte, elegido, corte, P


def es_cerrado(mask, req):
    """req[i] = máscara de los proyectos que exige i."""
    m = mask
    while m:
        i = (m & -m).bit_length() - 1
        if req[i] & ~mask:
            return False
        m &= m - 1
    return True


def ganancia(mask, p):
    return sum(p[i] for i in range(len(p)) if mask >> i & 1)


def mejor_por_enumeracion(p, exige):
    n = len(p)
    req = [0] * n
    for i, j in exige:
        req[i] |= 1 << j
    mejor, arg = 0, 0
    for mask in range(1 << n):
        if es_cerrado(mask, req):
            g = ganancia(mask, p)
            if g > mejor:
                mejor, arg = g, mask
    return mejor, [i for i in range(n) if arg >> i & 1]


def capacidad_corte(mask, p, exige):
    """Capacidad del corte con lado de s = {s} U proyectos de mask."""
    c = 0
    for i, x in enumerate(p):
        dentro = mask >> i & 1
        if x > 0 and not dentro:
            c += x
        if x < 0 and dentro:
            c += -x
    for i, j in exige:
        if mask >> i & 1 and not mask >> j & 1:
            c = INF
    return c


def instancia_al_azar(rng, n):
    p = [rng.randint(-10, 10) for _ in range(n)]
    exige = [(i, j) for i in range(n) for j in range(n) if i != j and rng.random() < 1.5 / n]
    return p, exige


# --- ejemplo -------------------------------------------------------------------------
NOM = ["A", "B", "C", "D", "E", "F"]
P_EJ = [10, 7, -4, -6, 3, -5]
EXIGE_EJ = [(0, 2), (0, 3), (1, 3), (4, 5)]          # A exige C y D, B exige D, E exige F
POS = {0: (1.3, 1.6), 1: (1.3, 0.2), 4: (1.3, -1.4), 2: (3, 1.6), 3: (3, 0.2), 5: (3, -1.4),
       6: (0, 0.1), 7: (4.3, 0.1)}


def flecha(ax, p, q, color, lw=1.8, texto=None, desv=(0, .12), ls="-", rad=0.0):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=14, color=color, lw=lw, linestyle=ls,
                                 shrinkA=17, shrinkB=17, connectionstyle=f"arc3,rad={rad}", zorder=2))
    if texto:
        ax.text((p[0] + q[0]) / 2 + desv[0], (p[1] + q[1]) / 2 + desv[1], texto, ha="center", va="center",
                fontsize=9, color=color, bbox=dict(fc="white", ec="none", pad=.2), zorder=4)


def dibujar(ax, elegido=None, corte=False):
    n = len(P_EJ)
    if elegido is not None:
        for i in list(elegido) + [6]:
            ax.add_patch(plt.Circle(POS[i], .34, color=AMARILLO, zorder=1))
    sel = set(elegido or [])
    for i, x in enumerate(P_EJ):
        if x > 0:
            cruza = corte and i not in sel
            flecha(ax, POS[6], POS[i], NARANJA if cruza else VERDE, lw=3 if cruza else 1.8, texto=str(x),
                   desv=(-.15, .15))
        else:
            cruza = corte and i in sel
            flecha(ax, POS[i], POS[7], NARANJA if cruza else ROJO, lw=3 if cruza else 1.8, texto=str(-x),
                   desv=(.15, .15))
    for i, j in EXIGE_EJ:
        flecha(ax, POS[i], POS[j], GRIS, lw=1.5, texto="∞", ls="--")
    for i in range(n):
        col = VERDE if P_EJ[i] > 0 else ROJO
        ax.add_patch(plt.Circle(POS[i], .24, color=col, zorder=5))
        ax.text(*POS[i], NOM[i], color="white", ha="center", va="center", fontsize=11, weight="bold", zorder=6)
        ax.text(POS[i][0], POS[i][1] - .4, f"{P_EJ[i]:+d}", ha="center", fontsize=8.5, color=col)
    for v, nm in ((6, "s"), (7, "t")):
        ax.add_patch(plt.Circle(POS[v], .24, color="#444", zorder=5))
        ax.text(*POS[v], nm, color="white", ha="center", va="center", fontsize=11, weight="bold", zorder=6)
    ax.set_xlim(-.5, 4.8); ax.set_ylim(-2.1, 2.2); ax.set_aspect("equal"); ax.axis("off")


def fig1():
    fig, ax = plt.subplots(figsize=(6.6, 5))
    dibujar(ax)
    ax.set_title("Seis proyectos: A exige C y D, B exige D, E exige F\n"
                 "s→i con p_i > 0, i→t con −p_i si p_i < 0, i→j con ∞ si i exige j", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_red_de_proyectos.png"), dpi=130)
    plt.close(fig)


def fig2():
    g, elegido, corte, P = mejor_por_corte(P_EJ, EXIGE_EJ)
    fig, ax = plt.subplots(figsize=(6.6, 5))
    dibujar(ax, elegido, corte=True)
    ax.set_title(f"Corte mínimo = {corte} (naranja); lado de s sombreado = {{{', '.join(NOM[i] for i in elegido)}}}\n"
                 f"ganancia = P − corte = {P} − {corte} = {g}", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_corte_y_conjunto.png"), dpi=130)
    plt.close(fig)


def fig3(pares, tiempos):
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2))
    axs[0].scatter([x[0] for x in pares], [x[1] for x in pares], s=12, alpha=.5, color=AZUL)
    m = max(max(x) for x in pares)
    axs[0].plot([0, m], [0, m], color=NARANJA, lw=1.5)
    axs[0].set_xlabel("ganancia máxima por enumeración de los 2^n conjuntos")
    axs[0].set_ylabel("ganancia máxima por corte mínimo (dinic)")
    axs[0].set_title(f"{len(pares)} instancias, n ≤ 12: coinciden todas", fontsize=10)
    axs[0].grid(alpha=.3)
    ns = sorted(tiempos)
    axs[1].semilogy(ns, [tiempos[n][0] * 1e3 for n in ns], "o-", color=MORADO, label="enumeración 2^n")
    axs[1].semilogy(ns, [tiempos[n][1] * 1e3 for n in ns], "s-", color=AZUL, label="corte mínimo (dinic)")
    axs[1].set_xlabel("n (proyectos)"); axs[1].set_ylabel("tiempo medio por instancia (ms)")
    axs[1].set_title("Tiempo", fontsize=10)
    axs[1].legend(fontsize=8); axs[1].grid(alpha=.3, which="both")
    fig.suptitle("Comprobación contra la enumeración (respalda la demostración, no la sustituye)", fontsize=10.5)
    fig.tight_layout(rect=[0, 0, 1, .93])
    fig.savefig(os.path.join(OUT, "fig3_comprobacion.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    g, elegido, corte, P = mejor_por_corte(P_EJ, EXIGE_EJ)
    gb, eb = mejor_por_enumeracion(P_EJ, EXIGE_EJ)
    print(f"Ejemplo: P = {P}, corte mínimo = {corte}, ganancia = {g}, conjunto = {[NOM[i] for i in elegido]}")
    print(f"  enumeración: ganancia {gb}, conjunto {[NOM[i] for i in eb]}")
    req = [0] * 6
    for i, j in EXIGE_EJ:
        req[i] |= 1 << j
    cerrados = [m for m in range(64) if es_cerrado(m, req)]
    print(f"  {len(cerrados)} conjuntos cerrados de 64; algunos (conjunto: ganancia, capacidad del corte):")
    for m in sorted(cerrados, key=lambda m: -ganancia(m, P_EJ))[:6]:
        print(f"    {{{', '.join(NOM[i] for i in range(6) if m >> i & 1)}}}: {ganancia(m, P_EJ)}, "
              f"{capacidad_corte(m, P_EJ, EXIGE_EJ)}")
    assert g == gb
    # Lema: corte finito <=> cerrado, y capacidad = P - ganancia (enumeración completa)
    rng = random.Random(8)
    revisados = 0
    for _ in range(200):
        n = rng.randint(1, 8)
        p, exige = instancia_al_azar(rng, n)
        req = [0] * n
        for i, j in exige:
            req[i] |= 1 << j
        Pn = sum(x for x in p if x > 0)
        for m in range(1 << n):
            c = capacidad_corte(m, p, exige)
            assert (c < INF) == es_cerrado(m, req)
            if c < INF:
                assert c == Pn - ganancia(m, p)
            revisados += 1
    print(f"200 instancias, {revisados} cortes revisados: finito <=> cerrado, y capacidad = P - ganancia")
    pares, tiempos = [], {}
    for n in range(1, 13):
        te = tc = 0
        for _ in range(40):
            p, exige = instancia_al_azar(rng, n)
            t0 = time.perf_counter(); gb, eb = mejor_por_enumeracion(p, exige); t1 = time.perf_counter()
            g, el, _, _ = mejor_por_corte(p, exige); t2 = time.perf_counter()
            te += t1 - t0; tc += t2 - t1
            assert g == gb
            req = [0] * n
            for i, j in exige:
                req[i] |= 1 << j
            mask = sum(1 << i for i in el)
            assert es_cerrado(mask, req) and ganancia(mask, p) == g
            pares.append((gb, g))
        tiempos[n] = (te / 40, tc / 40)
    print(f"{len(pares)} instancias al azar (40 por cada n = 1..12, con ciclos de prerrequisitos posibles): "
          f"dinic = enumeración en todas, y el lado de s es cerrado con esa ganancia")
    for n in (4, 8, 12):
        print(f"  n = {n:2}: enumeración {tiempos[n][0] * 1e3:8.3f} ms, corte {tiempos[n][1] * 1e3:6.3f} ms")
    fig1(); fig2(); fig3(pares, tiempos)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
