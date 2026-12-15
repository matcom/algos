"""Ejercicio 8 (Parte II): genera figuras/ej08_conteos.svg, ej08_cocientes.svg y
ej08_heuristicas.svg. Usa solo los conteos, que no dependen de la máquina.

Uso:  python3 ej08_figuras.py
"""
import math
import random

from ej08_flujos import FAMILIAS, dinic, embudo, fifo, red_de
from figuras_svg import AZUL, NARANJA, ROJO, TINTA, VERDE, GRIS, Lienzo, potencias

COLOR = {"escaleras": AZUL, "embudo": NARANJA, "capas": VERDE}


def trabajo_fifo(q):
    return (q["saturantes"] + q["no saturantes"] + q["reetiquetados"] + q["aristas"]
            + q["barrido gap"])


def datos():
    out = {}
    for fam, tamanos in FAMILIAS.items():
        filas = []
        for p, hacer in tamanos:
            n, A = hacer(r=random.Random(1000 + p))
            _, d = dinic(red_de(n, A), 0, n - 1)
            _, q = fifo(red_de(n, A), 0, n - 1)
            filas.append((n, len(A), d["aristas BFS"] + d["aristas DFS"], trabajo_fifo(q)))
        out[fam] = filas
    return out


def leyenda(L, x, y, items):
    for i, (color, guion, s) in enumerate(items):
        yy = y + 20 * i
        g = f' stroke-dasharray="{guion}"' if guion else ""
        L.partes.append(f'<line x1="{x}" y1="{yy}" x2="{x + 30}" y2="{yy}" stroke="{color}" '
                        f'stroke-width="2.5"{g}/>')
        L.partes.append(f'<text x="{x + 38}" y="{yy + 4}" font-size="12" fill="{TINTA}">{s}</text>')


def figura_conteos(D):
    L = Lienzo(780, 440, (40, 10000), (1e3, 1e7), True, True, margen=(70, 20, 40, 55))
    L.ejes(potencias(2, 4) + [(40, "40"), (400, "400"), (4000, "4000")], potencias(3, 7),
           "V (vértices)", "operaciones contadas")
    L.texto(40, 1e7, "Trabajo contado: Dinic (línea llena) y FIFO con heurísticas (punteada)",
            TINTA, 14, dy=-16, peso="bold")
    for fam, filas in D.items():
        c = COLOR[fam]
        L.linea([(V, a) for V, E, a, f in filas], c)
        L.linea([(V, f) for V, E, a, f in filas], c, guiones="6,4")
        for V, E, a, f in filas:
            L.punto(V, a, c, 3.5)
            L.punto(V, f, c, 3.5)
    leyenda(L, 90, 70, [(AZUL, None, "escaleras bipartitas"), (NARANJA, None, "embudo"),
                        (VERDE, None, "capas al azar")])
    L.guardar("ej08_conteos.svg")


def figura_cocientes(D):
    L = Lienzo(780, 440, (40, 10000), (1e-7, 10), True, True, margen=(70, 20, 40, 55))
    L.ejes(potencias(2, 4) + [(40, "40"), (400, "400"), (4000, "4000")], potencias(-7, 1),
           "V (vértices)", "medido / cota")
    L.texto(40, 10, "Lo medido dividido entre la cota que se aplica", TINTA, 14, dy=-16,
            peso="bold")
    for fam, filas in D.items():
        c = COLOR[fam]
        if fam == "escaleras":
            L.linea([(V, a / (E * math.sqrt(V))) for V, E, a, f in filas], c)
        L.linea([(V, a / (V * V * E)) for V, E, a, f in filas], c, ancho=1.5, guiones="2,3")
        L.linea([(V, f / V ** 3) for V, E, a, f in filas], c, guiones="6,4")
    leyenda(L, 430, 108, [(GRIS, None, "Dinic / (E √V), solo escaleras"),
                         (GRIS, "2,3", "Dinic / (V² E)"),
                         (GRIS, "6,4", "FIFO / V³")])
    leyenda(L, 90, 300, [(AZUL, None, "escaleras"), (NARANJA, None, "embudo"),
                         (VERDE, None, "capas")])
    L.texto(4162, 2.8, "≈ 2,8: constante", AZUL, 12, ancla="end", dy=-10)
    L.guardar("ej08_cocientes.svg")


def figura_heuristicas():
    filas = []
    for n0 in (100, 200, 400, 800, 1600):
        n, A = embudo(n0, random.Random(1000 + n0))
        filas.append((n, trabajo_fifo(fifo(red_de(n, A), 0, n - 1, False, None)[1]),
                      trabajo_fifo(fifo(red_de(n, A), 0, n - 1, True, 1)[1]),
                      trabajo_fifo(fifo(red_de(n, A), 0, n - 1, True, 0)[1])))
    L = Lienzo(780, 420, (80, 2000), (1e3, 1e8), True, True, margen=(70, 20, 40, 55))
    L.ejes([(100, "100"), (200, "200"), (400, "400"), (800, "800"), (1600, "1600")],
           potencias(3, 8), "V (vértices)", "trabajo de FIFO")
    L.texto(80, 1e8, "FIFO en el embudo: el trabajo con y sin heurísticas", TINTA, 14,
            dy=-16, peso="bold")
    for i, (c, s) in enumerate(((ROJO, "sin heurísticas: ≈ 13,6 V²"),
                                (NARANJA, "relabel global en cada pasada"),
                                (AZUL, "relabel global cada V reetiquetados, y gap"))):
        L.linea([(f[0], f[1 + [0, 2, 1][i]]) for f in filas], c)
        for f in filas:
            L.punto(f[0], f[1 + [0, 2, 1][i]], c, 3.5)
        ult = filas[-1] if i < 2 else filas[2]
        L.texto(ult[0], ult[1 + [0, 2, 1][i]], s, c, 12, ancla="end" if i < 2 else "middle",
                dy=-10 if i < 2 else 26)
    L.guardar("ej08_heuristicas.svg")


if __name__ == "__main__":
    D = datos()
    figura_conteos(D)
    figura_cocientes(D)
    figura_heuristicas()
    print("escritas ej08_conteos.svg, ej08_cocientes.svg y ej08_heuristicas.svg")
