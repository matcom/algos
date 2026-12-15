"""Ejercicio 4: genera figuras/ej04_estrella.svg y ej04_razon.svg.
Necesita figuras/ej04_datos.json (lo escribe ej04_dominante.py).

Uso:  python3 ej04_figuras.py
"""
import json
import math
import os

from figuras_svg import (AZUL, CARPETA, GRIS, NARANJA, ROJO, TINTA, VERDE, Lienzo, svg_crudo,
                         texto_svg)


def estrella_panel(partes, cx, cy, hojas, centros, titulo, pie, color_centro=ROJO):
    partes.append(texto_svg(cx, 52, titulo, 13, TINTA, "middle", "bold"))
    posiciones = {0: (cx, cy)}
    for i in range(1, hojas + 1):
        ang = 2 * math.pi * (i - 1) / hojas - math.pi / 2
        posiciones[i] = (cx + 85 * math.cos(ang), cy + 85 * math.sin(ang))
    for i in range(1, hojas + 1):
        x, y = posiciones[i]
        partes.append(f'<line x1="{cx}" y1="{cy}" x2="{x:.1f}" y2="{y:.1f}" stroke="{GRIS}" stroke-width="1.8"/>')
    for v, (x, y) in posiciones.items():
        dentro = v in centros
        relleno = color_centro if dentro else "white"
        partes.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{17 if v == 0 else 14}" fill="{relleno}" '
                      f'stroke="{TINTA}" stroke-width="1.8"/>')
        partes.append(texto_svg(round(x, 1), round(y, 1) + 4, "c" if v == 0 else str(v), 11,
                                "white" if dentro else TINTA, "middle", "bold"))
    for k, linea in enumerate(pie):
        partes.append(texto_svg(cx, 282 + 16 * k, linea, 11, TINTA))


def figura_estrella():
    m = 7
    partes = [texto_svg(20, 24, "Estrella con 7 hojas: el dominante mínimo tiene 1 vértice (el centro c)",
                        14, TINTA, "start", "bold")]
    estrella_panel(partes, 140, 155, m, {1}, "k = 1, centro en la hoja 1",
                   ["radio 2: lo permite la garantía 2·OPT = 2", "pero la hoja 1 no domina a las otras"])
    estrella_panel(partes, 420, 155, m, set(range(1, m + 1)), "El más lejano, hasta radio 1",
                   ["toma una hoja tras otra: 7 centros", "(el centro c queda dominado por la hoja 1)"])
    estrella_panel(partes, 700, 155, m, {0}, "El óptimo", ["1 centro: radio 1", "domina todo"],
                   color_centro=VERDE)
    svg_crudo("ej04_estrella.svg", 840, 330, partes)


def figura_razon():
    datos = json.load(open(os.path.join(CARPETA, "ej04_datos.json")))
    L = Lienzo(720, 400, (4, 100), (1, 100), True, True, margen=(70, 25, 30, 55))
    L.ejes([(v, str(v)) for v in (5, 10, 20, 50, 100)],
           [(1, "1"), (2, "2"), (5, "5"), (10, "10"), (20, "20"), (50, "50"), (100, "100")],
           "vértices del grafo (n)", "tamaño de lo que devuelve / óptimo")
    est = [(m + 1, t) for m, t in datos["estrella"]]
    L.linea(est, ROJO, 2.5)
    for x, y in est:
        L.punto(x, y, ROJO, 4.5)
    L.texto(12, 28, "estrellas: razón = n − 1", ROJO, 13, "start", 0, 0)
    L.linea([(n, max(1.0001, r)) for n, r in datos["azar"]], AZUL, 2.0)
    for n, r in datos["azar"]:
        L.punto(n, r, AZUL, 4.5)
    L.texto(14, 3.9, "peor caso en grafos al azar", AZUL, 13, "start", 8, -8)
    L.linea([(4, 1), (100, 1)], GRIS, 1.2, "5 4")
    L.partes.append(texto_svg(40, 18, "Recorrido del más lejano, repetido hasta radio 1, contra el dominante mínimo",
                              13, TINTA, "start", "bold"))
    L.guardar("ej04_razon.svg")


if __name__ == "__main__":
    figura_estrella()
    figura_razon()
    print("escritas ej04_estrella.svg y ej04_razon.svg")
