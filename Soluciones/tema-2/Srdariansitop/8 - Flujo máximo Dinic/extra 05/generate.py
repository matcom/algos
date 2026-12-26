"""Ejercicio 5 (tema 2, clase 8): Dinic con capacidades 1, sin aristas antiparalelas y
sin la condición de grado de la §12, hace a lo sumo 2 sqrt(E) fases.

- Dinic del capítulo, con traza por fase (distancia d y flujo de la fase).
- En cada fase comprueba: la residual tiene exactamente E aristas de capacidad 1, y lo que
  falta por mandar, k, cumple k * d <= E (descomposición en k caminos sin aristas comunes,
  cada uno con al menos d aristas).
- Fases <= floor(sqrt E) + floor(E / (floor(sqrt E) + 1)) <= 2 sqrt E, en redes al azar y
  en la escalera de la §12.
"""
import builtins
import math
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

# Paleta: azul = redes al azar, rojo = escalera de la §12, naranja = cota teórica,
# verde/morado/marrón = los caminos de una descomposición, gris = neutro.
AZUL, ROJO, NARANJA, GRIS = "#2f6fdd", "#d64545", "#e08a1e", "#9aa5b1"
CAMINOS = ["#2e9e5b", "#8e44ad", "#a0522d", "#c2417a"]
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


def dinic(n, aristas, s, t, traza=None):
    R = red(n, aristas)
    ady, hacia, cap = R
    total = 0
    while True:
        nivel = niveles(ady, hacia, cap, s)
        if nivel[t] < 0:
            return total, R
        if traza is not None:
            # aristas de la residual con capacidad positiva al empezar la fase
            traza.append(dict(d=nivel[t], antes=total, residual=sum(1 for x in cap if x > 0)))
        it, fase = [0] * n, 0
        while (y := empujar(s, INF, t, ady, hacia, cap, nivel, it)) > 0:
            fase += y
        total += fase


def red_bipartita(L, R, aristas_xy, orden_s=None):
    n = L + R + 2
    A = [(0, 1 + x, 1) for x in (orden_s or range(L))]
    A += [(1 + x, 1 + L + y, 1) for x, y in aristas_xy]
    A += [(1 + L + y, n - 1, 1) for y in range(R)]
    return n, A


def escalera(k):
    aristas_xy, orden_s, base = [], [], 0
    for m in range(1, k + 1):
        xs = list(range(base, base + m))
        orden_s += xs[1:] + xs[:1]
        for i in range(m):
            if i > 0:
                aristas_xy.append((base + i, base + i - 1))
            aristas_xy.append((base + i, base + i))
        base += m
    return base, base, aristas_xy, orden_s


# --- redes unitarias sin antiparalelas y sin condición de grado -------------------------
def red_unitaria_al_azar(rng, n, p):
    """Para cada par {u, v} decide si hay arista y en qué sentido: nunca antiparalelas.
    No entra nada a s ni sale nada de t."""
    A = []
    for u in range(n):
        for v in range(u + 1, n):
            if rng.random() < p:
                x, y = (u, v) if rng.random() < .5 else (v, u)
                if y == 0 or x == n - 1:
                    x, y = y, x
                if y == 0 or x == n - 1:
                    continue
                A.append((x, y, 1))
    return A


def cumple_grado(n, A):
    ent = [0] * n; sal = [0] * n
    for u, v, _ in A:
        sal[u] += 1; ent[v] += 1
    return all(ent[v] <= 1 or sal[v] <= 1 for v in range(1, n - 1))


def cota(E):
    p = math.isqrt(E)
    return p + E // (p + 1)


def comprobar(n, A):
    tr = []
    val, _ = dinic(n, A, 0, n - 1, traza=tr)
    E = len(A)
    for f in tr:
        k = val - f["antes"]
        assert f["residual"] == E                       # una arista residual por arista
        assert k * f["d"] <= E, (k, f["d"], E)          # k caminos de >= d aristas
    fases = len(tr)
    assert fases <= cota(E) <= 2 * math.sqrt(E) + 1e-9
    return val, fases, tr


# --- figuras -------------------------------------------------------------------------
def fig1(datos, esc):
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    ax.scatter([x[0] for x in datos], [x[1] for x in datos], s=10, color=AZUL, alpha=.4,
               label="redes al azar (capacidad 1, sin antiparalelas)")
    ax.plot([x[0] for x in esc], [x[1] for x in esc], "s-", color=ROJO, label="escaleras de la §12")
    Emax = max(max(x[0] for x in datos), max(x[0] for x in esc))
    Es = list(range(1, Emax + 1))
    ax.plot(Es, [2 * math.sqrt(E) for E in Es], color=NARANJA, lw=2, label="cota 2√E")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel("E"); ax.set_ylabel("fases de Dinic")
    ax.set_title("Fases de Dinic contra 2√E", fontsize=10)
    ax.legend(fontsize=8); ax.grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_fases_vs_2raizE.png"), dpi=130)
    plt.close(fig)


def fig2(puntos):
    """k * d / E en cada fase de cada red: nunca pasa de 1."""
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2))
    ds = [p[0] for p in puntos]; ks = [p[1] / p[2] for p in puntos]
    axs[0].scatter(ds, ks, s=10, alpha=.35, color=AZUL)
    dd = [x / 10 for x in range(10, 10 * (max(ds) + 1))]
    axs[0].plot(dd, [1 / x for x in dd], color=NARANJA, lw=2, label="k/E = 1/d")
    axs[0].set_xlabel("distancia d de s a t al empezar la fase")
    axs[0].set_ylabel("lo que falta por mandar, k, dividido por E")
    axs[0].set_title("Por fase: k ≤ E / d", fontsize=10)
    axs[0].legend(fontsize=8); axs[0].grid(alpha=.3)
    axs[1].hist([p[0] * p[1] / p[2] for p in puntos], bins=30, color=AZUL, alpha=.8)
    axs[1].axvline(1, color=NARANJA, lw=2, label="límite k·d/E = 1")
    axs[1].set_xlabel("k · d / E"); axs[1].set_ylabel("fases")
    axs[1].set_title("k · d / E en todas las fases medidas", fontsize=10)
    axs[1].legend(fontsize=8); axs[1].grid(alpha=.3)
    fig.suptitle("La desigualdad del conteo de aristas (respalda la demostración, no la sustituye)",
                 fontsize=10.5)
    fig.tight_layout(rect=[0, 0, 1, .93])
    fig.savefig(os.path.join(OUT, "fig2_conteo_de_aristas.png"), dpi=130)
    plt.close(fig)


def fig3():
    """Sin la condición de grado, los caminos comparten vértices pero no aristas."""
    P = {"s": (0, 0), "x1": (1, 1.2), "x2": (1, 0), "x3": (1, -1.2), "m": (2.2, 0),
         "y1": (3.4, 1.2), "y2": (3.4, 0), "y3": (3.4, -1.2), "t": (4.6, 0)}
    caminos = [["s", "x1", "m", "y1", "t"], ["s", "x2", "m", "y2", "t"], ["s", "x3", "m", "y3", "t"]]
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.4))
    for ax, tit, col in ((axs[0], "Red con capacidades 1: m tiene 3 entradas y 3 salidas", False),
                         (axs[1], "Descomposición del flujo: 3 caminos sin aristas comunes,\n"
                                  "los 3 pasan por m (comparten un vértice interno)", True)):
        for i, cam in enumerate(caminos):
            for u, v in zip(cam, cam[1:]):
                ax.add_patch(FancyArrowPatch(P[u], P[v], arrowstyle="-|>", mutation_scale=14,
                                             color=CAMINOS[i] if col else "#555", lw=2.6 if col else 1.6,
                                             shrinkA=14, shrinkB=14))
        for v, (x, y) in P.items():
            ax.add_patch(plt.Circle((x, y), .25, color=ROJO if v == "m" else "#444", zorder=5))
            ax.text(x, y, v, color="white", ha="center", va="center", fontsize=10, weight="bold", zorder=6)
        ax.set_xlim(-.5, 5.1); ax.set_ylim(-1.7, 1.7); ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(tit, fontsize=9.5)
    fig.tight_layout(rect=[0, 0, 1, .95])
    fig.savefig(os.path.join(OUT, "fig3_caminos_comparten_vertices.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    rng = random.Random(5)
    datos, puntos, sin_grado = [], [], 0
    for i in range(1500):
        n = rng.randint(4, 40)
        A = red_unitaria_al_azar(rng, n, rng.choice([.1, .2, .4, .7]))
        if not A:
            continue
        val, fases, tr = comprobar(n, A)
        sin_grado += not cumple_grado(n, A)
        datos.append((len(A), fases))
        puntos += [(f["d"], val - f["antes"], len(A)) for f in tr]
    print(f"{len(datos)} redes unitarias al azar sin antiparalelas ({sin_grado} sin la condición "
          f"de grado): residual con E aristas, k*d <= E en cada fase y fases <= 2 sqrt E: todo pasa")
    print("  máximo de fases / (2 sqrt E):", round(max(f / (2 * math.sqrt(E)) for E, f in datos), 3))
    print("  máximo de k*d/E en una fase:", round(max(d * k / E for d, k, E in puntos), 3))
    esc = []
    for k in (2, 4, 8, 16, 24, 32):
        n, A = red_bipartita(*escalera(k))
        val, fases, _ = comprobar(n, A)
        E = len(A)
        esc.append((E, fases))
        print(f"escalera k={k:2}: V={n:4} E={E:5} emparejamiento={val:4} fases={fases:3} "
              f"cota floor(sqrtE)+floor(E/(floor(sqrtE)+1))={cota(E):3}  2sqrtE={2 * math.sqrt(E):6.1f}"
              f"  fases/sqrt(E)={fases / math.sqrt(E):.3f}")
    for E in (1, 2, 3, 4, 8, 9, 10, 100, 1000):
        print(f"  E={E:4}: floor(sqrtE) + floor(E/(floor(sqrtE)+1)) = {cota(E):3} <= 2 sqrtE = {2 * math.sqrt(E):.2f}")
    # la red de la figura 3 viola la condición de grado y es unitaria en lo demás
    N3 = ["s", "x1", "x2", "x3", "m", "y1", "y2", "y3", "t"]
    I = {x: i for i, x in enumerate(N3)}
    A3 = [(I[u], I[v], 1) for u, v in [("s", "x1"), ("s", "x2"), ("s", "x3"), ("x1", "m"), ("x2", "m"),
                                        ("x3", "m"), ("m", "y1"), ("m", "y2"), ("m", "y3"),
                                        ("y1", "t"), ("y2", "t"), ("y3", "t")]]
    val3, fases3, _ = comprobar(len(N3), A3)
    print(f"red de la figura 3: condición de grado {cumple_grado(len(N3), A3)}, flujo {val3}, fases {fases3}")
    for x in range(10 ** 4 + 1):
        assert cota(x) <= 2 * math.sqrt(x) + 1e-9 if x else True
    print("floor(sqrtE) + floor(E/(floor(sqrtE)+1)) <= 2 sqrtE comprobado para E = 1..10000")
    fig1(datos, esc); fig2(puntos); fig3()
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
