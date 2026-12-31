"""Ejercicio 8 (tema 2, clase 4): el cambio de monedas con {1, 3, 4}.

Compara la regla golosa (la moneda más grande que cabe) con el óptimo por programación
dinámica para cada monto, encuentra el menor monto donde falla y prueba el paso del
argumento de intercambio ("un óptimo que no usa la moneda del goloso tiene monedas que
suman exactamente esa moneda") en cada monto, para ver dónde se rompe.
"""
import builtins
import itertools
import os
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle

_SALIDA = []


def print(*a, **k):                      # imprime y guarda en salida.txt
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: un color por valor de moneda; rojo = el goloso falla, verde = coincide,
# gris = el paso del intercambio se rompe pero el goloso acierta.
COLOR_MONEDA = {1: "#9aa5b1", 3: "#2f6fdd", 4: "#e08a1e", 5: "#2e9e5b", 10: "#7d4cc2",
                25: "#c2417a"}
ROJO, VERDE, GRIS = "#d64545", "#2e9e5b", "#7b8794"
MONEDAS = (1, 3, 4)


def goloso(x, monedas=MONEDAS):
    usadas = []
    for c in sorted(monedas, reverse=True):
        while x >= c:
            usadas.append(c)
            x -= c
    return usadas


def optimo(x, monedas=MONEDAS):
    """Programación dinámica: menor número de monedas para cada monto 0..x."""
    INF = float("inf")
    mejor = [0] + [INF] * x
    for y in range(1, x + 1):
        mejor[y] = min(mejor[y - c] + 1 for c in monedas if c <= y)
    return mejor[x]


def soluciones_optimas(x, monedas=MONEDAS):
    """Todos los multiconjuntos de monedas de tamaño óptimo que suman x."""
    o = optimo(x, monedas)
    sols = set()
    for combo in itertools.combinations_with_replacement(sorted(monedas, reverse=True), o):
        if sum(combo) == x:
            sols.add(combo)
    return sorted(sols, reverse=True)


def sub_suma(multiconjunto, objetivo):
    """¿Hay un submulticonjunto que suma exactamente objetivo?"""
    alcanzables = {0}
    for c in multiconjunto:
        alcanzables |= {a + c for a in alcanzables}
    return objetivo in alcanzables


def paso_intercambio(x, monedas=MONEDAS):
    """El paso que se intenta: G pone c = la moneda más grande <= x. Para cada óptimo O
    sin c, ¿tiene O monedas que sumen exactamente c (para cambiarlas por una c)?
    Devuelve la lista de óptimos sin c donde el paso no se puede hacer."""
    c = max(m for m in monedas if m <= x)
    return [O for O in soluciones_optimas(x, monedas) if c not in O and not sub_suma(O, c)]


def tabla(N=40, monedas=MONEDAS):
    filas = []
    for x in range(1, N + 1):
        g, o = len(goloso(x, monedas)), optimo(x, monedas)
        rotos = paso_intercambio(x, monedas)
        hay_opt_con_c = any(max(m for m in monedas if m <= x) in O
                            for O in soluciones_optimas(x, monedas))
        filas.append((x, g, o, rotos, hay_opt_con_c))
    return filas


# Figuras -----------------------------------------------------------------------
def fig1(filas):
    xs = [f[0] for f in filas]
    fig, ax = plt.subplots(figsize=(11, 4))
    ax.bar([x - .2 for x in xs], [f[1] for f in filas], width=.4,
           color=[ROJO if f[1] > f[2] else VERDE for f in filas], label="goloso")
    ax.bar([x + .2 for x in xs], [f[2] for f in filas], width=.4, color="#2f6fdd",
           label="óptimo (programación dinámica)")
    for f in filas:
        if f[1] > f[2]:
            ax.text(f[0] - .2, f[1] + .15, str(f[0]), ha="center", fontsize=7, color=ROJO)
    ax.set_xticks(xs)
    ax.tick_params(axis="x", labelsize=7)
    ax.set_xlabel("monto")
    ax.set_ylabel("número de monedas")
    ax.set_title("Monedas {1, 3, 4}: la barra del goloso es roja donde usa más monedas que "
                 "el óptimo; el primer monto es el 6", fontsize=10)
    ax.legend(fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_goloso_vs_optimo.png"), dpi=130)
    plt.close(fig)


def monedas_en_fila(ax, y, lista, x0=0.0, r=.38):
    for k, c in enumerate(lista):
        ax.add_patch(Circle((x0 + k * 1.0, y), r, color=COLOR_MONEDA[c]))
        ax.text(x0 + k * 1.0, y, str(c), ha="center", va="center", color="white",
                weight="bold", fontsize=12)


def fig2():
    fig, ax = plt.subplots(figsize=(8, 3.2))
    ax.set_xlim(-1, 9)
    ax.set_ylim(-.8, 2.6)
    ax.axis("off")
    ax.set_aspect("equal")
    monedas_en_fila(ax, 1.8, goloso(6))
    ax.text(3.2, 1.8, f"goloso: {len(goloso(6))} monedas", va="center", fontsize=11, color=ROJO)
    monedas_en_fila(ax, .4, list(soluciones_optimas(6)[0]))
    ax.text(3.2, .4, f"óptimo: {optimo(6)} monedas", va="center", fontsize=11, color=VERDE)
    ax.set_title("Monto 6: tomar el 4 deja un resto de 2, que solo se paga con 1 + 1", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_monto_6.png"), dpi=130)
    plt.close(fig)


def fig3():
    fig, axs = plt.subplots(1, 2, figsize=(12, 3.6))
    for ax in axs:
        ax.set_xlim(-1, 7)
        ax.set_ylim(-1.2, 2.6)
        ax.axis("off")
        ax.set_aspect("equal")
    # {1, 3, 4}, monto 6
    monedas_en_fila(axs[0], 1.6, [3, 3])
    axs[0].text(2.0, 1.6, "óptimo O sin el 4", va="center", fontsize=10)
    axs[0].text(-.5, .5, "¿Monedas de O que sumen 4?\n3 ≠ 4,  3 + 3 = 6 ≠ 4  →  no hay",
                fontsize=10, color=ROJO, va="center")
    axs[0].text(-.5, -.7, "El paso del intercambio se rompe,\ny el goloso falla",
                fontsize=10, va="center")
    axs[0].set_title("{1, 3, 4}, monto 6", fontsize=11)
    # {1, 5, 10, 25}, monto 30, óptimo sin 25: 10+10+10
    monedas_en_fila(axs[1], 1.6, [10, 10, 10])
    axs[1].text(3.0, 1.6, "un cambio de 30 sin el 25", va="center", fontsize=10)
    axs[1].text(-.5, .5, "¿Monedas que sumen 25? Con 10 + 10 + 10 no,\npero ese cambio "
                         "no era óptimo: 25 + 5 usa 2", fontsize=10, color=VERDE, va="center")
    axs[1].text(-.5, -.7, "En {1, 5, 10, 25}, hasta el monto 100, el paso\nno se rompe nunca "
                          "(comprobado con el código)", fontsize=10, va="center")
    axs[1].set_title("{1, 5, 10, 25}, monto 30 (para comparar)", fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_paso_que_se_rompe.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    filas = tabla(40)
    print("monto  goloso  óptimo  óptimos sin la moneda del goloso donde el paso se rompe")
    for x, g, o, rotos, con_c in filas[:15]:
        print(f"{x:5} {g:7} {o:7}   {rotos if rotos else '-'}"
              f"{'' if con_c else '   (ningún óptimo usa la moneda del goloso)'}")
    fallan = [x for x, g, o, _, _ in filas if g > o]
    print("montos hasta 40 donde el goloso falla:", fallan)
    print("menor monto donde falla:", fallan[0], " goloso", goloso(fallan[0]),
          " óptimos", soluciones_optimas(fallan[0]))
    rotos = [x for x, _, _, r, _ in filas if r]
    print("montos hasta 40 donde el paso se rompe para algún óptimo:", rotos)
    print("de ellos, donde el goloso acierta igual:", [x for x in rotos if x not in fallan])
    print("montos <= 40 donde ningún óptimo usa la moneda del goloso:",
          [x for x, _, _, _, c in filas if not c])
    # comparación: sistema {1, 5, 10, 25}
    us = (1, 5, 10, 25)
    malos = [x for x in range(1, 201) if len(goloso(x, us)) > optimo(x, us)]
    rotos_us = [x for x in range(1, 101) if paso_intercambio(x, us)]
    print("{1,5,10,25}: montos <= 200 donde el goloso falla:", malos,
          "; montos <= 100 donde el paso se rompe:", rotos_us)
    fig1(filas); fig2(); fig3()
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
