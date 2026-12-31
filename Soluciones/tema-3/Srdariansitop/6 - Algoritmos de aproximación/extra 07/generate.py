"""Ejercicio 7 (tema 3, clase 6): MAX-3SAT por esperanzas condicionales contra Las Vegas.

- Fórmula: lista de cláusulas, cada una con 3 literales (x, signo) de variables distintas (como en la §12).
- esperanza(F, fijas): suma por cláusula de P[satisfecha] con las variables no fijadas al azar:
  1 si un literal fijo la satisface; si no, 1 - 2^(-u) con u literales libres. Exacta con Fraction.
- esperanzas_condicionales(F, v): fija x_1, ..., x_v eligiendo el valor de mayor esperanza; registra E_0..E_v.
- Se comprueba la esperanza contra el promedio sobre todas las completaciones (v = 10) y que E_i no baja.
- Las Vegas de la §12: repetir asignaciones al azar hasta satisfacer >= 7k/8.
- Comparación en v = 10..20 con k = 4v cláusulas (8 fórmulas por v): cláusulas satisfechas, óptimo (numpy,
  2^v asignaciones) y tiempo medio.
"""
import builtins
import os
import random
import time
from fractions import Fraction
import itertools

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

_SALIDA = []


def print(*a, **k):
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


def guardar_salida():
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")


OUT = os.path.dirname(os.path.abspath(__file__))
# Paleta: azul = esperanzas condicionales, naranja = Las Vegas, negro = óptimo, verde = 7k/8.
AZUL, NARANJA, NEGRO, VERDE, GRIS = "#2f6fdd", "#e08a1e", "#222222", "#2e9e5b", "#9aa5b1"


def satisfechas(F, a):
    return sum(any(a[x] == signo for x, signo in C) for C in F)


def formula(rng, v, k):
    return [[(x, rng.random() < 0.5) for x in rng.sample(range(v), 3)] for _ in range(k)]


def esperanza(F, fijas):
    """fijas: dict variable -> bool. Devuelve E[# satisfechas] con el resto al azar, exacta."""
    total = Fraction(0)
    for C in F:
        libres = 0
        sat = False
        for x, signo in C:
            if x in fijas:
                if fijas[x] == signo:
                    sat = True
                    break
            else:
                libres += 1
        total += 1 if sat else 1 - Fraction(1, 2 ** libres)
    return total


def esperanzas_condicionales(F, v):
    fijas, hist = {}, [esperanza(F, {})]
    for x in range(v):
        fijas[x] = True
        e_v = esperanza(F, fijas)
        fijas[x] = False
        e_f = esperanza(F, fijas)
        fijas[x] = e_v >= e_f
        hist.append(max(e_v, e_f))
    return [fijas[x] for x in range(v)], hist


def las_vegas(F, v, rng):
    k = len(F)
    intentos = 1
    while True:
        a = [rng.random() < 0.5 for _ in range(v)]
        if 8 * satisfechas(F, a) >= 7 * k:
            return a, intentos
        intentos += 1


def optimo(F, v):
    idx = np.arange(2 ** v, dtype=np.int64)
    bits = [((idx >> x) & 1).astype(bool) for x in range(v)]
    cuenta = np.zeros(2 ** v, dtype=np.int32)
    for C in F:
        s = np.zeros(2 ** v, dtype=bool)
        for x, signo in C:
            s |= bits[x] if signo else ~bits[x]
        cuenta += s
    return int(cuenta.max())


def comprobar_esperanza():
    rng = random.Random(7)
    v, k = 10, 40
    malos = 0
    for _ in range(20):
        F = formula(rng, v, k)
        for _ in range(5):
            fijas = {x: rng.random() < 0.5 for x in rng.sample(range(v), rng.randint(0, v))}
            libres = [x for x in range(v) if x not in fijas]
            tot = 0
            for bits in itertools.product([False, True], repeat=len(libres)):
                a = dict(fijas)
                a.update(zip(libres, bits))
                tot += satisfechas(F, [a[x] for x in range(v)])
            malos += Fraction(tot, 2 ** len(libres)) != esperanza(F, fijas)
    print("Esperanza condicional contra el promedio sobre todas las completaciones (v = 10, k = 40, "
          "100 casos): diferencias %d" % malos)


def comparar():
    rng = random.Random(21)
    filas = []
    for v in range(10, 21):
        k = 4 * v
        dc, lv, op, t_dc, t_lv, ints = [], [], [], [], [], []
        for _ in range(8):
            F = formula(rng, v, k)
            t0 = time.perf_counter()
            a, hist = esperanzas_condicionales(F, v)
            t_dc.append(time.perf_counter() - t0)
            s = satisfechas(F, a)
            assert s == hist[-1] and all(hist[i + 1] >= hist[i] for i in range(v)) and 8 * s >= 7 * k
            t0 = time.perf_counter()
            b, n_int = las_vegas(F, v, rng)
            t_lv.append(time.perf_counter() - t0)
            dc.append(s)
            lv.append(satisfechas(F, b))
            ints.append(n_int)
            op.append(optimo(F, v))
        filas.append(dict(v=v, k=k, dc=np.mean(dc), lv=np.mean(lv), op=np.mean(op),
                          dc_min=min(Fraction(a, b) for a, b in zip(dc, op)),
                          t_dc=np.mean(t_dc) * 1e3, t_lv=np.mean(t_lv) * 1e3, ints=np.mean(ints), int_max=max(ints)))
    print("v   k   7k/8   condicionales  Las Vegas  óptimo  (medias de 8 fórmulas) | tiempo ms: cond.  LV  | intentos LV")
    for f in filas:
        print("%2d %3d  %5.1f   %8.2f      %7.2f   %6.2f                         | %7.2f %6.3f | %.2f (máx %d)" % (
            f["v"], f["k"], 7 * f["k"] / 8, f["dc"], f["lv"], f["op"], f["t_dc"], f["t_lv"], f["ints"], f["int_max"]))
    peor = min(f["dc_min"] for f in filas)
    print("peor cociente condicionales/óptimo: %.3f; satisfechas medias por encima de LV en %d de %d valores de v" % (
        float(peor), sum(f["dc"] > f["lv"] for f in filas), len(filas)))
    return filas


def fig1():
    rng = random.Random(4)
    v, k = 16, 64
    F = formula(rng, v, k)
    _, hist = esperanzas_condicionales(F, v)
    opt = optimo(F, v)
    print("Figura 1: v = %d, k = %d: E_0 = %s, E_v = %s, óptimo %d" % (v, k, hist[0], hist[-1], opt))
    fig, ax = plt.subplots(figsize=(7.5, 4))
    ax.plot(range(v + 1), [float(h) for h in hist], "o-", color=AZUL, label="E[satisfechas | x_1..x_i fijas]")
    ax.axhline(7 * k / 8, color=VERDE, ls="--", label="7k/8 = %g" % (7 * k / 8))
    ax.axhline(opt, color=NEGRO, ls=":", label="óptimo = %d" % opt)
    ax.set_xlabel("variables fijadas i")
    ax.set_ylabel("esperanza condicional")
    ax.set_title("La esperanza nunca baja: empieza en 7k/8 y termina en un número entero de cláusulas", fontsize=9.5)
    ax.legend(fontsize=8.5)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_esperanza_por_paso.png"), dpi=130)
    plt.close(fig)


def fig2(filas):
    vs = [f["v"] for f in filas]
    fig, axs = plt.subplots(1, 2, figsize=(11, 4))
    ax = axs[0]
    ax.plot(vs, [f["dc"] / f["k"] for f in filas], "o-", color=AZUL, label="esperanzas condicionales")
    ax.plot(vs, [f["lv"] / f["k"] for f in filas], "s-", color=NARANJA, label="Las Vegas")
    ax.plot(vs, [f["op"] / f["k"] for f in filas], "^:", color=NEGRO, label="óptimo")
    ax.axhline(7 / 8, color=VERDE, ls="--", label="7/8")
    ax.set_xlabel("variables v (k = 4v cláusulas)")
    ax.set_ylabel("fracción de cláusulas satisfechas")
    ax.set_title("Cláusulas satisfechas (media de 8 fórmulas)", fontsize=10)
    ax.legend(fontsize=8.5)
    ax.grid(alpha=0.3)
    ax = axs[1]
    ax.semilogy(vs, [f["t_dc"] for f in filas], "o-", color=AZUL, label="esperanzas condicionales")
    ax.semilogy(vs, [f["t_lv"] for f in filas], "s-", color=NARANJA, label="Las Vegas")
    ax.set_xlabel("variables v")
    ax.set_ylabel("tiempo medio (ms, escala log)")
    ax.set_title("Tiempo", fontsize=10)
    ax.legend(fontsize=8.5)
    ax.grid(alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_comparacion.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    comprobar_esperanza()
    filas = comparar()
    fig1()
    fig2(filas)
    guardar_salida()
