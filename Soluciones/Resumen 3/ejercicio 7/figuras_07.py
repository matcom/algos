"""
Genera las figuras del ejercicio 7 (PNG, en esta misma carpeta):  python3 figuras_07.py
Todas salen de las funciones de ejercicio_07.py: ningún número está escrito a mano.
"""
import math
import os
import random
import statistics
from fractions import Fraction

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch, Rectangle

from ejercicio_07 import (a_makespan, a_suma, celdas_exacta, celdas_fptas, formula_al_azar,
                          instancia_3part_perturbada, makespan_decide, mochila_dp, meta_suma,
                          suma_subconjuntos_certificado, tam, tam_bin, tam_suma, tam_un,
                          tam_un_3part, tam_un_makespan, valores_redondeados)

AQUI = os.path.dirname(os.path.abspath(__file__))
AZUL, ROJO, VERDE, GRIS, NARANJA = "#2b6cb0", "#c53030", "#2f855a", "#a0aec0", "#dd6b20"
CLARO_AZUL, CLARO_VERDE, CLARO_ROJO, CLARO_GRIS = "#bee3f8", "#c6f6d5", "#fed7d7", "#edf2f7"
plt.rcParams.update({"font.size": 11, "axes.titlesize": 11, "figure.dpi": 150,
                     "savefig.bbox": "tight", "savefig.facecolor": "white"})


# ------------------------------------------------------------------ figura 1 ---------
def fig_tabla_suma():
    a, T = [3, 34, 4, 12, 5, 2], 9
    filas = [[True] + [False] * T]
    for x in a:
        prev = filas[-1]
        filas.append([prev[s] or (s >= x and prev[s - x]) for s in range(T + 1)])
    S = suma_subconjuntos_certificado(a, T)
    # camino de la reconstrucción: (fila, columna) por donde pasa el certificado
    camino, s = [(len(a), T)], T
    for i in range(len(a), 0, -1):
        if not filas[i - 1][s]:
            s -= a[i - 1]
        camino.append((i - 1, s))
    fig, ax = plt.subplots(figsize=(9.2, 4.6))
    for i, fila in enumerate(filas):
        for s in range(T + 1):
            ax.add_patch(Rectangle((s, -i), 1, 1, fc=CLARO_VERDE if fila[s] else "white",
                                   ec=GRIS, lw=1))
            ax.text(s + .5, -i + .5, "1" if fila[s] else "·", ha="center", va="center",
                    color=VERDE if fila[s] else GRIS, fontweight="bold" if fila[s] else None)
    for (i, s) in camino:
        ax.add_patch(Rectangle((s, -i), 1, 1, fc="none", ec=NARANJA, lw=3))
    for s in range(T + 1):
        ax.text(s + .5, 1.25, str(s), ha="center", va="center", color="#4a5568")
    ax.text(T / 2 + .5, 1.85, "suma s", ha="center", color="#4a5568")
    for i in range(len(a) + 1):
        etiqueta = "(vacío)" if i == 0 else f"tras a{i} = {a[i - 1]}"
        ax.text(-.15, -i + .5, etiqueta, ha="right", va="center")
    ax.set_xlim(-2.6, T + 1.2); ax.set_ylim(-len(a) - .3, 2.3)
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(f"La tabla de suma de subconjuntos para a = {a}, T = {T}: "
                 f"{len(a)}·(T+1) = {len(a) * (T + 1)} celdas.\n"
                 f"Naranja: la reconstrucción de atrás hacia adelante; el subconjunto es "
                 f"{{{', '.join(str(a[i]) for i in S)}}}  (suma {sum(a[i] for i in S)})", fontsize=10.5)
    fig.savefig(os.path.join(AQUI, "fig-e7-1-tabla-suma.png"))
    plt.close(fig)


# ------------------------------------------------------------------ figura 2 ---------
def fig_mapa():
    filas = [
        ("SUMA-DE-\nSUBCONJUNTOS", "NP-completo\n(cap. 19, teo. 5)", "sí: tabla\nO(m·T)", "en P", True),
        ("PARTICIÓN", "NP-completo\n(cap. 19, ej. 6)", "sí: tabla\nO(m·S/2)", "en P", True),
        ("MOCHILA", "NP-completa\n(cap. 19, teo. 6)", "sí: tabla\nO(n·W)", "en P", True),
        ("3-PARTICIÓN", "NP-completo, fuerte\n(Garey–Johnson)", "no, salvo P = NP\n(cap. 23, teo. 3)",
         "sigue NP-completo", False),
        ("MAKESPAN con\nm libre", "NP-completo, fuerte\n(cap. 23, teo. 4)", "no, salvo P = NP\n(cap. 23, teo. 3)",
         "sigue NP-completo", False),
        ("TSP con\ndistancias 1 y 2", "NP-completo\n(cap. 19, teo. 4)", "no, salvo P = NP\n(números ≤ 2)",
         "sigue NP-completo", False),
    ]
    cols = ["problema", "en binario", "¿algoritmo\npseudopolinomial?", "con los números\nen unario"]
    xs = [0, 2.3, 4.9, 7.7]
    ancho = [2.2, 2.5, 2.7, 2.4]
    fig, ax = plt.subplots(figsize=(11.4, 6.0))
    for x, w, c in zip(xs, ancho, cols):
        ax.text(x + w / 2, 0.55, c, ha="center", va="center", fontweight="bold")
    for r, (p, b, ps, un, ok) in enumerate(filas):
        y = -r * 1.0 - 0.5
        celdas = [(p, CLARO_GRIS), (b, CLARO_GRIS), (ps, CLARO_VERDE if ok else CLARO_ROJO),
                  (un, CLARO_VERDE if ok else CLARO_ROJO)]
        for x, w, (txt, col) in zip(xs, ancho, celdas):
            ax.add_patch(FancyBboxPatch((x + .04, y - .42), w - .08, .84,
                                        boxstyle="round,pad=0.01,rounding_size=0.06",
                                        fc=col, ec=VERDE if (col == CLARO_VERDE) else (ROJO if col == CLARO_ROJO else GRIS), lw=1.3))
            ax.text(x + w / 2, y, txt, ha="center", va="center", fontsize=9.6,
                    fontweight="bold" if txt in ("en P", "sigue NP-completo") else None,
                    color=VERDE if txt == "en P" else (ROJO if txt == "sigue NP-completo" else "black"))
    ax.annotate("", xy=(10.35, -0.5 - 2.5), xytext=(10.35, -0.5 + .0))
    ax.plot([10.2, 10.2], [-2.9, -0.1], color=VERDE, lw=3)
    ax.text(10.35, -1.5, "los números\nson el único\nobstáculo", rotation=90, va="center", color=VERDE, fontsize=9.5)
    ax.plot([10.2, 10.2], [-5.9, -3.1], color=ROJO, lw=3)
    ax.text(10.35, -4.5, "los números chicos\nno bastan", rotation=90, va="center", color=ROJO, fontsize=9.5)
    ax.set_xlim(-.1, 10.8); ax.set_ylim(-6.2, 1.0); ax.axis("off")
    ax.set_title("Qué pasa con cada problema al escribir los números en unario", fontsize=12)
    fig.savefig(os.path.join(AQUI, "fig-e7-2-mapa.png"))
    plt.close(fig)


# ------------------------------------------------------------------ figura 3 ---------
def _mediana_estados(m, lo, hi, semilla, reps=6):
    rng = random.Random(semilla)
    xs = []
    for _ in range(reps):
        t = [rng.randint(lo, hi) for _ in range(3 * m)]
        xs.append(makespan_decide(t, m, -(-sum(t) // m))[1])
    return statistics.median(xs)


def fig_estados():
    fig, axs = plt.subplots(1, 2, figsize=(12.6, 4.6))
    ax = axs[0]
    ms = list(range(2, 9))
    for (lo, hi), col in (((5, 12), AZUL), ((8, 20), NARANJA)):
        med = [_mediana_estados(m, lo, hi, 5 + m) for m in ms]
        ax.semilogy(ms, med, "o-", color=col, label=f"duraciones entre {lo} y {hi}")
        factor = (med[-1] / med[0]) ** (1 / (ms[-1] - ms[0]))
        ax.text(ms[-1] + .12, med[-1], f"×{factor:.1f}\npor máquina", color=col, va="center", fontsize=9.5)
    ax.set_xlim(1.8, 9.4)
    ax.set_xlabel("m = número de máquinas (3m tareas)")
    ax.set_ylabel("estados de la tabla (máximo en un paso)")
    ax.set_title("m libre: los números no crecen, la tabla sí.\nCada máquina nueva multiplica los estados")
    ax.grid(alpha=.3, which="both"); ax.legend(loc="upper left")
    # derecha: m fijo, polinomial en B
    ax = axs[1]
    rng = random.Random(11)
    for m, col in ((2, VERDE), (3, AZUL), (4, ROJO)):
        Bs, ests = [], []
        for N in (8, 16, 24, 32, 48, 64, 80):
            vals = []
            for _ in range(3):
                t = [rng.randint(1, 10) for _ in range(N)]
                B = -(-sum(t) // m)
                vals.append((B, makespan_decide(t, m, B)[1]))
            Bs.append(statistics.median(v[0] for v in vals))
            ests.append(statistics.median(v[1] for v in vals))
        k = np.polyfit(np.log(Bs[2:]), np.log(ests[2:]), 1)[0]
        ax.loglog(Bs, ests, "o-", color=col, label=f"m = {m}: medido (ajuste local, pendiente ≈ {k:.1f})")
        ax.loglog(Bs, [(b + 1) ** (m - 1) for b in Bs], "--", color=col, alpha=.55, lw=1.2)
    ax.set_xticks([20, 40, 80, 160]); ax.set_xticklabels(["20", "40", "80", "160"])
    ax.minorticks_off()
    ax.set_xlabel("B (cota de carga, en unario)")
    ax.set_ylabel("estados de la tabla (máximo en un paso)")
    ax.set_title("m fijo: polinomial en B. Rayas: la cota (B+1)^(m−1)")
    ax.grid(alpha=.3, which="both"); ax.legend(loc="upper left")
    fig.suptitle("La tabla del makespan: por qué «números chicos» no lo vuelven polinomial si m es parte de la entrada",
                 y=1.03, fontsize=12)
    fig.savefig(os.path.join(AQUI, "fig-e7-3-estados.png"))
    plt.close(fig)


# ------------------------------------------------------------------ figura 4 ---------
def fig_tamanos():
    fig, axs = plt.subplots(1, 2, figsize=(12.6, 4.7))
    ax = axs[0]
    xs, bits, un, celdas, brute = [], [], [], [], []
    for n in range(3, 17):
        k = 2 * n
        f = formula_al_azar(n, k, random.Random(n))
        _, nums, T, _ = a_suma(f, n)
        xs.append(n + k)
        bits.append(math.log10(tam_suma(nums, T, tam_bin)))
        un.append(math.log10(tam_suma(nums, T, tam_un)))
        celdas.append(math.log10(len(nums) * (T + 1)))
        brute.append(math.log10(k * 2 ** n))
    ax.plot(xs, un, "o-", color=ROJO, label="salida escrita en unario (símbolos)")
    ax.plot(xs, celdas, "s-", color=NARANJA, label="celdas de la tabla sobre esa salida: (2n+2k)(T+1)")
    ax.plot(xs, brute, "--", color=GRIS, label="tabla de verdad de la fórmula: k·2ⁿ")
    ax.plot(xs, bits, "^-", color=AZUL, label="salida escrita en binario (bits)")
    ax.set_xlabel("n + k   (n variables, k = 2n cláusulas)")
    ax.set_ylabel("log₁₀ del tamaño")
    ax.set_title("3-SAT → suma de subconjuntos (cap. 19, §8)\nla meta tiene n+k dígitos: en unario ≈ 3,3·10^(n+k−1)")
    ax.grid(alpha=.3); ax.legend(loc="upper left", fontsize=9)
    ax = axs[1]
    rng = random.Random(7)
    pts = []
    for _ in range(300):
        B = rng.choice([20, 24, 30, 36, 40])
        q = rng.choice([2, 3, 4, 5, 6, 8, 10])
        a = instancia_3part_perturbada(q, B, rng)
        t, m, cota = a_makespan(a, B)
        pts.append((tam_un_3part(a, B), tam_un_makespan(t, m, cota), q))
    ent = np.array([p[0] for p in pts]); sal = np.array([p[1] for p in pts]); qs = np.array([p[2] for p in pts])
    sc = ax.scatter(ent, sal, c=qs, cmap="viridis", s=18)
    lim = ent.max() * 1.05
    ax.plot([0, lim], [0, lim], color=GRIS, lw=1.2, label="salida = entrada")
    ax.plot([0, lim], [0, 2 * lim], color=ROJO, lw=1.2, ls="--", label="salida = 2 · entrada (cota)")
    ax.set_xlim(0, lim); ax.set_ylim(0, 1.25 * lim)
    ax.set_xlabel("tamaño en unario de la instancia de 3-PARTICIÓN")
    ax.set_ylabel("tamaño en unario de la instancia de makespan")
    ax.set_title("3-PARTICIÓN → makespan (cap. 23, §8)\nsalida = entrada + q + 1: la reducción copia los números")
    ax.legend(loc="upper left"); ax.grid(alpha=.3)
    cb = fig.colorbar(sc, ax=ax); cb.set_label("q (grupos)")
    fig.savefig(os.path.join(AQUI, "fig-e7-4-tamanos.png"))
    plt.close(fig)


# ------------------------------------------------------------------ figura 5 ---------
def fig_fptas():
    rng = random.Random(31)
    n = 30
    p = [rng.randint(1, 100) for _ in range(n)]
    v = [rng.randint(1, 100) for _ in range(n)]
    W = sum(p) // 2
    vmax = max(v)
    exacta = celdas_exacta(v)
    ks = [2 ** j for j in range(1, 13)] + [n * vmax + 1]
    epss = [Fraction(1, k) for k in ks]
    fptas = [celdas_fptas(p, v, W, e) for e in epss]
    eps_estrella = n / vmax
    fig, ax = plt.subplots(figsize=(9.4, 4.9))
    xs = [float(e) for e in epss]
    ax.loglog(xs[:-1], fptas[:-1], "o-", color=ROJO, label="tabla del FPTAS: n·(Σv′ᵢ + 1)")
    ax.loglog(xs[-1], fptas[-1], "*", color=ROJO, ms=15, label="FPTAS con ε = 1/(n·v_max + 1)  (teorema 5)")
    ax.axhline(exacta, color=VERDE, lw=2, label=f"tabla exacta por valores: n·(Σvᵢ + 1) = {exacta:,}".replace(",", " "))
    ax.axvline(eps_estrella, color=GRIS, ls="--")
    ax.text(eps_estrella * 0.9, 0.025, f"ε* = n/v_max = {eps_estrella:.2f}: a la derecha de la raya\nel FPTAS es más caro que la tabla exacta",
            transform=ax.get_xaxis_transform(), color="#4a5568", va="bottom", ha="left", fontsize=9)
    ax.set_xlim(min(xs) * .6, 0.9)
    ax.invert_xaxis()
    ax.set_xlabel("ε  (más precisión a la derecha)")
    ax.set_ylabel("celdas de la tabla")
    ax.set_title(f"Mochila con n = {n} objetos y valores hasta {vmax}: el FPTAS contra la tabla exacta\n"
                 f"para ε ≤ ε*, el redondeo agranda los valores y la tabla es más grande que la exacta",
                 fontsize=10.5)
    ax.grid(alpha=.3, which="both"); ax.legend(loc="upper left", fontsize=9)
    fig.savefig(os.path.join(AQUI, "fig-e7-5-fptas.png"))
    plt.close(fig)


if __name__ == "__main__":
    for f in (fig_tabla_suma, fig_mapa, fig_estados, fig_tamanos, fig_fptas):
        f()
        print("ok", f.__name__)
