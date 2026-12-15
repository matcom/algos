"""Ejercicio 5: genera figuras/ej05_mapa.svg, las diez hipótesis sobre las tres hipótesis anidadas.

Uso:  python3 ej05_figuras.py
"""
from figuras_svg import AZUL, GRIS, NARANJA, ROJO, TINTA, VERDE, svg_crudo, texto_svg


def caja(x, y, w, h, relleno, borde, rx=18):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{relleno}" '
            f'stroke="{borde}" stroke-width="2"/>')


def etiqueta(x, y, letra, texto, color):
    return (f'<circle cx="{x}" cy="{y}" r="11" fill="{color}"/>'
            + texto_svg(x, y + 4, letra, 12, "white", "middle", "bold")
            + texto_svg(x + 18, y + 4, texto, 12, TINTA, "start"))


def figura():
    p = [texto_svg(20, 26, "Qué refutaría cada resultado hipotético", 14, TINTA, "start", "bold")]
    p.append(caja(20, 44, 700, 340, "#fef3c7", "#d97706"))
    p.append(texto_svg(40, 68, "SETH falsa", 14, "#b45309", "start", "bold"))
    p.append(caja(40, 80, 660, 216, "#fde0d0", ROJO))
    p.append(texto_svg(60, 104, "ETH falsa  (y con ella, SETH falsa)", 14, ROJO, "start", "bold"))
    p.append(caja(60, 116, 620, 112, "#fecaca", "#991b1b"))
    p.append(texto_svg(80, 140, "P = NP  (refuta P ≠ NP; y entonces ETH y SETH, que la implican)", 14, "#7f1d1d", "start", "bold"))
    for i, (l, t) in enumerate((("e", "FPTAS del makespan, m libre"), ("f", "1,9-aproximación de k-center"),
                                ("h", "razón n para el TSP general"), ("j", "1,4-aproximación de vertex cover"))):
        p.append(etiqueta(90 + (i % 2) * 300, 175 + (i // 2) * 40, l, t, "#991b1b"))
    p.append(etiqueta(90, 264, "b", "independiente en 2^√N  (ETH falsa, pero no P = NP)", ROJO))
    p.append(etiqueta(60, 340, "d", "k-SAT en 1,99^n para todo k  (solo SETH)", "#b45309"))
    p.append(caja(20, 404, 700, 110, "#dcfce7", VERDE))
    p.append(texto_svg(40, 428, "Ninguna de las tres", 14, "#166534", "start", "bold"))
    for i, (l, t) in enumerate((("a", "vertex cover en 1,1^k (n + m)"), ("c", "3-SAT en 1,3^n"),
                                ("g", "suma de subconjuntos con T ≤ n^5"), ("i", "1,5-aproximación de vertex cover"))):
        p.append(etiqueta(70 + (i % 2) * 340, 458 + (i // 2) * 34, l, t, VERDE))
    svg_crudo("ej05_mapa.svg", 740, 530, p)


if __name__ == "__main__":
    figura()
    print("escrita ej05_mapa.svg")
