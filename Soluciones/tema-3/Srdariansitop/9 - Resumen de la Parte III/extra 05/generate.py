"""Ejercicio 5 (tema 3, clase 9): las cuentas numéricas detrás de cada veredicto.

- Exponentes: 1,1^k = 2^(0,1375 k), 1,3^n = 2^(0,3785 n), 1,99^n = 2^(0,9928 n).
- 2^sqrt(N) es 2^o(N): sqrt(N)/N -> 0, y el N a partir del cual sqrt(N) <= eps N.
- Suma de subconjuntos con T <= n^5: la tabla O(nT) hace a lo sumo n^6 pasos.
- Vertex cover: 1,5 y 1,4 contra 1,3606 (Dinur y Safra) y sqrt(2) (Khot, Minzer y Safra).
"""
import builtins
import math
import os
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

_SALIDA = []


def print(*a, **k):
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


def guardar_salida():
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")


OUT = os.path.dirname(os.path.abspath(__file__))
# Paleta: rojo = razones imposibles si P != NP, naranja = zona abierta, azul = alcanzado, negro = hipotéticos.
ROJO, NARANJA, AZUL = "#d64545", "#e08a1e", "#2f6fdd"


def suma_tabla(a, T):
    """La tabla O(nT) de suma de subconjuntos (versión de decisión): cuenta pasos."""
    alcanza = [True] + [False] * T
    pasos = 0
    for x in a:
        for s in range(T, x - 1, -1):
            pasos += 1
            if alcanza[s - x]:
                alcanza[s] = True
    return alcanza[T], pasos


if __name__ == "__main__":
    for base, nombre in [(1.1, "1,1^k"), (1.3, "1,3^n"), (1.99, "1,99^n"), (1.3803, "alfa^N (cap. 20, teo. 7)")]:
        print("%s = 2^(%.4f ·)" % (nombre, math.log2(base)))
    for eps in [0.1, 0.01]:
        N0 = math.ceil(1 / eps ** 2)
        print("sqrt(N) <= %.2f N para N >= %d" % (eps, N0))
    rng = random.Random(5)
    for n in [5, 8, 10]:
        a = [rng.randint(1, n ** 4) for _ in range(n)]
        T = n ** 5
        r, pasos = suma_tabla(a, T)
        print("suma de subconjuntos n = %d, T = n^5 = %d: tabla con %d pasos <= n T = %d = n^6" % (n, T, pasos, n * T))
    print("vertex cover: sqrt(2) = %.5f; 1,4 < sqrt(2): %s; 1,5 > sqrt(2): %s; 1,4 > 1,3606: %s" % (
        math.sqrt(2), 1.4 < math.sqrt(2), 1.5 > math.sqrt(2), 1.4 > 1.3606))

    fig, ax = plt.subplots(figsize=(9, 2.6))
    ax.axvspan(1.0, math.sqrt(2), color=ROJO, alpha=0.25)
    ax.axvspan(math.sqrt(2), 2.0, color=NARANJA, alpha=0.25)
    ax.axvline(1.3606, color=ROJO, ls=":", lw=1)
    ax.axvline(math.sqrt(2), color=ROJO, lw=1.5)
    ax.axvline(2.0, color=AZUL, lw=2)
    ax.text(1.17, 0.78, "NP-duro\n(< √2: Khot, Minzer y Safra)", ha="center", fontsize=8.5)
    ax.text(1.36, 0.25, "1,3606\n(Dinur y Safra)", ha="right", fontsize=8, color=ROJO)
    ax.text(1.70, 0.78, "abierto", ha="center", fontsize=9)
    ax.text(2.0, 0.25, " 2: emparejamiento\n (cap. 21)", ha="left", fontsize=8, color=AZUL)
    for x, nombre in [(1.4, "(j) 1,4"), (1.5, "(i) 1,5")]:
        ax.plot([x], [0.5], "kv", ms=9)
        ax.text(x, 0.58, nombre, ha="center", fontsize=9)
    ax.set_xlim(0.98, 2.35)
    ax.set_ylim(0, 1)
    ax.set_yticks([])
    ax.set_xlabel("razón de aproximación de vertex cover")
    ax.set_title("Dónde caen las razones hipotéticas (i) y (j), si P ≠ NP", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_vertex_cover_razones.png"), dpi=130)
    plt.close(fig)
    guardar_salida()
