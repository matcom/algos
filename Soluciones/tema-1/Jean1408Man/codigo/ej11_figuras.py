"""Ejercicio 11: genera figuras/ej11_tabla.svg y ej11_crecimiento.svg.

Uso:  python3 ej11_figuras.py
"""
import random

from ej11_mochila import bits_entrada, division_de_prueba, primo_de_bits
from figuras_svg import (AZUL, GRIS, NARANJA, ROJO, TINTA, VERDE, Lienzo, svg_crudo,
                         texto_svg)


def figura_tabla():
    pesos, valores, W = [3, 4, 2], [4, 5, 3], 7
    n = len(pesos)
    T = [[0] * (W + 1)]
    for i in range(n):
        T.append([max(T[i][c], T[i][c - pesos[i]] + valores[i]) if pesos[i] <= c else T[i][c]
                  for c in range(W + 1)])
    celda, x0, y0 = 56, 190, 70
    p = [texto_svg(30, 28, f"Tabla de la mochila: pesos {pesos}, valores {valores}, W = {W}",
                   14, TINTA, "start", "bold")]
    for c in range(W + 1):
        p.append(texto_svg(x0 + c * celda + celda / 2, y0 - 10, f"c = {c}", 12, GRIS))
    for i in range(n + 1):
        etiqueta = "ningún objeto" if i == 0 else f"objetos 1..{i}"
        p.append(texto_svg(x0 - 12, y0 + i * 40 + 26, etiqueta, 12, TINTA, "end"))
        for c in range(W + 1):
            final = (i, c) == (n, W)
            p.append(f'<rect x="{x0 + c * celda + 2}" y="{y0 + i * 40 + 2}" width="{celda - 4}" '
                     f'height="36" rx="4" fill="{"#fff7ed" if final else "#eff6ff"}" '
                     f'stroke="{NARANJA if final else AZUL}"/>')
            p.append(texto_svg(x0 + c * celda + celda / 2, y0 + i * 40 + 26, str(T[i][c]), 14))
    yb = y0 + (n + 1) * 40 + 30
    p.append(texto_svg(30, yb, f"(n + 1)(W + 1) = {(n + 1) * (W + 1)} celdas. Escribir W = {W} "
                               f"cuesta {W.bit_length()} bits: la tabla tiene un ancho de W, "
                               "no de log W.", 13, TINTA, "start"))
    p.append(texto_svg(30, yb + 22, "Si W pasa a tener un bit más, la tabla duplica su ancho; "
                                    "la entrada solo crece en un bit.", 13, ROJO, "start"))
    svg_crudo("ej11_tabla.svg", 780, yb + 40, p)


def figura_crecimiento():
    rng = random.Random(1)
    P = [rng.randint(1, 255) for _ in range(10)]
    V = [rng.randint(1, 255) for _ in range(10)]
    base = bits_entrada(P, V, 1) - 1
    mochila, primos, b2, b3 = [], [], [], []
    for bw in range(4, 41, 2):
        mochila.append((bw, 11 * 2 ** bw))
    for b in range(6, 41, 2):
        if b <= 34:
            primos.append((b, max(1, division_de_prueba(primo_de_bits(b, rng))[1])))
        b2.append((b, b ** 2))
        b3.append((b, b ** 3))
    L = Lienzo(760, 380, (4, 40), (1, 1e13), False, True)
    L.ejes([(v, str(v)) for v in range(4, 41, 4)],
           [(10 ** k, f"10^{k}") for k in range(0, 14, 2)],
           "bits del número que hace de cota del ciclo (W, o el candidato a primo)",
           "operaciones")
    L.linea(mochila, AZUL, 3)
    L.linea(primos, NARANJA, 3)
    L.linea(b2, GRIS, 2, "6 4")
    L.linea(b3, GRIS, 2, "2 4")
    L.texto(5, 3e11, "mochila con 10 objetos: 11 · 2^bits celdas", AZUL, 13, peso="bold")
    L.texto(24, 6, "división de prueba: ≈ 2^(bits/2) divisiones", NARANJA, 13, peso="bold")
    L.texto(38, 2.5e5, "b³", GRIS, 13, peso="bold")
    L.texto(38, 6e3, "b²", GRIS, 13, peso="bold")
    L.guardar("ej11_crecimiento.svg")


if __name__ == "__main__":
    figura_tabla()
    figura_crecimiento()
    print("escritas ej11_tabla.svg y ej11_crecimiento.svg")
