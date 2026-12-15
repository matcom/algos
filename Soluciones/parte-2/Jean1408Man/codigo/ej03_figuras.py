"""Ejercicio 3: genera figuras/ej03_intentos.svg y figuras/ej03_costos.svg.

Uso:  python3 ej03_figuras.py
"""
import math
import random

from ej03_las_vegas import (Cuenta, corte_bruto, dos_cliques, experimento_karger, karger,
                            las_vegas, multigrafo_azar)
from figuras_svg import AZUL, GRIS, NARANJA, ROJO, TINTA, svg_crudo, texto_svg


def coma(x, d=2):
    return f"{x:.{d}f}".replace(".", ",")


def figura_intentos(R=20000):
    rng = random.Random(30)
    n, E = dos_cliques(4, [(0, 4), (3, 7)])
    lam = corte_bruto(n, E)
    N = [las_vegas(lambda r: karger(n, E, r, Cuenta()), lambda c: len(c) == lam, rng)[1]
         for _ in range(R)]
    p = 1 / (sum(N) / R)
    K = 16
    frec = [sum(x == i for x in N) / R for i in range(1, K + 1)]
    geo = [(1 - p) ** (i - 1) * p for i in range(1, K + 1)]
    W, H, x0, y0, ancho, alto = 780, 340, 70, 280, 40, 900
    p_ = [texto_svg(20, 26, f"Intentos del envoltorio sobre dos K₄ unidos por 2 puentes "
                            f"({R} corridas)", 14, TINTA, "start", "bold")]
    for v in (0, 0.05, 0.10, 0.15, 0.20, 0.25):
        y = y0 - v * alto
        p_.append(f'<line x1="{x0}" y1="{y}" x2="{x0 + K * ancho}" y2="{y}" stroke="#e5e7eb"/>')
        p_.append(texto_svg(x0 - 8, y + 4, coma(v), 11, GRIS, "end"))
    pts = []
    for i in range(K):
        x = x0 + i * ancho
        h = frec[i] * alto
        p_.append(f'<rect x="{x + 6}" y="{y0 - h}" width="{ancho - 12}" height="{h}" '
                  f'fill="{AZUL}" opacity="0.8"/>')
        p_.append(texto_svg(x + ancho / 2, y0 + 16, str(i + 1), 11, GRIS))
        pts.append(f"{x + ancho / 2},{y0 - geo[i] * alto}")
    p_.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{NARANJA}" '
              f'stroke-width="2.5"/>')
    for s in pts:
        cx, cy = s.split(",")
        p_.append(f'<circle cx="{cx}" cy="{cy}" r="3.5" fill="{NARANJA}"/>')
    p_.append(texto_svg(x0 + K * ancho / 2, y0 + 38, "número de intentos N", 12, TINTA))
    lx = x0 + 8 * ancho
    p_.append(f'<rect x="{lx}" y="70" width="14" height="14" fill="{AZUL}" opacity="0.8"/>')
    p_.append(texto_svg(lx + 22, 82, "fracción medida", 12, TINTA, "start"))
    p_.append(f'<line x1="{lx}" y1="104" x2="{lx + 14}" y2="104" stroke="{NARANJA}" '
              f'stroke-width="2.5"/>')
    p_.append(texto_svg(lx + 22, 108, f"geométrica (1 − p)ᶦ⁻¹ p con p = 1/media = {coma(p, 3)}",
                        12, TINTA, "start"))
    p_.append(texto_svg(lx, 132, f"media de N = {coma(sum(N) / R)}; la cota 1/p con "
                                 f"p = 2/(n(n−1)) da 28", 12, TINTA, "start"))
    svg_crudo("ej03_intentos.svg", W, H, p_)


def figura_costos():
    rng = random.Random(31)
    grafos = [("dos K₄ + 2", *dos_cliques(4, [(0, 4), (3, 7)])),
              ("dos K₅ + 1", *dos_cliques(5, [(0, 5)])),
              ("dos K₆ + 3", *dos_cliques(6, [(0, 6), (1, 7), (2, 8)])),
              ("azar n = 10", *multigrafo_azar(10, 25, random.Random(10))),
              ("azar n = 12", *multigrafo_azar(12, 30, random.Random(12)))]
    filas = [experimento_karger(g, n, E, rng, R=500) for g, n, E in grafos]
    series = [("cota (T + T′)/p con p = 2/(n(n−1))", "cota", ROJO),
              ("costo medido, verificando con flujos en cada intento", "costo", AZUL),
              ("costo medido, con λ calculado una sola vez", "una_vez", NARANJA),
              ("un solo cálculo con flujos (T′)", "Tp", GRIS)]
    W, H, x0, y0, alto = 780, 420, 80, 380, 250
    lmin, lmax = 2, 5                                 # escala log: 10^2 .. 10^5
    p_ = [texto_svg(20, 26, "Costo esperado del envoltorio con Karger (operaciones "
                            "elementales, escala logarítmica)", 14, TINTA, "start", "bold")]
    for e in range(lmin, lmax + 1):
        y = y0 - (e - lmin) / (lmax - lmin) * alto
        p_.append(f'<line x1="{x0}" y1="{y}" x2="{W - 20}" y2="{y}" stroke="#e5e7eb"/>')
        p_.append(texto_svg(x0 - 8, y + 4, f"10<tspan dy='-6' font-size='9'>{e}</tspan>", 12,
                            GRIS, "end"))
    grupo = (W - 20 - x0) / len(filas)
    ancho = (grupo - 30) / len(series)
    for g, f in enumerate(filas):
        gx = x0 + g * grupo + 15
        for s, (_, clave, color) in enumerate(series):
            v = f[clave]
            h = (math.log10(v) - lmin) / (lmax - lmin) * alto
            p_.append(f'<rect x="{gx + s * ancho}" y="{y0 - h}" width="{ancho - 3}" '
                      f'height="{h}" fill="{color}" opacity="0.85"/>')
        p_.append(texto_svg(gx + grupo / 2 - 15, y0 + 18, f["nombre"], 12, TINTA))
    for s, (etiqueta, _, color) in enumerate(series):
        y = 48 + s * 18
        p_.append(f'<rect x="{x0 + 330}" y="{y - 10}" width="12" height="12" fill="{color}"/>')
        p_.append(texto_svg(x0 + 350, y, etiqueta, 12, TINTA, "start"))
    svg_crudo("ej03_costos.svg", W, H, p_)


if __name__ == "__main__":
    figura_intentos()
    figura_costos()
    print("escritas ej03_intentos.svg y ej03_costos.svg")
