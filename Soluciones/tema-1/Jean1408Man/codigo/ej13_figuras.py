"""Ejercicio 13: genera figuras/ej13_arboles.svg y ej13_costos.svg.

Uso:  python3 ej13_figuras.py
"""
import math

from ej13_splay import accesos, camino, cota_del_lema, splay
from figuras_svg import (AZUL, GRIS, NARANJA, ROJO, TINTA, VERDE, Lienzo, potencias,
                         svg_crudo, texto_svg)


def dibujar(p, raiz, x0, y0, ancho, titulo, resaltar, n):
    p.append(texto_svg(x0 + ancho / 2, y0 - 18, titulo, 13, TINTA, "middle", "bold"))
    pos = {}

    def recorrer(x, d):
        if x is None:
            return
        recorrer(x.izq, d + 1)
        pos[x] = (x0 + 12 + (x.clave - 1) * (ancho - 24) / max(1, n - 1), y0 + d * 34)
        recorrer(x.der, d + 1)

    recorrer(raiz, 0)
    for x, (a, b) in pos.items():
        for h in (x.izq, x.der):
            if h is not None:
                c, d = pos[h]
                p.append(f'<line x1="{a}" y1="{b}" x2="{c}" y2="{d}" stroke="#9ca3af" '
                         f'stroke-width="1.5"/>')
    for x, (a, b) in pos.items():
        col = NARANJA if x.clave == resaltar else (AZUL if x.clave < resaltar else VERDE)
        p.append(f'<circle cx="{a}" cy="{b}" r="12" fill="white" stroke="{col}" stroke-width="2"/>')
        p.append(texto_svg(a, b + 4, str(x.clave), 11))


def figura_arboles(n=8):
    p = []
    raiz, nodos = camino(n)
    dibujar(p, raiz, 20, 50, 170, "camino inicial", 0, n)
    titulos = []
    xs = [210, 400, 590]
    for k, x0 in zip((1, 2, 3), xs):
        c = splay(nodos[k - 1])
        dibujar(p, nodos[k - 1], x0, 50, 170, f"tras acceder a {k}: {c} rot.", k, n)
    p.append(texto_svg(20, 345, "Naranja: la clave recién accedida, en la raíz. Azul: las "
                                "anteriores, que forman un camino a su izquierda. Verde: las "
                                "que faltan.", 12, TINTA, "start"))
    svg_crudo("ej13_arboles.svg", 780, 360, p)


def figura_costos():
    ns = [10, 30, 100, 300, 1000, 3000, 10 ** 4, 3 * 10 ** 4, 10 ** 5]
    real, cota, lema = [], [], []
    for n in ns:
        c, l = accesos(n, vigilar=(n <= 1000))
        real.append((n, sum(c) / n))
        cota.append((n, cota_del_lema(n) / n))
        if l:
            lema.append((n, (sum(l) + math.lgamma(n + 1) / math.log(2)) / n))
    L = Lienzo(760, 360, (10, 1e5), (0, 70), True, False)
    L.ejes(potencias(1, 5), [(v, str(v)) for v in range(0, 71, 10)], "n",
           "rotaciones por acceso (total / n)")
    for serie, color in ((cota, ROJO), (lema, NARANJA), (real, AZUL)):
        L.linea(serie, color, 3)
        for x, y in serie:
            L.punto(x, y, color)
    L.texto(14, 62, "cota del lema: 3 log₂ n + 1 + (log₂ n!)/n", ROJO, 13, peso="bold")
    L.texto(14, 55, "lema evaluado con los rangos reales", NARANJA, 13, peso="bold")
    L.texto(3000, 9, "costo real: ≈ 4,4 (lineal en total)", AZUL, 13, peso="bold")
    L.guardar("ej13_costos.svg")


if __name__ == "__main__":
    figura_arboles()
    figura_costos()
    print("escritas ej13_arboles.svg y ej13_costos.svg")
