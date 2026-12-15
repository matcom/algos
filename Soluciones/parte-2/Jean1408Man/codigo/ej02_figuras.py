"""Ejercicio 2: genera figuras/ej02_contraejemplos.svg y figuras/ej02_rotacion.svg.

Uso:  python3 ej02_figuras.py
"""
from ej02_abb_goloso import abb_optimo, costo, goloso
from figuras_svg import AZUL, GRIS, NARANJA, ROJO, TINTA, VERDE, svg_crudo, texto_svg


def posiciones(arbol, x0, x1, y, dy, out, nivel=1):
    """Coloca cada clave por orden (x según la clave) y profundidad."""
    if arbol is None:
        return
    k, izq, der = arbol
    out[k] = (k, nivel)
    posiciones(izq, x0, x1, y, dy, out, nivel + 1)
    posiciones(der, x0, x1, y, dy, out, nivel + 1)


def dibujar_arbol(p, arbol, f, x0, ancho, y0, titulo, color):
    n = len(f)
    pos = {}
    posiciones(arbol, 0, 0, 0, 0, pos)
    X = lambda k: x0 + ancho * (k - 0.5) / n
    Y = lambda niv: y0 + 40 + (niv - 1) * 62

    def aristas(a):
        if a is None:
            return
        k, izq, der = a
        for h in (izq, der):
            if h is not None:
                p.append(f'<line x1="{X(k)}" y1="{Y(pos[k][1])}" x2="{X(h[0])}" '
                         f'y2="{Y(pos[h[0]][1])}" stroke="#9ca3af" stroke-width="1.6"/>')
                aristas(h)

    aristas(arbol)
    for k, (_, niv) in pos.items():
        p.append(f'<circle cx="{X(k)}" cy="{Y(niv)}" r="17" fill="white" stroke="{color}" '
                 f'stroke-width="2"/>')
        p.append(texto_svg(X(k), Y(niv) + 5, str(k), 14, color, "middle", "bold"))
        p.append(texto_svg(X(k), Y(niv) + 33, f"f = {f[k - 1]}", 11, GRIS))
    p.append(texto_svg(x0 + ancho / 2, y0 + 8, titulo, 13, TINTA, "middle", "bold"))
    detalle = " + ".join(f"{f[k - 1]}·{niv}" for k, (_, niv) in sorted(pos.items()))
    p.append(texto_svg(x0 + ancho / 2, y0 + 228, f"{detalle} = {costo(arbol, f)}", 12, color))


def optimo(f):
    c, K = abb_optimo(f)

    def arma(i, j):
        if i == j:
            return None
        k = K[i][j]
        return (k, arma(i, k - 1), arma(k, j))

    return arma(0, len(f))


def figura_contraejemplos():
    W, H = 900, 590
    p = [texto_svg(20, 26, "Los dos contraejemplos más chicos: cada clave paga f · (profundidad + 1)",
                   14, TINTA, "start", "bold")]
    casos = (([2, 3, 4], "i", "regla (i), f = [2, 3, 4]"),
             ([4, 2, 5], "ii", "regla (ii), f = [4, 2, 5]"))
    for fila, (f, regla, nombre) in enumerate(casos):
        y = 50 + fila * 275
        p.append(texto_svg(20, y + 8, nombre, 13, NARANJA, "start", "bold"))
        a, _ = goloso(f, regla)
        dibujar_arbol(p, a, f, 220, 300, y, "goloso", ROJO)
        dibujar_arbol(p, optimo(f), f, 570, 300, y, "óptimo", VERDE)
    p.append(texto_svg(20, H - 10, "En (ii) la raíz 2 deja pesos 4 y 5 (máximo 5); la raíz 3 deja 6 y 0 "
                                   "(máximo 6), pero sube la clave de frecuencia 5.", 12, TINTA, "start"))
    svg_crudo("ej02_contraejemplos.svg", W, H, p)


def figura_rotacion():
    W, H = 900, 330
    p = [texto_svg(20, 26, "Subir la clave m un nivel con una rotación: no se mueven solo dos claves",
                   14, TINTA, "start", "bold")]

    def nodo(x, y, s, color):
        p.append(f'<circle cx="{x}" cy="{y}" r="18" fill="white" stroke="{color}" stroke-width="2"/>')
        p.append(texto_svg(x, y + 5, s, 14, color, "middle", "bold"))

    def sub(x, y, s, color):
        p.append(f'<polygon points="{x},{y - 18} {x - 26},{y + 26} {x + 26},{y + 26}" '
                 f'fill="#f9fafb" stroke="{color}" stroke-width="1.6"/>')
        p.append(texto_svg(x, y + 18, s, 14, color, "middle", "bold"))

    def linea(x1, y1, x2, y2):
        p.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#9ca3af" stroke-width="1.6"/>')

    # antes: p con hijo izquierdo C y derecho m; m con B y A
    linea(160, 80, 90, 150); linea(160, 80, 240, 150); linea(240, 150, 190, 220); linea(240, 150, 290, 220)
    nodo(160, 80, "p", ROJO); sub(90, 160, "C", ROJO); nodo(240, 150, "m", VERDE)
    sub(190, 230, "B", GRIS); sub(290, 230, "A", VERDE)
    p.append(texto_svg(190, 300, "antes", 13, TINTA))
    p.append(texto_svg(380, 160, "⟶", 30, TINTA))
    # después
    linea(560, 80, 480, 150); linea(560, 80, 640, 150); linea(480, 150, 430, 220); linea(480, 150, 530, 220)
    nodo(560, 80, "m", VERDE); nodo(480, 150, "p", ROJO); sub(640, 160, "A", VERDE)
    sub(430, 230, "C", ROJO); sub(530, 230, "B", GRIS)
    p.append(texto_svg(530, 300, "después", 13, TINTA))
    x = 690
    for t, (s, col) in enumerate((("verde: sube un nivel", VERDE), ("rojo: baja un nivel", ROJO),
                                 ("gris: no se mueve", GRIS), ("", TINTA),
                                 ("cambio de costo =", TINTA), ("f_p + w(C) − f_m − w(A)", TINTA),
                                 ("", TINTA), ("f_m ≥ f_p no basta:", NARANJA),
                                 ("w(C) puede ser mayor.", NARANJA))):
        p.append(texto_svg(x, 80 + t * 24, s, 13, col, "start", "bold" if t >= 4 else "normal"))
    svg_crudo("ej02_rotacion.svg", W, H, p)


if __name__ == "__main__":
    figura_contraejemplos()
    figura_rotacion()
    print("escritas ej02_contraejemplos.svg y ej02_rotacion.svg")
