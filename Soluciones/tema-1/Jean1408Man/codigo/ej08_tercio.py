"""Ejercicio 8: los elementos que aparecen más de n/3 veces (Boyer-Moore con dos candidatos).

* dos_candidatos(A): una pasada con dos candidatos y dos contadores.
* tercio(A): la pasada más una verificación que cuenta los candidatos.
* tercio_atajo(A): devuelve los candidatos con contador positivo sin verificar (mal).

Comprueba con asserts el invariante reforzado en cada paso: el prefijo procesado se
parte en k1 copias de c1, k2 copias de c2 y grupos de tres valores distintos, con
c1 != c2. Mide qué generadores de pruebas atrapan el atajo.

Uso:  python3 ej08_tercio.py
"""
import random
from collections import Counter


def dos_candidatos(A, vigilar=None):
    c1 = c2 = None
    k1 = k2 = 0
    grupos = []                       # solo para vigilar el invariante
    for t, x in enumerate(A):
        if k1 > 0 and x == c1:
            k1 += 1
        elif k2 > 0 and x == c2:
            k2 += 1
        elif k1 == 0:
            c1, k1 = x, 1
        elif k2 == 0:
            c2, k2 = x, 1
        else:                         # x, c1 y c2 son distintos: se descarta un trío
            k1 -= 1
            k2 -= 1
            if vigilar:
                grupos.append((x, c1, c2))
        if vigilar:
            vigilar(A[:t + 1], c1, k1, c2, k2, grupos)
    return (c1, k1), (c2, k2)


def tercio(A):
    """Los valores que aparecen más de len(A)/3 veces (como conjunto)."""
    (c1, k1), (c2, k2) = dos_candidatos(A)
    n = len(A)
    cuenta = Counter(x for x in A if x in (c1, c2))     # segunda pasada, solo 2 contadores
    return {c for c in (c1, c2) if c is not None and 3 * cuenta[c] > n}


def tercio_atajo(A):
    (c1, k1), (c2, k2) = dos_candidatos(A)
    return {c for c, k in ((c1, k1), (c2, k2)) if k > 0}


def oraculo(A):
    return {x for x, k in Counter(A).items() if 3 * k > len(A)}


def vigilar_invariante(prefijo, c1, k1, c2, k2, grupos):
    """Invariante reforzado: prefijo = k1 * [c1] + k2 * [c2] + tríos de distintos."""
    assert k1 >= 0 and k2 >= 0
    if k1 > 0 and k2 > 0:
        assert c1 != c2
    for g in grupos:
        assert len(set(g)) == 3
    resto = Counter(prefijo)
    resto.subtract({c1: k1} if k1 else {})
    if k2:
        resto.subtract({c2: k2})
    for g in grupos:
        resto.subtract(g)
    assert all(v == 0 for v in resto.values()), resto
    # Consecuencia: todo valor fuera de los candidatos con contador positivo
    # aparece a lo sumo len(grupos) <= t/3 veces.
    vivos = {c for c, k in ((c1, k1), (c2, k2)) if k > 0}
    for y, k in Counter(prefijo).items():
        if y not in vivos:
            assert k <= len(grupos) and 3 * len(grupos) <= len(prefijo)


def plantar(n, ganadores, alfabeto):
    """n elementos: cada ganador aparece floor(n/3) + 1 veces; el resto, al azar."""
    A = []
    for g in ganadores:
        A += [g] * (n // 3 + 1)
    A += [random.choice(alfabeto) for _ in range(n - len(A))]
    random.shuffle(A)
    return A


GENERADORES = {
    "dos ganadores plantados": lambda n: plantar(n, random.sample("ABCDE", 2), "ABCDEFGHIJ"),
    "un ganador plantado": lambda n: plantar(n, random.sample("ABCDE", 1), "ABCDEFGHIJ"),
    "binario": lambda n: [random.choice("AB") for _ in range(n)],
    "3 símbolos": lambda n: [random.choice("ABC") for _ in range(n)],
    "5 símbolos": lambda n: [random.choice("ABCDE") for _ in range(n)],
}


def tasas(casos=4000, nmin=1, nmax=15):
    random.seed(8)
    filas = []
    for nombre, gen in GENERADORES.items():
        if nombre == "dos ganadores plantados":
            ns = [random.randint(max(nmin, 4), nmax) for _ in range(casos)]   # hace falta n >= 4
        else:
            ns = [random.randint(nmin, nmax) for _ in range(casos)]
        arreglos = [gen(n) for n in ns]
        f_atajo = sum(tercio_atajo(A) != oraculo(A) for A in arreglos) / casos
        f_bien = sum(tercio(A) != oraculo(A) for A in arreglos) / casos
        filas.append((nombre, 100 * f_atajo, 100 * f_bien))
    return filas


def minimo_contraejemplo(alfabeto="ABC", nmax=6):
    from itertools import product
    for n in range(1, nmax + 1):
        for A in product(alfabeto, repeat=n):
            if tercio_atajo(A) != oraculo(A):
                return "".join(A)


def probar():
    random.seed(80)
    for _ in range(3000):
        n = random.randint(0, 40)
        alfabeto = random.choice(["AB", "ABC", "ABCD", "ABCDEFGHIJ"])
        A = [random.choice(alfabeto) for _ in range(n)]
        dos_candidatos(A, vigilar_invariante)
        assert tercio(A) == oraculo(A)
    for nombre, gen in GENERADORES.items():
        for _ in range(1000):
            A = gen(random.randint(4, 40))
            dos_candidatos(A, vigilar_invariante)
            assert tercio(A) == oraculo(A)
            if nombre == "dos ganadores plantados":
                assert tercio_atajo(A) == oraculo(A)        # la proposición del atajo


if __name__ == "__main__":
    probar()
    print("pruebas: todas pasan (invariante reforzado vigilado en cada paso)\n")
    print(f"{'generador':>24} {'atajo':>8} {'con verificación':>17}")
    for nombre, a, b in tasas():
        print(f"{nombre:>24} {a:>7.1f}% {b:>16.1f}%")
    print(f"\ncontraejemplo mínimo del atajo: {minimo_contraejemplo()}")
    for A in ("AAB", "ABC", "AABC", "ABAB", "AABBC", "AABBCC"):
        (c1, k1), (c2, k2) = dos_candidatos(A)
        print(f"  {A:>7}: candidatos ({c1}, {k1}), ({c2}, {k2}); atajo {sorted(tercio_atajo(A))}, "
              f"correcto {sorted(oraculo(A))}")
