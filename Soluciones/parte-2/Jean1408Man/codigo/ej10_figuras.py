"""Ejercicio 10: genera figuras/ej10_red.svg, ej10_conteo.svg y ej10_costos.svg.

Uso:  python3 ej10_figuras.py
"""
import math
import random

from ej10_maquinas import (cabe_conteo, goloso, hopcroft_karp, horizonte, medir, recortar,
                           red)
from figuras_svg import (AZUL, GRIS, NARANJA, ROJO, TINTA, VERDE, Lienzo, potencias,
                         svg_crudo, texto_svg)

D_EJ = [1, 1, 1, 2, 3, 2, 2]
W_EJ = [70, 60, 50, 40, 30, 20, 10]
M_EJ = 2


def circulo(x, y, s, borde, relleno="white", r=17, tam=12):
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{relleno}" stroke="{borde}" '
            f'stroke-width="1.8"/>' + texto_svg(x, y + 4, s, tam, TINTA))


def figura_red():
    d, D = recortar(D_EJ, M_EJ)
    S = sorted(goloso(D_EJ, W_EJ, M_EJ, cabe_conteo))
    m = M_EJ
    _, par = hopcroft_karp(red(S, d, m), m * D)
    W, H = 800, 470
    xs, xi, xd, xt = 50, 250, 520, 730
    y0, paso_i = 95, 70
    paso_d = 44
    p = [texto_svg(20, 26, f"Red para S = {{1, 2, 4, 5, 6}} con m = 2: tarea → turno (máquina, instante) "
                           f"con instante ≤ plazo", 14, TINTA, "start", "bold")]
    yi = {i: y0 + k * paso_i for k, i in enumerate(S)}
    ys_d = {v: 70 + v * paso_d for v in range(m * D)}
    ys, yt = (y0 + yi[S[-1]]) / 2, (ys_d[0] + ys_d[m * D - 1]) / 2
    for k, i in enumerate(S):
        for v in red(S, d, m)[k]:
            en = par[k] == v
            p.append(f'<line x1="{xi + 17}" y1="{yi[i]}" x2="{xd - 17}" y2="{ys_d[v]}" '
                     f'stroke="{NARANJA if en else "#d1d5db"}" stroke-width="{3 if en else 1.2}"/>')
    for i in S:
        p.append(f'<line x1="{xs + 17}" y1="{ys}" x2="{xi - 17}" y2="{yi[i]}" stroke="{NARANJA}" '
                 f'stroke-width="2.4"/>')
    usados = set(par)
    for v in range(m * D):
        p.append(f'<line x1="{xd + 17}" y1="{ys_d[v]}" x2="{xt - 17}" y2="{yt}" '
                 f'stroke="{NARANJA if v in usados else "#d1d5db"}" '
                 f'stroke-width="{2.4 if v in usados else 1.2}"/>')
    p.append(circulo(xs, ys, "s", TINTA, "#f3f4f6"))
    p.append(circulo(xt, yt, "z", TINTA, "#f3f4f6"))
    for i in S:
        p.append(circulo(xi, yi[i], str(i + 1), AZUL, "#eff6ff"))
        p.append(texto_svg(xi - 24, yi[i] - 16, f"d = {D_EJ[i]}", 11, GRIS, "end"))
    for v in range(m * D):
        j, t = v % m + 1, v // m + 1
        p.append(circulo(xd, ys_d[v], f"{j},{t}", VERDE, "#f0fdf4", r=19, tam=11))
    p.append(texto_svg(xi, 62, "tareas", 12, AZUL, "middle", "bold"))
    p.append(texto_svg(xd + 70, 74, "turnos (j, t)", 12, VERDE, "middle", "bold"))
    p.append(texto_svg(20, H - 18, "Todas las capacidades valen 1. En naranja, un flujo máximo de valor 5 = |S| "
                                   "(Hopcroft-Karp): cada tarea recibe un turno a tiempo.", 12, TINTA, "start"))
    svg_crudo("ej10_red.svg", W, H, p)


def figura_conteo():
    """N_t(S + 7) contra m t: la tarea 7 se rechaza porque N_2 = 5 > 4."""
    d, D = recortar(D_EJ, M_EJ)
    S = [0, 1, 3, 4, 5]
    W, H = 780, 340
    x0, y0, ancho, alto = 90, 290, 130, 26
    p = [texto_svg(20, 26, "Conteos al probar la tarea 7 (plazo 2) sobre S = {1, 2, 4, 5, 6}, con m = 2",
                   14, TINTA, "start", "bold")]
    for t in range(1, D + 1):
        x = x0 + (t - 1) * ancho
        N = sum(1 for i in S if d[i] <= t)
        N7 = N + (1 if d[6] <= t else 0)
        p.append(f'<rect x="{x + 15}" y="{y0 - N * alto}" width="45" height="{N * alto}" fill="{AZUL}" '
                 f'opacity="0.85"/>')
        col = ROJO if N7 > M_EJ * t else VERDE
        p.append(f'<rect x="{x + 62}" y="{y0 - N7 * alto}" width="45" height="{N7 * alto}" fill="{col}" '
                 f'opacity="0.85"/>')
        p.append(texto_svg(x + 37, y0 - N * alto - 6, str(N), 12))
        p.append(texto_svg(x + 84, y0 - N7 * alto - 6, str(N7), 12, col, "middle", "bold"))
        p.append(f'<line x1="{x + 8}" y1="{y0 - M_EJ * t * alto}" x2="{x + 114}" '
                 f'y2="{y0 - M_EJ * t * alto}" stroke="{TINTA}" stroke-width="2" stroke-dasharray="6 4"/>')
        p.append(texto_svg(x + 61, y0 + 20, f"t = {t}", 12, TINTA))
    p.append(f'<line x1="{x0}" y1="{y0}" x2="{x0 + D * ancho}" y2="{y0}" stroke="{TINTA}"/>')
    tx = x0 + D * ancho + 25
    p.append(f'<rect x="{tx}" y="70" width="14" height="14" fill="{AZUL}"/>')
    p.append(texto_svg(tx + 22, 82, "N_t(S)", 12, TINTA, "start"))
    p.append(f'<rect x="{tx}" y="96" width="14" height="14" fill="{VERDE}"/>')
    p.append(texto_svg(tx + 22, 108, "N_t(S + 7) ≤ m t", 12, TINTA, "start"))
    p.append(f'<rect x="{tx}" y="122" width="14" height="14" fill="{ROJO}"/>')
    p.append(texto_svg(tx + 22, 134, "N_t(S + 7) &gt; m t", 12, TINTA, "start"))
    p.append(f'<line x1="{tx}" y1="155" x2="{tx + 14}" y2="155" stroke="{TINTA}" stroke-width="2" '
             f'stroke-dasharray="6 4"/>')
    p.append(texto_svg(tx + 22, 159, "m t = 2 t turnos", 12, TINTA, "start"))
    p.append(texto_svg(tx, 200, "En t = 2 hay 5 tareas", 12, ROJO, "start", "bold"))
    p.append(texto_svg(tx, 218, "con plazo ≤ 2 y solo", 12, ROJO, "start", "bold"))
    p.append(texto_svg(tx, 236, "4 turnos: se rechaza.", 12, ROJO, "start", "bold"))
    svg_crudo("ej10_conteo.svg", W, H, p)


def figura_costos():
    filas = medir(random.Random(3))
    L = Lienzo(760, 400, (20, 500), (1e2, 1e8), True, True, margen=(80, 30, 30, 55))
    L.ejes([(n, str(n)) for n in (25, 50, 100, 200, 400)], potencias(2, 8, 2),
           "n (tareas), con m = 4", "operaciones del goloso (total)")
    c = [(f[0], f[2]) for f in filas]
    h = [(f[0], f[4]) for f in filas if f[4] == f[4]]
    L.linea(c, AZUL)
    L.linea(h, ROJO)
    for x, y in c:
        L.punto(x, y, AZUL)
    for x, y in h:
        L.punto(x, y, ROJO)
    L.texto(110, 2.2e2, "conteo: pasos, crece como n²", AZUL, dy=0)
    L.texto(28, 3e6, "Hopcroft-Karp: aristas examinadas, ≈ n^3,3", ROJO)
    L.guardar("ej10_costos.svg")


if __name__ == "__main__":
    figura_red()
    figura_conteo()
    figura_costos()
    print("escritas ej10_red.svg, ej10_conteo.svg y ej10_costos.svg")
