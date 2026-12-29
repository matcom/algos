"""Ejercicio 4 (tema 2, clase 11): intervalos que no se solapan.

- (a) Comprueba (I1) y (I2) en familias al azar y da el par A, B en el que falla (I3).
- (b) El goloso por peso del capítulo 10 con los pesos del Teorema 2, y con pesos iguales según cómo
  se desempate: por fin (la regla del ejercicio 6 del capítulo 9) o por largo.
- (c) Una instancia donde falla el goloso por peso y otra donde falla el que termina primero.
- (d) La programación dinámica OPT(j) = max(OPT(j-1), w_j + OPT(p(j))), contra fuerza bruta.
"""
import bisect
import builtins
import itertools
import os
import random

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
# Paleta: azul = elegido por el óptimo, naranja = elegido por el goloso, gris = no elegido, rojo = conflicto.
AZUL, NARANJA, GRIS, ROJO, VERDE = "#2f6fdd", "#e08a1e", "#9aa5b1", "#d64545", "#2e9e5b"


def solapan(a, b):
    (s1, f1), (s2, f2) = a, b
    return s1 < f2 and s2 < f1


def independiente(S, I):
    return all(not solapan(I[a], I[b]) for a, b in itertools.combinations(S, 2))


def goloso_peso(I, w, desempate):
    """El goloso del capítulo 10, §1: de mayor a menor peso, agrega si sigue independiente."""
    orden = sorted(range(len(I)), key=lambda i: (-w[i], desempate(i)))
    S = []
    for e in orden:
        if independiente(S + [e], I):
            S.append(e)
    return S


def termina_primero(I):
    S = []
    for e in sorted(range(len(I)), key=lambda i: I[i][1]):
        if independiente(S + [e], I):
            S.append(e)
    return S


def fuerza_bruta(I, w):
    mejor, arg = 0, []
    for r in range(len(I) + 1):
        for S in itertools.combinations(range(len(I)), r):
            if independiente(S, I) and sum(w[i] for i in S) > mejor:
                mejor, arg = sum(w[i] for i in S), list(S)
    return mejor, arg


def dp(I, w):
    """Devuelve (OPT(n), conjunto, orden por fin, p, OPT) con la recurrencia de (d)."""
    orden = sorted(range(len(I)), key=lambda i: I[i][1])
    s = [I[i][0] for i in orden]
    f = [I[i][1] for i in orden]
    ww = [w[i] for i in orden]
    n = len(orden)
    p = [0] * (n + 1)                       # p[j], j = 1..n: mayor i < j con f_i <= s_j
    for j in range(1, n + 1):
        p[j] = bisect.bisect_right(f, s[j - 1])
    OPT = [0] * (n + 1)
    for j in range(1, n + 1):
        OPT[j] = max(OPT[j - 1], ww[j - 1] + OPT[p[j]])
    S, j = [], n
    while j > 0:
        if ww[j - 1] + OPT[p[j]] >= OPT[j - 1]:
            S.append(orden[j - 1])
            j = p[j]
        else:
            j -= 1
    return OPT[n], sorted(S), orden, p, OPT


def al_azar(rng, n):
    I = []
    for _ in range(n):
        s = rng.randint(0, 12)
        I.append((s, s + rng.randint(1, 6)))
    return I


def dibujar(ax, I, w, elegidos, color, titulo, nombres=None):
    for k, (s, f) in enumerate(I):
        y = len(I) - k
        c = color if k in elegidos else GRIS
        ax.barh(y, f - s, left=s, height=0.55, color=c, alpha=.9 if k in elegidos else .45)
        etiqueta = (nombres[k] + "  " if nombres else "") + f"w={w[k]}"
        ax.text(f + 0.15, y, etiqueta, va="center", fontsize=8)
    ax.set_yticks([])
    ax.set_xlim(min(s for s, _ in I) - 0.5, max(f for _, f in I) + 3.5)
    ax.set_title(titulo, fontsize=9)
    ax.grid(alpha=.3, axis="x")


def fig1(I3, w3, g3, o3, Ic, wc, gc, oc):
    fig, axs = plt.subplots(2, 2, figsize=(9.6, 5.4))
    nombres = ["a=[0,10)", "b=[0,5)", "c=[5,10)"]
    dibujar(axs[0][0], I3, w3, g3, NARANJA, f"Goloso por peso (Teorema 2): {{a}}, peso {sum(w3[i] for i in g3)}", nombres)
    dibujar(axs[0][1], I3, w3, o3, AZUL, f"Óptimo: {{b, c}}, peso {sum(w3[i] for i in o3)}", nombres)
    nombres_c = [f"[{s},{f})" for s, f in Ic]
    dibujar(axs[1][0], Ic, wc, gc, NARANJA, f"El que termina primero: peso {sum(wc[i] for i in gc)}", nombres_c)
    dibujar(axs[1][1], Ic, wc, oc, AZUL, f"Óptimo: peso {sum(wc[i] for i in oc)}", nombres_c)
    fig.suptitle("Arriba: (I3) falla con A = {a}, B = {b, c}, y el goloso por peso pierde.  "
                 "Abajo: con pesos, terminar primero pierde.", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_los_golosos_fallan.png"), dpi=130)
    plt.close(fig)


def fig2(I, w, S, orden, p, OPT):
    fig, axs = plt.subplots(1, 2, figsize=(10.4, 4), gridspec_kw={"width_ratios": [1.3, 1]})
    ax = axs[0]
    n = len(orden)
    for j in range(1, n + 1):
        i = orden[j - 1]
        s, f = I[i]
        y = n - j + 1
        ax.barh(y, f - s, left=s, height=0.55, color=AZUL if i in S else GRIS, alpha=.9 if i in S else .45)
        ax.text(s - 0.2, y, f"{j}", va="center", ha="right", fontsize=9, weight="bold")
        ax.text(f + 0.15, y, f"w={w[i]}, p({j})={p[j]}", va="center", fontsize=8)
    ax.set_yticks([]); ax.grid(alpha=.3, axis="x")
    ax.set_xlim(-1, max(f for _, f in I) + 4.5)
    ax.set_title(f"Intervalos numerados por fin; azul: la solución, peso {OPT[n]}", fontsize=9)
    ax = axs[1]
    ax.axis("off")
    filas = [["j", "OPT(j−1)", "w_j + OPT(p(j))", "OPT(j)"]]
    for j in range(1, n + 1):
        i = orden[j - 1]
        filas.append([str(j), str(OPT[j - 1]), f"{w[i]} + {OPT[p[j]]} = {w[i] + OPT[p[j]]}", str(OPT[j])])
    tabla = ax.table(cellText=filas, loc="center", cellLoc="center")
    tabla.auto_set_font_size(False); tabla.set_fontsize(9); tabla.scale(1, 1.5)
    for j in range(1, n + 1):
        i = orden[j - 1]
        toma = w[i] + OPT[p[j]] > OPT[j - 1]
        tabla[(j, 2 if toma else 1)].set_facecolor("#dbe8ff")
    ax.set_title("OPT(j) = max(OPT(j−1), w_j + OPT(p(j)))", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_programacion_dinamica.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    rng = random.Random(0)
    # (a) I1 e I2 en familias al azar
    fallas = 0
    for _ in range(300):
        I = al_azar(rng, 7)
        for r in range(8):
            for S in itertools.combinations(range(7), r):
                if independiente(S, I):
                    for q in range(len(S)):
                        for T in itertools.combinations(S, q):
                            fallas += not independiente(T, I)
    print(f"(a) (I2) comprobada en 300 familias de 7 intervalos al azar: {fallas} fallas; (I1): el vacío no tiene pares")
    I3 = [(0, 10), (0, 5), (5, 10)]
    A, B = [0], [1, 2]
    print(f"    A = {{[0,10)}}, B = {{[0,5), [5,10)}}: A indep. {independiente(A, I3)}, B indep. {independiente(B, I3)}; "
          f"A+e independiente para e en B: {[independiente(A + [e], I3) for e in B]}")
    # (b) pesos del Teorema 2: |A|+2 en A, |A|+1 en B \ A, 0 en el resto
    w3 = [len(A) + 2, len(A) + 1, len(A) + 1]
    g3 = goloso_peso(I3, w3, lambda i: i)
    o3v, o3 = fuerza_bruta(I3, w3)
    print(f"(b) pesos del Teorema 2 {w3}: el goloso toma {g3}, peso {sum(w3[i] for i in g3)}; óptimo {o3}, peso {o3v}")
    uno = [1, 1, 1]
    for nombre, des in (("por fin", lambda i: I3[i][1]), ("por largo, el más largo antes", lambda i: -(I3[i][1] - I3[i][0]))):
        g = goloso_peso(I3, uno, des)
        print(f"    pesos iguales, desempate {nombre}: toma {g}, {len(g)} intervalos")
    malos = 0
    for _ in range(2000):
        I = al_azar(rng, 8)
        malos += len(termina_primero(I)) != fuerza_bruta(I, [1] * 8)[0]
    print(f"    el que termina primero contra fuerza bruta, pesos 1, 2000 familias de 8: {malos} diferencias")
    # (c)
    Ic, wc = [(0, 5), (0, 10)], [1, 10]
    gc = termina_primero(Ic)
    ocv, oc = fuerza_bruta(Ic, wc)
    print(f"(c) goloso por peso en {I3} con pesos {w3}: {sum(w3[i] for i in g3)} contra {o3v}")
    print(f"    termina primero en {Ic} con pesos {wc}: toma {gc}, peso {sum(wc[i] for i in gc)}; óptimo {oc}, peso {ocv}")
    # (d)
    I = [(0, 3), (1, 5), (4, 6), (3, 8), (6, 9), (8, 11)]
    w = [2, 4, 4, 7, 2, 3]
    val, S, orden, p, OPT = dp(I, w)
    print(f"(d) ejemplo {I} con pesos {w}: p = {p[1:]}, OPT = {OPT}, solución {[I[i] for i in S]}, peso {val} "
          f"(fuerza bruta {fuerza_bruta(I, w)[0]})")
    dif = 0
    for _ in range(3000):
        n = rng.randint(0, 9)
        I = al_azar(rng, n)
        w = [rng.randint(0, 9) for _ in range(n)]
        v, S, *_ = dp(I, w)
        fb, _ = fuerza_bruta(I, w)
        dif += (v != fb) or not independiente(S, I) or sum(w[i] for i in S) != v
    print(f"    3000 instancias al azar (0 a 9 intervalos, pesos 0..9, con fines repetidos): {dif} diferencias con fuerza bruta")
    fig1(I3, w3, g3, o3, Ic, wc, gc, oc)
    I = [(0, 3), (1, 5), (4, 6), (3, 8), (6, 9), (8, 11)]
    w = [2, 4, 4, 7, 2, 3]
    val, S, orden, p, OPT = dp(I, w)
    fig2(I, w, S, orden, p, OPT)
    guardar_salida()
