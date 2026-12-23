"""Ejercicio 9 del resumen de la Parte II: quickselect, mediana de medianas y un híbrido.

Hay dos familias de código y las pruebas las obligan a coincidir:

  * `*_libro`: los algoritmos del capítulo 6 (§9) y del capítulo 8 (§8) escritos tal cual,
    sobre listas de Python.  Son la referencia: lentos, pero idénticos al texto.
  * `quickselect`, `seleccionar_mm`, `hibrido`: las mismas cuentas sobre arreglos de numpy,
    para poder correr n = 10^5 diez mil veces.  Con las mismas elecciones de pivote devuelven
    la misma respuesta y el MISMO número de comparaciones que la referencia.

Cómo se cuenta (cada algoritmo cuenta como en su capítulo, que no los unifica):
  * quickselect (cap. 8):      len(A) - 1 comparaciones por vuelta (el pivote contra los demás).
  * mediana de medianas (cap. 6): inserción en los grupos de 5, y el reparto cuesta 1 comparación
    por elemento más 1 por cada elemento que no es menor que el pivote (a < x, y si no, a == x).
  * el híbrido suma las dos fases, cada una con su propia convención.

El pivote se elige con `elegir(A) -> índice`, para poder inyectar un adversario que ve el arreglo.
"""
from __future__ import annotations

import math
import random
from fractions import Fraction

import numpy as np

G = 5                                    # tamaño de grupo del capítulo 6


# =========================================================================== #
# A. Los algoritmos del libro, tal cual (listas de Python)
# =========================================================================== #
def quickselect_libro(A, k, cuenta, elegir):
    """Capítulo 8, §8.  Única diferencia: `random.choice(A)` pasa a ser `A[elegir(A)]`."""
    while True:
        x = A[elegir(A)]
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


def ordenar_grupo(G_, cuenta):           # capítulo 6, §9: inserción, contando comparaciones
    G_ = list(G_)
    for i in range(1, len(G_)):
        j = i
        while j > 0:
            cuenta[0] += 1
            if G_[j] >= G_[j - 1]:
                break
            G_[j], G_[j - 1] = G_[j - 1], G_[j]
            j -= 1
    return G_


def pivote_libro(A, cuenta, g=G):
    medianas = []
    for i in range(0, len(A), g):
        grupo = ordenar_grupo(A[i:i + g], cuenta)
        medianas.append(grupo[(len(grupo) - 1) // 2])
    return seleccionar_libro(medianas, (len(medianas) - 1) // 2, cuenta, g)


def seleccionar_libro(A, k, cuenta, g=G):
    """Capítulo 6, §9, sin el parámetro `niveles` (que solo servía para una figura)."""
    if len(A) <= g:
        return ordenar_grupo(A, cuenta)[k]
    x = pivote_libro(A, cuenta, g)
    menores, iguales, mayores = [], [], []
    for a in A:
        cuenta[0] += 1
        if a < x:
            menores.append(a)
        else:
            cuenta[0] += 1
            (iguales if a == x else mayores).append(a)
    if k < len(menores):
        return seleccionar_libro(menores, k, cuenta, g)
    if k < len(menores) + len(iguales):
        return x
    return seleccionar_libro(mayores, k - len(menores) - len(iguales), cuenta, g)


def hibrido_libro(A, k, elegir, factor=4, g=G):
    """El híbrido del ejercicio, sobre listas: quickselect y, si ya gastó `factor`·n comparaciones
    (n = tamaño ORIGINAL), la mediana de medianas sobre el pedazo que queda.
    Devuelve (valor, comparaciones de quickselect, comparaciones de la mediana de medianas)."""
    n = len(A)
    qs, mm = [0], [0]
    while True:
        if qs[0] >= factor * n:                      # presupuesto agotado: se cambia de algoritmo
            return seleccionar_libro(A, k, mm, g), qs[0], mm[0]
        x = A[elegir(A)]
        qs[0] += len(A) - 1
        menores = [a for a in A if a < x]
        iguales = sum(1 for a in A if a == x)
        if k < len(menores):
            A = menores
        elif k < len(menores) + iguales:
            return x, qs[0], mm[0]
        else:
            k -= len(menores) + iguales
            A = [a for a in A if a > x]


def quickselect_dos_libro(A, k, cuenta, elegir):
    """El error plantado del capítulo 8, §6, trasladado a la selección: los iguales al pivote
    van al lado de los mayores.  Responde bien con cualquier entrada."""
    while True:
        i = elegir(A)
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


# =========================================================================== #
# B. Las mismas cuentas con numpy
# =========================================================================== #
def _coste_insercion(grupo):
    """Comparaciones de `ordenar_grupo` sobre un grupo pequeño: por cada elemento i,
    (cuántos anteriores son mayores) + 1 si la inserción termina por una comparación."""
    total = 0
    for i in range(1, len(grupo)):
        mayores = int((grupo[:i] > grupo[i]).sum())
        total += mayores + (1 if mayores < i else 0)
    return total


def _coste_grupos_completos(M):
    """Lo mismo para todos los grupos de 5 a la vez (M tiene forma (grupos, 5))."""
    total = 0
    for i in range(1, M.shape[1]):
        mayores = (M[:, :i] > M[:, [i]]).sum(axis=1)
        total += int(mayores.sum() + (mayores < i).sum())
    return total


class _MM:
    """La mediana de medianas con grupos de 5, con su contador."""

    def __init__(self):
        self.cuenta = 0

    def pivote(self, A):
        m = len(A)
        completo = m // G * G
        M = A[:completo].reshape(-1, G)
        self.cuenta += _coste_grupos_completos(M)
        medianas = np.sort(M, axis=1)[:, (G - 1) // 2]
        if completo < m:
            ultimo = A[completo:]
            self.cuenta += _coste_insercion(ultimo)
            medianas = np.append(medianas, np.sort(ultimo)[(len(ultimo) - 1) // 2])
        return self.seleccionar(medianas, (len(medianas) - 1) // 2)

    def seleccionar(self, A, k):
        if len(A) <= G:
            self.cuenta += _coste_insercion(A)
            return int(np.sort(A)[k])
        x = self.pivote(A)
        no_menor = A >= x
        self.cuenta += len(A) + int(no_menor.sum())
        menores = A[~no_menor]
        n_iguales = int((A == x).sum())
        if k < len(menores):
            return self.seleccionar(menores, k)
        if k < len(menores) + n_iguales:
            return int(x)
        return self.seleccionar(A[A > x], k - len(menores) - n_iguales)


def seleccionar_mm(A, k):
    """Mediana de medianas (capítulo 6).  Devuelve (valor, comparaciones)."""
    mm = _MM()
    return mm.seleccionar(np.asarray(A), k), mm.cuenta


def quickselect(A, k, elegir):
    """Quickselect (capítulo 8).  Devuelve (valor, comparaciones)."""
    A = np.asarray(A)
    cuenta = 0
    while True:
        x = A[elegir(A)]
        cuenta += len(A) - 1
        menores = A[A < x]
        n_iguales = int((A == x).sum())
        if k < len(menores):
            A = menores
        elif k < len(menores) + n_iguales:
            return int(x), cuenta
        else:
            k -= len(menores) + n_iguales
            A = A[A > x]


def hibrido(A, k, elegir, factor=4):
    """El híbrido.  Devuelve (valor, comparaciones de quickselect, comparaciones de la mediana
    de medianas).  La segunda fase es 0 si el presupuesto no se agotó."""
    A = np.asarray(A)
    n = len(A)
    cuenta = 0
    while True:
        if cuenta >= factor * n:
            mm = _MM()
            return mm.seleccionar(A, k), cuenta, mm.cuenta
        x = A[elegir(A)]
        cuenta += len(A) - 1
        menores = A[A < x]
        n_iguales = int((A == x).sum())
        if k < len(menores):
            A = menores
        elif k < len(menores) + n_iguales:
            return int(x), cuenta, 0
        else:
            k -= len(menores) + n_iguales
            A = A[A > x]


def quickselect_dos(A, k, elegir):
    """El error plantado, con numpy: `A[:i] + A[i+1:]` pasa a `np.delete`.  Devuelve (valor, comparaciones)."""
    A = np.asarray(A)
    cuenta = 0
    while True:
        i = elegir(A)
        x = A[i]
        resto = np.delete(A, i)
        cuenta += len(resto)
        menores = resto[resto < x]
        if k < len(menores):
            A = menores
        elif k == len(menores):
            return int(x), cuenta
        else:
            k -= len(menores) + 1
            A = resto[resto >= x]


def hibrido_dos(A, k, elegir, factor=4):
    """El híbrido con el reparto en dos partes del error plantado en la primera fase."""
    A = np.asarray(A)
    n = len(A)
    cuenta = 0
    while True:
        if cuenta >= factor * n:
            mm = _MM()
            return mm.seleccionar(A, k), cuenta, mm.cuenta
        i = elegir(A)
        x = A[i]
        resto = np.delete(A, i)
        cuenta += len(resto)
        menores = resto[resto < x]
        if k < len(menores):
            A = menores
        elif k == len(menores):
            return int(x), cuenta, 0
        else:
            k -= len(menores) + 1
            A = resto[resto >= x]


# =========================================================================== #
# C. Quién elige el pivote
# =========================================================================== #
def al_azar(rng: random.Random):
    """El pivote del capítulo 8: uniforme entre los elementos del subarreglo."""
    return lambda A: rng.randrange(len(A))


def adversario_minimo(A):
    """Siempre el mínimo: cada vuelta quita un solo elemento."""
    return int(np.argmin(A)) if isinstance(A, np.ndarray) else A.index(min(A))


def adversario_maximo(A):
    return int(np.argmax(A)) if isinstance(A, np.ndarray) else A.index(max(A))


def adversario_alterno():
    """Mínimo, máximo, mínimo, ...  Con estado, así que se crea uno por corrida."""
    estado = [0]

    def elegir(A):
        estado[0] ^= 1
        return adversario_minimo(A) if estado[0] else adversario_maximo(A)
    return elegir


def adversario_primero(A):
    """El pivote del capítulo 8, §2 (el primer elemento), que sobre una entrada ordenada es el mínimo."""
    return 0


# =========================================================================== #
# D. Cotas de peor caso de la mediana de medianas (para la demostración de (b))
# =========================================================================== #
def _lado(m):
    """Cota del capítulo 6, §9, para la cubeta en la que se sigue (m >= 6): m menos los descartados,
    y nunca más de m - 1 porque el pivote mismo sale."""
    medianas = -(-m // G)
    return min(m - 1, m - 3 * (-(-medianas // 2) - 2))


def cota_peor_mm(N):
    """U[m] para m <= N: cota superior, EN COMPARACIONES EXACTAS del código de la §9, del costo de
    `seleccionar` sobre cualquier arreglo de m elementos (con o sin repetidos).

        m <= 5 :  m(m-1)/2                       (inserción en el peor orden)
        m >= 6 :  U[m] = max(U[m-1], 4m + U[ceil(m/5)] + U[lado(m)])

    El 4m sale de: ordenar los grupos cuesta a lo sumo 2 por elemento (10 por grupo de 5) y el
    reparto a lo sumo 2 por elemento.  El máximo con U[m-1] vuelve monótona la cota, que es lo que
    hace falta para acotar el costo de la cubeta real por U[lado(m)]."""
    U = [0] * (N + 1)
    for m in range(1, min(N, G) + 1):
        U[m] = m * (m - 1) // 2
    for m in range(G + 1, N + 1):
        U[m] = max(U[m - 1], 4 * m + U[-(-m // G)] + U[_lado(m)])
    return U


# =========================================================================== #
# E. El valor exacto del costo esperado de quickselect (claves distintas)
# =========================================================================== #
def armonico(n):
    return math.fsum(1.0 / i for i in range(1, n + 1))


def esperado_cerrado(n, k):
    """E[comparaciones] de quickselect con claves distintas, k de 0 a n-1 (Knuth, TAOCP vol. 3, §5.2.2).
    Se verifica contra la recurrencia exacta en las pruebas; la demostración del ejercicio no la usa."""
    m = k + 1
    return 2 * ((n + 1) * armonico(n) - (n + 3 - m) * armonico(n + 1 - m) - (m + 2) * armonico(m) + n + 3)


def esperado_recurrencia(nmax):
    """E[n][k] EXACTO (Fraction) por la recurrencia: el pivote tiene rango r uniforme; si r < k se sigue
    a la derecha con n-1-r elementos y k-r-1, si r > k a la izquierda con r elementos, y si r = k se acaba."""
    E = [[Fraction(0)] * max(n, 1) for n in range(nmax + 1)]
    for n in range(2, nmax + 1):
        for k in range(n):
            s = sum((E[n - 1 - r][k - r - 1] for r in range(k)), Fraction(0))
            s += sum((E[r][k] for r in range(k + 1, n)), Fraction(0))
            E[n][k] = (n - 1) + s / n
    return E


# =========================================================================== #
# F. Entradas
# =========================================================================== #
def entrada(tipo, n, semilla=9):
    if tipo == "azar":
        return np.array(random.Random(semilla).sample(range(10 * n), n), dtype=np.int64)
    if tipo == "ordenada":
        return np.arange(n, dtype=np.int64)
    if tipo == "iguales":
        return np.full(n, 7, dtype=np.int64)
    raise ValueError(tipo)


def mediana_idx(n):
    """El k de la mediana según el capítulo 6, §8."""
    return (n - 1) // 2
