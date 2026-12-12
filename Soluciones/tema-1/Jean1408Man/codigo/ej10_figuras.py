"""Ejercicio 10: genera figuras/ej10_rejilla.svg y ej10_trabajo.svg.

Uso:  python3 ej10_figuras.py
"""
import functools
import math
import random

from ej10_par_cercano import Cuenta, rejilla
from figuras_svg import (AZUL, GRIS, NARANJA, ROJO, TINTA, VERDE, Lienzo, potencias,
                         svg_crudo, texto_svg)


def figura_rejilla():
    puntos = [0.6, 2.9, 4.2, 7.5, 9.6]       # delta actual = 1.3 (2.9 y 4.2)
    delta = 1.3
    nuevo = 6.6
    W, x0, esc, y = 780, 40, 62, 120
    X = lambda v: x0 + v * esc
    p = [texto_svg(x0, 28, f"Celdas de lado δ = {str(delta).replace('.', ',')} (la distancia mínima hasta ahora); "
                           "cada celda tiene a lo sumo un punto", 14, TINTA, "start", "bold")]
    c_nuevo = math.floor(nuevo / delta)
    for k in range(0, 9):
        a, b = X(k * delta), X((k + 1) * delta)
        mirar = k in (c_nuevo - 1, c_nuevo, c_nuevo + 1)
        p.append(f'<rect x="{a}" y="{y - 30}" width="{b - a}" height="60" '
                 f'fill="{"#fff7ed" if mirar else "white"}" stroke="#9ca3af"/>')
        p.append(texto_svg((a + b) / 2, y + 50, f"celda {k}", 11, NARANJA if mirar else GRIS))
    for v in puntos:
        p.append(f'<circle cx="{X(v)}" cy="{y}" r="7" fill="{AZUL}"/>')
        p.append(texto_svg(X(v), y - 40, str(v).replace(".", ","), 12, AZUL))
    p.append(f'<circle cx="{X(nuevo)}" cy="{y}" r="8" fill="{ROJO}"/>')
    p.append(texto_svg(X(nuevo), y - 40, f"nuevo {str(nuevo).replace('.', ',')}", 12, ROJO,
                       "middle", "bold"))
    p.append(texto_svg(x0, y + 90, f"El punto nuevo cae en la celda ⌊{str(nuevo).replace('.', ',')} / "
                                   f"{str(delta).replace('.', ',')}⌋ = {c_nuevo}. Un punto a distancia "
                                   "menor que δ solo puede estar en las celdas", 13, TINTA, "start"))
    p.append(texto_svg(x0, y + 112, f"{c_nuevo - 1}, {c_nuevo} y {c_nuevo + 1} (en naranja): "
                                    "tres accesos a la tabla hash. Aquí encuentra 7,5 a distancia "
                                    "0,9 &lt; δ y hay que reconstruir.", 13, TINTA, "start"))
    svg_crudo("ej10_rejilla.svg", W, y + 130, p)


def comparaciones_ordenar(X):
    cuenta = [0]

    def cmp(a, b):
        cuenta[0] += 1
        return (a > b) - (a < b)

    sorted(X, key=functools.cmp_to_key(cmp))
    return cuenta[0] + len(X) - 1          # más las n - 1 restas de vecinos


def figura_trabajo():
    rng = random.Random(3)
    ns = [10, 30, 100, 300, 1000, 3000, 10 ** 4, 3 * 10 ** 4, 10 ** 5]
    orden, rej = [], []
    for n in ns:
        rep = max(3, 30000 // n)
        so = sr = 0
        for _ in range(rep):
            X = rng.sample(range(10 ** 12), n)
            so += comparaciones_ordenar(X)
            c = Cuenta()
            rejilla(X, rng, c)
            sr += c.consultas + c.reinserciones + n
        orden.append((n, so / rep / n))
        rej.append((n, sr / rep / n))
    L = Lienzo(760, 360, (10, 1e5), (0, 20), True, False)
    L.ejes(potencias(1, 5), [(v, str(v)) for v in range(0, 21, 4)], "número de puntos n",
           "operaciones por punto")
    L.linea(orden, NARANJA, 3)
    L.linea(rej, AZUL, 3)
    for x, y in orden:
        L.punto(x, y, NARANJA)
    for x, y in rej:
        L.punto(x, y, AZUL)
    L.texto(600, 15.5, "ordenar y mirar vecinos: ≈ log₂ n", NARANJA, 13, peso="bold")
    L.texto(600, 8.2, "rejilla con parte entera y hash: constante", AZUL, 13, peso="bold")
    L.guardar("ej10_trabajo.svg")


if __name__ == "__main__":
    figura_rejilla()
    figura_trabajo()
    print("escritas ej10_rejilla.svg y ej10_trabajo.svg")
