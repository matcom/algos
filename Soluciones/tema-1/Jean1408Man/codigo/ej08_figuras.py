"""Ejercicio 8: genera figuras/ej08_particion.svg y ej08_fallos.svg.

Uso:  python3 ej08_figuras.py
"""
from ej08_tercio import tasas
from figuras_svg import (AZUL, GRIS, NARANJA, ROJO, TINTA, VERDE, barras_horizontales,
                         svg_crudo, texto_svg)

COLORES_TRIO = ["#a855f7", "#0891b2", "#ca8a04", "#db2777"]


def particion(A):
    """Sigue el algoritmo guardando qué posiciones son copias vivas de c1 y c2 y cuáles
    forman cada trío. Devuelve (rol por posición, estados después de cada elemento)."""
    c1 = c2 = None
    p1, p2 = [], []                   # posiciones de las copias vivas
    rol, estados, trios = {}, [], 0
    for t, x in enumerate(A):
        if p1 and x == c1:
            p1.append(t)
        elif p2 and x == c2:
            p2.append(t)
        elif not p1:
            c1, p1 = x, [t]
        elif not p2:
            c2, p2 = x, [t]
        else:
            for q in (t, p1.pop(), p2.pop()):
                rol[q] = ("trío", trios)
            trios += 1
        estados.append((c1, len(p1), c2, len(p2), trios))
    for q in p1:
        rol[q] = ("c1", c1)
    for q in p2:
        rol[q] = ("c2", c2)
    return rol, estados


def figura_particion(A="AABCAADBBA"):
    rol, estados = particion(A)
    W, celda, x0 = 780, 62, 60
    p = []
    p.append(texto_svg(x0, 26, f"Arreglo {' '.join(A)}  (n = {len(A)}): papel de cada elemento "
                               "al terminar", 14, TINTA, "start", "bold"))
    for t, x in enumerate(A):
        tipo, k = rol[t]
        if tipo == "trío":
            color, etiqueta = COLORES_TRIO[k % len(COLORES_TRIO)], f"trío {k + 1}"
        elif tipo == "c1":
            color, etiqueta = AZUL, "c1"
        else:
            color, etiqueta = VERDE, "c2"
        X = x0 + t * celda
        p.append(f'<rect x="{X + 3}" y="50" width="{celda - 6}" height="46" rx="6" '
                 f'fill="white" stroke="{color}" stroke-width="3"/>')
        p.append(texto_svg(X + celda / 2, 80, x, 18, TINTA))
        p.append(texto_svg(X + celda / 2, 114, etiqueta, 11, color, "middle", "bold"))
        c1, k1, c2, k2, tr = estados[t]
        p.append(texto_svg(X + celda / 2, 150, f"{c1 or '–'}:{k1}", 12, AZUL))
        p.append(texto_svg(X + celda / 2, 170, f"{c2 or '–'}:{k2}", 12, VERDE))
        p.append(texto_svg(X + celda / 2, 190, str(tr), 12, GRIS))
    p.append(texto_svg(x0 - 8, 150, "c1:k1", 11, AZUL, "end"))
    p.append(texto_svg(x0 - 8, 170, "c2:k2", 11, VERDE, "end"))
    p.append(texto_svg(x0 - 8, 190, "tríos", 11, GRIS, "end"))
    c1, k1, c2, k2, tr = estados[-1]
    p.append(texto_svg(x0, 230, f"Al final: {k1} copias de {c1}, {k2} de {c2} y {tr} tríos de "
                                f"valores distintos ({k1} + {k2} + 3·{tr} = {len(A)}).", 13,
                       TINTA, "start"))
    p.append(texto_svg(x0, 254, f"Cualquier otro valor aparece a lo sumo {tr} veces, una por "
                                f"trío, y {tr} ≤ n/3.", 13, TINTA, "start"))
    svg_crudo("ej08_particion.svg", W, 272, p)


def figura_fallos():
    filas = tasas()
    barras_horizontales("ej08_fallos.svg",
                        "Arreglos que atrapan el atajo (candidatos con contador positivo, sin verificar)",
                        [f for f, _, _ in filas], [a for _, a, _ in filas], ancho_etiq=220)


if __name__ == "__main__":
    figura_particion()
    figura_fallos()
    print("escritas ej08_particion.svg y ej08_fallos.svg")
