"""Ejercicio 6: genera figuras/ej06_escalera.svg y ej06_adversario.svg.

Uso:  python3 ej06_figuras.py
"""
from ej06_matriz import Matriz, escalera
from figuras_svg import AZUL, GRIS, NARANJA, ROJO, TINTA, VERDE, svg_crudo, texto_svg

EJEMPLO = [[1, 4, 7, 11, 15],
           [2, 5, 8, 12, 19],
           [3, 6, 9, 16, 22],
           [10, 13, 14, 17, 24],
           [18, 21, 23, 26, 30]]


def panel(p, x0, y0, filas, x, celda=56):
    n = len(filas)
    A = Matriz(filas)
    r = escalera(A, x)
    vistas = A.vistas
    # celdas descartadas: las que quedan fuera de la submatriz final
    i_fin, j_fin = (r if r else (n, -1))
    for i in range(n):
        for j in range(n):
            X, Y = x0 + j * celda, y0 + i * celda
            if (i, j) == r:
                relleno, borde = "#fff7ed", NARANJA
            elif (i, j) in vistas:
                relleno, borde = "#eff6ff", AZUL
            else:
                relleno, borde = "white", "#d1d5db"
            p.append(f'<rect x="{X + 2}" y="{Y + 2}" width="{celda - 4}" height="{celda - 4}" '
                     f'rx="5" fill="{relleno}" stroke="{borde}" stroke-width="1.5"/>')
            p.append(texto_svg(X + celda / 2, Y + celda / 2 + 5, str(filas[i][j]), 15,
                               TINTA if (i, j) in vistas else GRIS))
    centro = lambda c: (x0 + c[1] * celda + celda / 2, y0 + c[0] * celda + celda / 2)
    for a, b in zip(vistas, vistas[1:]):
        (xa, ya), (xb, yb) = centro(a), centro(b)
        dx, dy = (xb - xa) / celda, (yb - ya) / celda
        p.append(f'<line x1="{xa + dx * 17}" y1="{ya + dy * 17}" x2="{xb - dx * 24}" '
                 f'y2="{yb - dy * 24}" stroke="{ROJO}" stroke-width="2.2" '
                 f'marker-end="url(#fr)"/>')
    titulo = (f"x = {x}: encontrado en la celda ({r[0]}, {r[1]})" if r
              else f"x = {x}: no está (sale por abajo)")
    p.append(texto_svg(x0, y0 - 14, titulo, 14, TINTA, "start", "bold"))
    p.append(texto_svg(x0, y0 + n * celda + 24, f"{len(vistas)} comparaciones", 13, TINTA,
                       "start"))


def figura_escalera():
    p = ['<defs><marker id="fr" markerWidth="8" markerHeight="8" refX="7" refY="4" '
         f'orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="{ROJO}"/></marker></defs>']
    panel(p, 30, 40, EJEMPLO, 14)
    panel(p, 420, 40, EJEMPLO, 20)
    svg_crudo("ej06_escalera.svg", 760, 360, p)


def figura_adversario(n=6, celda=60):
    p = []
    x0, y0 = 30, 50
    x = 2 * (n - 1)
    for i in range(n):
        for j in range(n):
            X, Y = x0 + j * celda, y0 + i * celda
            if i + j == n - 1:
                relleno, borde, s, col = "#fff7ed", NARANJA, f"{x - 1}, {x} o {x + 1}", NARANJA
            elif i + j < n - 1:
                relleno, borde, s, col = "#eff6ff", AZUL, str(2 * (i + j)), TINTA
            else:
                relleno, borde, s, col = "#fef2f2", ROJO, str(2 * (i + j)), TINTA
            p.append(f'<rect x="{X + 2}" y="{Y + 2}" width="{celda - 4}" height="{celda - 4}" '
                     f'rx="5" fill="{relleno}" stroke="{borde}" stroke-width="1.5"/>')
            if i + j == n - 1:
                p.append(texto_svg(X + celda / 2, Y + celda / 2 - 3, f"{x - 1}, {x}", 12, col))
                p.append(texto_svg(X + celda / 2, Y + celda / 2 + 13, f"o {x + 1}", 12, col))
            else:
                p.append(texto_svg(X + celda / 2, Y + celda / 2 + 5, s, 15, col))
    p.append(texto_svg(x0, 30, f"Matriz del adversario, n = {n}, x = {x}", 14, TINTA, "start",
                       "bold"))
    tx = x0 + n * celda + 30
    lineas = [
        (AZUL, "arriba de la antidiagonal: 2(i + j) &lt; x"),
        (ROJO, "abajo de la antidiagonal: 2(i + j) &gt; x"),
        (NARANJA, f"antidiagonal: {x - 1}, {x} o {x + 1}, a elección"),
        (TINTA, ""),
        (TINTA, "Cualquier elección deja filas y"),
        (TINTA, "columnas ordenadas. Las celdas"),
        (TINTA, "fuera de la antidiagonal no dicen"),
        (TINTA, "nada. Cada celda de la antidiagonal"),
        (TINTA, "que no se mira puede valer x."),
    ]
    for k, (c, s) in enumerate(lineas):
        p.append(texto_svg(tx, y0 + 20 + k * 24, s, 13, c, "start", "bold" if k < 3 else "normal"))
    svg_crudo("ej06_adversario.svg", 760, y0 + n * celda + 20, p)


if __name__ == "__main__":
    figura_escalera()
    figura_adversario()
    print("escritas ej06_escalera.svg y ej06_adversario.svg")
