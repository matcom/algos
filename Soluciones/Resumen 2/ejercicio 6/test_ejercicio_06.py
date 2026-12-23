"""Casos de prueba del ejercicio 6.

Se corren con `python test_ejercicio_06.py` (sin dependencias) o con `pytest`.
Cada prueba dice qué afirmación de ejercicio-06.md respalda.
"""
from __future__ import annotations

import itertools
import random
import sys
from itertools import permutations, product

import ejercicio_06 as E
from ejercicio_06 import D3, T3, elementos


def instancia(rng, n, tmax=6, dmax=12):
    return [rng.randint(1, tmax) for _ in range(n)], [rng.randint(1, dmax) for _ in range(n)]


def subconjuntos(n):
    return [[i for i in range(n) if m >> i & 1] for m in range(1 << n)]


# --------------------------------------------------------------------------- #
# (a) El oráculo
# --------------------------------------------------------------------------- #
def test_a_traza_del_oraculo():
    """§1: con t = (4,2,3,1), d = (9,3,7,10) el plazo más cercano da 2,3,1,4 que terminan en 2,5,9,10, L = 0."""
    t, d = [4, 2, 3, 1], [9, 3, 7, 10]
    orden = sorted(range(4), key=lambda i: d[i])
    assert orden == [1, 2, 0, 3]
    assert E.terminaciones(orden, t) == [2, 5, 9, 10]
    assert E.retraso_maximo(orden, t, d) == 0 and E.oraculo(range(4), t, d)


def test_a_oraculo_contra_la_definicion():
    """§1: el oráculo coincide con 'existe un orden donde todas terminan a tiempo' (todos los subconjuntos de 700 instancias de hasta 6 tareas)."""
    rng = random.Random(6)
    for _ in range(700):
        n = rng.randint(1, 6)
        t, d = instancia(rng, n)
        for S in subconjuntos(n):
            assert E.oraculo(S, t, d) == E.oraculo_fuerza_bruta(S, t, d), (t, d, S)


def test_a_demanda_equivale():
    """§1: factible ⇔ D_tau(S) = suma de duraciones de plazo <= tau cabe en tau, para todo tau (generaliza el Lema 3 del cap. 10)."""
    rng = random.Random(7)
    for _ in range(1500):
        n = rng.randint(1, 8)
        t, d = instancia(rng, n)
        for S in rng.sample(subconjuntos(n), min(20, 1 << n)):
            assert E.oraculo(S, t, d) == E.oraculo_demanda(S, t, d)


def test_a_casos_borde():
    """§1: el vacío es factible; una tarea sola lo es si y solo si t <= d."""
    assert E.oraculo([], [3], [1])
    for t, d in product(range(1, 6), repeat=2):
        assert E.oraculo([0], [t], [d]) == (t <= d)


def test_a_los_empates_de_plazo_no_importan():
    """§1 (Lema 1 del cap. 9): con plazos repetidos, cualquier desempate da el mismo retraso máximo."""
    rng = random.Random(8)
    for _ in range(400):
        n = rng.randint(2, 6)
        t = [rng.randint(1, 5) for _ in range(n)]
        d = [rng.randint(1, 4) * 3 for _ in range(n)]           # pocos plazos distintos
        base = sorted(range(n), key=lambda i: d[i])
        esperado = E.retraso_maximo(base, t, d)
        grupos = {}
        for i in base:
            grupos.setdefault(d[i], []).append(i)
        for combinacion in product(*(permutations(g) for g in grupos.values())):
            orden = [i for g in combinacion for i in g]
            assert E.retraso_maximo(orden, t, d) == esperado


def test_a_ordenar_por_duracion_no_sirve():
    """§1: la tarea corta de plazo 100 y la larga de plazo 10 (cap. 9, §3): por duración la larga termina en 11."""
    t, d = [1, 10], [100, 10]
    assert E.oraculo([0, 1], t, d) and not E.oraculo_mas_corta_primero([0, 1], t, d)


def test_a_costo_n_log_n_en_la_practica():
    """§1: una consulta con n = 200 000 tareas es una ordenación y una pasada (responde sin esfuerzo)."""
    n = 200_000
    t, d = [1] * n, list(range(1, n + 1))
    assert E.oraculo(range(n), t, d)                   # tarea i termina en i+1 <= d = i+1
    d[-1] = n - 1                                        # ahora hay n tareas de plazo <= n-1 y solo caben n-1: infactible
    assert not E.oraculo(range(n), t, d)


# --------------------------------------------------------------------------- #
# Sistema de independencia (hace falta para aplicar el Teorema 2)
# --------------------------------------------------------------------------- #
def test_siempre_sistema_de_independencia():
    """§1: la familia de factibles cumple (I1) y (I2) para todas las instancias al azar de hasta 7 tareas."""
    rng = random.Random(9)
    for _ in range(600):
        n = rng.randint(1, 7)
        t, d = instancia(rng, n)
        assert E.es_sistema_de_independencia(E.familia(t, d), n)


# --------------------------------------------------------------------------- #
# (b) La instancia de tres tareas
# --------------------------------------------------------------------------- #
def test_b_la_familia():
    """§2: con t = (2,1,1), d = (2,2,2) los factibles son ∅, {1}, {2}, {3}, {2,3}."""
    F = E.familia(T3, D3)
    esperados = {frozenset(s) for s in ([], [0], [1], [2], [1, 2])}
    assert {frozenset(elementos(m)) for m in F} == esperados


def test_b_I3_falla():
    """§2: (I3) falla exactamente con A = {1}, B = {2,3}; las bases tienen tamaños 1 y 2."""
    F = E.familia(T3, D3)
    assert [(elementos(a), elementos(b)) for a, b in E.violaciones_I3(F, 3)] == [([0], [1, 2])]
    assert sorted(bin(m).count("1") for m in E.bases(F, 3)) == [1, 2]
    assert not E.es_matroide(F, 3)


def test_b_por_que_falla():
    """§2: |B| > |A| pero D_2(A) = D_2(B) = 2: (I3) compara por cantidad y el plazo se gasta en tiempo."""
    assert sum(T3[i] for i in (0,)) == sum(T3[i] for i in (1, 2)) == 2
    assert not E.oraculo([0, 1], T3, D3) and not E.oraculo([0, 2], T3, D3)


def test_b_con_duraciones_unitarias_la_misma_d_es_matroide():
    """§2: control: los mismos plazos con t = (1,1,1) sí dan un matroide (el caso del cap. 10)."""
    assert E.es_matroide(E.familia([1, 1, 1], D3), 3)


def test_b_tres_es_el_minimo():
    """§2: con una o dos tareas siempre es matroide (t en 1..6, d en 1..8, todas las instancias)."""
    for n in (1, 2):
        for t in product(range(1, 7), repeat=n):
            for d in product(range(1, 9), repeat=n):
                assert E.es_matroide(E.familia(list(t), list(d)), n)


def test_b_el_paso_del_lema_4_que_se_rompe():
    """§2: la demostración por conteo elige k = 1 y x ∈ {2,3}; esa x sí cabe con tareas unitarias y no con duraciones."""
    A, B = 0b001, 0b110
    k, x = E.intercambio_constructivo(A, B, D3)
    assert k == 1 and x in (1, 2)
    assert E.cabe_unitario([0, x], D3)                       # con conteos (tareas unitarias) cabría
    assert not E.oraculo([0, x], T3, D3)                     # con las duraciones, no


# --------------------------------------------------------------------------- #
# (c) Los pesos del Teorema 2
# --------------------------------------------------------------------------- #
def test_c_pesos_y_goloso():
    """§3: a = 1, b = 2, c = 0 dan pesos (3,2,2); el goloso toma {1} con peso 3 y el óptimo {2,3} pesa 4."""
    F = E.familia(T3, D3)
    w = dict(enumerate(E.pesos_teorema2(3, 0b001, 0b110)))
    assert w == {0: 3, 1: 2, 2: 2}
    S = E.goloso(range(3), w, lambda S: E.oraculo(S, T3, D3))
    assert S == [0] and E.peso(S, w) == 3
    assert E.optimo(F, w) == 4
    a, b, c = 1, 2, 0
    assert E.peso([1, 2], w) - a * (a + 2) == (b - c) * (a + 1) - (a - c) * (a + 2) == 1 == c + 1


def test_c_falla_con_todos_los_desempates():
    """§3: los pesos del Teorema 2 hacen fallar al goloso con cada uno de los 3! desempates."""
    w = dict(enumerate(E.pesos_teorema2(3, 0b001, 0b110)))
    for p in permutations(range(3)):
        assert E.goloso(range(3), w, lambda S: E.oraculo(S, T3, D3), list(p)) == [0]


def test_c_pesos_rotos_dependen_del_desempate():
    """§3: con (1,1,1) el goloso falla si los empates favorecen a la tarea 1 y acierta si favorecen a las cortas."""
    w = {0: 1, 1: 1, 2: 1}
    ind = lambda S: E.oraculo(S, T3, D3)
    assert E.peso(E.goloso(range(3), w, ind, [0, 1, 2]), w) == 1
    assert E.peso(E.goloso(range(3), w, ind, [2, 1, 0]), w) == 2


def test_c_en_penalizaciones():
    """§3: como penalizaciones (3,2,2): quedarse con la tarea 1 paga 4; lo mejor paga 3 (dejar la 1 al final)."""
    w = [3, 2, 2]

    def penalizacion(orden):
        return sum(w[i] for i, f in zip(orden, E.terminaciones(orden, T3)) if f > D3[i])

    assert penalizacion([0, 1, 2]) == 4
    assert min(penalizacion(p) for p in permutations(range(3))) == 3


def test_c_dp_es_exacta():
    """§5: la programación dinámica sobre el plazo más cercano da el óptimo (fuerza bruta en 600 instancias, n <= 7)."""
    rng = random.Random(10)
    for _ in range(600):
        n = rng.randint(1, 7)
        t, d = instancia(rng, n)
        w = [rng.randint(0, 20) for _ in range(n)]
        F = E.familia(t, d)
        assert E.mejor_peso_dp(t, d, w) == E.optimo(F, dict(enumerate(w)))
    assert E.mejor_peso_dp(T3, D3, [3, 2, 2]) == 4


def test_c_teorema2_en_todas_las_instancias_pequenas():
    """§3: en las 1 051 instancias con n <= 4 que no son matroide, los pesos del Teorema 2 vencen al goloso con TODO desempate;
    los pesos rotos nunca lo vencen con todos (siempre hay un desempate que lo salva) y con alguno sí."""
    r = E.teorema2_en_todas(4)
    assert r == {"no_matroides": 1051, "t2_falla_siempre": 1051, "t2_falla_alguna": 1051,
                 "rotos_falla_siempre": 0, "rotos_falla_alguna": 1051, "rotos_nunca": 0}


# --------------------------------------------------------------------------- #
# (d) Duraciones iguales
# --------------------------------------------------------------------------- #
def test_d_reduccion_a_casillas():
    """§4: con t_i = t, S es factible si y solo si el caso unitario con d' = piso(d/t) lo es (todos los subconjuntos, 1 500 instancias)."""
    rng = random.Random(11)
    for _ in range(1500):
        n = rng.randint(1, 7)
        tc = rng.randint(1, 5)
        d = [rng.randint(1, 5 * tc + 3) for _ in range(n)]
        dp = E.plazos_en_casillas(tc, d)
        for S in subconjuntos(n):
            assert E.oraculo(S, [tc] * n, d) == E.cabe_unitario(S, dp), (tc, d, S)


def test_d_matroide_exhaustivo():
    """§4: de las 1 383 instancias con duraciones iguales (n <= 5, t en {1,2,3}, d en 1..6), ninguna deja de ser matroide;
    con duraciones distintas sí (36, 1 015 y 9 966 con n = 3, 4, 5)."""
    cuenta, _ = E.clasificar(5)
    iguales = {k: v for k, v in cuenta.items() if k[1]}
    distintas = {k: v for k, v in cuenta.items() if not k[1]}
    assert sum(v[0] for v in iguales.values()) == 18 + 63 + 168 + 378 + 756 == 1383
    assert all(v[1] == 0 and v[2] == 0 for v in iguales.values())
    assert all(v[2] == 0 for v in distintas.values())                       # siempre sistema de independencia
    assert {n: v[1] for (n, _), v in distintas.items()} == {2: 0, 3: 36, 4: 1015, 5: 9966}
    assert {n: v[0] for (n, _), v in distintas.items()} == {2: 108, 3: 972, 4: 5607, 5: 25578}


def test_d_la_demostracion_se_ejecuta():
    """§4: para todo par A, B de factibles con |A| < |B| en 400 instancias de duraciones iguales, el k y la x de la
    demostración dan un A ∪ {x} factible."""
    rng = random.Random(12)
    for _ in range(400):
        n = rng.randint(2, 7)
        tc = rng.randint(1, 4)
        d = [rng.randint(1, 4 * tc + 2) for _ in range(n)]
        dp = E.plazos_en_casillas(tc, d)
        F = E.familia([tc] * n, d)
        for A in F:
            for B in F:
                if bin(A).count("1") < bin(B).count("1"):
                    k, x = E.intercambio_constructivo(A, B, dp)
                    assert not A >> x & 1 and B >> x & 1 and dp[x] > k
                    assert (A | (1 << x)) in F


def test_d_t_igual_a_1_es_el_lema_3_del_capitulo_10():
    """§4: con t = 1 y plazos 1..n el oráculo es el `cabe` del capítulo 10: N_tau(S) <= tau para todo tau."""
    def cabe(S, d):
        n = len(d)
        cuenta = [0] * (n + 1)
        for i in S:
            cuenta[d[i]] += 1
        acumulado = 0
        for tau in range(1, n + 1):
            acumulado += cuenta[tau]
            if acumulado > tau:
                return False
        return True

    rng = random.Random(13)
    for _ in range(500):
        n = rng.randint(1, 7)
        d = [rng.randint(1, n) for _ in range(n)]
        for S in subconjuntos(n):
            assert E.oraculo(S, [1] * n, d) == cabe(S, d)


def test_d_igualdad_no_es_necesaria():
    """§4: con duraciones distintas puede haber matroide (aquí todo cabe: cualquier subconjunto es factible)."""
    t, d = [1, 2, 3], [6, 6, 6]
    assert len(set(t)) == 3 and E.es_matroide(E.familia(t, d), 3)


def test_d_piso_y_no_techo():
    """§4: d' = piso(d/t): con t = 3 y d = 7 caben 2 casillas, no 3 (la tercera termina en 9 > 7)."""
    assert E.plazos_en_casillas(3, [2, 4, 7, 10, 12]) == [0, 1, 2, 3, 4]
    assert E.oraculo([0, 1], [3, 3], [7, 7]) and not E.oraculo([0, 1, 2], [3] * 3, [7] * 3)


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
