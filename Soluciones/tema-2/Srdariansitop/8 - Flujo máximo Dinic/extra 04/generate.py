"""Ejercicio 4 (tema 2, clase 8): aristas críticas en Edmonds-Karp.

- Edmonds-Karp = el ford_fulkerson del capítulo (BFS), instrumentado: antes de cada
  aumento guarda las distancias l(v) de la BFS en la residual y las posiciones críticas
  (las que dan el mínimo y quedan en 0).
- Comprueba con assert, en 2 000 redes al azar y en capas, los tres hechos del ejercicio:
  l(v) nunca baja; entre dos veces en que una posición es crítica, l(cola) sube >= 2;
  aumentos <= V E (y la cota más fina E * (floor((V-2)/2) + 1) ).
"""
import builtins
import os
import random
from collections import deque

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch

_SALIDA = []


def print(*a, **k):
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: azul = distancias, rojo = arista crítica, verde = camino de aumento,
# naranja = cota teórica, gris = neutro.
AZUL, ROJO, VERDE, NARANJA, GRIS = "#2f6fdd", "#d64545", "#2e9e5b", "#e08a1e", "#9aa5b1"
INF = float("inf")

NOMBRES = "sabcdt"
s, a, b, c, d, t = range(6)
EJEMPLO = [(s, a, 3), (s, b, 9), (b, a, 2), (a, c, 3),
           (a, d, 9), (b, c, 9), (c, t, 4), (d, t, 7)]


# Red construida a mano en la que la arista u->v es crítica dos veces (capacidades 1).
N2 = "s u v a b1 b2 b3 c1 c2 c3 e1 e2 e3 e4 e5 t".split()
_I = {x: i for i, x in enumerate(N2)}
RED2 = [(_I[x], _I[y], 1) for x, y in [
    ("s", "u"), ("s", "a"), ("s", "c1"), ("u", "v"), ("v", "t"), ("a", "v"),
    ("u", "b1"), ("b1", "b2"), ("b2", "b3"), ("b3", "t"),
    ("c1", "c2"), ("c2", "c3"), ("c3", "u"),
    ("v", "e1"), ("e1", "e2"), ("e2", "e3"), ("e3", "e4"), ("e4", "e5"), ("e5", "t")]]


# --- código del capítulo ------------------------------------------------------------
def red(n, aristas):
    ady = [[] for _ in range(n)]
    hacia, cap = [], []
    for u, v, cc in aristas:
        ady[u].append(len(hacia)); hacia.append(v); cap.append(cc)
        ady[v].append(len(hacia)); hacia.append(u); cap.append(0)
    return ady, hacia, cap


def red_al_azar(rng, n, p, cmax):
    return [(u, v, rng.randint(1, cmax)) for u in range(n) for v in range(n)
            if u != v and v != 0 and u != n - 1 and rng.random() < p]


def red_en_capas(rng, k, w, cmax):
    n = k * w + 2
    A = [(0, 1 + j, rng.randint(1, cmax)) for j in range(w)]
    for cc in range(k - 1):
        for i in range(w):
            for j in range(w):
                if rng.random() < 0.5:
                    A.append((1 + cc * w + i, 1 + (cc + 1) * w + j, rng.randint(1, cmax)))
    A += [(1 + (k - 1) * w + j, n - 1, rng.randint(1, cmax)) for j in range(w)]
    return n, A


# --- Edmonds-Karp instrumentado -----------------------------------------------------
def distancias(ady, hacia, cap, s):
    dist = [INF] * len(ady)
    dist[s] = 0
    cola = deque([s])
    while cola:
        u = cola.popleft()
        for e in ady[u]:
            if cap[e] > 0 and dist[hacia[e]] == INF:
                dist[hacia[e]] = dist[u] + 1
                cola.append(hacia[e])
    return dist


def camino_bfs(ady, hacia, cap, s, t):
    """El camino_bfs del capítulo (con inversas)."""
    previa = {s: None}
    cola = deque([s])
    while cola:
        u = cola.popleft()
        for e in ady[u]:
            if cap[e] > 0 and hacia[e] not in previa:
                previa[hacia[e]] = e
                cola.append(hacia[e])
    if t not in previa:
        return None
    camino, v = [], t
    while v != s:
        camino.append(previa[v])
        v = hacia[previa[v] ^ 1]
    return camino[::-1]


def edmonds_karp(n, aristas, s, t):
    """Devuelve (valor, lista de aumentos). Cada aumento: dict con las distancias de la
    BFS antes del aumento, el camino (posiciones), lo mandado y las posiciones críticas."""
    ady, hacia, cap = red(n, aristas)
    total, aumentos = 0, []
    while (camino := camino_bfs(ady, hacia, cap, s, t)) is not None:
        dist = distancias(ady, hacia, cap, s)
        assert len(camino) == dist[t]                      # es un camino más corto
        x = min(cap[e] for e in camino)
        criticas = [e for e in camino if cap[e] == x]
        for e in camino:
            cap[e] -= x
            cap[e ^ 1] += x
        total += x
        aumentos.append(dict(dist=dist, camino=camino, x=x, criticas=criticas,
                             cola={e: hacia[e ^ 1] for e in camino}))
    aumentos.append(dict(dist=distancias(ady, hacia, cap, s), camino=None))
    return total, aumentos, (ady, hacia, cap)


def comprobar(n, aristas):
    """Comprueba los tres hechos del ejercicio. Devuelve (aumentos, max veces crítica)."""
    _, aum, (ady, hacia, cap) = edmonds_karp(n, aristas, 0, n - 1)
    # (1) la distancia de s a cada vértice nunca baja (inf incluido)
    for A1, A2 in zip(aum, aum[1:]):
        assert all(y >= x for x, y in zip(A1["dist"], A2["dist"])), "distancia que baja"
    # (2) entre dos veces críticas, l(cola) sube en >= 2
    ultimo, veces = {}, {}
    for A1 in aum[:-1]:
        for e in A1["criticas"]:
            u = A1["cola"][e]
            lu = A1["dist"][u]
            assert lu <= n - 2
            if e in ultimo:
                assert lu >= ultimo[e] + 2, "salto menor que 2"
            ultimo[e] = lu
            veces[e] = veces.get(e, 0) + 1
    k = len(aum) - 1
    E = len(aristas)
    assert k <= n * E and k <= 2 * E * ((n - 2) // 2 + 1)
    # cada aumento tiene al menos una crítica
    assert all(A1["criticas"] for A1 in aum[:-1])
    return k, max(veces.values(), default=0)


# --- figuras -------------------------------------------------------------------------
def fig1(aum):
    """Distancias l(v) antes de cada aumento en el ejemplo del capítulo."""
    fig, ax = plt.subplots(figsize=(7, 4))
    k = len(aum)
    colores = plt.cm.viridis([i / 5 for i in range(6)])
    for v in range(6):
        ys = [A1["dist"][v] for A1 in aum]
        ys_plot = [y if y != INF else 7 for y in ys]
        ax.plot(range(k), ys_plot, "o-", color=colores[v], label=f"ℓ({NOMBRES[v]})", lw=2,
                ms=6, alpha=.85)
    ax.axhline(7, color=GRIS, ls=":", lw=1)
    ax.text(k - 1, 7.15, "∞ (inalcanzable)", ha="right", fontsize=8, color="#555")
    ax.set_xticks(range(k))
    ax.set_xticklabels([f"antes del\naumento {i + 1}" for i in range(k - 1)] + ["final"],
                       fontsize=8)
    ax.set_ylabel("distancia desde s en la residual")
    ax.set_title("Red del capítulo: ninguna distancia baja de un aumento al siguiente", fontsize=10)
    ax.set_ylim(-.4, 7.8)
    ax.legend(fontsize=8, ncol=3, loc="upper left")
    ax.grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_distancias_no_bajan.png"), dpi=130)
    plt.close(fig)


def fig2():
    """Esquema de la demostración del salto de 2."""
    fig, axs = plt.subplots(1, 3, figsize=(12, 3.6))
    pasos = [
        ("1. (u,v) crítica, distancias ℓ", "ℓ(v) = ℓ(u) + 1", (0, 1), ROJO, "satura"),
        ("2. más tarde se usa (v,u), distancias ℓ''", "ℓ''(u) = ℓ''(v) + 1 ≥ ℓ(v) + 1 = ℓ(u) + 2",
         (1, 0), VERDE, "revive (u,v)"),
        ("3. (u,v) crítica otra vez, distancias ℓ'''", "ℓ'''(u) ≥ ℓ''(u) ≥ ℓ(u) + 2", (0, 1), ROJO,
         "satura"),
    ]
    for ax, (tit, frm, (i, j), col, lbl) in zip(axs, pasos):
        P = {0: (0, 0), 1: (2, 0)}
        ax.add_patch(FancyArrowPatch(P[i], P[j], arrowstyle="-|>", mutation_scale=20, color=col,
                                     lw=3, shrinkA=22, shrinkB=22))
        for v, nm in ((0, "u"), (1, "v")):
            ax.add_patch(plt.Circle(P[v], .3, color="#444", zorder=5))
            ax.text(*P[v], nm, color="white", ha="center", va="center", fontsize=14, weight="bold",
                    zorder=6)
        ax.text(1, .35, lbl, ha="center", fontsize=9, color=col)
        ax.text(1, -.85, frm, ha="center", fontsize=9.5)
        ax.set_xlim(-.7, 2.7); ax.set_ylim(-1.3, 1); ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(tit, fontsize=9.5)
    fig.suptitle("Entre dos veces críticas, la distancia de la cola sube en al menos 2", fontsize=11)
    fig.tight_layout(rect=[0, 0, 1, .92])
    fig.savefig(os.path.join(OUT, "fig2_esquema_salto_2.png"), dpi=130)
    plt.close(fig)


def fig3(ejemplo):
    """Línea de tiempo: en qué aumentos es crítica cada posición, con l(cola)."""
    n, A, aum = ejemplo
    ady, hacia, _ = red(n, A)
    filas = {}
    for i, A1 in enumerate(aum[:-1]):
        for e in A1["criticas"]:
            filas.setdefault(e, []).append((i + 1, A1["dist"][A1["cola"][e]]))
    orden = sorted(filas, key=lambda e: (-len(filas[e]), e))[:10]
    fig, ax = plt.subplots(figsize=(8, 4.4))
    for y, e in enumerate(orden):
        u, v = hacia[e ^ 1], hacia[e]
        ax.plot([1, len(aum) - 1], [y, y], color=GRIS, lw=.8)
        for (i, lu) in filas[e]:
            ax.scatter(i, y, s=230, color=ROJO, zorder=3)
            ax.text(i, y, str(lu), ha="center", va="center", color="white", fontsize=8, zorder=4)
    ax.set_yticks(range(len(orden)))
    ax.set_yticklabels([f"{N2[hacia[e ^ 1]]}→{N2[hacia[e]]}" + (" (inversa)" if e % 2 else "")
                        for e in orden], fontsize=8)
    ax.invert_yaxis()
    ax.set_xticks(range(1, len(aum)))
    ax.set_xlim(.6, len(aum) - .4)
    ax.set_xlabel("número de aumento")
    ax.set_title(f"Red construida (V = {n}, E = {len(A)}): cuándo es crítica cada arista residual\n"
                 "(el número es ℓ(u) de la cola en ese aumento; sube de a 2 o más)", fontsize=10)
    ax.grid(alpha=.3, axis="x")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_linea_de_tiempo_criticas.png"), dpi=130)
    plt.close(fig)


def fig4(datos):
    """Aumentos medidos contra V E, y máximo de veces crítica contra V/2."""
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2))
    VE = [x[0] * x[1] for x in datos]
    axs[0].scatter(VE, [x[2] for x in datos], s=8, color=AZUL, alpha=.5, label="redes")
    m = max(VE)
    axs[0].plot([0, m], [0, m], color=NARANJA, lw=2, label="cota V·E")
    axs[0].set_xlabel("V · E"); axs[0].set_ylabel("aumentos de Edmonds-Karp")
    axs[0].set_title("Aumentos contra la cota V·E", fontsize=10)
    axs[0].legend(fontsize=8); axs[0].grid(alpha=.3)
    Vs = sorted({x[0] for x in datos})
    mx = [max(x[3] for x in datos if x[0] == V) for V in Vs]
    axs[1].bar(Vs, mx, color=ROJO, alpha=.8, label="máximo medido")
    axs[1].plot(Vs, [(V - 2) // 2 + 1 for V in Vs], "o-", color=NARANJA, lw=2,
                label="cota ⌊(V−2)/2⌋ + 1")
    axs[1].set_xlabel("V"); axs[1].set_ylabel("veces que una misma arista es crítica")
    axs[1].set_title("Veces críticas de una arista residual", fontsize=10)
    axs[1].legend(fontsize=8); axs[1].grid(alpha=.3)
    fig.suptitle(f"{len(datos)} redes: las cotas se cumplen (respalda la demostración, no la sustituye)",
                 fontsize=10.5)
    fig.tight_layout(rect=[0, 0, 1, .93])
    fig.savefig(os.path.join(OUT, "fig4_comprobacion.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    v, aum, (_, hacia0, _) = edmonds_karp(6, EJEMPLO, s, t)
    print("Red del capítulo: valor", v)
    for i, A1 in enumerate(aum):
        dist = ["inf" if x == INF else x for x in A1["dist"]]
        if A1["camino"] is None:
            print(f"  final: distancias {dict(zip(NOMBRES, dist))}")
            break
        cam = [A1["cola"][e] for e in A1["camino"]] + [t]
        crit = [NOMBRES[A1["cola"][e]] + "->" + NOMBRES[hacia0[e]] for e in A1["criticas"]]
        print(f"  aumento {i + 1}: distancias {dict(zip(NOMBRES, dist))}, camino "
              f"{''.join(NOMBRES[x] for x in cam)}, manda {A1['x']}, críticas {crit}")
    comprobar(6, EJEMPLO)

    rng = random.Random(4)
    datos = []
    for i in range(2000):
        if i % 2 == 0:
            n = rng.randint(4, 10)
            A = red_al_azar(rng, n, rng.choice([.3, .5, .7]), rng.choice([1, 3, 10, 100]))
        else:
            n, A = red_en_capas(rng, rng.choice([2, 3, 4]), rng.choice([2, 3]), rng.choice([3, 10, 100]))
        if not A:
            continue
        k, mx = comprobar(n, A)
        datos.append((n, len(A), k, mx))
    print(f"{len(datos)} redes: los asserts de (1) distancias que no bajan, (2) salto >= 2 y "
          f"(3) aumentos <= VE pasaron en todas")
    print("  máximo de aumentos / (V E):", round(max(x[2] / (x[0] * x[1]) for x in datos), 3))
    print("  máximo de veces crítica de una misma posición:", max(x[3] for x in datos))
    n = len(N2)
    v2, aum_m, _ = edmonds_karp(n, RED2, 0, n - 1)
    k2, mx2 = comprobar(n, RED2)
    print(f"Red construida: V = {n}, E = {len(RED2)}, valor {v2}, {k2} aumentos, "
          f"una arista crítica {mx2} veces")
    for i, A1 in enumerate(aum_m[:-1]):
        cam = [A1["cola"][e] for e in A1["camino"]] + [n - 1]
        print(f"  aumento {i + 1}: {' '.join(N2[x] for x in cam)}  (l(u) = {A1['dist'][_I['u']]}, "
              f"l(v) = {A1['dist'][_I['v']]})")
    fig1(aum); fig2(); fig3((n, RED2, aum_m)); fig4(datos)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
