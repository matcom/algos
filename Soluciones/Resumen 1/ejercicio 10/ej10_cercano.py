"""
Ejercicio 10 del Tema 1: par más cercano en una dimensión.

  1. Cota inferior Ω(n log n) en árboles de decisión algebraicos, por reducción
     desde distinción de elementos.
  2. Qué algoritmo de la conferencia 2 rompe la cota, en qué modelo, y su
     adaptación a una dimensión.

Este módulo tiene cinco bloques:

  A. Los algoritmos "de siempre": fuerza bruta (oráculo) y ordenar + recorrer.
  B. Un árbol de decisión algebraico ejecutable: `Entrada` esconde los valores y
     solo deja hacer pruebas de signo de polinomios de grado 1, contándolas. En
     ese modelo están el algoritmo O(n log n) y la reducción del ejercicio.
  C. Un argumento elemental para el sub-modelo de comparaciones: el
     lema de los vecinos, y una búsqueda exhaustiva de la profundidad óptima
     para n pequeño.
  D. El algoritmo que rompe la cota: la rejilla aleatoria de la conferencia 2
     (sección 9) adaptada a una dimensión.
  E. Una segunda salida del modelo: ordenamiento por dígitos (radix) para enteros.
"""

import math
import random
from collections import defaultdict
from itertools import permutations, product

from ej01_factores import peor_mergesort    # W(n) = n⌈log2 n⌉ − 2^⌈log2 n⌉ + 1


# ===========================================================================
# A. Los algoritmos de siempre
# ===========================================================================
def fuerza_bruta(xs):
    """Oráculo. Devuelve (distancia, i, j) con i < j, mirando los n(n−1)/2 pares."""
    n = len(xs)
    if n < 2:
        raise ValueError("hacen falta al menos dos elementos")
    mejor = None
    for i in range(n):
        for j in range(i + 1, n):
            d = abs(xs[i] - xs[j])
            if mejor is None or d < mejor[0]:
                mejor = (d, i, j)
    return mejor


def ordenar_y_recorrer(xs):
    """
    El algoritmo de la conferencia 2, sección 3: ordenar y mirar los n−1 pares
    consecutivos.  O(n log n).  Devuelve (distancia, i, j) con i < j.
    """
    if len(xs) < 2:
        raise ValueError("hacen falta al menos dos elementos")
    idx = sorted(range(len(xs)), key=lambda t: xs[t])
    mejor = None
    for a, b in zip(idx, idx[1:]):
        d = xs[b] - xs[a]                    # >= 0 porque están ordenados
        if mejor is None or d < mejor[0]:
            mejor = (d, min(a, b), max(a, b))
    return mejor


# ===========================================================================
# B. El modelo: árbol de decisión algebraico (grado 1)
# ===========================================================================
def _signo(v):
    return (v > 0) - (v < 0)


class Entrada:
    """
    Una entrada x_0, ..., x_{n-1} que el algoritmo NO puede mirar.

    Solo se la puede interrogar con pruebas de signo de un polinomio de las
    entradas, que es lo que hace un nodo de un árbol de decisión algebraico:

        signo_resta(i, j)        signo de   x_i − x_j                 (grado 1, 2 variables)
        signo_dif(i, j, k, l)    signo de   (x_j − x_i) − (x_l − x_k)  (grado 1, 4 variables)

    Cada llamada cuesta 1: `pruebas` es la profundidad del camino que recorrió
    la ejecución, es decir, el costo en el modelo.  `comparados` guarda los
    pares de índices que se compararon con `signo_resta` (se usa en la sección 4
    del .md).
    """

    def __init__(self, xs):
        self.__xs = list(xs)
        self.n = len(self.__xs)
        self.pruebas = 0
        self.comparados = set()

    def signo_resta(self, i, j):
        self.pruebas += 1
        self.comparados.add(frozenset((i, j)))
        return _signo(self.__xs[i] - self.__xs[j])

    def signo_dif(self, i, j, k, l):
        self.pruebas += 1
        return _signo((self.__xs[j] - self.__xs[i]) - (self.__xs[l] - self.__xs[k]))


def ordenar_modelo(e, idx=None):
    """Mergesort de índices usando solo `signo_resta`. Peor caso exacto: W(n)."""
    if idx is None:
        idx = list(range(e.n))
    if len(idx) <= 1:
        return idx
    m = len(idx) // 2
    I, D = ordenar_modelo(e, idx[:m]), ordenar_modelo(e, idx[m:])
    R, a, b = [], 0, 0
    while a < len(I) and b < len(D):
        if e.signo_resta(I[a], D[b]) <= 0:
            R.append(I[a])
            a += 1
        else:
            R.append(D[b])
            b += 1
    return R + I[a:] + D[b:]


def par_modelo(e):
    """
    Par más cercano como árbol de decisión algebraico: ordenar y recorrer, todo
    con pruebas de signo.  Devuelve el par de ÍNDICES (i, j), i < j.
    Costo: a lo sumo W(n) + (n − 2) pruebas.
    """
    if e.n < 2:
        raise ValueError("hacen falta al menos dos elementos")
    orden = ordenar_modelo(e)
    mejor = (orden[0], orden[1])
    for t in range(1, e.n - 1):
        cand = (orden[t], orden[t + 1])
        # hueco(mejor) − hueco(cand) > 0  <=>  el candidato es más cercano
        if e.signo_dif(mejor[0], mejor[1], cand[0], cand[1]) > 0:
            mejor = cand
    return tuple(sorted(mejor))


def distincion_via_par(e):
    """
    LA REDUCCIÓN del ejercicio.  Entrada de distinción x_1..x_n  ->  misma lista
    como entrada de par más cercano (identidad: costo 0, ninguna prueba) ->
    caja negra `par_modelo` -> UNA prueba final: signo(x_i − x_j) == 0 ?

    Devuelve True si los x son todos distintos.  Costo = pruebas(par) + 1.
    """
    if e.n < 2:
        return True
    i, j = par_modelo(e)
    return e.signo_resta(i, j) != 0


def distincion_ordenando(e):
    """Referencia: ordenar y mirar si algún par consecutivo es igual."""
    if e.n < 2:
        return True
    orden = ordenar_modelo(e)
    return all(e.signo_resta(a, b) != 0 for a, b in zip(orden, orden[1:]))


def distincion_con_ventana(w):
    """
    Algoritmo de distinción DEFECTUOSO (para probar el adversario): compara cada
    elemento solo con los w siguientes (en el orden de los índices).  Con w = 1
    son los vecinos de la lista; con w >= n − 1 es el algoritmo cuadrático, correcto.
    """
    def algoritmo(e):
        for i in range(e.n):
            for j in range(i + 1, min(i + 1 + w, e.n)):
                if e.signo_resta(i, j) == 0:
                    return False
        return True
    return algoritmo


# ===========================================================================
# C. Sub-modelo de comparaciones: el lema de los vecinos y la profundidad óptima
# ===========================================================================
def pares_vecinos_en_orden(xs):
    """Pares de índices que son consecutivos en el orden de los valores (xs sin repetidos)."""
    orden = sorted(range(len(xs)), key=lambda t: xs[t])
    return [frozenset((a, b)) for a, b in zip(orden, orden[1:])]


def contraejemplo_por_vecinos(algoritmo, n):
    """
    La receta del adversario para distinción (lema de los vecinos).

    Para cada permutación como entrada, se corre `algoritmo`; si hay un par de
    vecinos del orden que NUNCA se comparó, se iguala un elemento al otro: las
    comparaciones hechas dan las mismas respuestas, pero la entrada ahora tiene un
    repetido.  Si el algoritmo sigue diciendo "todos distintos", es un contraejemplo
    verificado.  Devuelve (entrada_original, entrada_modificada) o None.
    """
    for p in permutations(range(n)):
        e = Entrada(p)
        algoritmo(e)
        for par in pares_vecinos_en_orden(p):
            if par not in e.comparados:
                a, b = sorted(par, key=lambda t: p[t])        # p[a] < p[b], consecutivos
                q = list(p)
                q[b] = q[a]                                    # ahora x_b = x_a
                if algoritmo(Entrada(q)) is True:
                    return p, tuple(q)
    return None


def _patrones(n):
    """Todos los 'tipos de orden' posibles de n valores, con empates: vectores de rangos densos."""
    res = []
    for p in product(range(n), repeat=n):
        if set(p) == set(range(len(set(p)))):
            res.append(p)
    return res


def profundidad_optima_distincion(n, limite_k=24):
    """
    Profundidad ÓPTIMA de un árbol de decisión de comparaciones (x_i vs x_j, con
    tres respuestas <, =, >) para distinción de elementos de n valores.

    Búsqueda exhaustiva de juego: un estado es el conjunto de tipos de orden
    todavía posibles; el algoritmo elige un par, el adversario elige la respuesta
    peor.  `puede(estado, k)` dice si se decide con a lo sumo k pruebas.
    Poda: los tipos 'todos distintos' (permutaciones) solo caben en ramas < y >,
    así que con k pruebas hay lugar para a lo sumo 2^k de ellos.
    """
    pats = _patrones(n)
    hay_iguales = lambda p: len(set(p)) < n
    es_perm = lambda p: len(set(p)) == n
    pares = [(i, j) for i in range(n) for j in range(i + 1, n)]
    memo = {}

    def puede(estado, k):
        if len({hay_iguales(p) for p in estado}) == 1:
            return True
        if k == 0:
            return False
        m = sum(1 for p in estado if es_perm(p))
        if m > (1 << k):
            return False
        clave = (estado, k)
        if clave in memo:
            return memo[clave]
        resultado = False
        for i, j in pares:
            partes = defaultdict(list)
            for p in estado:
                partes[_signo(p[i] - p[j])].append(p)
            if len(partes) == 1:
                continue                       # pregunta inútil: no separa nada
            if all(puede(frozenset(v), k - 1) for v in partes.values()):
                resultado = True
                break
        memo[clave] = resultado
        return resultado

    inicio = frozenset(pats)
    for k in range(0, limite_k + 1):
        if puede(inicio, k):
            return k
    raise RuntimeError("no se encontró profundidad dentro del límite")


# ===========================================================================
# D. El algoritmo que rompe la cota: la rejilla aleatoria, en una dimensión
# ===========================================================================
def par_rejilla(xs, semilla=0, barajar=True):
    """
    Adaptación a una dimensión del algoritmo incremental aleatorio de la
    conferencia 2 (sección 9).  Costo esperado O(n).

    Se insertan los puntos en orden aleatorio, manteniendo δ = distancia mínima
    entre los ya insertados y una REJILLA de celdas de lado δ en una tabla hash
    (celda de x = ⌊x/δ⌋).

      Invariante: cada celda tiene a lo sumo un punto.  (Dos puntos en la misma
      celda están a distancia < δ, pero δ es la mínima distancia.)
      Inserción de p: un punto a distancia < δ de p está en la celda de p o en
      una de las dos vecinas.  Son 3 celdas (en el plano eran 25).
      Si δ baja, se reconstruye la rejilla con el lado nuevo.  Si δ llega a 0
      hay un repetido y se termina.

    Cada celda guarda una lista (en vez de un solo punto) para que el
    programa sea correcto aunque el invariante se rompiera por redondeo.
    Con enteros, `x // lado` es exacto.  Con flotantes supone un floor exacto
    (modelo real RAM): ver la sección 7 del .md para su límite.

    Devuelve un diccionario: d, par (índices, i < j), reconstrucciones,
    consultas (lecturas a la tabla), trabajo (lecturas + escrituras).
    """
    n = len(xs)
    if n < 2:
        raise ValueError("hacen falta al menos dos elementos")
    orden = list(range(n))
    if barajar:
        random.Random(semilla).shuffle(orden)

    a, b = orden[0], orden[1]
    d = abs(xs[a] - xs[b])
    par = (a, b)
    reconstrucciones = consultas = 0
    trabajo = 2                                    # los dos primeros se insertan

    if d != 0:
        lado = d
        rejilla = {}
        for q in (a, b):
            rejilla.setdefault(int(xs[q] // lado), []).append(q)

        for i in range(2, n):
            p = orden[i]
            c = int(xs[p] // lado)
            antes = d
            for dc in (-1, 0, 1):                  # las 3 celdas que pueden tener algo < δ
                consultas += 1
                trabajo += 1
                for q in rejilla.get(c + dc, ()):
                    dist = abs(xs[p] - xs[q])
                    if dist < d:
                        d, par = dist, (q, p)
            if d < antes:                          # δ bajó: reconstruir con lado nuevo
                reconstrucciones += 1
                if d == 0:
                    break                          # hay un repetido: respuesta 0
                lado = d
                rejilla = {}
                for q in orden[:i + 1]:
                    rejilla.setdefault(int(xs[q] // lado), []).append(q)
                trabajo += i + 1
            else:
                rejilla.setdefault(c, []).append(p)
                trabajo += 1

    return {"d": d, "par": tuple(sorted(par)), "reconstrucciones": reconstrucciones,
            "consultas": consultas, "trabajo": trabajo}


def esperanza_reconstrucciones(n):
    """E[reconstrucciones] = Σ_{k=3}^{n} 2/k = 2·H_n − 3   (cuando el par más cercano es único)."""
    return sum(2 / k for k in range(3, n + 1))


def esperanza_trabajo(n):
    """
    E[trabajo] cuando el par más cercano de cada prefijo es único:
        2  (los dos primeros)  +  3(n−2)  (lecturas)
        + Σ_{k=3}^{n} [ (1 − 2/k)·1 + (2/k)·k ]      (escritura normal o reconstrucción)
    """
    return 2 + 3 * (n - 2) + sum((1 - 2 / k) + 2 for k in range(3, n + 1))


def entrada_armonica(n):
    """
    La entrada que destruye el algoritmo si NO se baraja: enteros cuyas distancias
    entre vecinos son L//1, L//2, L//3, ... (estrictamente decrecientes mientras
    n <= 10^6).  En ese orden cada inserción baja δ, así que hay n−2 reconstrucciones.
    """
    L = 10 ** 12
    p = [0]
    for j in range(1, n):
        p.append(p[-1] + L // j)
    return p


# ===========================================================================
# E. Otra salida del modelo: ordenamiento por dígitos (enteros)
# ===========================================================================
def par_radix(xs, base=256):
    """
    Par más cercano para ENTEROS en O(n · ⌈log_base(U)⌉): radix sort de índices
    (cada pasada indexa un arreglo por un dígito: lo que un árbol de decisión no
    puede hacer) y recorrido de consecutivos.  Es el ordenamiento por conteo de
    la conferencia 5, sección 9, aplicado a este problema.
    """
    if any(not isinstance(x, int) for x in xs):
        raise TypeError("par_radix es solo para enteros")
    if len(xs) < 2:
        raise ValueError("hacen falta al menos dos elementos")
    m = min(xs)
    ys = [x - m for x in xs]
    idx = list(range(len(xs)))
    tope, exp = max(ys), 1
    while tope // exp > 0:
        cubos = [[] for _ in range(base)]
        for t in idx:
            cubos[(ys[t] // exp) % base].append(t)
        idx = [t for c in cubos for t in c]
        exp *= base
    mejor = None
    for a, b in zip(idx, idx[1:]):
        d = ys[b] - ys[a]
        if mejor is None or d < mejor[0]:
            mejor = (d, min(a, b), max(a, b))
    return mejor


# ===========================================================================
if __name__ == "__main__":
    rng = random.Random(10)
    xs = [rng.random() for _ in range(12)]
    print("entrada:", [round(x, 3) for x in xs])
    print("fuerza bruta        :", fuerza_bruta(xs))
    print("ordenar y recorrer  :", ordenar_y_recorrer(xs))
    r = par_rejilla(xs, semilla=1)
    print("rejilla aleatoria   :", (r["d"], *r["par"]), f"({r['reconstrucciones']} reconstrucciones)")
    e = Entrada(xs)
    print("árbol algebraico    :", par_modelo(e), f"con {e.pruebas} pruebas de signo")
    print()
    print(f"{'n':>3} {'⌈log2 n!⌉':>10} {'óptimo distinción':>18} {'ordenar+vecinos':>16}")
    for n in range(2, 5):
        print(f"{n:>3} {math.ceil(math.log2(math.factorial(n))):>10} "
              f"{profundidad_optima_distincion(n):>18} {peor_mergesort(n) + n - 1:>16}")
