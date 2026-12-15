"""Ejercicio 5: genera figuras/ej05_escalera.svg, ej05_ajustada.svg y ej05_fases.svg.

Uso:  python3 ej05_figuras.py
"""
import math

from ej05_dinic_fases import AJUSTADA_P2, curva_grande, dinic_fases, escalera
from figuras_svg import AZUL, GRIS, NARANJA, ROJO, TINTA, VERDE, Lienzo, svg_crudo, texto_svg


def bipartito(p, ox, oy, L, R, E, M, camino=(), sep=70, alto=110, titulo=""):
    """X arriba, Y abajo. M en azul grueso; aristas de los caminos de aumento en naranja."""
    X = lambda i: (ox + i * sep, oy)
    Y = lambda i: (ox + i * sep, oy + alto)
    camino = set(camino)
    if titulo:
        p.append(texto_svg(ox - 20, oy - 34, titulo, 13, TINTA, "start", "bold"))
    for x, y in E:
        (a, b), (c, d) = X(x), Y(y)
        if (x, y) in M:
            estilo = f'stroke="{AZUL}" stroke-width="4"'
        elif (x, y) in camino:
            estilo = f'stroke="{NARANJA}" stroke-width="3" stroke-dasharray="7,4"'
        else:
            estilo = f'stroke="#cbd5e1" stroke-width="1.6"'
        p.append(f'<line x1="{a}" y1="{b}" x2="{c}" y2="{d}" {estilo}/>')
    usados_x, usados_y = {x for x, _ in M}, {y for _, y in M}
    for i in range(L):
        a, b = X(i)
        borde = AZUL if i in usados_x else NARANJA
        p.append(f'<circle cx="{a}" cy="{b}" r="15" fill="white" stroke="{borde}" stroke-width="2.2"/>')
        p.append(texto_svg(a, b + 5, f"x{i}", 12))
    for i in range(R):
        a, b = Y(i)
        borde = AZUL if i in usados_y else NARANJA
        p.append(f'<circle cx="{a}" cy="{b}" r="15" fill="white" stroke="{borde}" stroke-width="2.2"/>')
        p.append(texto_svg(a, b + 5, f"y{i}", 12))


def figura_escalera(m=5):
    E, orden = escalera(m)
    M, _ = dinic_fases(m, m, E, 1, orden)
    camino = [(i, i) for i in range(m)]
    p = [texto_svg(20, 26, f"Escalera con m = {m}, tras la fase 1: |M| = {m - 1}, |M*| = {m}",
                   14, TINTA, "start", "bold")]
    bipartito(p, 60, 70, m, m, E, M, camino, sep=95)
    p.append(texto_svg(20, 225, "Azul: M. Naranja punteado: el único camino de aumento, "
                                f"x0 y0 x1 … y{m - 1}, con j = {m - 1} aristas de M.",
                       12, TINTA, "start"))
    p.append(texto_svg(20, 245, f"Vértices con borde naranja: libres. |M| = {m - 1} = "
                                f"j/(j+1) · |M*|: la cota de (b) se alcanza.", 12, TINTA, "start"))
    svg_crudo("ej05_escalera.svg", 560, 262, p)


def figura_ajustada():
    L, R, E, orden = AJUSTADA_P2
    M1, _ = dinic_fases(L, R, E, 1, orden)
    M2, _ = dinic_fases(L, R, E, 2, orden)
    caminos1 = [(0, 1), (1, 4), (4, 0), (3, 4), (5, 1), (1, 3), (5, 2), (2, 5)]
    caminos2 = [(0, 1), (5, 2), (2, 5), (4, 0), (3, 4), (1, 3)]
    p = [texto_svg(20, 26, "Una instancia donde la cota se alcanza tras la fase 1 y tras la fase 2 "
                           "(|M*| = 6)", 14, TINTA, "start", "bold")]
    bipartito(p, 50, 100, L, R, E, M1, caminos1, sep=62,
              titulo="tras la fase 1: |M| = 3 = (1/2)·6, j = 1")
    bipartito(p, 470, 100, L, R, E, M2, caminos2, sep=62,
              titulo="tras la fase 2: |M| = 4 = (2/3)·6, j = 2")
    p.append(texto_svg(20, 262, "Fase 2: hay cuatro caminos de aumento con j = 1 (naranja, izquierda), "
                                "pero se tocan; el flujo bloqueante usa uno solo,", 12, TINTA, "start"))
    p.append(texto_svg(20, 280, "x5 y1 x1 y4, y bloquea a los demás. Quedan dos caminos disjuntos con "
                                "j = 2 que contienen las cuatro aristas de M (derecha).",
                       12, TINTA, "start"))
    svg_crudo("ej05_ajustada.svg", 840, 296, p)


def figura_fases():
    datos = curva_grande()
    P = len(datos)
    c = Lienzo(780, 400, (1, P), (0.4, 1.0), False, False, margen=(70, 30, 40, 55))
    c.ejes([(k, str(k)) for k in range(1, P + 1, 2)],
           [(v / 10, f"{v / 10:.1f}") for v in range(4, 11)], "fases p", "|M| / |M*|")
    c.linea([(p, r) for p, r, _ in datos], AZUL)
    for p, r, _ in datos:
        c.punto(p, r, AZUL, 3.5)
    c.linea([(p, p / (p + 1)) for p in range(1, P + 1)], ROJO)
    sin = [(p, math.ceil(p / 2) / (math.ceil(p / 2) + 1)) for p in range(1, P + 1)]
    c.linea(sin, GRIS, 2, "6,4")
    c.texto(10, 0.995, "medido: X e Y de 2000 vértices al azar", AZUL, dy=-8)
    c.texto(11.5, 0.955, "cota p/(p+1): Lema 3 + paridad", ROJO)
    c.texto(11.5, 0.80, "sin la paridad: ⌈p/2⌉/(⌈p/2⌉+1)", GRIS)
    c.texto(1.3, 0.47, "los dos coinciden en p = 1: 1/2", TINTA, tam=12)
    c.guardar("ej05_fases.svg")


if __name__ == "__main__":
    figura_escalera()
    figura_ajustada()
    figura_fases()
    print("escritas ej05_escalera.svg, ej05_ajustada.svg y ej05_fases.svg")
