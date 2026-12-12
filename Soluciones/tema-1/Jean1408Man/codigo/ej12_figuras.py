"""Ejercicio 12: genera figuras/ej12_ejemplo.svg y ej12_perezosa.svg.

Uso:  python3 ej12_figuras.py
"""
from ej12_gale_shapley import adaptacion_perezosa, bloqueantes, gale_shapley, nombre
from figuras_svg import AZUL, GRIS, NARANJA, ROJO, TINTA, VERDE, svg_crudo, texto_svg


def bipartito(p, x0, y0, pa, pb, M, rojo=(), titulo="", sep=60, ancho=330):
    p.append(texto_svg(x0, y0 - 25, titulo, 14, TINTA, "start", "bold"))
    xa, xb = x0 + 160, x0 + ancho
    pos_a = {a: (xa, y0 + 20 + a * sep) for a in range(len(pa))}
    pos_b = {b: (xb, y0 + 20 + b * sep) for b in range(len(pb))}
    for a, l in enumerate(pa):
        for b in l:
            (x1, y1), (x2, y2) = pos_a[a], pos_b[b]
            p.append(f'<line x1="{x1 + 18}" y1="{y1}" x2="{x2 - 18}" y2="{y2}" stroke="#d1d5db" '
                     f'stroke-width="1.5"/>')
    for a, b in M.items():
        (x1, y1), (x2, y2) = pos_a[a], pos_b[b]
        p.append(f'<line x1="{x1 + 18}" y1="{y1}" x2="{x2 - 18}" y2="{y2}" stroke="{AZUL}" '
                 f'stroke-width="4"/>')
    for a, b in rojo:
        (x1, y1), (x2, y2) = pos_a[a], pos_b[b]
        p.append(f'<line x1="{x1 + 18}" y1="{y1}" x2="{x2 - 18}" y2="{y2}" stroke="{ROJO}" '
                 f'stroke-width="3" stroke-dasharray="7 5"/>')
    for a, (x, y) in pos_a.items():
        solo = a not in M
        p.append(f'<circle cx="{x}" cy="{y}" r="18" fill="{"#f3f4f6" if solo else "white"}" '
                 f'stroke="{GRIS if solo else AZUL}" stroke-width="2"/>')
        p.append(texto_svg(x, y + 5, f"a{a + 1}", 13))
        p.append(texto_svg(x - 28, y + 5, nombre(pa[a], "b"), 12, TINTA, "end"))
    for b, (x, y) in pos_b.items():
        p.append(f'<circle cx="{x}" cy="{y}" r="18" fill="white" stroke="{VERDE}" stroke-width="2"/>')
        p.append(texto_svg(x, y + 5, f"b{b + 1}", 13))
        p.append(texto_svg(x + 28, y + 5, nombre(pb[b], "a"), 12, TINTA, "start"))


def figura_ejemplo():
    pa = [[0, 1], [0], [1, 2], [2]]
    pb = [[1, 0, 2, 3], [0, 2, 1, 3], [3, 2, 0, 1]]
    M, _ = gale_shapley(pa, pb)
    p = []
    bipartito(p, 30, 60, pa, pb, M, titulo="Listas incompletas de los proponentes: resultado de "
                                          "Gale-Shapley adaptado", sep=62, ancho=380)
    p.append(texto_svg(30, 330, "Gris claro: pares listados por el proponente. Azul: el "
                                "emparejamiento. a3 queda solo: b2 y b3 tienen a alguien que", 12,
                       TINTA, "start"))
    p.append(texto_svg(30, 348, "prefieren, y a3 no listó a b1. No hay parejas bloqueantes.", 12,
                       TINTA, "start"))
    svg_crudo("ej12_ejemplo.svg", 780, 365, p)


def figura_perezosa():
    pa, pb = [[], [0]], [[0, 1]]
    p = []
    completa = [[0], [0]]
    Mc, _ = gale_shapley(completa, pb)
    bipartito(p, 10, 70, completa, pb, Mc, titulo="1. Listas completadas: el clásico da a1–b1",
              sep=70, ancho=250)
    M = adaptacion_perezosa(pa, pb)
    bipartito(p, 400, 70, pa, pb, M, rojo=bloqueantes(M, pa, pb),
              titulo="2. Se borra a1–b1 (a1 no listó a b1)", sep=70, ancho=250)
    p.append(texto_svg(10, 230, "Después de borrar, a2 y b1 quedan solos, a2 listó a b1 y b1 "
                                "acepta a a2: son una pareja bloqueante (en rojo).", 13, ROJO,
                       "start"))
    p.append(texto_svg(10, 252, "La adaptación correcta nunca empareja a a1 con b1, y b1 termina "
                                "con a2.", 13, TINTA, "start"))
    svg_crudo("ej12_perezosa.svg", 780, 270, p)


if __name__ == "__main__":
    figura_ejemplo()
    figura_perezosa()
    print("escritas ej12_ejemplo.svg y ej12_perezosa.svg")
