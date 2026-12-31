"""Ejercicio 11 (tema 2, clase 5): tareas unitarias con union-find sobre las casillas.

Cada tarea aceptada va a la casilla libre más tardía que no pase su plazo; un
union-find con compresión de caminos encuentra esa casilla. Se comprueba que acepta
las mismas tareas que `tareas` del capítulo y se comparan los tiempos: la versión del
capítulo se mide hasta n = 10^4 y se extrapola a 10^5.
"""
import builtins
import itertools
import os
import random
import sys
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

sys.setrecursionlimit(10000)

_SALIDA = []


def print(*a, **k):                      # imprime y guarda en salida.txt
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: verde = casilla ocupada / tarea aceptada, rojo = rechazo, gris = casilla libre,
# azul = versión con union-find, naranja = versión del capítulo, morado = bloque lleno.
VERDE, ROJO, GRIS, AZUL, NARANJA, MORADO = ("#2e9e5b", "#d64545", "#dde3ea", "#2f6fdd",
                                            "#e08a1e", "#8e44ad")


# --- código del capítulo (§1 y §8) ------------------------------------------------
def goloso(E, w, independiente):
    S = []
    for e in sorted(E, key=lambda e: -w[e]):
        if independiente(S + [e]):
            S.append(e)
    return S


def cabe(S, d):
    n = len(d)
    cuenta = [0] * (n + 1)
    for i in S:
        cuenta[d[i]] += 1
    acumulado = 0
    for t in range(1, n + 1):
        acumulado += cuenta[t]
        if acumulado > t:
            return False
    return True


def tareas(d, w):
    E = list(range(len(d)))
    A = goloso(E, dict(enumerate(w)), lambda S: cabe(S, d))
    orden = sorted(A, key=lambda i: d[i])
    return orden, [i for i in E if i not in A]


def penalizacion_minima(d, w):
    return min(sum(w[i] for p, i in enumerate(orden) if p + 1 > d[i])
               for orden in itertools.permutations(range(len(d))))


# --- la versión con union-find ---------------------------------------------------------
def tareas_uf(d, w, registro=None):
    """Casillas 1..n; libre[s] apunta hacia la casilla libre más tardía <= s (0 = ninguna).
    Devuelve (orden por casilla, rechazadas)."""
    n = len(d)
    padre = list(range(n + 1))

    def raiz(s):                          # con compresión de caminos, iterativa
        r = s
        while padre[r] != r:
            r = padre[r]
        while padre[s] != r:
            padre[s], s = r, padre[s]
        return r

    casilla = [0] * (n + 1)               # casilla[s] = tarea en la casilla s (+1), 0 libre
    rechazadas = []
    for i in sorted(range(n), key=lambda i: -w[i]):
        s = raiz(d[i])
        if s == 0:
            rechazadas.append(i)
        else:
            casilla[s] = i + 1
            padre[s] = s - 1               # la próxima búsqueda que llegue aquí sigue a la izquierda
        if registro is not None:
            registro.append((i, s, list(padre), list(casilla)))
    orden = [casilla[s] - 1 for s in range(1, n + 1) if casilla[s]]
    return orden, rechazadas


# --- comprobaciones --------------------------------------------------------------------
def comprobar(semilla=11):
    rng = random.Random(semilla)
    chicas = 0
    for _ in range(500):
        n = rng.randint(1, 7)
        d = [rng.randint(1, n) for _ in range(n)]
        w = [rng.randint(1, 50) for _ in range(n)]
        o1, r1 = tareas(d, w)
        o2, r2 = tareas_uf(d, w)
        assert sorted(r1) == sorted(r2)
        assert all(p + 1 <= d[i] for p, i in enumerate(sorted(o2, key=lambda i: d[i])))
        assert sum(w[i] for i in r2) == penalizacion_minima(d, w)
        chicas += 1
    medianas = 0
    for _ in range(200):
        n = rng.randint(1, 400)
        d = [rng.randint(1, n) for _ in range(n)]
        w = [rng.randint(1, 10 ** 6) for _ in range(n)]
        assert sorted(tareas(d, w)[1]) == sorted(tareas_uf(d, w)[1])
        medianas += 1
    return chicas, medianas


def instancia(n, semilla):
    rng = random.Random(semilla)
    return [rng.randint(1, n) for _ in range(n)], [rng.randint(1, 10 ** 9) for _ in range(n)]


def medir(f, n, repeticiones):
    d, w = instancia(n, n)
    mejor = float("inf")
    for _ in range(repeticiones):
        t0 = time.perf_counter()
        f(d, w)
        mejor = min(mejor, time.perf_counter() - t0)
    return mejor


# --- figuras -------------------------------------------------------------------------
D_EJ = [4, 2, 2, 1, 3, 2]                 # la instancia de la §8
W_EJ = [90, 70, 50, 40, 30, 20]


def fig1():
    registro = []
    tareas_uf(D_EJ, W_EJ, registro)
    n = len(D_EJ)
    fig, ax = plt.subplots(figsize=(8, 3.6))

    def cuadro(q):
        q = min(q, len(registro) - 1)
        i, s, padre, casilla = registro[q]
        ax.clear()
        ax.axis("off")
        ax.set_xlim(-.5, n + 1)
        ax.set_ylim(-1.6, 2.2)
        for t in range(1, n + 1):
            ocup = casilla[t]
            ax.add_patch(plt.Rectangle((t - .4, 0), .8, .8,
                                       color=VERDE if ocup else GRIS))
            ax.text(t, .4, f"T{ocup}" if ocup else "", ha="center", va="center",
                    color="white", weight="bold")
            ax.text(t, -.3, f"casilla {t}", ha="center", fontsize=8)
            if padre[t] != t:
                ax.annotate("", xy=(padre[t] + .15, 1.0), xytext=(t - .15, 1.0),
                            arrowprops=dict(arrowstyle="->", color="#555",
                                            connectionstyle="arc3,rad=-.4"))
        ax.add_patch(plt.Rectangle((-.4, 0), .8, .8, fc="white", ec="#555", ls="--"))
        ax.text(0, .4, "0", ha="center", va="center")
        ax.text(0, -.3, "ninguna", ha="center", fontsize=8)
        ax.text(0.2, -1.0, "flechas = padre en el union-find (la casilla ocupada apunta a "
                "la de su izquierda)", fontsize=8, color="#555")
        veredicto = f"casilla {s}" if s else "no hay casilla libre: se rechaza"
        ax.set_title(f"Tarea {i+1} (d = {D_EJ[i]}, w = {W_EJ[i]}): raíz de {D_EJ[i]} → "
                     f"{veredicto}", fontsize=10, color=VERDE if s else ROJO)

    anim = FuncAnimation(fig, cuadro, frames=list(range(len(registro))) + [len(registro)] * 2,
                         interval=1300)
    anim.save(os.path.join(OUT, "fig1_union_find.gif"), writer=PillowWriter(fps=.8))
    plt.close(fig)


def fig2(med_cap, med_uf, c2):
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.loglog([n for n, _ in med_cap], [t for _, t in med_cap], "o-", color=NARANJA,
              label="capítulo (goloso + cabe), medido")
    ns_ext = [10 ** 4, 10 ** 5]
    ax.loglog(ns_ext, [c2 * n * n for n in ns_ext], "o--", color=NARANJA, mfc="white",
              label="capítulo, extrapolado como c·n²")
    ax.loglog([n for n, _ in med_uf], [t for _, t in med_uf], "s-", color=AZUL,
              label="union-find, medido")
    for n, t in med_uf:
        ax.annotate(f"{t:.3g} s", (n, t), textcoords="offset points", xytext=(5, -12),
                    fontsize=8, color=AZUL)
    ax.annotate(f"≈ {c2 * 1e10 / 60:.0f} min", (1e5, c2 * 1e10), textcoords="offset points",
                xytext=(8, -4), fontsize=8, color=NARANJA)
    ax.set_ylim(1e-4, 1e4)
    ax.set_xlabel("n")
    ax.set_ylabel("segundos (escala log)")
    ax.legend(fontsize=8, loc="lower right")
    ax.set_title("Tiempo de las dos versiones con plazos y penalizaciones al azar",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_tiempos.png"), dpi=130)
    plt.close(fig)


def fig3():
    d = [2, 2, 1, 4, 3, 4, 2]             # la instancia del ejercicio 5
    w = [60, 50, 45, 40, 35, 30, 25]
    registro = []
    tareas_uf(d, w, registro)
    i, s, padre, casilla = registro[-2]   # justo antes de la tarea 7
    i7 = registro[-1][0]
    n = len(d)
    fig, ax = plt.subplots(figsize=(8.5, 3))
    ax.axis("off")
    ax.set_xlim(.3, n + .9)
    ax.set_ylim(-1.3, 1.8)
    for t in range(1, n + 1):
        ocup = casilla[t]
        ax.add_patch(plt.Rectangle((t - .4, 0), .8, .8, color=VERDE if ocup else GRIS))
        if ocup:
            ax.text(t, .52, f"T{ocup}", ha="center", color="white", weight="bold")
            ax.text(t, .2, f"d={d[ocup-1]}", ha="center", color="white", fontsize=8)
        ax.text(t, -.3, str(t), ha="center", fontsize=9)
    ax.add_patch(plt.Rectangle((.5, -.08), 4.0, .96, fc="none", ec=MORADO, lw=2.5))
    ax.text(2.5, 1.05, "bloque lleno 1..s con s = 4: todas sus tareas tienen plazo ≤ 4,"
            " así que N₄ = 4", ha="center", color=MORADO, fontsize=9)
    ax.text(2.5, -.85, f"llega la tarea 7 con d = {d[i7]}: las casillas 1..{d[i7]} están "
            f"ocupadas, y con ella N₄ = 5 > 4", ha="center", color=ROJO, fontsize=9)
    ax.set_title("Por qué rechazar es correcto (instancia del ejercicio 5)", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_bloque_lleno.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    o, r = tareas_uf(D_EJ, W_EJ)
    print("instancia de la §8: casillas", [i + 1 for i in o], " rechazadas",
          [i + 1 for i in r], " (tareas:", [i + 1 for i in tareas(D_EJ, W_EJ)[1]], ")")
    chicas, medianas = comprobar()
    print("mismas rechazadas que `tareas`: en", chicas, "instancias chicas (y = fuerza bruta)"
          " y en", medianas, "con n hasta 400")
    med_cap = []
    for n, rep in ((10 ** 3, 3), (3 * 10 ** 3, 1), (10 ** 4, 1)):
        t = medir(tareas, n, rep)
        med_cap.append((n, t))
        print(f"capítulo, n = {n}: {t:.3f} s")
    n4, t4 = med_cap[-1]
    c2 = t4 / n4 ** 2
    print(f"razón de tiempos 10^4 / 10^3 (capítulo): {t4 / med_cap[0][1]:.0f}")
    print(f"extrapolación c·n² con c = {c2:.3e}: n = 10^5 → {c2 * 1e10:.0f} s "
          f"≈ {c2 * 1e10 / 60:.0f} min")
    med_uf = []
    for n, rep in ((10 ** 3, 5), (10 ** 4, 5), (10 ** 5, 3), (10 ** 6, 1)):
        t = medir(tareas_uf, n, rep)
        med_uf.append((n, t))
        print(f"union-find, n = {n}: {t:.4f} s")
    for (n, tc), (_, tu) in zip(med_cap[::2], med_uf):
        print(f"n = {n}: el capítulo tarda {tc / tu:.0f} veces más")
    print(f"n = 100000: extrapolado {c2 * 1e10:.0f} s contra {med_uf[2][1]:.3f} s, "
          f"unas {c2 * 1e10 / med_uf[2][1]:.0f} veces")
    d, w = instancia(10 ** 5, 10 ** 5)
    print("n = 10^5: aceptadas", 10 ** 5 - len(tareas_uf(d, w)[1]))
    fig1(); fig2(med_cap, med_uf, c2); fig3()
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
