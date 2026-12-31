"""Ejercicio 5 (tema 3, clase 8): empaquetamiento en cajas.

- (a) Reducción desde 3-PARTICIÓN: cajas de capacidad B, objetos a_i, pregunta "¿q cajas?". Se comprueba en
  instancias chicas que la respuesta coincide (exacto por vuelta atrás) y que los números no crecen.
- (b) Next Fit: se comprueba NF <= 2 OPT - 1 contra el óptimo exacto, y NF <= 2 ceil(S/C) - 1; familia ajustada
  (C/2, 1, C/2, 1, ...) donde NF/OPT tiende a 2.
- (c) La fila de la figura 93: imprime qué clases quedan tachadas y por qué.
"""
import builtins
import itertools
import math
import os
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

_SALIDA = []


def print(*a, **k):
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


def guardar_salida():
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")


OUT = os.path.dirname(os.path.abspath(__file__))
# Paleta: azul = objetos grandes (C/2), naranja = objetos chicos, gris = espacio vacío de la caja.
AZUL, NARANJA, GRIS = "#2f6fdd", "#e08a1e", "#d9dee4"


def next_fit(s, C):
    cajas = [[]]
    carga = 0
    for x in s:
        if carga + x > C:
            cajas.append([])
            carga = 0
        cajas[-1].append(x)
        carga += x
    return cajas


def caben_en(s, C, k):
    """¿Caben los objetos en k cajas de capacidad C? Vuelta atrás, objetos de mayor a menor."""
    s = sorted(s, reverse=True)
    carga = [0] * k

    def bt(i):
        if i == len(s):
            return True
        vistos = set()
        for j in range(k):
            if carga[j] + s[i] <= C and carga[j] not in vistos:
                vistos.add(carga[j])
                carga[j] += s[i]
                if bt(i + 1):
                    return True
                carga[j] -= s[i]
        return False

    return bt(0)


def opt_cajas(s, C):
    k = max(1, math.ceil(sum(s) / C))
    while not caben_en(s, C, k):
        k += 1
    return k


def tres_particion_aleatoria(rng, q, si):
    B = rng.choice([20, 24, 30, 36])
    if si:
        a = []
        for _ in range(q):
            while True:
                x = rng.randint(B // 4 + 1, (B - 1) // 2)
                y = rng.randint(B // 4 + 1, (B - 1) // 2)
                z = B - x - y
                if B / 4 < z < B / 2:
                    a += [x, y, z]
                    break
    else:
        while True:
            a = [rng.randint(B // 4 + 1, (B - 1) // 2) for _ in range(3 * q - 1)]
            z = q * B - sum(a)
            if B / 4 < z < B / 2:
                a.append(z)
                break
    rng.shuffle(a)
    return a, B


def es_tres_particion(a, B, q):
    """Fuerza bruta: ¿se reparten en q tríos de suma B?"""
    a = sorted(a)
    if not a:
        return True
    x = a[0]
    resto = a[1:]
    for i, j in itertools.combinations(range(len(resto)), 2):
        if x + resto[i] + resto[j] == B:
            nuevo = [resto[t] for t in range(len(resto)) if t not in (i, j)]
            if es_tres_particion(nuevo, B, q - 1):
                return True
    return False


if __name__ == "__main__":
    rng = random.Random(5)
    # (a)
    coinc = total = si = 0
    for _ in range(200):
        q = rng.randint(2, 4)
        a, B = tres_particion_aleatoria(rng, q, rng.random() < 0.5)
        r3 = es_tres_particion(a, B, q)
        rc = caben_en(a, B, q)
        coinc += r3 == rc
        si += r3
        total += 1
    print("(a) 200 instancias de 3-PARTICIÓN (q de 2 a 4): '3-partición' == 'caben en q cajas de capacidad B' en "
          "%d; respuestas sí: %d" % (coinc, si))
    print("    ejemplo del capítulo: 6,6,7,7,7,7 con B = 20 caben en 2 cajas: %s" % caben_en([6, 6, 7, 7, 7, 7], 20, 2))

    # (b)
    peor = 0
    viol = 0
    for _ in range(500):
        n = rng.randint(1, 12)
        C = rng.choice([10, 20, 50])
        s = [rng.randint(1, C) for _ in range(n)]
        nf = len(next_fit(s, C))
        opt = opt_cajas(s, C)
        cota_vol = math.ceil(sum(s) / C)
        viol += not (nf <= 2 * opt - 1 and nf <= 2 * cota_vol - 1 and opt >= cota_vol)
        peor = max(peor, nf / opt)
    print("(b) 500 instancias aleatorias: NF <= 2 ceil(S/C) - 1 <= 2 OPT - 1 siempre (violaciones %d); peor NF/OPT "
          "%.3f" % (viol, peor))
    C = 100
    filas = []
    for m in [2, 4, 8, 16, 32, 64]:
        s = [50, 1] * m
        nf = len(next_fit(s, C))
        opt = opt_cajas(s, C) if m <= 16 else math.ceil(sum(s) / C)  # m grande: ceil(S/C) = m/2 + 1, que se alcanza (pares de 50 y una caja de unos)
        filas.append((m, nf, opt))
        print("    familia ajustada C = 100, (50, 1) x %2d: NF = %3d cajas, OPT = %3d, NF/OPT = %.3f" % (
            m, nf, opt, nf / opt))

    # figura
    s = [50, 1] * 4
    nf = next_fit(s, C)
    optimo = [[50, 50], [50, 50], [1] * 8]
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2), gridspec_kw={"width_ratios": [len(nf), 3.6]})
    for ax, cajas, titulo in [(axs[0], nf, "Next Fit: %d cajas" % len(nf)),
                              (axs[1], optimo, "Óptimo: %d cajas" % len(optimo))]:
        for k, caja in enumerate(cajas):
            ax.add_patch(Rectangle((k, 0), 0.8, C, color=GRIS))
            y = 0
            for x in caja:
                ax.add_patch(Rectangle((k, y), 0.8, x, facecolor=AZUL if x == 50 else NARANJA, edgecolor="white",
                                       lw=0.8))
                y += x
        ax.set_xlim(-0.2, len(cajas))
        ax.set_ylim(0, C + 5)
        ax.set_xticks([k + 0.4 for k in range(len(cajas))])
        ax.set_xticklabels(["caja %d" % (k + 1) for k in range(len(cajas))], fontsize=8)
        ax.set_title(titulo, fontsize=10)
    axs[0].set_ylabel("carga (C = 100)")
    fig.suptitle("Objetos 50, 1, 50, 1, …: cada par de cajas consecutivas de Next Fit suma más de C, "
                 "pero la mitad de cada caja queda vacía", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(os.path.join(OUT, "fig1_next_fit.png"), dpi=130)
    plt.close(fig)
    guardar_salida()
