"""Ejercicio 9 (tema 2, clase 8): capacidades reales.

- Números exactos de Q(sqrt 5): a + b sqrt5 con a, b fracciones, con comparación exacta.
- Red de Zwick/Ford-Fulkerson: aristas especiales v2->v1 (1), v2->v3 (1), v4->v3 (r), con
  r = (sqrt5 - 1)/2, y las demás con capacidad M = 3. Ford-Fulkerson con los caminos
  p0 y luego (p1, p2, p1, p3) repetidos: comprueba con assert el invariante de la
  demostración (residuos (r^n, 0, r^(n+1)) antes de cada ronda) durante 40 rondas.
- El dinic del capítulo, sin cambios, sobre la misma red con aritmética exacta: termina.
- 300 redes al azar con capacidades a + b sqrt5: Dinic termina, la distancia sube en cada
  fase, a lo sumo V - 1 fases y a lo sumo E aumentos por fase, y el valor es el corte mínimo.
"""
import builtins
import itertools
import os
import random
import sys
from collections import deque
from fractions import Fraction as Fr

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

# Paleta: rojo = aristas especiales (1, 1, r), gris = aristas de capacidad M,
# verde = camino de aumento, naranja = Ford-Fulkerson con caminos elegidos,
# azul = Dinic / valores exactos, morado = cotas teóricas.
ROJO, GRIS, VERDE, NARANJA, AZUL, MORADO = "#d64545", "#9aa5b1", "#2e9e5b", "#e08a1e", "#2f6fdd", "#8e44ad"


# --- números de Q(sqrt 5) -----------------------------------------------------------
class Q5:
    """a + b sqrt(5), con a y b racionales; suma, resta, producto y orden exactos."""
    __slots__ = ("a", "b")

    def __init__(self, a=0, b=0):
        self.a, self.b = Fr(a), Fr(b)

    @staticmethod
    def de(x):
        return x if isinstance(x, Q5) else Q5(x)

    def __add__(self, o):
        o = Q5.de(o); return Q5(self.a + o.a, self.b + o.b)
    __radd__ = __add__

    def __sub__(self, o):
        o = Q5.de(o); return Q5(self.a - o.a, self.b - o.b)

    def __rsub__(self, o):
        return Q5.de(o) - self

    def __mul__(self, o):
        o = Q5.de(o); return Q5(self.a * o.a + 5 * self.b * o.b, self.a * o.b + self.b * o.a)
    __rmul__ = __mul__

    def signo(self):
        a, b = self.a, self.b
        if a >= 0 and b >= 0:
            return 0 if a == 0 and b == 0 else 1
        if a <= 0 and b <= 0:
            return -1
        # signos opuestos: comparar a^2 con 5 b^2
        if a > 0:
            return (a * a > 5 * b * b) - (a * a < 5 * b * b)
        return (5 * b * b > a * a) - (5 * b * b < a * a)

    def __lt__(self, o): return (self - o).signo() < 0
    def __le__(self, o): return (self - o).signo() <= 0
    def __gt__(self, o): return (self - o).signo() > 0
    def __ge__(self, o): return (self - o).signo() >= 0
    def __eq__(self, o): return (self - Q5.de(o)).signo() == 0
    def __hash__(self): return hash((self.a, self.b))
    def __float__(self):
        a, b = self.a, self.b
        if (a >= 0) == (b >= 0):
            return float(a) + float(b) * 5 ** .5
        # signos opuestos: a + b sqrt5 = (a^2 - 5 b^2) / (a - b sqrt5), sin cancelación
        return float(a * a - 5 * b * b) / (float(a) - float(b) * 5 ** .5)
    def __repr__(self): return f"{float(self):.6f}"


R = Q5(Fr(-1, 2), Fr(1, 2))            # r = (sqrt5 - 1) / 2, cumple r^2 = 1 - r
CERO = Q5(0)
assert R * R == 1 - R


def potencia(x, k):
    y = Q5(1)
    for _ in range(k):
        y = y * x
    return y


# --- código del capítulo (sin cambios: funciona con cualquier número ordenado) ---------
def red(n, aristas):
    ady = [[] for _ in range(n)]
    hacia, cap = [], []
    for u, v, c in aristas:
        ady[u].append(len(hacia)); hacia.append(v); cap.append(c)
        ady[v].append(len(hacia)); hacia.append(u); cap.append(c * 0)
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


def dinic(n, aristas, s, t, INF, traza=None):
    R_ = red(n, aristas)
    ady, hacia, cap = R_
    total = aristas[0][2] * 0
    while True:
        nivel = niveles(ady, hacia, cap, s)
        if nivel[t] < 0:
            return total, R_
        it, aumentos = [0] * n, 0
        while (y := empujar(s, INF, t, ady, hacia, cap, nivel, it)) > 0:
            total += y
            aumentos += 1
        if traza is not None:
            traza.append((nivel[t], aumentos))


def corte_bruto(n, aristas, s, t):
    otros = [v for v in range(n) if v not in (s, t)]
    mejor = None
    for k in range(len(otros) + 1):
        for X in itertools.combinations(otros, k):
            S = {s, *X}
            c = sum((c for u, v, c in aristas if u in S and v not in S), CERO)
            if mejor is None or c < mejor:
                mejor = c
    return mejor


# --- la red de Zwick ----------------------------------------------------------------
NOM = ["s", "v1", "v2", "v3", "v4", "t"]
s, v1, v2, v3, v4, t = range(6)
M = Q5(3)
ESPECIALES = [(v2, v1, Q5(1)), (v2, v3, Q5(1)), (v4, v3, R)]
ZWICK = [(s, v1, M), (s, v2, M), (s, v4, M), (v1, t, M), (v3, t, M), (v4, t, M)] + ESPECIALES
CAMINOS = {0: [s, v2, v3, t], 1: [s, v4, v3, v2, v1, t], 2: [s, v2, v3, v4, t], 3: [s, v1, v2, v3, t]}


def ff_con_caminos(rondas, registro=None):
    """Ford-Fulkerson sobre la residual del capítulo, con los caminos elegidos."""
    ady, hacia, cap = red(6, ZWICK)

    def arista(u, v):          # posición residual u->v con capacidad positiva (o None)
        for e in ady[u]:
            if hacia[e] == v and cap[e] > 0:
                return e
        return None

    def residuo_especial():
        # residuo hacia adelante de cada especial (las posiciones 12, 14, 16)
        return [cap[2 * (6 + i)] for i in range(3)]

    def aumentar(p):
        P = CAMINOS[p]
        es = [arista(a, b) for a, b in zip(P, P[1:])]
        assert None not in es, ("el camino no está en la residual", p)
        x = min(cap[e] for e in es)
        for e in es:
            cap[e] -= x
            cap[e ^ 1] += x
        return x

    total, pasos = CERO, []
    x = aumentar(0); total = total + x; pasos.append((0, x, total, residuo_especial()))
    for n in range(0, 2 * rondas, 2):
        # invariante antes de la ronda: residuos (r^n, 0, r^(n+1)), y las aristas M con residuo > 1
        assert residuo_especial() == [potencia(R, n), CERO, potencia(R, n + 1)]
        assert all(cap[2 * i] > 1 for i in range(6))
        esperado = [potencia(R, n + 1), potencia(R, n + 1), potencia(R, n + 2), potencia(R, n + 2)]
        for p, xe in zip([1, 2, 1, 3], esperado):
            x = aumentar(p)
            assert x == xe
            total = total + x
            pasos.append((p, x, total, residuo_especial()))
    return total, pasos


def buscar_orientaciones(rondas=6):
    """Prueba las 8 orientaciones de los pares {v1,v2}, {v2,v3}, {v3,v4} y las asignaciones de
    capacidades 1, 1, r: ¿con cuáles se pueden hacer p0 y `rondas` rondas (p1, p2, p1, p3)?"""
    pares = [(v1, v2), (v2, v3), (v3, v4)]
    buenas = []
    for dirs in itertools.product([0, 1], repeat=3):
        for caps in sorted(set(itertools.permutations([1, 1, "r"])), key=str):
            A = ZWICK[:6] + [((x, y) if d == 0 else (y, x)) + (R if c == "r" else Q5(1),)
                             for (x, y), d, c in zip(pares, dirs, caps)]
            ady, hacia, cap = red(6, A)
            ok = True
            for p in [0] + [1, 2, 1, 3] * rondas:
                P = CAMINOS[p]
                es = []
                for a_, b_ in zip(P, P[1:]):
                    e = next((e for e in ady[a_] if hacia[e] == b_ and cap[e] > 0), None)
                    es.append(e)
                if None in es:
                    ok = False
                    break
                x = min(cap[e] for e in es)
                for e in es:
                    cap[e] -= x; cap[e ^ 1] += x
            if ok:
                buenas.append([(NOM[a_], NOM[b_], c) for (a_, b_, _), c in zip(A[6:], caps)])
    return buenas


def red_q5_al_azar(rng, n, p):
    return [(u, v, Q5(rng.randint(0, 4), rng.randint(0, 3)) + Q5(Fr(1, 10)))
            for u in range(n) for v in range(n)
            if u != v and v != 0 and u != n - 1 and rng.random() < p]


# --- figuras -------------------------------------------------------------------------
POS = {s: (0, 0), v1: (1.5, 1.2), v2: (1.5, -1.2), v3: (3, -1.2), v4: (3, 1.2), t: (4.5, 0)}


def dibujar_red(ax, camino=None, titulo=""):
    usadas = set(zip(camino, camino[1:])) if camino else set()
    for u, v, c in ZWICK:
        esp = (u, v, c) in ESPECIALES
        en = (u, v) in usadas or (v, u) in usadas
        col = VERDE if en else (ROJO if esp else GRIS)
        ax.add_patch(FancyArrowPatch(POS[u], POS[v], arrowstyle="-|>", mutation_scale=13, color=col,
                                     lw=3 if en else (2 if esp else 1.3), shrinkA=14, shrinkB=14, zorder=2))
        if not camino:
            txt = "r" if c == R else ("M" if c == M else "1")
            mx, my = (POS[u][0] + POS[v][0]) / 2, (POS[u][1] + POS[v][1]) / 2
            ax.text(mx + .15, my + .15, txt, fontsize=9, color=col, bbox=dict(fc="white", ec="none", pad=.1))
    if camino:
        for a, b in usadas:
            if not any((a, b) == (u, v) for u, v, _ in ZWICK):     # usa la inversa
                (x1, y1), (x2, y2) = POS[a], POS[b]
                ax.text((x1 + x2) / 2 + .2, (y1 + y2) / 2, "inv.", fontsize=7.5, color=VERDE)
    for v, (x, y) in POS.items():
        ax.add_patch(plt.Circle((x, y), .22, color="#444", zorder=5))
        ax.text(x, y, NOM[v], color="white", ha="center", va="center", fontsize=9, weight="bold", zorder=6)
    ax.set_xlim(-.4, 4.9); ax.set_ylim(-1.7, 1.7); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(titulo, fontsize=9)


def fig1():
    fig, axs = plt.subplots(1, 5, figsize=(16, 3.3))
    dibujar_red(axs[0], None, "La red: 1, 1, r en rojo, M = 3 en gris")
    for ax, p in zip(axs[1:], [0, 1, 2, 3]):
        dibujar_red(ax, CAMINOS[p], f"p{p}: " + " ".join(NOM[v] for v in CAMINOS[p]))
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_red_y_caminos.png"), dpi=130)
    plt.close(fig)


def fig2(pasos, maximo, limite):
    fig, ax = plt.subplots(figsize=(7.4, 4.2))
    ax.plot(range(1, len(pasos) + 1), [float(p[2]) for p in pasos], "o-", ms=3, color=NARANJA,
            label="Ford-Fulkerson con p0, (p1, p2, p1, p3)…")
    ax.axhline(float(limite), color=MORADO, ls="--", label=f"límite 3 + 2r ≈ {float(limite):.3f}")
    ax.axhline(float(maximo), color=AZUL, lw=2, label=f"flujo máximo (Dinic) = {float(maximo):.0f}")
    ax.set_xlabel("aumento"); ax.set_ylabel("valor del flujo")
    ax.set_title("Con capacidades irracionales, Ford-Fulkerson puede no terminar\n"
                 "y converger a un valor que no es el máximo", fontsize=10)
    ax.set_ylim(0, float(maximo) + .6)
    ax.legend(fontsize=8.5, loc="lower right"); ax.grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_valor_no_converge_al_maximo.png"), dpi=130)
    plt.close(fig)


def fig3(pasos):
    fig, ax = plt.subplots(figsize=(7.4, 4.2))
    ks = range(1, len(pasos) + 1)
    ax.semilogy(ks, [float(p[1]) for p in pasos], "o", ms=4, color=NARANJA, label="lo que manda cada aumento")
    nombres = ["v2→v1", "v2→v3", "v4→v3"]
    estilos = ["-", ":", "--"]
    for i in (0, 2):
        ys = [float(p[3][i]) if float(p[3][i]) > 0 else float("nan") for p in pasos]
        ax.semilogy(ks, ys, estilos[i], color=ROJO, alpha=.8, label=f"residuo de {nombres[i]}")
    ax.set_xlabel("aumento"); ax.set_ylabel("escala logarítmica")
    ax.set_title("Los residuos de las aristas especiales bajan como r^n: suma convergente", fontsize=10)
    ax.legend(fontsize=8.5); ax.grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_residuos_geometricos.png"), dpi=130)
    plt.close(fig)


def fig4(datos):
    fig, axs = plt.subplots(1, 2, figsize=(11, 4))
    axs[0].scatter([d[0] + random.Random(i).uniform(-.15, .15) for i, d in enumerate(datos)],
                   [d[1] for d in datos], s=12, alpha=.5, color=AZUL, label="redes")
    Vs = sorted({d[0] for d in datos})
    axs[0].plot(Vs, [V - 1 for V in Vs], "o-", color=MORADO, label="cota V − 1")
    axs[0].set_xlabel("V"); axs[0].set_ylabel("fases de Dinic")
    axs[0].set_title("Fases (capacidades a + b√5)", fontsize=10)
    axs[0].legend(fontsize=8); axs[0].grid(alpha=.3)
    axs[1].scatter([d[2] for d in datos], [d[3] for d in datos], s=12, alpha=.5, color=AZUL, label="redes")
    m = max(d[2] for d in datos)
    axs[1].plot([0, m], [0, m], color=MORADO, label="cota E")
    axs[1].set_xlabel("E"); axs[1].set_ylabel("máximo de aumentos en una fase")
    axs[1].set_title("Aumentos por fase", fontsize=10)
    axs[1].legend(fontsize=8); axs[1].grid(alpha=.3)
    fig.suptitle("Dinic con capacidades irracionales, aritmética exacta (respalda la demostración, no la sustituye)",
                 fontsize=10)
    fig.tight_layout(rect=[0, 0, 1, .92])
    fig.savefig(os.path.join(OUT, "fig4_dinic_con_reales.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    INF = Q5(10 ** 6)
    tr = []
    maximo, _ = dinic(6, ZWICK, s, t, INF, traza=tr)
    print("Red de Zwick con M = 3: flujo máximo (Dinic, aritmética exacta) =", maximo,
          "=", f"{maximo.a} + {maximo.b} sqrt5", "| fases (distancia, aumentos):", tr)
    print("  corte mínimo por fuerza bruta:", corte_bruto(6, ZWICK, s, t))
    buenas = buscar_orientaciones()
    print("Orientaciones y capacidades de las especiales con las que p0 y 6 rondas (p1,p2,p1,p3) "
          "son posibles:", buenas)
    assert len(buenas) == 1
    total, pasos = ff_con_caminos(40)
    print("Ford-Fulkerson con los caminos elegidos: 1 + 4*40 aumentos; el invariante "
          "(residuos (r^n, 0, r^(n+1)) antes de cada ronda, aristas M con residuo > 1) pasó en las 40 rondas")
    for p, x, tot, res in pasos[:9]:
        print(f"  p{p}: manda {x}, valor {tot}, residuos especiales {res}")
    limite = 3 + 2 * R
    # tras k rondas, valor = 1 + 2 (1 + r^2 + ... + r^(2k-2)), y 3 + 2r - valor = 2 r^(2k-1)
    assert limite - total == 2 * potencia(R, 2 * 40 - 1)
    print(f"  valor tras 161 aumentos: {float(total):.12f}; límite 3 + 2r = {float(limite):.12f}; "
          f"diferencia exacta 2 r^79 = {float(limite - total):.3e}")
    # Dinic con capacidades irracionales al azar
    rng = random.Random(9)
    datos = []
    for _ in range(300):
        n = rng.randint(3, 7)
        A = red_q5_al_azar(rng, n, rng.choice([.3, .5, .7]))
        if not A:
            continue
        tr = []
        val, _ = dinic(n, A, 0, n - 1, INF, traza=tr)
        ds = [d for d, _ in tr]
        assert all(x < y for x, y in zip(ds, ds[1:])) and len(tr) <= n - 1
        assert all(k <= len(A) for _, k in tr)
        assert val == corte_bruto(n, A, 0, n - 1)
        datos.append((n, len(tr), len(A), max((k for _, k in tr), default=0)))
    print(f"{len(datos)} redes con capacidades a + b sqrt5 (exactas): Dinic termina, la distancia sube en "
          f"cada fase, fases <= V - 1, aumentos por fase <= E, y valor = corte mínimo, en todas")
    fig1(); fig2(pasos, maximo, limite); fig3(pasos); fig4(datos)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
