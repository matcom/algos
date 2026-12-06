"""Ejercicio 9 — Quickselect, Markov y un híbrido con la mediana de las medianas

Código extraído de ejercicio-09.md, en el mismo orden en que aparece allí.
Ejecutar con:  python ejercicio-09.py
La salida esperada es la de la sección "Salida" de ejercicio-09.md.
"""

import sys
sys.stdout.reconfigure(encoding="utf-8")   # para que la consola de Windows imprima δ, ≤, ⌈⌉...

# ----------------------------------------------------------------------
# Del md, sección: 1. Los dos algoritmos
# ----------------------------------------------------------------------

import random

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

def mediana_de_medianas(A, k, cuenta):
    if len(A) <= 5:
        return ordenar_grupo(A, cuenta)[k]
    medianas = [ordenar_grupo(A[i:i + 5], cuenta)[(len(A[i:i + 5]) - 1) // 2]
                for i in range(0, len(A), 5)]
    x = mediana_de_medianas(medianas, (len(medianas) - 1) // 2, cuenta)
    menores, iguales, mayores = [], [], []
    for a in A:
        cuenta[0] += 1
        if a < x:
            menores.append(a)
        else:
            cuenta[0] += 1
            (iguales if a == x else mayores).append(a)
    if k < len(menores):
        return mediana_de_medianas(menores, k, cuenta)
    if k < len(menores) + len(iguales):
        return x
    return mediana_de_medianas(mayores, k - len(menores) - len(iguales), cuenta)

# ----------------------------------------------------------------------
# Del md, sección: 2. (a) La distribución y Markov
# ----------------------------------------------------------------------

import numpy as np

def quickselect_np(A, k, rng):
    comps = 0
    while True:
        x = A[rng.integers(len(A))]
        comps += len(A) - 1
        menores = A[A < x]
        if k < len(menores):
            A = menores
            continue
        iguales = int(np.count_nonzero(A == x))
        if k < len(menores) + iguales:
            return x, comps
        k -= len(menores) + iguales
        A = A[A > x]

n = 10 ** 5
rng = np.random.default_rng(9)
entrada = rng.permutation(n)                     # n elementos distintos
mediana = n // 2
corridas = []
for _ in range(10_000):
    x, c = quickselect_np(entrada, mediana, rng)
    assert x == mediana                          # en una permutación de 0..n-1, el k-ésimo es k
    corridas.append(c / n)
corridas = np.array(corridas)
media = corridas.mean()
print(f"(a) 10 000 corridas, n = {n}: media {media:.3f} n,  desviación {corridas.std():.3f} n,"
      f"  mínimo {corridas.min():.3f} n,  máximo {corridas.max():.3f} n")
print(f"    percentiles 50 / 90 / 99 / 99.9: " +
      " / ".join(f"{np.percentile(corridas, q):.2f}" for q in (50, 90, 99, 99.9)))
print(f"\n{'t':>5} {'fracción > t·media':>19} {'Markov 1/t':>11}")
for t in (1.1, 1.25, 1.5, 2, 3):
    print(f"{t:5} {np.mean(corridas > t * media):19.4f} {1 / t:11.3f}")
print(f"\ncorridas que pasan de 4n: {np.sum(corridas > 4)} de 10 000;  de 8n: {np.sum(corridas > 8)}")

# ----------------------------------------------------------------------
# Del md, sección: 3. (b) El híbrido
# ----------------------------------------------------------------------

def hibrido(A, k, cuenta, presupuesto):
    """Quickselect hasta gastar el presupuesto; después, mediana de las medianas."""
    gastado = 0
    while True:
        if gastado + len(A) - 1 > presupuesto:          # esta vuelta pasaría de 4n
            cuenta[1] = 1                               # marca: hubo cambio
            return mediana_de_medianas(A, k, cuenta)
        x = random.choice(A)
        cuenta[0] += len(A) - 1
        gastado += len(A) - 1
        menores = [a for a in A if a < x]
        iguales = sum(1 for a in A if a == x)
        if k < len(menores):
            A = menores
        elif k < len(menores) + iguales:
            return x
        else:
            k -= len(menores) + iguales
            A = [a for a in A if a > x]

# ----------------------------------------------------------------------
# Del md, sección: 4. (c) Tres entradas y la hipótesis de claves distintas
# ----------------------------------------------------------------------

def quickselect_dos(A, k, cuenta, rng=random):
    """Dos partes: menores, y mayores o iguales (sin el pivote)."""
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

random.seed(3)
for _ in range(2000):                            # oráculo: sorted
    A = [random.randrange(random.choice([3, 30, 10 ** 6])) for _ in range(random.randint(1, 80))]
    k = random.randrange(len(A))
    for f in (quickselect, mediana_de_medianas, quickselect_dos):
        assert f(A, k, [0]) == sorted(A)[k]
    assert hibrido(A, k, [0, 0], 4 * len(A)) == sorted(A)[k]
    assert hibrido(A, k, [0, 0], 0) == sorted(A)[k]           # cambia enseguida
print("\n(c) quickselect, dos partes, mediana de las medianas e híbrido == sorted en 2000 casos")

n = 20_000
entradas = {"al azar": random.sample(range(n), n), "ordenada": list(range(n)), "todas iguales": [7] * n}
R = 30
print(f"\n{'entrada':>14} {'quickselect':>12} {'máx':>6} {'híbrido':>9} {'máx':>6} {'cambios':>8} {'med. de med.':>13}")
for nombre, A in entradas.items():
    k = n // 2
    qs, hb, cambios = [], [], 0
    for _ in range(R):
        c = [0]; quickselect(A, k, c); qs.append(c[0] / n)
        c = [0, 0]; hibrido(A, k, c, 4 * n); hb.append(c[0] / n); cambios += c[1]
    c = [0]; mediana_de_medianas(A, k, c); mm = c[0] / n
    print(f"{nombre:>14} {sum(qs) / R:12.2f} {max(qs):6.2f} {sum(hb) / R:9.2f} {max(hb):6.2f}"
          f" {cambios:>5}/{R} {mm:13.2f}")

# el peor caso forzado: presupuesto agotado, el híbrido termina con la mediana de las medianas
c = [0, 0]
hibrido(entradas["al azar"], n // 2, c, 0)
print(f"\nhíbrido con presupuesto 0 (siempre cambia): {c[0] / n:.2f} n comparaciones")

# dos partes con todas las claves iguales: cuadrático
print(f"\n{'n':>6} {'dos partes, iguales':>20} {'/ n':>8} {'tres partes, iguales':>21}")
for m in (500, 1000, 2000, 4000):
    c2, c3 = [0], [0]
    quickselect_dos([7] * m, m // 2, c2)
    quickselect([7] * m, m // 2, c3)
    print(f"{m:6} {c2[0]:20} {c2[0] / m:8.1f} {c3[0]:21}")
