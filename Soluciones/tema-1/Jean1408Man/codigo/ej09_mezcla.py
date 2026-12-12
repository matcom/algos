"""Ejercicio 9: una mezcla "optimizada" que deja de comparar cuando a la primera
lista le queda un solo elemento y lo pone al final.

* mezcla(A, B): la mezcla clásica, con su contador de comparaciones.
* mezcla_optimizada(A, B): la versión del enunciado.
* Comprueba que la optimizada hace a lo sumo 2n - 2 comparaciones (el peor caso se
  alcanza), que la cota mínima de la mezcla es 2n - 1, y construye con el adversario
  (la entrada intercalada) la entrada en la que falla.
* Comprueba la caracterización: falla si y solo si a_n < b_n (con valores distintos).

Uso:  python3 ej09_mezcla.py
"""
import itertools
import random


class Cuenta:
    def __init__(self):
        self.c = 0
        self.pares = []

    def menor(self, a, b):
        self.c += 1
        self.pares.append((a, b))
        return a < b


def mezcla(A, B, cuenta=None):
    cuenta = cuenta or Cuenta()
    i = j = 0
    salida = []
    while i < len(A) and j < len(B):
        if cuenta.menor(B[j], A[i]):
            salida.append(B[j]); j += 1
        else:
            salida.append(A[i]); i += 1
    return salida + A[i:] + B[j:]


def mezcla_optimizada(A, B, cuenta=None):
    """Deja de comparar cuando a A le queda un solo elemento, y lo pone al final."""
    cuenta = cuenta or Cuenta()
    i = j = 0
    salida = []
    while len(A) - i > 1 and j < len(B):
        if cuenta.menor(B[j], A[i]):
            salida.append(B[j]); j += 1
        else:
            salida.append(A[i]); i += 1
    if j == len(B):                      # B se acabó: el resto de A va tal cual
        return salida + A[i:]
    return salida + B[j:] + A[i:]        # A tiene un elemento: va al final, sin comparar


def todas_las_intercaladas(n):
    """Todas las entradas con valores 0..2n-1 repartidos en dos listas de largo n."""
    for pos_a in itertools.combinations(range(2 * n), n):
        A = list(pos_a)
        B = [v for v in range(2 * n) if v not in pos_a]
        yield A, B


def probar():
    for n in range(1, 10):
        peor_opt = peor_clasica = 0
        for A, B in todas_las_intercaladas(n):
            c1, c2 = Cuenta(), Cuenta()
            assert mezcla(A, B, c1) == list(range(2 * n))
            r = mezcla_optimizada(A, B, c2)
            peor_clasica = max(peor_clasica, c1.c)
            peor_opt = max(peor_opt, c2.c)
            assert sorted(r) == list(range(2 * n))
            # caracterización: falla si y solo si a_n < b_n
            assert (r != list(range(2 * n))) == (A[-1] < B[-1]), (A, B, r)
        assert peor_clasica == 2 * n - 1
        assert peor_opt == max(2 * n - 2, 0)


def adversario(n):
    """La entrada intercalada a_1 < b_1 < ... < a_n < b_n y la que intercambia a_n y b_n."""
    A = list(range(0, 2 * n, 2))
    B = list(range(1, 2 * n, 2))
    A2, B2 = A[:-1] + [B[-1]], B[:-1] + [A[-1]]
    return (A, B), (A2, B2)


def contar_fallos(casos=4000, nmax=30, rng=None):
    rng = rng or random.Random(9)
    fallos = 0
    for _ in range(casos):
        n = rng.randint(1, nmax)
        valores = rng.sample(range(10 ** 6), 2 * n)
        A, B = sorted(valores[:n]), sorted(valores[n:])
        fallos += mezcla_optimizada(A, B) != sorted(A + B)
    return 100 * fallos / casos


if __name__ == "__main__":
    probar()
    print("pruebas: todas pasan (todas las entradas con n <= 9)\n")

    print(f"{'n':>3} {'peor caso clásica':>18} {'peor caso optimizada':>21} {'cota mínima 2n - 1':>19}")
    for n in range(1, 10):
        pc = max(mezcla(A, B, c := Cuenta()) and c.c for A, B in todas_las_intercaladas(n))
        po = 0
        for A, B in todas_las_intercaladas(n):
            c = Cuenta()
            mezcla_optimizada(A, B, c)
            po = max(po, c.c)
        print(f"{n:>3} {pc:>18} {po:>21} {2 * n - 1:>19}")
    print()

    for n in (2, 4):
        (A, B), (A2, B2) = adversario(n)
        c = Cuenta()
        r = mezcla_optimizada(A, B, c)
        c2 = Cuenta()
        r2 = mezcla_optimizada(A2, B2, c2)
        print(f"n = {n}: A = {A}, B = {B}")
        print(f"   comparaciones (b, a) -> ¿b < a?: {[(x, y, x < y) for x, y in c.pares]}")
        print(f"   optimizada: {r}   correcta: {sorted(A + B)}")
        print(f"   intercambiando a_n y b_n: A = {A2}, B = {B2}")
        print(f"   mismas respuestas: {[x < y for x, y in c.pares] == [x < y for x, y in c2.pares]}"
              f"; optimizada: {r2}   correcta: {sorted(A2 + B2)}")
    print(f"\nentradas al azar (valores distintos, n <= 30): falla en el {contar_fallos():.1f}%")
