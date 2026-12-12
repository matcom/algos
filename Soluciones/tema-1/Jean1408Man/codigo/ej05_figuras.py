"""Ejercicio 5: genera figuras/ej05_rho.svg, ej05_iteraciones.svg y ej05_fallos.svg.

Uso:  python3 ej05_figuras.py
"""
import math

from ej05_floyd import construir, floyd, menor_multiplo, posicion, tasa_de_fallos
from figuras_svg import (AZUL, GRIS, NARANJA, ROJO, TINTA, VERDE, Lienzo, barras_horizontales,
                         svg_crudo, texto_svg)


def figura_rho(mu=3, lam=5):
    """La lista en forma de rho, con las posiciones de los punteros en cada iteración."""
    W, H, r = 780, 330, 22
    pos = {}
    for k in range(mu):
        pos[k] = (60 + k * 90, 170)
    cx, cy, R = 60 + mu * 90 + 95, 170, 105
    for k in range(lam):
        ang = math.pi + 2 * math.pi * k / lam
        pos[mu + k] = (cx + R * math.cos(ang), cy - R * math.sin(ang))
    p = ['<defs><marker id="fl" markerWidth="8" markerHeight="8" refX="7" refY="4" '
         'orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="#374151"/></marker></defs>']
    n = mu + lam
    for k in range(n):
        a = pos[k]
        b = pos[k + 1] if k + 1 < n else pos[mu]
        dx, dy = b[0] - a[0], b[1] - a[1]
        d = math.hypot(dx, dy)
        p.append(f'<line x1="{a[0] + dx / d * r:.1f}" y1="{a[1] + dy / d * r:.1f}" '
                 f'x2="{b[0] - dx / d * (r + 3):.1f}" y2="{b[1] - dy / d * (r + 3):.1f}" '
                 f'stroke="#374151" stroke-width="1.6" marker-end="url(#fl)"/>')
    encuentro = menor_multiplo(lam, mu)
    final = posicion(encuentro, mu, lam)
    for k in range(n):
        x, y = pos[k]
        relleno = "#fff7ed" if k == final else ("#eff6ff" if k < mu else "#f0fdf4")
        borde = NARANJA if k == final else (AZUL if k < mu else VERDE)
        p.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{relleno}" stroke="{borde}" '
                 f'stroke-width="2"/>')
        p.append(texto_svg(x, y + 5, f"x{k}" if k < 10 else str(k), 14))
    p.append(texto_svg(60 + (mu - 1) * 45, 230, f"cola: μ = {mu} nodos", 13, AZUL))
    p.append(texto_svg(cx, cy + 4, f"ciclo: λ = {lam}", 13, VERDE))
    # tabla de posiciones a la derecha
    tx = cx + R + 70
    p.append(texto_svg(tx, 40, "i", 13, TINTA, "middle", "bold"))
    p.append(texto_svg(tx + 60, 40, "lento", 13, AZUL, "middle", "bold"))
    p.append(texto_svg(tx + 130, 40, "rápido", 13, ROJO, "middle", "bold"))
    for i in range(encuentro + 1):
        y = 66 + i * 26
        col = NARANJA if i == encuentro else TINTA
        p.append(texto_svg(tx, y, str(i), 13, col))
        p.append(texto_svg(tx + 60, y, f"x{posicion(i, mu, lam)}", 13, col))
        p.append(texto_svg(tx + 130, y, f"x{posicion(2 * i, mu, lam)}", 13, col))
    p.append(texto_svg(tx + 65, 66 + (encuentro + 1) * 26 + 6,
                       f"se encuentran en x{final} (i = {encuentro})", 13, NARANJA))
    svg_crudo("ej05_rho.svg", W, H, p)


def figura_iteraciones(lam=10, mu_max=40):
    L = Lienzo(760, 360, (0, mu_max), (0, mu_max + lam + 2), False, False)
    L.ejes([(v, str(v)) for v in range(0, mu_max + 1, 5)],
           [(v, str(v)) for v in range(0, mu_max + lam + 3, 10)],
           f"largo de la cola μ (con ciclo de largo λ = {lam})", "iteraciones")
    L.linea([(0, lam), (mu_max, mu_max + lam)], GRIS, 2, "6 4")
    L.linea([(0, 0), (mu_max, mu_max)], GRIS, 1.5, "2 4")
    pts = [(mu, floyd(construir(mu, lam))[1]) for mu in range(mu_max + 1)]
    for x, y in pts:
        L.punto(x, y, AZUL, 4)
    L.texto(2, mu_max + lam - 2, "cota μ + λ", GRIS, 13, peso="bold")
    L.texto(24, 15, "recta μ (nunca menos de μ)", GRIS, 13, peso="bold")
    L.texto(2, mu_max + lam - 7, "puntos: el menor múltiplo de λ que es ≥ max(μ, 1)",
            AZUL, 13, peso="bold")
    L.guardar("ej05_iteraciones.svg")


def figura_fallos():
    filas = tasa_de_fallos()
    barras_horizontales("ej05_fallos.svg",
                        "Listas que atrapan la guarda sin «rapido is not None»",
                        [f for f, _, _ in filas], [m for _, _, m in filas], ancho_etiq=270)


if __name__ == "__main__":
    figura_rho()
    figura_iteraciones()
    figura_fallos()
    print("escritas ej05_rho.svg, ej05_iteraciones.svg y ej05_fallos.svg")
