"""Casos de prueba del ejercicio 10.

Se corren con `python test_ejercicio_10.py` (sin dependencias) o con `pytest`.
Cada prueba dice qué afirmación de ejercicio-10.md respalda.  El oráculo de las pruebas es
`factible_bruto`, que busca una asignación a turnos por retroceso y no usa N_t, ni flujos,
ni emparejamientos máximos: así ninguno de los oráculos del texto se prueba contra sí mismo.
"""
from __future__ import annotations

import itertools
import math
import random
import sys
from math import ceil

import ejercicio_10 as E
from ejercicio_10 import D_TRABAJO, M_TRABAJO, W_TRABAJO


def instancia_al_azar(rng, nmax=7, mmax=3, tensa=False):
    n = rng.randint(1, nmax)
    m = rng.randint(1, mmax)
    tope = max(1, n // (2 * m) + 1) if tensa else n
    return [rng.randint(1, tope) for _ in range(n)], [rng.randint(0, 50) for _ in range(n)], m


def subconjuntos(n):
    return [list(C) for r in range(n + 1) for C in itertools.combinations(range(n), r)]


# --------------------------------------------------------------------------- #
# La instancia de trabajo
# --------------------------------------------------------------------------- #
def test_instancia_de_trabajo():
    """§0 y §4: el goloso acepta {1,2,3,4,6,7}, rechaza {5,8}, paga 50 y la fuerza bruta también."""
    A, R = E.tareas_multi(D_TRABAJO, W_TRABAJO, M_TRABAJO)
    assert sorted(i + 1 for i in A) == [1, 2, 3, 4, 6, 7]
    assert [i + 1 for i in R] == [5, 8]
    assert sum(W_TRABAJO[i] for i in R) == 50 == E.penalizacion_bruta(D_TRABAJO, W_TRABAJO, M_TRABAJO)


def test_traza_de_rechazos():
    """§4: la 5 se rechaza por N_2 = 5 > 4 (no por su plazo 1) y la 8 por N_3 = 7 > 6."""
    d, m = D_TRABAJO, M_TRABAJO
    assert E.primer_instante_violado([0, 1, 2, 3, 4], d, m) == 2
    assert E.primer_instante_violado([0, 1, 2, 3, 5, 6, 7], d, m) == 3
    assert E.primer_instante_violado([0, 1, 2, 3, 5, 6], d, m) is None


# --------------------------------------------------------------------------- #
# (a) El modelo bipartito
# --------------------------------------------------------------------------- #
def test_a_horario_equivale_a_emparejamiento():
    """§1: S cabe (oráculo de retroceso sobre turnos) si y solo si el bipartito de (a) tiene un
    emparejamiento de tamaño |S|.  Todos los subconjuntos de 120 instancias al azar."""
    rng = random.Random(1)
    for _ in range(120):
        d, _, m = instancia_al_azar(rng, nmax=6)
        for S in subconjuntos(len(d)):
            adj = E.adyacencia(S, d, m, len(d))
            tam = E.hopcroft_karp(adj, m * len(d))[0]
            assert (tam == len(S)) == E.factible_bruto(S, d, m)


def test_a_vecindades_anidadas():
    """§1: la vecindad de la tarea i son los m·d_i turnos con t <= d_i, y las de plazos
    distintos están contenidas una en otra."""
    d, m, T = [1, 3, 2], 2, 3
    adj = [set(a) for a in E.adyacencia([0, 1, 2], d, m, T)]
    assert [len(a) for a in adj] == [2, 6, 4]
    assert adj[0] < adj[2] < adj[1]


def test_a_tamano_de_la_red():
    """§4: la red de (a) tiene |S| + m·T + 2 vértices y |S| + sum(m·d_i) + m·T aristas."""
    d, m, S = [2, 3, 3, 1], 2, [0, 1, 2, 3]
    n, A, s, z = E.red_de_flujo(S, d, m, 4)
    assert n == 4 + 2 * 4 + 2
    assert len(A) == 4 + sum(m * x for x in d) + 2 * 4


# --------------------------------------------------------------------------- #
# (b) Lema 3 generalizado
# --------------------------------------------------------------------------- #
def test_b_conteo_exhaustivo_pequeno():
    """§2: N_t(S) <= m t para todo t  <=>  S cabe, para TODOS los vectores de plazos con n <= 4
    y m = 1, 2, 3, y todos los subconjuntos."""
    for n in range(1, 5):
        for d in itertools.product(range(1, n + 1), repeat=n):
            for m in (1, 2, 3):
                for S in subconjuntos(n):
                    assert E.cabe_conteo(S, list(d), m) == E.factible_bruto(S, list(d), m)


def test_b_conteo_al_azar():
    """§2: lo mismo con n <= 8, m <= 4 y plazos tensos, 300 instancias."""
    rng = random.Random(2)
    for _ in range(300):
        d, _, m = instancia_al_azar(rng, nmax=8, mmax=4, tensa=rng.random() < 0.7)
        for S in subconjuntos(len(d)):
            assert E.cabe_conteo(S, d, m) == E.factible_bruto(S, d, m)


def test_b_flujo_equivale_al_conteo():
    """§2 (dirección difícil): flujo máximo de la red de (a) = |S|  <=>  N_t <= m t."""
    rng = random.Random(3)
    for _ in range(200):
        d, _, m = instancia_al_azar(rng, nmax=9, mmax=4, tensa=True)
        S = [i for i in range(len(d)) if rng.random() < 0.8]
        assert E.cabe_flujo(S, d, m) == E.cabe_conteo(S, d, m)


def test_b_valor_del_flujo_es_s_menos_delta():
    """§2.4: el flujo máximo vale |S| - max(0, max_t (N_t - m t)), cuando cabe y cuando no."""
    rng = random.Random(4)
    for _ in range(300):
        d, _, m = instancia_al_azar(rng, nmax=10, mmax=4, tensa=True)
        S = [i for i in range(len(d)) if rng.random() < 0.9]
        n, A, s, z = E.red_de_flujo(S, d, m, len(d))
        assert E.flujo_maximo(n, A, s, z)[0] == len(S) - E.exceso_maximo(S, d, m)
        assert E.hopcroft_karp(E.adyacencia(S, d, m, len(d)), m * len(d))[0] == len(S) - E.exceso_maximo(S, d, m)


def test_b_certificado_de_corte():
    """§2.3: para S que no cabe, el corte de los alcanzables desde s es mínimo (capacidad = flujo
    < |S|) y D = máx plazo de S en A cumple N_D(S) > m D: el instante violado sale del corte."""
    rng = random.Random(5)
    vistos = 0
    for _ in range(400):
        d, _, m = instancia_al_azar(rng, nmax=10, mmax=3, tensa=True)
        S = list(range(len(d)))
        if E.cabe_conteo(S, d, m):
            continue
        vistos += 1
        valor, capacidad, en_A, D = E.certificado_de_corte(S, d, m)
        assert valor == capacidad < len(S)
        assert en_A and D >= 1
        assert sum(1 for i in S if d[i] <= D) > m * D
    assert vistos > 100


def test_b_horario_edf_es_valido():
    """§2.2: la demostración directa construye un horario válido cuando N_t <= m t."""
    rng = random.Random(6)
    for _ in range(300):
        d, _, m = instancia_al_azar(rng, nmax=9, mmax=4)
        for S in subconjuntos(len(d)):
            if E.cabe_conteo(S, d, m):
                assert E.horario_valido(E.horario_edf(S, d, m), d, m)


def test_b_con_una_maquina_es_el_capitulo_10():
    """§2.5: con m = 1 el oráculo es la función `cabe` del capítulo 10, §8, y la instancia de ese
    capítulo (d = 4 2 2 1 3 2) paga 60 también aquí."""
    def cabe_libro(S, d):
        n = len(d)
        cuenta = [0] * (n + 1)
        for i in S:
            cuenta[d[i]] += 1
        acumulado = 0
        for t in range(1, n + 1):
            acumulado += cuenta[t]
            if acumulado > t:
                return False
        return True

    rng = random.Random(7)
    for _ in range(300):
        d, _, _ = instancia_al_azar(rng, nmax=8)
        S = [i for i in range(len(d)) if rng.random() < 0.7]
        assert E.cabe_conteo(S, d, 1) == cabe_libro(S, d)
    d, w = [4, 2, 2, 1, 3, 2], [90, 70, 50, 40, 30, 20]
    A, R = E.tareas_multi(d, w, 1)
    assert sum(w[i] for i in R) == 60 == E.penalizacion_bruta(d, w, 1)


def test_b_tope_ceil_n_sobre_m():
    """§4.3: bastan T = ceil(n/m) instantes; recortar plazos y turnos a T no cambia nada."""
    rng = random.Random(8)
    for _ in range(300):
        d, _, m = instancia_al_azar(rng, nmax=9, mmax=4, tensa=rng.random() < 0.5)
        T = E.tope(d, m)
        dd = [min(x, T) for x in d]
        for S in subconjuntos(len(d)) if len(d) <= 7 else [list(range(len(d)))]:
            assert E.cabe_conteo(S, d, m) == E.cabe_conteo(S, dd, m)
            assert E.cabe_flujo(S, dd, m, T) == E.cabe_conteo(S, d, m)


# --------------------------------------------------------------------------- #
# (c) Matroide
# --------------------------------------------------------------------------- #
def test_c_matroide_por_fuerza_bruta():
    """§3: (I1), (I2) e (I3) sobre la familia de TODOS los conjuntos que caben (oráculo de
    retroceso), en 150 instancias con n <= 7 y m <= 3."""
    rng = random.Random(9)
    for _ in range(150):
        d, _, m = instancia_al_azar(rng, nmax=7, mmax=3, tensa=rng.random() < 0.6)
        assert E.es_matroide(E.familia_factible(d, m))


def test_c_el_comprobador_sabe_decir_que_no():
    """§3: control negativo. Los emparejamientos del camino a-b-c-d (aristas e1, e2, e3) no son
    un matroide: {e2} no se agranda con {e1, e3}.  El comprobador lo detecta."""
    aristas = {1: ("a", "b"), 2: ("b", "c"), 3: ("c", "d")}
    def es_emp(C):
        vs = [v for e in C for v in aristas[e]]
        return len(vs) == len(set(vs))
    I = {frozenset(C) for r in range(4) for C in itertools.combinations(aristas, r) if es_emp(C)}
    assert not E.es_matroide(I)


def test_c_intercambio_por_conteo():
    """§3, demostración 1: la construcción del Lema 4 (k mayor con N_k(B) <= N_k(A)) entrega un
    x de B \\ A con plazo > k tal que A + {x} cabe.  Todos los pares A, B de 80 instancias."""
    rng = random.Random(10)
    pares = 0
    for _ in range(80):
        d, _, m = instancia_al_azar(rng, nmax=7, mmax=3, tensa=True)
        cab = [S for S in subconjuntos(len(d)) if E.cabe_conteo(S, d, m)]
        for A in cab:
            for B in cab:
                if len(A) < len(B):
                    pares += 1
                    k, x = E.elemento_de_intercambio(A, B, d, m)
                    assert x in B and x not in A and d[x] > k
                    assert E.cabe_conteo(A + [x], d, m)
    assert pares > 1000


def test_c_intercambio_por_camino_de_aumento():
    """§3, demostración 2: con el emparejamiento de A en la red de A ∪ B hay un camino de aumento
    desde alguna x de B \\ A; al aumentar, el emparejamiento cubre exactamente A + {x}."""
    rng = random.Random(11)
    casos = 0
    for _ in range(120):
        d, _, m = instancia_al_azar(rng, nmax=8, mmax=3, tensa=True)
        cab = [S for S in subconjuntos(len(d)) if E.cabe_conteo(S, d, m)]
        for _ in range(15):
            A, B = rng.choice(cab), rng.choice(cab)
            if len(A) >= len(B):
                continue
            emp = E.EmparejamientoIncremental(d, m)
            assert all(emp.intentar(x) for x in A)
            nuevos = {x: emp.camino_de_aumento_para(x) for x in B if x not in A}
            exitosos = {x: v for x, v in nuevos.items() if v is not None}
            assert exitosos                                          # la existencia, por Max-Flow Min-Cut
            for x, turno_de in exitosos.items():
                casos += 1
                assert set(turno_de) == set(A) | {x}                 # cubre exactamente A + x
                assert len(set(turno_de.values())) == len(turno_de)
                assert E.cabe_conteo(A + [x], d, m)
    assert casos > 300


def test_c_matroide_en_un_bipartito_cualquiera():
    """§3.3: la demostración 2 no usa que las vecindades sean anidadas: los conjuntos de tareas
    emparejables en un bipartito arbitrario forman un matroide, y el goloso con Hopcroft-Karp
    es óptimo (contra fuerza bruta)."""
    rng = random.Random(12)
    for _ in range(150):
        nL, nR = rng.randint(1, 6), rng.randint(1, 6)
        vec = [[q for q in range(nR) if rng.random() < 0.4] for _ in range(nL)]
        w = [rng.randint(0, 20) for _ in range(nL)]
        def emparejable(S):
            return E.hopcroft_karp([vec[i] for i in S], nR)[0] == len(S)
        I = {frozenset(S) for S in subconjuntos(nL) if emparejable(S)}
        assert E.es_matroide(I)
        G = E.goloso(list(range(nL)), dict(enumerate(w)), emparejable)
        assert sum(w[i] for i in G) == max(sum(w[i] for i in X) for X in I)


# --------------------------------------------------------------------------- #
# (d) El algoritmo y sus oráculos
# --------------------------------------------------------------------------- #
def test_d_goloso_es_optimo():
    """§4: el goloso con el oráculo de conteo paga lo mismo que la fuerza bruta, con pesos 0 y
    empates, n <= 8, m <= 3, 250 instancias."""
    rng = random.Random(13)
    for _ in range(250):
        d, w, m = instancia_al_azar(rng, nmax=8, mmax=3, tensa=rng.random() < 0.6)
        A, R = E.tareas_multi(d, w, m)
        assert E.cabe_conteo(A, d, m)
        assert sum(w[i] for i in R) == E.penalizacion_bruta(d, w, m)


def test_d_los_cuatro_oraculos_aceptan_lo_mismo():
    """§4: conteo, flujo (Edmonds-Karp), Hopcroft-Karp desde cero e incremental toman las mismas
    tareas, también en instancias medianas (n hasta 40)."""
    rng = random.Random(14)
    for _ in range(60):
        n = rng.randint(1, 40)
        m = rng.randint(1, 4)
        d, w = E.instancia_tensa(n, m, rng)
        base = E.tareas_multi(d, w, m, "conteo")
        for orac in (("hk", "incremental") if n > 14 else ("flujo", "hk", "incremental")):
            assert E.tareas_multi(d, w, m, orac) == base


def test_d_oraculos_por_consulta():
    """§4: HK desde cero, el incremental y el conteo responden igual a cada consulta."""
    rng = random.Random(15)
    for _ in range(300):
        d, _, m = instancia_al_azar(rng, nmax=12, mmax=4, tensa=True)
        S = [i for i in range(len(d)) if rng.random() < 0.8]
        assert E.cabe_hk(S, d, m)[0] == E.cabe_conteo(S, d, m)


def test_d_hk_cumple_el_teorema_del_capitulo_13():
    """§4.2: la red de (a) es unitaria; HK hace menos de 2·sqrt(V)+1 fases con aumento y cada fase
    examina a lo sumo 2E aristas (BFS más DFS): ops <= (fases + 1)·2E."""
    rng = random.Random(16)
    for _ in range(150):
        n = rng.randint(2, 60)
        m = rng.randint(1, 4)
        d, _ = E.instancia_tensa(n, m, rng)
        S = list(range(n))
        adj = E.adyacencia(S, d, m, n)
        Ecore = sum(len(a) for a in adj)
        V = n + m * n + 2
        tam, _, fases, ops = E.hopcroft_karp(adj, m * n)
        assert fases < 2 * math.sqrt(V) + 1
        assert ops <= (fases + 1) * 2 * Ecore


def test_d_incremental_cuesta_a_lo_sumo_e_por_consulta():
    """§4.2: una consulta incremental visita cada turno una sola vez: <= aristas de la red."""
    rng = random.Random(17)
    for _ in range(100):
        n, m = rng.randint(2, 50), rng.randint(1, 4)
        d, w = E.instancia_tensa(n, m, rng)
        emp = E.EmparejamientoIncremental(d, m)
        aceptadas = []
        for x in sorted(range(n), key=lambda i: -w[i]):
            antes = emp.ops
            ok = emp.intentar(x)
            aristas = sum(m * d[i] for i in aceptadas + [x])
            assert emp.ops - antes <= aristas
            if ok:
                aceptadas.append(x)


def test_d_el_conteo_crece_como_n_cuadrado():
    """§4.2: operaciones del conteo con n = 40 y n = 160 (m = 2): cociente entre 12 y 20 (n² daría 16),
    y a n = 160 el conteo gasta decenas de veces menos que HK desde cero."""
    rng = random.Random(10)
    def costo(n):
        d, w = E.instancia_tensa(n, 2, rng)
        return E.costo_conteo(d, w, 2)[0], E.costo_hk(d, w, 2)[0], E.costo_incremental(d, w, 2)[0]
    c40 = costo(40)
    c160 = costo(160)
    assert 12 <= c160[0] / c40[0] <= 20
    assert c160[1] > 30 * c160[0] and c160[2] > 3 * c160[0] and c160[1] > c160[2]


# --------------------------------------------------------------------------- #
# Las tres tentaciones
# --------------------------------------------------------------------------- #
_pierde = E.contar_perdidas
_tensa, _al_azar = E.gen_tensa, E.gen_al_azar
_plazos_distintos, _urgentes_caras = E.gen_plazos_distintos, E.gen_urgentes_caras


def test_t1_el_atajo_pierde_solo_con_baterias_al_azar():
    """§5: comprobar solo en d_x pierde en instancias tensas y NO en las dos baterías hechas a mano."""
    assert _pierde(E.tareas_atajo, _tensa) > 100
    assert _pierde(E.tareas_atajo, _plazos_distintos) == 0
    assert _pierde(E.tareas_atajo, _urgentes_caras) == 0
    d, w, m = D_TRABAJO, W_TRABAJO, M_TRABAJO
    A = E.tareas_atajo(d, w, m)
    assert sorted(i + 1 for i in A) == [1, 2, 3, 4, 5, 6]               # acepta la 5
    assert not E.cabe_conteo(A, d, m)                                    # y el conjunto no cabe
    assert E.penalizacion_real(A, d, w, m) > 50


def test_t2_olvidar_las_maquinas_rechaza_conjuntos_que_caben():
    """§5: usar N_t <= t (una máquina) con m >= 2 rechaza conjuntos que caben y pierde penalización."""
    construir = E.construir_sin_m
    def tensa2(rng):
        d, w, m = _tensa(rng)
        return d, w, max(m, 2)
    rng = random.Random(19)
    perdio = 0
    for _ in range(500):
        d, w, m = tensa2(rng)
        A = construir(d, w, m)
        perdio += sum(w[i] for i in A) < sum(w) - sum(w[i] for i in E.tareas_multi(d, w, m)[1])
    assert perdio > 100


def test_t3_primer_ajuste_por_maquina_no_es_optimo():
    """§5: reducir a m problemas de una máquina con primer ajuste pierde.  Contraejemplo mínimo:
    m = 2, plazos (2, 2, 1, 1) y penalizaciones (4, 3, 2, 1): todo cabe, el primer ajuste rechaza la 4."""
    d, w, m = [2, 2, 1, 1], [4, 3, 2, 1], 2
    assert E.cabe_conteo([0, 1, 2, 3], d, m) and E.factible_bruto([0, 1, 2, 3], d, m)
    A = E.primer_ajuste_por_maquina(d, w, m)
    assert sorted(A) == [0, 1, 2] and sum(w) - sum(w[i] for i in A) == 1
    assert sum(w[i] for i in E.tareas_multi(d, w, m)[1]) == 0
    rng = random.Random(20)
    peor = 0
    for _ in range(1000):
        d, w, m = _tensa(rng)
        peor += sum(w) - sum(w[i] for i in E.primer_ajuste_por_maquina(d, w, m)) > \
            sum(w[i] for i in E.tareas_multi(d, w, m)[1])
    assert peor > 20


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
