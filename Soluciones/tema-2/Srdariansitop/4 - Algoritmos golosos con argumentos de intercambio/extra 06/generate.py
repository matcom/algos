"""Ejercicio 6 (tema 2, clase 4): selección de intervalos, el que termina primero.

Implementa el goloso, un oráculo por fuerza bruta, y la transformación del argumento de
intercambio: desde un óptimo cualquiera, cambiar el primer intervalo donde difiere del
goloso por el del goloso. Comprueba en cada paso que el conjunto sigue sin solapes, que
no cambia de tamaño y que la medida (posiciones donde difiere del goloso) baja.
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

# Paleta: verde = elegido por el goloso, azul = en el óptimo O, naranja = el intervalo
# que se cambia, gris = no elegido, rojo = solape.
VERDE, AZUL, NARANJA, GRIS, ROJO = "#2e9e5b", "#2f6fdd", "#e08a1e", "#c9d1da", "#d64545"


def compatibles(A, I):
    """Sin solapes: ordenados por fin, cada uno empieza cuando o después que termina el anterior."""
    xs = sorted(A, key=lambda i: I[i][1])
    return all(I[xs[q]][1] <= I[xs[q + 1]][0] for q in range(len(xs) - 1))


def goloso(I):
    """Tomar el que termina primero, descartar los que se solapan, repetir."""
    elegidos, fin = [], float("-inf")
    for i in sorted(range(len(I)), key=lambda i: (I[i][1], I[i][0], i)):
        if I[i][0] >= fin:
            elegidos.append(i)
            fin = I[i][1]
    return elegidos


def optimo(I):
    n = len(I)
    for r in range(n, -1, -1):
        for A in itertools.combinations(range(n), r):
            if compatibles(A, I):
                return r
    return 0


def un_optimo_lejano(I):
    """Un óptimo con el menor prefijo común con el goloso (para el ejemplo)."""
    n, r = len(I), optimo(I)
    G = goloso(I)
    mejor = None
    for A in itertools.combinations(range(n), r):
        if compatibles(A, I):
            A = sorted(A, key=lambda i: I[i][1])
            dif = sum(a != g for a, g in zip(A, G))
            if mejor is None or dif > mejor[0]:
                mejor = (dif, A)
    return mejor[1]


def medida(O, G):
    return sum(o != g for o, g in zip(O, G))


def intercambio(O, G, I):
    """Un paso: el primer j con O[j] != G[j]; O' = O - O[j] + G[j]."""
    for j, (o, g) in enumerate(zip(O, G)):
        if o != g:
            nuevo = O[:j] + [g] + O[j + 1:]
            return nuevo, j
    return None, None


def cadena(O, G, I):
    pasos = [(list(O), None)]
    while True:
        nuevo, j = intercambio(O, G, I)
        if nuevo is None:
            return pasos
        assert compatibles(nuevo, I) and len(nuevo) == len(O)
        assert medida(nuevo, G) < medida(O, G)
        assert I[G[j]][1] <= I[O[j]][1]                    # el del goloso termina antes
        O = nuevo
        pasos.append((list(O), j))


# Instancia del dibujo
I_EJ = [(2, 10), (0, 2), (1, 3), (3, 5), (3, 6), (6, 8), (5, 13), (6, 9), (9, 11), (9, 12),
        (7, 10), (11, 14)]


def experimento(N=3000, semilla=0):
    rng = random.Random(semilla)
    pasos_tot = 0
    for _ in range(N):
        n = rng.randint(0, 10)
        I = []
        for _ in range(n):
            s = rng.randint(0, 20)
            I.append((s, s + rng.randint(1, 8)))
        G = goloso(I)
        assert compatibles(G, I) and len(G) == optimo(I)
        if n:
            O = un_optimo_lejano(I) if n <= 8 else sorted(G, key=lambda i: I[i][1])
            pasos_tot += len(cadena(O, G, I)) - 1
    return N, pasos_tot


def otras_reglas(N=3000, semilla=1):
    reglas = {
        "el que empieza primero": lambda I: sorted(range(len(I)), key=lambda i: I[i][0]),
        "el más corto": lambda I: sorted(range(len(I)), key=lambda i: I[i][1] - I[i][0]),
        "el que termina primero": lambda I: sorted(range(len(I)), key=lambda i: I[i][1]),
    }

    def con_regla(orden, I):
        A = []
        for i in orden:
            if compatibles(A + [i], I):
                A.append(i)
        return len(A)

    rng = random.Random(semilla)
    malas = dict.fromkeys(reglas, 0)
    for _ in range(N):
        n = rng.randint(1, 9)
        I = []
        for _ in range(n):
            s = rng.randint(0, 20)
            I.append((s, s + rng.randint(1, 8)))
        o = optimo(I)
        for nombre, r in reglas.items():
            malas[nombre] += con_regla(r(I), I) < o
    return malas


# Figuras -----------------------------------------------------------------------
def dibujar(ax, I, colores, titulo, etiqueta=None):
    ax.clear()
    orden = sorted(range(len(I)), key=lambda i: I[i][1])
    for fila, i in enumerate(orden):
        y = len(I) - 1 - fila
        s, f = I[i]
        ax.barh(y, f - s, left=s, color=colores.get(i, GRIS), edgecolor="white", height=.7)
        ax.text(s - .2, y, f"I{i+1}", ha="right", va="center", fontsize=8)
        if etiqueta and i in etiqueta:
            ax.text(f + .2, y, etiqueta[i], va="center", fontsize=8, color="#333")
    ax.set_yticks([])
    ax.set_xlim(-1.5, 15.5)
    ax.set_xticks(range(0, 15))
    ax.grid(axis="x", alpha=.25)
    ax.set_title(titulo, fontsize=10)


def fig1():
    G = goloso(I_EJ)
    O = un_optimo_lejano(I_EJ)
    fig, axs = plt.subplots(1, 2, figsize=(13, 5))
    dibujar(axs[0], I_EJ, {i: VERDE for i in G},
            f"Goloso: {len(G)} intervalos (ordenados por fin)",
            {g: f"g{k+1}" for k, g in enumerate(G)})
    dibujar(axs[1], I_EJ, {i: AZUL for i in O},
            f"Otro óptimo O: {len(O)} intervalos",
            {o: f"o{k+1}" for k, o in enumerate(O)})
    fig.suptitle("Los intervalos [s, f) ordenados por instante de fin", fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_instancia.png"), dpi=130)
    plt.close(fig)


def fig2():
    G = goloso(I_EJ)
    pasos = cadena(un_optimo_lejano(I_EJ), G, I_EJ)
    fig, ax = plt.subplots(figsize=(8.5, 5))
    cuadros = []
    for k, (O, j) in enumerate(pasos):
        cuadros.append((O, j, k))

    def cuadro(q):
        O, j, k = cuadros[min(q, len(cuadros) - 1)]
        col = {i: AZUL for i in O}
        for i in O:
            if i in G and O.index(i) == G.index(i):
                col[i] = VERDE
        if j is not None:
            col[O[j]] = NARANJA
        t = ("O inicial" if j is None else
             f"Paso {k}: o{j+1} se cambia por g{j+1} = I{O[j]+1}")
        dibujar(ax, I_EJ, col, f"{t};  |O| = {len(O)},  posiciones distintas del goloso: "
                               f"{medida(O, G)}", {o: f"o{p+1}" for p, o in enumerate(O)})
        fig.tight_layout()

    anim = FuncAnimation(fig, cuadro, frames=list(range(len(cuadros))) + [len(cuadros) - 1] * 2,
                         interval=1300)
    anim.save(os.path.join(OUT, "fig2_intercambios.gif"), writer=PillowWriter(fps=.8))
    plt.close(fig)


def fig3():
    fig, ax = plt.subplots(figsize=(9, 3.2))
    ax.axis("off")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 3)
    ax.barh(2.2, 3, left=1, color=VERDE, height=.5)
    ax.text(2.5, 2.2, r"$g_1 \ldots g_{j-1} = o_1 \ldots o_{j-1}$", color="white", ha="center",
            va="center", fontsize=9)
    ax.barh(1.4, 2, left=4.3, color=NARANJA, height=.5)
    ax.text(5.3, 1.4, r"$g_j$", color="white", ha="center", va="center")
    ax.barh(.6, 3, left=4.6, color=AZUL, height=.5)
    ax.text(6.1, .6, r"$o_j$", color="white", ha="center", va="center")
    ax.barh(.6, 2, left=7.9, color=AZUL, height=.5, alpha=.6)
    ax.text(8.9, .6, r"$o_{j+1}$", color="white", ha="center", va="center")
    for x, txt, ha in ((6.3, r"$f(g_j) \leq f(o_j)$  ", "right"),
                       (7.6, r"  $f(o_j) \leq s(o_{j+1})$", "left")):
        ax.axvline(x, color="#555", ls=":", lw=1)
        ax.text(x, 2.85, txt, ha=ha, fontsize=10)
    ax.set_title(r"El intercambio: $g_j$ no termina después que $o_j$, así que cabe donde estaba $o_j$",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_intercambio.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    G = goloso(I_EJ)
    O = un_optimo_lejano(I_EJ)
    print("instancia:", I_EJ)
    print("goloso:", [f"I{i+1}{I_EJ[i]}" for i in G], " tamaño", len(G),
          "  óptimo (fuerza bruta):", optimo(I_EJ))
    print("óptimo O del ejemplo:", [f"I{i+1}{I_EJ[i]}" for i in O])
    for O2, j in cadena(O, G, I_EJ):
        print("  ", [f"I{i+1}" for i in O2], " medida =", medida(O2, G),
              "" if j is None else f"(cambió la posición {j+1})")
    N, p = experimento()
    print(f"instancias al azar: {N}; goloso = óptimo en todas; intercambios comprobados: {p}")
    for nombre, c in otras_reglas().items():
        print(f"  regla '{nombre}': por debajo del óptimo en {c} de 3000")
    fig1(); fig2(); fig3()
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
