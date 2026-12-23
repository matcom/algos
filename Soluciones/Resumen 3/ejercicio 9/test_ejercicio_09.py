"""
Casos de prueba del ejercicio 9.  `python3 test_ejercicio_09.py`  (o `pytest test_ejercicio_09.py`).
Cada prueba dice qué afirmación de ejercicio-09.md respalda.
"""
import itertools
import json
import math
import os
import random
import statistics as st

from ejercicio_09 import (ALFA, a_enteros, a_independiente, a_independiente_por_literal,
                          a_independiente_sin_triangulos, aristas_de_conflicto, asignacion,
                          cota_teorema7, cumple, decidir, formula_con_rng, independiente,
                          independiente_bruta, independiente_max, satisfacible,
                          satisfacible_contando, tabla_C)

AQUI = os.path.dirname(os.path.abspath(__file__))
PHI1 = [[1, -2, 3], [-1, 2, 3], [-1, -2, -3]]           # la fórmula del cap. 18, §2


def todas_sobre_tres():
    """Las 255 fórmulas no vacías sin cláusulas repetidas sobre x1, x2, x3 (batería del cap. 18)."""
    patrones = [[s * 1, t * 2, u * 3] for s, t, u in itertools.product((1, -1), repeat=3)]
    return [[list(c) for c in sub] for r in range(1, 9) for sub in itertools.combinations(patrones, r)]


def insatisfacible(rng, n, extra):
    """Las 8 cláusulas sobre tres variables elegidas (cada asignación de ellas falsa una) más ruido."""
    x, y, z = rng.sample(range(1, n + 1), 3)
    phi = [[s * x, t * y, u * z] for s, t, u in itertools.product((1, -1), repeat=3)]
    phi += formula_con_rng(rng, n, extra)
    rng.shuffle(phi)
    return phi


def planteada(rng, n, m):
    """Fórmula satisfacible por construcción: cada cláusula se acepta solo si cumple una asignación fija."""
    a = {x: rng.random() < 0.5 for x in range(1, n + 1)}
    phi = []
    while len(phi) < m:
        c = formula_con_rng(rng, n, 1)[0]
        if cumple([c], a):
            phi.append(c)
    return phi


# ------------------------------------------------------------- la reducción ---------
def test_phi1_coincide_con_el_libro():
    r = decidir(PHI1)
    assert (r["N"], r["E"], r["m"]) == (9, 15, 3)               # 9 de triángulo + 6 de conflicto
    assert r["alfa"] == 3 and r["sat"] is True


def test_tamano_del_grafo():
    """N = 3m y |E| = 3m + sum_x (apariciones de x)(apariciones de ¬x): lo que usa el §1 y el §4."""
    rng = random.Random(1)
    for _ in range(400):
        n = rng.randint(3, 6)
        m = rng.randint(0, 5 * n)
        phi = formula_con_rng(rng, n, m)
        V, E, k = a_independiente(phi)
        assert len(V) == 3 * m and k == m
        assert len(E) == 3 * m + aristas_de_conflicto(phi)


def test_numeracion_de_vertices():
    V, E, _ = a_independiente(PHI1)
    N, aristas = a_enteros(V, E)
    assert N == 9 and all(0 <= a < b < 9 or 0 <= b < a < 9 for a, b in aristas)
    assert [(j, i) for j in range(3) for i in range(3)] == V       # el vértice (j, i) es el 3j + i


def test_alfa_nunca_pasa_de_m():
    """Un triángulo aporta a lo sumo un vértice a un independiente: alfa <= m, siempre."""
    rng = random.Random(2)
    for _ in range(300):
        n = rng.randint(3, 6)
        phi = formula_con_rng(rng, n, rng.randint(1, 4 * n))
        assert decidir(phi)["alfa"] <= len(phi)


def test_casos_borde():
    assert decidir([])["sat"] is True and decidir([])["llamadas"] == 1      # m = 0: grafo vacío
    r = decidir([[1, 2, 3]])                                               # m = 1: un triángulo
    assert (r["N"], r["alfa"], r["llamadas"], r["sat"]) == (3, 1, 1, True)
    r = decidir([[1, 2, 3], [-1, -2, -3]])                                 # dos cláusulas, sí
    assert r["sat"] is True


# --------------------------------------------- la composición decide bien ------------
def test_las_255_formulas_sobre_tres_variables():
    """Exhaustivo: sobre x1, x2, x3 hay una sola insatisfacible (las 8 cláusulas)."""
    todas = todas_sobre_tres()
    assert len(todas) == 255
    no = 0
    for phi in todas:
        r = decidir(phi)
        assert r["sat"] == (satisfacible(phi, 3) is not None)
        no += not r["sat"]
    assert no == 1


def test_decide_igual_que_la_fuerza_bruta_en_las_celdas_del_enunciado():
    rng = random.Random(3)
    for n in (3, 4, 5, 6):
        for c in (2, 4):
            for _ in range(15 if (n == 6 and c == 4) else 40):
                phi = formula_con_rng(rng, n, c * n)
                assert decidir(phi)["sat"] == (satisfacible(phi, n) is not None)


def test_el_lado_no_se_prueba_con_formulas_insatisfacibles():
    """Las fórmulas al azar con m = 2n y 4n son casi todas sí; el lado no hay que forzarlo."""
    rng = random.Random(4)
    for n in (3, 4, 5, 6):
        for extra in (0, 3, 8):
            phi = insatisfacible(rng, n, extra)
            assert satisfacible(phi, n) is None
            r = decidir(phi)
            assert r["sat"] is False and r["alfa"] < len(phi)


def test_el_lado_si_con_formulas_plantadas_y_la_vuelta_del_teorema_1():
    rng = random.Random(5)
    for n in (3, 4, 5, 6):
        for _ in range(25):
            phi = planteada(rng, n, 2 * n)
            assert decidir(phi)["sat"] is True
            V, E, k = a_independiente(phi)
            S = independiente(V, E, k)                                      # el decisor con testigo
            assert S is not None and len(S) == k
            assert cumple(phi, asignacion(phi, S, n))                       # la asignación leída cumple


def test_independiente_max_igual_a_la_fuerza_bruta_en_grafos_de_la_reduccion():
    rng = random.Random(6)
    for _ in range(120):
        phi = formula_con_rng(rng, rng.randint(3, 5), rng.randint(1, 4))     # N <= 12
        V, E, _ = a_independiente(phi)
        N, aristas = a_enteros(V, E)
        assert independiente_max(N, aristas)[0] == independiente_bruta(N, aristas)


def test_el_oraculo_con_contador_no_cambia_la_respuesta():
    rng = random.Random(7)
    for _ in range(200):
        n = rng.randint(3, 6)
        phi = formula_con_rng(rng, n, rng.randint(1, 4 * n))
        a, intentos = satisfacible_contando(phi, n)
        b = satisfacible(phi, n)
        assert (a is None) == (b is None) and 1 <= intentos <= 2 ** n
        if a is None:
            assert intentos == 2 ** n                                       # insatisfacible: prueba las 2^n


# --------------------------------------------------- la cota del teorema 7 -----------
def test_alfa_es_raiz_de_x4_menos_x3_menos_1():
    assert abs(ALFA ** 4 - ALFA ** 3 - 1) < 1e-12
    assert abs(ALFA - 1.380278) < 5e-7
    assert ALFA > 1.38                                                      # redondeo hacia arriba: 1,3803


def test_recurrencia_C_y_su_cota():
    C = tabla_C(90)
    assert C[:4] == [1, 1, 1, 1] and C[4] == 1 + C[3] + C[0] == 3
    for n in range(0, 91):
        assert C[n] < cota_teorema7(n)                                      # C(n) < 2 alfa^n
        if n >= 4:
            assert C[n] == 1 + C[n - 1] + C[n - 4]


def test_las_llamadas_respetan_el_teorema_7_en_toda_instancia_medida():
    """Las 1 000 instancias de datos_09.json recalculadas desde cero: llamadas <= C(N) < 2 alfa^N."""
    with open(os.path.join(AQUI, "datos_09.json")) as f:
        D = json.load(f)
    C = tabla_C(3 * 4 * 7)
    for clave, d in D.items():
        N = 3 * d["m"]
        assert max(d["llamadas"]) <= C[N] < cota_teorema7(N), clave
        assert all(a <= d["m"] for a in d["alfa"]) and all(x == N for x in d["N"])


def test_los_datos_se_pueden_reproducir():
    """La semilla fija de cada celda reproduce exactamente las llamadas guardadas (celdas chicas)."""
    with open(os.path.join(AQUI, "datos_09.json")) as f:
        D = json.load(f)
    for n, c in ((3, 2), (3, 4), (4, 2), (5, 2)):
        d = D[f"n{n}_c{c}"]
        rng = random.Random(90_000 + 100 * n + c)
        for i in range(25):
            phi = formula_con_rng(rng, n, c * n)
            r = decidir(phi)
            assert r["llamadas"] == d["llamadas"][i] and r["sat"] == d["sat"][i]


# ----------------------------- lo que ve el experimento (las cifras del §3 y del §4) --
def test_las_llamadas_superan_2_a_la_n_en_toda_celda():
    with open(os.path.join(AQUI, "datos_09.json")) as f:
        D = json.load(f)
    for n in (3, 4, 5, 6):
        for c in (2, 4):
            L = D[f"n{n}_c{c}"]["llamadas"]
            assert st.mean(L) > 2 ** n and min(L) > 1
            assert st.mean(L) / 2 ** n > 4                                  # al menos 4 veces la fuerza bruta


def test_umbrales_de_densidad_del_punto_de_equilibrio():
    """c* = ln 2 / (3 ln b): la densidad por debajo de la cual b^(3c) < 2.  Las cifras del §4."""
    def cstar(b):
        return math.log(2) / (3 * math.log(b))
    assert abs(cstar(ALFA) - 0.7169) < 5e-5
    assert abs(cstar(2 ** (1 / 3)) - 1.0) < 1e-12
    assert abs(cstar(1.1996) - 1.2696) < 5e-5
    for b in (ALFA, 2 ** (1 / 3), 1.1996):
        assert cstar(b) < 2                                                 # ninguna llega a m = 2n
    assert abs(2 ** (1 / 6) - 1.1225) < 5e-5 and abs(2 ** (1 / 12) - 1.0595) < 5e-5
    assert abs(ALFA ** 6 - 6.915) < 5e-4 and abs(ALFA ** 12 - 47.82) < 5e-3
    assert abs(1.1996 ** 6 - 2.980) < 5e-4 and abs(1.1996 ** 12 - 8.881) < 5e-4


def test_con_un_algoritmo_subexponencial_la_composicion_si_gana():
    """Si g(N) = sqrt(N) log2(N) (que es o(N)), la composición pasa por debajo de 2^n para n grande:
    el contraste con el experimento (§5).  Los umbrales n >= 930 (m = 2n) y n >= 2693 (m = 4n)."""
    def exponente(n, c):
        N = 3 * c * n
        return math.sqrt(N) * math.log2(N)                                   # log2 del tiempo
    for c, n0 in ((2, 930), (4, 2693)):
        n = 1
        while exponente(n, c) >= n:
            n += 1
        assert n == n0
        assert exponente(n0 - 1, c) >= n0 - 1                                # justo antes, todavía pierde
        assert all(exponente(m, c) < m for m in (n0, 2 * n0, 10 * n0))


# --------------------------- reducciones defectuosas: la batería las detecta ---------
def test_sin_triangulos_se_equivoca():
    """Sin las aristas de triángulo, alfa >= m ya no implica un vértice por cláusula: declara «sí»
    fórmulas insatisfacibles (y la batería lo ve)."""
    rng = random.Random(8)
    malas = 0
    for n in (3, 4, 5):
        for _ in range(20):
            phi = insatisfacible(rng, n, rng.randint(0, 4))
            if decidir(phi, a_independiente_sin_triangulos)["sat"] != (satisfacible(phi, n) is not None):
                malas += 1
    assert malas == 60                                                       # de 60: todas


def test_por_literal_se_equivoca():
    """El «primer intento» del cap. 18: un vértice por literal distinto, no por aparición."""
    F = [[1, 2, 3], [1, 2, -3]]                                              # la fórmula con la que el libro lo refuta
    assert satisfacible(F, 3) is not None and decidir(F)["sat"] is True
    r = decidir(F, a_independiente_por_literal)
    assert r["sat"] is False and r["alfa"] == 1                              # los 4 literales son adyacentes dos a dos
    rng = random.Random(9)
    malas = 0
    for _ in range(60):
        phi = formula_con_rng(rng, 4, 8)
        if decidir(phi, a_independiente_por_literal)["sat"] != (satisfacible(phi, 4) is not None):
            malas += 1
    assert malas == 60                                                       # de 60: todas


def test_las_dos_reducciones_buenas_si_aciertan_en_la_misma_bateria():
    rng = random.Random(10)
    for _ in range(60):
        phi = formula_con_rng(rng, 4, 8)
        assert decidir(phi)["sat"] == (satisfacible(phi, 4) is not None)


if __name__ == "__main__":
    pruebas = [(nombre, f) for nombre, f in sorted(globals().items())
               if nombre.startswith("test_") and callable(f)]
    for nombre, f in pruebas:
        f()
        print(f"ok  {nombre}")
    print(f"\n{len(pruebas)} pruebas, todas pasan")
