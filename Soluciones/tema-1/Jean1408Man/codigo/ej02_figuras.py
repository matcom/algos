"""Ejercicio 2: genera figuras/ej02_arbol.svg, ej02_traza.svg y ej02_peor_caso.svg.

Uso:  python3 ej02_figuras.py
"""
import math

from ej02_busqueda_binaria import (Comparador, busqueda_binaria, busqueda_ternaria,
                                   peor_caso)
from figuras_svg import AZUL, GRIS, NARANJA, TINTA, VERDE, Lienzo, ruta_figura

SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")


def arbol_de_decision(n):
    """Corre la búsqueda con un valor de cada hueco y pega los caminos."""
    A = list(range(2, 2 * n + 1, 2))
    raiz = {}
    for g in range(n + 1):
        camino = []

        def comparar(x, y):
            camino.append((A.index(y), x < y))
            return (x > y) - (x < y)

        assert busqueda_binaria(A, 2 * g + 1, comparar) == ("hueco", g)
        nodo = raiz
        for i, menor in camino:
            assert nodo.setdefault("i", i) == i
            nodo = nodo.setdefault(menor, {})
        nodo["hoja"] = g
    return raiz


def figura_arbol(n=7):
    raiz = arbol_de_decision(n)
    W, H, niveles = 820, 330, math.ceil(math.log2(n + 1))
    partes = []
    hojas = []

    def ubicar(nodo, prof):
        if "hoja" in nodo:
            hojas.append(nodo)
            nodo["x"] = 50 + (len(hojas) - 1) * (W - 100) / n
        else:
            ubicar(nodo[True], prof + 1)
            ubicar(nodo[False], prof + 1)
            nodo["x"] = (nodo[True]["x"] + nodo[False]["x"]) / 2
        nodo["y"] = 40 + prof * (H - 90) / niveles

    def dibujar(nodo):
        x, y = nodo["x"], nodo["y"]
        if "hoja" in nodo:
            partes.append(f'<rect x="{x - 20}" y="{y - 14}" width="40" height="28" rx="6" '
                          f'fill="#fff7ed" stroke="{NARANJA}" stroke-width="1.5"/>')
            partes.append(f'<text x="{x}" y="{y + 5}" font-size="14" text-anchor="middle" '
                          f'fill="{TINTA}">h{str(nodo["hoja"]).translate(SUB)}</text>')
            return
        for rama, etiqueta in [(True, "&lt;"), (False, "&gt;")]:
            h = nodo[rama]
            partes.append(f'<line x1="{x}" y1="{y + 16}" x2="{h["x"]}" y2="{h["y"] - 16}" '
                          f'stroke="{GRIS}" stroke-width="1.5"/>')
            mx, my = (x + h["x"]) / 2, (y + h["y"]) / 2
            partes.append(f'<text x="{mx + (-10 if rama else 10)}" y="{my}" font-size="13" '
                          f'text-anchor="middle" fill="{GRIS}">{etiqueta}</text>')
            dibujar(h)
        partes.append(f'<rect x="{x - 42}" y="{y - 16}" width="84" height="32" rx="16" '
                      f'fill="#eff6ff" stroke="{AZUL}" stroke-width="1.5"/>')
        partes.append(f'<text x="{x}" y="{y + 5}" font-size="14" text-anchor="middle" '
                      f'fill="{TINTA}">x : a{str(nodo["i"] + 1).translate(SUB)}</text>')

    ubicar(raiz, 0)
    dibujar(raiz)
    for k in range(niveles + 1):
        y = 40 + k * (H - 90) / niveles
        partes.append(f'<text x="8" y="{y + 5}" font-size="12" fill="{GRIS}">{k}</text>')
    with open(ruta_figura("ej02_arbol.svg"), "w") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
                f'viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">\n'
                f'<rect width="100%" height="100%" fill="white"/>\n' + "\n".join(partes)
                + "\n</svg>\n")


def figura_traza():
    A, x = [2, 5, 8, 12, 16, 23, 38, 56, 72, 91], 20
    filas, lo, hi = [], 0, len(A)
    while True:
        filas.append((lo, hi, (lo + hi) // 2 if lo < hi else None))
        if lo >= hi:
            break
        m = (lo + hi) // 2
        if x == A[m]:
            break
        lo, hi = (lo, m) if x < A[m] else (m + 1, hi)
    W, celda, x0, y0, alto = 820, 58, 190, 50, 60
    H = y0 + alto * len(filas) + 30
    p = []
    for i, a in enumerate(A):
        p.append(f'<text x="{x0 + i * celda + celda / 2}" y="{y0 - 22}" font-size="11" '
                 f'text-anchor="middle" fill="{GRIS}">{i}</text>')
    for k, (lo, hi, m) in enumerate(filas):
        y = y0 + k * alto
        etiqueta = f"vuelta {k + 1}" if m is not None else "final"
        p.append(f'<text x="20" y="{y + 26}" font-size="13" fill="{TINTA}">{etiqueta}</text>')
        p.append(f'<text x="95" y="{y + 26}" font-size="13" fill="{TINTA}">Φ = {hi - lo}</text>')
        for i, a in enumerate(A):
            X = x0 + i * celda
            if i < lo:
                relleno, borde = "#f3f4f6", "#d1d5db"          # descartado: < x
            elif i >= hi:
                relleno, borde = "#f3f4f6", "#d1d5db"          # descartado: > x
            else:
                relleno, borde = "#eff6ff", AZUL
            if i == m:
                relleno, borde = "#fff7ed", NARANJA
            p.append(f'<rect x="{X + 3}" y="{y + 4}" width="{celda - 6}" height="36" rx="5" '
                     f'fill="{relleno}" stroke="{borde}" stroke-width="1.5"/>')
            p.append(f'<text x="{X + celda / 2}" y="{y + 27}" font-size="14" '
                     f'text-anchor="middle" fill="{TINTA if lo <= i < hi else GRIS}">{a}</text>')
        if m is None:   # hueco final
            X = x0 + lo * celda
            p.append(f'<line x1="{X}" y1="{y}" x2="{X}" y2="{y + 44}" stroke="{VERDE}" '
                     f'stroke-width="4"/>')
            p.append(f'<text x="{X}" y="{y + 58}" font-size="12" text-anchor="middle" '
                     f'fill="{VERDE}">hueco 5: entre 16 y 23</text>')
    with open(ruta_figura("ej02_traza.svg"), "w") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H + 10}" '
                f'viewBox="0 0 {W} {H + 10}" font-family="Helvetica, Arial, sans-serif">\n'
                f'<rect width="100%" height="100%" fill="white"/>\n' + "\n".join(p)
                + "\n</svg>\n")


def figura_peor_caso():
    N = 130
    L = Lienzo(760, 380, (1, N), (0, 10), False, False)
    L.ejes([(v, str(v)) for v in [1, 16, 32, 48, 64, 80, 96, 112, 128]],
           [(v, str(v)) for v in range(0, 11, 2)], "n (tamaño del arreglo)",
           "comparaciones en el peor caso")

    def escalera(f):
        pts = []
        for n in range(1, N + 1):
            v = f(n)
            pts += [(n, v), (min(n + 1, N), v)]
        return pts

    L.linea(escalera(lambda n: peor_caso(busqueda_ternaria, n)), NARANJA, 2)
    L.linea(escalera(lambda n: peor_caso(busqueda_binaria, n)), AZUL, 3)
    L.linea([(n / 4, math.log2(n / 4 + 1)) for n in range(4, 4 * N + 1)], GRIS, 1.5, "5 4")
    L.texto(70, 9.2, "ternaria (dos comparaciones por vuelta)", NARANJA, 13, peso="bold")
    L.texto(70, 5.0, "binaria = ⌈log₂(n+1)⌉ (cota mínima)", AZUL, 13, peso="bold")
    L.texto(100, 6.2, "log₂(n+1)", GRIS, 12)
    L.guardar("ej02_peor_caso.svg")


if __name__ == "__main__":
    figura_arbol()
    figura_traza()
    figura_peor_caso()
    print("escritas ej02_arbol.svg, ej02_traza.svg y ej02_peor_caso.svg")
