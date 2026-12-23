"""Casos de prueba del ejercicio 1.

Se corren con `python test_ejercicio_01.py` (sin dependencias) o con `pytest`.
Cada prueba dice qué afirmación de ejercicio-01.md respalda.  Las que comparan contra
un oráculo independiente (numpy, sympy) se saltan solas si la librería no está.
"""
from __future__ import annotations

import itertools
import random
import sys
from fractions import Fraction

import ejercicio_01 as E
from ejercicio_01 import A, AFIRMADO, B, P


def primos_hasta(n):
    return [q for q in range(2, n + 1) if all(q % s for s in range(2, int(q ** 0.5) + 1))]


# --------------------------------------------------------------------------- #
# 0. El producto verdadero
# --------------------------------------------------------------------------- #
def test_producto_a_mano():
    """§0: (1+2x+3x²)(4+5x) = 4 + 13x + 22x² + 15x³; la afirmación es falsa en Z."""
    assert E.multiplicar(A, B) == [4, 13, 22, 15]
    assert E.multiplicar(A, B) != AFIRMADO


def test_producto_contra_numpy():
    """El oráculo propio coincide con numpy.convolve en 300 pares al azar."""
    try:
        import numpy as np
    except ImportError:
        return
    rng = random.Random(1)
    for _ in range(300):
        a = [rng.randint(-9, 9) for _ in range(rng.randint(1, 8))]
        b = [rng.randint(-9, 9) for _ in range(rng.randint(1, 8))]
        assert E.multiplicar(a, b) == [int(x) for x in np.convolve(a, b)]


def test_diferencia_se_factoriza():
    """§3: D = afirmado - A·B = x² - 3x + 2 = (x-1)(x-2), ya en Z[x]; sympy lo confirma en Z_17."""
    D = E.restar(AFIRMADO, E.multiplicar(A, B))
    assert D == [2, -3, 1]
    assert E.multiplicar([-1, 1], [-2, 1]) == D
    try:
        import sympy as sp
    except ImportError:
        return
    x = sp.symbols("x")
    factores = sp.Poly(D[2] * x ** 2 + D[1] * x + D[0], x, modulus=P).factor_list()[1]
    assert sorted((int(f.eval(0)) % P, m) for f, m in factores) == [(15, 1), (16, 1)]   # x-2 ≡ x+15, x-1 ≡ x+16


# --------------------------------------------------------------------------- #
# (a) La traza
# --------------------------------------------------------------------------- #
def test_traza_a():
    """§2: A(4)=6, B(4)=7, A(4)B(4)=42≡8, C(4)=14 en Z_17; la ronda dice \"no\"."""
    assert E.evaluar(A, 4, P) == 6
    assert E.evaluar(B, 4, P) == 7
    assert (6 * 7) % P == 8
    assert E.evaluar(AFIRMADO, 4, P) == 14
    assert not E.ronda(A, B, AFIRMADO, 4, P)


def test_traza_a_con_enteros():
    """§2: la misma cuenta en Z y reduciendo al final: 57, 24, 1368 y 1374 (mod 17: 6, 7, 8, 14)."""
    assert (E.evaluar(A, 4, 10 ** 9), E.evaluar(B, 4, 10 ** 9)) == (57, 24)
    assert 57 * 24 == 1368 and 1368 % P == 8
    assert E.evaluar(AFIRMADO, 4, 10 ** 9) == 1374 and 1374 % P == 14
    assert 1374 - 1368 == 6 == E.evaluar([2, -3, 1], 4, 10 ** 9)           # D(4) = 6


def test_el_no_es_un_testigo_en_z():
    """§2: si C = AB en Z[x], entonces C ≡ AB en Z_p[x], para todo p. Un \"no\" refuta la afirmación en Z."""
    rng = random.Random(2)
    for _ in range(200):
        a = [rng.randint(-20, 20) for _ in range(rng.randint(1, 6))]
        b = [rng.randint(-20, 20) for _ in range(rng.randint(1, 6))]
        c = E.multiplicar(a, b)
        for p in (2, 3, 5, 17, 101):
            for r in range(p):
                assert E.ronda(a, b, c, r, p)


# --------------------------------------------------------------------------- #
# (b) Todos los r
# --------------------------------------------------------------------------- #
def test_b_pasan_exactamente_1_y_2():
    """§3: la ronda dice \"sí\" justo con r ∈ {1, 2}: fracción 2/17 ≤ 3/17."""
    pasan = E.puntos_que_pasan(A, B, AFIRMADO, P)
    assert pasan == [1, 2]
    assert Fraction(len(pasan), P) <= Fraction(3, P)


def test_b_las_dos_raices_lo_son_en_los_enteros():
    """§3: r=1 y r=2 son raíces de D en Z, no una casualidad de Z_17: pasan con cualquier primo."""
    for p in primos_hasta(200):
        pasan = E.puntos_que_pasan(A, B, AFIRMADO, p)
        assert {1 % p, 2 % p} <= set(pasan)
        if p > 2:
            assert len(pasan) == 2                                   # el cuadrático tiene a lo sumo 2


def test_b_suma_de_coeficientes():
    """§3: r=1 pasa porque la suma de coeficientes coincide: 6+10+23+15 = 54 = 6·9 = A(1)B(1)."""
    assert sum(AFIRMADO) == sum(E.multiplicar(A, B)) == sum(A) * sum(B) == 54


# --------------------------------------------------------------------------- #
# (c) El peor caso
# --------------------------------------------------------------------------- #
PEOR = [10, 2, 28, 14]       # A·B - (x-1)(x-2)(x-3)


def test_c_la_afirmacion_extrema():
    """§4.2: C' = 10 + 2x + 28x² + 14x³ tiene grado 3, es distinta de AB en Z_17 y pasa con r ∈ {1,2,3}."""
    assert E.grado(E.reducir(PEOR, P)) == 3
    assert E.reducir(PEOR, P) != E.multiplicar(A, B, P)
    assert E.reducir(PEOR, P) == [10, 2, 11, 14]
    assert E.puntos_que_pasan(A, B, PEOR, P) == [1, 2, 3]
    assert PEOR == E.restar(E.multiplicar(A, B), E.multiplicar([-1, 1], E.multiplicar([-2, 1], [-3, 1])))


def test_c_la_cota_en_las_83520_afirmaciones():
    """§4.3: de las 17⁴-1 afirmaciones de grado ≤ 3 distintas de AB, ninguna pasa con más de 3 puntos, alguna con 3,
    y el histograma enumerado es el que da la inclusión-exclusión."""
    enumerado = E.histograma_exhaustivo(A, B, P, 3)
    assert sum(enumerado.values()) == P ** 4 - 1 == 83520
    assert max(enumerado) == 3
    assert enumerado == E.histograma_teorico(P, 3) == {0: 28304, 1: 37808, 2: 6528, 3: 10880}


def test_c_media_es_un_diecisieteavo():
    """§4.3: en promedio una afirmación falsa pasa una ronda con probabilidad (17³-1)/(17⁴-1) ≈ 1/17."""
    h = E.histograma_teorico(P, 3)
    media = Fraction(sum(j * n for j, n in h.items()), sum(h.values()) * P)
    assert media == Fraction(P ** 3 - 1, P ** 4 - 1)
    assert abs(float(media) - 1 / P) < 1e-4


def test_c_la_cota_es_ajustada_para_todo_grado():
    """§4.2: para todo primo p y todo d < p existe una afirmación de grado ≤ d que pasa con exactamente d puntos."""
    for p in primos_hasta(40):
        for d in range(1, min(p, 8)):
            fantasma = [1]
            for a in range(d):
                fantasma = E.multiplicar(fantasma, [-a, 1])           # prod (x - a), a = 0..d-1
            afirmado = E.sumar(E.multiplicar(A, B, p), fantasma, p)
            assert len(E.puntos_que_pasan(A, B, afirmado, p)) == d


def test_c_ninguna_afirmacion_de_grado_d_pasa_con_mas_de_d_puntos():
    """§1: propiedad al azar, primos de 2 a 97, d de 1 a 6: |{r : ronda dice sí}| ≤ d si AB ≠ C en Z_p[x]."""
    rng = random.Random(3)
    for _ in range(3000):
        p = rng.choice(primos_hasta(97))
        a = [rng.randrange(p) for _ in range(rng.randint(1, 4))]
        b = [rng.randrange(p) for _ in range(rng.randint(1, 4))]
        d = len(a) + len(b) - 2
        ab = E.multiplicar(a, b, p)
        c = [rng.randrange(p) for _ in range(d + 1)]
        if E.reducir(c, p) == ab:
            continue
        assert len(E.puntos_que_pasan(a, b, c, p)) <= d


def test_c_producto_verdadero_siempre_dice_si():
    """§1: si C = AB en Z_p[x], las p rondas posibles dicen \"sí\"."""
    rng = random.Random(4)
    for _ in range(500):
        p = rng.choice(primos_hasta(97))
        a = [rng.randrange(p) for _ in range(rng.randint(1, 5))]
        b = [rng.randrange(p) for _ in range(rng.randint(1, 5))]
        assert E.puntos_que_pasan(a, b, E.multiplicar(a, b, p), p) == list(range(p))


# --------------------------------------------------------------------------- #
# (c) Lo que la comprobación no ve nunca
# --------------------------------------------------------------------------- #
def test_c_multiplos_de_17_son_invisibles():
    """§4.4: falsas en Z, pero con D ∈ 17·Z[x]: pasan con TODOS los r de Z_17."""
    ab = E.multiplicar(A, B)
    for delta in ([17], [0, -17], [0, 0, 34], [0, 0, 0, 17 * 5], [17, -34, 51, 68]):
        c = E.sumar(ab, delta)
        assert c != ab                                   # falsa sobre los enteros
        assert E.puntos_que_pasan(A, B, c, P) == list(range(P))


def test_c_x17_menos_x_tambien():
    """§4.4: D = x¹⁷ - x no es el polinomio cero en Z_17[x], pero vale 0 en los 17 puntos (Fermat)."""
    ab = E.multiplicar(A, B)
    fantasma = [0, -1] + [0] * 15 + [1]
    assert len(fantasma) == 18 and E.grado(fantasma) == 17
    assert E.puntos_que_pasan(A, B, E.sumar(ab, fantasma), P) == list(range(P))


def test_c_grado_16_pasa_con_16_de_17():
    """§4.4: si la afirmación puede tener grado 16 = p-1, la cota d/p es 16/17 y se alcanza."""
    ab = E.multiplicar(A, B)
    fantasma = [1]
    for a in range(16):
        fantasma = E.multiplicar(fantasma, [-a, 1], P)
    assert E.grado(fantasma) == 16
    assert len(E.puntos_que_pasan(A, B, E.sumar(ab, fantasma, P), P)) == 16


# --------------------------------------------------------------------------- #
# Las hipótesis de la demostración y qué entrada rompe cada una
# --------------------------------------------------------------------------- #
def test_h1_modulo_compuesto():
    """§6, H1: módulo 15 (no primo): D = x² - 1 tiene 4 raíces y pasa con 4/15 > d/p = 2/15."""
    p = 15
    raices = [r for r in range(p) if (r * r - 1) % p == 0]
    assert raices == [1, 4, 11, 14]
    c = E.sumar(E.multiplicar(A, B, p), [-1, 0, 1], p)
    grado_de_D = E.grado(E.restar(c, E.multiplicar(A, B, p), p))
    assert grado_de_D == 2
    assert len(E.puntos_que_pasan(A, B, c, p)) == 4 > grado_de_D      # más raíces que el grado: la cota se rompe


def test_h4_mismo_r_no_baja_el_error():
    """§5: con el mismo r en las k rondas el error exacto no depende de k (se calcula sumando sobre r)."""
    for afirmacion, raices in ((AFIRMADO, 2), (PEOR, 3)):
        pasan = set(E.puntos_que_pasan(A, B, afirmacion, P))
        for k in (1, 2, 5, 50, 10 ** 6):
            # r uniforme, las k rondas usan ese mismo r: pasan todas ⇔ r es raíz
            exacto = Fraction(sum(1 for r in range(P) if r in pasan), P)
            assert exacto == Fraction(raices, P)


def test_h4_rondas_independientes_exacto():
    """§5: con monedas nuevas la probabilidad exacta de pasar k rondas es (raíces/17)^k (se enumeran todos los r)."""
    for afirmacion, raices in ((AFIRMADO, 2), (PEOR, 3)):
        pasan = set(E.puntos_que_pasan(A, B, afirmacion, P))
        for k in (1, 2, 3):
            casos = sum(all(r in pasan for r in tupla) for tupla in itertools.product(range(P), repeat=k))
            assert Fraction(casos, P ** k) == Fraction(raices, P) ** k


def test_d_numero_de_rondas():
    """§5: 8 rondas con la cota 3/17 (7 no alcanzan), 7 con el error real 2/17 (6 no alcanzan)."""
    err = Fraction(1, 10 ** 6)
    assert Fraction(3, 17) ** 7 >= err > Fraction(3, 17) ** 8
    assert Fraction(2, 17) ** 6 >= err > Fraction(2, 17) ** 7
    assert E.rondas_necesarias(3, P, err) == E.rondas_por_logaritmo(3, P, err) == 8
    assert E.rondas_necesarias(2, P, err) == E.rondas_por_logaritmo(2, P, err) == 7


def test_d_simulacion_monte_carlo():
    """§5: 400 000 corridas de k rondas con monedas nuevas siguen a (3/17)^k; con el mismo r se quedan en 3/17."""
    rng = random.Random(15)
    N = 400_000
    for k in (1, 2, 3, 4):
        nuevas = sum(E.comprobar(A, B, PEOR, P, k, rng) for _ in range(N)) / N
        mismo = sum(E.comprobar_mismo_r(A, B, PEOR, P, k, rng) for _ in range(N)) / N
        esperado = (3 / 17) ** k
        sigma = (esperado * (1 - esperado) / N) ** 0.5
        assert abs(nuevas - esperado) < 5 * sigma, (k, nuevas, esperado)
        sigma1 = ((3 / 17) * (14 / 17) / N) ** 0.5
        assert abs(mismo - 3 / 17) < 5 * sigma1, (k, mismo)


def test_d_sin_reemplazo_cuatro_puntos_bastan():
    """§5.3: d+1 = 4 puntos distintos incluyen siempre un no-raíz (cada D no nulo de grado ≤3 tiene ≤ 3 raíces);
    para la afirmación extrema el error exacto con k puntos distintos es C(3,k)/C(17,k)."""
    from math import comb
    assert max(E.histograma_teorico(P, 3)) == 3
    for k, esperado in ((1, Fraction(3, 17)), (2, Fraction(3, 136)), (3, Fraction(1, 680)), (4, 0), (5, 0)):
        assert Fraction(comb(3, k), comb(17, k)) == esperado
    for subconjunto in itertools.combinations(range(P), 4):
        assert not all(E.ronda(A, B, PEOR, r, P) for r in subconjunto)


# --------------------------------------------------------------------------- #
# Ejecución sin pytest
# --------------------------------------------------------------------------- #
if __name__ == "__main__":
    pruebas = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]
    fallos = 0
    for nombre, f in pruebas:
        try:
            f()
            print(f"ok    {nombre}")
        except AssertionError as e:
            fallos += 1
            print(f"FALLA {nombre}: {e!r}")
    print(f"\n{len(pruebas) - fallos} de {len(pruebas)} pruebas pasan")
    sys.exit(1 if fallos else 0)
