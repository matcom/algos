"""Ejercicio 8 (tema 3, clase 7): redondeo de set cover con pesos en 1/f.

- Relajación: min c.x con sum_{S contiene e} x_S >= 1, x >= 0. Se resuelve el dual max 1.y con
  sum_{e en S} y_e <= c_S, y >= 0 (el origen es factible, como pide el simplex del capítulo) y el x primal se lee de
  la fila objetivo final (costos reducidos de las holguras). Se comprueba x factible y c.x = 1.y (dualidad fuerte:
  certificado de optimalidad).
- Redondeo: S con x_S >= 1/f. Comprobado contra la fuerza bruta en sistemas al azar con f = 1..4.
- f = 2: vertex cover con pesos (elementos = aristas, conjuntos = vértices) -> el redondeo del teorema 7.
- Cámaras: edificio de 3 x 4 cruces; pasillos = aristas de la cuadrícula; en cada cruce una o dos cámaras que ven
  un subconjunto al azar de los pasillos del cruce; se recorta para que cada pasillo lo vean a lo sumo 3 cámaras.
  Se toma la primera semilla con LP fraccionario (y a lo sumo 20 cámaras, para la fuerza bruta).
"""
import builtins
import itertools
import os
import random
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
# Paleta: gris = pasillos, rojo = cámaras del redondeo, verde = cámaras óptimas.
GRIS, ROJO, VERDE = "#9aa5b1", "#d64545", "#2e9e5b"


def simplex_con_duales(A, b, c):
    """max c.z con A z <= b, z >= 0, b >= 0 (el del capítulo); devuelve también los duales de las filas."""
    m, n = len(A), len(c)
    T = [[Fraction(x) for x in A[i]] + [Fraction(int(i == k)) for k in range(m)] + [Fraction(b[i])] for i in range(m)]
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
    return obj[-1], obj[n:n + m]


def relajacion_set_cover(U, conjuntos, costo):
    """LP y x primal: el dual (max sum y_e, sum_{e in S} y_e <= c_S) se resuelve con el simplex."""
    elems = sorted(U)
    A = [[int(e in S) for e in elems] for S in conjuntos]          # una fila por conjunto
    valor, x = simplex_con_duales(A, costo, [1] * len(elems))
    assert all(sum(x[j] for j, S in enumerate(conjuntos) if e in S) >= 1 for e in elems)   # x factible
    assert sum(c * xj for c, xj in zip(costo, x)) == valor                                  # dualidad fuerte
    return valor, x


def optimo(U, conjuntos, costo):
    elems = sorted(U)
    idx = {e: i for i, e in enumerate(elems)}
    mask = [sum(1 << idx[e] for e in S) for S in conjuntos]
    todos = (1 << len(elems)) - 1
    mejor, arg = None, None
    s = len(conjuntos)
    for bits in range(1 << s):
        cub = c = 0
        for j in range(s):
            if bits >> j & 1:
                cub |= mask[j]
                c += costo[j]
        if cub == todos and (mejor is None or c < mejor):
            mejor, arg = c, bits
    return mejor, [j for j in range(s) if arg >> j & 1]


def frecuencia(U, conjuntos):
    return max(sum(e in S for S in conjuntos) for e in U)


def redondeo(U, conjuntos, costo):
    f = frecuencia(U, conjuntos)
    lp, x = relajacion_set_cover(U, conjuntos, costo)
    C = [j for j in range(len(conjuntos)) if x[j] >= Fraction(1, f)]
    return C, lp, x, f


def azar():
    rng = random.Random(8)
    peor, n = {}, 0
    for _ in range(1500):
        nU = rng.randint(3, 9)
        U = set(range(nU))
        s = rng.randint(3, 10)
        S = [set() for _ in range(s)]
        fmax = rng.randint(1, 4)
        for e in U:
            for j in rng.sample(range(s), rng.randint(1, min(fmax, s))):
                S[j].add(e)
        if any(not X for X in S):
            S = [X for X in S if X]
        c = [rng.randint(1, 20) for _ in S]
        C, lp, x, f = redondeo(U, S, c)
        assert set().union(*(S[j] for j in C)) == U
        opt, _ = optimo(U, S, c)
        pago = sum(c[j] for j in C)
        assert lp <= opt and pago <= f * lp
        peor[f] = max(peor.get(f, 0), Fraction(pago, opt))
        n += 1
    print("%d sistemas al azar: el redondeo cubre, LP <= OPT y costo <= f LP en todos" % n)
    for f in sorted(peor):
        print("  f = %d: peor costo / OPT = %s (%.3f)" % (f, peor[f], float(peor[f])))


def vc_capitulo(n, aristas, w):
    """Relajación de vertex cover del capítulo (cambio z = 1 - x y simplex)."""
    A = [[int(k in a) for k in range(n)] for a in aristas] + [[int(k == v) for k in range(n)] for v in range(n)]
    valor, _ = simplex_con_duales(A, [1] * (len(aristas) + n), w)
    return sum(w) - valor


def vertex_cover():
    rng = random.Random(22)
    iguales = n = 0
    for _ in range(200):
        nv = rng.randint(3, 8)
        A = [a for a in itertools.combinations(range(nv), 2) if rng.random() < 0.4]
        if not A:
            continue
        U = set(range(len(A)))
        keep = [v for v in range(nv) if any(v in a for a in A)]     # vértices aislados no cubren nada
        S = [{i for i, (a, b) in enumerate(A) if v in (a, b)} for v in keep]
        w = [rng.randint(1, 20) for _ in range(nv)]
        C, lp, x, f = redondeo(U, S, [w[v] for v in keep])
        C = {keep[j] for j in C}
        opt = min(sum(w[v] for v in T) for k in range(nv + 1) for T in itertools.combinations(range(nv), k)
                  if all(u in T or v in T for u, v in A))
        assert f == 2
        iguales += (lp == vc_capitulo(nv, A, w) and all(u in C or v in C for u, v in A)
                    and sum(w[v] for v in C) <= 2 * opt)
        n += 1
    print("f = 2 desde vertex cover con pesos (%d grafos): la relajación de set cover vale lo mismo que la de vertex "
          "cover del capítulo, y el redondeo en 1/2 cubre con costo <= 2 OPT, en %d" % (n, iguales))


def edificio(rng):
    F, Cc = 3, 4
    cruces = [(i, j) for i in range(F) for j in range(Cc)]
    pasillos = [((i, j), (i, j + 1)) for i in range(F) for j in range(Cc - 1)] + \
               [((i, j), (i + 1, j)) for i in range(F - 1) for j in range(Cc)]
    cams, precio, lugar = [], [], []
    for p in cruces:
        inc = [k for k, (a, b) in enumerate(pasillos) if p in (a, b)]
        for _ in range(rng.choice([1, 1, 2])):
            ve = set(rng.sample(inc, rng.randint(1, len(inc))))
            cams.append(ve)
            precio.append(rng.randint(2, 4) * len(ve) + rng.randint(0, 3))
            lugar.append(p)
    for k in range(len(pasillos)):                      # a lo sumo 3 cámaras por pasillo
        quien = [j for j, S in enumerate(cams) if k in S]
        rng.shuffle(quien)
        for j in quien[3:]:
            cams[j].discard(k)
    for k, (a, b) in enumerate(pasillos):               # todo pasillo visto por alguna
        if not any(k in S for S in cams):
            cams.append({k})
            precio.append(rng.randint(3, 6))
            lugar.append(a)
    vivas = [j for j, S in enumerate(cams) if S]
    return pasillos, [cams[j] for j in vivas], [precio[j] for j in vivas], [lugar[j] for j in vivas]


def camaras():
    semilla = 0
    while True:
        rng = random.Random(semilla)
        pasillos, cams, precio, lugar = edificio(rng)
        U = set(range(len(pasillos)))
        if len(cams) <= 20:
            lp, x = relajacion_set_cover(U, cams, precio)
            if any(v not in (0, 1) for v in x):
                break
        semilla += 1
    C, lp, x, f = redondeo(U, cams, precio)
    opt, Copt = optimo(U, cams, precio)
    pago = sum(precio[j] for j in C)
    print("Cámaras (edificio de la semilla %d): %d pasillos, %d cámaras, cada pasillo visto por a lo sumo f = %d" % (
        semilla, len(pasillos), len(cams), f))
    print("  LP = %s (%.2f); valores de x: %s" % (lp, float(lp), sorted({str(v) for v in x})))
    print("  redondeo (x >= 1/3): %d cámaras, costo %d; óptimo %d cámaras, costo %d; razón %.3f; cota 3 LP = %.2f" % (
        len(C), pago, len(Copt), opt, pago / opt, float(3 * lp)))
    return pasillos, cams, lugar, x, C, Copt, pago, opt


def fig1(pasillos, cams, lugar, x, C, Copt, pago, opt):
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.8))
    for ax, sel, col, tit in [(axs[0], C, ROJO, "Redondeo x ≥ 1/3: costo %d" % pago),
                              (axs[1], Copt, VERDE, "Óptimo: costo %d" % opt)]:
        for a, b in pasillos:
            ax.plot([a[1], b[1]], [-a[0], -b[0]], color=GRIS, lw=7, solid_capstyle="round", zorder=1, alpha=0.5)
        cuenta = {}
        for j in sel:
            p = lugar[j]
            off = cuenta.get(p, 0)
            cuenta[p] = off + 1
            cx, cy = p[1] + 0.13 * off, -p[0] + 0.13 * off
            for k in cams[j]:
                a, b = pasillos[k]
                mx, my = (a[1] + b[1]) / 2, -(a[0] + b[0]) / 2
                ax.plot([cx, mx], [cy, my], color=col, lw=1.6, zorder=2)
            ax.scatter(cx, cy, s=150, marker="s", color=col, zorder=3)
            if sel is C:
                ax.text(cx + 0.08, cy + 0.1, "x=%s" % x[j], fontsize=7.5, color=col)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(tit + " (líneas = pasillos que ve cada cámara elegida)", fontsize=9.5)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_camaras.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    azar()
    vertex_cover()
    datos = camaras()
    fig1(*datos)
    guardar_salida()
