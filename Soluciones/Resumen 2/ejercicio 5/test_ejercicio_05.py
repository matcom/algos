"""Casos de prueba del ejercicio 5.

Se corren con `python test_ejercicio_05.py` (sin dependencias) o con `pytest`.
Cada prueba dice qué afirmación de ejercicio-05.md respalda.
"""
from __future__ import annotations

import random
import sys
from fractions import Fraction
from math import sqrt

import ejercicio_05 as E


def corridas(semilla, n, generador):
    rng = random.Random(semilla)
    return [generador(rng) for _ in range(n)]


def al_azar(rng):
    L, R, A = E.grafo_al_azar(rng)
    orden = list(range(L))
    rng.shuffle(orden)
    rng.shuffle(A)
    return L, R, A, orden


def ralo(rng):
    return E.grafo_ralo(rng)


# --------------------------------------------------------------------------- #
# Los oráculos y el algoritmo (sin esto nada de lo demás significa algo)
# --------------------------------------------------------------------------- #
def test_kuhn_contra_fuerza_bruta():
    """§0: el oráculo de Kuhn coincide con mirar todos los subconjuntos, en 600 grafos de a lo sumo 11 aristas."""
    rng = random.Random(1)
    vistos = 0
    while vistos < 600:
        L, R, A = E.grafo_al_azar(rng, 5, 5)
        if len(A) > 11:
            continue
        vistos += 1
        assert len(E.maximo_kuhn(L, R, A)) == E.maximo_bruto(L, R, A), (L, R, A)


def test_dinic_final_es_maximo():
    """§0: la última fase deja un emparejamiento válido y máximo (Dinic es exacto), en 2 000 grafos."""
    for L, R, A, orden in corridas(2, 1000, al_azar) + corridas(3, 1000, ralo):
        fs = E.fases_con_valor(L, R, A, orden)
        optimo = len(E.maximo_kuhn(L, R, A))
        if not fs:
            assert optimo == 0
            continue
        M = fs[-1][2]
        assert E.es_emparejamiento(M) and set(M) <= set(A)
        assert len(M) == optimo


# --------------------------------------------------------------------------- #
# (a) La primera fase deja un emparejamiento maximal
# --------------------------------------------------------------------------- #
def test_a_fase1_es_maximal():
    """§2: tras la fase 1, M es un emparejamiento y ninguna arista tiene sus dos extremos libres (4 000 grafos)."""
    for L, R, A, orden in corridas(4, 2000, al_azar) + corridas(5, 2000, ralo):
        fs = E.fases(L, R, A, orden)
        if not fs:
            assert not A
            continue
        M = fs[0][2]
        assert E.es_emparejamiento(M)
        assert E.es_maximal(M, A), (L, R, A, orden)


def test_a_distancia_inicial_es_3():
    """§2: si el grafo tiene alguna arista, la primera fase empieza con distancia 3 (s, x, y, t)."""
    for L, R, A, orden in corridas(6, 1500, al_azar):
        fs = E.fases(L, R, A, orden)
        if A:
            assert fs[0][0] == 3
        else:
            assert fs == []


def test_a_fase1_es_el_goloso_de_vertices():
    """§2: la fase 1 de Dinic es el goloso «cada x, en el orden de s, toma su primer vecino libre»."""
    for L, R, A, orden in corridas(7, 2000, al_azar) + corridas(8, 1000, ralo):
        fs = E.fases(L, R, A, orden)
        esperado = E.goloso_primer_vecino_libre(L, A, orden)
        assert (fs[0][2] if fs else frozenset()) == esperado


def test_a_garantia_de_la_mitad():
    """§2: |M*| <= 2|M| tras la fase 1, en 4 000 grafos."""
    for L, R, A, orden in corridas(9, 2000, al_azar) + corridas(10, 2000, ralo):
        fs = E.fases(L, R, A, orden)
        if fs:
            assert 2 * len(fs[0][2]) >= len(E.maximo_kuhn(L, R, A))


def test_a_cada_arista_de_Mstar_toca_a_M_y_cada_M_cubre_a_lo_sumo_dos():
    """§2: el argumento de conteo, con M maximal cualquiera (no solo el de Dinic): cada arista de M* tiene un
    extremo cubierto por M, y cada arista de M cubre a lo sumo 2 aristas de M* (una por extremo)."""
    rng = random.Random(11)
    for _ in range(3000):
        L, R, A = E.grafo_al_azar(rng)
        M = E.emparejamiento_al_azar(rng, L, R, A, maximal=True)
        Mstar = E.maximo_kuhn(L, R, A)
        mate_x, mate_y = dict(M), {y: x for x, y in M}
        carga = {}
        for x, y in Mstar:
            assert x in mate_x or y in mate_y
            duena = (x, mate_x[x]) if x in mate_x else (mate_y[y], y)
            carga[duena] = carga.get(duena, 0) + 1
        assert all(v <= 2 for v in carga.values())
        assert len(Mstar) <= 2 * len(M)


def test_a_la_mitad_es_ajustada_con_dinic():
    """§2: t copias del camino de 3 aristas: tras la fase 1, |M| = t y |M*| = 2t, justo la mitad; la fase 2 termina."""
    for t in range(1, 21):
        L, R, A, orden = E.escaleras([2] * t)
        fs = E.fases_con_valor(L, R, A, orden)
        assert [v for _, v, _ in fs] == [t, 2 * t]
        assert [d for d, _, _ in fs] == [3, 5]
        assert len(E.maximo_kuhn(L, R, A)) == 2 * t


def test_a_goloso_del_cap10_tambien_garantiza_la_mitad():
    """§2: el goloso sin pesos (orden de aristas al azar) da al menos |M*|/2; con pesos, al menos la mitad del
    peso óptimo (ejercicio 10 del cap. 10, aquí solo comprobado contra la enumeración en 600 grafos chicos)."""
    rng = random.Random(12)
    for _ in range(3000):
        L, R, A = E.grafo_al_azar(rng)
        rng.shuffle(A)
        assert 2 * len(E.goloso(A)) >= len(E.maximo_kuhn(L, R, A))
    vistos = 0
    while vistos < 600:
        L, R, A = E.grafo_al_azar(rng, 5, 5)
        if not A or len(A) > 10:
            continue
        vistos += 1
        w = [rng.randint(0, 20) for _ in A]
        assert 2 * E.goloso_ponderado(A, w) >= E.optimo_ponderado_bruto(A, w)


def test_a_el_ejemplo_del_cap10_es_el_mismo_camino():
    """§2: el caso del cap. 10 §10 (tres aristas de peso 6 en camino; el goloso toma la del medio) es el camino de
    3 aristas: el goloso obtiene 6 y el óptimo es 12."""
    A = [(0, 0), (1, 0), (1, 1)]            # x1-y1, x2-y1, x2-y2: la del medio es (1, 0)
    w = [6, 6, 6]
    # con desempate «por el orden de la lista» el goloso toma la primera: se pone la del medio primero
    A2 = [(1, 0), (0, 0), (1, 1)]
    assert E.goloso_ponderado(A2, w) == 6
    assert E.optimo_ponderado_bruto(A2, w) == 12


def test_a_el_error_plantado_es_inofensivo_en_la_red_bipartita():
    """§5.3: con capacidades 1 pasar flujo satura la arista, así que `empujar_roto` coincide con `empujar`
    fase por fase en 2 000 grafos."""
    for L, R, A, orden in corridas(13, 1000, al_azar) + corridas(14, 1000, ralo):
        bien = E.fases(L, R, A, orden)
        mal = E.fases(L, R, A, orden, empujar=E.empujar_roto)
        assert [(d, M) for d, _, M in bien] == [(d, M) for d, _, M in mal]


# --------------------------------------------------------------------------- #
# §1 La residual de un emparejamiento
# --------------------------------------------------------------------------- #
def test_residual_une_siempre_A_con_B():
    """§1: con A = {s} ∪ Y y B = X ∪ {t}, toda arista residual de todo emparejamiento va de un lado al otro."""
    rng = random.Random(15)
    for _ in range(3000):
        L, R, A = E.grafo_al_azar(rng)
        M = E.emparejamiento_al_azar(rng, L, R, A)
        n, res = E.residual_de(L, R, A, M)
        lado_A, lado_B = E.lados(L, R)
        assert lado_A | lado_B == set(range(n)) and not lado_A & lado_B
        assert all((u in lado_A) != (v in lado_A) for u, v, _ in res)


def test_toda_distancia_en_la_residual_es_impar():
    """§1: la distancia de s a t en la residual de cualquier emparejamiento es impar, y vale 2k+3 con k las aristas
    de M de un camino de aumento más corto, es decir, 2j+3."""
    rng = random.Random(16)
    vistos = 0
    for _ in range(4000):
        L, R, A = E.grafo_al_azar(rng)
        M = E.emparejamiento_al_azar(rng, L, R, A)
        n, res = E.residual_de(L, R, A, M)
        ady, hacia, cap = E.red(n, res)
        nivel = E.niveles(ady, hacia, cap, 0)
        j = E.j_de(L, R, A, M)
        if nivel[n - 1] < 0:
            assert j is None
            continue
        vistos += 1
        assert nivel[n - 1] % 2 == 1
        assert nivel[n - 1] == 2 * j + 3
    assert vistos > 1000


def test_lema5_residual_unitaria():
    """§3: la residual de todo emparejamiento (no solo el de Dinic) es una red unitaria, en 4 000 casos."""
    rng = random.Random(17)
    for _ in range(4000):
        L, R, A = E.grafo_al_azar(rng)
        M = E.emparejamiento_al_azar(rng, L, R, A, maximal=rng.random() < 0.5)
        n, res = E.residual_de(L, R, A, M)
        assert E.es_unitaria(n, res, 0, n - 1)


def test_control_de_es_unitaria():
    """§3: el verificador puede decir que no (si no, la prueba anterior no probaría nada)."""
    assert not E.es_unitaria(4, [(0, 1, 2), (1, 3, 1)], 0, 3)                         # capacidad 2
    assert not E.es_unitaria(4, [(0, 1, 1), (1, 2, 1), (2, 1, 1), (2, 3, 1)], 0, 3)   # antiparalelas
    assert not E.es_unitaria(6, [(0, 1, 1), (0, 2, 1), (1, 3, 1), (2, 3, 1), (3, 4, 1), (3, 5, 1)], 0, 5)  # 3: dos y dos


# --------------------------------------------------------------------------- #
# (b) |M| >= j/(j+1) |M*|
# --------------------------------------------------------------------------- #
def test_lema6_flujo_maximo_de_la_residual():
    """§3: el flujo máximo de G_f vale |M*| - |M|, con el dinic del capítulo y el oráculo de Kuhn, en 3 000 casos."""
    rng = random.Random(18)
    for _ in range(3000):
        L, R, A = E.grafo_al_azar(rng)
        M = E.emparejamiento_al_azar(rng, L, R, A, maximal=rng.random() < 0.5)
        valor, _, _ = E.flujo_maximo_residual(L, R, A, M)
        assert valor == len(E.maximo_kuhn(L, R, A)) - len(M)


def test_descomposicion_en_caminos_disjuntos():
    """§3: el flujo máximo de G_f se descompone en |M*|-|M| caminos de s a t, sin vértices internos comunes,
    de longitud impar 2k+3, que recorren k aristas de M con k >= j, y aristas de M distintas entre sí."""
    rng = random.Random(19)
    vistos = 0
    for _ in range(3000):
        L, R, A = E.grafo_al_azar(rng)
        M = E.emparejamiento_al_azar(rng, L, R, A, maximal=rng.random() < 0.5)
        valor, caminos, (n, res) = E.flujo_maximo_residual(L, R, A, M)
        assert len(caminos) == valor == len(E.maximo_kuhn(L, R, A)) - len(M)
        if not caminos:
            continue
        vistos += 1
        j = E.j_de(L, R, A, M)
        internos, usadas = [], 0
        for c in caminos:
            k = E.aristas_de_M_usadas(c, L)
            assert len(c) == 2 * k + 3 and k >= j
            internos += [v for _, v in c[:-1]]
            usadas += k
        assert len(internos) == len(set(internos))                 # sin vértices internos comunes
        assert usadas <= len(M)                                    # aristas de M distintas: no se pasan de |M|
        assert len(M) >= j * len(caminos)
    assert vistos > 1000


def test_b_cota_para_todo_emparejamiento():
    """§3: |M| >= j/(j+1)|M*| para 6 000 emparejamientos cualesquiera (maximales o no, de grafos al azar y ralos);
    si no hay camino de aumento, M ya es máximo."""
    rng = random.Random(20)
    for i in range(6000):
        if i % 2:
            L, R, A, _ = E.grafo_ralo(rng)
        else:
            L, R, A = E.grafo_al_azar(rng)
        M = E.emparejamiento_al_azar(rng, L, R, A, maximal=rng.random() < 0.5)
        mstar = len(E.maximo_kuhn(L, R, A))
        j = E.j_de(L, R, A, M)
        if j is None:
            assert len(M) == mstar
        else:
            assert Fraction(len(M)) >= Fraction(j, j + 1) * mstar


def test_b_la_cota_es_ajustada():
    """§3: t copias disjuntas de un camino con 2j+1 aristas, con M las j del medio: j_de = j, |M| = tj, |M*| = t(j+1):
    se da la igualdad para j = 1..8 y t = 1..4."""
    for j in range(1, 9):
        for t in range(1, 5):
            L1, R1, A1, M1 = E.camino_alterno(j)
            A = [(x + c * L1, y + c * R1) for c in range(t) for x, y in A1]
            M = frozenset((x + c * L1, y + c * R1) for c in range(t) for x, y in M1)
            L, R = t * L1, t * R1
            assert E.es_emparejamiento(M)
            assert E.j_de(L, R, A, M) == j
            assert len(M) == t * j and len(E.maximo_kuhn(L, R, A)) == t * (j + 1)
            assert Fraction(len(M)) == Fraction(j, j + 1) * len(E.maximo_kuhn(L, R, A))


def test_b_ejemplo_resuelto():
    """§3.3: caminos con j = 2 y j = 3 y una arista suelta: |M| = 6, |M*| = 8, j = 2, flujo residual 2, caminos de 7 y
    9 aristas con 2 y 3 aristas de M."""
    L1, R1, A1, M1 = E.camino_alterno(2)
    L2, R2, A2, M2 = E.camino_alterno(3)
    L, R = L1 + L2 + 1, R1 + R2 + 1
    A = list(A1) + [(x + L1, y + R1) for x, y in A2] + [(L - 1, R - 1)]
    M = frozenset(set(M1) | {(x + L1, y + R1) for x, y in M2} | {(L - 1, R - 1)})
    assert (len(M), len(E.maximo_kuhn(L, R, A)), E.j_de(L, R, A, M)) == (6, 8, 2)
    valor, caminos, (n, res) = E.flujo_maximo_residual(L, R, A, M)
    assert valor == 2 and E.es_unitaria(n, res, 0, n - 1)
    assert sorted((len(c), E.aristas_de_M_usadas(c, L)) for c in caminos) == [(7, 2), (9, 3)]
    assert Fraction(6) >= Fraction(2, 3) * 8


# --------------------------------------------------------------------------- #
# (c) Tras p fases
# --------------------------------------------------------------------------- #
def test_c_distancias_impares_y_suben_de_dos_en_dos():
    """§4: las distancias de las fases son 3 = d_1 < d_2 < ..., todas impares, y d_{q+1} >= d_q + 2 (el Lema 3 solo
    da +1; la paridad da +2), en 4 000 grafos."""
    for L, R, A, orden in corridas(21, 2000, al_azar) + corridas(22, 2000, ralo):
        ds = [d for d, _, _ in E.fases(L, R, A, orden)]
        if not ds:
            continue
        assert ds[0] == 3
        assert all(d % 2 == 1 for d in ds)
        assert all(b >= a + 2 for a, b in zip(ds, ds[1:]))


def test_c_distancias_y_garantia_tras_p_fases():
    """§4: tras p fases, d_{p+1} >= 2p+3, j >= p y |M_p| >= p/(p+1)|M*|, para todo p, en 4 000 grafos."""
    vistos_p = set()
    for L, R, A, orden in corridas(23, 2000, al_azar) + corridas(24, 2000, ralo):
        fs = E.fases_con_valor(L, R, A, orden)
        optimo = len(E.maximo_kuhn(L, R, A))
        ds = [d for d, _, _ in fs]
        for p, (_, v, M) in enumerate(fs, 1):
            vistos_p.add(p)
            assert Fraction(v) >= Fraction(p, p + 1) * optimo
            if p < len(fs):
                assert ds[p] >= 2 * p + 3                      # la distancia con que empieza la fase p+1
            j = E.j_de(L, R, A, M)
            assert j is None or j >= p
    assert vistos_p >= {1, 2, 3, 4}


def test_c_la_garantia_es_asintoticamente_ajustada():
    """§5.1: familia adversaria (tamaños 2..p y 2000 escaleras de tamaño p+1): tras p fases faltan exactamente t
    aristas y la razón queda a menos de 0,002 de p/(p+1); hay p+1 fases en total (p = 1..6)."""
    t = 2000
    for p in range(1, 7):
        L, R, A, orden = E.familia_adversaria(p, t)
        fs = E.fases_con_valor(L, R, A, orden)
        mstar = len(E.maximo_kuhn(L, R, A))
        assert len(fs) == p + 1
        assert [d for d, _, _ in fs] == [2 * q + 1 for q in range(1, p + 2)]
        faltan = mstar - fs[p - 1][1]
        assert faltan == t
        razon = Fraction(fs[p - 1][1], mstar)
        assert Fraction(p, p + 1) <= razon < Fraction(p, p + 1) + Fraction(2, 1000)


def test_c_fases_con_paridad():
    """§5.2: el número de fases es <= p + floor((V-2)/(2p+2)) para todo p >= 0, en 2 000 grafos y en las escaleras."""
    casos = corridas(25, 1000, al_azar) + corridas(26, 1000, ralo)
    casos += [E.escaleras(list(range(1, k + 1))) for k in (2, 4, 8, 16, 24)]
    casos += [E.familia_adversaria(p, 5) for p in (3, 6, 9)]
    for L, R, A, orden in casos:
        V = L + R + 2
        f = len(E.fases(L, R, A, orden))
        for p in range(0, 40):
            assert f <= p + (V - 2) // (2 * p + 2)
        assert f <= 2 * sqrt(V) + 1                           # la cota del capítulo


def test_c_escaleras_del_libro_hacen_k_fases():
    """§5.2: con k escaleras de tamaños 1..k el libro observa k fases; aquí se comprueban k = 2, 4, 8, 16."""
    for k in (2, 4, 8, 16):
        L, R, A, orden = E.escaleras(list(range(1, k + 1)))
        assert len(E.fases(L, R, A, orden)) == k
        assert L * 2 + 2 == k * k + k + 2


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
        except Exception as e:                       # AssertionError o cualquier otra: la prueba no pasó
            fallos += 1
            print(f"FALLA {nombre}: {type(e).__name__}: {str(e)[:100]}")
    print(f"\n{len(pruebas) - fallos} de {len(pruebas)} pruebas pasan")
    sys.exit(1 if fallos else 0)
