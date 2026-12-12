"""Ejercicio 1: genera figuras/ej01_presupuesto.svg y figuras/ej01_factor.svg.

Solo usa la biblioteca estándar: el SVG se escribe a mano (figuras_svg.py).
Uso:  python3 ej01_figuras.py
"""
import math

from ej01_crecimiento import (HORA, casi_lineal, cotas_factor, cuadratico,
                              mayor_n)
from figuras_svg import AZUL, GRIS, NARANJA, TINTA, Lienzo, potencias


def figura_presupuesto():
    """Costo contra n en escala log-log, con las rectas B y 1000 B."""
    B, B2 = HORA, 1000 * HORA
    L = Lienzo(760, 440, (1e5, 1e15), (1e10, 1e17), True, True)
    L.ejes(potencias(5, 15), potencias(10, 17), "tamaño de entrada n",
           "operaciones")
    ns = [10 ** (5 + i / 20) for i in range(201)]
    L.linea([(n, cuadratico(n)) for n in ns if cuadratico(n) <= 1e17], AZUL)
    L.linea([(n, casi_lineal(n)) for n in ns if casi_lineal(n) >= 1e10], NARANJA)
    for P, s in [(B, "B: una hora"), (B2, "1000 B")]:
        L.linea([(1e5, P), (1e15, P)], GRIS, 1.5, "6 4")
        L.texto(1.2e5, P, s, GRIS, 12, dy=-6)
    for f, color in [(cuadratico, AZUL), (casi_lineal, NARANJA)]:
        n0, n1 = mayor_n(f, B), mayor_n(f, B2)
        for n, P in [(n0, B), (n1, B2)]:
            L.linea([(n, P), (n, 1e10)], color, 1.2, "2 3")
            L.punto(n, P, color)
        # flecha horizontal entre n0 y n1 a la altura de B
        L.linea([(n0, B), (n1, B)], color, 3)
        L.texto(math.sqrt(n0 * n1), B, f"× {n1 / n0:.1f}".replace(".", ","), color, 13, "middle",
                dy=22 if f is cuadratico else -10, peso="bold")
    L.texto(2.2e6, 5e14, "n²", AZUL, 15, peso="bold")
    L.texto(1.5e12, 1.2e15, "n log₂ n", NARANJA, 15, peso="bold")
    L.guardar("ej01_presupuesto.svg")


def figura_factor():
    """Factor de crecimiento contra el presupuesto B."""
    L = Lienzo(760, 400, (1e3, 1e30), (0, 1050), True, False)
    L.ejes(potencias(3, 30, 3), [(v, str(v)) for v in range(0, 1001, 200)],
           "presupuesto B (operaciones)", "factor n₁ / n₀")
    Bs = [10 ** (3 + i / 4) for i in range(109)]
    medido, inferior = [], []
    for B in Bs:
        n0 = mayor_n(casi_lineal, B)
        medido.append((B, mayor_n(casi_lineal, 1000 * B) / n0))
        inferior.append((B, cotas_factor(math.log2(n0))[0]))
    L.linea([(1e3, 1000), (1e30, 1000)], GRIS, 1.5, "6 4")
    L.texto(1.5e3, 1000, "1000: el factor de un algoritmo lineal", GRIS, 12, dy=-7)
    L.linea(inferior, NARANJA, 1.5, "5 4")
    L.linea(medido, NARANJA)
    L.linea([(1e3, math.sqrt(1000)), (1e30, math.sqrt(1000))], AZUL)
    L.texto(1e27, math.sqrt(1000), "n²: siempre √1000 ≈ 31,6", AZUL, 13, "end", dy=-8,
            peso="bold")
    L.texto(1e19, 790, "n log₂ n (medido)", NARANJA, 13, "end", dy=-26, peso="bold")
    L.texto(1e21, 830, "cota 1000 L / (L + log₂ 1000)", NARANJA, 12, "start", dy=34)
    n0 = mayor_n(casi_lineal, HORA)
    x = mayor_n(casi_lineal, 1000 * HORA) / n0
    L.punto(HORA, x, TINTA)
    L.texto(HORA, x, f"una hora a 10⁹ op/s: {x:.0f}", TINTA, 12, "start", dx=8, dy=18)
    L.guardar("ej01_factor.svg")


if __name__ == "__main__":
    figura_presupuesto()
    figura_factor()
    print("escritas ej01_presupuesto.svg y ej01_factor.svg")
