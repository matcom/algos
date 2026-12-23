"""
Genera las figuras del ejercicio 3 (PNG, en esta misma carpeta).

    python3 ej03_figuras.py
"""

import os
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from ej03_pila import (
    PilaIngenua, PilaMinimo, PilaMinimoAux, PilaMinimoSinRestaurar, aplicar,
    costos_push_arreglo, generar_secuencia, primer_desacuerdo,
)

AQUI = os.path.dirname(os.path.abspath(__file__))
AZUL, NARANJA, VERDE, GRIS, ROJO = "#1f6f8b", "#d1661a", "#3a8f5c", "#6b7280", "#b3243c"

plt.rcParams.update({
    "font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.alpha": 0.25, "figure.dpi": 130,
})


def guardar(fig, nombre):
    ruta = os.path.join(AQUI, nombre)
    fig.savefig(ruta, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("escrita", ruta)


# ---------------------------------------------------------------------------
# Figura 1: la pila de pares, estado a estado
# ---------------------------------------------------------------------------
def figura_estados():
    ops = [("push", 5), ("push", 3), ("push", 7), ("push", 3), ("push", 1),
           ("pop",), ("pop",), ("pop",)]
    p = PilaMinimo()
    estados, nombres, minimos = [], [], []
    for op in ops:
        r = aplicar(p, op)
        nodos, nd = [], p.cabeza
        while nd is not None:
            nodos.append((nd.valor, nd.minimo))
            nd = nd.siguiente
        estados.append(nodos[::-1])                       # de abajo hacia arriba
        nombres.append(f"push {op[1]}" if op[0] == "push" else f"pop → {r}")
        minimos.append(p.minimo() if not p.vacia() else None)

    fig, ax = plt.subplots(figsize=(13, 4.8))
    ax.axis("off")
    ancho_col, alto = 1.5, 0.62
    nuevo = {i for i, op in enumerate(ops) if op[0] == "push"}
    for j, (nodos, nombre, mn) in enumerate(zip(estados, nombres, minimos)):
        x0 = j * 1.75
        for i, (v, m) in enumerate(nodos):
            y0 = i * alto
            es_tope = i == len(nodos) - 1
            color = "#dff0e6" if (es_tope and j in nuevo) else ("#dcebf1" if es_tope else "white")
            ax.add_patch(Rectangle((x0, y0), ancho_col, alto, facecolor=color, edgecolor=AZUL if es_tope else GRIS, lw=1.5 if es_tope else 1))
            ax.plot([x0 + ancho_col * 0.5] * 2, [y0, y0 + alto], color=GRIS, lw=0.6)
            ax.text(x0 + ancho_col * 0.25, y0 + alto / 2, f"{v}", ha="center", va="center", fontsize=11, color="black")
            ax.text(x0 + ancho_col * 0.75, y0 + alto / 2, f"{m}", ha="center", va="center", fontsize=11, color=NARANJA,
                    fontweight="bold")
        ax.text(x0 + ancho_col / 2, -0.35, nombre, ha="center", va="top", fontsize=10, fontweight="bold")
        ax.text(x0 + ancho_col / 2, -0.85, f"minimo() = {mn}", ha="center", va="top", fontsize=9.5, color=NARANJA)
    ax.text(-0.15, 3.4, "valor | mínimo\nhasta aquí", ha="right", va="center", fontsize=9, color=GRIS)
    ax.set_xlim(-1.8, 8 * 1.75)
    ax.set_ylim(-1.5, 5 * alto + 0.5)
    ax.set_title("Cada nodo guarda (valor | mínimo de todo lo que hay de él hacia abajo).\n"
                 "El invariante habla de prefijos: al hacer pop, los nodos que quedan no cambian y siguen siendo válidos")
    guardar(fig, "ej03_fig1_estados.png")


# ---------------------------------------------------------------------------
# Figura 2: costos. Peor caso O(1) frente a ingenua y frente al arreglo dinámico
# ---------------------------------------------------------------------------
def figura_costos():
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12.5, 4.8))

    tamanos = [2 ** k for k in range(0, 15)]
    ing, nuestra = [], []
    for n in tamanos:
        pi, pm = PilaIngenua(), PilaMinimo()
        for v in range(n):
            pi.push(v)
            pm.push(v)
        pi.minimo()
        pm.minimo()
        ing.append(pi.costo_ultima)
        nuestra.append(pm.costo_ultima)
    a1.loglog(tamanos, ing, "o-", color=ROJO, lw=2, label="minimo() = min(S): 2n − 1")
    a1.loglog(tamanos, nuestra, "s-", color=VERDE, lw=2, label="minimo() de la pila de pares: 2")
    a1.set_xlabel("tamaño de la pila n")
    a1.set_ylabel("operaciones primitivas de una llamada a minimo()")
    a1.set_title("minimo(): constante frente a lineal")
    a1.legend(frameon=False, loc="center left")

    n = 4096
    arr = costos_push_arreglo(n, base=7)      # mismo trabajo base que el push de la lista (7)
    p = PilaMinimo()
    lista = []
    for v in range(n):
        p.push(v)
        lista.append(p.costo_ultima)
    a2.plot(range(n), arr, color=NARANJA, lw=1.6, label="pila de pares sobre arreglo dinámico: 7 + copias al crecer")
    a2.plot(range(n), lista, color=VERDE, lw=2.4, label="lista enlazada: 7 siempre (peor caso)")
    a2.axhline(sum(arr) / n, color=NARANJA, ls="--", lw=1, label=f"promedio del arreglo ≈ {sum(arr) / n:.1f}")
    a2.set_yscale("log")
    a2.set_xlabel("número de push (de 4096 consecutivos)")
    a2.set_ylabel("operaciones primitivas de ese push")
    a2.set_title("Peor caso frente a amortizado: mismo trabajo base, pero el arreglo tiene picos")
    a2.legend(frameon=False, loc="upper right", fontsize=8.5)
    guardar(fig, "ej03_fig2_costos.png")


# ---------------------------------------------------------------------------
# Figura 3: qué ven las pruebas
# ---------------------------------------------------------------------------
def figura_deteccion():
    rng = random.Random(10)
    ks = [1, 2, 3, 5, 10, 30, 100, 1000, 10 ** 6, None]
    etiquetas = ["1", "2", "3", "5", "10", "30", "100", "10³", "10⁶", "reales\ndistintos"]
    estricto = lambda: PilaMinimoAux(estricto=True)
    t_b, t_d = [], []
    for k in ks:
        secs = [generar_secuencia(rng, 40, k) for _ in range(3000)]
        t_b.append(100 * sum(primer_desacuerdo(estricto, s) is not None for s in secs) / len(secs))
        t_d.append(100 * sum(primer_desacuerdo(PilaMinimoSinRestaurar, s) is not None for s in secs) / len(secs))
    fig, ax = plt.subplots(figsize=(10, 4.9))
    xs = range(len(ks))
    ax.plot(xs, t_b, "o-", color=ROJO, lw=2.2, label="auxiliar con  <  en vez de  <=  (falla con repetidos)")
    ax.plot(xs, t_d, "s-", color=AZUL, lw=2.2, label="una variable que nunca se restaura (falla al sacar el mínimo)")
    ax.set_xticks(list(xs))
    ax.set_xticklabels(etiquetas)
    ax.set_xlabel("cantidad de valores distintos que usa el generador de pruebas")
    ax.set_ylabel("% de secuencias de 40 operaciones en que el error se manifiesta")
    ax.set_title("Cada error tiene su punto ciego: el de  <  desaparece cuando los valores son todos distintos,\n"
                 "el de no restaurar desaparece cuando son todos iguales (y con baterías de solo push)")
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.2), fontsize=9)
    ax.set_ylim(-3, 105)
    print("tasas (k, auxiliar <, no restaura):", [(k, round(b, 1), round(d, 1)) for k, b, d in zip(ks, t_b, t_d)])
    guardar(fig, "ej03_fig3_deteccion.png")


if __name__ == "__main__":
    figura_estados()
    figura_costos()
    figura_deteccion()
