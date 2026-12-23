"""Casos de prueba del ejercicio 9.

Se corren con `python test_ejercicio_09.py` (sin más dependencia que numpy) o con `pytest`.
Cada prueba dice qué afirmación de ejercicio-09.md respalda.
"""
from __future__ import annotations

import itertools
import math
import random
import sys
from fractions import Fraction
from functools import lru_cache

import numpy as np

import ejercicio_09 as E

FABRICAS = (E.al_azar, lambda r: E.adversario_minimo, lambda r: E.adversario_maximo, lambda r: E.adversario_primero)


def lista_al_azar(rng, n_max=120):
    n = rng.randint(1, n_max)
    return [rng.randrange(rng.choice([2, 5, 30, 10 ** 6])) for _ in range(n)]


# --------------------------------------------------------------------------- #
# A. Las versiones con numpy son EXACTAMENTE las del libro
# --------------------------------------------------------------------------- #
def test_quickselect_igual_al_libro():
    """§1: mismas elecciones de pivote => misma respuesta y mismo número de comparaciones (con repetidos)."""
    rng = random.Random(1)
    for _ in range(1500):
        A = lista_al_azar(rng)
        k = rng.randrange(len(A))
        sem = rng.randrange(10 ** 9)
        for fab in FABRICAS:
            c = [0]
            v1 = E.quickselect_libro(A, k, c, fab(random.Random(sem)))
            v2, c2 = E.quickselect(np.array(A), k, fab(random.Random(sem)))
            assert (v1, c[0]) == (v2, c2) and v1 == sorted(A)[k]


def test_mediana_de_medianas_igual_al_libro():
    """§1: la versión vectorizada cuenta lo mismo que el código del capítulo 6, §9, comparación por comparación."""
    rng = random.Random(2)
    for _ in range(1500):
        A = lista_al_azar(rng, 400)
        k = rng.randrange(len(A))
        c = [0]
        v1 = E.seleccionar_libro(A, k, c)
        v2, c2 = E.seleccionar_mm(np.array(A), k)
        assert (v1, c[0]) == (v2, c2) and v1 == sorted(A)[k]


def test_hibrido_igual_al_libro():
    """§1: el híbrido vectorizado coincide con el escrito sobre listas, en las dos fases, con presupuestos 0, 1, 2, 4 y 1000."""
    rng = random.Random(3)
    for _ in range(800):
        A = lista_al_azar(rng, 150)
        k = rng.randrange(len(A))
        sem = rng.randrange(10 ** 9)
        for factor in (0, 1, 2, 4, 1000):
            for fab in FABRICAS:
                h1 = E.hibrido_libro(A, k, fab(random.Random(sem)), factor)
                h2 = E.hibrido(np.array(A), k, fab(random.Random(sem)), factor)
                assert h1 == h2 and h1[0] == sorted(A)[k]


def test_respuestas_contra_sorted():
    """§2: las siete variantes responden igual que sorted(A)[k], con muchos repetidos."""
    rng = random.Random(4)
    for _ in range(2000):
        A = lista_al_azar(rng, 200)
        k = rng.randrange(len(A))
        a, sem = np.array(A), rng.randrange(10 ** 9)
        esperado = sorted(A)[k]
        assert E.quickselect(a, k, E.al_azar(random.Random(sem)))[0] == esperado
        assert E.quickselect_dos(a, k, E.al_azar(random.Random(sem)))[0] == esperado
        assert E.seleccionar_mm(a, k)[0] == esperado
        assert E.hibrido(a, k, E.adversario_minimo)[0] == esperado
        assert E.hibrido_dos(a, k, E.adversario_minimo)[0] == esperado
        assert E.hibrido(a, k, E.al_azar(random.Random(sem)), 1)[0] == esperado
        assert E.quickselect_dos_libro(list(A), k, [0], E.al_azar(random.Random(sem))) == esperado


# --------------------------------------------------------------------------- #
# B. El híbrido: casos extremos del presupuesto
# --------------------------------------------------------------------------- #
def test_presupuesto_cero_es_la_mediana_de_medianas():
    """§3: con presupuesto 0 cambia de inmediato: 0 comparaciones de quickselect y exactamente las de la mediana de medianas."""
    rng = random.Random(5)
    for _ in range(300):
        A = np.array(lista_al_azar(rng, 300))
        k = rng.randrange(len(A))
        v, a, b = E.hibrido(A, k, E.al_azar(random.Random(1)), factor=0)
        assert a == 0 and (v, b) == E.seleccionar_mm(A, k)


def test_presupuesto_enorme_es_quickselect():
    """§3: con presupuesto enorme nunca cambia y, con las mismas monedas, cuesta lo mismo que quickselect."""
    rng = random.Random(6)
    for _ in range(300):
        A = np.array(lista_al_azar(rng, 300))
        k = rng.randrange(len(A))
        sem = rng.randrange(10 ** 9)
        v, a, b = E.hibrido(A, k, E.al_azar(random.Random(sem)), factor=10 ** 9)
        assert b == 0 and (v, a) == E.quickselect(A, k, E.al_azar(random.Random(sem)))


def test_sin_cambiar_el_hibrido_cuesta_lo_mismo_que_quickselect():
    """§3: con las mismas monedas, si el híbrido no cambia sus comparaciones son las de quickselect; si cambia, gastó al menos 4n antes."""
    A = E.entrada("azar", 5000)
    k = E.mediana_idx(5000)
    cambios = 0
    for i in range(300):
        v, c = E.quickselect(A, k, E.al_azar(random.Random(i)))
        v2, a, b = E.hibrido(A, k, E.al_azar(random.Random(i)))
        assert v == v2
        if b == 0:
            assert a == c
        else:
            cambios += 1
            assert a >= 4 * 5000 and a <= c
    assert 0 < cambios < 300                          # para la mediana cambia a veces, no siempre


# --------------------------------------------------------------------------- #
# C. Peor caso del híbrido (demostración de (b))
# --------------------------------------------------------------------------- #
@lru_cache(None)
def _U():
    return E.cota_peor_mm(300_000)


def test_la_cubeta_real_cabe_en_la_cota_lado():
    """§3.1: el pivote de la mediana de medianas deja a lo sumo _lado(m) elementos de cada lado (capítulo 6, §9)."""
    rng = random.Random(7)
    for _ in range(1500):
        m = rng.randint(6, 2500)
        A = [rng.randrange(rng.choice([3, 40, 10 ** 6])) for _ in range(m)]
        x = E.pivote_libro(A, [0])
        assert max(sum(a < x for a in A), sum(a > x for a in A)) <= E._lado(m)


def test_el_costo_real_de_la_mediana_de_medianas_cabe_en_U():
    """§3.1: el costo de `seleccionar` sobre cualquier arreglo de m elementos es a lo sumo U(m), con la cubeta mala incluida."""
    U = _U()
    rng = random.Random(8)
    for _ in range(600):
        m = rng.randint(1, 4000)
        base = rng.sample(range(10 * m), m)
        for A in (base, sorted(base), sorted(base, reverse=True), [3] * m, [rng.randrange(3) for _ in range(m)]):
            v, c = E.seleccionar_mm(np.array(A), rng.randrange(m))
            assert c <= U[m], (m, c, U[m])
    for m in range(1, 6):                               # en m <= 5, el peor orden alcanza m(m-1)/2
        assert E.seleccionar_mm(np.arange(m, 0, -1), m - 1)[1] <= U[m] == m * (m - 1) // 2


def test_U_es_a_lo_sumo_80m_y_la_sustitucion_cierra():
    """§3.1: U(m) <= 80 m para m <= 300 000; para m < 140 se mide, y para m >= 140 el paso de sustitución
    4m + 80(m/5 + 1) + 80(7m/10 + 6) <= 80m se cumple (los tamaños de las dos llamadas bajan de m)."""
    U = _U()
    assert max(U[m] / m for m in range(1, 140)) < 80
    assert all(U[m] <= 80 * m for m in range(1, 300_001))
    for m in range(140, 300_001):
        medianas = -(-m // 5)
        lado = E._lado(m)
        assert medianas < m and lado < m
        assert lado <= 7 * m / 10 + 6 and medianas <= m / 5 + 1
    # el paso, como desigualdad entre polinomios: es lineal en m, y vale en m = 140 y crece a favor
    assert all(4 * m + 80 * (m / 5 + 1) + 80 * (7 * m / 10 + 6) <= 80 * m for m in (140, 141, 1000, 10 ** 9))


def entradas_variadas(n, rng):
    base = rng.sample(range(10 * n), n)
    mitad = list(range(n // 2)) + list(range(n - n // 2, 0, -1))
    return {"azar": base, "ordenada": sorted(base), "decreciente": sorted(base, reverse=True),
            "iguales": [5] * n, "tres valores": [rng.randrange(3) for _ in range(n)], "organo": mitad}


def test_peor_caso_del_hibrido():
    """§3.1: con CUALQUIER pivote (cuatro adversarios), cualquier entrada y cualquier k: quickselect gasta < 5n,
    la segunda fase gasta a lo sumo U(n), y el total no pasa de 5n + U(n) <= 85n."""
    U = _U()
    rng = random.Random(9)
    for n in (1, 2, 3, 7, 50, 500, 5000):
        for nombre, A in entradas_variadas(n, rng).items():
            for k in sorted({0, n // 3, n // 2, n - 1}):
                for fab in (lambda: E.adversario_minimo, lambda: E.adversario_maximo, E.adversario_alterno,
                            lambda: E.adversario_primero):
                    v, a, b = E.hibrido(np.array(A), k, fab())
                    assert v == sorted(A)[k], (n, nombre, k)
                    assert a < 5 * n and (b == 0 or a >= 4 * n)
                    assert b <= U[n] and a + b <= 5 * n + U[n] <= 85 * n


def test_quickselect_puro_es_cuadratico_con_adversario():
    """§0: el pivote \"siempre el mínimo\" cuesta exactamente (k+1)(n-1) - k(k+1)/2 sobre claves distintas."""
    for n in (10, 100, 1000):
        k = E.mediana_idx(n)
        v, c = E.quickselect(E.entrada("azar", n), k, E.adversario_minimo)
        assert c == (k + 1) * (n - 1) - k * (k + 1) // 2
    # y el pivote del capítulo 8, §2 (el primero) sobre la entrada ya ordenada hace lo mismo
    v, c = E.quickselect(np.arange(1000), 499, E.adversario_primero)
    assert c == 500 * 999 - 499 * 500 // 2


# --------------------------------------------------------------------------- #
# D. Costo esperado: fórmula exacta, enumeración y simulación
# --------------------------------------------------------------------------- #
def test_esperado_cerrado_contra_recurrencia_exacta():
    """§(a): la fórmula de Knuth coincide con la recurrencia exacta (Fraction) para n <= 60 y todo k."""
    Ex = E.esperado_recurrencia(60)
    for n in range(1, 61):
        for k in range(n):
            assert abs(E.esperado_cerrado(n, k) - float(Ex[n][k])) <= 1e-9 * max(1.0, float(Ex[n][k]))


def esperado_enumerado(A, k):
    """Promedio EXACTO sobre todos los pivotes posibles, ejecutando la partición del libro con tres partes."""
    @lru_cache(None)
    def e3(A, k):
        m = len(A)
        if m <= 1:
            return Fraction(0)
        s = Fraction(0)
        for i in range(m):
            x = A[i]
            menores = tuple(a for a in A if a < x)
            iguales = sum(1 for a in A if a == x)
            if k < len(menores):
                s += e3(menores, k)
            elif k >= len(menores) + iguales:
                s += e3(tuple(a for a in A if a > x), k - len(menores) - iguales)
        return (m - 1) + s / m
    return e3(tuple(A), k)


def test_recurrencia_contra_enumeracion_en_permutaciones():
    """§(a): enumerando todos los pivotes sobre las n! permutaciones (n <= 6), el esperado es el de la recurrencia, para todo k."""
    Ex = E.esperado_recurrencia(6)
    for n in range(1, 7):
        for p in itertools.permutations(range(n)):
            for k in range(n):
                assert esperado_enumerado(p, k) == Ex[n][k]


def test_repetidos_no_empeoran_el_esperado_con_tres_partes():
    """§5: con la cubeta de iguales, en TODO arreglo de n <= 6 elementos con hasta 3 valores distintos el esperado
    exacto es <= el de claves distintas del mismo n y k.  (Comprobado, no demostrado: la demostración de 8n está en el texto.)"""
    Ex = E.esperado_recurrencia(6)
    for n in range(1, 7):
        for A in itertools.product(range(3), repeat=n):
            for k in range(n):
                assert esperado_enumerado(A, k) <= Ex[n][k]


def test_media_medida_cerca_de_la_exacta():
    """§(a): 4 000 corridas sobre n = 2 000 dan una media a menos de 4 errores estándar de la fórmula exacta."""
    n = 2000
    k = E.mediana_idx(n)
    A = E.entrada("azar", n)
    r = random.Random(10)
    C = np.array([E.quickselect(A, k, E.al_azar(r))[1] for _ in range(4000)], dtype=float)
    ee = C.std(ddof=1) / math.sqrt(len(C))
    assert abs(C.mean() - E.esperado_cerrado(n, k)) < 4 * ee


def test_markov_vale_exacto_en_la_distribucion_medida():
    """§(a): para la distribución empírica de cualquier muestra no negativa, la fracción >= t·media es <= 1/t (Markov, sin holgura de probabilidad)."""
    rng = random.Random(11)
    for _ in range(200):
        X = np.array([rng.expovariate(1.0) ** rng.choice([1, 2, 3]) for _ in range(rng.randint(5, 3000))])
        for t in (1.01, 1.1, 1.5, 2, 3, 10):
            assert np.mean(X >= t * X.mean()) <= 1 / t + 1e-12


# --------------------------------------------------------------------------- #
# E. Claves repetidas: la hipótesis del capítulo 8
# --------------------------------------------------------------------------- #
def test_todas_iguales_quickselect_de_tres_partes_cuesta_n_menos_1():
    """§5: con la cubeta de iguales, todas las claves iguales se resuelven en UNA vuelta, n-1 comparaciones, para todo k."""
    for n in (1, 2, 10, 333, 1000):
        for k in sorted({0, n // 2, n - 1}):
            assert E.quickselect(np.full(n, 7), k, E.al_azar(random.Random(1))) == (7, n - 1)
            c = [0]
            E.quickselect_libro([7] * n, k, c, E.al_azar(random.Random(1)))
            assert c[0] == n - 1


def test_dos_partes_pasa_las_pruebas_y_es_cuadratico_con_iguales():
    """§5: el reparto en dos partes responde bien (pruebas con claves distintas, todo verde) y cuesta (k+1)(n-1) - k(k+1)/2
    con todas iguales, con cualquier pivote; el híbrido construido sobre él queda en 5n + la mediana de medianas."""
    rng = random.Random(12)
    for _ in range(500):                                # la batería natural: permutaciones
        n = rng.randint(1, 80)
        A = rng.sample(range(1000), n)
        k = rng.randrange(n)
        assert E.quickselect_dos(np.array(A), k, E.al_azar(random.Random(1)))[0] == sorted(A)[k]
    for n in (50, 500, 2000):
        k = E.mediana_idx(n)
        v, c = E.quickselect_dos(np.full(n, 7), k, E.al_azar(random.Random(2)))
        assert c == (k + 1) * (n - 1) - k * (k + 1) // 2
    n = 20_000
    v, a, b = E.hibrido_dos(np.full(n, 7), E.mediana_idx(n), E.al_azar(random.Random(2)))
    assert v == 7
    assert a < 5 * n and a + b <= 5 * n + _U()[n]


def test_pocos_valores_distintos_tambien_van_bien():
    """§5: con 3 valores distintos y n = 10^4 el costo de quickselect (tres partes) queda en pocas vueltas: < 4n en promedio."""
    n = 10_000
    rng = np.random.default_rng(1)
    A = rng.integers(0, 3, n)
    r = random.Random(3)
    C = [E.quickselect(A, E.mediana_idx(n), E.al_azar(r))[1] / n for _ in range(300)]
    assert np.mean(C) < 4 and max(C) < 8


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
        except Exception as e:                       # una excepción también es un fallo, y no debe tumbar el resto
            fallos += 1
            print(f"ERROR {nombre}: {type(e).__name__}: {e}")
    print(f"\n{len(pruebas) - fallos} de {len(pruebas)} pruebas pasan")
    sys.exit(1 if fallos else 0)
