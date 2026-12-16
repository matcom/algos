"""
Casos de prueba del ejercicio 3.  `python3 test_ejercicio_03.py` (o `pytest test_ejercicio_03.py`).
Cada prueba dice qué afirmación de ejercicio-03.md respalda.
"""
import itertools
import random
from fractions import Fraction

from ejercicio_01 import cubrimiento_emparejamiento, cubrimiento_optimo, es_cubrimiento, es_independiente
from ejercicio_03 import (alfa, bipartito_completo, bipartito_mas_aislado, camino, clique_maximo,
                          complemento, emparejamiento_maximo, emparejamientos_maximales,
                          garantia_a_posteriori, grafo_al_azar, independiente_por_cubrimiento, mezcla,
                          orden_que_produce, p3_disjuntos, perfecto, tau, todos_los_grafos)


def _azar(semilla, cuantos, n_max, densidades=(0.15, 0.3, 0.5, 0.7)):
    rng = random.Random(semilla)
    for _ in range(cuantos):
        n = rng.randint(1, n_max)
        yield n, grafo_al_azar(n, rng.choice(densidades), rng)


# ============================================================ (a) independiente ===
def test_a_sale_independiente_y_complemento_de_cubrimiento():
    for n, E in _azar(1, 3000, 12):
        S, C, M = independiente_por_cubrimiento(n, E)
        assert es_independiente(S, E)                       # lo que se demuestra en (a)
        assert es_cubrimiento(C, E)                         # paso 1 de la prueba
        assert S | C == set(range(n)) and not (S & C)       # S = V - C, partición
        assert len(S) == n - 2 * len(M)                     # |C| = 2|M|


def test_a_vacio_es_independiente():
    """El conjunto vacío cuenta como independiente: no hay aristas con extremos en él."""
    assert es_independiente(set(), [(0, 1)])
    S, _, _ = independiente_por_cubrimiento(*perfecto(4))
    assert S == set() and es_independiente(S, perfecto(4)[1])


def test_a_prueba_directa_por_contradiccion():
    """Si u,v en S=V-C fueran adyacentes, al examinar {u,v} ninguno estaba en C (C solo
    crece y al final ninguno está), así que el algoritmo los habría metido: contradicción.
    Aquí se comprueba el hecho clave: toda arista termina con algún extremo en C."""
    for n, E in _azar(2, 1500, 10):
        _, C, _ = independiente_por_cubrimiento(n, E)
        assert all(u in C or v in C for u, v in E)


def test_a_con_vertices_aislados():
    """Los aislados nunca entran a C, así que siempre quedan en S (y son parte de todo óptimo)."""
    n, E = mezcla(2, 1, 4)
    S, C, _ = independiente_por_cubrimiento(n, E)
    aislados = set(range(n)) - {x for e in E for x in e}
    assert len(aislados) == 4 and aislados <= S


def test_a_salidas_posibles_son_los_emparejamientos_maximales():
    """Sobre TODOS los órdenes (permutaciones) de grafos de hasta 6 aristas, el M que sale es
    siempre un emparejamiento maximal, y todo maximal sale con algún orden."""
    for n in range(1, 6):
        for E in todos_los_grafos(n):
            if len(E) > 6:
                continue
            salidas = {frozenset(cubrimiento_emparejamiento(list(p))[1]) for p in itertools.permutations(E)}
            assert salidas == emparejamientos_maximales(E)


def test_a_orden_que_produce_cualquier_maximal():
    for n, E in _azar(3, 200, 8, (0.2, 0.4)):
        for M in emparejamientos_maximales(E):
            C, M2 = cubrimiento_emparejamiento(orden_que_produce(M, E))
            assert frozenset(M2) == M and len(C) == 2 * len(M)


def test_a_lema5_exhaustivo_n_hasta_5():
    """Lema 5 para TODO subconjunto de TODO grafo con n <= 5, y tau + alfa = n con la fuerza
    bruta del libro (no con nuestra DP)."""
    for n in range(1, 6):
        V = set(range(n))
        for E in todos_los_grafos(n):
            for t in range(n + 1):
                for S in map(set, itertools.combinations(range(n), t)):
                    assert es_independiente(S, E) == es_cubrimiento(V - S, E)
            assert alfa(n, E) + cubrimiento_optimo(n, E) == n == alfa(n, E) + tau(n, E)


# ============================================================== (b) familias ===
def test_b_perfecto_devuelve_vacio_y_alfa_es_n_medios():
    for n in range(2, 41, 2):
        nn, E = perfecto(n)
        S, C, M = independiente_por_cubrimiento(nn, E)
        assert S == set() and C == set(range(n)) and len(M) == n // 2
        if n <= 16:
            assert alfa(nn, E) == n // 2


def test_b_perfecto_cualquier_orden():
    """Con n/2 aristas disjuntas todas quedan descubiertas, en el orden que sea."""
    rng = random.Random(4)
    for n in (2, 4, 6, 10, 20):
        nn, E = perfecto(n)
        for _ in range(50):
            rng.shuffle(E)
            assert independiente_por_cubrimiento(nn, E)[0] == set()


def test_b_bipartito_completo_todos_los_maximales_son_perfectos():
    """En K_{m,m} TODO emparejamiento maximal tiene m aristas: sale C = V con cualquier orden."""
    for m in range(1, 5):
        n, E = bipartito_completo(m)
        maximales = emparejamientos_maximales(E)
        assert maximales and all(len(M) == m for M in maximales)
    # además, órdenes al azar para m hasta 8 y todas las permutaciones para m <= 2
    rng = random.Random(5)
    for m in range(1, 9):
        n, E = bipartito_completo(m)
        for _ in range(40):
            rng.shuffle(E)
            assert independiente_por_cubrimiento(n, E)[0] == set()
    for m in (1, 2):
        n, E = bipartito_completo(m)
        assert all(independiente_por_cubrimiento(n, list(p))[0] == set() for p in itertools.permutations(E))


def test_b_bipartito_completo_alfa_es_m():
    for m in range(1, 7):
        n, E = bipartito_completo(m)
        assert alfa(n, E) == m == n // 2
        assert es_independiente(range(m), E)                # un lado entero es independiente


def test_b_ninguna_constante_funciona():
    """Definición del cap. 21, §1 para maximizar: v(A(I)) >= c * OPT(I) con c constante > 0.
    En la familia v = 0 y OPT = n/2, así que 0 >= c * n/2 es falso para todo c > 0."""
    for c in (Fraction(1), Fraction(1, 2), Fraction(1, 1000), Fraction(1, 10 ** 9)):
        for n in range(2, 21, 2):
            nn, E = perfecto(n)
            S, _, _ = independiente_por_cubrimiento(nn, E)
            assert not (len(S) >= c * (n // 2))


def test_b_arreglar_el_vacio_no_basta():
    """K_{m,m} más un vértice aislado w: sale {w} (no vacío), pero alfa = m + 1."""
    for m in range(1, 7):
        n, E = bipartito_mas_aislado(m)
        S, _, _ = independiente_por_cubrimiento(n, E)
        assert S == {2 * m} and alfa(n, E) == m + 1
        assert Fraction(len(S), alfa(n, E)) == Fraction(1, m + 1)


def test_b_el_camino_depende_del_orden():
    """P6 en orden natural devuelve vacío; con otro orden sale un independiente de 2."""
    n, E = camino(6)
    assert independiente_por_cubrimiento(n, E)[0] == set()
    assert independiente_por_cubrimiento(n, [(1, 2), (3, 4), (4, 5), (0, 1), (2, 3)])[0] == {0, 5}
    assert alfa(n, E) == 3


# ======================================================== (c) tau <= n/3 ===
def test_c_cota_dura_exhaustiva_n_hasta_5():
    """Para TODO grafo con n <= 5 y TODA salida posible (todos los maximales):
         |S| >= n - 2 tau,   y si tau <= n/3 entonces 2|S| >= alfa."""
    for n in range(1, 6):
        for E in todos_los_grafos(n):
            a, t = alfa(n, E), tau(n, E)
            for M in emparejamientos_maximales(E):
                S, C, _ = independiente_por_cubrimiento(n, orden_que_produce(M, E))
                assert len(C) == 2 * len(M) and len(M) <= t          # lema 1
                assert len(S) >= n - 2 * t
                if 3 * t <= n:
                    assert 2 * len(S) >= a


def test_c_al_azar_n_hasta_9():
    for n, E in _azar(6, 1500, 9):
        a, t = alfa(n, E), tau(n, E)
        for _ in range(6):
            rng = random.Random(len(E) * 31 + n)
            E2 = E[:]
            rng.shuffle(E2)
            S, C, M = independiente_por_cubrimiento(n, E2)
            assert len(S) >= n - 2 * t
            if 3 * t <= n:
                assert 2 * len(S) >= a


def test_c_certificado_a_posteriori():
    """Con solo su propio M, el algoritmo certifica |S|/alfa >= (n-2|M|)/(n-|M|); y si |M| <= n/3,
    la garantía 1/2 se cumple (hipótesis más débil que tau <= n/3, porque |M| <= tau)."""
    for n, E in _azar(7, 2000, 9):
        a = alfa(n, E)
        S, C, M = independiente_por_cubrimiento(n, E)
        g = garantia_a_posteriori(n, M)
        assert a <= n - len(M)                                    # cota superior calculable
        assert Fraction(len(S), a) >= g
        if 3 * len(M) <= n:
            assert g >= Fraction(1, 2) and 2 * len(S) >= a


def test_c_ajustada_p3_disjuntos_con_cualquier_orden():
    """t copias de P3: n = 3t, tau = t = n/3, alfa = 2t y SIEMPRE |S| = t = alfa/2."""
    rng = random.Random(8)
    for t in range(1, 5):
        n, E = p3_disjuntos(t)
        assert tau(n, E) == t and alfa(n, E) == 2 * t
        for _ in range(60):
            rng.shuffle(E)
            S, C, M = independiente_por_cubrimiento(n, E)
            assert len(S) == t and 2 * len(S) == alfa(n, E)
    for t in range(5, 30):                                  # sin DP, con la fórmula (tau <= t por el centro)
        n, E = p3_disjuntos(t)
        assert len(independiente_por_cubrimiento(n, E)[0]) == t


def test_c_ajustada_en_cada_c_con_mezclas():
    """a copias de P3, b de K2, i aislados: |S| = n - 2 tau EXACTO, para todo orden; el
    cociente |S|/alfa = (n-2tau)/(n-tau) toma todos los valores de la curva (figura 3)."""
    rng = random.Random(9)
    vistos = set()
    for a_, b_, i_ in itertools.product(range(0, 4), range(0, 4), range(0, 4)):
        n, E = mezcla(a_, b_, i_)
        if n == 0 or n > 15:
            continue
        t, al = a_ + b_, 2 * a_ + b_ + i_
        assert tau(n, E) == t and alfa(n, E) == al
        for _ in range(10):
            rng.shuffle(E)
            S, C, M = independiente_por_cubrimiento(n, E)
            assert len(S) == n - 2 * t == a_ + i_
            assert Fraction(len(S), al) == Fraction(n - 2 * t, n - t)
        vistos.add(Fraction(n - 2 * t, n - t))
    assert Fraction(1, 2) in vistos and Fraction(0) in vistos and Fraction(1) in vistos


def test_c_sin_la_hipotesis_falla():
    """P3 + K2: n = 5, tau = 2 > 5/3.  El algoritmo devuelve 1 vértice y alfa = 3: 2*1 < 3."""
    n, E = mezcla(1, 1, 0)
    S, _, _ = independiente_por_cubrimiento(n, E)
    assert tau(n, E) == 2 and 3 * tau(n, E) > n
    assert len(S) == 1 and alfa(n, E) == 3 and 2 * len(S) < alfa(n, E)


# ===================================================== (d) lo que conserva la reducción ===
def _decide_ind(n, E, k):
    return alfa(n, E) >= k


def _decide_cover(n, E, k):
    return k >= 0 and tau(n, E) <= k


def test_d_conserva_la_respuesta_teorema_6():
    """(G,k) -> (G, n-k): la respuesta se conserva, con k fuera de rango incluido."""
    for n, E in _azar(10, 400, 8):
        for k in range(-1, n + 3):
            assert _decide_ind(n, E, k) == _decide_cover(n, E, n - k)


def test_d_conserva_el_optimo_exacto():
    for n, E in _azar(11, 800, 9):
        assert alfa(n, E) == n - tau(n, E)


def test_d_conserva_el_error_absoluto():
    """Para CUALQUIER cubrimiento C (no solo los del algoritmo): alfa - |V-C| = |C| - tau."""
    rng = random.Random(12)
    for n, E in _azar(12, 800, 9):
        t, a = tau(n, E), alfa(n, E)
        for _ in range(5):
            C = {v for v in range(n) if rng.random() < 0.6}
            C |= {rng.choice(e) for e in E if e[0] not in C and e[1] not in C}   # completar a cubrimiento
            assert es_cubrimiento(C, E)
            assert a - (n - len(C)) == len(C) - t


def test_d_formula_de_la_razon():
    """Razón del independiente en función de la del cubrimiento:
           |S|/alfa = 1 - (r - 1) * tau/(n - tau),     r = |C|/tau."""
    comprobados = 0
    for n, E in _azar(13, 2500, 9):
        t, a = tau(n, E), alfa(n, E)
        if t == 0:
            continue
        S, C, M = independiente_por_cubrimiento(n, E)
        r = Fraction(len(C), t)
        assert Fraction(len(S), a) == 1 - (r - 1) * Fraction(t, n - t)
        comprobados += 1
    assert comprobados > 1000


def test_d_la_misma_razon_2_da_razones_distintas_al_otro_lado():
    """Tres grafos con |C|/tau = 2 exacto: la razón del independiente sale 0, 1/2 y casi 1."""
    casos = [bipartito_completo(3), p3_disjuntos(3), mezcla(1, 0, 20)]
    sal = []
    for n, E in casos:
        S, C, _ = independiente_por_cubrimiento(n, E)
        t = n - alfa(n, E) if n <= 16 else 1
        assert Fraction(len(C), t) == 2
        sal.append(Fraction(len(S), n - t))
    assert sal[0] == 0 and sal[1] == Fraction(1, 2) and sal[2] == Fraction(21, 22)


def test_d_complemento_si_conserva_el_valor():
    """Contraste: la reducción CLIQUE <-> INDEPENDIENTE del cap. 16, §9 (complemento) lleva
    cada solución a una del MISMO tamaño: alfa(G) = omega(complemento de G), y por eso sí
    conserva la razón."""
    for n, E in _azar(14, 300, 8):
        n2, E2 = complemento(n, E)
        assert clique_maximo(n2, E2) == alfa(n, E)


def test_d_el_parametro_no_se_conserva():
    """(G,k) -> (G,n-k): con k fijo y n creciente, el parámetro de la imagen crece con n."""
    for k in (1, 2, 3):
        assert [n - k for n in (10, 100, 1000)] == [10 - k, 100 - k, 1000 - k]
    # y en el sentido contrario: un star (tau = 1) da un independiente de n - 1
    n, E = 30, [(0, i) for i in range(1, 30)]
    assert tau(16, [(0, i) for i in range(1, 16)]) == 1
    assert len(independiente_por_cubrimiento(n, E)[0]) == n - 2


# ============================================================ extras ===
def test_peor_orden_es_n_menos_2_nu():
    """|S| mínimo sobre todos los órdenes = n - 2 nu(G); el máximo, n - 2 (menor maximal)."""
    for n, E in _azar(15, 300, 8, (0.2, 0.4)):
        tams = [len(M) for M in emparejamientos_maximales(E)]
        assert max(tams) == emparejamiento_maximo(n, E)
        assert min(len(independiente_por_cubrimiento(n, orden_que_produce(M, E))[0])
                   for M in emparejamientos_maximales(E)) == n - 2 * max(tams)


if __name__ == "__main__":
    pruebas = [(nombre, f) for nombre, f in sorted(globals().items())
               if nombre.startswith("test_") and callable(f)]
    for nombre, f in pruebas:
        f()
        print(f"ok  {nombre}")
    print(f"\n{len(pruebas)} pruebas, todas pasan")
