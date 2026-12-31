"""Ejercicio 7 (tema 2, clase 4): la regla de Smith para minimizar sum w_i f_i.

Implementa el costo, la regla (orden decreciente de w_i / t_i, comparando w_i t_j con
w_j t_i en enteros), un oráculo por fuerza bruta y la cadena de intercambios de vecinas
invertidas, comprobando en cada paso la fórmula exacta del cambio de costo. Mide también
el papel de los empates: todos los desempates dan el mismo costo.
"""
import builtins
import functools
import itertools
import os
import random
from fractions import Fraction

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

_SALIDA = []


def print(*a, **k):                      # imprime y guarda en salida.txt
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: un color por tarea; rojo = pareja invertida que se cambia, verde = Smith/óptimo,
# gris = órdenes al azar.
COLORES = ["#2f6fdd", "#2e9e5b", "#e08a1e", "#7d4cc2", "#c2417a", "#3aa6b9", "#8c6d31"]
ROJO, VERDE, GRIS = "#d64545", "#2e9e5b", "#9aa5b1"

T = [3, 1, 2, 4, 3]
W = [2, 3, 2, 5, 3]


def costo(orden, t, w):
    fin, total = 0, 0
    for i in orden:
        fin += t[i]
        total += w[i] * fin
    return total


def smith(t, w):
    """Orden decreciente de w/t; compara w_i t_j con w_j t_i (sin flotantes)."""
    def cmp(i, j):
        a, b = w[i] * t[j], w[j] * t[i]
        return -1 if a > b else 1 if a < b else 0
    return sorted(range(len(t)), key=functools.cmp_to_key(cmp))


def optimo(t, w):
    return min(costo(p, t, w) for p in itertools.permutations(range(len(t))))


def invertida(i, j, t, w):
    """i va antes que j y tiene razón estrictamente menor: w_i/t_i < w_j/t_j."""
    return w[i] * t[j] < w[j] * t[i]


def inversiones(orden, t, w):
    return sum(invertida(orden[p], orden[q], t, w)
               for p in range(len(orden)) for q in range(p + 1, len(orden)))


def intercambiar(orden, t, w):
    for p in range(len(orden) - 1):
        i, j = orden[p], orden[p + 1]
        if invertida(i, j, t, w):
            return orden[:p] + [j, i] + orden[p + 2:], (i, j)
    return None, None


def cadena(orden, t, w):
    pasos = [(orden, None)]
    while True:
        nuevo, par = intercambiar(orden, t, w)
        if nuevo is None:
            return pasos
        i, j = par
        assert costo(orden, t, w) - costo(nuevo, t, w) == w[j] * t[i] - w[i] * t[j] > 0
        assert inversiones(nuevo, t, w) == inversiones(orden, t, w) - 1
        orden = nuevo
        pasos.append((orden, par))


def ordenes_smith(t, w):
    """Todos los órdenes sin inversiones estrictas (uno por cada desempate)."""
    return [list(p) for p in itertools.permutations(range(len(t)))
            if inversiones(list(p), t, w) == 0]


def experimento(N=3000, semilla=0):
    rng = random.Random(semilla)
    pasos = con_empates = 0
    for _ in range(N):
        n = rng.randint(1, 7)
        t = [rng.randint(1, 6) for _ in range(n)]
        w = [rng.randint(1, 6) for _ in range(n)]
        o = optimo(t, w)
        assert costo(smith(t, w), t, w) == o
        S = ordenes_smith(t, w)
        assert all(costo(p, t, w) == o for p in S)              # los empates no importan
        optimos = [list(p) for p in itertools.permutations(range(n)) if costo(p, t, w) == o]
        assert sorted(map(tuple, optimos)) == sorted(map(tuple, S))   # y son todos los óptimos
        con_empates += len(S) > 1
        pasos += len(cadena(rng.sample(range(n), n), t, w)) - 1
    return N, pasos, con_empates


# Figuras -----------------------------------------------------------------------
def gantt(ax, orden, t, w, titulo):
    ax.clear()
    fin = 0
    for i in orden:
        ax.barh(0, t[i], left=fin, color=COLORES[i], edgecolor="white", height=.6)
        ax.text(fin + t[i] / 2, 0, f"{i+1}", color="white", ha="center", va="center",
                weight="bold")
        fin += t[i]
        ax.text(fin, -.48, f"{w[i]}·{fin}", ha="right", fontsize=8)
    ax.set_ylim(-.7, .55)
    ax.set_yticks([])
    ax.set_xlim(0, sum(t) + .5)
    ax.set_title(f"{titulo}:  Σ w·f = {costo(orden, t, w)}", fontsize=10)


def fig1():
    S = ordenes_smith(T, W)
    fig, axs = plt.subplots(len(S) + 1, 1, figsize=(10, 1.6 * (len(S) + 1)))
    for ax, p in zip(axs, S):
        gantt(ax, p, T, W, "Smith " + ", ".join(str(i + 1) for i in p))
    gantt(axs[-1], sorted(range(len(T)), key=lambda i: T[i]), T, W,
          "Más corta primero (ignora los pesos)")
    fig.suptitle("t = (3, 1, 2, 4, 3), w = (2, 3, 2, 5, 3); razones w/t = 0,67; 3; 1; 1,25; 1. "
                 "Bajo cada fin, w_i · f_i", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_ejemplo.png"), dpi=130)
    plt.close(fig)


def fig2():
    fig, axs = plt.subplots(2, 1, figsize=(9, 3.6), sharex=True)
    S0, ti, tj = 2, 3, 2
    for ax, orden, titulo in ((axs[0], "ij", "antes: i, j"), (axs[1], "ji", "después: j, i")):
        ax.barh(0, S0, color="#e9edf2", height=.6)
        ax.text(S0 / 2, 0, "tareas anteriores", ha="center", va="center", fontsize=8)
        x = S0
        for c in orden:
            d = ti if c == "i" else tj
            ax.barh(0, d, left=x, color=COLORES[0] if c == "i" else COLORES[2], height=.6)
            ax.text(x + d / 2, 0, c, color="white", ha="center", va="center", weight="bold")
            x += d
        ax.barh(0, 2, left=x, color="#e9edf2", height=.6)
        ax.text(x + 1, 0, "posteriores", ha="center", va="center", fontsize=8)
        ax.set_yticks([])
        ax.set_title(titulo, fontsize=10, loc="left")
    axs[1].set_xticks([0, S0, S0 + tj, S0 + ti, S0 + ti + tj])
    axs[1].set_xticklabels(["0", "S", "S+t_j", "S+t_i", "S+t_i+t_j"])
    fig.suptitle("Costo antes − costo después = w_j·t_i − w_i·t_j: positivo si y solo si "
                 "w_j/t_j > w_i/t_i;\ncero en un empate. Las demás tareas no se mueven.",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_intercambio_vecinas.png"), dpi=130)
    plt.close(fig)


def fig3():
    inicio = sorted(range(len(T)), key=lambda i: T[i])
    pasos = cadena(inicio, T, W)
    fig, ax = plt.subplots(figsize=(10, 2.4))

    def cuadro(q):
        orden, par = pasos[min(q, len(pasos) - 1)]
        k = min(q, len(pasos) - 1)
        tit = ("inicio: más corta primero" if par is None else
               f"paso {k}: se cambian {par[0]+1} y {par[1]+1} "
               f"(baja {W[par[1]]*T[par[0]] - W[par[0]]*T[par[1]]})")
        gantt(ax, orden, T, W, f"{tit};  inversiones = {inversiones(orden, T, W)}")
        fig.tight_layout()

    anim = FuncAnimation(fig, cuadro, frames=list(range(len(pasos))) + [len(pasos) - 1] * 2,
                         interval=1200)
    anim.save(os.path.join(OUT, "fig3_cadena_intercambios.gif"), writer=PillowWriter(fps=.8))
    plt.close(fig)


def fig4(semilla=5):
    rng = random.Random(semilla)
    t = [rng.randint(1, 6) for _ in range(7)]
    w = [rng.randint(1, 6) for _ in range(7)]
    todos = sorted(costo(p, t, w) for p in itertools.permutations(range(7)))
    fig, ax = plt.subplots(figsize=(8, 3.8))
    ax.hist(todos, bins=60, color=GRIS)
    s = costo(smith(t, w), t, w)
    ax.axvline(s, color=VERDE, lw=2.5, label=f"Smith = mínimo = {s}")
    ax.set_xlabel("Σ w·f")
    ax.set_ylabel("número de órdenes")
    ax.set_title(f"Los 5040 órdenes de 7 tareas al azar (t = {t}, w = {w})", fontsize=9)
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig4_todos_los_ordenes.png"), dpi=130)
    plt.close(fig)
    return t, w, s, todos[0]


if __name__ == "__main__":
    print("t =", T, " w =", W, " razones =", [str(Fraction(W[i], T[i])) for i in range(len(T))])
    for p in ordenes_smith(T, W):
        fin, filas = 0, []
        for i in p:
            fin += T[i]
            filas.append(f"{i+1}:f={fin},w·f={W[i]*fin}")
        print("orden de Smith", [i + 1 for i in p], " costo", costo(p, T, W), " ", "; ".join(filas))
    print("óptimo por fuerza bruta:", optimo(T, W))
    spt = sorted(range(len(T)), key=lambda i: T[i])
    print("más corta primero", [i + 1 for i in spt], " costo", costo(spt, T, W))
    for orden, par in cadena(spt, T, W):
        print("  ", [i + 1 for i in orden], " costo", costo(orden, T, W),
              "" if par is None else f"(cambia {par[0]+1} y {par[1]+1})")
    N, p, e = experimento()
    print(f"instancias al azar: {N}; Smith = óptimo; todos los desempates dan el mismo costo;"
          f" los óptimos son exactamente los órdenes de Smith; intercambios comprobados: {p};"
          f" instancias con más de un orden de Smith: {e}")
    t4, w4, s4, m4 = fig4()
    print("figura 4: t =", t4, " w =", w4, " Smith =", s4, " mínimo de los 5040 =", m4)
    fig1(); fig2(); fig3()
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
