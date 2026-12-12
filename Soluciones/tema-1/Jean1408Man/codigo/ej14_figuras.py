"""Ejercicio 14: genera figuras/ej14_rotado.svg y ej14_arbol.svg.

Uso:  python3 ej14_figuras.py
"""
from ej14_rotado import rotacion
from figuras_svg import AZUL, GRIS, NARANJA, ROJO, TINTA, VERDE, svg_crudo, texto_svg


def figura_rotado():
    A = [15, 18, 22, 3, 5, 9, 11, 13]
    n, k = len(A), 3
    W, H, x0, y0, ancho, alto = 780, 330, 40, 270, 58, 9
    p = [texto_svg(x0, 26, f"A = {A}: dos tramos crecientes; el mínimo está donde empieza el segundo",
                   14, TINTA, "start", "bold")]
    for i, v in enumerate(A):
        x = x0 + i * ancho
        col = NARANJA if i == k else (ROJO if i < k else AZUL)
        p.append(f'<rect x="{x + 12}" y="{y0 - v * alto}" width="{ancho - 24}" height="{v * alto}" '
                 f'fill="{col}" opacity="0.85"/>')
        p.append(texto_svg(x + ancho / 2, y0 - v * alto - 6, str(v), 12, TINTA))
        p.append(texto_svg(x + ancho / 2, y0 + 18, str(i), 12, GRIS))
    pasos = []
    lo, hi = 0, n - 1
    while lo < hi:
        m = (lo + hi) // 2
        r = A[m] > A[hi]
        pasos.append((lo, hi, m, r))
        lo, hi = (m + 1, hi) if r else (lo, m)
    tx = x0 + n * ancho + 60
    p.append(texto_svg(tx - 30, 70, "rojo: A[i] > A[n−1] (i &lt; k)", 12, ROJO, "start"))
    p.append(texto_svg(tx - 30, 90, "azul: A[i] ≤ A[n−1] (i ≥ k)", 12, AZUL, "start"))
    for t, (a, b, m, r) in enumerate(pasos):
        p.append(texto_svg(tx - 30, 130 + t * 22, f"[{a}, {b}], m = {m}: "
                                                 f"{A[m]} {'&gt;' if r else '≤'} {A[b]}", 12, TINTA,
                           "start"))
    p.append(texto_svg(tx - 30, 130 + len(pasos) * 22, f"k = {lo}, con {len(pasos)} = ⌈log₂ 8⌉ "
                                                       "comparaciones", 12, NARANJA, "start", "bold"))
    svg_crudo("ej14_rotado.svg", W, H, p)


def figura_arbol(n=4):
    """El árbol de decisión que recorre el algoritmo para n = 4: 4 hojas, profundidad 2."""
    p = [texto_svg(20, 26, f"Árbol de decisión del algoritmo para n = {n}: una hoja por rotación",
                   14, TINTA, "start", "bold")]

    def nodo(lo, hi, x, y, dx):
        if lo == hi:
            ejemplo = rotacion(n, lo)
            p.append(f'<rect x="{x - 62}" y="{y - 16}" width="124" height="44" rx="6" '
                     f'fill="#fff7ed" stroke="{NARANJA}" stroke-width="1.6"/>')
            p.append(texto_svg(x, y + 2, f"k = {lo}", 13, NARANJA, "middle", "bold"))
            p.append(texto_svg(x, y + 20, str(ejemplo), 11, GRIS))
            return
        m = (lo + hi) // 2
        p.append(f'<rect x="{x - 70}" y="{y - 16}" width="140" height="30" rx="6" fill="#eff6ff" '
                 f'stroke="{AZUL}" stroke-width="1.6"/>')
        p.append(texto_svg(x, y + 4, f"¿A[{m}] > A[{hi}]?", 13))
        for (a, b), sx, etiqueta in (((m + 1, hi), 1, "sí"), ((lo, m), -1, "no")):
            cx, cy = x + sx * dx, y + 90
            p.append(f'<line x1="{x}" y1="{y + 14}" x2="{cx}" y2="{cy - 16}" stroke="#9ca3af" '
                     f'stroke-width="1.5"/>')
            p.append(texto_svg((x + cx) / 2 + sx * 14, (y + cy) / 2, etiqueta, 12,
                               VERDE if etiqueta == "sí" else ROJO))
            nodo(a, b, cx, cy, dx / 2)

    nodo(0, n - 1, 390, 70, 190)
    p.append(texto_svg(20, 300, "Cuatro rotaciones con respuestas distintas necesitan cuatro hojas, "
                                "y un árbol binario con cuatro hojas tiene profundidad al menos 2.",
                       12, TINTA, "start"))
    svg_crudo("ej14_arbol.svg", 780, 315, p)


if __name__ == "__main__":
    figura_rotado()
    figura_arbol()
    print("escritas ej14_rotado.svg y ej14_arbol.svg")
