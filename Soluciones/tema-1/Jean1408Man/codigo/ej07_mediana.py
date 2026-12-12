"""Ejercicio 7: el n-ésimo menor de dos arreglos ordenados A y B de largo n.

Búsqueda binaria sobre i = cuántos elementos se toman de A (y n - i de B). El
predicado P(i) = "i == n o A[i] >= B[n-1-i]" es monótono; el menor i con P(i) da
el corte, y la respuesta es max(A[i-1], B[n-i-1]).

Comprueba con asserts:
* contra sorted(A + B)[n - 1], con y sin repetidos;
* el invariante lo <= i* <= hi;
* comparaciones: ceil(log2(n + 1)) en la búsqueda + a lo sumo 1 al final;
* la cota de información: cada una de las 2n posiciones es la respuesta para alguna
  entrada, así que hacen falta ceil(log2(2n)) comparaciones.
* un error plantado (hi = m - 1 en vez de hi = m) que falla.

Uso:  python3 ej07_mediana.py
"""
import math
import random


class Cuenta:
    def __init__(self):
        self.c = 0

    def menor_o_igual(self, a, b):
        self.c += 1
        return a <= b


def mediana(A, B, cuenta=None, vigilar=None, error=False):
    """El n-ésimo menor (desde 1) de A + B, con len(A) == len(B) == n >= 1."""
    cuenta = cuenta or Cuenta()
    n = len(A)
    # P(i): i == n  o  B[n-1-i] <= A[i]
    lo, hi = 0, n                     # P(hi) es cierto (hi = n); buscamos el menor i con P(i)
    while lo < hi:
        if vigilar:
            vigilar(lo, hi)
        m = (lo + hi) // 2            # m < n, así que A[m] y B[n-1-m] existen
        if cuenta.menor_o_igual(B[n - 1 - m], A[m]):
            hi = m - 1 if error else m
        else:
            lo = m + 1
    i = lo
    if i == 0:
        return B[n - 1]
    if i == n:
        return A[n - 1]
    return B[n - i - 1] if cuenta.menor_o_igual(A[i - 1], B[n - i - 1]) else A[i - 1]


def corte_correcto(A, B):
    """El menor i con P(i), calculado sin trucos."""
    n = len(A)
    for i in range(n + 1):
        if i == n or B[n - 1 - i] <= A[i]:
            return i


def generar(n, rng, rango):
    A = sorted(rng.randint(0, rango) for _ in range(n))
    B = sorted(rng.randint(0, rango) for _ in range(n))
    return A, B


def probar(rng):
    for n in range(1, 70):
        for rango in (1, 5, 3 * n, 10 ** 9):
            for _ in range(40):
                A, B = generar(n, rng, rango)
                c = Cuenta()
                objetivo = corte_correcto(A, B)

                def vigilar(lo, hi):
                    assert 0 <= lo <= objetivo <= hi <= n

                r = mediana(A, B, c, vigilar)
                assert r == sorted(A + B)[n - 1], (A, B, r)
                assert c.c <= math.ceil(math.log2(n + 1)) + 1


def entrada_con_respuesta(n, lista, k):
    """Entrada con valores distintos donde la respuesta es lista[k] (lista 'A' o 'B').

    Se reparten 0..2n-1: el n-ésimo menor es n - 1. Si la respuesta es A[k],
    A tiene k elementos menores que n - 1, luego n - 1, y B tiene los n - 1 - k
    menores restantes."""
    menores = list(range(n - 1))           # n - 1 valores menores que la respuesta
    mayores = list(range(n, 2 * n))        # n valores mayores
    propios = menores[:k] + [n - 1] + mayores[:n - 1 - k]
    otros = menores[k:] + mayores[n - 1 - k:]
    propios, otros = sorted(propios), sorted(otros)
    return (propios, otros) if lista == "A" else (otros, propios)


def probar_cota_informacion():
    for n in range(1, 60):
        posiciones = set()
        for lista in "AB":
            for k in range(n):
                A, B = entrada_con_respuesta(n, lista, k)
                assert len(A) == len(B) == n and sorted(A + B) == list(range(2 * n))
                r = mediana(A, B)
                assert r == n - 1
                posiciones.add((lista, A.index(r) if lista == "A" else B.index(r)))
        assert len(posiciones) == 2 * n
        if n <= 300:
            assert peor_caso_exacto(n) <= math.ceil(math.log2(n + 1)) + 1


def entrada_con_corte(n, t):
    """Entrada con valores distintos cuyo corte (menor i con P(i)) es t."""
    menores, mayores = list(range(n)), list(range(n, 2 * n))
    A = menores[:t] + mayores[:n - t]
    B = menores[t:] + mayores[n - t:]
    return sorted(A), sorted(B)


def peor_caso_exacto(n):
    """Las comparaciones dependen solo del corte t: se prueban los n + 1 cortes."""
    peor = 0
    for t in range(n + 1):
        A, B = entrada_con_corte(n, t)
        assert corte_correcto(A, B) == t
        c = Cuenta()
        mediana(A, B, c)
        peor = max(peor, c.c)
    return peor


def peor_caso_muestra(n, muestras=200):
    """Para n grande: los cortes extremos y una muestra de cortes al azar."""
    rng = random.Random(n)
    cortes = {0, n, 1, n - 1, n // 2} | {rng.randint(0, n) for _ in range(muestras)}
    peor = 0
    for t in cortes:
        A, B = entrada_con_corte(n, t)
        c = Cuenta()
        mediana(A, B, c)
        peor = max(peor, c.c)
    return peor


def tasa_error(rng, casos=3000):
    fallos = 0
    for _ in range(casos):
        n = rng.randint(1, 30)
        A, B = generar(n, rng, 10 ** 9)
        fallos += mediana(A, B, error=True) != sorted(A + B)[n - 1]
    return 100 * fallos / casos


if __name__ == "__main__":
    rng = random.Random(7)
    probar(rng)
    probar_cota_informacion()
    print("pruebas: todas pasan (n < 70, con repetidos, invariante vigilado; "
          "2n respuestas posibles para n < 60)\n")

    A, B = [1, 4, 7, 10, 13, 16], [2, 3, 5, 6, 20, 25]
    n = len(A)
    print(f"A = {A}\nB = {B}")
    traza = []
    mediana(A, B, vigilar=lambda lo, hi: traza.append((lo, hi)))
    for lo, hi in traza:
        m = (lo + hi) // 2
        print(f"  lo = {lo}, hi = {hi}, m = {m}: B[{n - 1 - m}] = {B[n - 1 - m]} <= "
              f"A[{m}] = {A[m]}? {B[n - 1 - m] <= A[m]}")
    i = corte_correcto(A, B)
    print(f"  corte i = {i}: se toman {A[:i]} de A y {B[:n - i]} de B; "
          f"mediana = {mediana(A, B)} = sorted(A + B)[{n - 1}] = {sorted(A + B)[n - 1]}\n")

    print(f"{'n':>8} {'peor caso exacto':>17} {'ceil(log2(n+1)) + 1':>20} "
          f"{'cota ceil(log2 2n)':>19}")
    for n in (1, 2, 3, 4, 7, 8, 100, 1000, 10 ** 6):
        print(f"{n:>8} {peor_caso_exacto(n) if n < 10 ** 6 else peor_caso_muestra(n):>17} "
              f"{math.ceil(math.log2(n + 1)) + 1:>20} {math.ceil(math.log2(2 * n)):>19}")
    print(f"\nerror plantado (hi = m - 1): falla en el {tasa_error(rng):.1f}% de 3000 entradas")
    A, B = [0, 2], [1, 3]
    print(f"contraejemplo mínimo: A = {A}, B = {B}: correcta {mediana(A, B)}, "
          f"con error {mediana(A, B, error=True)}")
