"""Ejercicio 6: genera figuras/ej06_ejecucion.svg.

Uso:  python3 ej06_figuras.py
"""
from figuras_svg import AZUL, GRIS, NARANJA, ROJO, TINTA, VERDE, svg_crudo, texto_svg

POS = {0: (80, 70), 1: (250, 70), 2: (80, 210), 3: (250, 210)}


def panel(partes, ox, titulo, aristas, pie):
    """aristas: lista de (u, v, color, grosor, etiqueta, guiones, desvio)."""
    partes.append(texto_svg(ox + 165, 44, titulo, 13, TINTA, "middle", "bold"))
    for u, v, color, grosor, etiqueta, guiones, desvio in aristas:
        (x1, y1), (x2, y2) = POS[u], POS[v]
        x1, x2 = x1 + ox, x2 + ox
        g = f' stroke-dasharray="{guiones}"' if guiones else ""
        if desvio:
            cx, cy = (x1 + x2) / 2 + desvio[0], (y1 + y2) / 2 + desvio[1]
            partes.append(f'<path d="M{x1},{y1} Q{cx},{cy} {x2},{y2}" fill="none" stroke="{color}" '
                          f'stroke-width="{grosor}"{g}/>')
            mx, my = (x1 + x2) / 4 + cx / 2, (y1 + y2) / 4 + cy / 2
        else:
            partes.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" '
                          f'stroke-width="{grosor}"{g}/>')
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        if etiqueta:
            partes.append(f'<rect x="{mx - 14}" y="{my - 9}" width="28" height="16" fill="white"/>')
            partes.append(texto_svg(mx, my + 4, etiqueta, 12, color, "middle", "bold"))
    for v, (x, y) in POS.items():
        partes.append(f'<circle cx="{x + ox}" cy="{y}" r="17" fill="white" stroke="{TINTA}" stroke-width="2"/>')
        partes.append(texto_svg(x + ox, y + 5, str(v), 14, TINTA, "middle", "bold"))
    for k, linea in enumerate(pie):
        partes.append(texto_svg(ox + 165, 262 + 16 * k, linea, 11, TINTA))


def figura():
    partes = [texto_svg(20, 16, "Cuatro ciudades: cinco distancias valen 1 y d(2,3) = 4", 14, TINTA, "start", "bold")]
    gris = GRIS
    panel(partes, 0, "Instancia: d (negro) y d* (rojo)",
          [(0, 1, TINTA, 1.8, "1", None, None), (0, 2, TINTA, 1.8, "1", None, None),
           (0, 3, TINTA, 1.8, "1", None, (0, 0)), (1, 2, TINTA, 1.8, "", None, None),
           (1, 3, TINTA, 1.8, "1", None, None), (2, 3, ROJO, 3, "4", None, (0, 40))],
          ["d*(2,3) = 2: pasa por la ciudad 0 o la 1", "las dos diagonales también valen 1"])
    panel(partes, 360, "Christofides con d*: una ejecución permitida",
          [(0, 1, AZUL, 3, "", None, None), (0, 2, AZUL, 3, "", None, None), (0, 3, AZUL, 3, "", None, None),
           (0, 2, NARANJA, 2.5, "", "6 4", (-25, 0)), (1, 3, NARANJA, 2.5, "", "6 4", (0, 0))],
          ["árbol (azul): la estrella de 0; emparejamiento (naranja):",
           "(0,2) y (1,3), de costo 2, empatado con (0,3) y (1,2)",
           "circuito 0-1-3-0-2-0 y atajos: recorrido 0, 1, 3, 2"])
    panel(partes, 720, "El recorrido que sale, medido con d",
          [(0, 1, ROJO, 3, "1", None, None), (1, 3, ROJO, 3, "1", None, None),
           (3, 2, ROJO, 3, "4", None, (0, 40)), (2, 0, ROJO, 3, "1", None, None)],
          ["costo 1 + 1 + 4 + 1 = 7 > 3/2 · 4 = 6", "el óptimo 0, 2, 1, 3 cuesta 4 (cuatro aristas de costo 1)"])
    svg_crudo("ej06_ejecucion.svg", 1100, 300, partes)


if __name__ == "__main__":
    figura()
    print("escrita ej06_ejecucion.svg")
