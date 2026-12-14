"""Ejercicio 9 (Parte II): genera figuras/ej09_distribucion.svg, ej09_entradas.svg y
ej09_adversario.svg a partir de figuras/ej09_datos.json, que escribe ej09_quickselect.py.

Uso:  python3 ej09_quickselect.py && python3 ej09_figuras.py
"""
import json
import os

from figuras_svg import (AZUL, GRIS, NARANJA, ROJO, TINTA, VERDE, Lienzo, ruta_figura,
                         svg_crudo, texto_svg)


def coma(x, d=1):
    return f"{x:.{d}f}".replace(".", ",")


def figura_distribucion(cs, hb):
    media = sum(cs) / len(cs)
    ancho_caja, x0, x1 = 0.1, 1.5, 8.0
    cajas = int(round((x1 - x0) / ancho_caja))
    cuenta = [0] * cajas
    for c in cs:
        cuenta[min(cajas - 1, int((c - x0) / ancho_caja))] += 1
    ymax = max(cuenta) * 1.12
    L = Lienzo(780, 380, (x0, x1), (0, ymax), False, False, margen=(70, 20, 40, 55))
    L.ejes([(v / 2, coma(v / 2)) for v in range(3, 17)],
           [(v, str(v)) for v in range(0, int(ymax), 100)],
           "comparaciones / n en una corrida (n = 10⁵, la mediana)", "corridas (de 10 000)")
    for i, c in enumerate(cuenta):
        if c:
            xa, xb = L.X(x0 + i * ancho_caja), L.X(x0 + (i + 1) * ancho_caja)
            L.partes.append(f'<rect x="{xa + 0.5:.1f}" y="{L.Y(c):.1f}" width="{xb - xa - 1:.1f}" '
                            f'height="{L.Y(0) - L.Y(c):.1f}" fill="{AZUL}" opacity="0.8"/>')
    for t, col, s in ((1, TINTA, f"media {coma(media, 2)}"), (1.2, NARANJA, "1,2 · media"),
                      (1.5, ROJO, "1,5 · media")):
        X = L.X(t * media)
        L.partes.append(f'<line x1="{X:.1f}" y1="{L.Y(0):.1f}" x2="{X:.1f}" y2="{L.Y(ymax * 0.93):.1f}" '
                        f'stroke="{col}" stroke-width="1.8" stroke-dasharray="5,4"/>')
        L.texto(t * media, ymax * 0.95, s, col, 12, "middle")
    X = L.X(4)
    L.partes.append(f'<line x1="{X:.1f}" y1="{L.Y(0):.1f}" x2="{X:.1f}" y2="{L.Y(ymax * 0.70):.1f}" '
                    f'stroke="{VERDE}" stroke-width="1.8"/>')
    L.texto(x1, ymax * 0.55, "línea verde: 4n, donde el híbrido cambia", VERDE, 12, "end",
            dy=62)
    peor = max(cs)
    L.texto(x1, ymax * 0.55, f"peor corrida: {coma(peor, 2)} = {coma(peor / media, 2)} · media",
            TINTA, 12, "end")
    L.texto(x1, ymax * 0.55, "Markov solo garantiza que a lo sumo", GRIS, 12, "end", dy=20)
    L.texto(x1, ymax * 0.55, "la mitad pase de 2 · media", GRIS, 12, "end", dy=36)
    L.guardar("ej09_distribucion.svg")


def figura_entradas(filas):
    nombres = list(filas)
    algos = [("qs", "quickselect", AZUL), ("mm", "mediana de las medianas", NARANJA),
             ("hb", "híbrido", VERDE)]
    W, H, x0, y0, alto = 780, 340, 70, 280, 220
    vmax = max(f[a] for f in filas.values() for a, _, _ in algos) * 1.1
    p = [texto_svg(20, 24, "Comparaciones / n con n = 10⁵ (media de 30 corridas para los "
                           "aleatorios)", 14, TINTA, "start", "bold")]
    for v in range(0, int(vmax) + 1, 2):
        y = y0 - v / vmax * alto
        p.append(f'<line x1="{x0}" y1="{y:.1f}" x2="{W - 20}" y2="{y:.1f}" stroke="#e5e7eb"/>')
        p.append(texto_svg(x0 - 8, y + 4, str(v), 12, TINTA, "end"))
    grupo = (W - x0 - 40) / len(nombres)
    for g, nombre in enumerate(nombres):
        gx = x0 + 20 + g * grupo
        for j, (a, _, col) in enumerate(algos):
            v = filas[nombre][a]
            x = gx + j * 62
            h = v / vmax * alto
            p.append(f'<rect x="{x}" y="{y0 - h:.1f}" width="52" height="{h:.1f}" fill="{col}"/>')
            p.append(texto_svg(x + 26, y0 - h - 6, coma(v, 2), 12))
        p.append(texto_svg(gx + 88, y0 + 20, nombre, 13))
    p.append(f'<line x1="{x0}" y1="{y0}" x2="{W - 20}" y2="{y0}" stroke="{TINTA}"/>')
    for j, (_, s, col) in enumerate(algos):
        x = x0 + 20 + j * 220
        p.append(f'<rect x="{x}" y="{H - 26}" width="14" height="14" fill="{col}"/>')
        p.append(texto_svg(x + 20, H - 14, s, 12, TINTA, "start"))
    svg_crudo("ej09_entradas.svg", W, H, p)


def figura_adversario(filas):
    ns = [f[0] for f in filas]
    L = Lienzo(780, 360, (ns[0] * 0.8, ns[-1] * 1.25), (1, 5000), True, True,
               margen=(70, 30, 30, 55))
    L.ejes([(n, str(n)) for n in ns],
           [(10 ** e, f"10<tspan dy='-6' font-size='9'>{e}</tspan>") for e in range(0, 4)],
           "n", "comparaciones / n")
    L.linea([(f[0], f[1]) for f in filas], ROJO)
    L.linea([(f[0], f[2]) for f in filas], VERDE)
    for f in filas:
        L.punto(f[0], f[1], ROJO)
        L.punto(f[0], f[2], VERDE)
    L.texto(ns[0], 2500, "quickselect con pivotes de adversario: crece como n",
            ROJO, 13, "start")
    L.texto(ns[1], filas[1][2], f"híbrido: a lo sumo {coma(max(f[2] for f in filas), 2)} n",
            VERDE, 13, "start", dy=-12)
    L.guardar("ej09_adversario.svg")


if __name__ == "__main__":
    with open(ruta_figura("ej09_datos.json")) as f:
        datos = json.load(f)
    figura_distribucion(datos["a"], datos["hibrido"])
    figura_entradas(datos["c"])
    figura_adversario(datos["adversario"])
    print("escritas ej09_distribucion.svg, ej09_entradas.svg y ej09_adversario.svg")
