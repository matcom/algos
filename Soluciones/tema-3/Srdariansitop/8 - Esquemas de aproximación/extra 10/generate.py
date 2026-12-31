"""Ejercicio 10 (tema 3, clase 8): proyectos (mochila con números grandes) y camiones (3-PARTICIÓN).

(a) 80 proyectos con costos hasta 10^9 y beneficios estimados (hasta 10^8). Tamaños de la tabla por capacidad y
    por valores; FPTAS del capítulo (eps = 1/20) y versión O(n^2/eps) del ejercicio 3 (eps = 1/20, 1/100).
    Cota superior: mochila fraccionaria (lema 2 del capítulo 20). Beneficios reales simulados con error de
    hasta 5 %: valor real de cada elección contra la cota fraccionaria real.
(b) 30 camiones y 90 contenedores: instancia de 3-PARTICIÓN plantada (q = 30, B = 1000). First Fit Decreasing y
    vuelta atrás con límite de nodos; cuántos camiones logran salir llenos.
"""
import builtins
import os
import random
import time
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
# Paleta: azul = valor según beneficios estimados, naranja = valor real simulado, gris = cotas superiores.
AZUL, NARANJA, GRIS = "#2f6fdd", "#e08a1e", "#9aa5b1"


def mochila_valores(p, v, W, X=None):
    V = sum(v) if X is None else X
    INF = float("inf")
    peso = [0] + [INF] * V
    mejoro = []
    for i in range(len(p)):
        fila = bytearray(V + 1)
        for x in range(V, v[i] - 1, -1):
            if peso[x - v[i]] + p[i] < peso[x]:
                peso[x] = peso[x - v[i]] + p[i]
                fila[x] = 1
        mejoro.append(fila)
    mejor = max(x for x in range(V + 1) if peso[x] <= W)
    S, x = [], mejor
    for i in reversed(range(len(p))):
        if mejoro[i][x]:
            S.append(i)
            x -= v[i]
    return mejor, S[::-1], len(p) * (V + 1)


def fptas_mochila(p, v, W, eps):
    caben = [i for i in range(len(p)) if p[i] <= W]
    n, vmax = len(caben), max(v[i] for i in caben)
    vr = [(v[i] * n * eps.denominator) // (eps.numerator * vmax) for i in caben]
    _, S, celdas = mochila_valores([p[i] for i in caben], vr, W)
    return [caben[j] for j in S], celdas


def fptas_rapido(p, v, W, eps):
    """Ejercicio 3: L = max(goloso, vmax), mu = eps L / n, tabla truncada en 2n/eps."""
    caben = [i for i in range(len(p)) if p[i] <= W]
    n = len(caben)
    orden = sorted(caben, key=lambda i: Fraction(v[i], p[i]), reverse=True)
    G = carga = 0
    for i in orden:
        if carga + p[i] > W:
            break
        carga += p[i]
        G += v[i]
    L = max(G, max(v[i] for i in caben))
    vr = [(v[i] * n * eps.denominator) // (eps.numerator * L) for i in caben]
    X = (2 * n * eps.denominator) // eps.numerator
    usables = [j for j in range(n) if vr[j] <= X]
    _, S, celdas = mochila_valores([p[caben[j]] for j in usables], [vr[j] for j in usables], W, X)
    return [caben[usables[j]] for j in S], celdas


def fraccionaria(p, v, W):
    orden = sorted(range(len(p)), key=lambda i: Fraction(v[i], p[i]), reverse=True)
    total, cap = Fraction(0), W
    for i in orden:
        if p[i] <= cap:
            total += v[i]
            cap -= p[i]
        else:
            total += Fraction(v[i] * cap, p[i])
            break
    return total


def ffd(a, B):
    cargas = []
    for x in sorted(a, reverse=True):
        for k in range(len(cargas)):
            if cargas[k] + x <= B:
                cargas[k] += x
                break
        else:
            cargas.append(x)
    return cargas


def vuelta_atras(a, B, q, limite):
    a = sorted(a, reverse=True)
    carga = [0] * q
    nodos = 0

    def bt(i):
        nonlocal nodos
        nodos += 1
        if nodos > limite:
            return None
        if i == len(a):
            return True
        vistos = set()
        for k in range(q):
            if carga[k] + a[i] <= B and carga[k] not in vistos:
                vistos.add(carga[k])
                carga[k] += a[i]
                r = bt(i + 1)
                if r:
                    return True
                carga[k] -= a[i]
                if r is None:
                    return None
        return False

    return bt(0), nodos


if __name__ == "__main__":
    rng = random.Random(10)
    n = 80
    costo = [rng.randint(10 ** 7, 10 ** 9) for _ in range(n)]
    benef = [max(1, int(c * rng.uniform(0.2, 1.8) / 10)) for c in costo]   # beneficios estimados, hasta ~1.8e8
    W = sum(costo) // 3
    print("(a) 80 proyectos: costos hasta %.2e, beneficios estimados hasta %.2e, presupuesto W = %.3e" % (
        max(costo), max(benef), W))
    print("    tabla por capacidad: n (W + 1) = %.2e celdas; tabla por valores: n (sum v + 1) = %.2e celdas" % (
        n * (W + 1), n * (sum(benef) + 1)))
    F = fraccionaria(costo, benef, W)
    resultados = {}
    for nombre, f, eps in [("capítulo", fptas_mochila, Fraction(1, 20)), ("ej. 3", fptas_rapido, Fraction(1, 20)),
                           ("ej. 3", fptas_rapido, Fraction(1, 100))]:
        t0 = time.perf_counter()
        S, celdas = f(costo, benef, W, eps)
        t = time.perf_counter() - t0
        val = sum(benef[i] for i in S)
        assert sum(costo[i] for i in S) <= W
        resultados[nombre, eps] = S
        print("    FPTAS %-8s eps = %-5s: %8d celdas, %.2f s; beneficio estimado %d = %.4f de la cota fraccionaria "
              "(garantía %.2f)" % (nombre, eps, celdas, t, val, val / F, float(1 - eps)))
    print("    cota fraccionaria (>= OPT estimado): %.0f" % float(F))
    # beneficios reales con error de hasta 5 %
    reales = []
    for sim in range(200):
        r = random.Random(1000 + sim)
        real = [b * r.uniform(1 / 1.05, 1.05) for b in benef]
        Freal = fraccionaria(costo, [int(x) for x in real], W)
        fila = []
        for clave in [("capítulo", Fraction(1, 20)), ("ej. 3", Fraction(1, 20)), ("ej. 3", Fraction(1, 100))]:
            fila.append(sum(real[i] for i in resultados[clave]) / float(Freal))
        reales.append(fila)
    for j, clave in enumerate([("capítulo", "1/20"), ("ej. 3", "1/20"), ("ej. 3", "1/100")]):
        col = [f[j] for f in reales]
        print("    beneficios reales (200 simulaciones, error <= 5 %%): %s eps = %s: valor real / cota fraccionaria "
              "real: media %.4f, mínimo %.4f" % (clave[0], clave[1], sum(col) / len(col), min(col)))
    for eps in [Fraction(0), Fraction(1, 100), Fraction(1, 20)]:
        print("    garantía combinada (1 - eps)(0.95/1.05) con eps = %s: %.4f" % (eps, float((1 - eps) * Fraction(95, 105))))

    # (b)
    q, B = 30, 1000
    a = []
    for _ in range(q):
        while True:
            x = rng.randint(251, 499)
            y = rng.randint(251, 499)
            z = B - x - y
            if 250 < z < 500:
                a += [x, y, z]
                break
    rng.shuffle(a)
    assert len(a) == 90 and sum(a) == q * B and all(B / 4 < x < B / 2 for x in a)
    cargas = ffd(a, B)
    llenos = sum(c == B for c in cargas)
    print("(b) 90 contenedores en (250, 500), suma %d = 30 x %d: FFD usa %d camiones, %d salen llenos" % (
        sum(a), B, len(cargas), llenos))
    for qq in [5, 8, 10, 12, 30]:
        sub = []
        r = random.Random(qq)
        for _ in range(qq):
            while True:
                x = r.randint(251, 499)
                y = r.randint(251, 499)
                z = B - x - y
                if 250 < z < 500:
                    sub += [x, y, z]
                    break
        t0 = time.perf_counter()
        res, nodos = vuelta_atras(sub, B, qq, 2 * 10 ** 5)
        t = time.perf_counter() - t0
        f = ffd(sub, B)
        print("    q = %2d camiones (instancia plantada, sí tiene solución): vuelta atrás %s en %d nodos (%.2f s); "
              "FFD %d camiones, %d llenos" % (qq, {True: "la encuentra", False: "dice que no",
                                                   None: "se rinde (límite)"}[res], nodos, t, len(f),
                                              sum(c == B for c in f)))

    fig, axs = plt.subplots(1, 2, figsize=(12, 4.8), gridspec_kw={"width_ratios": [1.2, 1]})
    ax = axs[0]
    etiquetas = ["capítulo\nε = 1/20", "ej. 3\nε = 1/20", "ej. 3\nε = 1/100"]
    est = [sum(benef[i] for i in resultados[c]) / float(F) for c in
           [("capítulo", Fraction(1, 20)), ("ej. 3", Fraction(1, 20)), ("ej. 3", Fraction(1, 100))]]
    xs = range(3)
    ax.bar([x - 0.2 for x in xs], est, width=0.38, color=AZUL, label="estimado / cota fraccionaria")
    ax.bar([x + 0.2 for x in xs], [min(f[j] for f in reales) for j in xs], width=0.38, color=NARANJA,
           label="peor real (200 simulaciones) / cota real")
    ax.axhline(float(Fraction(95, 105)), color=GRIS, ls="--", label="0,95/1,05: garantía con el óptimo exacto")
    ax.set_xticks(list(xs))
    ax.set_xticklabels(etiquetas)
    ax.set_ylim(0.85, 1.005)
    ax.set_title("(a) Proyectos: los tres FPTAS quedan a menos de 1 % de la cota", fontsize=10)
    ax.legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2)
    ax = axs[1]
    ax.bar(range(len(cargas)), sorted(cargas, reverse=True), color=[AZUL if c == B else NARANJA for c in
                                                                    sorted(cargas, reverse=True)])
    ax.axhline(B, color="#222", ls="--", lw=1)
    ax.set_xlabel("camión (FFD, ordenados por carga)")
    ax.set_ylabel("carga (B = 1000)")
    ax.set_title("(b) FFD: %d camiones, %d llenos (azul)" % (len(cargas), llenos), fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_proyectos_y_camiones.png"), dpi=130)
    plt.close(fig)
    guardar_salida()
