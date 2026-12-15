"""Ejercicio 1: genera figuras/ej01_arboles.svg y ej01_metodos.svg.

Uso:  python3 ej01_figuras.py
"""
import math

from ej01_ciclo5 import (ARISTAS, N, cover_k, cubrimiento_de_cover_k,
                         cubrimiento_emparejamiento, redondeo, relajacion)
from figuras_svg import AZUL, GRIS, NARANJA, ROJO, TINTA, VERDE, svg_crudo, texto_svg


def posiciones(registro):
    """Coordenadas (x, y) por nivel, con las hojas repartidas de izquierda a derecha."""
    hijos = {i: [] for i in range(len(registro))}
    for i, r in enumerate(registro):
        if r["padre"] is not None:
            hijos[r["padre"]].append(i)
    pos, siguiente = {}, [0]

    def colocar(i, nivel):
        if not hijos[i]:
            x = siguiente[0]
            siguiente[0] += 1
        else:
            xs = [colocar(h, nivel + 1) for h in hijos[i]]
            x = sum(xs) / len(xs)
        pos[i] = (x, nivel)
        return x

    colocar(0, 0)
    return pos


def dibujar_arbol(partes, registro, ox, oy, ancho, titulo):
    pos = posiciones(registro)
    hojas = max(x for x, _ in pos.values()) + 1
    dx = ancho / max(hojas, 1)
    paso_y = 100
    xy = lambda i: (ox + (pos[i][0] + 0.5) * dx, oy + 60 + pos[i][1] * paso_y)
    partes.append(texto_svg(ox + ancho / 2, oy + 16, titulo, 14, TINTA, "middle", "bold"))
    for i, r in enumerate(registro):
        if r["padre"] is not None:
            x1, y1 = xy(r["padre"])
            x2, y2 = xy(i)
            partes.append(f'<line x1="{x1}" y1="{y1 + 20}" x2="{x2}" y2="{y2 - 20}" '
                          f'stroke="#9ca3af" stroke-width="1.5"/>')
            partes.append(texto_svg((x1 + x2) / 2 + (-30 if x2 < x1 else 34), (y1 + y2) / 2,
                                    f"toma {r['etiqueta']}", 11, GRIS))
    for i, r in enumerate(registro):
        x, y = xy(i)
        col = VERDE if r["fin"] == "sí" else (ROJO if r["fin"] == "no" else AZUL)
        partes.append(f'<circle cx="{x}" cy="{y}" r="20" fill="white" stroke="{col}" stroke-width="2.2"/>')
        partes.append(texto_svg(x, y - 3, f"k = {r['k']}", 11, TINTA))
        partes.append(texto_svg(x, y + 11, f"{len(r['resto'])} ar.", 10, GRIS))
        if r["fin"]:
            partes.append(texto_svg(x, y + 36, r["fin"], 12, col, "middle", "bold"))
        elif r["arista"]:
            u, v = r["arista"]
            partes.append(texto_svg(x, y + 36, f"({u},{v})", 11, GRIS))
    return len(registro)


def figura_arboles():
    partes = []
    r2, r3 = [], []
    cover_k(ARISTAS, 2, r2)
    cover_k(ARISTAS, 3, r3)
    dibujar_arbol(partes, r2, 10, 0, 440, f"k = 2: {len(r2)} nodos, no hay cubrimiento")
    dibujar_arbol(partes, r3, 470, 0, 300, f"k = 3: {len(r3)} nodos, hay uno")
    partes.append(texto_svg(10, 432, "Cada nodo muestra k y las aristas que quedan. Debajo, la arista "
                                    "elegida para ramificar, o sí / no en las hojas.", 12, TINTA, "start"))
    svg_crudo("ej01_arboles.svg", 790, 445, partes)


def ciclo(partes, cx, cy, radio, titulo, elegidos, etiqueta_x=None, color=ROJO):
    partes.append(texto_svg(cx, cy - radio - 38, titulo, 13, TINTA, "middle", "bold"))
    p = lambda v: (cx + radio * math.sin(2 * math.pi * v / N), cy - radio * math.cos(2 * math.pi * v / N))
    for u, v in ARISTAS:
        (x1, y1), (x2, y2) = p(u), p(v)
        partes.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#9ca3af" stroke-width="2"/>')
    for v in range(N):
        x, y = p(v)
        dentro = v in elegidos
        partes.append(f'<circle cx="{x}" cy="{y}" r="17" fill="{color if dentro else "white"}" '
                      f'stroke="{TINTA}" stroke-width="1.8"/>')
        partes.append(texto_svg(x, y + 5, str(v), 14, "white" if dentro else TINTA, "middle", "bold"))
        if etiqueta_x:
            partes.append(texto_svg(x + (22 if x > cx else -22), y - 18 if y < cy else y + 28,
                                    etiqueta_x, 11, GRIS))


def figura_metodos():
    C, _ = cubrimiento_emparejamiento(ARISTAS)
    Ck, _ = cubrimiento_de_cover_k(ARISTAS, 3)
    _, x = relajacion(N, ARISTAS, [1] * N)
    R = redondeo(x)
    S = set(range(N)) - Ck
    partes = []
    ciclo(partes, 110, 150, 70, "Emparejamiento: 4", C)
    ciclo(partes, 330, 150, 70, "cover_k: 3 (óptimo)", Ck, color=VERDE)
    ciclo(partes, 550, 150, 70, "Redondeo de x = ½: 5", R, etiqueta_x="½")
    ciclo(partes, 770, 150, 70, "Independiente máximo: 2", S, color=NARANJA)
    partes.append(texto_svg(10, 262, "Vértice relleno = pertenece al conjunto. En los tres primeros es el "
                                    "cubrimiento; en el último, su complemento.", 12, TINTA, "start"))
    svg_crudo("ej01_metodos.svg", 880, 275, partes)


if __name__ == "__main__":
    figura_arboles()
    figura_metodos()
    print("escritas ej01_arboles.svg y ej01_metodos.svg")
