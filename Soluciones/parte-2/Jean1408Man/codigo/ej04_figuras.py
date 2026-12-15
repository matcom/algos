"""Ejercicio 4: genera figuras/ej04_contraejemplos.svg y ej04_dp.svg.

Uso:  python3 ej04_figuras.py
"""
from ej04_intervalos import dp
from figuras_svg import AZUL, GRIS, NARANJA, ROJO, TINTA, VERDE, svg_crudo, texto_svg


def barra(p, x0, esc, y, s, f, color, etiqueta, relleno=True):
    x1, x2 = x0 + s * esc, x0 + f * esc
    p.append(f'<rect x="{x1 + 1}" y="{y}" width="{x2 - x1 - 2}" height="16" rx="3" '
             f'fill="{color if relleno else "white"}" stroke="{color}" stroke-width="1.6" '
             f'opacity="{0.85 if relleno else 1}"/>')
    p.append(texto_svg(x2 + 8, y + 13, etiqueta, 12, TINTA, "start"))


def regla(p, x0, esc, y, M):
    p.append(f'<line x1="{x0}" y1="{y}" x2="{x0 + M * esc}" y2="{y}" stroke="{GRIS}"/>')
    for t in range(M + 1):
        p.append(f'<line x1="{x0 + t * esc}" y1="{y - 3}" x2="{x0 + t * esc}" y2="{y + 3}" stroke="{GRIS}"/>')
        p.append(texto_svg(x0 + t * esc, y + 16, str(t), 11, GRIS))


def figura_contraejemplos():
    p = []
    paneles = [
        ("(a) No es matroide: A = {[0, 2)}, B = {[0, 1), [1, 2)}", 2,
         [((0, 2), NARANJA, "A, peso 3"), ((0, 1), AZUL, "B, peso 2"), ((1, 2), AZUL, "B, peso 2")],
         "Todo intervalo de B se solapa con el de A: falla (I3). El goloso por peso toma A (3); óptimo B (4)."),
        ("(b) Pesos todos 1: el orden de desempate decide", 3,
         [((0, 3), ROJO, "empieza primero lo toma: 1 intervalo"), ((1, 2), VERDE, "termina primero"),
          ((2, 3), VERDE, "termina primero: 2 intervalos")],
         "El goloso por peso con todos los pesos iguales es el goloso en el orden del desempate."),
        ("(c) Con pesos, termina primero falla", 2,
         [((0, 1), ROJO, "peso 1: termina primero lo toma"), ((0, 2), VERDE, "peso 2: el óptimo")],
         "Dos intervalos bastan: la regla mira los fines y no los pesos."),
    ]
    y, x0, esc = 30, 40, 150
    for titulo, M, barras, nota in paneles:
        p.append(texto_svg(20, y, titulo, 14, TINTA, "start", "bold"))
        y += 14
        for (s, f), col, et in barras:
            barra(p, x0, esc, y, s, f, col, et)
            y += 24
        regla(p, x0, esc, y + 4, M)
        p.append(texto_svg(20, y + 42, nota, 12, GRIS, "start"))
        y += 80
    svg_crudo("ej04_contraejemplos.svg", 780, y - 20, p)


def figura_dp():
    I = [(0, 3), (1, 5), (4, 6), (3, 8), (6, 9), (8, 11)]
    w = [2, 4, 4, 7, 2, 1]
    val, S, pp, OPT, orden = dp(I, w)
    x0, esc, y0 = 40, 42, 50
    p = [texto_svg(20, 26, "Intervalos ordenados por fin; p(j) = el último que termina a más tardar donde empieza j",
                   14, TINTA, "start", "bold")]
    for j in range(1, len(I) + 1):
        e = orden[j - 1]
        s, f = I[e]
        y = y0 + (j - 1) * 30
        col = NARANJA if e in S else AZUL
        barra(p, x0, esc, y, s, f, col, "", relleno=e in S)
        p.append(texto_svg(x0 + s * esc + 6, y + 13, f"{j}", 12, "white" if e in S else col, "start", "bold"))
        p.append(texto_svg(x0 + 12 * esc + 10, y + 13, f"w = {w[e]}", 12, TINTA, "start"))
        p.append(texto_svg(x0 + 12 * esc + 80, y + 13, f"p({j}) = {pp[j]}", 12, TINTA, "start"))
        p.append(texto_svg(x0 + 12 * esc + 160, y + 13,
                           f"OPT({j}) = max({OPT[j - 1]}, {w[e]} + {OPT[pp[j]]}) = {OPT[j]}", 12,
                           NARANJA if e in S else TINTA, "start"))
    yr = y0 + len(I) * 30 + 6
    regla(p, x0, esc, yr, 11)
    p.append(texto_svg(20, yr + 44, f"En naranja, la solución reconstruida: 1, 4 y 6, con peso {val}.",
                       12, NARANJA, "start", "bold"))
    svg_crudo("ej04_dp.svg", 900, yr + 60, p)


if __name__ == "__main__":
    figura_contraejemplos()
    figura_dp()
    print("escritas ej04_contraejemplos.svg y ej04_dp.svg")
