"""Ejercicio 7: genera figuras/ej07_tamanos.svg y ej07_fptas.svg.
Necesita figuras/ej07_datos.json (lo escribe ej07_unario.py).

Uso:  python3 ej07_figuras.py
"""
import json
import os

from figuras_svg import AZUL, CARPETA, GRIS, NARANJA, ROJO, TINTA, Lienzo, potencias, texto_svg


def figura_tamanos():
    d = json.load(open(os.path.join(CARPETA, "ej07_datos.json")))
    L = Lienzo(720, 400, (2.5, 10.5), (1e2, 1e32), False, True, margen=(80, 20, 40, 55))
    L.ejes([(x, str(x)) for x in range(3, 11)], potencias(2, 32, 5),
           "n (variables) o q (grupos)", "símbolos de la salida en unario")
    sat = [(n, u) for n, _, _, _, u in d["sat"]]
    part = [(q, s) for q, _, s in d["part"] if q >= 3]
    L.linea(sat, ROJO, 2.5)
    for x, y in sat:
        L.punto(x, y, ROJO, 4.5)
    L.linea(part, AZUL, 2.5)
    for x, y in part:
        L.punto(x, y, AZUL, 4.5)
    L.texto(3.1, 1e24, "3-SAT → suma de subconjuntos", ROJO, 13, "start")
    L.texto(5.0, 3e3, "3-PARTICIÓN → makespan", AZUL, 13, "start")
    L.partes.append(texto_svg(80, 16, "Tamaño en unario de la salida de cada reducción", 13, TINTA, "start", "bold"))
    L.guardar("ej07_tamanos.svg")


def figura_fptas():
    d = json.load(open(os.path.join(CARPETA, "ej07_datos.json")))
    b = d["barrido"]
    L = Lienzo(720, 400, (5, 5000), (1e3, 3e6), True, True, margen=(80, 20, 40, 55))
    L.ejes(potencias(1, 3), potencias(3, 6), "vmax (el mayor valor, en unario)",
           "celdas de la tabla")
    L.linea([(v, e) for v, e, _ in b], AZUL, 2.5)
    L.linea([(v, f) for v, _, f in b], NARANJA, 2.5)
    for v, e, f in b:
        L.punto(v, e, AZUL, 4.5)
        L.punto(v, f, NARANJA, 4.5)
    L.linea([(300, 1e3), (300, 3e6)], GRIS, 1.5, "5 4")
    L.texto(300, 2e3, "vmax = n/ε = 300", GRIS, 12, "start", 8, 0)
    L.texto(12, 3.5e5, "FPTAS (1/ε = 10)", NARANJA, 13, "start")
    L.texto(100, 1.5e4, "tabla exacta", AZUL, 13, "start", 0, 40)
    L.partes.append(texto_svg(80, 16, "Mochila, n = 30: la tabla exacta contra la del FPTAS", 13, TINTA, "start", "bold"))
    L.guardar("ej07_fptas.svg")


if __name__ == "__main__":
    figura_tamanos()
    figura_fptas()
    print("escritas ej07_tamanos.svg y ej07_fptas.svg")
