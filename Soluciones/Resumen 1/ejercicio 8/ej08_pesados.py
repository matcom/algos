"""
Ejercicio 8 del Tema 1: el elemento que aparece más de n/3 veces.

Generaliza Boyer-Moore (conferencia 3, §3-4) a dos candidatos. Sólo se usan
comparaciones por igualdad (no hay orden ni hash) y memoria extra O(1).

Contenido
---------
* `primera_pasada`      el algoritmo de dos candidatos (el que se demuestra en el .md)
* `pesados`             la versión correcta: primera pasada + verificación
* `sin_verificar`       el atajo del enunciado: devuelve los candidatos con contador > 0
* `oraculo`             cuenta todo con un Counter (sólo para comparar)
* `se_parte_en_grupos`  el lema de la partición en k-tuplas de elementos distintos
* `partir_ciclico`      la construcción de la demostración del lema (reparto cíclico)
* `primera_pasada_vigilada`  ejecuta el invariante reforzado en cada paso (assert)
* `misra_gries`, `pesados_k`, `primera_pasada_vigilada_k`   la generalización a n/k
* `boyer_moore`         el algoritmo de la conferencia 3 (k = 2), para compararlo
* generadores de pruebas y `tasa_de_fallos`
"""

import random
from collections import Counter
from itertools import combinations, product

# Centinelas distintos entre sí y distintos de cualquier elemento de la entrada:
# así "c1 != c2" vale desde el primer paso, sin casos especiales.
_S1, _S2 = object(), object()


# ---------------------------------------------------------------------------
# 1. El algoritmo de dos candidatos
# ---------------------------------------------------------------------------
def primera_pasada(A, traza=None, cuenta=None):
    """
    Devuelve el estado final (c1, k1, c2, k2).

    traza:  si es una lista, se le agrega (i, x, acción, c1, k1, c2, k2) por paso.
    cuenta: si es una lista [0], se le suman las comparaciones por igualdad.

    Un candidato con contador 0 no "existe": su valor es basura de un paso
    anterior. Si el elemento actual coincide con ese valor, igual se incrementa
    (es lo mismo que haberlo elegido como candidato nuevo).
    """
    c1, k1, c2, k2 = _S1, 0, _S2, 0
    for i, x in enumerate(A):
        if cuenta:
            cuenta[0] += 1
        if x == c1:
            k1 += 1
            accion = "c1+"
        else:
            if cuenta:
                cuenta[0] += 1
            if x == c2:
                k2 += 1
                accion = "c2+"
            elif k1 == 0:
                c1, k1 = x, 1
                accion = "nuevo c1"
            elif k2 == 0:
                c2, k2 = x, 1
                accion = "nuevo c2"
            else:                      # x, c1 y c2 son tres valores distintos: se cancelan
                k1 -= 1
                k2 -= 1
                accion = "cancela"
        if traza is not None:
            traza.append((i, x, accion, c1, k1, c2, k2))
    return c1, k1, c2, k2


def _vivos(estado):
    c1, k1, c2, k2 = estado
    return [c for c, k in ((c1, k1), (c2, k2)) if k > 0]


def pesados(A, cuenta=None):
    """Versión correcta: devuelve los elementos con más de n/3 apariciones."""
    n = len(A)
    cand = _vivos(primera_pasada(A, cuenta=cuenta))
    veces = [0] * len(cand)
    for x in A:                                       # segunda pasada: verificar
        for j, c in enumerate(cand):
            if cuenta:
                cuenta[0] += 1
            if x == c:
                veces[j] += 1
    return [c for c, m in zip(cand, veces) if 3 * m > n]


def sin_verificar(A):
    """El atajo: los candidatos con contador positivo, sin segunda pasada."""
    return _vivos(primera_pasada(A))


def oraculo(A):
    """Cuenta todo. Devuelve el conjunto de elementos con más de n/3 apariciones."""
    n = len(A)
    return {x for x, m in Counter(A).items() if 3 * m > n}


# ---------------------------------------------------------------------------
# 2. El lema de la partición, y su construcción
# ---------------------------------------------------------------------------
def se_parte_en_grupos(S, k):
    """
    Lema: un multiconjunto S (un Counter) se parte en grupos de k elementos
    distintos si y sólo si |S| es múltiplo de k y ningún elemento ocupa más de |S|/k.
    """
    total = sum(S.values())
    return total % k == 0 and all(k * m <= total for m in S.values())


def partir_ciclico(S, k):
    """
    La construcción de la demostración (suficiencia): se escribe S con los
    iguales juntos, y la posición i va al grupo i mod t, con t = |S|/k.
    Devuelve la lista de t grupos; asume que se cumple la condición del lema.
    """
    total = sum(S.values())
    assert se_parte_en_grupos(S, k), "no se cumple la condición del lema"
    t = total // k
    ordenado = [x for x, m in S.items() for _ in range(m)]      # los iguales, juntos
    grupos = [[] for _ in range(t)]
    for i, x in enumerate(ordenado):
        grupos[i % t].append(x)
    return grupos


def se_parte_a_fuerza_bruta(S, k):
    """Oráculo del lema: busca la partición de verdad, sin la condición numérica."""
    S = Counter({x: m for x, m in S.items() if m > 0})
    total = sum(S.values())
    if total == 0:
        return True
    if total % k:
        return False
    x = next(iter(S))                                 # x tiene que estar en algún grupo
    otros = [y for y in S if y != x]
    for resto in combinations(otros, k - 1):
        nuevo = S.copy()
        for y in (x,) + resto:
            nuevo[y] -= 1
        if se_parte_a_fuerza_bruta(nuevo, k):
            return True
    return False


# ---------------------------------------------------------------------------
# 3. El invariante reforzado, ejecutable
# ---------------------------------------------------------------------------
def primera_pasada_vigilada(A):
    """
    Corre la primera pasada y comprueba en CADA paso el invariante:

        A[1..i] = k1 copias de c1 + k2 copias de c2 + t ternas de elementos distintos,
        y c1 != c2.

    Quitar las copias y mirar si el resto se parte en ternas es el lema de arriba.
    """
    traza = []
    estado = primera_pasada(A, traza)
    for i, x, accion, c1, k1, c2, k2 in traza:
        resto = Counter(A[:i + 1])
        if k1 > 0:
            resto[c1] -= k1
        if k2 > 0:
            resto[c2] -= k2
        assert c1 != c2, f"c1 == c2 en el paso {i}"
        assert min(resto.values(), default=0) >= 0, f"más copias que apariciones en el paso {i}"
        assert se_parte_en_grupos(resto, 3), f"el invariante falla en el paso {i}: {A[:i + 1]}"
    return estado


# ---------------------------------------------------------------------------
# 4. Generalización a n/k  (Misra-Gries) y el caso k = 2 (Boyer-Moore)
# ---------------------------------------------------------------------------
def misra_gries(A, k):
    """
    k-1 pares [candidato, contador]. Para k = 3 hace exactamente lo mismo que
    `primera_pasada` (mismo orden de revisión); para k = 2, lo que Boyer-Moore.
    Sólo usa igualdad. Tiempo O(n·k), memoria O(k).
    """
    ranuras = [[object(), 0] for _ in range(k - 1)]
    for x in A:
        for r in ranuras:
            if x == r[0]:
                r[1] += 1
                break
        else:
            for r in ranuras:
                if r[1] == 0:
                    r[0], r[1] = x, 1
                    break
            else:
                for r in ranuras:
                    r[1] -= 1
    return ranuras


def pesados_k(A, k):
    """Los elementos con más de n/k apariciones: Misra-Gries + verificación."""
    n = len(A)
    cand = [c for c, m in misra_gries(A, k) if m > 0]
    veces = [sum(1 for x in A if x == c) for c in cand]
    return [c for c, m in zip(cand, veces) if k * m > n]


def primera_pasada_vigilada_k(A, k):
    """El invariante general: A[1..i] = copias de los candidatos + grupos de k elementos distintos."""
    for i in range(len(A) + 1):
        ranuras = misra_gries(A[:i], k)
        resto = Counter(A[:i])
        vivos = [c for c, m in ranuras if m > 0]
        assert len(set(vivos)) == len(vivos), "candidatos repetidos"
        for c, m in ranuras:
            if m > 0:
                resto[c] -= m
        assert min(resto.values(), default=0) >= 0, f"más copias que apariciones (prefijo {i})"
        assert se_parte_en_grupos(resto, k), f"invariante falso con k={k} en el prefijo {i}: {A[:i]}"
    return misra_gries(A, k)


def boyer_moore(A):
    """La primera pasada de la conferencia 3, §3. Devuelve (candidato, contador)."""
    candidato, c = None, 0
    for x in A:
        if c == 0:
            candidato, c = x, 1
        elif x == candidato:
            c += 1
        else:
            c -= 1
    return candidato, c


# ---------------------------------------------------------------------------
# 5. Generadores de pruebas (el análogo de la conferencia 3, §5)
# ---------------------------------------------------------------------------
ALFABETO = "ABCDE"


def gen_dos_pesados(rng, n):
    """Planta DOS elementos con más de n/3 apariciones y rellena al azar. (Necesita n >= 4.)"""
    n = max(n, 4)
    a, b = rng.sample(ALFABETO, 2)
    m = n // 3 + 1
    A = [a] * m + [b] * m + [rng.choice(ALFABETO) for _ in range(n - 2 * m)]
    rng.shuffle(A)
    return A


def gen_un_pesado(rng, n):
    """Planta UN elemento con más de n/3 apariciones y rellena al azar."""
    a = rng.choice(ALFABETO)
    m = n // 3 + 1
    A = [a] * m + [rng.choice(ALFABETO) for _ in range(n - m)]
    rng.shuffle(A)
    return A


GENERADORES = {
    "dos pesados plantados": gen_dos_pesados,
    "un pesado plantado": gen_un_pesado,
    "binario": lambda rng, n: [rng.choice("AB") for _ in range(n)],
    "3 símbolos": lambda rng, n: [rng.choice("ABC") for _ in range(n)],
    "5 símbolos": lambda rng, n: [rng.choice("ABCDE") for _ in range(n)],
}


def tasa_de_fallos(generar, candidato, n_min, n_max, casos, semilla):
    """Fracción de arreglos en los que `candidato(A)` (como conjunto) difiere del oráculo."""
    rng = random.Random(semilla)
    malos = 0
    for _ in range(casos):
        A = generar(rng, rng.randint(n_min, n_max))
        malos += set(candidato(A)) != oraculo(A)
    return malos / casos


# ---------------------------------------------------------------------------
# 6. Enumeración exhaustiva
# ---------------------------------------------------------------------------
def todos_los_arreglos(simbolos, largo_max, largo_min=0):
    """Todos los arreglos con elementos de range(simbolos) y largo en [largo_min, largo_max]."""
    for largo in range(largo_min, largo_max + 1):
        yield from product(range(simbolos), repeat=largo)


def clasificar_exhaustivo(simbolos, largo_max):
    """
    Para cada número h de elementos pesados (0, 1 o 2): cuántos arreglos hay y en
    cuántos se equivoca el atajo. También cuenta los falsos negativos (deben ser 0).
    """
    tabla = {0: [0, 0], 1: [0, 0], 2: [0, 0]}
    falsos_negativos = 0
    for A in todos_los_arreglos(simbolos, largo_max, 1):
        verdad = oraculo(A)
        salida = set(sin_verificar(A))
        h = len(verdad)
        tabla[h][0] += 1
        tabla[h][1] += salida != verdad
        falsos_negativos += not verdad <= salida
    return tabla, falsos_negativos


if __name__ == "__main__":
    for A in ["ABCABDABCAB", "ABCDB", "ABCD", "ABCDE", "AAAAB"]:
        print(f"{A:>12}  pesados = {sorted(pesados(A))!s:12} sin verificar = {sin_verificar(A)}")
