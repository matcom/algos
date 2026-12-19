#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ejercicio 9 - Implementar y medir
Quickselect (capítulo 8, §8), la mediana de las medianas (capítulo 6, §9) y
un híbrido que pasa de uno a otro a las 4n comparaciones.

Qué se comprueba y qué se mide:
  1. (a) 10 000 corridas de quickselect sobre una misma entrada de n = 10^5
     elementos distintos buscando la mediana: media, desviación, extremos,
     histograma de C/n, y la fracción que pasa de t veces la media contra
     la cota de Markov 1/t. La media se compara con la esperanza exacta
     (fórmula de Knuth, verificada antes contra una DP exacta).
     Además: la distribución no depende de la entrada (con claves
     distintas): la "cadena de rangos" da la misma distribución.
  2. (b) El híbrido: correcto contra sorted (con repetidos); con monedas
     adversarias (el pivote es siempre el máximo) quickselect hace ~3n^2/8
     y el híbrido se queda en <= 5n + la mediana de las medianas.
  3. (c) Los tres algoritmos con entradas al azar, ordenadas y con todas
     las claves iguales (n = 10^5). Y la partición en dos del capítulo 8,
     §6, que con todas iguales se vuelve cuadrática.

Ejecutar:  python3 prueba_ejercicio_09.py          (unos 3 minutos: 10 000 corridas)
           python3 prueba_ejercicio_09.py --rapido (1 000 corridas)
           python3 prueba_ejercicio_09.py --json R (además guarda las cuentas en R)
Solo usa la biblioteca estándar.
"""

import json
import math
import random
import statistics as st
import sys
import time
from fractions import Fraction

sys.setrecursionlimit(20_000)


# ----------------------------------------------------------------------
# Capítulo 8, §8: quickselect (con las monedas como parámetro)
# ----------------------------------------------------------------------
def quickselect(A, k, cuenta, rng=random):
    while True:
        x = rng.choice(A)
        cuenta[0] += len(A) - 1
        menores = [a for a in A if a < x]
        iguales = sum(1 for a in A if a == x)
        if k < len(menores):
            A = menores
        elif k < len(menores) + iguales:
            return x
        else:
            k -= len(menores) + iguales
            A = [a for a in A if a > x]


def quickselect_dos(A, k, cuenta, rng=random):
    """La partición en dos del capítulo 8, §6: menores y mayores-o-iguales."""
    while True:
        i = rng.randrange(len(A))
        x, resto = A[i], A[:i] + A[i + 1:]
        cuenta[0] += len(resto)
        menores = [a for a in resto if a < x]
        if k < len(menores):
            A = menores
        elif k == len(menores):
            return x
        else:
            k -= len(menores) + 1
            A = [a for a in resto if a >= x]


# ----------------------------------------------------------------------
# Capítulo 6, §9: la mediana de las medianas, contando comparaciones
# ----------------------------------------------------------------------
def ordenar_grupo(G, cuenta):
    G = list(G)
    for i in range(1, len(G)):
        j = i
        while j > 0:
            cuenta[0] += 1
            if G[j] >= G[j - 1]:
                break
            G[j], G[j - 1] = G[j - 1], G[j]
            j -= 1
    return G


def pivote(A, cuenta, g=5):
    medianas = []
    for i in range(0, len(A), g):
        G = ordenar_grupo(A[i:i + g], cuenta)
        medianas.append(G[(len(G) - 1) // 2])
    return seleccionar(medianas, (len(medianas) - 1) // 2, cuenta, g)


def seleccionar(A, k, cuenta, g=5):
    if len(A) <= g:
        return ordenar_grupo(A, cuenta)[k]
    x = pivote(A, cuenta, g)
    menores, iguales, mayores = [], [], []
    for a in A:
        cuenta[0] += 1
        if a < x:
            menores.append(a)
        else:
            cuenta[0] += 1
            (iguales if a == x else mayores).append(a)
    if k < len(menores):
        return seleccionar(menores, k, cuenta, g)
    if k < len(menores) + len(iguales):
        return x
    return seleccionar(mayores, k - len(menores) - len(iguales), cuenta, g)


# ----------------------------------------------------------------------
# (b) El híbrido
# ----------------------------------------------------------------------
def hibrido(A, k, cuenta, rng=random, elegir=None, cambios=None):
    """Quickselect hasta gastar 4n comparaciones; después, la mediana de las
    medianas sobre el pedazo que queda. `elegir` permite monedas adversarias."""
    n, gastado = len(A), 0
    while True:
        if gastado >= 4 * n:                      # ya gastó 4n: cambia de algoritmo
            c = [0]
            r = seleccionar(A, k, c)
            if cambios is not None:
                cambios.append((len(A), gastado, c[0]))
            cuenta[0] += gastado + c[0]
            return r
        x = elegir(A) if elegir else rng.choice(A)
        gastado += len(A) - 1
        menores = [a for a in A if a < x]
        iguales = sum(1 for a in A if a == x)
        if k < len(menores):
            A = menores
        elif k < len(menores) + iguales:
            cuenta[0] += gastado
            return x
        else:
            k -= len(menores) + iguales
            A = [a for a in A if a > x]


# ----------------------------------------------------------------------
# La esperanza exacta
# ----------------------------------------------------------------------
def H(m):
    return sum(Fraction(1, i) for i in range(1, m + 1))


def knuth(n, q):
    """Comparaciones esperadas de quickselect para el q-ésimo menor (q desde 1),
    contando m - 1 por partición: 2[(n+1)H_n - (n+3-q)H_{n+1-q} - (q+2)H_q + n + 3]."""
    return 2 * ((n + 1) * H(n) - (n + 3 - q) * H(n + 1 - q) - (q + 2) * H(q) + n + 3)


def knuth_float(n, q):
    h = lambda m: math.fsum(1.0 / i for i in range(1, m + 1))
    return 2 * ((n + 1) * h(n) - (n + 3 - q) * h(n + 1 - q) - (q + 2) * h(q) + n + 3)


def esperanza_dp(N):
    """E(m, k) exacta por la recurrencia de la cadena de rangos, para m <= N."""
    E = {(1, 0): Fraction(0)}
    for m in range(2, N + 1):
        for k in range(m):
            s = Fraction(0)
            for r in range(m):
                if k < r:
                    s += E[(r, k)]
                elif k > r:
                    s += E[(m - 1 - r, k - r - 1)]
            E[(m, k)] = (m - 1) + s / m
    return E


def cadena_de_rangos(n, k, rng):
    """Quickselect sin datos: con claves distintas, el pivote tiene un rango
    uniforme en el subarreglo, y el costo solo depende de (m, k)."""
    m, c = n, 0
    while True:
        r = rng.randrange(m)
        c += m - 1
        if k < r:
            m = r
        elif k == r:
            return c
        else:
            m, k = m - 1 - r, k - r - 1


def main():
    rapido = "--rapido" in sys.argv
    guardar = sys.argv[sys.argv.index("--json") + 1] if "--json" in sys.argv else None
    salida = {}

    # ------------------------------------------------------------------
    # 0) La fórmula exacta contra la DP, y la cadena de rangos contra el código
    # ------------------------------------------------------------------
    E = esperanza_dp(40)
    for m in range(1, 41):
        for k in range(m):
            assert E[(m, k)] == knuth(m, k + 1)
    # con la entrada ordenada, el índice del pivote ES su rango: misma cuenta
    for semilla in range(200):
        n = random.Random(semilla).randint(1, 300)
        k = random.Random(semilla + 1).randrange(n)
        c = [0]
        quickselect(list(range(n)), k, c, random.Random(semilla))
        assert c[0] == cadena_de_rangos(n, k, random.Random(semilla))

    # ------------------------------------------------------------------
    # 1) (a) 10 000 corridas sobre una misma entrada de 10^5
    # ------------------------------------------------------------------
    n = 10 ** 5
    corridas = 1000 if rapido else 10_000
    A = random.Random(2026).sample(range(10 ** 9), n)     # la misma entrada siempre
    k = (n - 1) // 2
    mediana = sorted(A)[k]
    random.seed(9)
    t0 = time.perf_counter()
    cs = []
    for _ in range(corridas):
        c = [0]
        assert quickselect(A, k, c) == mediana
        cs.append(c[0])
    segundos = time.perf_counter() - t0
    x = [c / n for c in cs]
    media, desv = st.fmean(x), st.pstdev(x)
    exacta = knuth_float(n, k + 1) / n
    assert abs(media - exacta) < 4 * desv / math.sqrt(corridas)
    print("ejercicio 9: todo correcto")
    print(f"  (a) {corridas} corridas de quickselect, n = 10^5, mediana ({segundos:.0f} s)")
    print(f"      C/n: media {media:.4f} (exacta {exacta:.4f}), desviación {desv:.4f},"
          f" mínimo {min(x):.3f}, máximo {max(x):.3f}")
    print(f"      t      medido    Markov 1/t")
    filas_markov = []
    for t in (1.1, 1.25, 1.5, 1.75, 2, 2.5, 3):
        frac = sum(v >= t * media for v in x) / len(x)
        assert frac <= 1 / t                                 # Markov nunca falla
        filas_markov.append((t, frac))
        print(f"      {t:<5}  {frac:8.4f}   {1 / t:8.4f}")
    por_encima = {u: sum(v >= u for v in x) / len(x) for u in (4, 5, 8)}
    print(f"      fracción con C >= 4n: {por_encima[4]:.4f};  >= 5n: {por_encima[5]:.4f};"
          f"  >= 8n: {por_encima[8]:.4f}")
    # la misma distribución sin datos (cadena de rangos)
    rng = random.Random(10)
    xc = [cadena_de_rangos(n, k, rng) / n for _ in range(corridas)]
    assert abs(st.fmean(xc) - media) < 4 * desv * math.sqrt(2 / corridas)
    ks = max(abs(sum(v <= z for v in x) - sum(v <= z for v in xc)) / corridas
             for z in [1 + 0.05 * i for i in range(120)])
    assert ks < 2.0 / math.sqrt(corridas)                    # Kolmogorov-Smirnov, a ojo
    print(f"      cadena de rangos: media {st.fmean(xc):.4f}; distancia KS con lo medido {ks:.4f}")
    salida["a"] = {"cs": cs, "n": n, "media": media, "exacta": exacta,
                   "markov": filas_markov, "por_encima": por_encima}

    # ------------------------------------------------------------------
    # 2) (b) El híbrido: correcto, y lineal con monedas adversarias
    # ------------------------------------------------------------------
    r = random.Random(3)
    for _ in range(2000):
        m = r.randint(1, 200)
        B = [r.randrange(r.choice([3, 20, 10 ** 6])) for _ in range(m)]
        q = r.randrange(m)
        assert hibrido(B, q, [0], r) == sorted(B)[q]
        assert hibrido(B, q, [0], r, elegir=max) == sorted(B)[q]
        assert hibrido(B, q, [0], r, elegir=min) == sorted(B)[q]
    adversario = []
    for m in (1000, 2000, 4000):
        B = random.Random(m).sample(range(10 ** 9), m)
        q = (m - 1) // 2
        c_qs, c_h, cambios = [0], [0], []
        # quickselect con el pivote siempre máximo: borra uno por vuelta
        Bq, qq = B, q
        while True:
            x_ = max(Bq)
            c_qs[0] += len(Bq) - 1
            menores = [a for a in Bq if a < x_]
            if qq < len(menores):
                Bq = menores
            else:
                break
        hibrido(B, q, c_h, elegir=max, cambios=cambios)
        piezas, gastado, c_pedazo = cambios[0]
        assert 4 * m <= gastado < 5 * m                       # la parte de quickselect
        assert c_h[0] == gastado + c_pedazo                   # más la mediana de medianas
        assert c_pedazo <= 20 * piezas                        # capítulo 6, §10: T(n) <= 20n
        assert c_qs[0] == sum(range(q, m))                    # (m-1) + ... + q
        adversario.append((m, c_qs[0] / m, c_h[0] / m, piezas))
    print("  (b) monedas adversarias (pivote = máximo), mediana:")
    for m, a_, b_, piezas in adversario:
        print(f"      n={m:5d}: quickselect {a_:8.1f} n   híbrido {b_:5.2f} n"
              f"  (cambió con {piezas} elementos)")
    salida["b"] = adversario

    # ------------------------------------------------------------------
    # 3) (c) Al azar, ordenada, todas iguales
    # ------------------------------------------------------------------
    R = 30 if rapido else 100
    entradas = {"al azar": random.Random(5).sample(range(10 ** 9), n),
                "ordenada": list(range(n)),
                "todas iguales": [7] * n}
    tabla = {}
    for nombre, B in entradas.items():
        q = (n - 1) // 2
        esperado = sorted(B)[q]
        fila = {}
        for alg, f, reps in (("quickselect", quickselect, R), ("mediana de medianas", None, 1),
                             ("híbrido", hibrido, R)):
            cuentas, t0, cambios = [], time.perf_counter(), []
            rr = random.Random(11)
            for _ in range(reps):
                c = [0]
                if f is None:
                    assert seleccionar(B, q, c) == esperado
                elif f is hibrido:
                    assert hibrido(B, q, c, rr, cambios=cambios) == esperado
                else:
                    assert quickselect(B, q, c, rr) == esperado
                cuentas.append(c[0] / n)
            ms = (time.perf_counter() - t0) / reps * 1000
            fila[alg] = (st.fmean(cuentas), max(cuentas), ms, len(cambios) / reps)
        tabla[nombre] = fila
    assert tabla["todas iguales"]["quickselect"][1] == (n - 1) / n     # una sola partición
    assert tabla["todas iguales"]["híbrido"][3] == 0
    print(f"  (c) n = 10^5, mediana; quickselect e híbrido: {R} corridas; comparaciones/n")
    print(f"      {'entrada':14s} {'algoritmo':20s} {'media':>7s} {'máximo':>7s} {'ms':>7s}"
          f" {'cambia':>7s}")
    for nombre, fila in tabla.items():
        for alg, (med, mx, ms, fr) in fila.items():
            print(f"      {nombre:14s} {alg:20s} {med:7.3f} {mx:7.3f} {ms:7.1f} {fr:7.2f}")
    m = 2000
    c2, c3 = [0], [0]
    assert quickselect_dos([7] * m, (m - 1) // 2, c2) == 7 == quickselect([7] * m, (m - 1) // 2, c3)
    assert c2[0] == sum(range(m - 1 - (m - 1) // 2, m)) and c3[0] == m - 1
    print(f"      partición en dos (capítulo 8, §6), {m} claves iguales: {c2[0]} comparaciones"
          f" ({c2[0] / m ** 2:.3f} n²); en tres: {c3[0]}")
    salida["c"] = tabla
    if guardar:
        with open(guardar, "w") as fh:
            json.dump(salida, fh)


if __name__ == "__main__":
    main()
