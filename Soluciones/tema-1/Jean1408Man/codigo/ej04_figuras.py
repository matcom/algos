"""Ejercicio 4: genera figuras/ej04_cinta.svg, ej04_potencial.svg y ej04_total.svg.

Uso:  python3 ej04_figuras.py
"""
import math

from ej04_contador_turing import (MAQUINA_LSB, Cinta, contar_lsb, contar_msb, correr,
                                  potencial)
from figuras_svg import AZUL, GRIS, NARANJA, TINTA, VERDE, Lienzo, potencias, ruta_figura


def figura_cinta():
    """La cinta antes y después de 1011 + 1, con el recorrido del cabezal."""
    reg = []
    c = Cinta("1011")
    antes = {p: Cinta("1011").leer(p) for p in range(-4, 2)}
    correr(MAQUINA_LSB, c, 0, "acarreo", reg)
    despues = {p: c.leer(p) for p in range(-4, 2)}
    W, H, celda, x0 = 760, 330, 64, 150
    X = lambda p: x0 + (p + 4) * celda
    partes = []

    def fila(y, cont, titulo, marcar=()):
        partes.append(f'<text x="20" y="{y + 30}" font-size="14" fill="{TINTA}">{titulo}</text>')
        for p in range(-4, 2):
            s = cont[p]
            relleno = "#fff7ed" if p in marcar else ("white" if s == "_" else "#eff6ff")
            borde = NARANJA if p in marcar else (GRIS if s == "_" else AZUL)
            partes.append(f'<rect x="{X(p) + 3}" y="{y + 6}" width="{celda - 6}" height="40" '
                          f'rx="5" fill="{relleno}" stroke="{borde}" stroke-width="1.5"/>')
            partes.append(f'<text x="{X(p) + celda / 2}" y="{y + 32}" font-size="17" '
                          f'text-anchor="middle" fill="{TINTA}">{"⊔" if s == "_" else s}</text>')

    for p in range(-4, 2):
        partes.append(f'<text x="{X(p) + celda / 2}" y="22" font-size="11" text-anchor="middle" '
                      f'fill="{GRIS}">{p}</text>')
    fila(30, antes, "antes: 1011")
    fila(235, despues, "después: 1100", marcar=(0, -1, -2))
    # recorrido del cabezal entre las dos filas
    y = 105
    pos = [p for p, _, _ in reg] + [0]
    for k in range(len(pos) - 1):
        a, b = pos[k], pos[k + 1]
        yy = y - 10 + k * 20
        color = NARANJA if k < 3 else VERDE
        x1, x2 = X(a) + celda / 2, X(b) + celda / 2
        x2 += -8 if x2 > x1 else 8
        partes.append(f'<line x1="{x1}" y1="{yy}" x2="{x2}" y2="{yy}" stroke="{color}" '
                      f'stroke-width="2.5" marker-end="url(#f{color[1:]})"/>')
        partes.append(f'<circle cx="{x1}" cy="{yy}" r="3" fill="{color}"/>')
        partes.append(f'<text x="{min(x1, x2) - 14}" y="{yy + 4}" font-size="11" '
                      f'fill="{color}" text-anchor="end">paso {k + 1}</text>')
    partes.insert(0, "".join(
        f'<defs><marker id="f{c[1:]}" markerWidth="8" markerHeight="8" refX="7" refY="4" '
        f'orient="auto"><path d="M0,0 L8,4 L0,8 z" fill="{c}"/></marker></defs>'
        for c in (NARANJA, VERDE)))
    partes.append(f'<text x="{X(1) + celda + 5}" y="{y + 15}" font-size="13" fill="{NARANJA}">'
                  f'acarreo: t + 1 = 3 pasos (1 a 3)</text>')
    partes.append(f'<text x="{X(1) + celda + 5}" y="{y + 75}" font-size="13" fill="{VERDE}">'
                  f'regreso: t + 1 = 3 pasos (4 a 6)</text>')
    with open(ruta_figura("ej04_cinta.svg"), "w") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
                f'viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">\n'
                f'<rect width="100%" height="100%" fill="white"/>\n' + "\n".join(partes)
                + "\n</svg>\n")


def figura_potencial(m=64):
    cinta = Cinta("0")
    costos, phis = [], [potencial(cinta)]
    for _ in range(m):
        pasos, _ = correr(MAQUINA_LSB, cinta, 0, "acarreo")
        costos.append(pasos)
        phis.append(potencial(cinta))
    L = Lienzo(780, 380, (-1, m), (0, 16.5), False, False)
    L.ejes([(v, str(v)) for v in range(0, m + 1, 8)], [(v, str(v)) for v in range(0, 17, 4)],
           "incremento número x (se suma 1 a x)", "pasos")
    for x, c in enumerate(costos):
        L.linea([(x, 0), (x, c)], AZUL, 5)
    pts = []
    for x in range(m + 1):
        pts += [(x - 0.5, phis[x]), (x + 0.5, phis[x])]
    L.linea(pts, NARANJA, 2)
    L.linea([(-1, 4), (m, 4)], VERDE, 2, "6 4")
    L.texto(0, 15.2, "barras: pasos reales 2t(x) + 2", AZUL, 13, peso="bold")
    L.texto(22, 15.2, "escalera: Φ = 2 · (unos) después de cada incremento", NARANJA, 13,
            peso="bold")
    L.texto(0, 14.0, "línea discontinua: costo amortizado = 4", VERDE, 13, peso="bold")
    L.guardar("ej04_potencial.svg")


def figura_total():
    ms = [2 ** (k / 2) for k in range(2, 35)]
    ms = sorted({int(m) for m in ms})
    lsb, msb = [], []
    for m in ms:
        lsb.append((m, sum(contar_lsb(m, vigilar=False)) / m))
        msb.append((m, sum(contar_msb(m)) / m))
    L = Lienzo(760, 380, (2, 1.4e5), (0, 36), True, False)
    L.ejes(potencias(1, 5), [(v, str(v)) for v in range(0, 37, 6)],
           "número de incrementos m (desde 0)", "pasos por incremento (total / m)")
    L.linea([(2, 4), (1.4e5, 4)], GRIS, 1.5, "6 4")
    L.linea(lsb, AZUL, 3)
    L.linea(msb, NARANJA, 3)
    L.texto(150, 6.5, "cabezal en el LSB: tiende a 4 (amortizado O(1))", AZUL, 13, peso="bold")
    L.texto(30, 22, "cabezal en el MSB: ≈ 2 log₂ m", NARANJA, 13, peso="bold")
    L.guardar("ej04_total.svg")


if __name__ == "__main__":
    figura_cinta()
    figura_potencial()
    figura_total()
    print("escritas ej04_cinta.svg, ej04_potencial.svg y ej04_total.svg")
