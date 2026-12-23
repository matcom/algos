"""
Figuras del ejercicio 10 (PNG en esta carpeta):  python3 figuras_10.py
Todo sale de ejercicio_10.py con las mismas semillas que experimento_10.py y las pruebas.
"""
import math
import os
import random
from fractions import Fraction

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from ejercicio_10 import (beneficios_noche, carga_optima_asign, celdas_fptas, celdas_pesos,
                          celdas_valores, christofides_edmonds, christofides_pasos, costo, distancias,
                          doble_arbol, dos_opt, duraciones_noche, gira_optima, graham, instancia_locales,
                          k_largas, lpt, lpt_asignacion, operaciones_held_karp, peor_lpt, peso_arbol, prim,
                          cota_inferior)

AQUI = os.path.dirname(os.path.abspath(__file__))
AZUL, ROJO, VERDE, GRIS, NARANJA = "#2b6cb0", "#c53030", "#2f855a", "#a0aec0", "#dd6b20"
CLARO = ["#bee3f8", "#fed7d7", "#c6f6d5", "#feebc8", "#e9d8fd", "#fefcbf", "#b2f5ea", "#fbb6ce"]
plt.rcParams.update({"font.size": 10.5, "axes.titlesize": 11, "figure.dpi": 150,
                     "savefig.bbox": "tight", "savefig.facecolor": "white"})


def guardar(fig, nombre):
    fig.savefig(os.path.join(AQUI, nombre))
    plt.close(fig)


# ------------------------------------------------------------------ figura 1 ---------
def gantt(ax, t, asign, m, titulo):
    cargas = [0] * m
    orden = sorted(range(len(t)), key=lambda j: (asign[j], -t[j]))
    for j in orden:
        i = asign[j]
        ax.barh(i, t[j], left=cargas[i], color=CLARO[j % len(CLARO)], edgecolor="#1a202c", lw=1.1)
        ax.text(cargas[i] + t[j] / 2, i, str(t[j]), ha="center", va="center", fontsize=10)
        cargas[i] += t[j]
    ax.axvline(max(cargas), color=ROJO, ls="--", lw=1.4)
    ax.text(max(cargas) + 0.2, m - 0.45, f"makespan {max(cargas)}", color=ROJO, va="bottom", fontsize=10.5)
    ax.set_yticks(range(m)); ax.set_yticklabels([f"servidor {i + 1}" for i in range(m)])
    ax.invert_yaxis(); ax.set_xlim(0, 18); ax.set_xlabel("tiempo")
    ax.set_title(titulo)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def fig_gantt():
    m = 4
    t = peor_lpt(m)
    _, a_lpt = lpt_asignacion(t, m)
    opt, a_opt = carga_optima_asign(t, m)
    fig, axs = plt.subplots(1, 2, figsize=(13, 3.6), sharex=True)
    gantt(axs[0], t, a_lpt, m, f"LPT: {lpt(t, m)[0]}")
    gantt(axs[1], t, a_opt, m, f"óptimo: {opt}")
    fig.suptitle(f"(a) La entrada de 2m+1 = 9 tareas {sorted(t, reverse=True)} donde LPT paga 15/12 = 5/4 = 4/3 − 1/(3·4)",
                 y=1.04, fontsize=11.5)
    guardar(fig, "fig-10-1-gantt.png")


# ------------------------------------------------------------------ figura 2 ---------
def fig_noche():
    rng = random.Random(10)
    t = duraciones_noche(rng)
    L, a = lpt_asignacion(t, 4)
    cargas = [sum(t[j] for j in range(len(t)) if a[j] == i) for i in range(4)]
    Lg, ag = graham(t, 4)
    cargas_g = [sum(t[j] for j in range(len(t)) if ag[j] == i) for i in range(4)]
    cota = cota_inferior(t, 4)
    fig, axs = plt.subplots(1, 2, figsize=(13, 4), gridspec_kw={"width_ratios": [1, 1.25]})
    ax = axs[0]
    x = range(4)
    ax.bar([i - 0.2 for i in x], cargas_g, width=0.38, color=GRIS, label=f"Graham, en el orden de llegada: {Lg}")
    ax.bar([i + 0.2 for i in x], cargas, width=0.38, color=AZUL, label=f"LPT: {L}")
    ax.axhline(cota, color=ROJO, ls="--", lw=1.5)
    ax.text(3.45, cota + 1, f"cota inferior {cota} = techo(1970/4)", color=ROJO, ha="right", va="bottom")
    ax.set_ylim(470, 512); ax.set_xticks(list(x)); ax.set_xticklabels([f"servidor {i + 1}" for i in x])
    ax.set_ylabel("carga (minutos)")
    ax.set_title("Una noche de 200 trabajos (semilla 10, 1 970 min en total)")
    ax.legend(loc="upper left", fontsize=9.5)
    # derecha: escala de razones
    ax = axs[1]
    marcas = [(1.0022, "peor medido en 1 000 noches\n(contra la cota inferior)", VERDE, 0.45, "left"),
              (1.1875, "PTAS, ε = 1/4\n(k = 12, 4¹² = 1,7·10⁷ asignaciones)", NARANJA, 1.0, "right"),
              (1.25, "garantía de LPT = 5/4\n(alcanzada por la entrada de la fig. 1)", AZUL, 1.55, "center"),
              (1.75, "garantía de Graham = 2 − 1/4", GRIS, 0.45, "center")]
    ax.axhline(0, color="#1a202c", lw=1.4)
    for xv, txt, col, h, ha in marcas:
        ax.plot([xv, xv], [0, h - 0.05], color=col, lw=1.4)
        ax.plot(xv, 0, "o", color=col, ms=8, zorder=3)
        ax.text(xv + (-0.005 if ha == "left" else 0.01 if ha == "right" else 0), h, txt, ha=ha, va="bottom", color=col, fontsize=9.5)
    ax.set_xlim(0.97, 1.95); ax.set_ylim(-0.3, 2.3); ax.set_yticks([])
    ax.set_xlabel("razón  makespan / óptimo")
    ax.set_title("Garantía y realidad: m = 4")
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    guardar(fig, "fig-10-2-noche.png")


# ------------------------------------------------------------------ figura 3 ---------
def fig_ptas():
    qs = list(range(2, 11))
    fig, axs = plt.subplots(1, 2, figsize=(13, 4.3))
    ax = axs[0]
    ys = [k_largas(200, 4, Fraction(1, q)) * math.log10(4) for q in qs]
    ax.plot(qs, ys, "o-", color=AZUL)
    ax.axhline(9.5, color=GRIS, ls="--")
    ax.text(2.0, 10.4, "≈ lo que se hace en una hora (10⁹·⁵)", color="#4a5568")
    ax.set_ylim(0, 25)
    for q, y in zip(qs, ys):
        if q in (2, 4, 5, 10):
            ax.annotate(f"10^{y:.1f}", (q, y), xytext=(q + 0.15, y - 1.7), ha="left", color=AZUL)
    ax.set_xlabel("1/ε  (q = ⌈1/ε⌉)"); ax.set_ylabel("log₁₀ (asignaciones que prueba el PTAS)")
    ax.set_title("m = 4, n = 200: k = 4(q−1) tareas largas, 4^k asignaciones")
    ax.grid(alpha=.3)
    ax = axs[1]
    ys = [k_largas(200, 200, Fraction(1, q)) * math.log10(200) for q in qs]
    ax.plot(qs, ys, "o-", color=ROJO)
    ax.set_ylim(0, 520)
    ax.text(6, 230, "k = min(n, m(q−1)) = 200 desde ε = 1/2:\nel PTAS prueba TODAS las tareas,\n200²⁰⁰ = 10⁴⁶⁰·² asignaciones", ha="center", color=ROJO)
    ax.set_xlabel("1/ε  (q = ⌈1/ε⌉)")
    ax.set_title("m = 200, n = 200")
    ax.grid(alpha=.3)
    fig.suptitle("El PTAS de makespan del cap. 23, §10: m^k asignaciones con k = min(n, m(q−1))", y=1.03, fontsize=11.5)
    guardar(fig, "fig-10-3-ptas.png")


# ------------------------------------------------------------------ figura 4 ---------
def fig_mochila():
    rng = random.Random(11)
    dur = duraciones_noche(rng)
    ben = beneficios_noche(rng, dur)
    etiquetas = ["tabla por pesos\n(exacta)", "tabla por valores\n(exacta)", "FPTAS\nε = 1/2", "FPTAS\nε = 1/10", "FPTAS\nε = 1/100"]
    celdas = [celdas_pesos(200, 480), celdas_valores(ben), celdas_fptas(dur, ben, 480, Fraction(1, 2)),
              celdas_fptas(dur, ben, 480, Fraction(1, 10)), celdas_fptas(dur, ben, 480, Fraction(1, 100))]
    cols = [VERDE, VERDE, AZUL, AZUL, AZUL]
    fig, ax = plt.subplots(figsize=(9.5, 4.3))
    barras = ax.bar(etiquetas, celdas, color=cols)
    for b, c in zip(barras, celdas):
        ax.text(b.get_x() + b.get_width() / 2, c * 1.15, f"{c:,}".replace(",", " "), ha="center", fontsize=10)
    ax.set_yscale("log"); ax.set_ylim(1e4, 1e10)
    ax.set_ylabel("celdas de la tabla")
    ax.set_title("(b) Un servidor, W = 480 min, 200 trabajos: la tabla exacta por pesos cuesta 96 200 celdas "
                 "y gana al FPTAS")
    ax.text(0.99, 0.95, "fuerza bruta: 2²⁰⁰ ≈ 1,6·10⁶⁰ subconjuntos", transform=ax.transAxes, ha="right", va="top", color=ROJO)
    ax.grid(axis="y", alpha=.3)
    guardar(fig, "fig-10-4-mochila.png")


# ------------------------------------------------------------------ figura 5 y 6 -----
def dibujar_gira(ax, P, gira, titulo, color, T=None):
    if T:
        for u, v in T:
            ax.plot([P[u][0], P[v][0]], [P[u][1], P[v][1]], color="#cbd5e0", lw=1.2, zorder=1)
    xs = [P[i][0] for i in gira] + [P[gira[0]][0]]
    ys = [P[i][1] for i in gira] + [P[gira[0]][1]]
    ax.plot(xs, ys, "-", color=color, lw=2, zorder=2)
    ax.scatter([p[0] for p in P], [p[1] for p in P], s=22 if len(P) > 40 else 60, color="white",
               edgecolor="#1a202c", zorder=3)
    ax.scatter([P[gira[0]][0]], [P[gira[0]][1]], s=70 if len(P) > 40 else 110, color=ROJO, zorder=4)
    if len(P) <= 15:
        for i, p in enumerate(P):
            ax.text(p[0] + 14, p[1] + 14, str(i), fontsize=8.5)
    ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
    ax.set_title(titulo, fontsize=10.5)


def fig_doce():
    P, d = instancia_locales(random.Random(21), 12)
    c_opt, g_opt = gira_optima(d)
    T = prim(d)
    gd = doble_arbol(d)
    gc = christofides_pasos(d)[0]
    fig, axs = plt.subplots(1, 3, figsize=(14, 4.0))
    dibujar_gira(axs[0], P, g_opt, f"Held-Karp (exacto): {c_opt:.2f} min", VERDE)
    dibujar_gira(axs[1], P, gd, f"doble árbol: {costo(d, gd):.2f} min  (×{costo(d, gd) / c_opt:.3f})", NARANJA, T)
    dibujar_gira(axs[2], P, gc, f"Christofides: {costo(d, gc):.2f} min  (×{costo(d, gc) / c_opt:.3f})", AZUL, T)
    fig.suptitle(f"(c) 12 locales (semilla 21). Gris: árbol mínimo, w(T) = {peso_arbol(d, T):.2f} ≤ óptimo. "
                 "Punto rojo: el inicio.", y=1.02, fontsize=11.5)
    guardar(fig, "fig-10-5-doce-locales.png")


def fig_ciento_veinte():
    P, d = instancia_locales(random.Random(23), 120)
    T = prim(d)
    gd = doble_arbol(d)
    gc, _, M = christofides_edmonds(d)
    wT, wM = peso_arbol(d, T), sum(d[a][b] for a, b in M)
    cota = max(wT, 2 * wM)
    g2 = dos_opt(d, gc)
    fig, axs = plt.subplots(1, 3, figsize=(15, 5.2))
    dibujar_gira(axs[0], P, gd, f"doble árbol: {costo(d, gd):.1f} min\nrazón certificada ≤ {costo(d, gd) / cota:.3f}  (garantía 2)",
                 NARANJA, T)
    dibujar_gira(axs[1], P, gc, f"Christofides (Edmonds): {costo(d, gc):.1f} min\nrazón certificada ≤ {costo(d, gc) / cota:.3f}  (garantía 3/2)", AZUL)
    dibujar_gira(axs[2], P, g2, f"Christofides + 2-opt: {costo(d, g2):.1f} min\nrazón certificada ≤ {costo(d, g2) / cota:.3f}  (sin garantía propia)", VERDE)
    fig.suptitle(f"(c) 120 locales (semilla 23). Held-Karp es imposible, pero OPT ≥ máx(w(T), 2w(M)) = "
                 f"máx({wT:.1f}, {2 * wM:.1f}) = {cota:.1f} certifica cada recorrido", y=1.03, fontsize=11.5)
    guardar(fig, "fig-10-6-ciento-veinte-locales.png")


# ------------------------------------------------------------------ figura 7 ---------
def fig_escala():
    ns = list(range(4, 131, 2))
    fig, ax = plt.subplots(figsize=(9, 4.6))
    ax.plot(ns, [math.log10(operaciones_held_karp(n)) for n in ns], color=ROJO, lw=2, label="Held-Karp: 2ⁿ n²  (exacto)")
    ax.plot(ns, [3 * math.log10(n) for n in ns], color=AZUL, lw=2, label="Christofides: n³  (con el emparejamiento de Edmonds)")
    ax.plot(ns, [2 * math.log10(n) for n in ns], color=NARANJA, lw=2, label="doble árbol: n²")
    ax.axhline(math.log10(1e9 * 3600), color=GRIS, ls="--")
    ax.text(130, math.log10(1e9 * 3600) + 1.2, "una hora a 10⁹ operaciones/s", ha="right", color="#4a5568")
    for n in (12, 120):
        ax.axvline(n, color=GRIS, lw=1)
    ax.annotate("n = 12\n5,9·10⁵", (12, math.log10(operaciones_held_karp(12))), xytext=(15, 18),
                arrowprops=dict(arrowstyle="->"), color=ROJO)
    ax.annotate("n = 120\n1,9·10⁴⁰", (120, math.log10(operaciones_held_karp(120))), xytext=(94, 21),
                arrowprops=dict(arrowstyle="->"), color=ROJO)
    ax.set_xlabel("número de locales n"); ax.set_ylabel("log₁₀ (operaciones)")
    ax.set_title("(c) De 12 a 120 locales: lo exacto se vuelve imposible, lo polinomial no se entera")
    ax.legend(loc="upper left", fontsize=9.5); ax.grid(alpha=.3)
    guardar(fig, "fig-10-7-escala.png")


if __name__ == "__main__":
    for f in (fig_gantt, fig_noche, fig_ptas, fig_mochila, fig_doce, fig_ciento_veinte, fig_escala):
        f()
        print("ok", f.__name__)
