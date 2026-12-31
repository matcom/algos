"""Ejercicio 11 (tema 3, clase 2): ventanas de 2 × 2 en lugar de 2 × 3.

- Reconstrucción de las funciones del capítulo: configuraciones '#' + cinta con el estado delante de la celda leída + '#',
  sucesores, ventanas legales de ancho `largo` y filas de abajo que pasan todas las ventanas.
- Máquina del ejemplo (solo movidas a la derecha): con largo 2 la fila de la §4 sigue dejando pasar solo sus sucesoras,
  y en todas las filas de arriba de 5 celdas pasa lo mismo.
- Máquina de dos estados con una movida a la izquierda: filas de abajo que pasan todas las ventanas de 2 × 2 sin ser
  sucesoras; con 2 × 3 no aparece ninguna.
"""
import builtins
import itertools
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

_SALIDA = []


def print(*a, **k):
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


def guardar_salida():
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")


OUT = os.path.dirname(os.path.abspath(__file__))
# Paleta: azul = estado, naranja = celdas que cambian, verde = ventana legal / sucesora, rojo = fila falsa, gris = resto.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"

CINTA = ("0", "1", "_")
BORDE = "#"


def sucesores(c, delta, estados):
    """Filas sucesoras de la configuración c. Una configuración sin movidas se repite (como en el capítulo).
    Una movida que saldría de la cinta no se hace."""
    j = next(i for i, s in enumerate(c) if s in estados)
    q, a = c[j], c[j + 1]
    movs = delta.get((q, a), [])
    if not movs:
        return [c]
    res = []
    for q2, b, d in movs:
        f = list(c)
        if d == +1:
            if c[j + 2] == BORDE:
                continue
            f[j], f[j + 1] = b, q2
        else:
            if c[j - 1] == BORDE:
                continue
            f[j - 1], f[j], f[j + 1] = q2, c[j - 1], b
        res.append(tuple(f))
    return res


def configuraciones(celdas, estados):
    for cinta in itertools.product(CINTA, repeat=celdas):
        for p in range(celdas):
            for q in estados:
                yield (BORDE,) + cinta[:p] + (q,) + cinta[p:] + (BORDE,)


def ventanas_legales(delta, estados, celdas=6, largo=3):
    S = set()
    for c in configuraciones(celdas, estados):
        for c2 in sucesores(c, delta, estados):
            for j in range(len(c) - largo + 1):
                S.add((c[j:j + largo], c2[j:j + largo]))
    return S


def pasan(arriba, legales, largo, simbolos):
    """Todas las filas de abajo (sobre todos los símbolos) cuyas ventanas son legales: búsqueda columna por columna."""
    n = len(arriba)
    res = []

    def ir(pref):
        if len(pref) == n:
            res.append(tuple(pref))
            return
        for s in simbolos:
            p2 = pref + [s]
            if len(p2) >= largo:
                j = len(p2) - largo
                if (arriba[j:j + largo], tuple(p2[j:j + largo])) not in legales:
                    continue
            ir(p2)
    ir([])
    return res


def fila(c):
    return " ".join(c)


def resumen(delta, estados, largo, celdas_arriba, legales):
    """Filas de arriba con alguna fila falsa que pasa, y el total de filas falsas."""
    simbolos = list(estados) + list(CINTA) + [BORDE]
    con_falsas = falsas = total = 0
    ejemplos = []
    for arriba in configuraciones(celdas_arriba, estados):
        suc = set(sucesores(arriba, delta, estados))
        p = pasan(arriba, legales, largo, simbolos)
        malas = [b for b in p if b not in suc]
        faltan = [s for s in suc if s not in p]
        assert not faltan                     # las sucesoras siempre pasan
        total += 1
        if malas:
            con_falsas += 1
            falsas += len(malas)
            ejemplos.append((arriba, malas))
    return total, con_falsas, falsas, ejemplos


def dibuja_filas(ax, y, c, cambia=(), color_fila="white", etiqueta=""):
    for i, s in enumerate(c):
        col = "#dbe7fb" if s.startswith("q") else ("#fde9cf" if i in cambia else color_fila)
        ax.add_patch(plt.Rectangle((i, y), 1, 1, facecolor=col, edgecolor="black", lw=1))
        ax.text(i + .5, y + .5, s, ha="center", va="center", fontsize=11)
    ax.text(-.3, y + .5, etiqueta, ha="right", va="center", fontsize=9)


def fig1(arriba, buena, falsa, legales2, legales3):
    fig, axs = plt.subplots(1, 2, figsize=(11, 3.4))
    for ax, abajo, titulo in ((axs[0], buena, "sucesora real"), (axs[1], falsa, "fila falsa")):
        n = len(arriba)
        dibuja_filas(ax, 1.3, arriba, etiqueta="arriba")
        cambia = [i for i in range(n) if arriba[i] != abajo[i]]
        dibuja_filas(ax, 0, abajo, cambia=cambia, etiqueta="abajo")
        for j in range(n - 1):
            ok = (arriba[j:j + 2], abajo[j:j + 2]) in legales2
            ax.plot([j + .5, j + 1.5], [-.35 - .18 * (j % 2)] * 2, color=VERDE if ok else ROJO, lw=3)
        for j in range(n - 2):
            ok = (arriba[j:j + 3], abajo[j:j + 3]) in legales3
            ax.plot([j + .5, j + 2.5], [2.65 + .18 * (j % 2)] * 2, color=VERDE if ok else ROJO, lw=3)
        ax.text(n + .1, -.45, "ventanas 2×2", fontsize=8, va="center")
        ax.text(n + .1, 2.75, "ventanas 2×3", fontsize=8, va="center")
        ax.set_xlim(-1.6, n + 2.2); ax.set_ylim(-.9, 3.2); ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(titulo, fontsize=10)
    fig.suptitle("Cada barra es una ventana: verde = legal, rojo = ilegal. La fila falsa pasa todas las de 2×2",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_fila_falsa.png"), dpi=130)
    plt.close(fig)


def fig2(datos):
    fig, ax = plt.subplots(figsize=(7.6, 3.6))
    etiquetas = list(datos)
    vals = [datos[k] for k in etiquetas]
    cols = [ROJO if v else VERDE for v in vals]
    ax.bar(etiquetas, vals, color=cols)
    for i, v in enumerate(vals):
        ax.text(i, v + max(vals) * .02 + .5, str(v), ha="center", fontsize=9)
    ax.set_ylabel("filas de arriba con alguna fila falsa")
    ax.set_ylim(0, max(vals) * 1.2 + 2)
    ax.set_title("Filas de arriba de 5 celdas en las que pasa alguna fila que no es sucesora", fontsize=10)
    ax.grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_conteos.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    # --- La máquina del ejemplo ---
    Q1 = ("q0", "qa")
    D1 = {("q0", "0"): [("q0", "0", +1)], ("q0", "1"): [("q0", "1", +1), ("qa", "1", +1)]}
    sim1 = list(Q1) + list(CINTA) + [BORDE]
    arriba = ("#", "0", "q0", "1", "0", "#")
    datos = {}
    L = {}
    for largo in (3, 2):
        L[largo] = ventanas_legales(D1, Q1, 6, largo)
        tam = [len(ventanas_legales(D1, Q1, c, largo)) for c in (5, 6, 7)]
        p = pasan(arriba, L[largo], largo, sim1)
        print(f"máquina del ejemplo, ventanas de 2×{largo}: legales con 5, 6 y 7 celdas: {tam}; "
              f"desde '{fila(arriba)}' pasan {[fila(x) for x in p]}; "
              f"son las sucesoras: {sorted(p) == sorted(sucesores(arriba, D1, Q1))}")
    for largo in (3, 2):
        total, con, falsas, _ = resumen(D1, Q1, largo, 5, L[largo])
        print(f"máquina del ejemplo, 2×{largo}: {total} filas de arriba de 5 celdas; con alguna fila falsa: {con}")
        datos[f"ejemplo\n2×{largo}"] = con

    # --- Una máquina de dos estados con una movida a la izquierda ---
    Q2 = ("q0", "q1")
    D2 = {("q0", "0"): [("q0", "0", +1)], ("q0", "1"): [("q1", "1", -1)]}
    print("máquina nueva: δ(q0, 0) = {(q0, 0, +1)}, δ(q0, 1) = {(q1, 1, −1)}, q1 sin movidas")
    sim2 = list(Q2) + list(CINTA) + [BORDE]
    M = {}
    for largo in (3, 2):
        M[largo] = ventanas_legales(D2, Q2, 6, largo)
        tam = [len(ventanas_legales(D2, Q2, c, largo)) for c in (5, 6, 7)]
        print(f"máquina nueva, 2×{largo}: legales con 5, 6 y 7 celdas: {tam}")
    for largo in (3, 2):
        total, con, falsas, ej = resumen(D2, Q2, largo, 5, M[largo])
        print(f"máquina nueva, 2×{largo}: {total} filas de arriba de 5 celdas; con alguna fila falsa: {con}; "
              f"filas falsas en total: {falsas}")
        datos[f"nueva\n2×{largo}"] = con
    arriba = ("#", "0", "0", "q0", "1", "0", "#")
    suc = sucesores(arriba, D2, Q2)
    p = pasan(arriba, M[2], 2, sim2)
    print(f"desde '{fila(arriba)}': sucesoras {[fila(s) for s in suc]}")
    print(f"    pasan las 2×2: {[fila(x) for x in p]}")
    print(f"    pasan las 2×3: {[fila(x) for x in pasan(arriba, M[3], 3, sim2)]}")
    falsa = next(x for x in p if x not in suc)
    for j in range(len(arriba) - 1):
        v = (arriba[j:j + 2], falsa[j:j + 2])
        print(f"    ventana {j}-{j + 1}: '{' '.join(v[0])} / {' '.join(v[1])}' legal: {v in M[2]}")
    # de dónde sale cada ventana de la fila falsa: una configuración real que la produce
    for j in (2, 3):
        v = (arriba[j:j + 2], falsa[j:j + 2])
        for c in configuraciones(5, Q2):
            hecho = False
            for c2 in sucesores(c, D2, Q2):
                for i in range(len(c) - 1):
                    if (c[i:i + 2], c2[i:i + 2]) == v:
                        print(f"    la ventana {j}-{j + 1} sale del paso real '{fila(c)}' -> '{fila(c2)}'")
                        hecho = True
                        break
                if hecho:
                    break
            if hecho:
                break
    for j in range(len(arriba) - 2):
        v = (arriba[j:j + 3], falsa[j:j + 3])
        if v not in M[3]:
            print(f"    con 2×3, la ventana {j}-{j + 2} '{' '.join(v[0])} / {' '.join(v[1])}' es ilegal")
    fig1(arriba, suc[0], falsa, M[2], M[3])
    fig2(datos)
    guardar_salida()
