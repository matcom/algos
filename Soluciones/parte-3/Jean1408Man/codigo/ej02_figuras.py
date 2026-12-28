"""Ejercicio 2: genera figuras/ej02_independiente.svg y ej02_coloracion.svg.

Uso:  python3 ej02_figuras.py
"""
from ej02_tres_instancias import (ASIGNACION, GADGET, N, PHI, a_coloracion, a_independiente,
                                  coloreos_clausula, verdadero)
from figuras_svg import AZUL, GRIS, NARANJA, ROJO, TINTA, VERDE, svg_crudo, texto_svg


def lit(l):
    return f"x{abs(l)}" if l > 0 else f"¬x{abs(l)}"


def figura_independiente():
    V, E, k = a_independiente(PHI)
    pos = {(0, 0): (120, 60), (0, 1): (60, 200), (0, 2): (180, 200),
           (1, 0): (400, 60), (1, 1): (340, 200), (1, 2): (460, 200)}
    elegidos = {(0, 1), (1, 1)}
    p = [texto_svg(20, 24, "Instancia de conjunto independiente: 6 vértices, 8 aristas, k = 2",
                   14, TINTA, "start", "bold")]
    for u, v in E:
        (x1, y1), (x2, y2) = pos[u], pos[v]
        conflicto = u[0] != v[0]
        col, grosor = (ROJO, 2.2) if conflicto else (TINTA, 1.8)
        # los conflictos se curvan un poco hacia arriba para no tapar nada
        if conflicto:
            cx, cy = (x1 + x2) / 2, min(y1, y2) - 30 if y1 == y2 else (y1 + y2) / 2 + 40
            p.append(f'<path d="M{x1},{y1} Q{cx},{cy} {x2},{y2}" fill="none" stroke="{col}" '
                     f'stroke-width="{grosor}" stroke-dasharray="6 4"/>')
        else:
            p.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{col}" stroke-width="{grosor}"/>')
    for v in V:
        x, y = pos[v]
        dentro = v in elegidos
        p.append(f'<circle cx="{x}" cy="{y}" r="26" fill="{NARANJA if dentro else "white"}" '
                 f'stroke="{TINTA}" stroke-width="2"/>')
        p.append(texto_svg(x, y + 5, lit(PHI[v[0]][v[1]]), 14, "white" if dentro else TINTA, "middle", "bold"))
    p.append(texto_svg(120, 258, "cláusula 1", 12, GRIS))
    p.append(texto_svg(400, 258, "cláusula 2", 12, GRIS))
    p.append(texto_svg(20, 288, "Líneas negras: triángulos de cada cláusula. Rojas discontinuas: literales "
                                "opuestos (x1 con ¬x1, ¬x3 con x3).", 12, TINTA, "start"))
    p.append(texto_svg(20, 308, "Naranja: un independiente de tamaño 2 que lee x1 = x3 = falso, x2 = verdadero "
                                "(x2 en la cláusula 1, x2 en la 2).", 12, TINTA, "start"))
    svg_crudo("ej02_independiente.svg", 700, 325, p)


def figura_coloracion():
    VC, EC = a_coloracion(PHI, N)
    fijos = {"T": "T", "F": "F", "B": "B"}
    for x in range(1, N + 1):
        fijos[x] = "T" if ASIGNACION[x] else "F"
        fijos[-x] = "F" if ASIGNACION[x] else "T"
    col = dict(fijos)
    for j, (a, b, c) in enumerate(PHI):
        sol = coloreos_clausula(fijos[a], fijos[b], fijos[c])[0]
        for s, cc in sol.items():
            col[(j, s)] = cc
    pos = {"T": (50, 90), "F": (50, 420), "B": (140, 255)}
    ys = {1: 55, -1: 115, 2: 195, -2: 255, 3: 345, -3: 405}
    for l, y in ys.items():
        pos[l] = (310, y)
    for j, oy in enumerate((40, 290)):
        ox = 470
        for nombre, (dx, dy) in {"p1": (0, 0), "q1": (0, 70), "r1": (70, 35), "p2": (150, 35),
                                 "q2": (150, 105), "r2": (220, 70)}.items():
            pos[(j, nombre)] = (ox + dx, oy + dy)
    color = {"T": VERDE, "F": ROJO, "B": AZUL}
    p = [texto_svg(20, 22, "Instancia de 3-coloración: 21 vértices, 36 aristas", 14, TINTA, "start", "bold")]
    def etiqueta(v):
        if isinstance(v, tuple):
            return v[1]
        return v if isinstance(v, str) else lit(v)
    for u, v in EC:
        (x1, y1), (x2, y2) = pos[u], pos[v]
        gadget = isinstance(u, tuple) and isinstance(v, tuple)
        lejos = (isinstance(u, str) or isinstance(v, str)) and u != v and not (
            isinstance(u, str) and isinstance(v, str))
        estilo = f'stroke="{TINTA}" stroke-width="1.8"' if gadget else (
            'stroke="#cbd5e1" stroke-width="1"' if lejos else f'stroke="{TINTA}" stroke-width="1.5"')
        p.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" {estilo}/>')
    for v in VC:
        x, y = pos[v]
        p.append(f'<circle cx="{x}" cy="{y}" r="17" fill="{color[col[v]]}" stroke="{TINTA}" stroke-width="1.6"/>')
        p.append(texto_svg(x, y + 4, etiqueta(v), 11, "white", "middle", "bold"))
    p.append(texto_svg(580, 24, "cláusula 1", 12, GRIS, "start"))
    p.append(texto_svg(580, 274, "cláusula 2", 12, GRIS, "start"))
    lx = 20
    for c, nombre in (("T", "color de T (verdadero)"), ("F", "color de F (falso)"), ("B", "color de B (base)")):
        p.append(f'<circle cx="{lx + 8}" cy="470" r="8" fill="{color[c]}" stroke="{TINTA}"/>')
        p.append(texto_svg(lx + 22, 474, nombre, 12, TINTA, "start"))
        lx += 200
    p.append(texto_svg(20, 496, "Coloreo que lee x1 = x3 = falso, x2 = verdadero. Las líneas gris claro "
                                "son las aristas de los gadgets hacia F y B.", 12, TINTA, "start"))
    svg_crudo("ej02_coloracion.svg", 780, 510, p)


if __name__ == "__main__":
    figura_independiente()
    figura_coloracion()
    print("escritas ej02_independiente.svg y ej02_coloracion.svg")
