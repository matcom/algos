"""Ejercicio 7 (tema 2, clase 1): el mejor umbral de Karatsuba en esta máquina.

Copia de la §2 y la §3 las funciones de dígitos, `escolar` y `karatsuba` (con su
parámetro `umbral`), y de la §5 `medir` y `cruce`. Mide:
  - el tiempo de karatsuba(x, y, umbral=t) para varios t y varios n;
  - la figura 35 rehecha en esta máquina (escolar, puro, umbral 16) y su cruce;
  - cuántas multiplicaciones de un dígito hace cada umbral (el modelo de la §4);
  - una sola división contra la escolar, para ver dónde conviene partir.
Los tiempos dependen de la máquina: cada corrida da números algo distintos.
"""
import builtins
import functools
import gc
import os
import platform
import random
import sys
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

sys.setrecursionlimit(10000)
_SALIDA = []


def print(*a, **k):                      # imprime y guarda en salida.txt
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)
OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: gris = escolar, rojo = Karatsuba puro, azul = Karatsuba con umbral,
# verde = el mejor umbral, naranja = el cruce de la figura 35.
GRIS, ROJO, AZUL, VERDE, NARANJA = "#7b8794", "#d64545", "#2f6fdd", "#2e9e5b", "#e08a1e"


# ----------------------------------------------------------------------------
# Código del capítulo (§2, §3, §5)
# ----------------------------------------------------------------------------
def a_digitos(x):
    return [int(c) for c in reversed(str(x))]


def a_entero(d):
    return int("".join(map(str, reversed(d))))


def recortar(r):
    while len(r) > 1 and r[-1] == 0:
        r.pop()
    return r


def sumar(x, y):
    r, acarreo = [], 0
    for i in range(max(len(x), len(y))):
        s = (x[i] if i < len(x) else 0) + (y[i] if i < len(y) else 0) + acarreo
        r.append(s % 10)
        acarreo = s // 10
    return r + [acarreo] if acarreo else r


def restar(x, y):
    r, prestado = [], 0
    for i in range(len(x)):
        s = x[i] - (y[i] if i < len(y) else 0) - prestado
        prestado = 1 if s < 0 else 0
        r.append(s + 10 * prestado)
    return recortar(r)


def desplazar(x, k):
    return [0] * k + x


def escolar(x, y, cuenta):
    r = [0] * (len(x) + len(y))
    for i, xi in enumerate(x):
        acarreo = 0
        for j, yj in enumerate(y):
            cuenta[0] += 1
            s = r[i + j] + xi * yj + acarreo
            r[i + j], acarreo = s % 10, s // 10
        r[i + len(y)] += acarreo
    return recortar(r)


def partir(x, y):
    n = max(len(x), len(y))
    x, y = x + [0] * (n - len(x)), y + [0] * (n - len(y))
    m = n // 2
    return n, m, x[m:], x[:m], y[m:], y[:m]


def karatsuba(x, y, cuenta, umbral=1, niveles=None, prof=0):
    n = max(len(x), len(y))
    if niveles is not None:
        niveles[prof].append(n)
    if n <= umbral:
        return escolar(x, y, cuenta)
    n, m, a, b, c, d = partir(x, y)
    ac = karatsuba(a, c, cuenta, umbral, niveles, prof + 1)
    bd = karatsuba(b, d, cuenta, umbral, niveles, prof + 1)
    s = karatsuba(sumar(a, b), sumar(c, d), cuenta, umbral, niveles, prof + 1)
    medio = restar(restar(s, ac), bd)
    return recortar(sumar(sumar(desplazar(ac, 2 * m), desplazar(medio, m)), bd))


def numero(n, rng=random):
    return a_digitos(rng.randrange(10 ** (n - 1), 10 ** n))


def medir(f, x, y, repeticiones):
    mejor = float("inf")
    for _ in range(repeticiones):
        inicio = time.perf_counter()
        f(x, y, [0])
        mejor = min(mejor, time.perf_counter() - inicio)
    return mejor


def cruce(tiempos, lento, rapido):
    desde = None
    for (n, a), (_, b) in zip(tiempos[lento], tiempos[rapido]):
        if n <= 16:
            continue
        if b >= a:
            desde = None
        elif desde is None:
            desde = n
    return desde


# ----------------------------------------------------------------------------
# Experimentos
# ----------------------------------------------------------------------------
UMBRALES = [1, 2, 4, 8, 12, 16, 24, 32, 48, 64, 96, 128, 192, 256]
NS = [64, 128, 256, 512, 1024]


def reps(n):
    return 25 if n <= 128 else 15 if n <= 256 else 9 if n <= 512 else 5


def medir_intercalado(casos, rondas):
    """casos: {clave: (f, x, y)}. Mide cada caso una vez por ronda, intercalados,
    con el recolector de basura apagado, y se queda con el mínimo de cada uno."""
    mejor = {k: float("inf") for k in casos}
    gc.disable()
    try:
        for _ in range(rondas):
            for k, (f, x, y) in casos.items():
                inicio = time.perf_counter()
                f(x, y, [0])
                mejor[k] = min(mejor[k], time.perf_counter() - inicio)
    finally:
        gc.enable()
    return mejor


def con_umbral(t):
    return lambda p, q, c: karatsuba(p, q, c, umbral=t)


def experimento_umbrales():
    rng = random.Random(7)
    T = {}
    for n in NS:
        x, y = numero(n, rng), numero(n, rng)
        assert a_entero(karatsuba(x, y, [0], 16)) == a_entero(x) * a_entero(y)
        casos = {(n, t): (con_umbral(t), x, y) for t in UMBRALES if t <= n}
        casos[(n, "escolar")] = (escolar, x, y)
        T.update(medir_intercalado(casos, reps(n)))
    print(f"{'n':>5} " + " ".join(f"{t:>7}" for t in UMBRALES) + f" {'escolar':>8}   (ms)")
    mejores = {}
    for n in NS:
        fila = [f"{T[(n, t)] * 1e3:>7.2f}" if (n, t) in T else f"{'':>7}" for t in UMBRALES]
        print(f"{n:>5} " + " ".join(fila) + f" {T[(n, 'escolar')] * 1e3:>8.2f}")
        mejor = min((T[(n, t)], t) for t in UMBRALES if (n, t) in T)[1]
        casi = [t for t in UMBRALES if (n, t) in T and T[(n, t)] <= 1.10 * T[(n, mejor)]]
        mejores[n] = (mejor, casi)
        print(f"      mejor umbral para n = {n}: {mejor}  (a menos de 10%: {casi})")
    return T, mejores


def experimento_fig35(corrida=0):
    """La figura 35 en esta máquina, con el mismo código y la misma semilla."""
    metodos = {
        "escolar": escolar,
        "Karatsuba puro": karatsuba,
        "Karatsuba, umbral 16": lambda x, y, c: karatsuba(x, y, c, umbral=16),
    }
    tiempos = {nombre: [] for nombre in metodos}
    random.seed(3)
    for n in [8, 16, 32, 64, 128, 256, 512]:
        x, y = numero(n), numero(n)
        for nombre, f in metodos.items():
            s = medir(f, x, y, 5 if n <= 128 else 3 if n == 256 else 2)
            tiempos[nombre].append((n, s))
    print(f"corrida {corrida + 1} del experimento de la §5:")
    print(f"{'n':>4} " + " ".join(f"{k:>22}" for k in metodos) + "   (ms, figura 35 en esta máquina)")
    for i, n in enumerate([8, 16, 32, 64, 128, 256, 512]):
        print(f"{n:>4} " + " ".join(f"{tiempos[k][i][1] * 1e3:>22.3f}" for k in metodos))
    c16 = cruce(tiempos, "escolar", "Karatsuba, umbral 16")
    cp = cruce(tiempos, "escolar", "Karatsuba puro")
    print(f"cruce escolar / umbral 16: {c16};  cruce escolar / puro: {cp}")
    return tiempos, c16


def multiplicaciones():
    """Multiplicaciones de un dígito por umbral (deterministas: el conteo de la §4)."""
    rng = random.Random(6)
    res = {}
    for n in [256, 1024]:
        x, y = numero(n, rng), numero(n, rng)
        for t in UMBRALES:
            c = [0]
            karatsuba(x, y, c, t)
            res[(n, t)] = c[0]
    print(f"{'n':>5} " + " ".join(f"{t:>7}" for t in UMBRALES) + "   (multiplicaciones de un dígito)")
    for n in [256, 1024]:
        print(f"{n:>5} " + " ".join(f"{res[(n, t)]:>7}" for t in UMBRALES))
        mejor = min(UMBRALES, key=lambda t: res[(n, t)])
        print(f"      menos multiplicaciones para n = {n}: umbral {mejor} ({res[(n, mejor)]}); "
              f"umbral 1: {res[(n, 1)]}; escolar: {n * n}")
    return res


def una_division():
    """¿Desde qué n conviene partir UNA vez (hijos con la escolar) en vez de la escolar?"""
    rng = random.Random(11)
    filas = []
    for n in [4, 8, 12, 16, 24, 32, 48, 64, 96, 128, 192, 256]:
        x, y = numero(n, rng), numero(n, rng)
        # umbral = n - 1: parte la raíz; los hijos (n/2 o n/2 + 1 dígitos) van con la escolar
        m = medir_intercalado({"e": (escolar, x, y), "1": (con_umbral(n - 1), x, y)},
                              31 if n <= 32 else 15 if n <= 128 else 7)
        filas.append((n, m["e"], m["1"]))
    print(f"{'n':>4} {'escolar':>9} {'1 división':>11} {'razón':>6}   (ms)")
    for n, te, t1 in filas:
        print(f"{n:>4} {te * 1e3:>9.4f} {t1 * 1e3:>11.4f} {t1 / te:>6.2f}")
    gana = next((n for n, te, t1 in filas if t1 < te and all(b < a for m, a, b in filas if m >= n)), None)
    print(f"partir una vez gana desde n = {gana} (y en todos los n medidos mayores)")
    return filas, gana


# ----------------------------------------------------------------------------
# Figuras
# ----------------------------------------------------------------------------
def fig1(T, mejores):
    fig, ax = plt.subplots(figsize=(11, 5.2))
    cmap = plt.get_cmap("viridis")
    for i, n in enumerate(NS):
        ts = [t for t in UMBRALES if (n, t) in T]
        best = T[(n, mejores[n][0])]
        col = cmap(i / (len(NS) - 1))
        ax.semilogx(ts, [T[(n, t)] / best for t in ts], "o-", color=col, label=f"n = {n}", base=2)
        ax.plot([mejores[n][0]], [1], "*", ms=16, color=col, mec="black")
    ax.axhline(1.1, color="#999", ls=":", lw=1)
    ax.text(1.05, 1.12, "10% peor que el mejor", fontsize=8, color="#666")
    ax.axvline(16, color=NARANJA, ls="--", lw=1)
    ax.text(16.5, 3.6, "umbral de la figura 35", color=NARANJA, fontsize=9)
    ax.set_ylim(0.9, 4)
    ax.set_xlabel("umbral (escala log₂)")
    ax.set_ylabel("tiempo / tiempo del mejor umbral")
    ax.set_title("Tiempo de karatsuba(x, y, umbral=t) en esta máquina; ★ = el mejor umbral para cada n")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_tiempo_por_umbral.png"), dpi=130)
    plt.close(fig)


def fig2(tiempos, c16, cruces):
    fig, ax = plt.subplots(figsize=(9, 5))
    for nombre, col in (("escolar", GRIS), ("Karatsuba puro", ROJO), ("Karatsuba, umbral 16", AZUL)):
        ns = [n for n, _ in tiempos[nombre]]
        ax.loglog(ns, [s * 1e3 for _, s in tiempos[nombre]], "o-", color=col, label=nombre, base=2)
    if c16:
        ax.axvline(c16, color=NARANJA, ls="--")
        ax.text(c16 * 1.05, 300, f"cruce de esta corrida: {c16}", color=NARANJA)
    ax.axvline(128, color="#555", ls=":")
    ax.text(128 * 1.05, 120, "cruce del libro: 128", color="#555")
    ax.set_xlabel("dígitos por factor")
    ax.set_ylabel("milisegundos (mínimo de varias repeticiones)")
    ax.set_title(f"La figura 35 rehecha en esta máquina (corrida 1 de 5)\n"
                 f"cruces escolar / umbral 16 en las 5 corridas: {cruces}")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_figura35_rehecha.png"), dpi=130)
    plt.close(fig)


def fig3(res, T, mejores):
    n = 1024
    fig, ax1 = plt.subplots(figsize=(10, 5))
    ts = UMBRALES
    ax1.semilogx(ts, [res[(n, t)] / 1e3 for t in ts], "s-", color=ROJO, base=2,
                 label="multiplicaciones de un dígito (miles)")
    ax1.set_xlabel("umbral (escala log₂)")
    ax1.set_ylabel("multiplicaciones de un dígito (miles)", color=ROJO)
    ax2 = ax1.twinx()
    ax2.semilogx(ts, [T[(n, t)] * 1e3 for t in ts], "o-", color=AZUL, base=2, label="milisegundos")
    ax2.set_ylabel("milisegundos", color=AZUL)
    mm = min(ts, key=lambda t: res[(n, t)])
    ax1.axvline(mm, color=ROJO, ls=":")
    ax2.axvline(mejores[n][0], color=AZUL, ls=":")
    ax1.set_title(f"n = {n}: el umbral que minimiza multiplicaciones ({mm}) "
                  f"no es el que minimiza segundos ({mejores[n][0]})")
    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="upper center")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_multiplicaciones_contra_segundos.png"), dpi=130)
    plt.close(fig)


def fig4(filas, gana):
    fig, ax = plt.subplots(figsize=(9, 4.8))
    ns = [n for n, _, _ in filas]
    ax.semilogx(ns, [t1 / te for _, te, t1 in filas], "o-", color=AZUL, base=2)
    ax.axhline(1, color=GRIS, ls="--")
    ax.text(ns[0], 1.03, "la escolar", color=GRIS)
    if gana:
        ax.axvline(gana, color=VERDE, ls=":")
        ax.text(gana * 1.05, max(t1 / te for _, te, t1 in filas) * 0.95,
                f"partir una vez gana desde {gana}", color=VERDE)
    ax.set_xlabel("dígitos por factor (escala log₂)")
    ax.set_ylabel("tiempo con una división / tiempo de la escolar")
    ax.set_title("Una sola división (tres hijos con la escolar) contra la escolar")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig4_una_division.png"), dpi=130)
    plt.close(fig)


def fig5():
    """GIF: el árbol de llamadas de n = 256 para umbrales 1, 4, 16, 64 (deterministas)."""
    rng = random.Random(6)
    x, y = numero(256, rng), numero(256, rng)
    datos = []
    for t in [1, 4, 16, 64, 256]:
        from collections import defaultdict
        niv = defaultdict(list)
        c = [0]
        karatsuba(x, y, c, t, niv)
        hojas = sum(1 for p in niv for s in niv[p] if s <= t)
        datos.append((t, [len(niv[p]) for p in sorted(niv)], c[0], hojas))
    fig, ax = plt.subplots(figsize=(9, 5))

    def frame(i):
        ax.clear()
        t, llamadas, mult, hojas = datos[i]
        ax.bar(range(len(llamadas)), llamadas, color=AZUL)
        ax.set_yscale("log")
        ax.set_ylim(0.5, 1e5)
        ax.set_xlim(-0.6, 10.6)
        ax.set_xlabel("nivel de la recursión")
        ax.set_ylabel("llamadas en el nivel")
        ax.set_title(f"Karatsuba sobre 256 dígitos con umbral {t}: {sum(llamadas)} llamadas, "
                     f"{hojas} hojas con la escolar,\n{mult} multiplicaciones de un dígito "
                     f"(la escolar sola: {256 * 256})", fontsize=10)
        return []

    anim = FuncAnimation(fig, frame, frames=len(datos))
    anim.save(os.path.join(OUT, "fig5_arbol_por_umbral.gif"), writer=PillowWriter(fps=0.8), dpi=80)
    plt.close(fig)
    for t, llamadas, mult, hojas in datos:
        print(f"n = 256, umbral {t:>3}: {sum(llamadas):>5} llamadas, {len(llamadas)} niveles, "
              f"{hojas:>5} hojas, {mult:>6} multiplicaciones")


if __name__ == "__main__":
    print(f"máquina: {platform.processor() or platform.machine()}, Python {platform.python_version()}")
    T, mejores = experimento_umbrales()
    corridas = [experimento_fig35(i) for i in range(5)]
    print("cruces escolar / umbral 16 en las 5 corridas:", [c for _, c in corridas])
    tiempos, c16 = corridas[0]
    res = multiplicaciones()
    filas, gana = una_division()
    fig1(T, mejores)
    fig2(tiempos, c16, [c for _, c in corridas])
    fig3(res, T, mejores)
    fig4(filas, gana)
    fig5()
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(_SALIDA) + "\n")
