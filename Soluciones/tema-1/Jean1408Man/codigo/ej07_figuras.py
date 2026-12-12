"""Ejercicio 7: genera figuras/ej07_corte.svg y ej07_comparaciones.svg.

Uso:  python3 ej07_figuras.py
"""
import math

from ej07_mediana import corte_correcto, mediana, peor_caso_exacto
from figuras_svg import AZUL, GRIS, NARANJA, TINTA, VERDE, Lienzo, svg_crudo, texto_svg


def figura_corte():
    A, B = [1, 4, 7, 10, 13, 16], [2, 3, 5, 6, 20, 25]
    n = len(A)
    i = corte_correcto(A, B)
    med = mediana(A, B)
    celda, x0 = 70, 120
    p = []

    def fila(y, nombre, L, k):
        p.append(texto_svg(x0 - 20, y + 32, nombre, 16, TINTA, "end", "bold"))
        for t, v in enumerate(L):
            dentro = t < k
            relleno = "#eff6ff" if dentro else "white"
            borde = AZUL if dentro else "#d1d5db"
            if v == med and dentro and t == k - 1:
                relleno, borde = "#fff7ed", NARANJA
            p.append(f'<rect x="{x0 + t * celda + 3}" y="{y + 4}" width="{celda - 6}" '
                     f'height="44" rx="5" fill="{relleno}" stroke="{borde}" stroke-width="1.6"/>')
            p.append(texto_svg(x0 + t * celda + celda / 2, y + 32, str(v), 16,
                               TINTA if dentro else GRIS))
            p.append(texto_svg(x0 + t * celda + celda / 2, y - 4, str(t), 11, GRIS))
        xc = x0 + k * celda
        p.append(f'<line x1="{xc}" y1="{y - 2}" x2="{xc}" y2="{y + 54}" stroke="{VERDE}" '
                 f'stroke-width="3" stroke-dasharray="6 4"/>')

    fila(40, "A", A, i)
    fila(150, "B", B, n - i)
    p.append(texto_svg(x0, 245, f"corte: i = {i} de A y n − i = {n - i} de B (los {n} menores, en azul)",
                       14, TINTA, "start"))
    p.append(texto_svg(x0, 270, f"A[i−1] = {A[i - 1]} ≤ B[n−i] = {B[n - i]}   y   "
                                f"B[n−i−1] = {B[n - i - 1]} ≤ A[i] = {A[i]}", 14, VERDE, "start"))
    p.append(texto_svg(x0, 295, f"mediana = max(A[i−1], B[n−i−1]) = max({A[i - 1]}, "
                                f"{B[n - i - 1]}) = {med}", 14, NARANJA, "start", "bold"))
    svg_crudo("ej07_corte.svg", 760, 315, p)


def figura_comparaciones(nmax=70):
    L = Lienzo(760, 360, (1, nmax), (0, 9), False, False)
    L.ejes([(v, str(v)) for v in (1, 8, 16, 24, 32, 40, 48, 56, 64)],
           [(v, str(v)) for v in range(0, 10)], "largo n de cada arreglo",
           "comparaciones en el peor caso")
    alg, cota = [], []
    for n in range(1, nmax + 1):
        alg += [(n - 0.5, peor_caso_exacto(n)), (n + 0.5, peor_caso_exacto(n))]
        c = math.ceil(math.log2(2 * n))
        cota += [(n - 0.5, c), (n + 0.5, c)]
    L.linea(alg, AZUL, 3)
    L.linea(cota, NARANJA, 2.5, "6 4")
    L.texto(30, 4.2, "cota de información ⌈log₂ 2n⌉", NARANJA, 13, peso="bold")
    L.texto(4, 7.6, "algoritmo (peor caso exacto, a lo sumo ⌈log₂(n+1)⌉ + 1)", AZUL, 13, peso="bold")
    L.guardar("ej07_comparaciones.svg")


if __name__ == "__main__":
    figura_corte()
    figura_comparaciones()
    print("escritas ej07_corte.svg y ej07_comparaciones.svg")
