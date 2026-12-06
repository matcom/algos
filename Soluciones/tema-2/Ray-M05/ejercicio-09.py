"""Ejercicio 9: quickselect, mediana de medianas y el híbrido.

Uso:  python ejercicio-09.py
Imprime las tablas que usa ejercicio-09.md. Cuenta comparaciones, no segundos.
"""

import math
import time

import numpy as np

SORT5 = {0: 0, 1: 0, 2: 1, 3: 3, 4: 5, 5: 7}  # comparaciones para ordenar un grupo de a lo más 5


# Quickselect (cap. 8, §8): pivote al azar, seguir por un solo lado

def quickselect_parcial(a, k, rng, tres_vias=False, presupuesto=None):
    """k-ésimo menor de a (k desde 0). Cuesta una comparación por elemento no pivote
    en cada partición. Si antes de una partición ya se gastaron `presupuesto`
    comparaciones, se detiene y devuelve (None, comps, a_restante, k_restante)."""
    comps = 0
    while True:
        m = len(a)
        if m == 1:
            return a[0], comps, a, 0
        if presupuesto is not None and comps >= presupuesto:
            return None, comps, a, k
        i = int(rng.integers(m))
        p = a[i]
        otros = np.delete(a, i)
        comps += m - 1
        menores = otros[otros < p]
        if tres_vias:
            mayores = otros[otros > p]
            if k < len(menores):
                a = menores
            elif k < m - len(mayores):
                return p, comps, a, k
            else:
                k -= m - len(mayores)
                a = mayores
        else:                       # dos partes: los iguales al pivote van a la derecha
            mayores = otros[otros >= p]
            if k < len(menores):
                a = menores
            elif k == len(menores):
                return p, comps, a, k
            else:
                k -= len(menores) + 1
                a = mayores


def quickselect(a, k, rng, tres_vias=False):
    v, comps, _, _ = quickselect_parcial(a, k, rng, tres_vias)
    return v, comps


# Mediana de medianas (cap. 6, §8–§9): grupos de 5 y tres cubetas

def mediana_de_medianas(a, k):
    """k-ésimo menor de a (k desde 0) en tiempo lineal en el peor caso."""
    cont = [0]
    return _mom(a, k, cont), cont[0]


def _mom(a, k, cont):
    m = len(a)
    if m <= 5:
        cont[0] += SORT5[m]
        return np.sort(a)[k]
    g = m // 5
    grupos = np.sort(a[:5 * g].reshape(g, 5), axis=1)
    cont[0] += 7 * g
    medianas = list(grupos[:, 2])
    resto = np.sort(a[5 * g:])
    if len(resto):
        cont[0] += SORT5[len(resto)]
        medianas.append(resto[(len(resto) - 1) // 2])
    medianas = np.array(medianas)
    p = _mom(medianas, (len(medianas) - 1) // 2, cont)
    menores = a[a < p]
    mayores = a[a > p]
    cont[0] += m - 1
    if k < len(menores):
        return _mom(menores, k, cont)
    if k < m - len(mayores):
        return p
    return _mom(mayores, k - (m - len(mayores)), cont)


# Híbrido: quickselect hasta gastar 4n comparaciones, luego mediana de medianas

def hibrido(a, k, rng, tres_vias=False):
    n = len(a)
    v, comps, resto, kk = quickselect_parcial(a, k, rng, tres_vias, presupuesto=4 * n)
    if v is not None:
        return v, comps, False
    v, c2 = mediana_de_medianas(resto, kk)
    return v, comps + c2, True


# Experimentos

def parte_a(n=10**5, corridas=10_000, semilla=1):
    rng = np.random.default_rng(semilla)
    a = rng.permutation(n)
    k = n // 2
    cs = np.array([quickselect(a, k, rng)[1] for _ in range(corridas)]) / n
    media = cs.mean()
    print(f"n = {n}, {corridas} corridas, mediana (k = {k})")
    print(f"\ncomparaciones / n: media {media:.3f}, desviación {cs.std():.3f}, "
          f"mínimo {cs.min():.3f}, máximo {cs.max():.3f}\n")
    print("| comparaciones / n | corridas |")
    print("|:--|--:|")
    cortes = [0, 1.5, 2, 2.5, 3, 3.5, 4, 5, 6, 8, 10, 20, float("inf")]
    for lo, hi in zip(cortes, cortes[1:]):
        c = int(((cs >= lo) & (cs < hi)).sum())
        etiqueta = f"[{lo}, {hi})" if hi != float("inf") else f"≥ {lo}"
        print(f"| {etiqueta} | {c} |")
    print("\n| t | fracción de corridas > t · media | cota de Markov 1/t |")
    print("|--:|--:|--:|")
    for t in (1.25, 1.5, 2, 3, 4, 5):
        print(f"| {t} | {(cs > t * media).mean():.4f} | {1 / t:.4f} |")


def parte_c(n=10_000, corridas=100, semilla=2):
    rng = np.random.default_rng(semilla)
    entradas = {
        "al azar": rng.permutation(n),
        "ordenada": np.arange(n),
        "todas iguales": np.zeros(n, dtype=np.int64),
    }
    k = n // 2
    print(f"n = {n}, mediana, comparaciones / n (media de {corridas} corridas; "
          f"la mediana de medianas no usa azar)\n")
    print("| entrada | quickselect | quickselect 3 vías | mediana de medianas | híbrido | corridas del híbrido que cambian de método |")
    print("|:--|--:|--:|--:|--:|--:|")
    for nombre, a in entradas.items():
        reps = corridas if nombre != "todas iguales" else 20
        q = np.mean([quickselect(a, k, rng)[1] for _ in range(reps)]) / n
        q3 = np.mean([quickselect(a, k, rng, True)[1] for _ in range(reps)]) / n
        mm = mediana_de_medianas(a, k)[1] / n
        hs = [hibrido(a, k, rng) for _ in range(reps)]
        h = np.mean([x[1] for x in hs]) / n
        cambian = sum(x[2] for x in hs)
        print(f"| {nombre} | {q:.2f} | {q3:.2f} | {mm:.2f} | {h:.2f} | {cambian} de {reps} |")
    print("\nTodas iguales, quickselect de dos partes: comparaciones / n² según n\n")
    print("| n | comparaciones | comparaciones / n² |")
    print("|--:|--:|--:|")
    for m in (1000, 2000, 4000, 8000):
        a = np.zeros(m, dtype=np.int64)
        c = quickselect(a, m // 2, rng)[1]
        print(f"| {m} | {c:,} | {c / m ** 2:.3f} |")
    print("\nPeor entrada del híbrido (todas iguales): máximo observado / n =",
          f"{max(hibrido(entradas['todas iguales'], k, rng)[1] for _ in range(20)) / n:.2f}")


def verificar(n=2000, corridas=50, semilla=3):
    """Los tres algoritmos devuelven siempre el elemento correcto."""
    rng = np.random.default_rng(semilla)
    for _ in range(corridas):
        a = rng.integers(0, 50, n)           # con muchas repeticiones
        k = int(rng.integers(n))
        esperado = np.sort(a)[k]
        assert quickselect(a, k, rng)[0] == esperado
        assert quickselect(a, k, rng, True)[0] == esperado
        assert mediana_de_medianas(a, k)[0] == esperado
        assert hibrido(a, k, rng)[0] == esperado


if __name__ == "__main__":
    verificar()
    t0 = time.perf_counter()
    print("### (a) Distribución de quickselect\n")
    parte_a()
    print("\n### (c) Híbrido y originales\n")
    parte_c()
    print(f"\n(tiempo total {time.perf_counter() - t0:.0f} s)")
