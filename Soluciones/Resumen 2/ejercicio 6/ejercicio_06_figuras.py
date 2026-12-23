"""Genera las cuatro figuras de ejercicio-06.md.  Uso: python ejercicio_06_figuras.py

  ejercicio-06-fig-horarios.png    los cuatro conjuntos que importan de la instancia de tres tareas, en el tiempo
  ejercicio-06-fig-conjuntos.png   los 8 subconjuntos de {1,2,3}: factibles, infactibles, y dónde falla (I3)
  ejercicio-06-fig-casillas.png    con duraciones iguales, el plazo se cuenta en casillas: d' = piso(d/t)
  ejercicio-06-fig-barrido.png     fracción de instancias que no son matroide, con duraciones iguales y distintas
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.patches as mp
import matplotlib.pyplot as plt

import ejercicio_06 as E
from ejercicio_06 import D3, T3

AQUI = Path(__file__).resolve().parent
OSCURO, ALARMA, CALIDO, VERDE, GRIS = "#1f3a5f", "#c0392b", "#e08e0b", "#2e8b57", "#8a8f98"
COLOR_TAREA = {0: "#1f3a5f", 1: "#e08e0b", 2: "#2e8b57"}

plt.rcParams.update({
    "font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False,
    "axes.titleweight": "bold", "figure.dpi": 160, "savefig.dpi": 160,
})


def guardar(fig, nombre):
    fig.savefig(AQUI / nombre, bbox_inches="tight")
    plt.close(fig)


def etiqueta_conjunto(S):
    return E.en_texto(S)


def figura_horarios():
    filas = [
        ("A = {1}", [0]),
        ("B = {2, 3}", [1, 2]),
        ("A ∪ {2} = {1, 2}", [0, 1]),
        ("A ∪ {3} = {1, 3}", [0, 2]),
    ]
    fig, ax = plt.subplots(figsize=(9.2, 4.4))
    for y, (nombre, S) in enumerate(reversed(filas)):
        orden = sorted(S, key=lambda i: D3[i])                       # el plazo más cercano: el oráculo del apartado (a)
        fin = 0
        for i in orden:
            ini, fin = fin, fin + T3[i]
            ax.add_patch(mp.Rectangle((ini, y - 0.32), T3[i], 0.64, color=COLOR_TAREA[i], ec="white", lw=1.5, zorder=3))
            tarde = fin > D3[i]
            if tarde:                                                # la parte que pasa del plazo, en claro y rayada
                x0 = max(ini, D3[i])
                ax.add_patch(mp.Rectangle((x0, y - 0.32), fin - x0, 0.64, fc="#fbe3df", hatch="///", ec=ALARMA, lw=0, zorder=5))
            ax.text(ini + T3[i] / 2, y, f"tarea {i + 1}\ndura {T3[i]}", ha="center", va="center",
                    color="#7a1f14" if tarde else "white", fontsize=9.3, zorder=6, fontweight="bold")
        L = E.retraso_maximo(orden, T3, D3)
        ok = L == 0
        ax.text(4.55, y, ("factible" if ok else f"no factible: L = {L}"), va="center", fontsize=10,
                color=VERDE if ok else ALARMA, fontweight="bold")
        ax.text(-0.12, y, nombre, ha="right", va="center", fontsize=10.5)
    ax.axvline(2, color="black", lw=1.4, ls="--", zorder=2)
    ax.text(2.08, 3.55, "plazo 2 (las tres tareas)\nrayado: lo que pasa del plazo", ha="left", va="bottom", fontsize=9.5)
    ax.set_xlim(0, 4.5)
    ax.set_ylim(-0.6, 4.1)
    ax.set_xticks(range(5))
    ax.set_yticks([])
    ax.set_xlabel("instante")
    ax.spines["left"].set_visible(False)
    ax.set_title("Instancia $t = (2, 1, 1)$, $d = (2, 2, 2)$: $A$ y $B$ caben; $A$ más una tarea de $B$, no",
                 loc="left", fontsize=10.8, pad=10)
    guardar(fig, "ejercicio-06-fig-horarios.png")


def figura_conjuntos():
    F = E.familia(T3, D3)
    pos = {0b000: (0, 0), 0b001: (-1.5, 1), 0b010: (0, 1), 0b100: (1.5, 1),
           0b011: (-1.5, 2), 0b101: (0, 2), 0b110: (1.5, 2), 0b111: (0, 3)}
    fig, ax = plt.subplots(figsize=(8.2, 5.6))
    for m in pos:
        for e in range(3):
            if not m >> e & 1:
                m2 = m | (1 << e)
                (x1, y1), (x2, y2) = pos[m], pos[m2]
                if m in F and m2 in F:
                    estilo = dict(color=VERDE, lw=2.2, ls="-")
                elif m == 0b001 and m2 in (0b011, 0b101):
                    estilo = dict(color=ALARMA, lw=2.4, ls=(0, (4, 3)))
                else:
                    estilo = dict(color="#c9ccd1", lw=1.2, ls="-")
                ax.plot([x1, x2], [y1, y2], zorder=1, **estilo)
    for m, (x, y) in pos.items():
        factible = m in F
        ax.add_patch(plt.Circle((x, y), 0.34, fc="#d7efe0" if factible else "#f6d9d5", ec=VERDE if factible else ALARMA,
                                lw=2, zorder=3))
        ax.text(x, y, E.en_texto(E.elementos(m)), ha="center", va="center", fontsize=10.5, zorder=4)
    # A y B marcados
    ax.add_patch(plt.Circle(pos[0b001], 0.43, fill=False, ec=OSCURO, lw=2.6, zorder=2))
    ax.add_patch(plt.Circle(pos[0b110], 0.43, fill=False, ec=CALIDO, lw=2.6, zorder=2))
    ax.text(pos[0b001][0] - 0.55, pos[0b001][1], "A\n(1 tarea)", ha="right", va="center", color=OSCURO, fontweight="bold")
    ax.text(pos[0b110][0] + 0.55, pos[0b110][1], "B\n(2 tareas)", ha="left", va="center", color="#a85f00", fontweight="bold")
    ax.text(-3.0, 3.25, "aristas rojas: ni $A \\cup \\{2\\}$ ni $A \\cup \\{3\\}$\nson factibles, así que (I3) falla", ha="left",
            va="center", color=ALARMA, fontsize=10)
    ax.set_xlim(-3.0, 3.0)
    ax.set_ylim(-0.6, 3.6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Los $2^3 = 8$ subconjuntos: verde factible, rojo no (aristas = agregar una tarea)", loc="left", fontsize=10.8)
    guardar(fig, "ejercicio-06-fig-conjuntos.png")


def figura_casillas():
    t = 3
    plazos = [2, 4, 7, 10, 12]
    fig, ax = plt.subplots(figsize=(9.4, 4.6))
    for k in range(4):                                                # las casillas de largo t
        ax.axvspan(k * t, (k + 1) * t, color="#eef0f3" if k % 2 == 0 else "#f9fafb", zorder=0)
        ax.text(k * t + t / 2, 5.45, f"casilla {k + 1}", ha="center", fontsize=9.5, color=GRIS)
    for fila, d in enumerate(reversed(plazos)):
        dp = d // t
        for k in range(dp):                                            # casillas completas antes del plazo
            ax.add_patch(mp.Rectangle((k * t + 0.06, fila - 0.3), t - 0.12, 0.6, color=VERDE, alpha=0.85, zorder=3))
        resto = d - dp * t
        if resto > 0:                                                  # la casilla que no alcanza a terminar
            ax.add_patch(mp.Rectangle((dp * t + 0.06, fila - 0.3), resto - 0.06, 0.6, fill=False, hatch="////", ec=ALARMA, lw=0.8, zorder=3))
        ax.plot([d, d], [fila - 0.42, fila + 0.42], color="black", lw=2.2, zorder=5)
        ax.text(12.35, fila, f"$d = {d}$   →   $d' = \\lfloor {d}/3 \\rfloor = {dp}$", va="center", fontsize=10.2)
    ax.set_xlim(0, 12)
    ax.set_ylim(-0.7, 5.8)
    ax.set_xticks(range(0, 13, 3))
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("instante   (cada tarea dura $t = 3$ y la $p$-ésima termina en $3p$)")
    ax.set_title("Con duraciones iguales el plazo se cuenta en casillas enteras: la tarea $p$ cabe si $3p \\leq d$, es decir $p \\leq d'$",
                 loc="left", fontsize=10.2)
    guardar(fig, "ejercicio-06-fig-casillas.png")


def figura_barrido():
    cuenta, _ = E.clasificar(5)
    ns = [2, 3, 4, 5]
    fig, ax = plt.subplots(figsize=(8.2, 4.8))
    ancho = 0.36
    for desplazamiento, iguales, color, nombre in ((-ancho / 2, True, VERDE, "duraciones iguales"),
                                                   (ancho / 2, False, ALARMA, "duraciones distintas")):
        for n in ns:
            inst, nm, _ = cuenta[(n, iguales)]
            frac = 100 * nm / inst
            ax.bar(n + desplazamiento, frac, ancho, color=color, label=nombre if n == ns[0] else None, zorder=3)
            ax.text(n + desplazamiento, frac + 0.9, f"{nm:,} de\n{inst:,}".replace(",", " "), ha="center", va="bottom", fontsize=8.8)
    ax.set_xticks(ns)
    ax.set_ylim(0, 48)
    ax.set_xlabel("número de tareas $n$")
    ax.set_ylabel("% de instancias que no son matroide")
    ax.set_title("Todas las instancias con $t \\in \\{1,2,3\\}$, $d \\in \\{1,\\dots,6\\}$ y a lo sumo 5 tareas", loc="left", fontsize=10.6)
    ax.grid(axis="y", color="#e3e5e8", lw=0.8, zorder=0)
    ax.legend(frameon=False, loc="upper left")
    guardar(fig, "ejercicio-06-fig-barrido.png")


if __name__ == "__main__":
    figura_horarios()
    figura_conjuntos()
    figura_casillas()
    figura_barrido()
    print("figuras escritas en", AQUI)
