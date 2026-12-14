"""Ejercicio 6: genera figuras/ej06_contraejemplo.svg y ej06_iguales.svg.

Uso:  python3 ej06_figuras.py
"""
from ej06_plazos import factible
from figuras_svg import AZUL, GRIS, NARANJA, ROJO, TINTA, VERDE, svg_crudo, texto_svg

ESC = 90          # píxeles por unidad de tiempo
X0 = 170


def eje(p, y, hasta):
    p.append(f'<line x1="{X0}" y1="{y}" x2="{X0 + hasta * ESC}" y2="{y}" stroke="{GRIS}"/>')
    for k in range(hasta + 1):
        p.append(f'<line x1="{X0 + k * ESC}" y1="{y - 4}" x2="{X0 + k * ESC}" y2="{y + 4}" '
                 f'stroke="{GRIS}"/>')
        p.append(texto_svg(X0 + k * ESC, y + 18, str(k), 11, GRIS))


def bloque(p, ini, dur, y, etiqueta, color):
    p.append(f'<rect x="{X0 + ini * ESC + 1}" y="{y}" width="{dur * ESC - 2}" height="30" rx="4" '
             f'fill="{color}" opacity="0.85"/>')
    p.append(texto_svg(X0 + (ini + dur / 2) * ESC, y + 20, etiqueta, 13, "white", "middle", "bold"))


def figura_contraejemplo():
    t = {"x": 1, "y": 1, "z": 2}
    d = {"x": 1, "y": 2, "z": 2}
    idx = {"x": 0, "y": 1, "z": 2}
    tl, dl = [t[k] for k in "xyz"], [d[k] for k in "xyz"]
    color = {"x": AZUL, "y": AZUL, "z": NARANJA}
    filas = [("A = {z}", "z"), ("B = {x, y}", "xy"), ("A + x", "xz"), ("A + y", "yz")]
    W, H = 640, 80 + 62 * len(filas) + 60
    p = [texto_svg(20, 26, "x: t = 1, d = 1  ·  y: t = 1, d = 2  ·  z: t = 2, d = 2", 14, TINTA,
                   "start", "bold")]
    for f, (nombre, tareas) in enumerate(filas):
        y = 60 + f * 62
        orden = sorted(tareas, key=lambda k: d[k])
        ok = factible([idx[k] for k in tareas], tl, dl)
        p.append(texto_svg(20, y + 20, nombre, 13, TINTA, "start", "bold"))
        p.append(texto_svg(100, y + 20, "a tiempo" if ok else "tarde", 12, VERDE if ok else ROJO,
                           "start"))
        ini = 0
        for k in orden:
            tarde = ini + t[k] > d[k]
            bloque(p, ini, t[k], y, f"{k} (d = {d[k]})", ROJO if tarde else color[k])
            ini += t[k]
        p.append(f'<line x1="{X0 + 2 * ESC}" y1="{y - 6}" x2="{X0 + 2 * ESC}" y2="{y + 36}" '
                 f'stroke="{ROJO}" stroke-dasharray="4 3" stroke-width="1.5"/>')
    eje(p, 60 + len(filas) * 62, 4)
    p.append(texto_svg(20, H - 14, "La línea roja es el plazo 2. A ∪ {x} y A ∪ {y} duran 3: "
                                   "alguna tarea termina después de 2.", 12, TINTA, "start"))
    svg_crudo("ej06_contraejemplo.svg", W, H, p)


def figura_iguales():
    tt, plazos = 3, [4, 8, 10]
    W, H = 1180, 268
    esc = 100
    x0 = 60
    p = [texto_svg(20, 26, f"Duración t = {tt} y plazos {plazos}: con el plazo más cercano, la "
                           "k-ésima tarea termina en k·t", 14, TINTA, "start", "bold")]
    y = 80
    for k, dk in enumerate(plazos):
        x = x0 + k * tt * esc
        p.append(f'<rect x="{x + 1}" y="{y}" width="{tt * esc - 2}" height="34" rx="4" '
                 f'fill="{AZUL}" opacity="0.85"/>')
        p.append(texto_svg(x + tt * esc / 2, y + 22, f"tarea {k + 1}: d = {dk}", 13, "white",
                           "middle", "bold"))
        xd = x0 + dk * esc
        p.append(f'<line x1="{xd}" y1="{y - 14}" x2="{xd}" y2="{y + 48}" stroke="{ROJO}" '
                 f'stroke-width="2"/>')
        p.append(texto_svg(xd, y - 20, f"d = {dk}", 12, ROJO))
        xf = x0 + (dk // tt) * tt * esc
        p.append(f'<path d="M {xd} {y + 60} Q {(xd + xf) / 2} {y + 84} {xf} {y + 60}" fill="none" '
                 f'stroke="{NARANJA}" stroke-width="1.5"/>')
        p.append(texto_svg((xd + xf) / 2, y + 96, f"⌊{dk}/{tt}⌋ = {dk // tt}, vale como {dk // tt * tt}", 12, NARANJA))
    yy = y + 120
    p.append(f'<line x1="{x0}" y1="{yy}" x2="{x0 + 11 * esc}" y2="{yy}" stroke="{GRIS}"/>')
    for k in range(12):
        p.append(f'<line x1="{x0 + k * esc}" y1="{yy - 4}" x2="{x0 + k * esc}" y2="{yy + 4}" '
                 f'stroke="{GRIS}"/>')
        p.append(texto_svg(x0 + k * esc, yy + 18, str(k), 11, TINTA if k % tt == 0 else GRIS,
                           "middle", "bold" if k % tt == 0 else "normal"))
    p.append(texto_svg(20, H - 12, "Las tareas solo terminan en múltiplos de t, así que un plazo d "
                                   "vale lo mismo que ⌊d/t⌋·t: es el problema de tareas unitarias "
                                   "con plazos ⌊d/t⌋.", 12, TINTA, "start"))
    svg_crudo("ej06_iguales.svg", W, H, p)


if __name__ == "__main__":
    figura_contraejemplo()
    figura_iguales()
    print("escritas ej06_contraejemplo.svg y ej06_iguales.svg")
