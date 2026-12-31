"""Ejercicio 1 (tema 2, clase 4): traza del plazo más cercano con seis tareas.

t = (3, 2, 1, 4, 3, 2), d = (6, 8, 9, 9, 14, 15). Se calcula el orden del plazo más
cercano, los instantes de terminación y los retrasos, el retraso máximo L, el mismo
cálculo con el desempate de las tareas 3 y 4 al revés, y el óptimo por fuerza bruta
sobre los 720 órdenes.
"""
import builtins
import itertools
import os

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

# Paleta: azul = tarea a tiempo, rojo = tarea con retraso, gris = plazo,
# naranja = bloque de tareas con el mismo plazo (3 y 4).
AZUL, ROJO, GRIS, NARANJA, VERDE = "#2f6fdd", "#d64545", "#7b8794", "#e08a1e", "#2e9e5b"

T = [3, 2, 1, 4, 3, 2]
D = [6, 8, 9, 9, 14, 15]
N = len(T)


# --- código del capítulo (§2 y §3) -------------------------------------------
def detalle(orden, t, d):
    fin, finales, retrasos = 0, {}, {}
    for i in orden:
        fin += t[i]
        finales[i] = fin
        retrasos[i] = max(0, fin - d[i])
    return finales, retrasos


def retraso(orden, t, d):
    return max(detalle(orden, t, d)[1].values())


def plazo_mas_cercano(t, d):
    return sorted(range(len(t)), key=lambda i: d[i])     # sorted es estable


ORDEN_A = plazo_mas_cercano(T, D)                # desempate 3 antes que 4
ORDEN_B = [0, 1, 3, 2, 4, 5]                     # desempate 4 antes que 3
TODOS = [retraso(p, T, D) for p in itertools.permutations(range(N))]
OPT = min(TODOS)


def tabla(orden, titulo):
    fin, ret = detalle(orden, T, D)
    print(titulo)
    print("  tarea  t  d  inicio  fin  retraso")
    for i in orden:
        print(f"  {i+1:5} {T[i]:2} {D[i]:2} {fin[i]-T[i]:7} {fin[i]:4} {ret[i]:8}")
    print("  L =", max(ret.values()), "  suma de retrasos =", sum(ret.values()),
          "  suma de terminaciones =", sum(fin.values()))


def gantt(ax, orden, titulo):
    fin, ret = detalle(orden, T, D)
    for fila, i in enumerate(orden):
        y = N - 1 - fila
        color = ROJO if ret[i] > 0 else AZUL
        if i in (2, 3):
            ax.barh(y, T[i], left=fin[i] - T[i], color=color, edgecolor=NARANJA, lw=2.5)
        else:
            ax.barh(y, T[i], left=fin[i] - T[i], color=color, edgecolor="white")
        ax.text(fin[i] - T[i] / 2, y, f"tarea {i+1}" if T[i] > 1 else f"{i+1}", color="white", ha="center",
                va="center", fontsize=9, weight="bold")
        ax.plot([D[i], D[i]], [y - .42, y + .42], color=GRIS, lw=2.5)
        txt = f"d={D[i]}, f={fin[i]}, ℓ={ret[i]}"
        ax.text(15.4, y, txt, va="center", fontsize=9, color=ROJO if ret[i] else "#333")
    ax.set_yticks([])
    ax.set_xlim(0, 19)
    ax.set_xticks(range(0, 16))
    ax.set_xlabel("tiempo")
    ax.set_title(f"{titulo}:  L = {retraso(orden, T, D)}", fontsize=11)
    ax.grid(axis="x", alpha=.25)


def fig1():
    fig, axs = plt.subplots(1, 2, figsize=(14, 4.6))
    gantt(axs[0], ORDEN_A, "Orden 1, 2, 3, 4, 5, 6 (3 antes que 4)")
    gantt(axs[1], ORDEN_B, "Orden 1, 2, 4, 3, 5, 6 (4 antes que 3)")
    fig.suptitle("Plazo más cercano: barra = tarea (rojo si llega tarde), raya gris = plazo; "
                 "borde naranja = bloque de plazo 9", fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_horarios_dos_desempates.png"), dpi=130)
    plt.close(fig)


def fig2():
    """Traza: se agrega una tarea por fotograma, en el orden del plazo más cercano."""
    fig, ax = plt.subplots(figsize=(9, 4.6))
    fin, ret = detalle(ORDEN_A, T, D)

    def dibujar(k):
        ax.clear()
        for fila, i in enumerate(ORDEN_A[:k]):
            y = N - 1 - fila
            ax.barh(y, T[i], left=fin[i] - T[i], color=ROJO if ret[i] else AZUL)
            ax.text(fin[i] - T[i] / 2, y, f"{i+1}", color="white", ha="center",
                    va="center", weight="bold")
            ax.text(15.6, y, f"f={fin[i]}  ℓ={ret[i]}", va="center", fontsize=9)
        for fila, i in enumerate(ORDEN_A):
            y = N - 1 - fila
            ax.plot([D[i], D[i]], [y - .42, y + .42], color=GRIS, lw=2.5)
        L = max([ret[i] for i in ORDEN_A[:k]], default=0)
        ax.set_yticks(range(N))
        ax.set_yticklabels([f"tarea {i+1} (t={T[i]}, d={D[i]})" for i in reversed(ORDEN_A)],
                           fontsize=8)
        ax.set_xlim(0, 19)
        ax.set_xticks(range(0, 16))
        ax.grid(axis="x", alpha=.25)
        reloj = fin[ORDEN_A[k - 1]] if k else 0
        ax.set_title(f"Paso {k}: la máquina queda libre en {reloj};  L hasta ahora = {L}")
        fig.tight_layout()

    anim = FuncAnimation(fig, dibujar, frames=list(range(N + 1)) + [N] * 2, interval=900)
    anim.save(os.path.join(OUT, "fig2_traza_plazo_mas_cercano.gif"), writer=PillowWriter(fps=1))
    plt.close(fig)


def fig3():
    fig, ax = plt.subplots(figsize=(8, 4))
    valores = sorted(set(TODOS))
    cuenta = [TODOS.count(v) for v in valores]
    colores = [VERDE if v == OPT else GRIS for v in valores]
    ax.bar([str(v) for v in valores], cuenta, color=colores)
    for x, c in enumerate(cuenta):
        ax.text(x, c + 3, str(c), ha="center", fontsize=8)
    ax.set_xlabel("retraso máximo L")
    ax.set_ylabel("número de órdenes")
    ax.set_title(f"Los {len(TODOS)} órdenes de las seis tareas: el mínimo es L = {OPT} "
                 f"({TODOS.count(OPT)} órdenes lo alcanzan)", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_fuerza_bruta.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    print("orden del plazo más cercano:", [i + 1 for i in ORDEN_A])
    tabla(ORDEN_A, "Desempate 3 antes que 4:")
    tabla(ORDEN_B, "Desempate 4 antes que 3:")
    print("óptimo por fuerza bruta sobre", len(TODOS), "órdenes: L =", OPT,
          " órdenes que lo alcanzan:", TODOS.count(OPT))
    print("L = 0 imposible: las cuatro tareas de plazo <= 9 suman", sum(T[:4]), "> 9")
    fig1(); fig2(); fig3()
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
