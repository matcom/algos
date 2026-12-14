"""Ejercicio 1 (Parte II): genera figuras/ej01_valores.svg y ej01_rondas.svg.

Uso:  python3 ej01_figuras.py
"""
import random

from ej01_polinomios import A, AFIRMADO, B, P, comprobar, fraccion, producto
from figuras_svg import (AZUL, GRIS, NARANJA, ROJO, TINTA, VERDE, Lienzo, svg_crudo,
                         texto_svg)


def figura_valores():
    C = producto(A, B)
    Q = [x + y for x, y in zip(C, [-6, 11, -6, 1])]
    Z = [C[0] + 17] + C[1:]
    filas = [("afirmación del enunciado", AFIRMADO, "2/17"),
             ("Q = C + (x−1)(x−2)(x−3)", Q, "3/17"),
             ("C + 17 (falsa en los enteros)", Z, "17/17")]
    x0, y0, lado = 250, 60, 30
    W, H = x0 + P * lado + 90, y0 + len(filas) * 46 + 36
    p = [texto_svg(20, 26, "Valores de r en Z₁₇ donde la comprobación dice «sí» (verde) o «no» (gris)",
                   14, TINTA, "start", "bold")]
    for r in range(P):
        p.append(texto_svg(x0 + r * lado + lado / 2, y0 - 8, str(r), 11, GRIS))
    for f, (nombre, c, frac) in enumerate(filas):
        y = y0 + f * 46
        p.append(texto_svg(x0 - 12, y + 20, nombre, 13, TINTA, "end"))
        for r in range(P):
            si = comprobar(A, B, c, r)
            p.append(f'<rect x="{x0 + r * lado + 2}" y="{y}" width="{lado - 4}" height="30" rx="4" '
                     f'fill="{VERDE if si else "#e5e7eb"}"/>')
            if si:
                p.append(texto_svg(x0 + r * lado + lado / 2, y + 20, "sí", 11, "white", "middle", "bold"))
        p.append(texto_svg(x0 + P * lado + 12, y + 20, frac, 13, TINTA, "start", "bold"))
    p.append(texto_svg(20, H - 18, "La cota d/p = 3/17 limita la fila del medio y la alcanza; en la última "
                                   "fila la diferencia es 0 módulo 17 y pasa siempre.", 12, TINTA, "start"))
    svg_crudo("ej01_valores.svg", W, H, p)


def figura_rondas():
    rng = random.Random(1)
    K, T = 6, 200000
    nuevo = fraccion(AFIRMADO, K, T, rng, False)
    mismo = fraccion(AFIRMADO, K, T, rng, True)
    ks = list(range(1, K + 1))
    L = Lienzo(760, 380, (0.7, K + 0.3), (1e-7, 1), False, True, margen=(70, 30, 30, 55))
    L.ejes([(k, str(k)) for k in ks],
           [(10.0 ** e, f"10<tspan dy='-6' font-size='9'>{e}</tspan>") for e in range(-7, 1)],
           "rondas k", "fracción que pasa k rondas")
    L.linea([(k, (3 / 17) ** k) for k in ks], GRIS, 2, "6 4")
    L.linea([(k, (2 / 17) ** k) for k in ks], NARANJA, 2, "2 3")
    L.linea(list(zip(ks, mismo)), ROJO)
    for k, v in zip(ks, mismo):
        L.punto(k, v, ROJO)
    pts = [(k, v) for k, v in zip(ks, nuevo) if v > 0]
    L.linea(pts, AZUL)
    for k, v in pts:
        L.punto(k, v, AZUL)
    L.texto(4.3, 0.12, "mismo r en todas las rondas (error plantado)", ROJO, dy=-10)
    L.texto(1.15, 3e-6, "r nuevo en cada ronda (medido)", AZUL)
    L.texto(4.6, (3 / 17) ** 4.6, "cota (3/17)ᵏ", GRIS, dx=6, dy=-8)
    L.texto(4.9, 1.2e-6, "exacto (2/17)ᵏ", NARANJA)
    L.guardar("ej01_rondas.svg")


if __name__ == "__main__":
    figura_valores()
    figura_rondas()
    print("escritas ej01_valores.svg y ej01_rondas.svg")
