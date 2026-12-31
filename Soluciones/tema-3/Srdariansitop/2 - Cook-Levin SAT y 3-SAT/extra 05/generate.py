"""Ejercicio 5 (tema 3, clase 2): la partición de la §10 y su generalización a k-SAT.

- La cláusula (x1 ∨ ¬x2 ∨ x3 ∨ x4 ∨ ¬x5) se parte en (x1 ∨ ¬x2 ∨ y1)(¬y1 ∨ x3 ∨ y2)(¬y2 ∨ x4 ∨ ¬x5).
- Para cada una de las 32 asignaciones de x1..x5 se cuentan las extensiones a y1, y2 que satisfacen las tres.
- El relleno de (l) con dos variables nuevas en cuatro cláusulas.
- k-SAT: una cláusula de m literales en una cadena de cláusulas de k literales (con relleno si sobra espacio);
  se comprueba, cláusula por cláusula, que la cláusula es verdadera si y solo si hay extensión, y se cuentan
  cláusulas y variables nuevas contra las fórmulas cerradas.
"""
import builtins
import itertools
import math
import os
from collections import Counter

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
# Paleta: verde = literal verdadero, rojo = falso, azul = variables nuevas, naranja = conteos, gris = referencias.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"


def rellena(cl, k, siguiente):
    """Cláusula de s < k literales: k - s variables nuevas, todas las combinaciones de signo."""
    s = len(cl)
    nuevas = list(range(siguiente, siguiente + k - s))
    res = [cl + [v if b else -v for v, b in zip(nuevas, signos)]
           for signos in itertools.product((True, False), repeat=k - s)]
    return res, siguiente + k - s


def parte(cl, k, siguiente):
    """Cláusula de m literales -> cláusulas de exactamente k literales. Devuelve (cláusulas, siguiente libre)."""
    m = len(cl)
    if m == k:
        return [list(cl)], siguiente
    if m < k:
        return rellena(list(cl), k, siguiente)
    res = []
    y = siguiente
    siguiente += 1
    res.append(list(cl[:k - 1]) + [y])
    resto = list(cl[k - 1:])
    while len(resto) > k - 1:
        nuevo = siguiente
        siguiente += 1
        res.append([-y] + resto[:k - 2] + [nuevo])
        resto = resto[k - 2:]
        y = nuevo
    ultima = [-y] + resto
    if len(ultima) < k:
        extra, siguiente = rellena(ultima, k, siguiente)
        res += extra
    else:
        res.append(ultima)
    return res, siguiente


def vale(cl, a):
    return any(a[abs(l)] == (l > 0) for l in cl)


def extensiones(clausulas, a, nuevas):
    cnt = 0
    for b in itertools.product((False, True), repeat=len(nuevas)):
        aa = dict(a)
        aa.update(zip(nuevas, b))
        cnt += all(vale(c, aa) for c in clausulas)
    return cnt


def cerrado(m, k):
    if m == k:
        return 1, 0
    if m < k:
        return 2 ** (k - m), k - m
    r = math.ceil((m - 2) / (k - 2))
    sobra = (k - 2) * r + 2 - m                    # huecos de la última cláusula
    if sobra == 0:
        return r, r - 1
    return r - 1 + 2 ** sobra, r - 1 + sobra


def nombre(l):
    if abs(l) > 5:
        return ("¬" if l < 0 else "") + f"y{abs(l) - 5}"
    return ("¬" if l < 0 else "") + f"x{abs(l)}"


def fig1(cls, a, ext):
    fig, ax = plt.subplots(figsize=(8.6, 2.8))
    for r, c in enumerate(cls):
        for col, l in enumerate(c):
            v = a.get(abs(l), ext.get(abs(l)))
            verdadero = v == (l > 0)
            ax.text(col * 1.5, -r, nombre(l), ha="center", va="center", fontsize=12, color="white",
                    bbox=dict(boxstyle="round", fc=VERDE if verdadero else ROJO,
                              ec=AZUL if abs(l) > 5 else "none", lw=2.5))
            if col < len(c) - 1:
                ax.text(col * 1.5 + 0.75, -r, "∨", ha="center", va="center", fontsize=12)
    ax.text(5.0, 0.6, "x3 = 1, x1 = 0, x2 = 1, x4 = 0, x5 = 1  ⇒  y1 = 1 (forzada), y2 = 0 (forzada)",
            ha="center", fontsize=9)
    ax.set_xlim(-0.8, 10.5); ax.set_ylim(-2.6, 1.0); ax.axis("off")
    ax.set_title("La partición de (x1 ∨ ¬x2 ∨ x3 ∨ x4 ∨ ¬x5): verde = literal verdadero; borde azul = variable nueva",
                 fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_particion.png"), dpi=130)
    plt.close(fig)


def fig2(tabla):
    fig, axs = plt.subplots(1, 2, figsize=(10.4, 3.8))
    ms = list(range(4, 21))
    for k, c in zip((3, 4, 5, 6), (AZUL, NARANJA, VERDE, ROJO)):
        mm = [m for m in ms if m > k]
        r = [math.ceil((m - 2) / (k - 2)) for m in mm]
        axs[0].plot(mm, r, "-", color=c, label=f"k = {k}: cadena, ⌈(m−2)/(k−2)⌉")
        axs[0].plot(mm, [cerrado(m, k)[0] for m in mm], "o", color=c, ms=4)
        axs[1].plot(mm, [x - 1 for x in r], "-", color=c, label=f"k = {k}")
        axs[1].plot(mm, [cerrado(m, k)[1] for m in mm], "o", color=c, ms=4)
    axs[0].set_ylabel("cláusulas"); axs[1].set_ylabel("variables nuevas")
    for ax in axs:
        ax.set_xlabel("m (literales de la cláusula original), m > k"); ax.legend(fontsize=7); ax.grid(alpha=.3)
    axs[0].set_title("Línea: a lo sumo k literales; puntos: exactamente k (con relleno)", fontsize=9)
    axs[1].set_title("Variables nuevas: línea sin relleno, puntos con relleno", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_k_sat.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    # la cláusula del enunciado: literales x1, ¬x2, x3, x4, ¬x5; las nuevas son las variables 6 y 7
    C = [1, -2, 3, 4, -5]
    cls, sig = parte(C, 3, 6)
    print("partición: " + " ∧ ".join("(" + " ∨ ".join(nombre(l) for l in c) + ")" for c in cls))
    a = {1: False, 2: True, 3: True, 4: False, 5: True}
    sols = []
    for b in itertools.product((False, True), repeat=2):
        aa = dict(a); aa.update({6: b[0], 7: b[1]})
        if all(vale(c, aa) for c in cls):
            sols.append(b)
    print(f"x3 único literal verdadero: extensiones (y1, y2) que cumplen las tres partes: {sols}")
    fig1(cls, a, {6: True, 7: False})
    por_verdaderos = {}
    for bits in itertools.product((False, True), repeat=5):
        aa = {i + 1: bits[i] for i in range(5)}
        verdaderos = tuple(i + 1 for i, l in enumerate(C) if vale([l], aa))
        e = extensiones(cls, aa, [6, 7])
        por_verdaderos.setdefault(len(verdaderos), Counter())[e] += 1
    for t in sorted(por_verdaderos):
        print(f"asignaciones con {t} literales verdaderos: número de extensiones -> cuántas: {dict(por_verdaderos[t])}")
    unico = []
    for i in range(5):
        aa = {}
        for j in range(5):                      # solo el literal i verdadero
            lit = C[j]
            verdadero = j == i
            aa[abs(lit)] = verdadero if lit > 0 else not verdadero
        unico.append(extensiones(cls, aa, [6, 7]))
    print(f"con un solo literal verdadero (c1..c5): extensiones {unico}")
    # relleno de (l)
    rel, _ = rellena([1], 3, 2)
    print("relleno de (x1): " + " ∧ ".join("(" + " ∨ ".join(("¬" if l < 0 else "") + ("x1" if abs(l) == 1 else "yz"[abs(l) - 2]) for l in c) + ")" for c in rel))
    print(f"    x1 = 1: extensiones {extensiones(rel, {1: True}, [2, 3])} de 4; x1 = 0: {extensiones(rel, {1: False}, [2, 3])}; "
          f"con x1 = 0, cada (y, z) hace falsa exactamente {[sum(not vale(c, {1: False, 2: y, 3: z}) for c in rel) for y in (False, True) for z in (False, True)]} cláusulas")
    # k-SAT
    malos = cuentas = 0
    tabla = {}
    for k in (3, 4, 5):
        for m in range(1, 10):
            cl = [i + 1 if i % 3 else -(i + 1) for i in range(m)]
            partes, sig = parte(cl, k, m + 1)
            nuevas = list(range(m + 1, sig))
            assert all(len(c) == k for c in partes)
            for bits in itertools.product((False, True), repeat=m):
                aa = {i + 1: bits[i] for i in range(m)}
                malos += vale(cl, aa) != (extensiones(partes, aa, nuevas) > 0)
            cuentas += (len(partes), len(nuevas)) != cerrado(m, k)
            tabla[(k, m)] = (len(partes), len(nuevas))
    print(f"k = 3, 4, 5 y m = 1..9: cláusula verdadera <=> hay extensión, fallos {malos}; conteos distintos de la "
          f"fórmula cerrada: {cuentas}")
    for k in (3, 4, 5):
        print(f"    k = {k}: (cláusulas, nuevas) para m = 1..9: {[tabla[(k, m)] for m in range(1, 10)]}")
    fig2(tabla)
    guardar_salida()
