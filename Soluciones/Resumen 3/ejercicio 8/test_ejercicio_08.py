"""
Casos de prueba del ejercicio 8.  `python3 test_ejercicio_08.py` (o pytest).
Cada prueba dice qué afirmación de ejercicio-08.md respalda.
"""
import itertools
import json
import math
import os
import random
from fractions import Fraction

from ejercicio_01 import ciclo, relajacion
from ejercicio_08 import (COTAS, compactar, cota_cero, cota_emparejamiento, cota_lp,
                          cota_lp_fraccionaria, cota_mala_aristas, cota_mala_doble,
                          cover_k, cubrimiento_emparejamiento, es_cubrimiento, grafo_al_azar,
                          optimo_bruto, quitar, vc_bb)

AQUI = os.path.dirname(os.path.abspath(__file__))


def grafos(semilla, cuantos, nmax=9):
    """Grafos al azar con el orden de aristas barajado (el algoritmo ramifica en la primera)."""
    rng = random.Random(semilla)
    for _ in range(cuantos):
        n = rng.randint(2, nmax)
        E = grafo_al_azar(n, rng.choice([0.15, 0.3, 0.5, 0.7]), rng)
        rng.shuffle(E)
        yield n, E


def todos_los_emparejamientos(E):
    """Todos los subconjuntos de aristas sin extremos compartidos (para n chico)."""
    for k in range(len(E) + 1):
        for M in itertools.combinations(E, k):
            ext = [x for a in M for x in a]
            if len(set(ext)) == len(ext):
                yield M


# ------------------------------------------------------------ casos chicos ------
def test_casos_borde():
    assert vc_bb([])[:2] == (0, set())                          # sin aristas: la raíz es hoja
    assert vc_bb([(0, 1)])[0] == 1
    assert vc_bb(list(itertools.combinations(range(6), 2)))[0] == 5          # K6: n - 1
    assert vc_bb([(0, 1), (2, 3), (4, 5)])[0] == 3                           # emparejamiento perfecto
    assert vc_bb([(0, i) for i in range(1, 8)])[0] == 1                      # estrella


def test_ejemplos_del_texto():
    K4 = list(itertools.combinations(range(4), 2))
    for nombre, nodos in (("cero", 15), ("emparejamiento", 9), ("LP", 7)):
        assert vc_bb(K4, COTAS[nombre])[2] == nodos
    C5 = ciclo(5)
    assert [vc_bb(C5, COTAS[n])[2] for n in ("cero", "emparejamiento", "LP")] == [17, 9, 9]


# ------------------------------------------------------- (a) las cotas son válidas
def test_a_ejemplos_de_cada_cota():
    P4_mal = [(1, 2), (0, 1), (2, 3)]                           # camino 0-1-2-3, mal ordenado
    assert cota_emparejamiento(P4_mal) == 1 and cota_lp(P4_mal) == 2 and optimo_bruto(P4_mal) == 2
    C5 = ciclo(5)
    assert (cota_emparejamiento(C5), cota_lp_fraccionaria(C5), cota_lp(C5), optimo_bruto(C5)) \
        == (2, Fraction(5, 2), 3, 3)
    K3 = [(0, 1), (1, 2), (0, 2)]
    assert (cota_emparejamiento(K3), cota_lp_fraccionaria(K3), optimo_bruto(K3)) == (1, Fraction(3, 2), 2)


def test_a_lema1_todo_emparejamiento_cabe_bajo_todo_cubrimiento():
    for n, E in grafos(1, 120, 8):
        tau = optimo_bruto(E)
        assert max(len(M) for M in todos_los_emparejamientos(E)) <= tau          # nu <= tau
        assert cota_emparejamiento(E) <= tau


def test_a_lp_es_cota_inferior_del_optimo():
    for n, E in grafos(2, 120, 8):
        if E:
            assert cota_lp_fraccionaria(E) <= optimo_bruto(E)
            assert cota_lp(E) <= optimo_bruto(E)                                  # techo incluido


def test_a_relajacion_vale_al_menos_cada_emparejamiento():
    """La afirmación pedida: para TODO emparejamiento M (no solo el maximal), LP >= |M|."""
    for n, E in grafos(3, 120, 8):
        if E:
            lp = cota_lp_fraccionaria(E)
            assert all(lp >= len(M) for M in todos_los_emparejamientos(E))
            assert cota_lp(E) >= cota_emparejamiento(E)                           # y por tanto la entera


def test_a_aislados_no_cambian_el_lp():
    """compactar es legítimo: la relajación con vértices aislados vale lo mismo."""
    for n, E in grafos(4, 80, 8):
        if E:
            completa = relajacion(n, E, [1] * n)[0]
            k, E2 = compactar(E)
            assert completa == relajacion(k, E2, [1] * k)[0]


# --------------------------------------------------------- (b) el algoritmo es exacto
def test_b_exacto_con_las_cuatro_cotas():
    for n, E in grafos(5, 250, 9):
        tau = optimo_bruto(E)
        for nombre, cota in COTAS.items():
            tam, C, nodos = vc_bb(E, cota)
            assert tam == tau, (nombre, E)
            assert C is not None and len(C) == tam and es_cubrimiento(C, E)       # y el conjunto es un cubrimiento
            assert nodos <= 2 ** (n + 1) - 1                                      # a lo sumo el árbol completo


def test_b_igual_a_cover_k_del_libro():
    for n, E in grafos(6, 100, 9):
        k_min = next(k for k in range(n + 1) if cover_k(E, k))
        assert vc_bb(E, cota_lp)[0] == vc_bb(E, cota_emparejamiento)[0] == k_min


def test_b_no_depende_del_orden_de_las_aristas():
    rng = random.Random(7)
    for n, E in grafos(7, 60, 9):
        tau = optimo_bruto(E)
        for _ in range(4):
            rng.shuffle(E)
            assert vc_bb(E, cota_emparejamiento)[0] == vc_bb(E, cota_lp)[0] == tau


def test_b_invariante_cada_poda_cumple_la_desigualdad():
    """En cada nodo podado, |S| + cota >= mejor_antes; en cada nodo abierto, <  (la regla es esa)."""
    for n, E in grafos(8, 80, 9):
        for cota in (cota_emparejamiento, cota_lp):
            reg = []
            vc_bb(E, cota, registro=reg)
            for x in reg:
                if x["estado"] == "poda":
                    assert len(x["S"]) + x["cota"] >= x["mejor_antes"]
                elif x["estado"] == "abre":
                    assert len(x["S"]) + x["cota"] < x["mejor_antes"]
                else:
                    assert not x["quedan"]


def test_b_cota_valida_en_cada_nodo_visitado():
    """El corazón de la demostración: en TODO nodo, |S| + cota <= min{|C| : C cubre, C ⊇ S}."""
    for n, E in grafos(9, 60, 8):
        for cota in (cota_emparejamiento, cota_lp):
            reg = []
            vc_bb(E, cota, registro=reg)
            for x in reg:
                if x["quedan"]:
                    assert x["cota"] <= optimo_bruto(x["quedan"])


def test_b_poda_estricta_tambien_es_exacta_pero_visita_mas():
    for n, E in grafos(10, 100, 9):
        a = vc_bb(E, cota_lp)
        b = vc_bb(E, cota_lp, estricto=True)
        assert a[0] == b[0] and b[2] >= a[2]


# ------------------------------------------- la cota más fuerte nunca visita más
def test_monotonia_de_nodos():
    """cota_A >= cota_B en todo nodo  =>  nodos(A) <= nodos(B)  (proposición del texto)."""
    mejoras_techo = 0
    for n, E in grafos(11, 300, 10):
        c = vc_bb(E, cota_cero)[2]
        m = vc_bb(E, cota_emparejamiento)[2]
        s = vc_bb(E, cota_lp_fraccionaria)[2]
        t = vc_bb(E, cota_lp)[2]
        assert t <= s <= m <= c
        mejoras_techo += t < s
    assert mejoras_techo > 0                          # el techo SÍ poda más (y no es un adorno)


# ---------------------------------------------------- errores plantados (§7) ------
def test_cotas_falsas_dan_respuestas_malas():
    errores = {"aristas": 0, "doble": 0, "emparejamiento": 0, "LP": 0}
    for n, E in grafos(12, 600, 8):
        if not E:
            continue
        tau = optimo_bruto(E)
        errores["aristas"] += vc_bb(E, cota_mala_aristas)[0] != tau
        errores["doble"] += vc_bb(E, cota_mala_doble)[0] != tau
        errores["emparejamiento"] += vc_bb(E, cota_emparejamiento)[0] != tau
        errores["LP"] += vc_bb(E, cota_lp)[0] != tau
    assert errores["aristas"] > 0 and errores["doble"] > 0
    assert errores["emparejamiento"] == 0 and errores["LP"] == 0
    return errores


def test_contraejemplo_minimo_de_la_cota_mala():
    """Un grafo chico donde |E'| como «cota» devuelve más que el óptimo."""
    malos = []
    for n in range(3, 6):
        for E in itertools.chain.from_iterable(
                itertools.combinations(list(itertools.combinations(range(n), 2)), m) for m in range(2, 7)):
            E = list(E)
            if vc_bb(E, cota_mala_aristas)[0] != optimo_bruto(E):
                malos.append((len(E), E))
    assert malos
    assert min(malos)[0] <= 4


# --------------------------------------------------------- (c) la familia P4 ------
def copias_p4(c):
    med = [(4 * i + 1, 4 * i + 2) for i in range(c)]
    ext = [(4 * i, 4 * i + 1) for i in range(c)] + [(4 * i + 2, 4 * i + 3) for i in range(c)]
    return med + ext


def test_familia_p4_formulas_de_nodos():
    for c in range(2, 9):
        E = copias_p4(c)
        assert cota_emparejamiento(E) == c            # el emparejamiento maximal toma solo la arista del medio
        assert cota_lp(E) == 2 * c                    # el LP es exacto (cada copia es un P4: LP = 2)
        assert vc_bb(E, cota_lp)[0] == 2 * c
        assert vc_bb(E, cota_emparejamiento)[2] == 2 ** (c + 1) + 2 * c - 1
        assert vc_bb(E, cota_lp)[2] == 4 * c + 1
        if c <= 7:
            assert vc_bb(E, cota_cero)[2] == 2 ** (2 * c + 1) - 1


def test_empates_poda_estricta_pierde_todo_el_ahorro_en_p4():
    """Con «>» en lugar de «>=» las dos cotas visitan el árbol COMPLETO de la familia P4
    (todas las ramas empatan con el óptimo y solo «>=» las poda)."""
    for c in range(2, 8):
        E = copias_p4(c)
        completo = 2 ** (2 * c + 1) - 1
        assert vc_bb(E, cota_cero)[2] == completo
        assert vc_bb(E, cota_emparejamiento, estricto=True)[2] == completo
        assert vc_bb(E, cota_lp, estricto=True)[2] == completo
        assert vc_bb(E, cota_lp, estricto=True)[0] == 2 * c


# ------------------------------------------------------ datos de los experimentos
def test_datos_medidos_coinciden_con_la_teoria():
    ruta = os.path.join(AQUI, "datos_08.json")
    if not os.path.exists(ruta):
        return
    datos = json.load(open(ruta))
    for clave, cel in datos.items():
        r = cel["resultados"]
        if "emparejamiento" in r and "LP" in r:
            assert all(l <= m for l, m in zip(r["LP"]["nodos"], r["emparejamiento"]["nodos"])), clave
        if "cero" in r:
            assert all(m <= c for m, c in zip(r["emparejamiento"]["nodos"], r["cero"]["nodos"])), clave
        if "LP sin techo" in r:
            assert all(t <= s for t, s in zip(r["LP"]["nodos"], r["LP sin techo"]["nodos"])), clave


if __name__ == "__main__":
    pruebas = [(nombre, f) for nombre, f in sorted(globals().items())
               if nombre.startswith("test_") and callable(f)]
    for nombre, f in pruebas:
        f()
        print(f"ok  {nombre}")
    print(f"\n{len(pruebas)} pruebas, todas pasan")
    print("errores de las cotas falsas sobre 600 grafos:", test_cotas_falsas_dan_respuestas_malas())
