"""Ejercicio 9: genera figuras/ej09_intercalada.svg.

Uso:  python3 ej09_figuras.py
"""
from ej09_mezcla import Cuenta, adversario, mezcla_optimizada
from figuras_svg import AZUL, GRIS, NARANJA, ROJO, TINTA, VERDE, svg_crudo, texto_svg


def nombre(v):
    return (f"a{v // 2 + 1}", AZUL) if v % 2 == 0 else (f"b{v // 2 + 1}", VERDE)


def figura_intercalada(n=5):
    (A, B), _ = adversario(n)
    c = Cuenta()
    salida = mezcla_optimizada(A, B, c)
    comparados = {frozenset(par) for par in c.pares}
    W, x0, paso, y = 780, 70, 66, 150
    X = lambda v: x0 + v * paso
    p = [texto_svg(x0 - 30, 30, f"Entrada del adversario, n = {n}: a1 &lt; b1 &lt; a2 &lt; … &lt; a{n} &lt; b{n}",
                   14, TINTA, "start", "bold")]
    for v in range(2 * n - 1):
        x1, x2 = X(v), X(v + 1)
        hecho = frozenset((v, v + 1)) in comparados
        alto = 46
        color = TINTA if hecho else ROJO
        guion = "" if hecho else ' stroke-dasharray="5 4"'
        p.append(f'<path d="M{x1},{y - 20} Q{(x1 + x2) / 2},{y - 20 - alto} {x2},{y - 20}" '
                 f'fill="none" stroke="{color}" stroke-width="2"{guion}/>')
    for v in range(2 * n):
        s, col = nombre(v)
        nunca = v == 2 * n - 2
        p.append(f'<circle cx="{X(v)}" cy="{y}" r="20" fill="{"#fef2f2" if nunca else "white"}" '
                 f'stroke="{ROJO if nunca else col}" stroke-width="2"/>')
        p.append(texto_svg(X(v), y + 5, s, 14, TINTA))
    p.append(texto_svg(x0 - 30, 60, f"arcos negros: los {c.c} pares de vecinos que compara la mezcla "
                                    "optimizada", 13, TINTA, "start"))
    p.append(texto_svg(x0 - 30, 80, f"arcos rojos: los 2 pares que no compara; a{n} no se compara con "
                                    "nada", 13, ROJO, "start"))
    def fila(yy, titulo, lista, marcar):
        p.append(texto_svg(x0 - 30, yy + 5, titulo, 13, TINTA, "start", "bold"))
        for k, v in enumerate(lista):
            s, col = nombre(v)
            xx = x0 + 120 + k * 56
            mal = k in marcar
            p.append(f'<rect x="{xx - 24}" y="{yy - 15}" width="48" height="30" rx="5" '
                     f'fill="{"#fef2f2" if mal else "white"}" stroke="{ROJO if mal else col}" '
                     f'stroke-width="1.6"/>')
            p.append(texto_svg(xx, yy + 5, s, 13, TINTA))
    correcta = sorted(A + B)
    malas = {k for k in range(2 * n) if salida[k] != correcta[k]}
    fila(225, "salida", salida, malas)
    fila(270, "correcta", correcta, set())
    svg_crudo("ej09_intercalada.svg", W, 300, p)


if __name__ == "__main__":
    figura_intercalada()
    print("escrita ej09_intercalada.svg")
