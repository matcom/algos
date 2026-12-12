"""Ejercicio 2: invariante, potencial y cota de información de la búsqueda binaria.

* `busqueda_binaria`: la versión que se analiza, con comparaciones de tres vías.
* `busqueda_vigilada`: la misma, comprobando en cada vuelta el invariante y que el
  potencial baja como dice la demostración.
* Pruebas exhaustivas: todo elemento y todo hueco para n = 0..300, peor caso
  exacto = ceil(log2(n + 1)), duplicados, y dos versiones con errores plantados.
* Cota mínima: programación dinámica sobre el número de candidatos, y un
  adversario que obliga a cualquier algoritmo a hacer ceil(log2(n + 1)).

Uso:  python3 ej02_busqueda_binaria.py
"""
import math
import random


class Comparador:
    """comparar(x, y) devuelve -1, 0 o 1 y cuenta las comparaciones."""

    def __init__(self):
        self.cuenta = 0

    def __call__(self, x, y):
        self.cuenta += 1
        return (x > y) - (x < y)


def busqueda_binaria(A, x, comparar):
    """Devuelve ("está", i) con A[i] == x, o ("hueco", g): x no está y va entre
    A[g-1] y A[g]."""
    lo, hi = 0, len(A)
    while lo < hi:
        m = (lo + hi) // 2
        r = comparar(x, A[m])
        if r == 0:
            return ("está", m)
        if r < 0:
            hi = m
        else:
            lo = m + 1
    return ("hueco", lo)


def busqueda_vigilada(A, x):
    """La misma búsqueda, comprobando el invariante y el potencial en cada vuelta."""
    n, lo, hi, vueltas = len(A), 0, len(A), 0
    while True:
        # Invariante: todo A[0:lo] < x y todo A[hi:n] > x.
        assert all(a < x for a in A[:lo]) and all(a > x for a in A[hi:])
        if lo >= hi:
            break
        phi = hi - lo
        m = (lo + hi) // 2
        vueltas += 1
        if x == A[m]:
            return ("está", m), vueltas
        if x < A[m]:
            hi = m
        else:
            lo = m + 1
        assert hi - lo <= phi // 2              # el potencial al menos se divide entre 2
    return ("hueco", lo), vueltas


def con_error_lo(A, x, comparar, limite=200):
    """Error plantado: lo = m en vez de m + 1 (rompe el potencial)."""
    lo, hi, vueltas = 0, len(A), 0
    while lo < hi:
        vueltas += 1
        if vueltas > limite:
            return ("no termina", None)
        m = (lo + hi) // 2
        r = comparar(x, A[m])
        if r == 0:
            return ("está", m)
        if r < 0:
            hi = m
        else:
            lo = m
    return ("hueco", lo)


def con_error_hi(A, x, comparar):
    """Error plantado: hi = m - 1 con el intervalo semiabierto (rompe el invariante)."""
    lo, hi = 0, len(A)
    while lo < hi:
        m = (lo + hi) // 2
        r = comparar(x, A[m])
        if r == 0:
            return ("está", m)
        if r < 0:
            hi = m - 1
        else:
            lo = m + 1
    return ("hueco", lo)


def busqueda_ternaria(A, x, comparar):
    """Parte en tres con dos comparaciones por vuelta (para comparar costos)."""
    lo, hi = 0, len(A)
    while lo < hi:
        t = (hi - lo) // 3
        m1, m2 = lo + t, hi - 1 - t
        r = comparar(x, A[m1])
        if r == 0:
            return ("está", m1)
        if r < 0:
            hi = m1
            continue
        if m2 == m1:                            # un solo candidato: no repetir
            lo = m1 + 1
            continue
        r = comparar(x, A[m2])
        if r == 0:
            return ("está", m2)
        if r > 0:
            lo = m2 + 1
        else:
            lo, hi = m1 + 1, m2
    return ("hueco", lo)


def peor_caso(busqueda, n):
    """Peor número de comparaciones sobre todo elemento y todo hueco."""
    A = list(range(2, 2 * n + 1, 2))           # 2, 4, ..., 2n: el hueco g contiene 2g + 1
    peor = 0
    for x in range(1, 2 * n + 2):
        c = Comparador()
        busqueda(A, x, c)
        peor = max(peor, c.cuenta)
    return peor


def optimo_dp(N):
    """C[s] = mínimo peor caso para s candidatos contiguos, si cada pregunta
    compara x con uno de ellos: C[0] = 0, C[s] = 1 + min_k max(C[k], C[s-1-k])."""
    C = [0] * (N + 1)
    for s in range(1, N + 1):
        C[s] = 1 + min(max(C[k], C[s - 1 - k]) for k in range(s))
    return C


class AdversarioHuecos:
    """Contesta "<" o ">" (nunca "=") manteniendo el rango de huecos posibles
    [g_lo, g_hi] y quedándose con la mitad más grande. Vale contra cualquier
    algoritmo que compare x con elementos del arreglo."""

    def __init__(self, n):
        self.g_lo, self.g_hi, self.cuenta = 0, n, 0

    def comparar_con(self, i):
        """x contra A[i] (índice 0..n-1): x < A[i] si su hueco es <= i."""
        self.cuenta += 1
        izq = max(0, min(self.g_hi, i) - self.g_lo + 1)      # huecos g <= i
        der = (self.g_hi - self.g_lo + 1) - izq               # huecos g > i
        if izq >= der:
            self.g_hi = min(self.g_hi, i)
            return -1
        self.g_lo = max(self.g_lo, i + 1)
        return 1

    def resuelto(self):
        return self.g_lo == self.g_hi


def contra_adversario(busqueda, n):
    """Corre `busqueda` sobre índices: el adversario decide las respuestas."""
    adv = AdversarioHuecos(n)
    A = list(range(n))                          # A[i] = i: el valor es el índice

    class X:                                    # x "desconocido": pregunta al adversario
        pass

    def comparar(x, a):
        return adv.comparar_con(a)

    resultado = busqueda(A, X(), comparar)
    assert resultado == ("hueco", adv.g_lo) and adv.resuelto()
    return adv.cuenta


def cota(n):
    return math.ceil(math.log2(n + 1))


# ----------------------------------------------------------------------------
# Pruebas
# ----------------------------------------------------------------------------

def probar_correctitud():
    for n in range(0, 301):
        A = list(range(2, 2 * n + 1, 2))
        for x in range(0, 2 * n + 3):
            c = Comparador()
            r = busqueda_binaria(A, x, c)
            if x % 2 == 0 and 2 <= x <= 2 * n:
                assert r == ("está", x // 2 - 1)
            else:
                g = sum(a < x for a in A)
                assert r == ("hueco", g)
            assert busqueda_vigilada(A, x)[0] == r
            assert c.cuenta <= cota(n)


def probar_duplicados():
    random.seed(2)
    for _ in range(3000):
        n = random.randint(0, 30)
        A = sorted(random.randint(0, 10) for _ in range(n))
        x = random.randint(-1, 11)
        tipo, i = busqueda_binaria(A, x, Comparador())
        if x in A:
            assert tipo == "está" and A[i] == x
        else:
            assert tipo == "hueco" and A[:i] == [a for a in A if a < x]


def probar_peor_caso_exacto():
    for n in range(0, 513):
        assert peor_caso(busqueda_binaria, n) == cota(n)


def probar_optimo():
    C = optimo_dp(2000)
    for n in range(0, 2001):
        assert C[n] == cota(n)


def probar_adversario():
    for n in range(0, 600):
        assert contra_adversario(busqueda_binaria, n) >= cota(n)
        assert contra_adversario(busqueda_ternaria, n) >= cota(n)


def buscar_fallos(variante, n_max=40):
    """Primer contraejemplo (n, x) de una variante con error, o None."""
    for n in range(0, n_max):
        A = list(range(2, 2 * n + 1, 2))
        for x in range(0, 2 * n + 3):
            esperado = busqueda_binaria(A, x, Comparador())
            obtenido = variante(A, x, Comparador())
            if obtenido != esperado:
                return n, x, esperado, obtenido
    return None


if __name__ == "__main__":
    probar_correctitud()
    probar_duplicados()
    probar_peor_caso_exacto()
    probar_optimo()
    probar_adversario()
    print("pruebas: todas pasan\n")

    A = [2, 5, 8, 12, 16, 23, 38, 56, 72, 91]
    for x in [56, 20]:
        print(f"Traza: buscar x = {x} en A = {A}")
        print(f"{'vuelta':>6} {'lo':>3} {'hi':>3} {'Φ = hi-lo':>10} {'m':>3} {'A[m]':>5}  respuesta")
        lo, hi, vuelta = 0, len(A), 0
        while lo < hi:
            vuelta += 1
            m = (lo + hi) // 2
            r = "=" if x == A[m] else ("<" if x < A[m] else ">")
            print(f"{vuelta:>6} {lo:>3} {hi:>3} {hi - lo:>10} {m:>3} {A[m]:>5}  x {r} A[m]")
            if r == "=":
                break
            lo, hi = (lo, m) if r == "<" else (m + 1, hi)
        print(f"   resultado: {busqueda_binaria(A, x, Comparador())}\n")

    print(f"{'n':>6} {'binaria, peor':>14} {'ternaria, peor':>15} {'ceil(log2(n+1))':>16}"
          f" {'adversario vs binaria':>22}")
    for n in [1, 2, 3, 7, 8, 100, 1000, 1023, 1024]:
        print(f"{n:>6} {peor_caso(busqueda_binaria, n):>14} "
              f"{peor_caso(busqueda_ternaria, n):>15} {cota(n):>16} "
              f"{contra_adversario(busqueda_binaria, n):>22}")
    print()

    for nombre, variante in [("lo = m", con_error_lo), ("hi = m - 1", con_error_hi)]:
        n, x, esperado, obtenido = buscar_fallos(variante)
        A = list(range(2, 2 * n + 1, 2))
        print(f"error plantado {nombre!r}: primer fallo con n = {n}, A = {A}, x = {x}")
        print(f"   correcto {esperado}, la variante da {obtenido}")
