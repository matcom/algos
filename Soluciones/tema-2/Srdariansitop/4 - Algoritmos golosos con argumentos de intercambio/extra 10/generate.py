"""Ejercicio 10 (tema 2, clase 4): repartir clases en aulas; la profundidad.

* `profundidad`: barrido de eventos (los fines antes que los inicios en el mismo instante,
  porque los intervalos son semiabiertos).
* `repartir`: el goloso por instante de inicio con un montículo de (fin, aula); abre un
  aula nueva solo si ninguna está libre. O(n log n).
* `minimo_aulas`: oráculo por fuerza bruta (backtracking de colores) para n chico.
Comprueba aulas = profundidad = mínimo, que el reparto es válido, mide el tiempo, y
muestra que con otro orden de recorrido el mismo goloso puede usar más aulas.
"""
import builtins
import heapq
import os
import random
import time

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

# Paleta: un color por aula; rojo = instante de máxima profundidad / aula nueva,
# gris = clase todavía sin aula.
AULAS = ["#2f6fdd", "#2e9e5b", "#e08a1e", "#7d4cc2", "#c2417a", "#3aa6b9", "#8c6d31",
         "#5b6770"]
ROJO, GRIS = "#d64545", "#c9d1da"


def profundidad(I):
    """Mayor número de intervalos [s, f) que contienen un mismo instante, y uno de ellos."""
    eventos = sorted([(s, 1) for s, f in I] + [(f, -1) for s, f in I])   # -1 antes que +1
    actual = mejor = 0
    donde = None
    for x, delta in eventos:
        actual += delta
        if actual > mejor:
            mejor, donde = actual, x
    return mejor, donde


def repartir(I, orden=None):
    """Goloso: en orden de inicio, la clase va a un aula libre (la que se libera antes);
    si no hay ninguna libre, se abre un aula nueva. Devuelve el aula de cada clase."""
    if orden is None:
        orden = sorted(range(len(I)), key=lambda i: I[i][0])
    aula = [None] * len(I)
    libres = []                      # montículo de (fin de su última clase, número de aula)
    total = 0
    for i in orden:
        s, f = I[i]
        if libres and libres[0][0] <= s:
            _, a = heapq.heappop(libres)
        else:
            a, total = total, total + 1
        aula[i] = a
        heapq.heappush(libres, (f, a))
    return aula, total


def primer_hueco(I, orden):
    """El mismo goloso, pero recorriendo en un orden cualquiera y con 'primer aula sin
    solape' (sin el montículo, que solo es correcto en orden de inicio)."""
    aulas = []
    asign = [None] * len(I)
    for i in orden:
        s, f = I[i]
        for a, clases in enumerate(aulas):
            if all(f <= I[j][0] or I[j][1] <= s for j in clases):
                clases.append(i)
                asign[i] = a
                break
        else:
            aulas.append([i])
            asign[i] = len(aulas) - 1
    return asign, len(aulas)


def valido(I, aula):
    n = len(I)
    return all(aula[i] != aula[j] or I[i][1] <= I[j][0] or I[j][1] <= I[i][0]
               for i in range(n) for j in range(i + 1, n))


def minimo_aulas(I):
    """Backtracking: el menor k tal que las clases se pueden colorear con k aulas."""
    n = len(I)
    if n == 0:
        return 0
    orden = sorted(range(n), key=lambda i: I[i][0])
    choca = [[not (I[i][1] <= I[j][0] or I[j][1] <= I[i][0]) for j in range(n)]
             for i in range(n)]
    for k in range(1, n + 1):
        col = [None] * n

        def bt(p):
            if p == n:
                return True
            i = orden[p]
            for c in range(k):
                if all(not (col[j] == c and choca[i][j]) for j in range(n)):
                    col[i] = c
                    if bt(p + 1):
                        return True
                    col[i] = None
            return False

        if bt(0):
            return k
    return n


def al_azar(n, rng, largo=10, horizonte=40):
    I = []
    for _ in range(n):
        s = rng.randint(0, horizonte)
        I.append((s, s + rng.randint(1, largo)))
    return I


def experimento(N=3000, semilla=0):
    rng = random.Random(semilla)
    for _ in range(N):
        I = al_azar(rng.randint(0, 9), rng)
        aula, k = repartir(I)
        assert valido(I, aula)
        D = profundidad(I)[0]
        assert k == D == minimo_aulas(I)
    return N


def contraejemplo_orden(semilla=3):
    """Busca una instancia chica donde recorrer por fin (con primer aula libre) usa más
    aulas que la profundidad."""
    rng = random.Random(semilla)
    for _ in range(20000):
        I = al_azar(rng.randint(3, 6), rng, largo=6, horizonte=12)
        orden = sorted(range(len(I)), key=lambda i: (I[i][1], I[i][0]))
        _, k = primer_hueco(I, orden)
        if k > profundidad(I)[0]:
            return I
    return None


def tiempos():
    rng = random.Random(1)
    filas = []
    for n in (10**3, 10**4, 10**5, 3 * 10**5, 10**6):
        I = al_azar(n, rng, largo=1000, horizonte=10 * n)
        t0 = time.perf_counter()
        _, k = repartir(I)
        dt = time.perf_counter() - t0
        filas.append((n, dt, k, profundidad(I)[0]))
    return filas


# Instancia del dibujo
I_EJ = [(0, 3), (1, 5), (2, 4), (4, 7), (5, 9), (6, 8), (3, 6), (8, 11), (9, 12), (7, 10),
        (10, 13), (1, 2)]


def dibujar(ax, I, aula, titulo, hasta=None, marca=None):
    ax.clear()
    orden = sorted(range(len(I)), key=lambda i: I[i][0])
    for fila, i in enumerate(orden):
        y = len(I) - 1 - fila
        s, f = I[i]
        hecho = hasta is None or fila < hasta
        c = AULAS[aula[i] % len(AULAS)] if hecho and aula[i] is not None else GRIS
        ax.barh(y, f - s, left=s, color=c, height=.7)
        if hecho and aula[i] is not None:
            ax.text((s + f) / 2, y, f"aula {aula[i]+1}", color="white", ha="center",
                    va="center", fontsize=8)
        ax.text(s - .15, y, f"[{s},{f})", ha="right", va="center", fontsize=7)
    if marca is not None:
        ax.axvline(marca, color=ROJO, lw=1.5, ls="--")
    ax.set_yticks([])
    ax.set_xlim(-2, max(f for _, f in I) + .5)
    ax.grid(axis="x", alpha=.25)
    ax.set_title(titulo, fontsize=10)


def fig1():
    aula, k = repartir(I_EJ)
    D, x = profundidad(I_EJ)
    fig, ax = plt.subplots(figsize=(9, 5))
    dibujar(ax, I_EJ, aula, f"Profundidad {D} (en el instante {x}, línea roja) y el goloso "
                            f"usa {k} aulas", marca=x + .02)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_instancia_y_reparto.png"), dpi=130)
    plt.close(fig)


def fig2():
    aula, k = repartir(I_EJ)
    orden = sorted(range(len(I_EJ)), key=lambda i: I_EJ[i][0])
    abiertas = []
    m = 0
    for i in orden:
        m = max(m, aula[i] + 1)
        abiertas.append(m)
    fig, ax = plt.subplots(figsize=(9, 5))

    def cuadro(q):
        q = min(q, len(orden))
        if q == 0:
            tit = "Clases ordenadas por inicio, sin aula"
        else:
            i = orden[q - 1]
            nueva = q == 1 or abiertas[q - 1] > abiertas[q - 2]
            tit = (f"[{I_EJ[i][0]},{I_EJ[i][1]}) → aula {aula[i]+1}"
                   + (" (nueva: todas ocupadas en ese instante)" if nueva else " (estaba libre)")
                   + f";  aulas abiertas: {abiertas[q-1]}")
        dibujar(ax, I_EJ, aula, tit, hasta=q,
                marca=I_EJ[orden[q - 1]][0] if q else None)
        fig.tight_layout()

    anim = FuncAnimation(fig, cuadro, frames=list(range(len(orden) + 1)) + [len(orden)] * 2,
                         interval=1000)
    anim.save(os.path.join(OUT, "fig2_goloso_paso_a_paso.gif"), writer=PillowWriter(fps=1))
    plt.close(fig)


def fig3():
    fig, ax = plt.subplots(figsize=(9, 3.4))
    ax.set_xlim(0, 10)
    ax.set_ylim(-.6, 4)
    ax.set_yticks([])
    sj = 5
    datos = [(1, 7), (3, 6), (4.2, 9)]
    for y, (s, f) in enumerate(datos):
        ax.barh(3 - y, f - s, left=s, color=AULAS[y], height=.6)
        ax.text(s + .1, 3 - y, f"aula {y+1}: " + r"$s \leq s_j < f$",
                va="center", fontsize=8, color="white")
    ax.barh(0, 3, left=sj, color=ROJO, height=.6)
    ax.text(sj + .1, 0, r"clase $j$ $\to$ aula nueva $d = 4$", va="center", fontsize=8, color="white")
    ax.axvline(sj, color="#333", ls="--")
    ax.text(sj, 3.7, r"$s_j$", ha="center")
    ax.set_title("La última clase de cada aula ocupada contiene $s_j$, y la clase $j$ también:\n"
                 "$d$ intervalos contienen $s_j$, así que $d \\leq$ profundidad", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_demostracion.png"), dpi=130)
    plt.close(fig)


def fig4(I):
    orden_fin = sorted(range(len(I)), key=lambda i: (I[i][1], I[i][0]))
    a1, k1 = primer_hueco(I, orden_fin)
    a2, k2 = repartir(I)
    fig, axs = plt.subplots(1, 2, figsize=(12, 3.6))
    dibujar(axs[0], I, a1, f"Recorriendo por fin: {k1} aulas")
    dibujar(axs[1], I, a2, f"Recorriendo por inicio: {k2} aulas = profundidad")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig4_el_orden_importa.png"), dpi=130)
    plt.close(fig)
    return k1, k2


def fig5(filas):
    fig, ax = plt.subplots(figsize=(7, 4.2))
    ns = [f[0] for f in filas]
    ts = [f[1] for f in filas]
    ax.loglog(ns, ts, "o-", color=AULAS[0], label="medido")
    import math
    c = ts[-1] / (ns[-1] * math.log2(ns[-1]))
    ax.loglog(ns, [c * n * math.log2(n) for n in ns], "--", color=ROJO, label="c · n log₂ n")
    ax.set_xlabel("n (clases)")
    ax.set_ylabel("segundos")
    ax.set_title("Tiempo de `repartir` (incluye el ordenamiento)", fontsize=10)
    ax.legend()
    ax.grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig5_tiempo.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    aula, k = repartir(I_EJ)
    D, x = profundidad(I_EJ)
    print("instancia:", I_EJ)
    print("profundidad:", D, " en el instante", x, " clases que lo contienen:",
          [I_EJ[i] for i in range(len(I_EJ)) if I_EJ[i][0] <= x < I_EJ[i][1]])
    print("goloso:", k, "aulas; mínimo por fuerza bruta:", minimo_aulas(I_EJ))
    for a in range(k):
        print(f"  aula {a+1}:", sorted([I_EJ[i] for i in range(len(I_EJ)) if aula[i] == a]))
    print("instancias al azar comprobadas (aulas = profundidad = mínimo, reparto válido):",
          experimento())
    C = contraejemplo_orden()
    k1, k2 = fig4(C)
    print("recorrer por fin con la primera aula libre:", C, " usa", k1, "aulas; profundidad",
          profundidad(C)[0], "; por inicio:", k2)
    filas = tiempos()
    print("       n   segundos  aulas  profundidad")
    for n, dt, kk, DD in filas:
        print(f"  {n:7} {dt:9.3f} {kk:6} {DD:6}")
    fig1(); fig2(); fig3(); fig5(filas)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
