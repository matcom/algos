"""
Ejercicio 2 del Tema 1: invariante, potencial y cota de información de la
búsqueda binaria.

Este módulo tiene:

1. `buscar`: la búsqueda binaria de la conferencia 5 (devuelve ("está", pos) o
   ("hueco", j)), instrumentada: con `vigilar=True` comprueba el INVARIANTE y el
   POTENCIAL en cada vuelta, y con `traza` registra cada comparación.
2. Dos variantes incorrectas que la teoría predice que están mal:
   - `buscar_lo_igual_m`: el cambio `lo = m + 1` -> `lo = m` (ejercicio 7 de la
     conferencia 3): el potencial deja de bajar.
   - `buscar_con_limite`: itera a lo sumo `limite` veces. Con `limite` menor que
     la cota de información, la cota demuestra que es incorrecta.
3. Ayudas para trabajar con el árbol de decisión del algoritmo.
"""

import bisect


# ---------------------------------------------------------------------------
# 1. La búsqueda binaria, con invariante y potencial vigilados
# ---------------------------------------------------------------------------
def buscar(A, x, vigilar=False, traza=None):
    """
    Precondición: A no decreciente.
    Postcondición: ("está", m) con A[m] == x, o ("hueco", j) con x no en A
    y j = número de elementos de A menores que x.
    Devuelve además el número de comparaciones (tres respuestas: <, =, >).

    INVARIANTE (se comprueba si vigilar=True):
        0 <= lo <= hi <= n   y   A[i] < x para todo i < lo   y   A[i] > x para todo i >= hi
    POTENCIAL: Φ = hi - lo, entero >= 0; en cada vuelta Φ' <= floor(Φ / 2).
    """
    n = len(A)
    lo, hi = 0, n
    comparaciones = 0

    def invariante():
        assert 0 <= lo <= hi <= n, f"fuera de rango: lo={lo}, hi={hi}, n={n}"
        assert all(A[i] < x for i in range(lo)), "hay un elemento >= x a la izquierda de lo"
        assert all(A[i] > x for i in range(hi, n)), "hay un elemento <= x a la derecha de hi"

    if vigilar:
        invariante()                                  # inicialización
    while lo < hi:
        phi = hi - lo
        m = (lo + hi) // 2
        assert lo <= m < hi                           # m siempre es un índice válido dentro de [lo, hi)
        comparaciones += 1
        if x == A[m]:
            r = "="
        elif x < A[m]:
            r = "<"
        else:
            r = ">"
        if traza is not None:
            traza.append((lo, hi, m, r))
        if r == "=":
            return ("está", m, comparaciones)
        if r == "<":
            hi = m
        else:
            lo = m + 1
        if vigilar:
            invariante()                              # mantenimiento
            assert 0 <= hi - lo <= phi // 2, "el potencial no bajó a la mitad"
            assert hi - lo < phi, "el potencial no bajó"
    return ("hueco", lo, comparaciones)


# ---------------------------------------------------------------------------
# 2. Variantes incorrectas
# ---------------------------------------------------------------------------
def buscar_lo_igual_m(A, x, tope=200):
    """
    El error del ejercicio 7 de la conferencia 3: lo = m en vez de lo = m + 1.
    Devuelve (resultado o None si no terminó en `tope` vueltas, lista de Φ).
    """
    lo, hi = 0, len(A)
    phis = []
    for _ in range(tope):
        if lo >= hi:
            return ("hueco", lo), phis
        phis.append(hi - lo)
        m = (lo + hi) // 2
        if x == A[m]:
            return ("está", m), phis
        if x < A[m]:
            hi = m
        else:
            lo = m            # <-- el error: el potencial no baja si hi - lo == 1
    return None, phis


def vueltas_necesarias(n):
    """floor(log2 n) + 1 para n >= 1, y 0 para n = 0. (Es la cota que demuestra el potencial.)"""
    return n.bit_length()


def buscar_con_limite(A, x, limite=None, traza=None):
    """
    Búsqueda binaria que itera a lo sumo `limite` veces (por omisión floor(log2 n),
    el error típico de olvidar el "+ 1"). Si se agota con lo < hi, afirma "no está".
    """
    n = len(A)
    if limite is None:
        limite = max(n.bit_length() - 1, 0)
    lo, hi = 0, n
    for _ in range(limite):
        if lo >= hi:
            break
        m = (lo + hi) // 2
        r = "=" if x == A[m] else ("<" if x < A[m] else ">")
        if traza is not None:
            traza.append((lo, hi, m, r))
        if r == "=":
            return ("está", m)
        if r == "<":
            hi = m
        else:
            lo = m + 1
    return ("hueco", lo)                              # afirma "no está" aunque pueda estar


# ---------------------------------------------------------------------------
# 3. Árbol de decisión: entradas canónicas
# ---------------------------------------------------------------------------
def arreglo_canonico(n):
    """[2, 4, ..., 2n]. Un algoritmo de comparaciones solo ve el orden relativo, así que
    para arreglos de valores distintos esta entrada ya agota todos los comportamientos."""
    return [2 * (i + 1) for i in range(n)]


def consultas(n):
    """Los 2n + 1 valores de x posibles: pares 2..2n (están), impares 1..2n+1 (los n + 1 huecos)."""
    return range(1, 2 * n + 2)


def es_hueco(x):
    return x % 2 == 1


def numero_de_hueco(x):
    """x impar = 2j + 1 cae en el hueco h_j (entre a_j y a_{j+1}); j = cuántos elementos son < x."""
    return (x - 1) // 2


def secuencia_de_respuestas(A, x, algoritmo=None):
    """La rama que sigue el algoritmo con la entrada x: la secuencia de respuestas ('<', '=', '>')."""
    traza = []
    if algoritmo is None:
        buscar(A, x, traza=traza)
    else:
        algoritmo(A, x, traza=traza)
    return tuple(r for (_, _, _, r) in traza)


def secuencias_de_huecos(n, algoritmo=None):
    """Para cada hueco h_j (0..n): su secuencia de respuestas."""
    A = arreglo_canonico(n)
    return {numero_de_hueco(x): secuencia_de_respuestas(A, x, algoritmo)
            for x in consultas(n) if es_hueco(x)}


def maximo_de_comparaciones(n):
    """Peor caso exacto (sobre los 2n + 1 valores de x)."""
    A = arreglo_canonico(n)
    return max(buscar(A, x)[2] for x in consultas(n))


def verificar_postcondicion(A, x, resultado):
    """La especificación: ("está", m) => A[m] == x; ("hueco", j) => x no está y j = #{A[i] < x}."""
    tipo, valor = resultado[0], resultado[1]
    if tipo == "está":
        return 0 <= valor < len(A) and A[valor] == x
    return x not in A and valor == bisect.bisect_left(A, x)


if __name__ == "__main__":
    A = arreglo_canonico(7)
    print("A =", A)
    for x in (8, 9, 1, 14, 15):
        traza = []
        r = buscar(A, x, vigilar=True, traza=traza)
        print(f"x = {x:>2}: {r[0]:>5} {r[1]}   comparaciones = {r[2]}   "
              f"intervalos: " + " -> ".join(f"[{lo},{hi})" for (lo, hi, _, _) in traza))
    print()
    print(f"{'n':>5} {'peor caso medido':>17} {'floor(log2 n) + 1':>18}")
    for n in (1, 2, 3, 7, 8, 100, 255, 256):
        print(f"{n:>5} {maximo_de_comparaciones(n):>17} {vueltas_necesarias(n):>18}")
