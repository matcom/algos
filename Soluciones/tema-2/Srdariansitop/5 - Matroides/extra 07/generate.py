"""Ejercicio 7 (tema 2, clase 5): a lo sumo k en total y a lo sumo c_j por clase.

Comprueba por fuerza bruta que la intersección de un uniforme y un de partición es un
matroide y que el goloso es óptimo; que lo mismo pasa con dos particiones anidadas (una
refina a la otra), y que con las particiones cruzadas de la §10 (aristas por vértice
izquierdo y por vértice derecho) puede fallar.
"""
import builtins
import itertools
import os
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

_SALIDA = []


def print(*a, **k):                      # imprime y guarda en salida.txt
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: un color por clase (CLASES), verde = tomado, rojo = rechazado / falla,
# gris = cajas de la otra restricción, azul = A del contraejemplo.
CLASES = ["#2f6fdd", "#e08a1e", "#8e44ad"]
VERDE, ROJO, GRIS, AZUL = "#2e9e5b", "#d64545", "#7b8794", "#2f6fdd"


# --- código del capítulo -----------------------------------------------------------
def goloso(E, w, independiente):
    S = []
    for e in sorted(E, key=lambda e: -w[e]):
        if independiente(S + [e]):
            S.append(e)
    return S


def peso(S, w):
    return sum(w[e] for e in S)


def optimo(E, w, independiente):
    return max(peso(C, w) for r in range(len(E) + 1)
               for C in itertools.combinations(E, r) if independiente(list(C)))


def familia(E, independiente):
    return {frozenset(C) for r in range(len(E) + 1)
            for C in itertools.combinations(E, r) if independiente(list(C))}


def es_matroide(I):
    if frozenset() not in I:
        return False
    if any(A - {x} not in I for A in I for x in A):
        return False
    return all(any(A | {e} in I for e in B - A)
               for A in I for B in I if len(A) < len(B))


# --- restricciones ---------------------------------------------------------------------
def particion(clase, cupo):
    def ind(S):
        cuenta = {}
        for e in S:
            cuenta[clase[e]] = cuenta.get(clase[e], 0) + 1
        return all(c <= cupo[j] for j, c in cuenta.items())
    return ind


def interseccion(*inds):
    return lambda S: all(f(S) for f in inds)


def uniforme_y_particion(N=600, semilla=7):
    rng = random.Random(semilla)
    goloso_ok = 0
    for _ in range(N):
        n = rng.randint(1, 7)
        E = list(range(n))
        m = rng.randint(1, 3)
        clase = {e: rng.randrange(m) for e in E}
        cupo = {j: rng.randint(0, 3) for j in range(m)}
        k = rng.randint(0, n)
        ind = interseccion(lambda S: len(S) <= k, particion(clase, cupo))
        assert es_matroide(familia(E, ind))
        for _ in range(5):
            w = {e: rng.randint(0, 9) for e in E}
            assert peso(goloso(E, w, ind), w) == optimo(E, w, ind)
            goloso_ok += 1
    return N, goloso_ok


def anidadas(N=600, semilla=8):
    """Dos particiones donde cada clase fina está dentro de una clase gruesa."""
    rng = random.Random(semilla)
    for _ in range(N):
        n = rng.randint(1, 7)
        E = list(range(n))
        mf = rng.randint(1, 4)
        fina = {e: rng.randrange(mf) for e in E}
        mg = rng.randint(1, mf)
        gruesa_de = {j: rng.randrange(mg) for j in range(mf)}
        gruesa = {e: gruesa_de[fina[e]] for e in E}
        cf = {j: rng.randint(0, 3) for j in range(mf)}
        cg = {j: rng.randint(0, 4) for j in range(mg)}
        assert es_matroide(familia(E, interseccion(particion(fina, cf),
                                                   particion(gruesa, cg))))
    return N


def cruzadas(N=600, semilla=9):
    """Aristas de un bipartito: clase por extremo izquierdo y por extremo derecho, cupo 1."""
    rng = random.Random(semilla)
    fallan = 0
    for _ in range(N):
        a, b = rng.randint(1, 3), rng.randint(1, 3)
        E = [(i, j) for i in range(a) for j in range(b) if rng.random() < .6]
        izq = {e: e[0] for e in E}
        der = {e: e[1] for e in E}
        uno = {i: 1 for i in range(3)}
        ind = interseccion(particion(izq, uno), particion(der, uno))
        fallan += not es_matroide(familia(E, ind))
    return N, fallan


# Ejemplo para la figura 1
EJ = ["a1", "a2", "a3", "b1", "b2", "c1", "c2"]
CLASE_EJ = {"a1": 0, "a2": 0, "a3": 0, "b1": 1, "b2": 1, "c1": 2, "c2": 2}
CUPO_EJ = {0: 2, 1: 1, 2: 2}
K_EJ = 4
W_EJ = {"a1": 9, "a2": 8, "a3": 7, "b1": 6, "b2": 5, "c1": 4, "c2": 3}


def traza_ejemplo():
    ind = interseccion(lambda S: len(S) <= K_EJ, particion(CLASE_EJ, CUPO_EJ))
    S, pasos = [], []
    for e in sorted(EJ, key=lambda e: -W_EJ[e]):
        if ind(S + [e]):
            S.append(e)
            pasos.append((e, "entra"))
        elif len(S) + 1 > K_EJ:
            pasos.append((e, f"rechazo: ya hay k = {K_EJ}"))
        else:
            pasos.append((e, f"rechazo: clase llena (c = {CUPO_EJ[CLASE_EJ[e]]})"))
    return S, pasos, optimo(EJ, W_EJ, ind)


# --- figuras -------------------------------------------------------------------------
def fig1(S, pasos, opt):
    fig, ax = plt.subplots(figsize=(10, 3.6))
    ax.axis("off")
    ax.set_xlim(0, 10)
    ax.set_ylim(-.4, 4.1)
    x = .3
    for j, nombre in enumerate(["clase 1 (c = 2)", "clase 2 (c = 1)", "clase 3 (c = 2)"]):
        elems = [e for e in EJ if CLASE_EJ[e] == j]
        ancho = len(elems) * .9 + .2
        ax.add_patch(FancyBboxPatch((x, 2.0), ancho, 1.1, boxstyle="round,pad=0.05",
                                    fc="white", ec=CLASES[j], lw=2))
        ax.text(x + ancho / 2, 3.3, nombre, ha="center", color=CLASES[j], fontsize=9)
        for i, e in enumerate(elems):
            col = VERDE if e in S else ROJO
            ax.add_patch(Rectangle((x + .15 + .9 * i, 2.2), .75, .7, color=col, alpha=.85))
            ax.text(x + .52 + .9 * i, 2.55, f"{e}\n{W_EJ[e]}", ha="center", va="center",
                    color="white", fontsize=8)
        x += ancho + .4
    ax.add_patch(FancyBboxPatch((.15, 1.85), x - .35, 1.85, boxstyle="round,pad=0.05",
                                fc="none", ec=GRIS, lw=1.5, ls="--"))
    ax.text(x - .1, 3.82, f"todo E: a lo sumo k = {K_EJ}", ha="right", color=GRIS, fontsize=9)
    linea = "   ".join(f"{e}: {r}" for e, r in pasos)
    ax.text(.2, 1.2, "orden del goloso:", fontsize=9)
    for i, (e, r) in enumerate(pasos):
        ax.text(.2 + (i % 3) * 3.3, .75 - (i // 3) * .4, f"{e} ({W_EJ[e]}): {r}", fontsize=8,
                color=VERDE if r == "entra" else ROJO)
    ax.set_title(f"Goloso: toma {S}, peso {peso(S, W_EJ)}; el óptimo por fuerza bruta es "
                 f"{opt}", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_ejemplo.png"), dpi=130)
    plt.close(fig)


def fig2():
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2))
    ax = axs[0]
    ax.axis("off")
    ax.set_xlim(0, 6)
    ax.set_ylim(0, 4)
    ax.add_patch(FancyBboxPatch((.2, .4), 5.6, 2.8, boxstyle="round,pad=0.05", fc="none",
                                ec=GRIS, lw=2, ls="--"))
    ax.text(3, 3.45, "la única clase del uniforme: E", ha="center", color=GRIS)
    for j, x0 in enumerate([.5, 2.3, 4.1]):
        ax.add_patch(FancyBboxPatch((x0, .8), 1.4, 2.0, boxstyle="round,pad=0.05",
                                    fc=CLASES[j], alpha=.25, ec=CLASES[j], lw=2))
        ax.text(x0 + .7, 1.8, f"E_{j+1}", ha="center", color=CLASES[j], fontsize=12)
    ax.set_title("Anidadas: cada clase de la partición está\ndentro de una clase del "
                 "uniforme", fontsize=10)

    ax = axs[1]
    ax.axis("off")
    ax.set_xlim(-.8, 3)
    ax.set_ylim(-.9, 3)
    celdas = {(0, 0): "u1v1", (0, 1): "u1v2", (1, 0): "u2v1", (1, 1): "u2v2"}
    for i in range(2):
        ax.add_patch(FancyBboxPatch((0, 1.6 - 1.2 * i), 2.2, .8, boxstyle="round,pad=0.05",
                                    fc=CLASES[0], alpha=.15, ec=CLASES[0], lw=2))
        ax.text(-.45, 2.0 - 1.2 * i, f"u{i+1}", color=CLASES[0], ha="center", fontsize=11)
        ax.add_patch(FancyBboxPatch((.05 + 1.15 * i, .25), .95, 2.3,
                                    boxstyle="round,pad=0.05", fc="none", ec=CLASES[1],
                                    lw=2, ls="--"))
        ax.text(.52 + 1.15 * i, -.25, f"v{i+1}", color=CLASES[1], ha="center", fontsize=11)
    for (i, j), nom in celdas.items():
        col = AZUL if nom == "u1v1" else ROJO if nom in ("u1v2", "u2v1") else "#dde3ea"
        ax.add_patch(Rectangle((.2 + 1.15 * j, 1.75 - 1.2 * i), .65, .5, color=col))
        ax.text(.52 + 1.15 * j, 2.0 - 1.2 * i, nom, ha="center", va="center",
                color="white" if col != "#dde3ea" else "#333", fontsize=9)
    ax.set_title("Cruzadas (§10): filas = aristas de cada vértice izquierdo,\ncolumnas = de "
                 "cada derecho. A = {u1v1} contra B = {u1v2, u2v1}", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_anidadas_y_cruzadas.png"), dpi=130)
    plt.close(fig)


def fig3(filas):
    fig, ax = plt.subplots(figsize=(8, 3.4))
    nombres = [f for f, _, _ in filas]
    tot = [t for _, t, _ in filas]
    mal = [m for _, _, m in filas]
    ax.barh(nombres, tot, color="#dde3ea", label="instancias")
    ax.barh(nombres, mal, color=ROJO, label="no son matroide")
    for i, (t, m) in enumerate(zip(tot, mal)):
        ax.text(t + 5, i, f"{m} de {t}", va="center", fontsize=9)
    ax.set_xlim(0, max(tot) * 1.25)
    ax.legend(loc="lower right", fontsize=8)
    ax.set_title("Instancias al azar: solo las particiones cruzadas dejan de ser matroide",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_comprobacion.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    S, pasos, opt = traza_ejemplo()
    print("ejemplo: k =", K_EJ, " cupos", CUPO_EJ)
    for e, r in pasos:
        print(f"  {e} (w = {W_EJ[e]}): {r}")
    print("goloso:", S, "peso", peso(S, W_EJ), "  óptimo:", opt)
    n1, gok = uniforme_y_particion()
    print("uniforme ∩ partición al azar: matroide en", n1, "de", n1,
          "; goloso = óptimo en", gok, "pesos")
    n2 = anidadas()
    print("dos particiones anidadas al azar: matroide en", n2, "de", n2)
    n3, f3 = cruzadas()
    print("particiones cruzadas (aristas de un bipartito, cupo 1): no matroide en", f3,
          "de", n3)
    C4 = [(0, 0), (0, 1), (1, 0), (1, 1)]
    uno = {0: 1, 1: 1}
    I = familia(C4, interseccion(particion({e: e[0] for e in C4}, uno),
                                 particion({e: e[1] for e in C4}, uno)))
    A, B = frozenset([(0, 0)]), frozenset([(0, 1), (1, 0)])
    print("ciclo de 4 aristas: ¿matroide?", es_matroide(I), " A + e para e en B:",
          [A | {e} in I for e in B])
    fig1(S, pasos, opt); fig2()
    fig3([("uniforme ∩ partición", n1, 0), ("particiones anidadas", n2, 0),
          ("particiones cruzadas", n3, f3)])
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
