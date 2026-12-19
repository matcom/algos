#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Genera las ilustraciones del tema 2 (Ilustraciones/ejercicio-XX-*.png).

Cada figura recibe el estado que calcularon las funciones de pruebas/: los
árboles, los emparejamientos, los conteos y las distribuciones salen de
correr ese código, no de números escritos a mano.

Uso:  python3 Ilustraciones/generar_ilustraciones.py
      python3 Ilustraciones/generar_ilustraciones.py --cuentas-ej9 R.json
            (R.json: lo que guarda `prueba_ejercicio_09.py --json R.json`; sin él,
             la figura del ejercicio 9 vuelve a correr las 10 000 corridas, ~3 min)
Necesita matplotlib.
"""

import importlib
import json
import math
import os
import random
import statistics as st
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import (Circle, Ellipse, FancyArrowPatch, FancyBboxPatch, Polygon,
                                Rectangle)
from matplotlib.ticker import FuncFormatter, NullFormatter

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "pruebas"))

TINTA, GRIS, SUAVE = "#233044", "#5b6b7f", "#ced4da"
FONDO, BORDE = "#f8f9fa", "#dee2e6"
VERDE, AZUL, ROJO, NARANJA, CELESTE = "#0f766e", "#4263eb", "#d62828", "#e8590c", "#edf2ff"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "mathtext.fontset": "dejavusans", "font.size": 10.5,
    "axes.edgecolor": "#adb5bd", "axes.labelcolor": TINTA, "xtick.color": GRIS,
    "ytick.color": GRIS, "axes.spines.top": False, "axes.spines.right": False,
})


def modulo(nombre):
    return importlib.import_module(nombre)


# ----------------------------------------------------------------------
# El lienzo: título, subtítulo y un pie en una caja, como en el tema 1
# ----------------------------------------------------------------------
def lienzo(titulo, subtitulo, alto=6.6):
    fig = plt.figure(figsize=(12, alto), dpi=200)
    fig.text(0.015, 0.975, titulo, fontsize=17, fontweight="bold", color=TINTA, va="top")
    fig.text(0.015, 0.925, subtitulo, fontsize=10.5, color=GRIS, va="top")
    return fig


def _palabras(texto):
    """'texto **negrita** texto' -> lista de (palabra, negrita, espacio_antes)."""
    salida, pendiente_espacio = [], False
    for i, tramo in enumerate(texto.split("**")):
        negrita = i % 2 == 1
        if tramo.startswith(" "):
            pendiente_espacio = True
        trozos = tramo.split(" ")
        for j, palabra in enumerate(trozos):
            if palabra == "":
                if j > 0:
                    pendiente_espacio = True
                continue
            salida.append((palabra, negrita, pendiente_espacio or (j > 0)))
            pendiente_espacio = False
        if tramo.endswith(" "):
            pendiente_espacio = True
    return salida


def pie(fig, texto, fs=10.5, alto_linea=0.037):
    """Una caja al pie con el texto ajustado al ancho; **así** va en negrita.
    Devuelve la altura (fracción de la figura) donde termina la caja."""
    if isinstance(texto, (list, tuple)):
        texto = " ".join(texto)
    r = fig.canvas.get_renderer()
    px = fig.bbox.width
    medidas = {}
    def ancho(palabra, negrita):
        clave = (palabra, negrita)
        if clave not in medidas:
            fp = FontProperties(family="DejaVu Sans", size=fs,
                                weight="bold" if negrita else "normal")
            medidas[clave] = r.get_text_width_height_descent(palabra, fp, ismath=False)[0] / px
        return medidas[clave]
    lineas, actual, x, limite = [], [], 0.0, 0.925
    for palabra, negrita, espacio in _palabras(texto):
        sep = ancho(" ", negrita) if (espacio and actual) else 0.0
        w = ancho(palabra, negrita)
        if actual and x + sep + w > limite:
            lineas.append(actual)
            actual, x, sep = [], 0.0, 0.0
        actual.append((x + sep, palabra, negrita))
        x += sep + w
    if actual:
        lineas.append(actual)
    h = 0.028 + alto_linea * len(lineas)
    fig.patches.append(FancyBboxPatch((0.015, 0.025), 0.97, h, transform=fig.transFigure,
                                      boxstyle="round,pad=0.004,rounding_size=0.012",
                                      facecolor=FONDO, edgecolor=BORDE, linewidth=1))
    for i, linea in enumerate(lineas):
        y = 0.025 + h - 0.022 - alto_linea * i - 0.019      # línea base común
        for x, palabra, negrita in linea:
            fig.text(0.03 + x, y, palabra, fontsize=fs, color=TINTA, va="baseline",
                     fontweight="bold" if negrita else "normal")
    return 0.025 + h


def comas(ax, ejes="y"):
    """Coma decimal en los rótulos de los ejes lineales."""
    f = FuncFormatter(lambda v, pos: f"{v:.10g}".replace(".", ","))
    if "x" in ejes:
        ax.xaxis.set_major_formatter(f)
    if "y" in ejes:
        ax.yaxis.set_major_formatter(f)


def aspecto(ax):
    """Cuántas unidades de y mide, en pantalla, una unidad de x (para dibujar círculos)."""
    caja_ = ax.get_position()
    ancho_in = caja_.width * ax.figure.get_figwidth()
    alto_in = caja_.height * ax.figure.get_figheight()
    (x0, x1), (y0, y1) = ax.get_xlim(), ax.get_ylim()
    return ((y1 - y0) / alto_in) / ((x1 - x0) / ancho_in)


def guardar(fig, nombre):
    fig.savefig(os.path.join(AQUI, nombre), dpi=200, facecolor="white")
    plt.close(fig)
    print("  ", nombre)


def caja(ax, x, y, texto, ancho, alto, color=AZUL, relleno=CELESTE, fs=10, negrita=False):
    ax.add_patch(FancyBboxPatch((x - ancho / 2, y - alto / 2), ancho, alto,
                                boxstyle="round,pad=0.02,rounding_size=0.06",
                                facecolor=relleno, edgecolor=color, linewidth=1.6))
    ax.text(x, y, texto, ha="center", va="center", fontsize=fs, color=TINTA,
            fontweight="bold" if negrita else "normal")


def flecha(ax, a, b, color=GRIS, estilo="-|>", lw=1.6, ls="-", curva=0.0):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle=estilo, mutation_scale=14, color=color,
                                 linewidth=lw, linestyle=ls,
                                 connectionstyle=f"arc3,rad={curva}"))


def nodo(ax, x, y, texto, color=TINTA, relleno="white", r=0.18, fs=11, lw=1.8, razon=None):
    if razon is None:
        ax.add_patch(Circle((x, y), r, facecolor=relleno, edgecolor=color, linewidth=lw,
                            zorder=3))
    else:                                   # ejes sin aspecto igual: compensar
        ax.add_patch(Ellipse((x, y), 2 * r, 2 * r * razon, facecolor=relleno, edgecolor=color,
                             linewidth=lw, zorder=3))
    ax.text(x, y, texto, ha="center", va="center", fontsize=fs, color=TINTA,
            fontweight="bold", zorder=4)


# ----------------------------------------------------------------------
# Ejercicio 1
# ----------------------------------------------------------------------
def ejercicio_01():
    P1 = modulo("prueba_ejercicio_01")
    p = P1.P
    AB = P1.multiplicar(P1.A, P1.B)
    D = P1.restar(P1.C, AB)
    C2 = [4, 15, 19, 16]
    D2 = P1.restar(C2, AB)

    fig = lienzo("Ejercicio 1 · Dónde dice «sí» la comprobación en Z₁₇",
                 "D(r) = C(r) − A(r)·B(r) mod 17 para los 17 valores de r. "
                 "La ronda dice «sí» exactamente donde D(r) = 0, es decir, en las raíces de D.")
    tope = pie(fig, [
        "**La afirmación del enunciado** tiene D = (x − 1)(x − 2): pasa en r = 1 y r = 2, con "
        "probabilidad 2/17 ≈ 0,118, por debajo de la cota d/p = 3/17",
        "porque los coeficientes de x³ coinciden y D tiene grado 2. **La peor afirmación de grado 3**, "
        "C' = 4 + 15x + 19x² + 16x³, tiene D' = x(x − 1)(x − 2)",
        "y pasa en tres puntos: 3/17, la cota exacta. **Un polinomio no nulo de grado ≤ 3 sobre un "
        "cuerpo no tiene más de 3 raíces.**"])
    filas = [("la afirmación del enunciado:  D = (x − 1)(x − 2)", D, AZUL),
             ("la afirmación más difícil de atrapar:  D' = x(x − 1)(x − 2)", D2, NARANJA)]
    alto = (0.86 - tope - 0.08) / 2
    for idx, (nombre, Dp, color) in enumerate(filas):
        ax = fig.add_axes([0.07, tope + 0.07 + (1 - idx) * (alto + 0.02), 0.9, alto - 0.075])
        vals = [P1.evaluar(Dp, r) for r in range(p)]
        ax.bar(range(p), vals, color=[VERDE if v == 0 else SUAVE for v in vals], width=0.72)
        ceros = [r for r, v in enumerate(vals) if v == 0]
        for r in ceros:
            ax.plot(r, 0.7, "o", color=VERDE, ms=10, zorder=3)
            ax.text(r, 2.4, "sí", ha="center", color=VERDE, fontweight="bold")
        ax.set_xticks(range(p))
        ax.set_ylim(0, 18)
        ax.set_xlim(-0.6, 16.6)
        ax.set_ylabel("D(r) mod 17")
        ax.set_title(f"{nombre}   →   pasa en {len(ceros)} de los 17 valores de r",
                     loc="left", fontsize=11.5, color=color, fontweight="bold")
        if idx == 1:
            ax.set_xlabel("r ∈ Z₁₇")
    guardar(fig, "ejercicio-01-valores-en-z17.png")

    # --- error contra rondas
    rng = random.Random(17)
    T = 60_000
    sim = []
    for k in (1, 2, 3):
        pasa = sum(all(P1.ronda(P1.A, P1.B, C2, rng.randrange(p)) for _ in range(k))
                   for _ in range(T))
        sim.append(pasa / T)
    fig = lienzo("Ejercicio 1 · Cuántas rondas hacen falta",
                 "Probabilidad de que una afirmación falsa pase k rondas, en escala logarítmica. "
                 "La línea punteada es el objetivo, 10⁻⁶.")
    tope = pie(fig, [
        "**Con rondas independientes** el error se multiplica: (3/17)^k para la peor afirmación. "
        "(3/17)^7 ≈ 5,3·10⁻⁶ no alcanza y (3/17)^8 ≈ 9,4·10⁻⁷ sí: **8 rondas**.",
        "La afirmación del enunciado, con 2/17 por ronda, se conforma con 7, pero quien comprueba no "
        "sabe qué afirmación recibió. **Con el mismo r en todas**",
        "las k rondas son la misma cuenta y el error se queda en el de una (capítulo 15, §6). Los "
        "rombos son una simulación con 60 000 repeticiones."])
    ax = fig.add_axes([0.08, tope + 0.09, 0.88, 0.86 - tope - 0.13])
    ks = list(range(1, 13))
    ax.semilogy(ks, [(3 / 17) ** k for k in ks], "o-", color=AZUL, lw=2,
                label="rondas independientes, la peor afirmación: (3/17)^k (la cota)")
    ax.semilogy(ks, [(2 / 17) ** k for k in ks], "s-", color=VERDE, lw=1.6,
                label="rondas independientes, la afirmación del enunciado: (2/17)^k")
    ax.semilogy(ks, [3 / 17] * len(ks), "-", color=ROJO, lw=2.2,
                label="el mismo r en todas las rondas: 3/17 para todo k")
    ax.semilogy([1, 2, 3], sim, "D", color=TINTA, ms=7, mfc="white", mew=1.6,
                label="simulación, rondas independientes (peor afirmación)")
    ax.axhline(1e-6, ls="--", color=GRIS, lw=1.3)
    ax.text(12.3, 1.25e-6, "10⁻⁶", color=GRIS, va="bottom", ha="right")
    ax.annotate("k = 8:  (3/17)⁸ ≈ 9,4·10⁻⁷", xy=(8, (3 / 17) ** 8), xytext=(8.6, 3e-5),
                color=AZUL, fontweight="bold", arrowprops=dict(arrowstyle="-|>", color=AZUL))
    ax.set_xticks(ks)
    ax.set_xlabel("rondas k")
    ax.set_ylabel("probabilidad de pasar todas")
    ax.set_ylim(3e-12, 1)
    ax.legend(loc="lower left", frameon=False, fontsize=10)
    guardar(fig, "ejercicio-01-rondas.png")


# ----------------------------------------------------------------------
# Ejercicio 2
# ----------------------------------------------------------------------
def dibujar_abb(ax, arbol, f, color, con_aportes=True):
    def recorrer(T, prof):
        if T is None:
            return
        k, izq, der = T
        for hijo in (izq, der):
            if hijo is not None:
                ax.plot([k, hijo[0]], [-prof, -(prof + 1)], color=SUAVE, lw=2, zorder=1)
        nodo(ax, k, -prof, str(k), color=color, r=0.2)
        ax.text(k, -prof - 0.33, f"f = {f[k - 1]}", ha="center", va="top", fontsize=9.5,
                color=GRIS)
        if con_aportes:
            ax.text(k + 0.26, -prof + 0.12, f"{f[k - 1]}·{prof + 1}", fontsize=9, color=color)
        recorrer(izq, prof + 1)
        recorrer(der, prof + 1)
    recorrer(arbol, 0)
    ax.set_xlim(0.3, len(f) + 0.8)
    ax.set_ylim(-2.75, 0.45)
    ax.set_aspect("equal")
    ax.axis("off")


def ejercicio_02():
    P2 = modulo("prueba_ejercicio_02")
    f1, f2 = [4, 3, 2], [4, 2, 5]
    _, K1 = P2.abb_optimo(f1)
    _, K2 = P2.abb_optimo(f2)
    casos = [("regla (i), f = (4, 3, 2)", f1, P2.goloso(f1, "i")[1], P2.arbol_de_K(K1, 0, 3)),
             ("regla (ii), f = (4, 2, 5)", f2, P2.goloso(f2, "ii")[1], P2.arbol_de_K(K2, 0, 3))]
    fig = lienzo("Ejercicio 2 · Los dos golosos y sus contraejemplos",
                 "Cada árbol con las claves en orden de izquierda a derecha; junto a cada clave, "
                 "su aporte f·(profundidad + 1) al costo.")
    tope = pie(fig, [
        "**Regla (i), la más buscada arriba:** con (4, 3, 2) arma la cadena 1 → 2 → 3, de costo "
        "4 + 6 + 6 = 16; el óptimo pone la 2 en la raíz: 3 + 8 + 4 = 15.",
        "**Regla (ii), equilibrar el peso:** con (4, 2, 5) la raíz 2 deja subárboles de peso 4 y 5 "
        "(el mínimo del más pesado, sin empates) y cuesta 20;",
        "el óptimo es el zigzag 3 → 1 → 2, de costo 19. Cada instancia rompe a una regla y no a la "
        "otra; con dos claves las dos reglas son siempre óptimas."])
    alto = (0.88 - tope) / 2
    for fila, (nombre, f, Tg, To) in enumerate(casos):
        for col, (T, etiqueta, color) in enumerate(((Tg, "goloso", ROJO), (To, "óptimo", VERDE))):
            ax = fig.add_axes([0.03 + col * 0.49, tope + (1 - fila) * alto + 0.005, 0.46,
                               alto - 0.05])
            dibujar_abb(ax, T, f, color)
            ax.set_title(f"{nombre} · {etiqueta}: costo {P2.costo(T, f)}", fontsize=11.5,
                         color=color, fontweight="bold", loc="left")
    guardar(fig, "ejercicio-02-contraejemplos.png")

    # --- la rotación
    fig = lienzo("Ejercicio 2 · El intercambio que no se puede escribir",
                 "Subir la clave más buscada m sobre su padre p es una rotación: conserva el orden, "
                 "pero mueve subárboles enteros.")
    tope = pie(fig, [
        "**La rotación cambia el costo en  Δ = f(p) + w(C) − f(m) − w(A):** sube m con todo A, baja "
        "p con todo C, y B se queda donde estaba.",
        "La regla (i) solo garantiza f(m) ≥ f(p); nada compara w(C) con w(A). En el capítulo 9 el "
        "intercambio de dos tareas vecinas no movía a nadie más;",
        "aquí subir una clave baja un subárbol entero. **En el óptimo de (4, 3, 2): Δ = 3 + 2 − 4 − 0 "
        "= +1**, y el costo pasa de 15 a 16."])
    ax = fig.add_axes([0.02, tope + 0.305, 0.96, 0.845 - tope - 0.305])
    ax.axis("off")
    ax.set_xlim(-0.6, 9.6)
    ax.set_ylim(-2.95, 0.75)
    ax.set_aspect("equal")

    def triangulo(x, y, texto, color):
        ax.add_patch(Polygon([(x, y + 0.25), (x - 0.42, y - 0.55), (x + 0.42, y - 0.55)],
                             facecolor="white", edgecolor=color, linewidth=1.8, zorder=2))
        ax.text(x, y - 0.25, texto, ha="center", va="center", fontsize=11, color=color,
                fontweight="bold", zorder=3)

    # antes: p(m(A, B), C)
    for a, b in (((2.0, 0), (1.1, -1.1)), ((2.0, 0), (2.9, -1.35)), ((1.1, -1.1), (0.5, -2.25)),
                 ((1.1, -1.1), (1.7, -2.25))):
        ax.plot(*zip(a, b), color=SUAVE, lw=2, zorder=1)
    nodo(ax, 2.0, 0, "p", color=ROJO, r=0.25)
    nodo(ax, 1.1, -1.1, "m", color=VERDE, r=0.25)
    triangulo(2.9, -1.35, "C", ROJO)
    triangulo(0.5, -2.25, "A", VERDE)
    triangulo(1.7, -2.25, "B", GRIS)
    ax.text(1.7, 0.45, "antes", ha="center", color=GRIS, fontsize=11)
    flecha(ax, (3.9, -1.0), (5.1, -1.0), color=TINTA, lw=2)
    ax.text(4.5, -0.7, "rotación", ha="center", color=TINTA, fontsize=10.5)
    # después: m(A, p(B, C))
    for a, b in (((7.0, 0), (6.1, -1.35)), ((7.0, 0), (7.9, -1.1)), ((7.9, -1.1), (7.3, -2.25)),
                 ((7.9, -1.1), (8.5, -2.25))):
        ax.plot(*zip(a, b), color=SUAVE, lw=2, zorder=1)
    nodo(ax, 7.0, 0, "m", color=VERDE, r=0.25)
    nodo(ax, 7.9, -1.1, "p", color=ROJO, r=0.25)
    triangulo(6.1, -1.35, "A", VERDE)
    triangulo(7.3, -2.25, "B", GRIS)
    triangulo(8.5, -2.25, "C", ROJO)
    ax.text(7.3, 0.45, "después", ha="center", color=GRIS, fontsize=11)
    ax.text(4.5, -2.0, "verde: sube un nivel\nrojo: baja un nivel\ngris: se queda",
            ha="center", va="center", fontsize=10, color=GRIS, linespacing=1.5)

    # la instancia concreta
    f = [4, 3, 2]
    _, K = P2.abb_optimo(f)
    T_opt = P2.arbol_de_K(K, 0, 3)
    T_sub = P2.subir_hijo(T_opt, "izq")
    for col, (T, texto, color) in enumerate(((T_opt, "óptimo de (4, 3, 2): costo", VERDE),
                                            (T_sub, "tras subir la clave 1: costo", ROJO))):
        axt = fig.add_axes([0.08 + col * 0.47, tope + 0.01, 0.36, 0.25])
        dibujar_abb(axt, T, f, color)
        axt.set_title(f"{texto} {P2.costo(T, f)}", fontsize=11, color=color, fontweight="bold",
                      loc="left")
    guardar(fig, "ejercicio-02-rotacion.png")


# ----------------------------------------------------------------------
# Ejercicio 3
# ----------------------------------------------------------------------
def ejercicio_03():
    P3 = modulo("prueba_ejercicio_03")
    fig = lienzo("Ejercicio 3 · De Monte Carlo a Las Vegas: repetir hasta que el verificador acepte",
                 "Izquierda: el algoritmo. Derecha: el número de vueltas N con éxito p = 0,2 por "
                 "vuelta, medido en 40 000 ejecuciones contra la geométrica.")
    tope = pie(fig, [
        "**Pr[N ≥ i] ≤ (1 − p)^(i−1)**, así que E[N] = Σ Pr[N ≥ i] ≤ 1/p y el tiempo esperado es a "
        "lo sumo (T + T')/p, para toda entrada.",
        "La cuenta pide que cada vuelta use **monedas nuevas**: con las mismas, todas devuelven el "
        "mismo objeto y, si está mal, el ciclo no termina nunca.",
        "Medido con p = 0,3 y la misma semilla en cada vuelta: 2 765 de 4 000 ejecuciones no "
        "terminaron (1 − p = 0,7)."])
    ax = fig.add_axes([0.01, tope + 0.02, 0.47, 0.84 - tope])
    ax.axis("off")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    caja(ax, 1.3, 8.2, "entrada x", 2.0, 1.0)
    caja(ax, 5.0, 8.2, "o ← M(x)\ncon monedas nuevas", 3.6, 1.5)
    caja(ax, 5.0, 5.2, "¿V(x, o) acepta?", 3.6, 1.1, color=TINTA, relleno="white")
    caja(ax, 5.0, 2.3, "devolver o\n(siempre correcto)", 3.6, 1.4, color=VERDE, relleno="#e6fcf5")
    flecha(ax, (2.3, 8.2), (3.2, 8.2), color=TINTA)
    flecha(ax, (5.0, 7.45), (5.0, 5.75), color=TINTA)
    flecha(ax, (5.0, 4.65), (5.0, 3.0), color=VERDE, lw=2)
    ax.text(5.25, 3.85, "sí", color=VERDE, fontweight="bold")
    ax.plot([6.8, 7.9, 7.9], [5.2, 5.2, 8.2], color=ROJO, lw=2)
    flecha(ax, (7.9, 8.2), (6.85, 8.2), color=ROJO, lw=2)
    ax.text(8.1, 6.7, "no: otra\nvuelta", color=ROJO, fontweight="bold", ha="left",
            va="center")
    ax.text(5.0, 9.35, "cuesta ≤ T; acierta con prob. ≥ p", fontsize=9.5, color=GRIS,
            ha="center")
    ax.text(3.0, 5.2, "≤ T'", fontsize=9.5, color=GRIS, ha="right", va="center")
    ax.text(0.3, 0.6, "error plantado: reusar las monedas → la misma o en todas las vueltas",
            fontsize=9.5, color=ROJO)

    p = 0.2
    rng = random.Random(1)
    M = lambda x, monedas: monedas.random() < p
    V = lambda x, o: o
    Ns = [P3.las_vegas(M, V, None, rng)[1] for _ in range(40_000)]
    ax2 = fig.add_axes([0.57, tope + 0.10, 0.40, 0.70 - tope])
    imax = 20
    medidas = [sum(N == i for N in Ns) / len(Ns) for i in range(1, imax + 1)]
    ax2.bar(range(1, imax + 1), medidas, color=SUAVE, width=0.75, label="medido")
    ax2.plot(range(1, imax + 1), [p * (1 - p) ** (i - 1) for i in range(1, imax + 1)], "o-",
             color=AZUL, ms=4.5, lw=1.6, label="p(1 − p)^(i−1)")
    media = sum(Ns) / len(Ns)
    ax2.axvline(media, color=VERDE, lw=2)
    ax2.text(media + 0.4, 0.17, f"media medida {media:.2f}\n1/p = 5".replace(".", ","),
             color=VERDE, fontweight="bold")
    ax2.set_xlabel("vueltas N")
    ax2.set_ylabel("fracción de ejecuciones")
    ax2.set_xticks([1, 5, 10, 15, 20])
    comas(ax2)
    ax2.legend(frameon=False, loc="upper right")
    guardar(fig, "ejercicio-03-ciclo-las-vegas.png")

    # --- la ida y la vuelta
    fig = lienzo("Ejercicio 3 · Las Vegas → Monte Carlo → Las Vegas",
                 "Cortar en 2T y reiniciar con monedas nuevas devuelve un Las Vegas: la misma media "
                 "salvo una constante, y una cola exponencial.")
    tope = pie(fig, [
        "**(a) aplicado al algoritmo del ejercicio 7 del capítulo 8** da tiempo esperado ≤ (2T + "
        "O(1))/(1/2) = 4T, porque cobra 2T a cada vuelta.",
        "**Con Wald**, una vuelta cuesta min(X, 2T), cuya media es ≤ T, y E[N] ≤ 2: el total es ≤ 2T. "
        "La distribución de dos puntos (derecha) se acerca a 2T",
        "cuando ε → 0, así que 2T no se puede mejorar. Y la cola: Pr[tiempo > 2kT] ≤ 2^(−k), mientras "
        "que de L solo se sabía Markov."])
    ax = fig.add_axes([0.01, tope + 0.02, 0.50, 0.84 - tope])
    ax.axis("off")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    caja(ax, 5, 8.7, "L · Las Vegas\nE[tiempo] ≤ T, siempre correcto", 6.4, 1.3)
    caja(ax, 5, 5.2, "L₂T · Monte Carlo\ntiempo ≤ 2T siempre; responde con prob. ≥ 1/2\n"
                     "y, si no, dice «no sé»", 7.6, 1.6, color=NARANJA, relleno="#fff4e6")
    caja(ax, 5, 1.5, "Las Vegas otra vez\nE[tiempo] ≤ 4T por (a), ≤ 2T por Wald\n"
                     "Pr[tiempo > 2kT] ≤ 2^(−k)", 7.6, 1.7, color=VERDE, relleno="#e6fcf5")
    flecha(ax, (5, 8.0), (5, 6.05), color=TINTA, lw=2)
    ax.text(5.25, 7.0, "cortar en 2T (Markov)", color=TINTA, fontsize=10)
    flecha(ax, (5, 4.35), (5, 2.4), color=TINTA, lw=2)
    ax.text(5.25, 3.45, "repetir con monedas nuevas hasta que\nresponda: (a) con V = «¿no dijo "
            "no sé?»", color=TINTA, fontsize=10, va="center")

    epsilons = [0.3, 0.1, 0.03, 0.01, 0.003, 0.001]
    rng = random.Random(4)
    T = 1.0
    puntos = []
    for e in epsilons:
        L = T / (0.5 - e)
        total, R = 0.0, 30_000
        for _ in range(R):
            t_ = 0.0
            while True:
                x = 0.0 if rng.random() < 0.5 + e else L
                if x <= 2 * T:
                    t_ += x
                    break
                t_ += 2 * T
            total += t_
        puntos.append(total / R)
    ax2 = fig.add_axes([0.58, tope + 0.10, 0.39, 0.70 - tope])
    xs = [10 ** (-3.2 + 0.02 * i) for i in range(150) if 10 ** (-3.2 + 0.02 * i) < 0.49]
    ax2.semilogx(xs, [2 * (0.5 - e) / (0.5 + e) for e in xs], color=VERDE, lw=2,
                 label="exacto: 2T(1/2 − ε)/(1/2 + ε)")
    ax2.semilogx(epsilons, puntos, "D", color=TINTA, mfc="white", mew=1.5, ms=7,
                 label="simulado (30 000 por punto)")
    ax2.axhline(2, color=AZUL, ls="--", lw=1.5)
    ax2.text(0.02, 2.1, "Wald: 2T", color=AZUL, fontweight="bold")
    ax2.axhline(4, color=ROJO, ls="--", lw=1.5)
    ax2.text(0.02, 4.1, "parte (a): 4T", color=ROJO, fontweight="bold")
    ax2.set_ylim(0, 4.6)
    ax2.set_xlabel("ε  (X = 0 con prob. 1/2 + ε;  X = T/(1/2 − ε) si no)")
    ax2.set_ylabel("tiempo esperado con reinicios / T")
    ax2.legend(frameon=False, loc="lower left")
    guardar(fig, "ejercicio-03-ida-y-vuelta.png")


# ----------------------------------------------------------------------
# Ejercicio 4
# ----------------------------------------------------------------------
def barra(ax, s, f, y, texto, color, relleno, alto=0.55, fs=10):
    ax.add_patch(FancyBboxPatch((s, y - alto / 2), f - s, alto,
                                boxstyle="round,pad=0,rounding_size=0.12",
                                facecolor=relleno, edgecolor=color, linewidth=1.8))
    ax.text((s + f) / 2, y, texto, ha="center", va="center", fontsize=fs, color=TINTA)


def ejercicio_04():
    P4 = modulo("prueba_ejercicio_04")
    fig = lienzo("Ejercicio 4 · Intervalos: el intercambio que falla y los dos golosos con pesos",
                 "Intervalos semiabiertos [s, f) sobre una recta de tiempo; [0, 2) y [2, 4) no se "
                 "solapan.")
    tope = pie(fig, [
        "**(a) (I3) falla:** A = {[0, 4)} y B = {[0, 2), [2, 4)} son independientes y |A| < |B|, pero "
        "[0, 4) se solapa con los dos intervalos de B.",
        "**(c) Con pesos**, el goloso por peso toma [0, 4) (peso 3) y pierde 2 + 2 = 4, que son "
        "justo los pesos del Teorema 2 del capítulo 10;",
        "el que termina primero toma [0, 2) (peso 1) y pierde [1, 3) (peso 10): ignora los pesos. "
        "Los dos son golosos de otro problema."])
    E3 = [(0, 4), (0, 2), (2, 4)]
    assert not any(P4.independiente([E3[0], e]) for e in E3[1:])
    ax = fig.add_axes([0.04, tope + 0.06, 0.44, 0.76 - tope])
    ax.set_xlim(-0.3, 4.6)
    ax.set_ylim(-0.2, 3.2)
    barra(ax, 0, 4, 2.4, "x = [0, 4)", AZUL, CELESTE)
    barra(ax, 0, 2, 1.2, "y = [0, 2)", VERDE, "#e6fcf5")
    barra(ax, 2, 4, 1.2, "z = [2, 4)", VERDE, "#e6fcf5")
    ax.text(4.15, 2.4, "A", fontsize=15, fontweight="bold", color=AZUL, va="center")
    ax.text(4.15, 1.2, "B", fontsize=15, fontweight="bold", color=VERDE, va="center")
    for xm in (1, 3):
        ax.plot([xm, xm], [1.5, 2.1], color=ROJO, lw=2, ls=":")
        ax.text(xm + 0.08, 1.8, "se solapan", color=ROJO, fontsize=9.5, va="center")
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_xticks(range(5))
    ax.set_title("(a) A ∪ {y} y A ∪ {z} no son independientes", loc="left", fontsize=11.5,
                 color=TINTA, fontweight="bold")

    ax2 = fig.add_axes([0.54, tope + 0.06, 0.43, 0.76 - tope])
    ax2.set_xlim(-0.3, 4.6)
    ax2.set_ylim(-0.4, 4.6)
    w = [3, 2, 2]
    G = P4.goloso_generico(E3, w, lambda i: i)
    barra(ax2, 0, 4, 3.9, "[0, 4)  peso 3   ← el goloso", ROJO, "#fff5f5")
    barra(ax2, 0, 2, 3.1, "[0, 2)  peso 2", VERDE, "#e6fcf5")
    barra(ax2, 2, 4, 3.1, "[2, 4)  peso 2", VERDE, "#e6fcf5")
    ax2.text(4.1, 3.5, f"{sum(w[i] for i in G)} < 4", fontsize=12, fontweight="bold", color=ROJO,
             va="center")
    E2, w2 = [(0, 2), (1, 3)], [1, 10]
    Tp = P4.termina_primero(E2)
    barra(ax2, 0, 2, 1.4, "[0, 2)  peso 1", ROJO, "#fff5f5")
    ax2.text(2.1, 1.4, "← termina primero", color=ROJO, va="center", fontsize=10)
    barra(ax2, 1, 3, 0.5, "[1, 3)  peso 10", VERDE, "#e6fcf5")
    ax2.text(3.3, 0.95, f"{sum(w2[i] for i in Tp)} < 10", fontsize=12, fontweight="bold",
             color=ROJO, va="center")
    ax2.axhline(2.25, color=BORDE, lw=1)
    ax2.set_yticks([])
    ax2.spines["left"].set_visible(False)
    ax2.set_xticks(range(5))
    ax2.set_title("(c) goloso por peso (arriba) y el que termina primero (abajo)", loc="left",
                  fontsize=11.5, color=TINTA, fontweight="bold")
    guardar(fig, "ejercicio-04-intercambio.png")

    # --- la DP
    E = [(1, 4), (0, 5), (2, 7), (5, 9), (9, 12), (10, 13), (9, 14)]
    w = [3, 4, 8, 6, 7, 8, 1]
    valor, elegidos = P4.dp_intervalos(E, w)
    fines = [f for _, f in E]
    p = [sum(1 for x in fines if x <= s) for s, _ in E]
    OPT = [0]
    for j in range(len(E)):
        OPT.append(max(OPT[j], w[j] + OPT[p[j]]))
    assert OPT[-1] == valor == 18
    fig = lienzo("Ejercicio 4 · La programación dinámica de los intervalos con pesos",
                 "Siete intervalos ordenados por fin (de abajo hacia arriba). p(j) cuenta los que "
                 "terminan a más tardar cuando empieza j: son un prefijo.")
    tope = pie(fig, [
        "**OPT(j) = max(OPT(j − 1),  w(j) + OPT(p(j)))**. Si j entra, todo lo que lo acompaña cae en "
        "el prefijo 1..p(j) (lema de la frontera); si no, queda 1..j − 1.",
        f"El óptimo, en verde, pesa {valor} y usa los intervalos {', '.join(str(j + 1) for j in sorted(E.index(E[i]) for i in elegidos))}"
        "; la reconstrucción baja desde j = 7 saltando a p(j) cada vez que toma un intervalo.",
        "El goloso por peso y el que termina primero obtienen 16 en esta instancia."])
    ax = fig.add_axes([0.05, tope + 0.05, 0.70, 0.80 - tope])
    ax.set_xlim(-0.5, 16.8)
    ax.set_ylim(0.3, len(E) + 0.8)
    for j, (s, f) in enumerate(E):
        dentro = j in elegidos
        barra(ax, s, f, j + 1, f"{j + 1}:  w = {w[j]}", VERDE if dentro else GRIS,
              "#e6fcf5" if dentro else "white", alto=0.6)
        if dentro and p[j] > 0:
            flecha(ax, (14.35, j + 1), (14.35, p[j] + 0.08), color=VERDE, lw=1.8, curva=-0.45)
            ax.text(15.25, (j + 1 + p[j]) / 2, f"p({j + 1}) = {p[j]}", color=VERDE,
                    fontsize=9.5, va="center", ha="left", fontweight="bold")
    ax.set_yticks(range(1, len(E) + 1))
    ax.set_yticklabels([f"j = {j}" for j in range(1, len(E) + 1)])
    ax.set_xticks(range(0, 15))
    ax.spines["bottom"].set_bounds(0, 14)
    ax.set_xlabel("tiempo")
    axt = fig.add_axes([0.77, tope + 0.05, 0.21, 0.80 - tope])
    axt.axis("off")
    axt.set_xlim(0, 3)
    axt.set_ylim(0.3, len(E) + 0.8)
    axt.text(0.4, len(E) + 0.55, "p(j)", ha="center", fontweight="bold", color=TINTA)
    axt.text(1.7, len(E) + 0.55, "OPT(j)", ha="center", fontweight="bold", color=TINTA)
    for j in range(len(E)):
        axt.text(0.4, j + 1, str(p[j]), ha="center", va="center", fontsize=11, color=GRIS)
        axt.text(1.7, j + 1, str(OPT[j + 1]), ha="center", va="center", fontsize=11,
                 color=VERDE if j in elegidos else TINTA, fontweight="bold")
    guardar(fig, "ejercicio-04-dp.png")


# ----------------------------------------------------------------------
# Ejercicio 5
# ----------------------------------------------------------------------
def ejercicio_05():
    P5 = modulo("prueba_ejercicio_05")
    L, R, xy, orden = P5.escaleras([3])
    n, A = P5.red_bipartita(L, R, xy, orden)
    fases, _ = P5.dinic_por_fases(n, A, 0, n - 1)
    M1 = P5.emparejamiento(n, A, fases[0][2], L)
    fig = lienzo("Ejercicio 5 · El emparejamiento de Dinic fase por fase",
                 "Izquierda: la escalera de 3 después de la primera fase. Derecha: |M| / |M*| "
                 "después de p fases en la familia ajustada, contra la cota p/(p + 1).")
    tope = pie(fig, [
        "**Después de la fase 1, M es maximal** (el flujo es bloqueante en un grafo de niveles que es "
        "la red entera): ninguna arista tiene los dos extremos libres.",
        "El único camino de aumento usa j = 2 aristas de M y mide 2j + 3 = 7 en la residual: "
        "**las distancias son impares**, suben de a 2, y tras p fases",
        "**|M| ≥ p/(p + 1)·|M*|.** Escaleras de tamaños 1..p más N copias de la de tamaño p + 1 se "
        "acercan a la cota cuando N crece."])
    ax = fig.add_axes([0.02, tope + 0.03, 0.40, 0.82 - tope])
    ax.axis("off")
    ax.set_xlim(-0.8, 2.8)
    ax.set_ylim(-3.6, -0.3)
    posx = {x: (0, -(x + 1)) for x in range(L)}
    posy = {y: (2, -(y + 1)) for y in range(R)}
    for x, y in xy:
        enM = (x, y) in M1
        ax.plot([posx[x][0], posy[y][0]], [posx[x][1], posy[y][1]],
                color=VERDE if enM else SUAVE, lw=4 if enM else 1.8, zorder=1)
    libres_x = set(range(L)) - {x for x, _ in M1}
    libres_y = set(range(R)) - {y for _, y in M1}
    for x in range(L):
        nodo(ax, *posx[x], f"x{x + 1}", color=ROJO if x in libres_x else TINTA, r=0.22, fs=10)
    for y in range(R):
        nodo(ax, *posy[y], f"y{y + 1}", color=ROJO if y in libres_y else TINTA, r=0.22, fs=10)
    camino = [posx[0], posy[0], posx[1], posy[1], posx[2], posy[2]]
    ax.plot([c[0] for c in camino], [c[1] for c in camino], color=ROJO, lw=14, alpha=0.13,
            solid_capstyle="round", zorder=0)
    for a, b in zip(camino[0::2], camino[1::2]):       # las aristas fuera de M del camino
        ax.plot([a[0], b[0]], [a[1], b[1]], color=ROJO, lw=2, ls="--", zorder=2)
    ax.text(1.0, -0.45, "verde: M tras la fase 1  ·  rojo: libres", ha="center", fontsize=9.5,
            color=GRIS)
    ax.text(1.0, -3.55, "camino de aumento x1 → y1 ⇒ x2 → y2 ⇒ x3 → y3  (j = 2)", ha="center",
            fontsize=9.5, color=ROJO)

    ax2 = fig.add_axes([0.50, tope + 0.10, 0.47, 0.72 - tope])
    ancho = 0.25
    for i, N in enumerate((1, 10, 100)):
        razones = []
        for pp in (1, 2, 3, 4):
            L_, R_, xy_, o_ = P5.escaleras(list(range(1, pp + 1)) + [pp + 1] * N)
            n_, A_ = P5.red_bipartita(L_, R_, xy_, o_)
            fs_, (_, _, cap_fin) = P5.dinic_por_fases(n_, A_, 0, n_ - 1)
            Mp = len(P5.emparejamiento(n_, A_, fs_[pp - 1][2], L_))
            Ms = len(P5.emparejamiento(n_, A_, cap_fin, L_))
            razones.append(Mp / Ms)
        ax2.bar([pp + (i - 1) * ancho for pp in (1, 2, 3, 4)], razones, width=ancho * 0.92,
                color=[SUAVE, "#91a7ff", AZUL][i], label=f"N = {N}")
    for pp in (1, 2, 3, 4):
        ax2.plot([pp - 0.45, pp + 0.45], [pp / (pp + 1)] * 2, color=ROJO, lw=2.4)
    ax2.plot([], [], color=ROJO, lw=2.4, label="cota p/(p + 1)")
    ax2.set_ylim(0.4, 1.0)
    comas(ax2)
    ax2.set_xticks([1, 2, 3, 4])
    ax2.set_xlabel("fases p")
    ax2.set_ylabel("|M| / |M*| tras p fases")
    ax2.legend(frameon=False, ncol=4, loc="upper left", fontsize=9.5)
    guardar(fig, "ejercicio-05-fases.png")


# ----------------------------------------------------------------------
# Ejercicio 6
# ----------------------------------------------------------------------
def ejercicio_06():
    P6 = modulo("prueba_ejercicio_06")
    t, d = [2, 1, 1], [2, 2, 2]
    fig = lienzo("Ejercicio 6 · Tres tareas que rompen el intercambio",
                 "Duraciones t = (2, 1, 1), todos los plazos en 2. Cada fila es un conjunto atendido "
                 "por plazo, sin huecos, desde el instante 0.")
    tope = pie(fig, [
        "**A = {1} y B = {2, 3} son factibles y |A| < |B|**, pero agregar a A cualquier tarea de B "
        "deja 3 unidades de trabajo antes del plazo 2.",
        "(I3) cuenta tareas y la factibilidad mide trabajo: B tiene más tareas que A y **la misma "
        "carga**. Con duraciones iguales una tarea mide justo",
        "una unidad de hueco y el matroide vuelve; con duraciones distintas, con todos los plazos "
        "iguales, el problema es la mochila."])
    filas = [("A = {1}", [0]), ("B = {2, 3}", [1, 2]), ("A ∪ {2}", [0, 1]), ("A ∪ {3}", [0, 2])]
    ax = fig.add_axes([0.13, tope + 0.09, 0.84, 0.75 - tope])
    ax.set_xlim(0, 4.2)
    ax.set_ylim(0.3, len(filas) + 0.7)
    for r, (nombre, S) in enumerate(filas):
        y = len(filas) - r
        inicio = 0
        ok = P6.factible_edf(S, t, d)
        for i in sorted(S, key=lambda i: d[i]):
            fin = inicio + t[i]
            tarde = fin > d[i]
            barra(ax, inicio + 0.02, fin - 0.02, y, f"tarea {i + 1}",
                  ROJO if tarde else (AZUL if i == 0 else VERDE),
                  "#fff5f5" if tarde else (CELESTE if i == 0 else "#e6fcf5"), alto=0.55)
            inicio = fin
        carga = sum(t[i] for i in S if d[i] <= 2)
        ax.text(3.12, y, ("factible" if ok else "no factible") + f"\ncarga antes de 2: {carga}",
                va="center", fontsize=10, color=VERDE if ok else ROJO, fontweight="bold")
    ax.axvline(2, color=ROJO, ls="--", lw=1.8)
    ax.text(2.03, len(filas) + 0.5, "plazo de las tres: 2", color=ROJO, fontsize=10)
    ax.set_yticks([len(filas) - r for r in range(len(filas))])
    ax.set_yticklabels([n for n, _ in filas], fontsize=11)
    ax.set_xticks([0, 1, 2, 3])
    ax.spines["bottom"].set_bounds(0, 3)
    ax.set_xlabel("tiempo")
    guardar(fig, "ejercicio-06-tres-tareas.png")


# ----------------------------------------------------------------------
# Ejercicio 7
# ----------------------------------------------------------------------
def ejercicio_07():
    P7 = modulo("prueba_ejercicio_07")
    P3, w3 = [-1, 0, 1], [2, 3, 2]
    G = P7.goloso_borrar(P3, w3)
    hijos = P7.hijos_de(P3)
    tom, no = [0] * 3, [0] * 3
    for v in reversed(range(3)):
        tom[v] = w3[v] + sum(no[c] for c in hijos[v])
        no[v] = sum(max(tom[c], no[c]) for c in hijos[v])
    fig = lienzo("Ejercicio 7 · El camino de tres vértices con los pesos del Teorema 2",
                 "A = {b} y B = {a, c} rompen (I3); el Teorema 2 del capítulo 10 da a b el peso "
                 "a + 2 = 3 y a los de B el peso a + 1 = 2.")
    tope = pie(fig, [
        "**El goloso toma b (3) y borra a sus dos vecinos: 3.** La recurrencia del capítulo 11, §3, "
        "enraizada en a, guarda en cada vértice tom | no:",
        f"c = {tom[2]} | {no[2]}, b = {tom[1]} | {no[1]}, a = {tom[0]} | {no[0]}. "
        f"**La respuesta es max({tom[0]}, {no[0]}) = {max(tom[0], no[0])}: el conjunto {{a, c}}.** "
        "La opción «b sin tomar» sobrevive hasta la raíz;",
        "el goloso la descarta en su primera decisión."])
    nombres = "abc"
    for col, titulo in enumerate(("el goloso: 3", f"la recurrencia: {max(tom[0], no[0])}")):
        ax = fig.add_axes([0.03 + col * 0.49, tope + 0.05, 0.46, 0.78 - tope])
        ax.axis("off")
        ax.set_xlim(-0.6, 2.6)
        ax.set_ylim(-1.3, 0.9)
        ax.set_aspect("equal")
        ax.plot([0, 2], [0, 0], color=SUAVE, lw=3, zorder=1)
        for v in range(3):
            if col == 0:
                tomado = v in G
                color = ROJO if tomado else GRIS
                relleno = "#fff5f5" if tomado else "white"
            else:
                tomado = v in (0, 2)
                color = VERDE if tomado else GRIS
                relleno = "#e6fcf5" if tomado else "white"
            nodo(ax, v, 0, nombres[v], color=color, relleno=relleno, r=0.24, lw=2.4)
            ax.text(v, 0.42, f"w = {w3[v]}", ha="center", fontsize=11, color=TINTA)
            if col == 0 and not tomado:
                ax.text(v, -0.55, "borrado", ha="center", fontsize=10.5, color=GRIS)
            if col == 1:
                ax.text(v, -0.55, f"{tom[v]} | {no[v]}", ha="center", fontsize=11.5,
                        color=VERDE if tomado else TINTA, fontweight="bold")
        ax.set_title(titulo, loc="left", fontsize=12.5, fontweight="bold",
                     color=ROJO if col == 0 else VERDE)
        if col == 1:
            ax.text(1, -1.05, "tom | no  (raíz en a)", ha="center", fontsize=10, color=GRIS)
    guardar(fig, "ejercicio-07-camino.png")

    # --- estrellas
    fig = lienzo("Ejercicio 7 · Estrellas: el goloso obtiene tan poco como se quiera",
                 "Izquierda: la estrella con centro de peso 2 y 8 hojas de peso 1. Derecha: la razón "
                 "goloso/óptimo según el número de hojas k.")
    tope = pie(fig, [
        "**El goloso toma el centro (el más pesado) y borra las k hojas: obtiene 2 contra k.** La "
        "razón 2/k baja a 0, y con el centro de peso 1 + ε",
        "se pega a la cota **1/Δ**: el goloso nunca obtiene menos que 1/Δ del óptimo, porque cada "
        "vértice que toma bloquea a lo sumo Δ vecinos más livianos.",
        "Por eso la familia necesita grado grande; y por eso las estrellas atrapan a este goloso (86 y "
        "27 de 100) y no al error plantado del capítulo 11, §5."])
    ax = fig.add_axes([0.02, tope + 0.03, 0.42, 0.82 - tope])
    ax.axis("off")
    ax.set_aspect("equal")
    k = 8
    padre, w = [-1] + [0] * k, [2] + [1] * k
    G = P7.goloso_borrar(padre, w)
    assert G == [0]
    for i in range(k):
        ang = 2 * math.pi * i / k
        x, y = 1.6 * math.cos(ang), 1.6 * math.sin(ang)
        ax.plot([0, x], [0, y], color=SUAVE, lw=2, zorder=1)
        nodo(ax, x, y, "1", color=VERDE, relleno="#e6fcf5", r=0.25)
    nodo(ax, 0, 0, "2", color=ROJO, relleno="#fff5f5", r=0.3, lw=2.6)
    ax.set_xlim(-2.2, 2.2)
    ax.set_ylim(-2.3, 2.2)
    ax.text(0, -2.2, "rojo: lo que toma el goloso (2)  ·  verde: el óptimo (8)", ha="center",
            fontsize=10, color=GRIS)
    ax2 = fig.add_axes([0.53, tope + 0.10, 0.44, 0.72 - tope])
    ks = [3, 5, 10, 20, 50, 100, 200, 500, 1000]
    r2, re = [], []
    eps = 0.05
    for k in ks:
        padre = [-1] + [0] * k
        for centro, lista in ((2, r2), (1 + eps, re)):
            ww = [centro] + [1] * k
            lista.append(P7.peso(P7.goloso_borrar(padre, ww), ww) / P7.dp(padre, ww))
    ax2.loglog(ks, r2, "o-", color=ROJO, lw=2, label="centro de peso 2: razón 2/k")
    ax2.loglog(ks, re, "s-", color=NARANJA, lw=1.6, label=f"centro de peso 1 + ε (ε = {eps}): "
               f"(1 + ε)/k".replace(".", ","))
    ax2.loglog(ks, [1 / k for k in ks], "--", color=TINTA, lw=1.5, label="cota 1/Δ = 1/k")
    ax2.set_xlabel("hojas k (= grado máximo Δ)")
    ax2.set_ylabel("goloso / óptimo")
    ax2.legend(frameon=False, loc="lower left")
    guardar(fig, "ejercicio-07-estrellas.png")


# ----------------------------------------------------------------------
# Ejercicio 8
# ----------------------------------------------------------------------
def ejercicio_08():
    P8 = modulo("prueba_ejercicio_08")
    datos = {}
    for familia in ("escaleras", "embudo", "capas"):
        datos[familia] = [P8.medir(construir, repeticiones=1) for _, construir in
                          P8.FAMILIAS[familia]]
    fig = lienzo("Ejercicio 8 · Trabajo por arista de Dinic y de push-relabel FIFO",
                 "Aristas examinadas por Dinic y aristas recorridas por FIFO (con relabel global y "
                 "gap), divididas entre E, contra V. Ejes logarítmicos.")
    tope = pie(fig, [
        "**Escaleras:** Dinic examina unas 2,85·√V aristas por arista (k fases de una pasada cada "
        "una): sigue a su cota O(E√V), que la familia alcanza. FIFO se queda en unas 10",
        "por arista: lineal. **Embudo y capas:** los dos hacen un número casi constante de pasadas, "
        "muy lejos de O(V²E) y de O(V³).",
        "Un cociente que se queda quieto dice que la cota describe el crecimiento; uno que baja dice "
        "cuánto le sobra."])
    nombres = {"escaleras": "escaleras bipartitas (capacidad 1)",
               "embudo": "embudo (capítulo 14, §11)", "capas": "capas, cuello en el medio"}
    for i, familia in enumerate(("escaleras", "embudo", "capas")):
        ax = fig.add_axes([0.06 + i * 0.32, tope + 0.10, 0.27, 0.72 - tope])
        filas = datos[familia]
        V = [f["V"] for f in filas]
        dex = [(f["dinic"]["examinadas BFS"] + f["dinic"]["examinadas DFS"]) / f["E"]
               for f in filas]
        frec = [f["fifo"]["aristas recorridas"] / f["E"] for f in filas]
        ax.loglog(V, dex, "o-", color=AZUL, lw=2, label="Dinic")
        ax.loglog(V, frec, "s-", color=VERDE, lw=2, label="FIFO")
        if familia == "escaleras":
            ax.loglog(V, [2.85 * math.sqrt(v) for v in V], "--", color=AZUL, lw=1.2,
                      label="2,85·√V")
        ax.set_ylim(3, 300)
        ax.xaxis.set_minor_formatter(NullFormatter())
        marcas = {"escaleras": [30, 100, 300, 1000], "embudo": [50, 100, 200, 500, 1000],
                  "capas": [20, 50, 100, 200, 500]}[familia]
        ax.set_xticks(marcas)
        ax.set_xticklabels([f"{m:,}".replace(",", " ") for m in marcas])
        ax.set_title(nombres[familia], fontsize=11, color=TINTA, fontweight="bold", loc="left")
        ax.set_xlabel("V")
        if i == 0:
            ax.set_ylabel("trabajo / E")
        ax.legend(frameon=False, loc="upper left", fontsize=9.5)
    guardar(fig, "ejercicio-08-conteos.png")


# ----------------------------------------------------------------------
# Ejercicio 9
# ----------------------------------------------------------------------
def ejercicio_09(archivo=None):
    P9 = modulo("prueba_ejercicio_09")
    if archivo and os.path.exists(archivo):
        a = json.load(open(archivo))["a"]
        cs, n = a["cs"], a["n"]
    else:
        n = 10 ** 5
        A = random.Random(2026).sample(range(10 ** 9), n)
        k = (n - 1) // 2
        random.seed(9)
        cs = []
        for _ in range(10_000):
            c = [0]
            P9.quickselect(A, k, c)
            cs.append(c[0])
    x = [c / n for c in cs]
    media = st.fmean(x)
    exacta = P9.knuth_float(n, (n - 1) // 2 + 1) / n
    fig = lienzo("Ejercicio 9 · Quickselect: 10 000 corridas sobre la misma entrada",
                 "n = 10⁵ elementos distintos, buscando la mediana; lo único que cambia de una "
                 "corrida a otra son las monedas.")
    tope = pie(fig, [
        (f"**Media {media:.3f}·n**, igual a la esperanza exacta {exacta:.3f}·n salvo ruido; "
         f"desviación {st.pstdev(x):.2f}·n, máximo {max(x):.2f}·n").replace(".", ",") + ". "
        + f"El {sum(v >= 4 for v in x) / len(x) * 100:.1f} % pasa de 4n".replace(".", ",")
        + " (ahí cambia el híbrido)",
        f"y {sum(v >= 8 for v in x)} de 10 000 pasan de 8n, la cota de la **esperanza**. "
        "**Markov se cumple siempre pero es muy flojo:** en t = 2 permite el 50 % y pasó el 0,2 %.",
        "Con claves distintas la distribución no depende de la entrada: la «cadena de rangos», sin "
        "datos, da la misma (distancia KS 0,010)."])
    ax = fig.add_axes([0.07, tope + 0.10, 0.50, 0.72 - tope])
    ax.hist(x, bins=[1.4 + 0.1 * i for i in range(81)], color=SUAVE, edgecolor="white")
    for valor, color, texto, alto, lado in ((media, VERDE, "media", 0.97, "right"),
                                            (4, NARANJA, "4n", 0.80, "left"),
                                            (8, ROJO, "8n", 0.80, "left")):
        ax.axvline(valor, color=color, lw=2)
        ax.text(valor + (0.08 if lado == "left" else -0.08), ax.get_ylim()[1] * alto, texto,
                color=color, fontweight="bold", ha=lado)
    ax.set_xlabel("comparaciones / n")
    ax.set_ylabel("corridas")
    ax2 = fig.add_axes([0.66, tope + 0.10, 0.31, 0.72 - tope])
    ts = [1 + 0.05 * i for i in range(1, 41)]
    medido = [sum(v >= t * media for v in x) / len(x) for t in ts]
    pares = [(t, m) for t, m in zip(ts, medido) if m > 0]
    ax2.semilogy([t for t, _ in pares], [m for _, m in pares], "o", color=AZUL, ms=4.5,
                 label="medido")
    ax2.semilogy(ts, [1 / t for t in ts], "-", color=ROJO, lw=2, label="Markov: 1/t")
    ax2.set_xlabel("t")
    comas(ax2, "x")
    ax2.set_ylabel("Pr[C ≥ t · media]")
    ax2.legend(frameon=False, loc="lower left")
    guardar(fig, "ejercicio-09-distribucion.png")


# ----------------------------------------------------------------------
# Ejercicio 10
# ----------------------------------------------------------------------
def dibujar_red_turnos(ax, d, m, nombres, emparejamiento=None, corte_t=None):
    T = max(d)
    tareas_y = {i: -(i + 0.5) * (2 * m * T / len(d)) / 2 for i in range(len(d))}
    turnos = [(mu, tau) for tau in range(1, T + 1) for mu in range(m)]
    turnos_y = {q: -(j + 0.5) for j, q in enumerate(turnos)}
    centro = (min(turnos_y.values()) + max(turnos_y.values())) / 2
    corr = centro - (min(tareas_y.values()) + max(tareas_y.values())) / 2
    tareas_y = {i: y + corr for i, y in tareas_y.items()}
    xs, xi, xq, xt = 0, 1.4, 3.2, 4.4
    todas = list(tareas_y.values()) + list(turnos_y.values())
    ax.set_xlim(-0.6, 5.0)
    ax.set_ylim(min(todas) - 0.9, max(todas) + 0.9)
    razon = aspecto(ax)
    if corte_t is not None:
        dentro_t = [i for i in range(len(d)) if d[i] <= corte_t]
        dentro_q = [q for q in turnos if q[1] <= corte_t]
        ys = [tareas_y[i] for i in dentro_t] + [turnos_y[q] for q in dentro_q] + [centro]
        ax.add_patch(FancyBboxPatch((xs - 0.35, min(ys) - 0.5), xq - xs + 0.75,
                                    max(ys) - min(ys) + 1.0,
                                    boxstyle="round,pad=0,rounding_size=0.25",
                                    facecolor="#fff5f5", edgecolor=ROJO, linewidth=1.5,
                                    linestyle="--", zorder=0))
    for i in range(len(d)):
        ax.plot([xs, xi], [centro, tareas_y[i]], color=SUAVE, lw=1.2, zorder=1)
        for q in turnos:
            if q[1] <= d[i]:
                en = emparejamiento is not None and emparejamiento.get(i) == q
                ax.plot([xi, xq], [tareas_y[i], turnos_y[q]], color=VERDE if en else SUAVE,
                        lw=3.2 if en else 1.0, zorder=2 if en else 1)
    for q in turnos:
        ax.plot([xq, xt], [turnos_y[q], centro], color=SUAVE, lw=1.2, zorder=1)
    nodo(ax, xs, centro, "s", r=0.22, razon=razon)
    nodo(ax, xt, centro, "t", r=0.22, razon=razon)
    for i in range(len(d)):
        nodo(ax, xi, tareas_y[i], nombres[i], r=0.22, fs=10, razon=razon)
        ax.text(xi - 0.3, tareas_y[i] + 0.27, f"d = {d[i]}", fontsize=9, color=GRIS, ha="right",
                zorder=5, bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none"))
    for q in turnos:
        ax.add_patch(FancyBboxPatch((xq - 0.32, turnos_y[q] - 0.2), 0.64, 0.4,
                                    boxstyle="round,pad=0,rounding_size=0.08",
                                    facecolor="white", edgecolor=TINTA, linewidth=1.4, zorder=3))
        ax.text(xq, turnos_y[q], f"M{q[0] + 1}·{q[1]}", ha="center", va="center", fontsize=9,
                zorder=4, color=TINTA)
    ax.axis("off")


def ejercicio_10():
    P10 = modulo("prueba_ejercicio_10")
    fig = lienzo("Ejercicio 10 · Tareas y turnos (máquina, instante), con m = 2 máquinas",
                 "Una arista de la tarea i al turno «Mμ·τ» si τ ≤ d(i); todas las capacidades valen 1. "
                 "Turno Mμ·τ: la máquina μ en el instante τ.")
    tope = pie(fig, [
        "**Izquierda: un conjunto factible.** El horario por plazo (en verde) es un emparejamiento "
        "que cubre a todas las tareas: flujo máximo = |S| = 4.",
        "**Derecha: tres tareas con plazo 1 y dos máquinas,** N(1) = 3 > 2·1. El corte punteado "
        "(s, las tareas con plazo ≤ 1 y los turnos del instante 1)",
        "no deja escapar ninguna arista del medio y tiene capacidad |S| − N(1) + 2·1 = 3 < 4: el "
        "certificado de Max-Flow Min-Cut."])
    casos = [([1, 1, 2, 3], "S factible: d = (1, 1, 2, 3)", None),
             ([1, 1, 1, 2], "S no factible: d = (1, 1, 1, 2)", 1)]
    for col, (d, titulo, corte) in enumerate(casos):
        m = 2
        S = list(range(len(d)))
        assert P10.factible_conteo(S, d, m) == (corte is None) == P10.factible_hk(S, d, m)
        emp = None
        if corte is None:
            orden = sorted(S, key=lambda i: d[i])
            emp = {i: (j % m, j // m + 1) for j, i in enumerate(orden)}
        ax = fig.add_axes([0.02 + col * 0.49, tope + 0.02, 0.47, 0.83 - tope])
        dibujar_red_turnos(ax, d, m, "abcd", emparejamiento=emp, corte_t=corte)
        ax.set_title(titulo, loc="left", fontsize=12, fontweight="bold",
                     color=VERDE if corte is None else ROJO)
    guardar(fig, "ejercicio-10-red.png")

    # --- el horario
    d = [1, 3, 1, 2, 1, 2, 2, 2, 3, 2]
    w = [36, 22, 72, 13, 59, 65, 87, 10, 67, 44]
    m = 3
    elegidas, horario, tarde = P10.tareas(d, w, m, P10.factible_conteo)
    pen = sum(w[i] for i in tarde)
    assert pen == P10.penalizacion_minima_bruta(d, w, m) == 23
    tope_t = -(-len(d) // m)
    libres = [(mu, tau) for tau in range(1, tope_t + 1) for mu in range(m)
              if (mu, tau) not in set(horario.values())]
    fig = lienzo("Ejercicio 10 · El horario del goloso en m = 3 máquinas",
                 "Diez tareas unitarias; en cada una, su número, su plazo d y su penalización w. "
                 "El goloso las recorre por penalización decreciente.")
    tope = pie(fig, [
        "**Las ocho elegidas, ordenadas por plazo, van a la máquina j mod m en el instante ⌊j/m⌋ + "
        "1:** la j-ésima tiene delante j tareas de plazo ≤ d, y j + 1 ≤ N(d) ≤ m·d.",
        "Las tareas 4 y 8 (plazo 2, las más baratas entre las de plazo ≤ 2) se rechazan porque con "
        "ellas N(2) = 8 > 2·3; van después y se pagan:",
        f"**penalización {pen}, la misma que da la fuerza bruta.** Con el oráculo de conteo cada "
        "consulta cuesta O(n); con Hopcroft-Karp, O(n(n + m)^(3/2))."])
    ax = fig.add_axes([0.10, tope + 0.08, 0.87, 0.75 - tope])
    ax.set_xlim(0.5, tope_t + 0.5)
    ax.set_ylim(-0.6, m - 0.4)
    for i, (mu, tau) in horario.items():
        barra(ax, tau - 0.47, tau + 0.47, m - 1 - mu, f"{i + 1}   d = {d[i]}, w = {w[i]}", VERDE,
              "#e6fcf5", alto=0.7, fs=10)
    for i, (mu, tau) in zip(tarde, libres):
        barra(ax, tau - 0.47, tau + 0.47, m - 1 - mu, f"{i + 1}   d = {d[i]}, w = {w[i]}\ntarde",
              ROJO, "#fff5f5", alto=0.7, fs=10)
    ax.set_yticks(range(m))
    ax.set_yticklabels([f"máquina {m - y}" for y in range(m)])
    ax.set_xticks(range(1, tope_t + 1))
    ax.set_xticklabels([f"instante {t}" for t in range(1, tope_t + 1)])
    guardar(fig, "ejercicio-10-horario.png")


def main():
    archivo = sys.argv[sys.argv.index("--cuentas-ej9") + 1] if "--cuentas-ej9" in sys.argv else None
    print("Generando ilustraciones en", AQUI)
    for f in (ejercicio_01, ejercicio_02, ejercicio_03, ejercicio_04, ejercicio_05, ejercicio_06,
              ejercicio_07, ejercicio_08):
        f()
    ejercicio_09(archivo)
    ejercicio_10()


if __name__ == "__main__":
    main()
