"""Ejercicio 7: genera figuras/ej07_contraejemplos.svg y ej07_razon.svg.

Uso:  python3 ej07_figuras.py
"""
import math

from ej07_goloso_arbol import dp, estrella, goloso, peso
from figuras_svg import (AZUL, GRIS, NARANJA, ROJO, TINTA, VERDE, Lienzo, potencias,
                         svg_crudo, texto_svg)


def vertice(x, y, etiqueta, w, color):
    relleno = {"g": "#ffedd5", "o": "#dcfce7", "": "white"}[color]
    borde = {"g": NARANJA, "o": VERDE, "": GRIS}[color]
    return (f'<circle cx="{x}" cy="{y}" r="17" fill="{relleno}" stroke="{borde}" '
            f'stroke-width="2.2"/>' + texto_svg(x, y + 5, str(w), 14, TINTA, "middle", "bold")
            + (texto_svg(x, y - 24, etiqueta, 12, GRIS) if etiqueta else ""))


def arista(x1, y1, x2, y2):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#9ca3af" stroke-width="2"/>'


def figura_contraejemplos():
    p = [texto_svg(20, 26, "Naranja: lo que toma el goloso. Verde: un conjunto óptimo.", 14, TINTA,
                   "start", "bold")]
    # camino a - b - c con los pesos del Teorema 2
    pc, wc = [-1, 0, 1], [2, 3, 2]
    G, opt = set(goloso(pc, wc)), {0, 2}
    for fila, (titulo, marcados, tipo) in enumerate(
            ((f"goloso: {peso(G, wc)}", G, "g"), (f"óptimo: {dp(pc, wc)[0]}", opt, "o"))):
        y = 95 + fila * 110
        p.append(texto_svg(30, y + 5, titulo, 13, NARANJA if tipo == "g" else VERDE, "start", "bold"))
        xs = [150, 220, 290]
        for i in range(2):
            p.append(arista(xs[i], y, xs[i + 1], y))
        for i, x in enumerate(xs):
            p.append(vertice(x, y, "abc"[i], wc[i], tipo if i in marcados else ""))
    p.append(texto_svg(220, 290, "camino de tres vértices, A = {b}, B = {a, c}", 12, TINTA))
    # estrella con 6 hojas
    k = 6
    ps, ws = estrella(k)
    G = set(goloso(ps, ws))
    for col, (titulo, marcados, tipo) in enumerate(
            ((f"goloso: {peso(G, ws)}", G, "g"), (f"óptimo: {dp(ps, ws)[0]}", set(range(1, k + 1)), "o"))):
        cx, cy = 470 + col * 200, 155
        p.append(texto_svg(cx, 70, titulo, 13, NARANJA if tipo == "g" else VERDE, "middle", "bold"))
        pos = [(cx + 65 * math.cos(2 * math.pi * j / k), cy + 65 * math.sin(2 * math.pi * j / k))
               for j in range(k)]
        for x, y in pos:
            p.append(arista(cx, cy, round(x, 1), round(y, 1)))
        p.append(vertice(cx, cy, "", ws[0], tipo if 0 in marcados else ""))
        for j, (x, y) in enumerate(pos):
            p.append(vertice(round(x, 1), round(y, 1), "", ws[j + 1], tipo if j + 1 in marcados else ""))
    p.append(texto_svg(570, 290, "estrella de 6 hojas: centro 2, hojas 1", 12, TINTA))
    p.append('<line x1="380" y1="50" x2="380" y2="300" stroke="#e5e7eb" stroke-width="1.5"/>')
    svg_crudo("ej07_contraejemplos.svg", 780, 310, p)


def figura_razon():
    ks = [2 ** e for e in range(1, 11)]
    L = Lienzo(780, 380, (2, 1024), (0.0005, 1.5), True, True, margen=(70, 30, 40, 55))
    L.ejes([(k, str(k)) for k in (2, 4, 16, 64, 256, 1024)], potencias(-3, 0),
           "k (hojas de la estrella = grado máximo)", "goloso / óptimo")
    serie = []
    for k in ks:
        p, w = estrella(k)
        serie.append((k, peso(goloso(p, w), w) / dp(p, w)[0]))
    L.linea([(k, 1 / k) for k in ks], GRIS, 2, "6 4")
    L.linea(serie, ROJO, 3)
    for x, y in serie:
        L.punto(x, y, ROJO)
    L.texto(40, 0.08, "estrella con centro 2: razón 2/k", ROJO, 13, peso="bold")
    L.texto(40, 0.0035, "cota 1/Δ: el goloso nunca baja de ahí", GRIS, 13, dy=30, peso="bold")
    L.guardar("ej07_razon.svg")


if __name__ == "__main__":
    figura_contraejemplos()
    figura_razon()
    print("escritas ej07_contraejemplos.svg y ej07_razon.svg")
