"""Casos de prueba del ejercicio 4.

Se corren con `python test_ejercicio_04.py` (sin dependencias) o con `pytest`.
Cada docstring dice qué afirmación de ejercicio-04.md respalda.
"""
from __future__ import annotations

import itertools
import random
import sys
from math import ceil, log2

import ejercicio_04 as E
from ejercicio_04 import dp, goloso_por_peso, goloso_termina_primero, optimo_fuerza_bruta, peso_total

PUENTE = E.instancia_puente()                       # x = [2,8), y = [0,4), z = [5,10), elementos 0, 1, 2
GRILLA = [(a, b) for a in range(6) for b in range(a + 1, 6)]          # los 15 intervalos con extremos en 0..5


def multiconjuntos(n):
    for comb in itertools.combinations_with_replacement(GRILLA, n):
        yield [(a, b, 1) for a, b in comb]


# --------------------------------------------------------------------------- #
# §0 El modelo
# --------------------------------------------------------------------------- #
def test_solape_semiabierto_es_interseccion_de_conjuntos():
    """§0: s_i < f_j y s_j < f_i equivale a que [s_i, f_i) y [s_j, f_j) compartan un punto; [0,2) y [2,4) no se solapan."""
    puntos = lambda a, b: set(range(a, b))
    for (a, b), (c, d) in itertools.product(GRILLA, repeat=2):
        assert E.solapan((a, b), (c, d)) == bool(puntos(a, b) & puntos(c, d))
    assert not E.solapan((0, 2), (2, 4)) and E.solapan((0, 3), (2, 4))


def test_oraculo_exacto():
    """§0: `es_independiente` es exactamente 'ningún par comparte un punto' (el oráculo exacto que pide el capítulo 10, §12)."""
    rng = random.Random(1)
    for _ in range(400):
        n = rng.randint(1, 9)
        ints = E.instancia_rejilla(n, rng, T=7)
        S = [i for i in range(n) if rng.random() < 0.5]
        a_mano = all(not (set(range(ints[i][0], ints[i][1])) & set(range(ints[j][0], ints[j][1])))
                     for i, j in itertools.combinations(S, 2))
        assert E.es_independiente(ints, S) == a_mano


# --------------------------------------------------------------------------- #
# §1 (a) Sistema de independencia, y no matroide
# --------------------------------------------------------------------------- #
def test_a_es_sistema_de_independencia():
    """§1.1: (I1) el vacío es independiente y (I2) la herencia, en 500 instancias al azar de 1 a 10 intervalos."""
    rng = random.Random(2)
    for _ in range(500):
        n = rng.randint(1, 10)
        ints = E.instancia_rejilla(n, rng, T=8)
        I = E.familia(ints)
        assert E.es_sistema_de_independencia(I)
        assert frozenset() in I and all(A - {x} in I for A in I for x in A)
        assert I == {frozenset(S) for r in range(n + 1) for S in itertools.combinations(range(n), r)
                     if E.es_independiente(ints, S)}


def test_a_instancia_minima_no_es_matroide():
    """§1.2: x=[2,8), y=[0,4), z=[5,10): los independientes son {}, {x}, {y}, {z}, {y,z}; A={x}, B={y,z} rompen (I3);
    hay bases de tamaños 1 y 2."""
    I = E.familia(PUENTE)
    assert I == {frozenset(), frozenset({0}), frozenset({1}), frozenset({2}), frozenset({1, 2})}
    assert E.es_sistema_de_independencia(I) and not E.es_matroide(I)
    assert E.contraejemplo_i3(I) == (frozenset({0}), frozenset({1, 2}))
    assert not E.solapan(PUENTE[1], PUENTE[2]) and E.solapan(PUENTE[0], PUENTE[1]) and E.solapan(PUENTE[0], PUENTE[2])
    maximales = [A for A in I if not any(A | {e} in I for e in range(3) if e not in A)]
    assert sorted(len(A) for A in maximales) == [1, 2]


def test_a_con_uno_o_dos_intervalos_siempre_es_matroide():
    """§1.2: el mínimo es 3 intervalos: para n <= 2, en las 15 + 120 instancias de la rejilla, es matroide."""
    for n in (1, 2):
        casos = list(multiconjuntos(n))
        assert len(casos) == {1: 15, 2: 120}[n]
        assert all(E.es_matroide(E.familia(ints)) for ints in casos)


def test_a_caracterizacion_por_puentes():
    """§1.3: la familia es un matroide si y solo si NO hay un intervalo que solape a dos disjuntos.
    Se comprueba en todos los multiconjuntos de n <= 5 intervalos con extremos en 0..5."""
    esperado = {1: (15, 15), 2: (120, 120), 3: (680, 533), 4: (3060, 1705), 5: (11628, 4444)}
    for n, (total, matroides) in esperado.items():
        t = m = 0
        for ints in multiconjuntos(n):
            es_m = E.es_matroide(E.familia(ints))
            assert es_m == (E.puente(ints) is None)
            t += 1
            m += es_m
        assert (t, m) == (total, matroides), n


def test_a_matroide_implica_particion():
    """§1.3: sin puentes, 'se solapan o son el mismo' es una relación de equivalencia y los independientes son
    los conjuntos con a lo sumo un elemento por clase (matroide de partición, capítulo 10, §4)."""
    for n in (3, 4):
        for ints in multiconjuntos(n):
            if E.puente(ints) is not None:
                continue
            m = len(ints)
            rel = lambda i, j: i == j or E.solapan(ints[i], ints[j])
            assert all(rel(i, k) for i, j, k in itertools.product(range(m), repeat=3) if rel(i, j) and rel(j, k))
            clases = {frozenset(j for j in range(m) if rel(i, j)) for i in range(m)}
            asi = {frozenset(S) for r in range(m + 1) for S in itertools.combinations(range(m), r)
                   if all(len(set(S) & C) <= 1 for C in clases)}
            assert asi == E.familia(ints)


def test_a_el_puente_existe_aun_con_longitudes_iguales():
    """§1.2: ni siquiera con intervalos todos de la misma longitud el sistema es siempre un matroide."""
    iguales = [(2, 6, 1), (0, 4, 1), (5, 9, 1)]
    assert len({f - s for s, f, _ in iguales}) == 1
    assert not E.es_matroide(E.familia(iguales)) and E.puente(iguales) == (0, 1, 2)


# --------------------------------------------------------------------------- #
# §1.3 y §3: Rado-Edmonds sobre intervalos, en las dos direcciones
# --------------------------------------------------------------------------- #
def test_teoremas_1_y_2_sobre_intervalos():
    """§1.3: en toda instancia sin puentes el goloso por peso es óptimo, con pesos y desempates al azar (Teorema 1);
    en toda instancia con puente, los pesos del Teorema 2 lo hacen fallar (todos los multiconjuntos de n <= 4)."""
    rng = random.Random(3)
    visto_matroide = visto_no = 0
    for n in (3, 4):
        for ints in multiconjuntos(n):
            I = E.familia(ints)
            if E.es_matroide(I):
                visto_matroide += 1
                for _ in range(8):
                    inst = E.con_pesos(ints, [rng.randint(0, 4) for _ in range(n)])
                    desempate = rng.sample(range(n), n)
                    assert peso_total(inst, goloso_por_peso(inst, desempate)) == optimo_fuerza_bruta(inst)[0]
            else:
                visto_no += 1
                A, B = E.contraejemplo_i3(I)
                inst = E.con_pesos(ints, E.pesos_teorema_2(n, A, B))
                assert peso_total(inst, goloso_por_peso(inst)) < optimo_fuerza_bruta(inst)[0]
    assert (visto_matroide, visto_no) == (533 + 1705, 147 + 1355)


# --------------------------------------------------------------------------- #
# §2 (b) La cardinalidad no contradice el Teorema 2
# --------------------------------------------------------------------------- #
def test_b_con_pesos_iguales_el_goloso_depende_del_desempate():
    """§2: en la instancia puente con w = 1, los 6 órdenes de desempate dan tamaños 1, 1, 2, 2, 2, 2: el goloso por
    peso falla si x se examina primero; el orden por fin (y, x, z) acierta."""
    tamanos = {orden: len(E.goloso_en_orden(PUENTE, orden)) for orden in itertools.permutations(range(3))}
    assert tamanos == {(0, 1, 2): 1, (0, 2, 1): 1, (1, 0, 2): 2, (1, 2, 0): 2, (2, 0, 1): 2, (2, 1, 0): 2}
    assert E.orden_termina_primero(PUENTE) == [1, 0, 2] and tamanos[(1, 0, 2)] == 2 == optimo_fuerza_bruta(PUENTE)[0]


def test_b_termina_primero_es_optimo_con_w_1_aunque_no_sea_matroide():
    """§2: el que termina primero maximiza la cantidad, también con empates en el fin, con CUALQUIER desempate,
    incluso en instancias que no son matroide."""
    rng = random.Random(4)
    sin_matroide = 0
    for _ in range(600):
        n = rng.randint(1, 10)
        ints = [(s, f, 1) for s, f, _ in E.instancia_rejilla(n, rng, T=6)]
        opt = optimo_fuerza_bruta(ints)[0]
        for _ in range(4):
            tie = rng.sample(range(n), n)
            orden = sorted(range(n), key=lambda e: (ints[e][1], tie[e]))
            assert len(E.goloso_en_orden(ints, orden)) == opt
        sin_matroide += E.puente(ints) is not None
    assert sin_matroide > 100


def test_b_termina_primero_es_el_goloso_de_pesos_M_menos_f():
    """§2: el orden 'termina primero' es el orden por peso del capítulo 10 con w' = M - f; lo que cambia es el
    OBJETIVO (cardinalidad, w = 1) y no el orden."""
    rng = random.Random(5)
    for _ in range(300):
        n = rng.randint(1, 9)
        ints = E.instancia_rejilla(n, rng, T=7)
        M = max(f for _, f, _ in ints) + 1
        w_prima = E.con_pesos(ints, [M - f for _, f, _ in ints])
        desempate = sorted(range(n), key=lambda e: (ints[e][0], e))
        assert E.orden_por_peso(w_prima, desempate) == E.orden_termina_primero(ints)


# --------------------------------------------------------------------------- #
# §3 (c) Pesos
# --------------------------------------------------------------------------- #
def test_c_instancia_a_falla_el_goloso_por_peso():
    """§3.1: con los pesos del Teorema 2 (3, 2, 2) el goloso por peso obtiene 3 y el óptimo es 4 = y + z."""
    A, B = E.contraejemplo_i3(E.familia(PUENTE))
    w = E.pesos_teorema_2(3, A, B)
    assert w == [3, 2, 2]
    inst = E.con_pesos(PUENTE, w)
    assert peso_total(inst, goloso_por_peso(inst)) == 3
    assert optimo_fuerza_bruta(inst) == (4, [1, 2]) and dp(inst)[0] == 4
    assert peso_total(inst, goloso_termina_primero(inst)) == 4                    # aquí el otro acierta


def test_c_instancia_b_falla_el_que_termina_primero():
    """§3.2: x = [0,4) peso 1, y = [2,6) peso 5: termina primero toma x (1), el óptimo es y (5); el goloso por peso acierta."""
    inst = [(0, 4, 1), (2, 6, 5)]
    assert peso_total(inst, goloso_termina_primero(inst)) == 1
    assert peso_total(inst, goloso_por_peso(inst)) == 5 == optimo_fuerza_bruta(inst)[0] == dp(inst)[0]


def test_c_goloso_por_peso_necesita_tres_intervalos():
    """§3.1: con 1 o 2 intervalos el sistema es matroide, así que el goloso por peso acierta con todos los pesos
    (0..3) y todos los desempates; el que termina primero ya falla con 2."""
    for n in (1, 2):
        for ints in multiconjuntos(n):
            for w in itertools.product(range(4), repeat=n):
                inst = E.con_pesos(ints, w)
                opt = optimo_fuerza_bruta(inst)[0]
                for desempate in itertools.permutations(range(n)):
                    assert peso_total(inst, goloso_por_peso(inst, list(desempate))) == opt
    assert peso_total([(0, 4, 1), (2, 6, 5)], goloso_termina_primero([(0, 4, 1), (2, 6, 5)])) < 5


def test_c_con_tres_intervalos_no_fallan_las_dos_a_la_vez():
    """§3.3: con 3 intervalos, el goloso por peso y el que termina primero no pueden fallar juntos (se comprueba en los
    680 multiconjuntos de la rejilla con todos los pesos 0..3; la demostración está en el texto)."""
    for ints in multiconjuntos(3):
        for w in itertools.product(range(4), repeat=3):
            inst = E.con_pesos(ints, w)
            opt = optimo_fuerza_bruta(inst)[0]
            assert (peso_total(inst, goloso_por_peso(inst)) == opt) or (peso_total(inst, goloso_termina_primero(inst)) == opt)


def test_c_cuatro_intervalos_que_rompen_las_dos_sin_depender_de_desempates():
    """§3.3: a=[0,1) w1, b=[0,2) w2, c=[0,3) w4, d=[2,4) w3: el óptimo es b+d = 5 (se tocan en 2); por peso 4; termina
    primero 4. Pesos todos distintos y fines todos distintos: ningún desempate interviene."""
    inst = [(0, 1, 1), (0, 2, 2), (0, 3, 4), (2, 4, 3)]
    assert len({w for *_, w in inst}) == 4 and len({f for _, f, _ in inst}) == 4
    assert optimo_fuerza_bruta(inst) == (5, [1, 3]) and dp(inst)[0] == 5
    assert peso_total(inst, goloso_por_peso(inst)) == 4 and peso_total(inst, goloso_termina_primero(inst)) == 4
    for desempate in itertools.permutations(range(4)):
        assert peso_total(inst, goloso_por_peso(inst, list(desempate))) == 4


def test_c_familias_sin_cota():
    """§3.3: (i) un intervalo largo de peso 2 contra k unitarios de peso 1: el goloso por peso da 2 y el óptimo k;
    (ii) dos que se solapan con pesos 1 y M: el que termina primero da 1 y el óptimo M."""
    for k in (3, 5, 8, 12):
        inst = [(0, 2 * k, 2)] + [(2 * i, 2 * i + 1, 1) for i in range(k)]
        assert peso_total(inst, goloso_por_peso(inst)) == 2
        assert dp(inst)[0] == k and peso_total(inst, goloso_termina_primero(inst)) == k
        if k <= 8:
            assert optimo_fuerza_bruta(inst)[0] == k
    for M in (2, 10, 1000):
        inst = [(0, 4, 1), (2, 6, M)]
        assert peso_total(inst, goloso_termina_primero(inst)) == 1 and dp(inst)[0] == M
        assert peso_total(inst, goloso_por_peso(inst)) == M


def test_c_tasas_de_fallo_medidas():
    """§3.4: las tasas de la tabla (semilla 7, 4 000 instancias por n); la DP no falla nunca."""
    esperado = {3: (162, 1546, 0), 4: (377, 1780, 84), 5: (588, 2067, 200),
                6: (786, 2227, 344), 7: (1029, 2373, 484), 8: (1211, 2476, 621)}
    for n, N, fp, ff, fa, fd in E.tasas_de_fallo():
        assert (fp, ff, fa) == esperado[n] and fd == 0 and N == 4000


# --------------------------------------------------------------------------- #
# §4 (d) La programación dinámica
# --------------------------------------------------------------------------- #
def _sorted_triplets(ints):
    orden = E.ordenar_por_fin(ints)
    return orden, [ints[i][0] for i in orden], [ints[i][1] for i in orden]


def test_d_lema_de_la_frontera():
    """§4.2: tras ordenar por fin, para i < j: i y j son disjuntos <=> f_i <= s_j <=> i <= p(j); y p(j) < j."""
    rng = random.Random(6)
    for gen in (lambda n: E.instancia_rejilla(n, rng, T=7), lambda n: E.instancia_extremos_distintos(n, rng)):
        for _ in range(300):
            ints = gen(rng.randint(1, 12))
            orden, p, _ = E.tabla_dp(ints)
            n = len(ints)
            for j in range(1, n + 1):
                assert p[j] < j
                for i in range(1, j):
                    disjuntos = not E.solapan(ints[orden[i - 1]], ints[orden[j - 1]])
                    assert disjuntos == (ints[orden[i - 1]][1] <= ints[orden[j - 1]][0]) == (i <= p[j])


def test_d_dp_contra_fuerza_bruta():
    """§4.2: la DP da el peso máximo y la reconstrucción es independiente y lo alcanza. Rejilla con muchos empates,
    extremos distintos, pesos 0 y pesos negativos (la demostración no usa w >= 0)."""
    rng = random.Random(7)
    for _ in range(1500):
        n = rng.randint(0, 11)
        modo = rng.choice(["rejilla", "distintos", "ceros", "negativos"])
        if modo == "distintos" and n:
            ints = E.instancia_extremos_distintos(n, rng)
        else:
            ints = E.instancia_rejilla(n, rng, T=rng.choice([4, 8])) if n else []
        if modo == "ceros":
            ints = [(s, f, rng.choice([0, 0, 1, 5])) for s, f, _ in ints]
        if modo == "negativos":
            ints = [(s, f, rng.randint(-5, 9)) for s, f, _ in ints]
        valor, S = dp(ints)
        assert valor == optimo_fuerza_bruta(ints)[0]
        assert E.es_independiente(ints, S) and peso_total(ints, S) == valor


def test_d_dp_no_depende_del_orden_de_entrada_ni_del_desempate():
    """§4.1: reordenar los intervalos de entrada (y con ello los desempates por fin y por inicio) no cambia el valor."""
    rng = random.Random(8)
    for _ in range(300):
        ints = E.instancia_rejilla(rng.randint(2, 10), rng, T=5)
        base = dp(ints)[0]
        for _ in range(5):
            otra = ints[:]
            rng.shuffle(otra)
            assert dp(otra)[0] == base


def test_d_dp_contra_otro_estado():
    """§4.1: el estado 'último intervalo elegido' (O(n²)) es correcto y coincide en instancias de hasta 300 intervalos."""
    rng = random.Random(9)
    for n in (1, 2, 5, 20, 80, 300):
        for _ in range(4):
            ints = E.instancia_rejilla(n, rng, T=max(4, n // 2)) if n % 2 else E.instancia_extremos_distintos(n, rng)
            assert dp(ints)[0] == E.dp_ultimo_elegido(ints)


def test_d_estado_con_menos_da_una_recurrencia_falsa():
    """§4.1: con el prefijo por INICIO y un solo valor, a=[0,6) w5, b=[1,3) w1, c=[4,8) w5 da 10 (suma a y c, que se
    solapan) y el verdadero es 6: dos soluciones del prefijo {a, b} con el mismo valor 5 no son iguales para c."""
    ints = [(0, 6, 5), (1, 3, 1), (4, 8, 5)]
    assert E.dp_con_error(ints, "inicio") == 10
    assert optimo_fuerza_bruta(ints)[0] == dp(ints)[0] == 6
    assert E.solapan(ints[0], ints[2]) and not E.solapan(ints[1], ints[2])


def test_d_con_pesos_1_la_dp_cuenta_lo_mismo_que_termina_primero():
    """§4: con w = 1 la DP y el goloso del capítulo 9 (ejercicio 6) dan la misma cantidad, en 800 instancias con empates."""
    rng = random.Random(12)
    for _ in range(800):
        ints = [(s, f, 1) for s, f, _ in E.instancia_rejilla(rng.randint(1, 14), rng, T=9)]
        assert dp(ints)[0] == len(goloso_termina_primero(ints))


def test_d_el_ejemplo_del_texto_no_depende_del_desempate():
    """§4.3: en el ejemplo de 8 intervalos el goloso por peso da 6 y el que termina primero 9 con CUALQUIER desempate."""
    ej = E.EJEMPLO_DP
    n = len(ej)
    rng = random.Random(13)
    for _ in range(400):
        tie = rng.sample(range(n), n)
        por_peso = goloso_por_peso(ej, tie)
        por_fin = E.goloso_en_orden(ej, sorted(range(n), key=lambda e: (ej[e][1], tie[e])))
        assert peso_total(ej, por_peso) == 6 and peso_total(ej, por_fin) == 9


def test_d_si_es_matroide_el_goloso_y_la_dp_coinciden():
    """§4: en las instancias sin puentes (matroide) el goloso por peso y la DP dan el mismo valor."""
    rng = random.Random(10)
    contadas = 0
    for _ in range(3000):
        n = rng.randint(1, 8)
        ints = E.instancia_rejilla(n, rng, T=4)
        if E.puente(ints) is None:
            contadas += 1
            assert peso_total(ints, goloso_por_peso(ints)) == dp(ints)[0]
    assert contadas > 300


def test_d_traza_a_mano():
    """§4.3: la tabla del texto: p, opt y los elegidos; el óptimo es único; las reglas golosas dan 6 y 9."""
    ej = E.EJEMPLO_DP
    orden, p, opt = E.tabla_dp(ej)
    assert orden == [4, 2, 3, 5, 6, 7, 1, 0]
    assert p == [0, 0, 0, 0, 1, 2, 2, 0, 5]
    assert opt == [0, 1, 5, 5, 5, 8, 9, 9, 13]
    assert E.reconstruir(orden, p, opt) == [0, 2, 6]
    assert [ej[i] for i in E.reconstruir(orden, p, opt)] == [(8, 10, 5), (2, 6, 5), (7, 8, 3)]
    assert peso_total(ej, goloso_por_peso(ej)) == 6 and peso_total(ej, goloso_termina_primero(ej)) == 9
    n = len(ej)
    vecinos = E.mascaras_de_solape(ej)
    optimos = [m for m in range(1 << n) if all(not (vecinos[i] & m) for i in range(n) if m >> i & 1)
               and sum(ej[i][2] for i in range(n) if m >> i & 1) == 13]
    assert len(optimos) == 1                                                             # óptimo único
    assert any(ej[i][1] == ej[j][0] for i in range(n) for j in range(n) if i != j)       # hay intervalos que se tocan
    assert len({f for _, f, _ in ej}) < n                                                # hay empates en el fin


def test_d_variantes_con_error():
    """§4.5: 'inicio' y 'sin_descartar' caen en cualquier batería; 'borde' NO falla ni una vez con extremos distintos
    y sí con la rejilla; la DP correcta nunca falla."""
    r = E.baterias_de_error()
    d, g = r["extremos distintos"], r["rejilla 0..8"]
    assert d["borde"] == 0 and g["borde"] > 100
    assert d["inicio"] > 20 and g["inicio"] > 20 and d["sin_descartar"] > 20 and g["sin_descartar"] > 20
    assert d["correcta"] == g["correcta"] == 0
    assert (d, g) == ({"borde": 0, "inicio": 57, "sin_descartar": 57, "correcta": 0},
                      {"borde": 147, "inicio": 34, "sin_descartar": 71, "correcta": 0})


def test_d_cuenta_de_operaciones():
    """§4.4: la tabla hace exactamente n pasos; las búsquedas binarias hacen a lo sumo n·⌈log2(n+1)⌉ sondeos; y el total
    medido queda cerca de 2·n·log2 n (aquí 1,9 a 2,1) para n de 1 024 a 16 384."""
    rng = random.Random(4)
    for k in (10, 12, 14):
        n = 1 << k
        valor, c = E.dp_contado(E.instancia_extremos_distintos(n, rng))
        assert c["pasos"] == n and c["sondeos"] <= n * ceil(log2(n + 1))
        total = c["comparaciones"] + c["sondeos"] + c["pasos"]
        assert 1.9 < total / (n * log2(n)) < 2.1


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
