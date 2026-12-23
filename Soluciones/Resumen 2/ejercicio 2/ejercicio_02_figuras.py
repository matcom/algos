"""Genera las cuatro figuras de ejercicio-02.md.  Uso: python ejercicio_02_figuras.py

  ejercicio-02-fig-regla-i.png      los 5 árboles de (4, 3, 2) con su costo; la regla (i) contra el óptimo
  ejercicio-02-fig-regla-ii.png     lo que mira la regla (ii) en (4, 2, 5) y los dos árboles
  ejercicio-02-fig-intercambio.png  los dos intentos de intercambio sobre el óptimo de (4, 3, 2)
  ejercicio-02-fig-familia.png      el cociente de la regla (i) crece sin cota; tasas de fallo exhaustivas
"""
from __future__ import annotations

import itertools
from math import floor, log2
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import ejercicio_02 as E
from ejercicio_02 import REGLAS, abb_optimo, arboles, costo, goloso

AQUI = Path(__file__).resolve().parent
OSCURO, ALARMA, CALIDO, VERDE, GRIS = "#1f3a5f", "#c0392b", "#e08e0b", "#2e8b57", "#8a8f98"
CLARO = {OSCURO: "#dbe3ee", ALARMA: "#f5d9d5", VERDE: "#d5ebdf", GRIS: "#e8eaed", CALIDO: "#fbe8c8"}

plt.rcParams.update({
    "font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False,
    "axes.titleweight": "bold", "figure.dpi": 160, "savefig.dpi": 160,
})


# --------------------------------------------------------------------------- #
# Dibujo de un árbol: x = posición en el recorrido en orden, y = -profundidad
# --------------------------------------------------------------------------- #
def posiciones(arbol):
    pos = {}
    contador = [0]

    def rec(a, p):
        if a is None:
            return
        k, izq, der = a
        rec(izq, p + 1)
        pos[k] = (contador[0], -p)
        contador[0] += 1
        rec(der, p + 1)

    rec(arbol, 0)
    return pos


def dibujar_arbol(ax, arbol, f, color, titulo=None, mostrar_f=True, etiquetas=None):
    pos = posiciones(arbol)

    def aristas(a):
        if a is None:
            return
        k, izq, der = a
        for h in (izq, der):
            if h is not None:
                ax.plot([pos[k][0], pos[h[0]][0]], [pos[k][1], pos[h[0]][1]], color=color, lw=1.8, zorder=1)
                aristas(h)

    aristas(arbol)
    for k, (x, y) in pos.items():
        ax.scatter([x], [y], s=620, color=CLARO[color], edgecolor=color, lw=2, zorder=2)
        ax.text(x, y, str(k), ha="center", va="center", fontsize=12, fontweight="bold", color=color, zorder=3)
        if mostrar_f:
            ax.text(x, y - 0.36, f"$f_{{{k}}} = {f[k - 1]}$", ha="center", va="top", fontsize=8.8, color="#444")
    if etiquetas:
        for k, texto in etiquetas.items():
            ax.text(pos[k][0] + 0.32, pos[k][1] + 0.18, texto, fontsize=9, color=ALARMA, fontweight="bold")
    n = len(pos)
    ax.set_xlim(-0.8, n - 0.2)
    ax.set_ylim(-max(-y for _, y in pos.values()) - 0.95, 0.5)
    ax.axis("off")
    if titulo:
        ax.set_title(titulo, fontsize=10, loc="center")


def formula(arbol, f):
    """4·2 + 3·1 + 2·2 = 15, un término por clave en orden."""
    pos = posiciones(arbol)
    terminos = [f"{f[k - 1]}·{-pos[k][1] + 1}" for k in sorted(pos)]
    return " + ".join(terminos) + f" = {costo(arbol, f)}"


# --------------------------------------------------------------------------- #
def figura_regla_i():
    f = (4, 3, 2)
    todos = sorted(arboles(0, 3), key=lambda a: (costo(a, f), E.en_texto(a)))
    greedy = goloso(f, REGLAS["i"])[0]
    optimo = min(todos, key=lambda a: costo(a, f))
    fig, ejes = plt.subplots(1, 5, figsize=(13.6, 3.7))
    for ax, a in zip(ejes, todos):
        color = VERDE if a == optimo else ALARMA if a == greedy else GRIS
        rol = "  (óptimo)" if a == optimo else "  (regla i)" if a == greedy else ""
        dibujar_arbol(ax, a, f, color, titulo=f"costo {costo(a, f)}{rol}")
        ax.text(0.5, -0.02, formula(a, f), transform=ax.transAxes, ha="center", va="top", fontsize=8.6, color="#333")
    fig.suptitle("Los 5 árboles de búsqueda de las claves 1, 2, 3 con $f = (4, 3, 2)$: la clave más buscada "
                 "(la 1) está en la raíz del goloso, y el único óptimo tiene la 2", fontsize=10.6, fontweight="bold", y=1.02)
    fig.tight_layout()
    fig.savefig(AQUI / "ejercicio-02-fig-regla-i.png", bbox_inches="tight")
    plt.close(fig)


def figura_regla_ii():
    f = (4, 2, 5)
    pre = E.prefijos(f)
    fig = plt.figure(figsize=(12.4, 3.9))
    g = fig.add_gridspec(1, 3, width_ratios=[1.25, 1, 1])
    ax = fig.add_subplot(g[0])
    ks = [1, 2, 3]
    vals = [E.valor_regla_ii(pre, 0, 3, k) for k in ks]
    izq = [pre[k - 1] for k in ks]
    der = [pre[3] - pre[k] for k in ks]
    ax.bar([k - 0.2 for k in ks], izq, width=0.38, color="#c9d3e0", label="peso del subárbol izquierdo", zorder=3)
    ax.bar([k + 0.2 for k in ks], der, width=0.38, color="#e3c9a4", label="peso del subárbol derecho", zorder=3)
    for k, v in zip(ks, vals):
        elegido = v == min(vals)
        ax.plot([k - 0.4, k + 0.4], [v, v], color=ALARMA if elegido else OSCURO, lw=2.6, zorder=4)
        ax.text(k, v + 0.35, f"máx = {v}", ha="center", fontsize=9.6, color=ALARMA if elegido else OSCURO,
                fontweight="bold" if elegido else None)
    ax.set_xticks(ks)
    ax.set_xticklabels([f"raíz {k}\n($f_{k}={f[k - 1]}$)" for k in ks])
    ax.set_ylim(0, 9.6)
    ax.set_ylabel("peso de los subárboles")
    ax.grid(axis="y", color="#e3e5e8", lw=0.8, zorder=0)
    ax.legend(loc="upper left", fontsize=8.4, frameon=False)
    ax.set_title("Lo que mira la regla (ii): el máximo\nde los dos pesos (gana el menor)", fontsize=10)
    greedy, g_cost, _ = goloso(f, REGLAS["ii"])
    opt = min(arboles(0, 3), key=lambda a: costo(a, f))
    dibujar_arbol(fig.add_subplot(g[1]), greedy, f, ALARMA, titulo=f"regla (ii): costo {g_cost}")
    dibujar_arbol(fig.add_subplot(g[2]), opt, f, VERDE, titulo=f"óptimo: costo {costo(opt, f)}")
    fig.tight_layout()
    fig.savefig(AQUI / "ejercicio-02-fig-regla-ii.png", bbox_inches="tight")
    plt.close(fig)


def figura_intercambio():
    f = (4, 3, 2)
    T = (2, (1, None, None), (3, None, None))
    swapped = E.intercambiar_etiquetas(T, 2, 1)
    rot = E.rotar_derecha(T)
    fig, ejes = plt.subplots(1, 3, figsize=(12.6, 3.9))
    dibujar_arbol(ejes[0], T, f, VERDE, titulo="Un óptimo $T$: costo 15\nraíz 2, la clave 1 a profundidad 1")
    dibujar_arbol(ejes[1], swapped, f, ALARMA,
                  titulo="Intento 1: cambiar las etiquetas 2 y 1\ncosto 14, pero ¡no es árbol de búsqueda!")
    ejes[1].text(0.5, 0.02, "en orden sale 2, 1, 3", transform=ejes[1].transAxes, ha="center", fontsize=9.4, color=ALARMA)
    dibujar_arbol(ejes[2], rot, f, CALIDO, titulo="Intento 2: rotar (subir la 1 sobre la 2)\ncosto 16: sube en 1",
                  etiquetas={1: "−1", 2: "+1", 3: "+1"})
    ejes[2].text(0.5, 0.02, "Δ = (f₂ + w(C)) − (f₁ + w(A)) = (3 + 2) − (4 + 0) = +1",
                 transform=ejes[2].transAxes, ha="center", fontsize=9, color="#333")
    fig.tight_layout()
    fig.savefig(AQUI / "ejercicio-02-fig-intercambio.png", bbox_inches="tight")
    plt.close(fig)


def figura_familia():
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(12.6, 4.6), gridspec_kw={"width_ratios": [1.25, 1]})
    ns = list(range(4, 129, 4))
    r1, n2, r2 = [], [], []
    for n in ns:
        f = E.frecuencias_decrecientes(n)
        o = abb_optimo(f)[0][0][n]
        r1.append(E.costo_cadena_decreciente(n) / o)
        _, g, sin = goloso(f, REGLAS["ii"])
        if sin:
            n2.append(n)
            r2.append(g / o)
    cota = [(n + 2) / (3 * (floor(log2(n)) + 1)) for n in ns]
    ax.plot(ns, r1, "o-", color=ALARMA, ms=4.5, label="regla (i), medido")
    ax.plot(ns, cota, "--", color=CALIDO, lw=2, label=r"cota demostrada $\dfrac{n+2}{3(\lfloor\log_2 n\rfloor+1)}$")
    ax.plot(n2, r2, "s-", color=VERDE, ms=4.5, lw=1.2, label="regla (ii), medido (solo $n$ sin empates)")
    ax.axhline(1, color=GRIS, lw=1)
    ax.set_xlabel("número de claves $n$,  $f = (n, n-1, \\dots, 1)$")
    ax.set_ylabel("costo del goloso / costo óptimo")
    ax.set_title("Frecuencias todas distintas, decrecientes", fontsize=10.5, loc="left")
    ax.grid(color="#e3e5e8", lw=0.8)
    ax.legend(loc="upper left", fontsize=9, frameon=False)

    ancho = 0.38
    tamanos = list(range(4, 9))
    ti, tii = [], []
    for n in tamanos:
        tot = fi = sin_tot = fii = 0
        for f in itertools.permutations(range(1, n + 1)):
            o = abb_optimo(f)[0][0][n]
            tot += 1
            fi += goloso(f, REGLAS["i"])[1] > o
            _, g, sin = goloso(f, REGLAS["ii"])
            if sin:
                sin_tot += 1
                fii += g > o
        ti.append(100 * fi / tot)
        print(f"n = {n}: instancias {tot}, regla (i) falla {fi}, sin empates (ii) {sin_tot}, regla (ii) falla {fii}")
        tii.append(100 * fii / sin_tot)
    bx.bar([n - ancho / 2 for n in tamanos], ti, ancho, color=ALARMA, label="regla (i)", zorder=3)
    bx.bar([n + ancho / 2 for n in tamanos], tii, ancho, color=VERDE, label="regla (ii), sin empates", zorder=3)
    for n, a, b in zip(tamanos, ti, tii):
        bx.text(n - ancho / 2, a + 1, f"{a:.0f}", ha="center", fontsize=8.6)
        bx.text(n + ancho / 2, b + 1, f"{b:.0f}", ha="center", fontsize=8.6)
    bx.set_xticks(tamanos)
    bx.set_ylim(0, 100)
    bx.set_xlabel("número de claves $n$")
    bx.set_ylabel("% de instancias en que NO es óptima")
    bx.set_title("Todas las permutaciones de $1, \\dots, n$ como frecuencias", fontsize=10.5, loc="left")
    bx.grid(axis="y", color="#e3e5e8", lw=0.8, zorder=0)
    bx.legend(loc="upper left", fontsize=9, frameon=False)
    fig.tight_layout()
    fig.savefig(AQUI / "ejercicio-02-fig-familia.png", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    figura_regla_i()
    figura_regla_ii()
    figura_intercambio()
    figura_familia()
    print("figuras escritas en", AQUI)
