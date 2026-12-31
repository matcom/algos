"""Ejercicio 1 (tema 3, clase 9): cuatro métodos sobre el ciclo C5.

- (a) cubrimiento_emparejamiento (capítulo 21, §3) con el orden de aristas del enunciado y con todos los órdenes.
- (b) cover_k (capítulo 20, §8) con k = 2 y k = 3, con registro del árbol; se dibujan los dos árboles.
- (c) relajacion (capítulo 22, §11, simplex) y comprobación con la enumeración de vértices (§10); redondeo del
  teorema 7.
- (d) lema 5 del capítulo 16: independiente máximo = V - (cubrimiento mínimo).
"""
import builtins
import itertools
import math
import os
from fractions import Fraction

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
# Paleta: azul = vértice elegido / nodo "sí", rojo = nodo "no", gris = sin elegir / nodo interno.
AZUL, ROJO, GRIS, NARANJA = "#2f6fdd", "#d64545", "#9aa5b1", "#e08a1e"

N = 5
E = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 4)]


# capítulo 21, §3
def cubrimiento_emparejamiento(aristas):
    C, M = set(), []
    for u, v in aristas:
        if u not in C and v not in C:
            C |= {u, v}
            M.append((u, v))
    return C, M


# capítulo 20, §8
def cover_k(aristas, k, cuenta=None, registro=None, padre=None, etiqueta="raíz"):
    if cuenta is not None:
        cuenta[0] += 1
    yo = len(registro) if registro is not None else None
    if registro is not None:
        registro.append(dict(padre=padre, etiqueta=etiqueta, k=k, arista=aristas[0] if aristas else None))
    if not aristas:
        if registro is not None:
            registro[yo]["fin"] = "sí"
        return True
    if k == 0:
        if registro is not None:
            registro[yo]["fin"] = "no"
        return False
    u, v = aristas[0]
    for x in (u, v):
        resto = [(a, b) for a, b in aristas if a != x and b != x]
        if cover_k(resto, k - 1, cuenta, registro, yo, str(x)):
            return True
    return False


# capítulo 22, §10 y §11
def resolver(A, r):
    n = len(A)
    M = [list(fila) + [ri] for fila, ri in zip(A, r)]
    for c in range(n):
        p = next((i for i in range(c, n) if M[i][c] != 0), None)
        if p is None:
            return None
        M[c], M[p] = M[p], M[c]
        for i in range(n):
            if i != c and M[i][c] != 0:
                f = M[i][c] / M[c][c]
                M[i] = [a - f * b for a, b in zip(M[i], M[c])]
    return tuple(M[i][-1] / M[i][i] for i in range(n))


def restricciones(n, aristas):
    e = lambda S: tuple(Fraction(int(k in S)) for k in range(n))
    return ([(e(set(a)), 1) for a in aristas] + [(e({v}), 0) for v in range(n)]
            + [(tuple(-x for x in e({v})), -1) for v in range(n)])


def vertices(n, aristas):
    R = restricciones(n, aristas)
    V = set()
    for S in itertools.combinations(R, n):
        x = resolver([a for a, _ in S], [r for _, r in S])
        if x and all(sum(ai * xi for ai, xi in zip(a, x)) >= r for a, r in R):
            V.add(x)
    return sorted(V)


def simplex(A, b, c):
    m, n = len(A), len(c)
    T = [[Fraction(x) for x in A[i]] + [Fraction(int(i == k)) for k in range(m)] + [Fraction(b[i])]
         for i in range(m)]
    obj = [Fraction(-x) for x in c] + [Fraction(0)] * (m + 1)
    base = list(range(n, n + m))
    while (e := next((j for j in range(n + m) if obj[j] < 0), None)) is not None:
        r = min((i for i in range(m) if T[i][e] > 0), key=lambda i: (T[i][-1] / T[i][e], base[i]))
        T[r] = [x / T[r][e] for x in T[r]]
        for i in range(m):
            if i != r and T[i][e] != 0:
                T[i] = [a - T[i][e] * b for a, b in zip(T[i], T[r])]
        obj = [a - obj[e] * b for a, b in zip(obj, T[r])]
        base[r] = e
    z = [Fraction(0)] * n
    for i, v in enumerate(base):
        if v < n:
            z[v] = T[i][-1]
    return obj[-1], z


def relajacion(n, aristas, w):
    A = ([[int(k in a) for k in range(n)] for a in aristas] + [[int(k == v) for k in range(n)] for v in range(n)])
    valor, z = simplex(A, [1] * (len(aristas) + n), w)
    return sum(w) - valor, [1 - zi for zi in z]


def es_cubrimiento(C, aristas):
    return all(u in C or v in C for u, v in aristas)


def dibujar_arbol(ax, reg, titulo):
    hijos = {i: [] for i in range(len(reg))}
    for i, r in enumerate(reg):
        if r["padre"] is not None:
            hijos[r["padre"]].append(i)
    pos, x = {}, [0]

    def colocar(i, d):
        if not hijos[i]:
            pos[i] = (x[0], -d)
            x[0] += 1
        else:
            for h in hijos[i]:
                colocar(h, d + 1)
            pos[i] = (sum(pos[h][0] for h in hijos[i]) / len(hijos[i]), -d)

    colocar(0, 0)
    for i, r in enumerate(reg):
        if r["padre"] is not None:
            (x0, y0), (x1, y1) = pos[r["padre"]], pos[i]
            ax.plot([x0, x1], [y0, y1], color=GRIS, zorder=1)
            ax.text((x0 + x1) / 2 - 0.08, (y0 + y1) / 2, "+%s" % r["etiqueta"], fontsize=8, ha="right",
                    color="#333")
    for i, r in enumerate(reg):
        color = AZUL if r.get("fin") == "sí" else ROJO if r.get("fin") == "no" else "white"
        ax.scatter(*pos[i], s=520, color=color, edgecolor="#222", zorder=2)
        txt = "k=%d" % r["k"] if "fin" in r else "k=%d\n%s" % (r["k"], "".join(map(str, r["arista"])))
        ax.text(*pos[i], txt, ha="center", va="center", fontsize=6.5, zorder=3,
                color="white" if "fin" in r else "#222")
    ax.set_title(titulo, fontsize=10)
    ax.axis("off")
    ax.margins(0.12)


if __name__ == "__main__":
    # (a)
    C, M = cubrimiento_emparejamiento(E)
    print("(a) emparejamiento %s, cubrimiento %s, tamaño %d" % (M, sorted(C), len(C)))
    tams = {len(cubrimiento_emparejamiento(list(o))[0]) for o in itertools.permutations(E)}
    print("    con los 120 órdenes de las aristas, tamaños posibles: %s" % sorted(tams))

    # (b)
    regs = {}
    for k in [2, 3]:
        c, reg = [0], []
        r = cover_k(E, k, c, reg)
        regs[k] = (r, c[0], reg)
        print("(b) cover_k con k = %d: %s, %d nodos (cota 2^(k+1) - 1 = %d)" % (k, r, c[0], 2 ** (k + 1) - 1))
        for i, nd in enumerate(reg):
            print("      nodo %d: padre %s, eligió %s, k = %d, %s" % (
                i, nd["padre"], nd["etiqueta"], nd["k"],
                "rama en %s" % (nd["arista"],) if "fin" not in nd else "fin: " + nd["fin"]))
    opt = min(k for k in range(N + 1) if any(es_cubrimiento(set(S), E) for S in itertools.combinations(range(N), k)))
    optimos = [S for S in itertools.combinations(range(N), opt) if es_cubrimiento(set(S), E)]
    print("    cubrimiento mínimo: %d; hay %d óptimos: %s" % (opt, len(optimos), optimos))

    # (c)
    lp, x = relajacion(N, E, [1] * N)
    print("(c) relajación (simplex): valor %s, x = %s" % (lp, [str(v) for v in x]))
    V = vertices(N, E)
    vals = [sum(v) for v in V]
    mejores = [v for v in V if sum(v) == min(vals)]
    print("    enumeración: %d vértices del poliedro, mínimo %s, alcanzado en %s" % (
        len(V), min(vals), [tuple(str(c) for c in v) for v in mejores]))
    print("    suma de las 5 restricciones: 2 (x0+...+x4) >= 5, así que LP >= 5/2")
    Cr = {v for v in range(N) if x[v] >= Fraction(1, 2)}
    print("    redondeo x_v >= 1/2: %s, tamaño %d; 2 LP = %s" % (sorted(Cr), len(Cr), 2 * lp))

    # (d)
    S = sorted(set(range(N)) - set(optimos[0]))
    indep = all((a, b) not in E and (b, a) not in E for a, b in itertools.combinations(S, 2))
    alfa = max(len(T) for r in range(N + 1) for T in itertools.combinations(range(N), r)
               if all((a, b) not in E and (b, a) not in E for a, b in itertools.combinations(T, 2)))
    print("(d) V - %s = %s, independiente: %s; independiente máximo por fuerza bruta: %d" % (
        optimos[0], S, indep, alfa))

    print("tabla: emparejamiento %d (razón %s), redondeo %d (razón %s), cover_k decide 'sí' con k = 3 y 'no' con "
          "k = 2, óptimo %d, LP %s; independiente %d" % (len(C), Fraction(len(C), opt), len(Cr),
                                                         Fraction(len(Cr), opt), opt, lp, len(S)))

    # figura 1: árboles
    fig, axs = plt.subplots(1, 2, figsize=(13, 5), gridspec_kw={"width_ratios": [1, 1.25]})
    for ax, k in zip(axs, [2, 3]):
        r, nodos, reg = regs[k]
        dibujar_arbol(ax, reg, "cover_k(C5, k = %d): %s, %d nodos" % (k, "sí" if r else "no", nodos))
    fig.text(0.5, 0.02, "Cada nodo interno ramifica en la primera arista que queda (u, v): +u a la izquierda, "
             "+v a la derecha. Azul: sin aristas (sí); rojo: k = 0 con aristas (no).", ha="center", fontsize=9)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(os.path.join(OUT, "fig1_arboles_cover_k.png"), dpi=130)
    plt.close(fig)

    # figura 2: las soluciones sobre C5
    pos = [(math.cos(math.pi / 2 + 2 * math.pi * i / 5), math.sin(math.pi / 2 + 2 * math.pi * i / 5))
           for i in range(5)]
    paneles = [("(a) emparejamiento: %d" % len(C), C, M),
               ("(b) cover_k, k = 3: un óptimo, %d" % opt, set(optimos[0]), []),
               ("(c) LP: x = ½ en todos; redondeo: %d" % len(Cr), Cr, []),
               ("(d) independiente máximo: %d" % len(S), set(S), [])]
    fig, axs = plt.subplots(1, 4, figsize=(14, 3.8))
    for j, (ax, (tit, sel, mm)) in enumerate(zip(axs, paneles)):
        for a, b in E:
            grueso = (a, b) in mm
            ax.plot([pos[a][0], pos[b][0]], [pos[a][1], pos[b][1]], color=NARANJA if grueso else GRIS,
                    lw=4 if grueso else 1.5, zorder=1)
        for v, (px, py) in enumerate(pos):
            ax.scatter([px], [py], s=500, color=AZUL if v in sel else "white", edgecolor="#222", zorder=2)
            etiqueta = str(v) if j != 2 else "%d\n½" % v
            ax.text(px, py, etiqueta, ha="center", va="center", fontsize=8 if j == 2 else 10, zorder=3,
                    color="white" if v in sel else "#222")
        ax.set_title(tit, fontsize=9.5)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.margins(0.2)
    fig.text(0.5, 0.02, "Azul: vértices elegidos. Naranja: las aristas del emparejamiento maximal.", ha="center",
             fontsize=9)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(os.path.join(OUT, "fig2_soluciones_c5.png"), dpi=130)
    plt.close(fig)
    guardar_salida()
