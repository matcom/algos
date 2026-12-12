"""Ejercicio 14: el mínimo de un arreglo ordenado y rotado (las cinco preguntas).

* minimo_rotado(A): búsqueda binaria comparando A[m] con A[hi]. ceil(log2 n)
  comparaciones en el peor caso.
* Cota de información: las n rotaciones tienen respuestas distintas, así que hacen falta
  ceil(log2 n) comparaciones. Se comprueba además, por fuerza bruta sobre árboles de
  decisión, que para n <= 8 ningún algoritmo de comparaciones lo hace con menos.
* con_error(A): compara con A[lo] en lugar de A[hi]; falla.
* Con repetidos: el adversario de "todos iguales menos uno" fuerza ceil((n-1)/2).

Uso:  python3 ej14_rotado.py
"""
import functools
import itertools
import math
import random


class Cuenta:
    def __init__(self):
        self.c = 0

    def mayor(self, a, b):
        self.c += 1
        return a > b


def minimo_rotado(A, cuenta=None, vigilar=None):
    """Índice del mínimo de A, una rotación de un arreglo estrictamente creciente."""
    cuenta = cuenta or Cuenta()
    lo, hi = 0, len(A) - 1
    while lo < hi:
        if vigilar:
            vigilar(lo, hi)
        m = (lo + hi) // 2
        if cuenta.mayor(A[m], A[hi]):
            lo = m + 1          # A[m] está en el tramo de los grandes: k > m
        else:
            hi = m              # A[m] está en el tramo que empieza en el mínimo: k <= m
    return lo


def con_error(A):
    lo, hi = 0, len(A) - 1
    while lo < hi:
        m = (lo + hi) // 2
        if A[m] >= A[lo]:
            lo = m + 1
        else:
            hi = m
    return lo


def rotacion(n, k, base=None):
    """El arreglo creciente base (por omisión 0..n-1) rotado para que el mínimo quede en k."""
    S = base if base is not None else list(range(n))
    return S[n - k:] + S[:n - k] if k else S[:]


def probar(rng):
    for n in range(1, 200):
        peor = 0
        for k in range(n):
            base = sorted(rng.sample(range(-10 ** 6, 10 ** 6), n))
            A = rotacion(n, k, base)
            assert A.index(min(A)) == k
            c = Cuenta()

            def vigilar(lo, hi):
                assert lo <= k <= hi

            assert minimo_rotado(A, c, vigilar) == k
            peor = max(peor, c.c)
        assert peor == math.ceil(math.log2(n)) if n > 1 else peor == 0


def optimo_arbol(n):
    """Profundidad mínima de un árbol de comparaciones que identifica la rotación, por
    fuerza bruta: el estado es el conjunto de rotaciones consistentes."""
    entradas = [rotacion(n, k) for k in range(n)]
    pares = list(itertools.combinations(range(n), 2))

    @functools.lru_cache(maxsize=None)
    def prof(estado):
        if len(estado) <= 1:
            return 0
        mejor = math.inf
        for i, j in pares:
            si = frozenset(k for k in estado if entradas[k][i] < entradas[k][j])
            no = estado - si
            if si and no:
                mejor = min(mejor, 1 + max(prof(si), prof(no)))
        return mejor

    return prof(frozenset(range(n)))


def adversario_repetidos(n, algoritmo):
    """Con repetidos: todos valen 1 menos uno que vale 0 (una rotación de [0, 1, ..., 1]).
    El adversario contesta 'iguales' mientras puede y pone el 0 donde no se miró.
    Devuelve (comparaciones, posiciones no miradas al terminar)."""
    tocadas = set()
    cuenta = [0]

    class Valor:
        def __init__(self, i):
            self.i = i

        def _cmp(self, otro):
            cuenta[0] += 1
            tocadas.update((self.i, otro.i))
            return 0                       # iguales: los dos valen 1

        def __gt__(self, o): return self._cmp(o) > 0
        def __lt__(self, o): return self._cmp(o) < 0
        def __ge__(self, o): return self._cmp(o) >= 0
        def __le__(self, o): return self._cmp(o) <= 0

    algoritmo([Valor(i) for i in range(n)])
    return cuenta[0], n - len(tocadas)


def minimo_con_repetidos(A):
    """Búsqueda binaria con el retroceso hi -= 1 cuando A[m] == A[hi]: correcta con repetidos."""
    lo, hi = 0, len(A) - 1
    while lo < hi:
        m = (lo + hi) // 2
        if A[m] > A[hi]:
            lo = m + 1
        elif A[m] < A[hi]:
            hi = m
        else:
            hi -= 1
    return lo


if __name__ == "__main__":
    rng = random.Random(14)
    probar(rng)
    print("pruebas: todas pasan (todas las rotaciones para n < 200, invariante vigilado)\n")

    A = [15, 18, 22, 3, 5, 9, 11, 13]
    print(f"A = {A}")
    lo, hi = 0, len(A) - 1
    while lo < hi:
        m = (lo + hi) // 2
        r = A[m] > A[hi]
        print(f"  lo = {lo}, hi = {hi}, m = {m}: A[{m}] = {A[m]} > A[{hi}] = {A[hi]}? {r}")
        lo, hi = (m + 1, hi) if r else (lo, m)
    print(f"  mínimo en k = {lo} (A[k] = {A[lo]})\n")

    print(f"{'n':>4} {'peor caso algoritmo':>20} {'cota ceil(log2 n)':>18} {'óptimo por fuerza bruta':>24}")
    for n in range(1, 11):
        peor = max((lambda c: (minimo_rotado(rotacion(n, k), c), c.c)[1])(Cuenta()) for k in range(n))
        opt = optimo_arbol(n) if n <= 8 else "-"
        print(f"{n:>4} {peor:>20} {math.ceil(math.log2(n)):>18} {opt:>24}")
    print()

    fallos = sum(con_error(rotacion(n, k)) != k for n in range(1, 60) for k in range(n))
    total = sum(range(1, 60))
    print(f"error plantado (comparar con A[lo]): falla en {fallos} de {total} rotaciones (n < 60)")
    for n in (3, 5):
        print(f"  n = {n}: rotaciones donde falla: {[k for k in range(n) if con_error(rotacion(n, k)) != k]}")
    print()

    print("Con repetidos, contra el adversario 'todos iguales menos uno':")
    print(f"{'n':>5} {'comparaciones':>14} {'no miradas':>11} {'ceil((n-1)/2)':>14}")
    for n in (8, 16, 64, 256):
        c, libres = adversario_repetidos(n, minimo_con_repetidos)
        print(f"{n:>5} {c:>14} {libres:>11} {math.ceil((n - 1) / 2):>14}")
