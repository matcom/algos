"""Ejercicio 3: genera figuras/ej03_familia.svg y ej03_razon.svg.
Necesita figuras/ej03_datos.json (lo escribe ej03_independiente.py).

Uso:  python3 ej03_figuras.py
"""
import json
import os

from figuras_svg import (AZUL, CARPETA, GRIS, NARANJA, ROJO, TINTA, VERDE, Lienzo, svg_crudo,
                         texto_svg)


def figura_familia():
    n = 8
    partes = [texto_svg(20, 24, "Cuatro aristas disjuntas (n = 8): el algoritmo devuelve el vacío",
                        14, TINTA, "start", "bold")]
    for panel, (ox, titulo) in enumerate(((20, "El algoritmo: C = V, así que S = vacío"),
                                          (410, "El óptimo: un extremo por arista, alfa = 4"))):
        partes.append(texto_svg(ox + 170, 60, titulo, 13, TINTA, "middle", "bold"))
        for i in range(n // 2):
            x = ox + 40 + i * 90
            y1, y2 = 110, 190
            partes.append(f'<line x1="{x}" y1="{y1}" x2="{x}" y2="{y2}" stroke="{TINTA}" stroke-width="2.5"/>')
            for k, y in enumerate((y1, y2)):
                if panel == 0:
                    relleno, borde, color_t = ROJO, TINTA, "white"
                else:
                    elegido = (k == 0)
                    relleno = NARANJA if elegido else "white"
                    borde, color_t = TINTA, ("white" if elegido else TINTA)
                partes.append(f'<circle cx="{x}" cy="{y}" r="18" fill="{relleno}" stroke="{borde}" '
                              f'stroke-width="1.8"/>')
                partes.append(texto_svg(x, y + 5, str(2 * i + k), 13, color_t, "middle", "bold"))
    partes.append(texto_svg(20, 250, "Rojo: vértices del cubrimiento C que devuelve el emparejamiento maximal "
                                    "(los 8). Naranja: un independiente máximo.", 12, TINTA, "start"))
    svg_crudo("ej03_familia.svg", 780, 270, partes)


def figura_razon():
    datos = json.load(open(os.path.join(CARPETA, "ej03_datos.json")))
    L = Lienzo(720, 400, (0, 0.55), (0, 1.05), False, False, margen=(70, 20, 25, 55))
    L.ejes([(x / 10, f"{x / 10:.1f}".replace(".", ",")) for x in range(0, 6)],
           [(y / 4, f"{y / 4:.2f}".replace(".", ",")) for y in range(0, 5)],
           "τ / n  (cubrimiento mínimo sobre vértices)", "|S| / α  en el peor caso")
    curva = [(x / 200, (1 - 2 * x / 200) / (1 - x / 200)) for x in range(0, 101)]
    L.linea(curva, AZUL, 2.5)
    L.texto(0.02, 0.18, "cota demostrada: (n − 2τ)/(n − τ)", AZUL, 13, "start", 8, 0)
    L.linea([(1 / 3, 0), (1 / 3, 0.5), (0, 0.5)], GRIS, 1.5, "5 4")
    L.punto(1 / 3, 0.5, ROJO, 6)
    L.texto(1 / 3, 0.5, "τ = n/3: razón 1/2", ROJO, 13, "start", 12, -10)
    marcas = {}
    for d in datos:
        marcas.setdefault(d["n"], []).append(d)
    colores = {2: GRIS, 3: GRIS, 4: GRIS, 5: VERDE, 6: NARANJA}
    for d in datos:
        if d["n"] >= 5 and 2 * d["tau"] <= d["n"]:
            L.punto(d["tau"] / d["n"], d["peor"], colores[d["n"]], 5)
    L.texto(0.31, 0.93, "● n = 5", VERDE, 12, "start")
    L.texto(0.31, 0.86, "● n = 6", NARANJA, 12, "start")
    L.partes.append(texto_svg(200, 18, "Peor caso medido sobre todos los grafos (puntos) contra la cota",
                              13, TINTA, "start", "bold"))
    L.guardar("ej03_razon.svg")


if __name__ == "__main__":
    figura_familia()
    figura_razon()
    print("escritas ej03_familia.svg y ej03_razon.svg")
