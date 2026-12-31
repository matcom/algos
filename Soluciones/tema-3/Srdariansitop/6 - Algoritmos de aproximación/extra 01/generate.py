"""Ejercicio 1 (tema 3, clase 6): LPT a mano con m = 3 sobre 5, 5, 4, 4, 3, 3, 3.

- graham, lpt y carga_optima como en las §5 y §6 del capítulo.
- Traza de LPT con las cargas después de cada tarea, óptimo por la cota T/m y una asignación que la alcanza.
- La familia de Graham que generaliza la entrada: 2m - 1, 2m - 1, 2m - 2, 2m - 2, ..., m + 1, m + 1, m, m, m;
  se comprueba que LPT da 4m - 1, el óptimo 3m y la razón exactamente 4/3 - 1/(3m) para m = 2..6.
"""
import builtins
import os
from fractions import Fraction

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

_SALIDA = []


def print(*a, **k):
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


def guardar_salida():
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")


OUT = os.path.dirname(os.path.abspath(__file__))
# Paleta: un color por duración (5 azul, 4 verde, 3 naranja), rojo = makespan, gris = cota T/m.
COLOR = {5: "#2f6fdd", 4: "#2e9e5b", 3: "#e08a1e"}
ROJO, GRIS = "#d64545", "#9aa5b1"

T_EJ, M_EJ = [5, 5, 4, 4, 3, 3, 3], 3


def graham(t, m):
    carga, asign = [0] * m, []
    for x in t:
        i = min(range(m), key=lambda i: carga[i])
        carga[i] += x
        asign.append(i)
    return max(carga), asign


def lpt(t, m):
    return graham(sorted(t, reverse=True), m)


def carga_optima(t, m):
    mejor = sum(t)
    t = sorted(t, reverse=True)

    def poner(j, carga):
        nonlocal mejor
        if max(carga) >= mejor:
            return
        if j == len(t):
            mejor = max(carga)
            return
        for i in range(m):
            if carga[i] not in carga[:i]:
                carga[i] += t[j]
                poner(j + 1, carga)
                carga[i] -= t[j]

    poner(0, [0] * m)
    return mejor


def traza():
    t = sorted(T_EJ, reverse=True)
    carga = [0] * M_EJ
    pasos = []
    for x in t:
        i = min(range(M_EJ), key=lambda i: carga[i])
        carga[i] += x
        pasos.append((x, i, list(carga)))
    return pasos


def informe():
    pasos = traza()
    print("LPT, m = 3, tareas ordenadas", sorted(T_EJ, reverse=True))
    for k, (x, i, c) in enumerate(pasos, 1):
        print("  tarea %d (dur %d) -> M%d ; cargas %s" % (k, x, i + 1, c))
    L, _ = lpt(T_EJ, M_EJ)
    opt = carga_optima(T_EJ, M_EJ)
    T = sum(T_EJ)
    print("makespan LPT =", L, "; T =", T, "; T/m =", Fraction(T, M_EJ), "; óptimo (oráculo) =", opt)
    print("razón =", Fraction(L, opt), "; 4/3 - 1/(3m) =", Fraction(4, 3) - Fraction(1, 3 * M_EJ))
    print("Familia 2m-1, 2m-1, ..., m+1, m+1, m, m, m:")
    for m in range(2, 7):
        t = [d for d in range(2 * m - 1, m, -1) for _ in range(2)] + [m] * 3
        L, _ = lpt(t, m)
        o = carga_optima(t, m)
        print("  m = %d: %d tareas, LPT %d, óptimo %d (T/m = %s), razón %s, cota %s" % (
            m, len(t), L, o, Fraction(sum(t), m), Fraction(L, o), Fraction(4, 3) - Fraction(1, 3 * m)))
        assert L == 4 * m - 1 and o == 3 * m and Fraction(L, o) == Fraction(4, 3) - Fraction(1, 3 * m)


def gantt(ax, maquinas, titulo, cota=None, resaltar=None):
    for i, tareas in enumerate(maquinas):
        x = 0
        for d in tareas:
            ax.barh(i, d, left=x, color=COLOR[d], ec="white", height=0.6)
            ax.text(x + d / 2, i, str(d), ha="center", va="center", color="white", fontsize=10, weight="bold")
            x += d
        ax.text(x + 0.2, i, "carga %d" % x, va="center", fontsize=9, color=ROJO if x == resaltar else "black")
    if cota:
        ax.axvline(cota, color=GRIS, ls="--")
        ax.text(cota, len(maquinas) - 0.35, "T/m = %g" % cota, color="#666", fontsize=8, ha="center")
    ax.set_yticks(range(len(maquinas)))
    ax.set_yticklabels(["M%d" % (i + 1) for i in range(len(maquinas))])
    ax.invert_yaxis()
    ax.set_xlim(0, 13.5)
    ax.set_title(titulo, fontsize=10)


def fig1():
    _, asign = lpt(T_EJ, M_EJ)
    t = sorted(T_EJ, reverse=True)
    maq = [[t[k] for k in range(len(t)) if asign[k] == i] for i in range(M_EJ)]
    fig, axs = plt.subplots(2, 1, figsize=(8, 4.6), sharex=True)
    gantt(axs[0], maq, "LPT: makespan 11", cota=9, resaltar=11)
    gantt(axs[1], [[5, 4], [5, 4], [3, 3, 3]], "Óptimo: makespan 9 = T/m", cota=9, resaltar=9)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_lpt_vs_optimo.png"), dpi=130)
    plt.close(fig)


def fig2():
    pasos = traza()
    t = sorted(T_EJ, reverse=True)
    frames = []
    for k in range(len(pasos) + 1):
        maq = [[] for _ in range(M_EJ)]
        for j in range(k):
            maq[pasos[j][1]].append(pasos[j][0])
        fig, ax = plt.subplots(figsize=(8, 2.8))
        if k == 0:
            tit = "LPT: tareas ordenadas 5, 5, 4, 4, 3, 3, 3; cargas [0, 0, 0]"
        else:
            x, i, c = pasos[k - 1]
            tit = "Tarea %d (duración %d) a la menos cargada, M%d: cargas %s" % (k, x, i + 1, c)
        gantt(ax, maq, tit, cota=9, resaltar=11 if k == len(pasos) else None)
        fig.tight_layout()
        fig.canvas.draw()
        frames.append(Image.frombuffer("RGBA", fig.canvas.get_width_height(), fig.canvas.buffer_rgba()).convert("RGB"))
        plt.close(fig)
    frames[0].save(os.path.join(OUT, "fig2_traza_lpt.gif"), save_all=True, append_images=frames[1:] + [frames[-1]] * 2,
                   duration=1200, loop=0)


if __name__ == "__main__":
    informe()
    fig1()
    fig2()
    guardar_salida()
