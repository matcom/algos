"""Ejercicio 8: genera figuras/ej08_nodos.svg y ej08_tiempo.svg (grado medio 3).
Necesita figuras/ej08_datos.json (lo escribe ej08_bb_cover.py).

Uso:  python3 ej08_figuras.py
"""
import json
import os

from figuras_svg import AZUL, CARPETA, GRIS, NARANJA, ROJO, TINTA, Lienzo, potencias, texto_svg


def grafica(nombre, indice, titulo, ylab, yr, yt, etiquetas):
    d = json.load(open(os.path.join(CARPETA, "ej08_datos.json")))
    filas = [r for r in d["resultados"] if r["grado"] == 3]
    L = Lienzo(720, 400, (8, 32), yr, False, True, margen=(80, 20, 40, 55))
    L.ejes([(n, str(n)) for n in (10, 14, 18, 22, 26, 30)], yt, "n (vértices)", ylab)
    for c, color in (("trivial", GRIS), ("emparejamiento", AZUL), ("lp", ROJO)):
        pts = [(r["n"], max(r[c][indice], yr[0] * 1.01)) for r in filas]
        L.linea(pts, color, 2.5)
        for x, y in pts:
            L.punto(x, y, color, 4.5)
    for (x, y, s, color) in etiquetas:
        L.texto(x, y, s, color, 13, "start")
    L.partes.append(texto_svg(80, 16, titulo, 13, TINTA, "start", "bold"))
    L.guardar(nombre)


if __name__ == "__main__":
    grafica("ej08_nodos.svg", 0, "Nodos del árbol, grado medio 3 (promedio de 10 grafos)",
            "nodos", (10, 1e5), potencias(1, 5),
            [(12, 4e3, "cota trivial", GRIS), (12, 90, "emparejamiento", AZUL), (20, 14, "lp", ROJO)])
    grafica("ej08_tiempo.svg", 1, "Segundos, grado medio 3 (promedio de 10 grafos)",
            "segundos", (1e-4, 1), potencias(-4, 0),
            [(12, 1.2e-3, "trivial", GRIS), (12, 4e-4, "emparejamiento", AZUL), (12, 0.05, "lp", ROJO)])
    print("escritas ej08_nodos.svg y ej08_tiempo.svg")
