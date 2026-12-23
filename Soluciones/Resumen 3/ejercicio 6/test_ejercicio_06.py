"""
Casos de prueba del ejercicio 6.  `python3 test_ejercicio_06.py`  (o `pytest test_ejercicio_06.py`).
Cada prueba dice qué afirmación de ejercicio-06.md respalda. Todas las comparaciones con 3/2 son
exactas: se compara 2*costo con 3*optimo (enteros).
"""
import itertools
import random
from collections import Counter

from ejercicio_06 import (
    INSTANCIA_SIN_EMPATES, arboles_minimos, atajos, bateria, camino_minimo, christofides,
    christofides_pasos, cierre, circuitos_eulerianos, costo, costo_paseo, euleriano,
    es_metrica, es_paseo_cerrado_que_visita_todo, expandir_a_paseo, held_karp,
    instancia_al_azar, instancia_principal, matriz, optimo_paseo, optimo_recorrido,
    optimo_recorrido_bruto, pesos_del_arbol, primeras_apariciones, propuesta_paseo,
    propuesta_recorrido, recorrido_canonico, todas_las_corridas)

D_PRINCIPAL = [[0, 1, 1, 1], [1, 0, 1, 1], [1, 1, 0, 2], [1, 1, 2, 0]]


def _caminos_simples(d, u, v):
    """Costo mínimo entre u y v sobre todos los caminos simples (oráculo de d*, n <= 6)."""
    n, mejor = len(d), None
    otros = [x for x in range(n) if x not in (u, v)]
    for k in range(len(otros) + 1):
        for medio in itertools.permutations(otros, k):
            camino = [u, *medio, v]
            c = sum(d[a][b] for a, b in zip(camino, camino[1:]))
            mejor = c if mejor is None or c < mejor else mejor
    return mejor


# ============================================================ (a) d* es métrica =======
def test_a_el_cierre_de_la_instancia_principal():
    d = instancia_principal()
    assert d == [[0, 1, 1, 1], [1, 0, 1, 1], [1, 1, 0, 10], [1, 1, 10, 0]]
    assert not es_metrica(d)                      # 10 > 1 + 1
    assert cierre(d) == D_PRINCIPAL and es_metrica(cierre(d))


def test_a_es_metrica_en_mil_matrices_al_azar():
    rng = random.Random(1)
    for _ in range(1000):
        n = rng.randint(2, 8)
        d = instancia_al_azar(rng, n, maximo=rng.choice([3, 10, 100, 1000]))
        D = cierre(d)
        assert es_metrica(D)                       # simétrica, positiva, triangular
        assert all(D[i][j] <= d[i][j] for i in range(n) for j in range(n))   # d* <= d


def test_a_el_cierre_coincide_con_la_definicion_por_caminos_simples():
    rng = random.Random(2)
    for _ in range(200):
        n = rng.randint(2, 6)
        d = instancia_al_azar(rng, n, maximo=20)
        D = cierre(d)
        for u, v in itertools.combinations(range(n), 2):
            assert D[u][v] == _caminos_simples(d, u, v)


def test_a_el_cierre_es_idempotente_y_no_cambia_una_metrica():
    rng = random.Random(3)
    for _ in range(300):
        n = rng.randint(2, 7)
        d = instancia_al_azar(rng, n, maximo=30)
        D = cierre(d)
        assert cierre(D) == D
        assert (D == d) == es_metrica(d)           # d* = d  <=>  d ya es métrica
    # métricas de verdad (distancia de Manhattan entre puntos enteros): el cierre no cambia nada
    for _ in range(100):
        P = [(rng.randint(0, 30), rng.randint(0, 30)) for _ in range(rng.randint(2, 7))]
        d = [[abs(a[0] - b[0]) + abs(a[1] - b[1]) for b in P] for a in P]
        if all(d[i][j] > 0 for i in range(len(P)) for j in range(len(P)) if i != j):
            assert cierre(d) == d


def test_a_camino_minimo_reconstruye_un_camino_del_costo_justo():
    rng = random.Random(4)
    for _ in range(200):
        n = rng.randint(2, 8)
        d = instancia_al_azar(rng, n)
        D = cierre(d)
        for u, v in itertools.permutations(range(n), 2):
            c = camino_minimo(d, D, u, v)
            assert c[0] == u and c[-1] == v and len(set(c)) == len(c)      # simple
            assert sum(d[a][b] for a, b in zip(c, c[1:])) == D[u][v]


# ============================================== (b) el paso que falla, y el contraejemplo =======
def test_b_la_instancia_y_sus_optimos():
    d = instancia_principal()
    D = cierre(d)
    # los tres recorridos de K4 y su costo con d
    costos = {t: costo(d, list(t)) for t in [(0, 1, 2, 3), (0, 1, 3, 2), (0, 2, 1, 3)]}
    assert costos == {(0, 1, 2, 3): 13, (0, 1, 3, 2): 13, (0, 2, 1, 3): 4}
    assert optimo_recorrido(d) == optimo_recorrido_bruto(d) == 4
    assert optimo_recorrido(D) == optimo_recorrido_bruto(D) == 4


def test_b_la_ejecucion_a_mano_del_texto():
    """árbol = camino 2-0-1-3; impares {2,3}; emparejamiento {(2,3)}; circuito 2,0,1,3,2."""
    d = instancia_principal()
    D = cierre(d)
    T = ((0, 2), (0, 1), (1, 3))
    assert pesos_del_arbol(D, T) == 3 == min(pesos_del_arbol(D, t) for t in arboles_minimos(D))
    assert tuple(sorted(tuple(sorted(e)) for e in T)) in [tuple(sorted(t)) for t in arboles_minimos(D)]
    grado = Counter(x for e in T for x in e)
    impares = sorted(v for v in range(4) if grado[v] % 2)
    assert impares == [2, 3]
    assert D[2][3] == 2                                            # el único emparejamiento
    circuito = [2, 0, 1, 3, 2]
    assert circuito in [list(c) for c in circuitos_eulerianos(list(T) + [(2, 3)])]
    gira = atajos(circuito)
    assert gira == [2, 0, 1, 3]
    assert costo(D, gira) == 5 <= 6 == 3 * optimo_recorrido(D) // 2        # la garantía vale en d*
    assert costo(d, gira) == 13 and 2 * costo(d, gira) > 3 * optimo_recorrido(d)   # y se rompe en d


def test_b_todas_las_ejecuciones_posibles():
    d = instancia_principal()
    D = cierre(d)
    corridas = todas_las_corridas(D)
    assert len(arboles_minimos(D)) == 8
    assert len(corridas) == 88
    assert Counter(costo(d, c[3]) for c in corridas) == {4: 52, 13: 36}
    assert Counter(costo(D, c[3]) for c in corridas) == {4: 52, 5: 36}      # con d*: siempre <= 6
    # hay exactamente tres recorridos posibles (K4): uno óptimo y dos que usan el par caro
    por_recorrido = Counter((recorrido_canonico(c[3]), costo(d, c[3])) for c in corridas)
    assert por_recorrido == {((0, 2, 1, 3), 4): 52, ((0, 1, 3, 2), 13): 18, ((0, 1, 2, 3), 13): 18}
    # el costo 13 aparece exactamente cuando 2 y 3 quedan consecutivos en el recorrido
    for c in corridas:
        g = list(c[3])
        consecutivos = abs(g.index(2) - g.index(3)) in (1, 3)
        assert (costo(d, g) == 13) == consecutivos
    # de los 10 pares (árbol, emparejamiento) posibles: 2 fallan siempre, 4 aciertan siempre, 4 dependen del circuito
    por_par = {}
    for T, M, c, g in corridas:
        por_par.setdefault((tuple(sorted(T)), M), set()).add(costo(d, g))
    assert len(por_par) == 10
    assert Counter(tuple(sorted(v)) for v in por_par.values()) == {(13,): 2, (4,): 4, (4, 13): 4}


def test_b_el_codigo_del_libro_falla_solo_con_la_instancia_principal():
    """Sin elegir nada: prim, emparejamiento_minimo y euleriano del libro devuelven un recorrido
    de costo 13. El circuito 0,3,0,2,1,0 muestra el atajo 3 -> 0 -> 2 sustituido por 3 -> 2."""
    d = instancia_principal()
    D = cierre(d)
    gira, T, I, M = christofides_pasos(D)
    assert T == [(0, 1), (0, 2), (0, 3)] and I == [0, 1, 2, 3] and M == ((1, 2), (0, 3))
    assert euleriano(4, T + list(M)) == [0, 3, 0, 2, 1, 0]
    assert gira == [0, 3, 2, 1]
    assert costo(D, gira) == 5 and costo(d, gira) == 13
    assert d[3][0] + d[0][2] == 2 and d[3][2] == 10                  # el atajo 3->0->2 por 3->2 alarga: 2 -> 10
    assert propuesta_recorrido(d) == gira
    # el resultado depende de los empates (de cómo se numeran las ciudades), no solo de los datos:
    d2 = matriz(4, {(0, 1): 10})
    assert costo(d2, propuesta_recorrido(d2)) == 4


def test_b_sin_empates_el_fallo_sigue_y_esta_forzado():
    d = INSTANCIA_SIN_EMPATES
    D = cierre(d)
    assert D == [[0, 10, 10, 11], [10, 0, 11, 10], [10, 11, 0, 21], [11, 10, 21, 0]]
    assert not es_metrica(d) and es_metrica(D)
    assert len(arboles_minimos(D)) == 1                            # árbol mínimo único
    corridas = todas_las_corridas(D)
    assert {c[1] for c in corridas} == {((2, 3),)}                 # emparejamiento único
    assert {recorrido_canonico(c[3]) for c in corridas} == {(0, 1, 3, 2)}   # un solo recorrido
    g = [0, 2, 3, 1]
    assert costo(d, g) == 130 and costo(D, g) == 51
    assert optimo_recorrido(d) == optimo_recorrido_bruto(d) == 42
    assert optimo_recorrido(D) == 42
    assert 2 * 51 <= 3 * 42                                        # la garantía de Christofides vale en d*
    assert 2 * 130 > 3 * 42                                        # y el recorrido paga 130 > 63 en d
    assert christofides(D) == g and propuesta_recorrido(d) == g


def test_b_la_razon_no_esta_acotada_en_cuatro_ciudades():
    """Con d(2,3) = M, la peor ejecución cuesta M + 3 y el óptimo 4: razón (M+3)/4."""
    for M in range(2, 41):
        d = instancia_principal(M)
        D = cierre(d)
        peor = max(costo(d, c[3]) for c in todas_las_corridas(D))
        assert peor == M + 3 and optimo_recorrido(d) == 4
        assert (2 * peor > 3 * 4) == (M >= 4)                      # supera 3/2 exactamente desde M = 4
    d = instancia_principal(10 ** 6)
    assert max(costo(d, c[3]) for c in todas_las_corridas(cierre(d))) == 10 ** 6 + 3   # sin cota


def test_b_la_cadena_de_desigualdades_del_argumento():
    """Las tres cosas que el argumento mezcla, en 2000 instancias al azar: (i) la garantía de
    Christofides vale con d*; (ii) OPT(d*) <= OPT(d); (iii) pero costo con d >= costo con d*,
    que es la desigualdad al revés de la que hacía falta."""
    rng = random.Random(5)
    estrictas = 0
    for _ in range(2000):
        n = rng.randint(4, 7)
        d = instancia_al_azar(rng, n)
        D = cierre(d)
        g = christofides(D)
        assert 2 * costo(D, g) <= 3 * optimo_recorrido(D)          # (i)
        assert optimo_recorrido(D) <= optimo_recorrido(d)          # (ii)
        assert costo(d, g) >= costo(D, g)                          # (iii)
        estrictas += costo(d, g) > costo(D, g)
    assert estrictas > 500                                         # no es un caso de borde


def test_b_frecuencia_del_fallo_en_instancias_al_azar():
    esperado = {5: (13, 1.936), 6: (16, 2.161), 7: (43, 2.213), 8: (59, 2.52)}
    for n, (mal, peor) in esperado.items():
        b = bateria(n)
        assert (b["mal"], round(b["peor"], 3)) == (mal, peor), b


def test_b_el_fallo_en_las_instancias_del_teorema_1():
    """El cubo es hamiltoniano (óptimo 8 = n). Con alfa = 3/2 la reducción del teorema 1 pone
    d = 1 en aristas y c = n/2 + 2 = 6 en las demás. La propuesta devuelve 13 > 12 = (3/2)*8: diría
    «no es hamiltoniano», y se equivoca."""
    n = 8
    aristas = [(u, u ^ b) for u in range(8) for b in (1, 2, 4) if u < u ^ b]
    E = {frozenset(e) for e in aristas}
    d = [[0 if i == j else 1 if frozenset((i, j)) in E else 6 for j in range(n)] for i in range(n)]
    assert optimo_recorrido(d) == 8
    assert costo(d, propuesta_recorrido(d)) == 13 and 2 * 13 > 3 * 8


# ======================================================= (c) el paseo cerrado =======
def test_c_lema_a_un_paseo_se_convierte_en_recorrido_sin_costar_mas_en_d_estrella():
    """Para todo paseo cerrado W que visita todo: las primeras apariciones R cumplen
    costo_{d*}(R) <= costo_d(W). (No se usa la métrica de d, solo la definición de d*.)"""
    rng = random.Random(6)
    for _ in range(500):
        n = rng.randint(3, 7)
        d = instancia_al_azar(rng, n)
        D = cierre(d)
        w = [0]
        pendientes = set(range(1, n))
        while pendientes or w[-1] != 0:                            # un paseo cerrado al azar que visita todo
            if not pendientes:
                w.append(0)
                break
            v = rng.choice([x for x in range(n) if x != w[-1]])
            w.append(v)
            pendientes.discard(v)
        assert es_paseo_cerrado_que_visita_todo(n, w)
        R = primeras_apariciones(w)
        assert sorted(R) == list(range(n))
        assert costo(D, R) <= costo_paseo(d, w)


def test_c_lema_b_un_recorrido_de_d_estrella_se_expande_a_un_paseo_del_mismo_costo():
    rng = random.Random(7)
    for _ in range(500):
        n = rng.randint(3, 8)
        d = instancia_al_azar(rng, n)
        D = cierre(d)
        R = list(range(n))
        rng.shuffle(R)
        w = expandir_a_paseo(d, D, R)
        assert es_paseo_cerrado_que_visita_todo(n, w)
        assert costo_paseo(d, w) == costo(D, R)
        assert len(w) - 1 <= n * (n - 1)                           # a lo sumo n tramos de a lo sumo n-1 pasos


def test_c_el_mejor_paseo_cuesta_lo_que_el_mejor_recorrido_en_d_estrella():
    rng = random.Random(8)
    for _ in range(300):
        n = rng.randint(3, 8)
        d = instancia_al_azar(rng, n)
        D = cierre(d)
        assert optimo_paseo(d) == held_karp(D)
        if n <= 7:
            assert optimo_paseo(d) == optimo_recorrido_bruto(D)


def test_c_la_propuesta_con_paseo_tiene_razon_tres_medios():
    rng = random.Random(9)
    peor = 0
    for _ in range(600):
        n = rng.randint(4, 9)
        d = instancia_al_azar(rng, n, maximo=rng.choice([5, 20, 100]))
        D = cierre(d)
        w = propuesta_paseo(d)
        assert es_paseo_cerrado_que_visita_todo(n, w)
        assert costo_paseo(d, w) == costo(D, christofides(D))
        assert 2 * costo_paseo(d, w) <= 3 * optimo_paseo(d)
        peor = max(peor, costo_paseo(d, w) / optimo_paseo(d))
    assert peor < 1.5


def test_c_exhaustivo_en_cuatro_ciudades_con_todos_los_empates():
    """Las 4096 matrices de K4 con distancias en {1,2,3,10} y TODAS las ejecuciones permitidas:
    el paseo cumple 3/2 siempre; el recorrido de la propuesta lo viola en algunas, y solo en
    matrices que NO son métricas (si d es métrica, d* = d y vale el teorema 5)."""
    from fractions import Fraction
    pares = list(itertools.combinations(range(4), 2))
    no_metricas = corridas_total = viola_recorrido = viola_paseo = instancias_malas = 0
    metricas_malas = 0
    peor_recorrido = peor_paseo = Fraction(0)
    for w in itertools.product([1, 2, 3, 10], repeat=6):
        d = matriz(4, dict(zip(pares, w)))
        D = cierre(d)
        no_metricas += not es_metrica(d)
        opt_r, opt_w = optimo_recorrido(d), optimo_paseo(d)
        assert opt_w == optimo_recorrido(D)
        mala = False
        for T, M, c, g in todas_las_corridas(D):
            corridas_total += 1
            if 2 * costo(d, g) > 3 * opt_r:
                viola_recorrido += 1
                mala = True
            paseo = expandir_a_paseo(d, D, list(g))
            viola_paseo += 2 * costo_paseo(d, paseo) > 3 * opt_w
            peor_recorrido = max(peor_recorrido, Fraction(costo(d, g), opt_r))
            peor_paseo = max(peor_paseo, Fraction(costo_paseo(d, paseo), opt_w))
        instancias_malas += mala
        metricas_malas += mala and es_metrica(d)
    assert no_metricas == 3472 and corridas_total == 88728
    assert viola_paseo == 0 and peor_paseo == Fraction(5, 4)
    assert viola_recorrido == 13128 and instancias_malas == 984 and metricas_malas == 0
    assert peor_recorrido == Fraction(13, 4)            # la instancia principal es la peor de la grilla


def test_c_ejemplo_numerico_del_texto():
    d = instancia_principal()
    D = cierre(d)
    R = [2, 0, 1, 3]
    w = expandir_a_paseo(d, D, R)
    assert w == [2, 0, 1, 3, 0, 2]                                 # la ciudad 0 se visita dos veces
    assert costo_paseo(d, w) == 5 == costo(D, R)
    assert optimo_paseo(d) == 4 and 2 * 5 <= 3 * 4
    # los atajos alargan con d y no con d*: la lista de primeras apariciones es R
    assert primeras_apariciones(w) == R
    assert costo(d, R) == 13 > costo_paseo(d, w) == 5 and costo(D, R) <= costo_paseo(d, w)
    # y el paseo de la propuesta con el código del libro
    w2 = propuesta_paseo(d)
    assert w2 == [0, 3, 0, 2, 1, 0] and costo_paseo(d, w2) == 5


def test_c_con_paseos_las_instancias_del_teorema_1_ya_no_separan():
    """Con paseos, el óptimo de la entrada del teorema 1 de un grafo conexo queda entre n y 2(n-1):
    no hay hueco que decida «hamiltoniano». El cubo da 8; Petersen da 11 (el recorrido cuesta 21)."""
    cubo = (8, [(u, u ^ b) for u in range(8) for b in (1, 2, 4) if u < u ^ b])
    petersen = (10, [(i, (i + 1) % 5) for i in range(5)] + [(i, i + 5) for i in range(5)]
                + [(5 + i, 5 + (i + 2) % 5) for i in range(5)])
    for (n, aristas), c, opt_recorrido, opt_paseo in ((cubo, 10, 8, 8), (petersen, 12, 21, 11)):
        E = {frozenset(e) for e in aristas}
        d = [[0 if i == j else 1 if frozenset((i, j)) in E else c for j in range(n)] for i in range(n)]
        assert held_karp(d) == opt_recorrido
        assert optimo_paseo(d) == opt_paseo
        assert n <= optimo_paseo(d) <= 2 * (n - 1)


def test_c_baterias_del_texto():
    esperado = {5: 1.144, 6: 1.17, 7: 1.207, 8: 1.174}            # peor razón del paseo
    for n, peor in esperado.items():
        b = bateria(n)
        assert round(b["peor_paseo"], 3) == peor and b["peor_paseo"] <= 1.5


if __name__ == "__main__":
    pruebas = [(nombre, f) for nombre, f in sorted(globals().items())
               if nombre.startswith("test_") and callable(f)]
    for nombre, f in pruebas:
        f()
        print(f"ok  {nombre}")
    print(f"\n{len(pruebas)} pruebas, todas pasan")
