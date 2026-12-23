"""
Casos de prueba del ejercicio 1.  Se corren con `python3 test_ejercicio_01.py`
(o con `pytest test_ejercicio_01.py`).  Cada prueba dice qué afirmación de la
explicación (ejercicio-01.md) respalda.
"""
import itertools
import random
from fractions import Fraction

from ejercicio_01 import (
    ARISTAS, N, ciclo, cover_bruta, cover_k, cover_k_traza, cubrimiento_emparejamiento,
    cubrimiento_optimo, cubrimientos_minimos, es_cubrimiento, es_independiente,
    independiente_desde_cubrimiento, independiente_maximo_bruto, optimo, redondeo,
    relajacion, restricciones, traza_emparejamiento, vertices)

UNOS = [1] * N
MEDIO = Fraction(1, 2)


# ---------------------------------------------------------------- la entrada ------
def test_entrada_es_c5():
    assert N == 5 and len(ARISTAS) == 5
    grado = [sum(v in a for a in ARISTAS) for v in range(N)]
    assert grado == [2] * 5                      # 2-regular
    assert ARISTAS == ciclo(5)[:4] + [(0, 4)] or sorted(ARISTAS) == sorted(ciclo(5))


def test_optimo_es_3():                          # base de todas las razones
    assert cubrimiento_optimo(N, ARISTAS) == 3
    assert optimo(N, ARISTAS, UNOS) == 3
    # ningún conjunto de 2 vértices cubre: cada vértice toca 2 aristas, 2*2 = 4 < 5
    assert not any(es_cubrimiento(set(S), ARISTAS) for S in itertools.combinations(range(N), 2))


# ------------------------------------------------------- (a) emparejamiento -------
def test_a_resultado_exacto():
    C, M = cubrimiento_emparejamiento(ARISTAS)
    assert C == {0, 1, 2, 3}
    assert M == [(0, 1), (2, 3)]
    assert es_cubrimiento(C, ARISTAS)
    assert len(C) == 2 * len(M)


def test_a_paso_a_paso():
    pasos = traza_emparejamiento(ARISTAS)
    descubierta = [p[1] for p in pasos]
    assert descubierta == [True, False, True, False, False]
    assert [sorted(p[2]) for p in pasos] == [[0, 1], [0, 1], [0, 1, 2, 3], [0, 1, 2, 3], [0, 1, 2, 3]]


def test_a_emparejamiento_es_maximal():
    C, M = cubrimiento_emparejamiento(ARISTAS)
    extremos = [x for a in M for x in a]
    assert len(set(extremos)) == len(extremos)                    # es emparejamiento
    # maximal: ninguna arista de G tiene sus dos extremos fuera de M
    assert all(u in extremos or v in extremos for u, v in ARISTAS)


def test_a_en_c5_todo_orden_da_4():
    """En C5 todo emparejamiento maximal tiene exactamente 2 aristas, así que el
    algoritmo devuelve 4 vértices con CUALQUIER orden de las aristas (120 órdenes)."""
    resultados = set()
    for orden in itertools.permutations(ARISTAS):
        C, M = cubrimiento_emparejamiento(list(orden))
        assert es_cubrimiento(C, ARISTAS) and len(C) == 2 * len(M)
        resultados.add((len(C), len(M)))
    assert resultados == {(4, 2)}


def test_a_garantia_teorema_2():
    C, M = cubrimiento_emparejamiento(ARISTAS)
    assert len(M) <= cubrimiento_optimo(N, ARISTAS)               # lema 1: |M| <= OPT
    assert len(C) <= 2 * cubrimiento_optimo(N, ARISTAS)           # teorema 2


# ------------------------------------------------------------ (b) cover_k ---------
def test_b_k2_no_con_7_nodos():
    cuenta = [0]
    assert cover_k(ARISTAS, 2, cuenta) is False
    assert cuenta[0] == 7 == 2 ** 3 - 1                           # árbol completo


def test_b_k3_si_con_5_nodos():
    cuenta = [0]
    assert cover_k(ARISTAS, 3, cuenta) is True
    assert cuenta[0] == 5 <= 2 ** 4 - 1


def test_b_coincide_con_fuerza_bruta_todo_k():
    for k in range(0, 7):
        assert cover_k(ARISTAS, k) == cover_bruta(N, ARISTAS, k) == (k >= 3)


def test_b_traza_propia_igual_a_la_del_libro():
    """cover_k_traza no es otro algoritmo: misma respuesta y mismo nº de nodos que
    cover_k en C5 y en 600 grafos al azar."""
    for k in range(5):
        cuenta = [0]
        assert cover_k(ARISTAS, k, cuenta) == cover_k_traza(ARISTAS, k)[0]
        assert cuenta[0] == len(cover_k_traza(ARISTAS, k)[1])
    rng = random.Random(1)
    for _ in range(600):
        n = rng.randint(1, 8)
        E = [(a, b) for a in range(n) for b in range(a + 1, n) if rng.random() < 0.4]
        k = rng.randint(0, 4)
        cuenta = [0]
        r = cover_k(E, k, cuenta)
        r2, nodos = cover_k_traza(E, k)
        assert r == r2 and cuenta[0] == len(nodos)


def test_b_arbol_k2_forma():
    r, nodos = cover_k_traza(ARISTAS, 2)
    assert not r
    assert [n["k"] for n in nodos] == [2, 1, 0, 0, 1, 0, 0]
    assert all(n["fin"] == "no" for n in nodos)
    hojas = [n for n in nodos if n["k"] == 0]
    assert len(hojas) == 4 and all(n["quedan"] for n in hojas)    # todas con aristas sin cubrir
    assert [n["camino"] for n in hojas] == [[0, 1], [0, 2], [1, 2], [1, 3]]


def test_b_arbol_k3_encuentra_013():
    r, nodos = cover_k_traza(ARISTAS, 3)
    assert r and len(nodos) == 5
    hoja_si = [n for n in nodos if n["fin"] == "sí"]
    assert len(hoja_si) == 1 and hoja_si[0]["camino"] == [0, 1, 3]
    assert es_cubrimiento(set(hoja_si[0]["camino"]), ARISTAS)


# ------------------------------------------------------ (c) relajación lineal -----
def test_c_valor_y_punto():
    lp, x = relajacion(N, ARISTAS, UNOS)
    assert lp == Fraction(5, 2)
    assert x == [MEDIO] * 5


def test_c_certificado_dual_por_inspeccion():
    """Las 5 restricciones x_u + x_v >= 1 sumadas dan 2*sum(x) >= 5. Se comprueba que cada
    vértice aparece en exactamente 2 restricciones, que es de donde sale el '2'."""
    aparece = [sum(v in a for a in ARISTAS) for v in range(N)]
    assert aparece == [2] * N
    y = {a: MEDIO for a in ARISTAS}                               # pesos duales
    for v in range(N):                                            # factibilidad dual: suma <= w_v = 1
        assert sum(y[a] for a in ARISTAS if v in a) == 1 <= UNOS[v]
    assert sum(y.values()) == Fraction(5, 2)                      # valor dual = valor primal


def test_c_enumeracion_de_vertices_del_poliedro():
    V = vertices(N, ARISTAS)
    assert len(V) == 12
    valores = sorted({sum(x) for x in V})
    assert valores[0] == Fraction(5, 2)                           # el mínimo sobre los vértices
    optimos = [x for x in V if sum(x) == Fraction(5, 2)]
    assert optimos == [tuple([MEDIO] * 5)]                        # y solo un vértice lo alcanza
    enteros = [x for x in V if all(c in (0, 1) for c in x)]
    assert len(enteros) == 11 and min(sum(x) for x in enteros) == 3   # los 11 cubrimientos de C5 (5+5+1), todos vértices del poliedro
    assert len(V) - len(enteros) == 1                             # el único fraccionario


def test_c_unicidad_del_optimo_por_muestreo():
    """100 000 puntos factibles al azar: ninguno baja de 5/2, y solo (1/2,...,1/2) lo toca."""
    rng = random.Random(0)
    R = restricciones(N, ARISTAS)[: len(ARISTAS)]
    visto = 0
    for _ in range(100_000):
        x = [Fraction(rng.randint(0, 20), 20) for _ in range(N)]
        if all(x[u] + x[v] >= 1 for u, v in ARISTAS):
            visto += 1
            assert sum(x) >= Fraction(5, 2)
            if sum(x) == Fraction(5, 2):
                assert x == [MEDIO] * 5
    assert visto > 1000                                           # la prueba no es vacía


def test_c_redondeo():
    C, lp, x = redondeo(N, ARISTAS, UNOS)
    assert C == {0, 1, 2, 3, 4}
    assert es_cubrimiento(C, ARISTAS)
    assert len(C) == 2 * lp == 5                                  # paga exactamente 2*LP
    assert len(C) <= 2 * cubrimiento_optimo(N, ARISTAS)           # teorema 7


def test_c_redondeo_independiente_del_orden():
    for orden in itertools.permutations(ARISTAS):
        C, lp, x = redondeo(N, list(orden), UNOS)
        assert lp == Fraction(5, 2) and C == set(range(5))


def test_c_si_se_redondeara_con_estricto_se_rompe():
    """Por qué el teorema 7 dice 'x_v >= 1/2' y no '> 1/2': con '>' el redondeo queda vacío."""
    _, x = relajacion(N, ARISTAS, UNOS)
    assert {v for v in range(N) if x[v] > MEDIO} == set()
    assert not es_cubrimiento(set(), ARISTAS)


def test_c_lp_menor_igual_opt_y_cota_del_emparejamiento():
    lp, _ = relajacion(N, ARISTAS, UNOS)
    C, M = cubrimiento_emparejamiento(ARISTAS)
    assert len(M) <= lp <= cubrimiento_optimo(N, ARISTAS)         # 2 <= 5/2 <= 3
    assert -(-lp.numerator // lp.denominator) == 3                # techo(5/2) = 3 = OPT


# --------------------------------------------- (d) independiente por el lema 5 ----
def test_d_independiente_maximo():
    k, todos = independiente_maximo_bruto(N, ARISTAS)
    assert k == 2
    assert sorted(map(sorted, todos)) == [[0, 2], [0, 3], [1, 3], [1, 4], [2, 4]]
    S = independiente_desde_cubrimiento(N, {0, 1, 3})             # cover de cover_k, k = 3
    assert S == {2, 4} and es_independiente(S, ARISTAS) and len(S) == k


def test_d_lema5_en_las_dos_direcciones_c5():
    """Para TODOS los subconjuntos S de V(C5): S independiente <=> V - S es cubrimiento."""
    V = set(range(N))
    for t in range(N + 1):
        for S in map(set, itertools.combinations(range(N), t)):
            assert es_independiente(S, ARISTAS) == es_cubrimiento(V - S, ARISTAS)


def test_d_biyeccion_cubrimientos_minimos_independientes_maximos():
    V = set(range(N))
    minimos = cubrimientos_minimos(N, ARISTAS)
    _, maximos = independiente_maximo_bruto(N, ARISTAS)
    assert len(minimos) == len(maximos) == 5
    assert sorted(map(sorted, (V - C for C in minimos))) == sorted(map(sorted, maximos))
    assert len(minimos[0]) + len(maximos[0]) == N                 # tau + alfa = n


def test_d_tres_vertices_siempre_tienen_arista():
    """Palomar: cualquier 3 vértices de C5 contienen dos consecutivos => alfa <= 2."""
    for S in itertools.combinations(range(N), 3):
        assert not es_independiente(S, ARISTAS)


# --------------------------------------------------------- la tabla final ---------
def test_tabla_de_razones():
    opt = cubrimiento_optimo(N, ARISTAS)
    C_a, _ = cubrimiento_emparejamiento(ARISTAS)
    C_c, lp, _ = redondeo(N, ARISTAS, UNOS)
    razones = {
        "emparejamiento": Fraction(len(C_a), opt),
        "redondeo LP": Fraction(len(C_c), opt),
        "cover_k (k=3)": Fraction(3, opt),
        "independiente": Fraction(2, independiente_maximo_bruto(N, ARISTAS)[0]),
    }
    assert razones == {"emparejamiento": Fraction(4, 3), "redondeo LP": Fraction(5, 3),
                       "cover_k (k=3)": Fraction(1), "independiente": Fraction(1)}
    # La razón alcanzada = (lo que el método paga sobre su cota) / (qué tan floja es la cota):
    assert Fraction(2) * 2 / 3 == razones["emparejamiento"]               # 2*|M|/OPT
    assert Fraction(2) * lp / 3 == razones["redondeo LP"]                 # 2*LP/OPT


# -------------------------------------------- extensión: ciclos impares C_n -------
def test_extension_ciclos_impares():
    for n in (3, 5, 7, 9, 11, 13):
        E = ciclo(n)
        opt = (n + 1) // 2
        assert cubrimiento_optimo(n, E) == opt
        lp, x = relajacion(n, E, [1] * n)
        assert lp == Fraction(n, 2) and x == [MEDIO] * n
        C_lp, _, _ = redondeo(n, E, [1] * n)
        assert len(C_lp) == n                                          # redondeo: todo V
        C_m, M = cubrimiento_emparejamiento(E)                         # en el orden cíclico
        assert len(C_m) == n - 1 and es_cubrimiento(C_m, E)            # emparejamiento: n - 1


if __name__ == "__main__":
    pruebas = [(nombre, f) for nombre, f in sorted(globals().items())
               if nombre.startswith("test_") and callable(f)]
    for nombre, f in pruebas:
        f()
        print(f"ok  {nombre}")
    print(f"\n{len(pruebas)} pruebas, todas pasan")
