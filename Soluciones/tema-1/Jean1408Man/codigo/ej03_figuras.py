"""Ejercicio 3: genera figuras/ej03_pilas.svg y figuras/ej03_fallos.svg.

Uso:  python3 ej03_figuras.py
"""
from ej03_pila_minimo import (GENERADORES, PilaMinimo, PilaMinimoCompacta,
                              PilaMinimoConError, tasa_de_fallos)
from figuras_svg import AZUL, GRIS, NARANJA, TINTA, VERDE, ROJO, ruta_figura


def svg(nombre, W, H, partes):
    with open(ruta_figura(nombre), "w") as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
                f'viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif">\n'
                f'<rect width="100%" height="100%" fill="white"/>\n' + "\n".join(partes)
                + "\n</svg>\n")


def caja(p, x, y, w, h, texto, relleno, borde, color=TINTA, tam=15):
    p.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{relleno}" '
             f'stroke="{borde}" stroke-width="1.5"/>')
    p.append(f'<text x="{x + w / 2}" y="{y + h / 2 + 5}" font-size="{tam}" '
             f'text-anchor="middle" fill="{color}">{texto}</text>')


def texto(p, x, y, s, tam=13, color=TINTA, ancla="middle", peso="normal"):
    p.append(f'<text x="{x}" y="{y}" font-size="{tam}" fill="{color}" '
             f'text-anchor="{ancla}" font-weight="{peso}">{s}</text>')


def figura_pilas():
    datos = [5, 3, 7, 3, 2, 8]
    p, q = PilaMinimo(), PilaMinimoCompacta()
    for x in datos:
        p.apilar(x); q.apilar(x)
    pares, P, M = p.valores(), q.P.lista(), q.M.lista()
    W, H, alto, base = 860, 420, 44, 360
    partes = []
    # Diseño 1: pares (valor, mínimo)
    x0 = 70
    texto(partes, 20, 34, "Diseño 1: cada nodo guarda (valor, mínimo hasta él)", 14,
          AZUL, "start", "bold")
    texto(partes, x0 + 45, base + 28, "valor", 12, GRIS)
    texto(partes, x0 + 125, base + 28, "mínimo", 12, GRIS)
    for k, (v, m) in enumerate(pares):
        y = base - (k + 1) * alto
        caja(partes, x0, y, 90, alto - 4, v, "#eff6ff", AZUL)
        caja(partes, x0 + 90, y, 70, alto - 4, m, "#fff7ed" if k == len(pares) - 1 else "white",
             NARANJA)
    texto(partes, x0 + 175, base - len(pares) * alto + 24, "← tope: minimo() = 2", 13,
          NARANJA, "start", "bold")
    # Diseño 2: P y M
    x1 = 500
    texto(partes, x1 - 20, 34, "Diseño 2: pila P y pila de récords M", 14, VERDE, "start",
          "bold")
    texto(partes, x1 + 45, base + 28, "P", 13, GRIS)
    texto(partes, x1 + 205, base + 28, "M", 13, GRIS)
    alturas = {}
    for k, v in enumerate(P):
        y = base - (k + 1) * alto
        caja(partes, x1, y, 90, alto - 4, v, "#f0fdf4", VERDE)
        alturas[k] = y
    j = 0
    for k, v in enumerate(P):                 # unir cada récord con su copia en M
        if j < len(M) and v == M[j] and (j == 0 or v <= M[j - 1]):
            yM = base - (j + 1) * alto
            partes.append(f'<line x1="{x1 + 92}" y1="{alturas[k] + 20}" x2="{x1 + 158}" '
                          f'y2="{yM + 20}" stroke="{GRIS}" stroke-dasharray="4 3"/>')
            caja(partes, x1 + 160, yM, 90, alto - 4, v,
                 "#fff7ed" if j == len(M) - 1 else "white", NARANJA)
            j += 1
    texto(partes, x1 + 260, base - len(M) * alto + 24, "← minimo()", 13, NARANJA,
          "start", "bold")
    texto(partes, W / 2, 62, "después de apilar 5, 3, 7, 3, 2, 8", 13, GRIS)
    svg("ej03_pilas.svg", W, H, partes)


def figura_fallos():
    nombres = list(GENERADORES)
    tasas = [100 * tasa_de_fallos(PilaMinimoConError, GENERADORES[n]) for n in nombres]
    W, H, x0, y0, ancho_max = 760, 230, 250, 40, 440
    partes = []
    texto(partes, x0, 24, "Secuencias de 30 operaciones que atrapan la versión con &lt;",
          13, TINTA, "start", "bold")
    for k, (n, t) in enumerate(zip(nombres, tasas)):
        y = y0 + k * 55
        texto(partes, x0 - 12, y + 24, n, 13, TINTA, "end")
        partes.append(f'<rect x="{x0}" y="{y + 6}" width="{max(2, ancho_max * t / 100)}" '
                      f'height="28" fill="{ROJO if t else GRIS}"/>')
        texto(partes, x0 + max(2, ancho_max * t / 100) + 8, y + 26, f"{t:.1f} %".replace(".", ","),
              13, TINTA, "start")
    partes.append(f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y0 + 165}" stroke="{TINTA}"/>')
    svg("ej03_fallos.svg", W, H, partes)


if __name__ == "__main__":
    figura_pilas()
    figura_fallos()
    print("escritas ej03_pilas.svg y ej03_fallos.svg")
