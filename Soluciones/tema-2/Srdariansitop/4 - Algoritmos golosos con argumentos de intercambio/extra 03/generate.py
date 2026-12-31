"""Ejercicio 3 (tema 2, clase 4): existe un horario óptimo sin tiempo ocioso.

Un horario da a cada tarea un instante de inicio s_i >= 0 con los intervalos
[s_i, s_i + t_i) disjuntos. `compactar` corre las tareas a la izquierda conservando el
orden. Se comprueba en horarios al azar que ningún f_i crece y que L no sube, y se
muestra que con instantes de liberación r_i (ejercicio 9) la compactación deja de valer.
"""
import builtins
import itertools
import os
import random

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

# Paleta: azul = a tiempo, rojo = con retraso, gris = plazo, amarillo = hueco ocioso,
# verde = instante de liberación.
AZUL, ROJO, GRIS, AMARILLO, VERDE = "#2f6fdd", "#d64545", "#7b8794", "#f2c14e", "#2e9e5b"


def retrasos(s, t, d):
    return [max(0, s[i] + t[i] - d[i]) for i in range(len(t))]


def L_de(s, t, d):
    return max(retrasos(s, t, d))


def valido(s, t, r=None):
    n = len(t)
    r = r or [0] * n
    if any(s[i] < r[i] for i in range(n)):
        return False
    orden = sorted(range(n), key=lambda i: s[i])
    return all(s[orden[k]] + t[orden[k]] <= s[orden[k + 1]] for k in range(n - 1))


def compactar(s, t):
    """Mismo orden, cada tarea empieza cuando termina la anterior (la primera en 0)."""
    orden = sorted(range(len(t)), key=lambda i: s[i])
    nuevo, reloj = [0] * len(t), 0
    for i in orden:
        nuevo[i] = reloj
        reloj += t[i]
    return nuevo


def horario_al_azar(t, rng):
    """Un orden al azar con huecos al azar entre las tareas."""
    orden = rng.sample(range(len(t)), len(t))
    s, reloj = [0] * len(t), 0
    for i in orden:
        reloj += rng.choice([0, 0, rng.randint(1, 6)])
        s[i] = reloj
        reloj += t[i]
    return s


# Instancia del dibujo
T = [3, 2, 4, 1, 2]
D = [6, 4, 12, 9, 10]
S = [5, 0, 12, 3, 8]        # orden 2, 4, 1, 5, 3 con huecos


def experimento(N=5000, semilla=0):
    rng = random.Random(semilla)
    bajo_estricto = 0
    for _ in range(N):
        n = rng.randint(1, 7)
        t = [rng.randint(1, 8) for _ in range(n)]
        d = [rng.randint(1, 30) for _ in range(n)]
        s = horario_al_azar(t, rng)
        assert valido(s, t)
        c = compactar(s, t)
        assert valido(c, t)
        assert all(c[i] <= s[i] for i in range(n))               # ningún f_i crece
        assert L_de(c, t, d) <= L_de(s, t, d)
        bajo_estricto += L_de(c, t, d) < L_de(s, t, d)
    return N, bajo_estricto


# Con liberaciones: óptimo general vs óptimo sin huecos
TR, DR, RR = [5, 1], [100, 2], [0, 1]


def optimo_con_liberacion(t, d, r):
    """Para un orden fijo, lo mejor es empezar cada tarea lo antes posible."""
    mejor = None
    for orden in itertools.permutations(range(len(t))):
        s, reloj = [0] * len(t), 0
        for i in orden:
            s[i] = max(reloj, r[i])
            reloj = s[i] + t[i]
        v = L_de(s, t, d)
        if mejor is None or v < mejor[0]:
            mejor = (v, s)
    return mejor


def optimo_sin_huecos_con_liberacion(t, d, r):
    mejor = None
    for orden in itertools.permutations(range(len(t))):
        s, reloj = [0] * len(t), 0
        for i in orden:
            s[i] = reloj
            reloj += t[i]
        if valido(s, t, r):
            v = L_de(s, t, d)
            if mejor is None or v < mejor[0]:
                mejor = (v, s)
    return mejor


# Figuras -----------------------------------------------------------------------
def dibujar(ax, s, t, d, titulo, r=None):
    ax.clear()
    n = len(t)
    orden = sorted(range(n), key=lambda i: s[i])
    reloj = 0
    for i in orden:
        if s[i] > reloj:
            ax.axvspan(reloj, s[i], color=AMARILLO, alpha=.35, lw=0)
        reloj = s[i] + t[i]
    ret = retrasos(s, t, d)
    for i in range(n):
        y = n - 1 - i
        ax.barh(y, t[i], left=s[i], color=ROJO if ret[i] else AZUL)
        ax.text(s[i] + t[i] / 2, y, str(i + 1), color="white", ha="center", va="center",
                weight="bold")
        ax.plot([d[i]] * 2, [y - .42, y + .42], color=GRIS, lw=2.5)
        if r is not None:
            ax.plot([r[i]] * 2, [y - .42, y + .42], color=VERDE, lw=2.5, ls=":")
    ax.set_yticks(range(n))
    ax.set_yticklabels([f"tarea {i+1}" for i in reversed(range(n))], fontsize=8)
    ax.grid(axis="x", alpha=.25)
    ax.set_title(f"{titulo}:  L = {max(ret)}", fontsize=10)


def fig1():
    fig, axs = plt.subplots(2, 1, figsize=(9, 5.6), sharex=True)
    dibujar(axs[0], S, T, D, "Horario con tiempo ocioso (amarillo)")
    dibujar(axs[1], compactar(S, T), T, D, "El mismo orden, compactado")
    axs[1].set_xlim(0, 17)
    axs[1].set_xlabel("tiempo  (raya gris = plazo)")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_compactar.png"), dpi=130)
    plt.close(fig)


def fig2():
    """GIF: las tareas se corren a la izquierda de una en una, en el orden del horario."""
    orden = sorted(range(len(T)), key=lambda i: S[i])
    estados, s = [list(S)], list(S)
    reloj = 0
    for i in orden:
        s = list(s)
        s[i] = reloj
        reloj += T[i]
        estados.append(s)
    fig, ax = plt.subplots(figsize=(9, 3.6))

    def cuadro(k):
        ax.clear()
        ax.set_xlim(0, 17)
        dibujar(ax, estados[k], T, D,
                f"Paso {k}: " + ("horario original" if k == 0 else
                                 f"la tarea {orden[k-1]+1} empieza en {estados[k][orden[k-1]]}"))
        ax.set_xlim(0, 17)
        fig.tight_layout()

    anim = FuncAnimation(fig, cuadro, frames=list(range(len(estados))) + [len(estados) - 1] * 2,
                         interval=1000)
    anim.save(os.path.join(OUT, "fig2_compactar_paso_a_paso.gif"), writer=PillowWriter(fps=1))
    plt.close(fig)


def fig3(N=600, semilla=1):
    rng = random.Random(semilla)
    xs, ys = [], []
    for _ in range(N):
        n = rng.randint(2, 7)
        t = [rng.randint(1, 8) for _ in range(n)]
        d = [rng.randint(1, 30) for _ in range(n)]
        s = horario_al_azar(t, rng)
        xs.append(L_de(s, t, d))
        ys.append(L_de(compactar(s, t), t, d))
    fig, ax = plt.subplots(figsize=(5.8, 5.2))
    ax.scatter(xs, ys, s=12, alpha=.5, color=AZUL)
    m = max(xs) + 1
    ax.plot([0, m], [0, m], color=ROJO, lw=1.5, label="L compactado = L original")
    ax.set_xlabel("L del horario con huecos")
    ax.set_ylabel("L después de compactar")
    ax.set_title(f"{N} horarios al azar: ningún punto sobre la diagonal", fontsize=10)
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_experimento.png"), dpi=130)
    plt.close(fig)


def fig4():
    v1, s1 = optimo_con_liberacion(TR, DR, RR)
    v2, s2 = optimo_sin_huecos_con_liberacion(TR, DR, RR)
    fig, axs = plt.subplots(2, 1, figsize=(8.5, 4), sharex=True)
    dibujar(axs[0], s2, TR, DR, "Con liberaciones, el mejor horario sin huecos", r=RR)
    dibujar(axs[1], s1, TR, DR, "Esperando un instante (hueco amarillo)", r=RR)
    axs[1].set_xlim(0, 8)
    axs[1].set_xlabel("tiempo  (punteado verde = liberación r_i, gris = plazo; el plazo 100 queda fuera)")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig4_con_liberaciones.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    print("instancia: t =", T, " d =", D)
    print("horario con huecos s =", S, " f =", [S[i] + T[i] for i in range(len(T))],
          " L =", L_de(S, T, D))
    c = compactar(S, T)
    print("compactado         s =", c, " f =", [c[i] + T[i] for i in range(len(T))],
          " L =", L_de(c, T, D))
    N, b = experimento()
    print(f"horarios al azar: {N}; ningún f_i creció ni L subió; L bajó estrictamente en {b}")
    v1, s1 = optimo_con_liberacion(TR, DR, RR)
    v2, s2 = optimo_sin_huecos_con_liberacion(TR, DR, RR)
    print("con liberaciones t =", TR, " d =", DR, " r =", RR)
    print("  óptimo (con huecos permitidos): L =", v1, " inicios", s1)
    print("  mejor sin huecos:               L =", v2, " inicios", s2)
    fig1(); fig2(); fig3(); fig4()
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
