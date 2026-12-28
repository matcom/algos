"""Ejercicio 9: genera figuras/ej09_llamadas.svg.
Necesita figuras/ej09_datos.json (lo escribe ej09_composicion.py).

Uso:  python3 ej09_figuras.py
"""
import json
import os

from figuras_svg import AZUL, CARPETA, GRIS, NARANJA, ROJO, TINTA, Lienzo, potencias, texto_svg


def figura():
    d = json.load(open(os.path.join(CARPETA, "ej09_datos.json")))
    L = Lienzo(720, 420, (2.7, 6.3), (10, 1e11), False, True, margen=(80, 20, 40, 55))
    L.ejes([(n, str(n)) for n in range(3, 7)], potencias(1, 11, 2),
           "n (variables)", "llamadas a rec")
    L.linea([(n, 2 ** n) for n in range(3, 7)], GRIS, 2.5, "6 4")
    for mult, color, nombre in ((2, AZUL, "m = 2n"), (4, ROJO, "m = 4n")):
        fila = [x for x in d if x["m"] == mult * x["n"]]
        L.linea([(x["n"], x["prom"]) for x in fila], color, 2.5)
        L.linea([(x["n"], x["cota"]) for x in fila], color, 1.8, "3 3")
        for x in fila:
            L.punto(x["n"], x["prom"], color, 4.5)
    L.texto(3.0, 14, "2ⁿ (fuerza bruta)", GRIS, 12, "start")
    L.texto(4.6, 40, "medido, m = 2n", AZUL, 12, "start")
    L.texto(3.2, 4e3, "medido, m = 4n", ROJO, 12, "start")
    L.texto(3.0, 1.5e4, "cota 2α^(3m), m = 2n", AZUL, 12, "start")
    L.texto(3.0, 3e8, "cota 2α^(3m), m = 4n", ROJO, 12, "start")
    L.partes.append(texto_svg(80, 16, "Llamadas a rec al decidir 3-SAT por conjunto independiente", 13,
                              TINTA, "start", "bold"))
    L.guardar("ej09_llamadas.svg")


if __name__ == "__main__":
    figura()
    print("escrita ej09_llamadas.svg")
