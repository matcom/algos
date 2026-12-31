"""Ejercicio 3 (tema 2, clase 8): la red s->a, s->b, a->t, b->t con capacidad C y a->b
con capacidad 1.

- Ford-Fulkerson con los caminos s a b t y s b a t alternados: comprueba en cada paso
  que el camino está en la residual, que su sobrante es 1 y el invariante de la
  demostración, y cuenta los aumentos (2C).
- Edmonds-Karp = el ford_fulkerson del capítulo (BFS): cuenta los aumentos con los dos
  órdenes posibles de las aristas de s.
- Dinic del capítulo: cuenta las fases.
"""
import builtins
import os
from collections import deque

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch
from PIL import Image

_SALIDA = []


def print(*a, **k):
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: verde = camino de aumento del paso, rojo = arista a->b (el cuello de botella),
# azul = Edmonds-Karp, naranja = Ford-Fulkerson con caminos alternados, gris = neutro.
VERDE, ROJO, AZUL, NARANJA, GRIS = "#2e9e5b", "#d64545", "#2f6fdd", "#e08a1e", "#9aa5b1"
INF = float("inf")
NOMBRES = "sabt"
s, a, b, t = range(4)
POS = {s: (0, 0), a: (1.5, 1), b: (1.5, -1), t: (3, 0)}


def red_ej(C, orden_s=(a, b)):
    A = [(s, orden_s[0], C), (s, orden_s[1], C), (a, t, C), (b, t, C), (a, b, 1)]
    return A


# --- código del capítulo ------------------------------------------------------------
def red(n, aristas):
    ady = [[] for _ in range(n)]
    hacia, cap = [], []
    for u, v, c in aristas:
        ady[u].append(len(hacia)); hacia.append(v); cap.append(c)
        ady[v].append(len(hacia)); hacia.append(u); cap.append(0)
    return ady, hacia, cap


def camino_bfs(ady, hacia, cap, s, t, inversas=True):
    previa = {s: None}
    cola = deque([s])
    while cola:
        u = cola.popleft()
        for e in ady[u]:
            if e % 2 == 1 and not inversas:
                continue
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


def ford_fulkerson(n, aristas, s, t, inversas=True):
    """El del capítulo: con BFS es Edmonds-Karp."""
    R = red(n, aristas)
    ady, hacia, cap = R
    total, aumentos = 0, []
    while (camino := camino_bfs(ady, hacia, cap, s, t, inversas)) is not None:
        x = min(cap[e] for e in camino)
        for e in camino:
            cap[e] -= x
            cap[e ^ 1] += x
        total += x
        aumentos.append(([hacia[e ^ 1] for e in camino] + [t], x))
    return total, aumentos, R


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
    total, fases = 0, 0
    while True:
        nivel = niveles(ady, hacia, cap, s)
        if nivel[t] < 0:
            return total, fases
        it = [0] * n
        while (y := empujar(s, INF, t, ady, hacia, cap, nivel, it)) > 0:
            total += y
        fases += 1


# --- Ford-Fulkerson con los caminos elegidos ----------------------------------------
def arista_residual(ady, hacia, cap, u, v):
    """La posición de una arista residual u->v con capacidad positiva (o None)."""
    for e in ady[u]:
        if hacia[e] == v and cap[e] > 0:
            return e
    return None


def ff_alternado(C, traza=None):
    A = red_ej(C)
    ady, hacia, cap = red(4, A)
    caminos = [(s, a, b, t), (s, b, a, t)]
    aumentos, total = 0, 0
    while True:
        cam = caminos[aumentos % 2]
        es = [arista_residual(ady, hacia, cap, u, v) for u, v in zip(cam, cam[1:])]
        if None in es:
            break
        x = min(cap[e] for e in es)
        assert x == 1, (C, aumentos, x)                  # el sobrante es siempre 1
        for e in es:
            cap[e] -= x
            cap[e ^ 1] += x
        aumentos += 1; total += x
        f = [cap[2 * i + 1] for i in range(len(A))]      # sa, sb, at, bt, ab
        k = aumentos // 2
        if aumentos % 2 == 0:                            # invariante tras 2k aumentos
            assert f == [k, k, k, k, 0], (C, aumentos, f)
        else:                                            # tras 2k + 1 aumentos
            assert f == [k + 1, k, k, k + 1, 1], (C, aumentos, f)
        if traza is not None:
            traza.append((cam, x, f[:]))
    # al final, no queda ningún camino de aumento
    assert camino_bfs(ady, hacia, cap, s, t) is None
    return total, aumentos


# --- figuras -------------------------------------------------------------------------
def flecha(ax, u, v, color, lw=2, texto=None, rad=0.0):
    (x1, y1), (x2, y2) = POS[u], POS[v]
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=16,
                                 color=color, lw=lw, shrinkA=18, shrinkB=18,
                                 connectionstyle=f"arc3,rad={rad}", zorder=2))
    if texto:
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        off = {(s, a): (-.2, .15), (s, b): (-.2, -.15), (a, t): (.2, .15), (b, t): (.2, -.15),
               (a, b): (.35, 0)}[(u, v)]
        ax.text(mx + off[0], my + off[1], texto, ha="center", va="center", fontsize=10,
                bbox=dict(fc="white", ec="none", pad=.4), zorder=4)


def nodos(ax):
    for v, (x, y) in POS.items():
        ax.add_patch(plt.Circle((x, y), .22, color="#444", zorder=5))
        ax.text(x, y, NOMBRES[v], color="white", ha="center", va="center", fontsize=12, weight="bold", zorder=6)


def marco(ax, titulo):
    ax.set_xlim(-.5, 3.5); ax.set_ylim(-1.5, 1.5); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(titulo, fontsize=9.5)


def fig1():
    fig, axs = plt.subplots(1, 3, figsize=(12, 3.9))
    A = red_ej("C")
    for u, v, cc in A:
        flecha(axs[0], u, v, ROJO if (u, v) == (a, b) else "#555", texto=str(cc))
    nodos(axs[0]); marco(axs[0], "La red")
    for ax, cam, tit in ((axs[1], (s, a, b, t), "aumentos impares: s a b t"),
                         (axs[2], (s, b, a, t), "aumentos pares: s b a t (b→a es la inversa)")):
        for u, v, _ in A:
            flecha(ax, u, v, GRIS, lw=1.2)
        for u, v in zip(cam, cam[1:]):
            if (u, v) == (b, a):
                flecha(ax, b, a, VERDE, lw=3, rad=.35)
            else:
                flecha(ax, u, v, VERDE, lw=3)
        nodos(ax); marco(ax, tit + "\nsobrante 1 en cada paso")
    fig.tight_layout(rect=[0, 0, 1, .95])
    fig.savefig(os.path.join(OUT, "fig1_red_y_caminos.png"), dpi=130)
    plt.close(fig)


def fig2(Cg=3):
    traza = []
    ff_alternado(Cg, traza)
    cuadros = []
    estados = [(None, 0, [0, 0, 0, 0, 0])] + traza
    for h, (cam, x, f) in enumerate(estados):
        fig, ax = plt.subplots(figsize=(5.2, 3.6))
        A = red_ej(Cg)
        en_cam = set(zip(cam, cam[1:])) if cam else set()
        for (u, v, cc), fx in zip(A, f):
            usada = (u, v) in en_cam or ((u, v) == (a, b) and (b, a) in en_cam)
            flecha(ax, u, v, VERDE if usada else (ROJO if (u, v) == (a, b) else "#555"),
                   lw=3 if usada else 1.8, texto=f"{fx}/{cc}")
        nodos(ax)
        val = f[0] + f[1]
        txt = "inicio" if cam is None else f"aumento {h}: {' '.join(NOMBRES[v] for v in cam)}, manda {x}"
        marco(ax, f"C = {Cg}. {txt}\nvalor {val}")
        fig.savefig(os.path.join(OUT, "_tmp.png"), dpi=110)
        plt.close(fig)
        cuadros.append(Image.open(os.path.join(OUT, "_tmp.png")).convert("P", palette=Image.ADAPTIVE))
    cuadros[0].save(os.path.join(OUT, "fig2_aumentos.gif"), save_all=True, append_images=cuadros[1:],
                    duration=1300, loop=0)
    os.remove(os.path.join(OUT, "_tmp.png"))


def fig3(tabla):
    Cs = [r[0] for r in tabla]
    fig, ax = plt.subplots(figsize=(6.8, 4.2))
    ax.loglog(Cs, [r[1] for r in tabla], "o-", color=NARANJA, label="Ford-Fulkerson, caminos alternados")
    ax.loglog(Cs, [2 * c for c in Cs], ":", color="#333", label="cota de la §4: $C_s = 2C$")
    ax.loglog(Cs, [r[2] for r in tabla], "s-", color=AZUL, label="Edmonds-Karp")
    ax.loglog(Cs, [r[3] for r in tabla], "^-", color=VERDE, label="Dinic (fases)")
    ax.set_xlabel("C"); ax.set_ylabel("aumentos")
    ax.set_title("Aumentos según C (los bits de la entrada crecen como log C)", fontsize=10)
    ax.legend(fontsize=8.5); ax.grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_aumentos_vs_C.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    traza = []
    v, k = ff_alternado(3, traza)
    print("C = 3, Ford-Fulkerson alternado: (camino, sobrante, flujo sa sb at bt ab)")
    for cam, x, f in traza:
        print("  ", "".join(NOMBRES[u] for u in cam), x, f)
    print("  valor", v, "aumentos", k)
    tabla = []
    for C in (1, 2, 3, 10, 100, 1000, 10 ** 4, 10 ** 5):
        val, aum = ff_alternado(C)
        ek1 = ford_fulkerson(4, red_ej(C), s, t)
        ek2 = ford_fulkerson(4, red_ej(C, (b, a)), s, t)
        dv, df = dinic(4, red_ej(C), s, t)
        assert val == ek1[0] == ek2[0] == dv == 2 * C
        tabla.append((C, aum, len(ek1[1]), df))
        print(f"C={C:>6}: FF alternado {aum:>6} aumentos (valor {val}); Edmonds-Karp {len(ek1[1])} "
              f"aumentos {[(''.join(NOMBRES[u] for u in c), x) for c, x in ek1[1]]}, con s->b primero "
              f"{[(''.join(NOMBRES[u] for u in c), x) for c, x in ek2[1]]}; Dinic {df} fase(s)")
    for C in (10 ** 5, 2 ** 30):
        print(f"C = {C}: {C.bit_length()} bits por capacidad, entrada de unos {5 * C.bit_length()} bits; "
              f"aumentos de FF alternado 2C = {2 * C}")
    fig1(); fig2(); fig3(tabla)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
