"""Casos de prueba del ejercicio 3.

Se corren con `python test_ejercicio_03.py` (sin dependencias) o con `pytest`.
Cada docstring dice qué afirmación de ejercicio-03.md respalda.
"""
from __future__ import annotations

import itertools
import math
import random
import sys
from fractions import Fraction

import ejercicio_03 as E

G8 = E.grafo_g8()


def desviaciones(medido, esperado, sigma):
    return abs(medido - esperado) / sigma


# --------------------------------------------------------------------------- #
# §1 (a) La conversión y su demostración
# --------------------------------------------------------------------------- #
def test_a_siempre_devuelve_un_objeto_correcto():
    """§1.2: la salida de Las Vegas es siempre correcta: con Karger devuelve un corte de valor λ en 300 multigrafos."""
    rng = random.Random(1)
    for _ in range(300):
        n = rng.randint(3, 8)
        aristas = E.multigrafo_conexo(n, rng.randint(0, 8), rng)
        lam = E.corte_bruto(n, aristas)
        y, it, _ = E.las_vegas(E.M_karger, E.V_flujos, (n, aristas), rng)
        assert len(y) == lam and it >= 1


def test_a_la_suma_de_colas_da_uno_sobre_p():
    """§1.3: E[N] = sum_{k>=0} Pr[N > k] = sum (1-p)^k = 1/p; identidad exacta de la suma parcial y límite."""
    for p in (Fraction(1, 2), Fraction(1, 7), Fraction(1, 28)):
        for K in (1, 5, 40):
            parcial = sum(E.cola_iteraciones(p, k) for k in range(K))
            assert parcial == (1 - (1 - p) ** K) / p
        assert abs(float(1 / p) - float(sum(E.cola_iteraciones(p, k) for k in range(4000)))) < 1e-9


def test_a_serie_de_k_pr_exacta():
    """§1.3: sum k p (1-p)^(k-1) = (1 - (1-p)^K (1 + pK))/p en la suma parcial; tiende a 1/p."""
    for p in (Fraction(1, 3), Fraction(1, 10)):
        for K in (1, 2, 9, 60):
            parcial = sum(k * p * (1 - p) ** (k - 1) for k in range(1, K + 1))
            assert parcial == (1 - (1 - p) ** K * (1 + p * K)) / p
        assert abs(float(1 / p) - float(sum(k * p * (1 - p) ** (k - 1) for k in range(1, 3000)))) < 1e-9


def test_a_las_iteraciones_son_independientes_por_construccion():
    """§1.3: enumerando todas las monedas de k corridas (p = 1/3), Pr[las k fallan] = (2/3)^k exacto."""
    for k in range(1, 8):
        fallan = sum(all(c != 0 for c in monedas) for monedas in itertools.product(range(3), repeat=k))
        assert Fraction(fallan, 3 ** k) == Fraction(2, 3) ** k


def test_a_la_cota_es_exacta_en_el_caso_geometrico():
    """§1.4: con costo exacto T+T' por iteración y p exacta, el tiempo esperado es (T+T')/p; la simulación coincide a 5σ."""
    rng = random.Random(2)
    p, T, Tp = 1 / 4, 10, 6
    costos = [E.las_vegas(E.M_moneda(p, T), E.V_moneda(Tp), None, rng)[2] for _ in range(40000)]
    media = sum(costos) / len(costos)
    sigma = (math.sqrt((1 - p)) / p * (T + Tp)) / math.sqrt(len(costos))
    assert desviaciones(media, (T + Tp) / p, sigma) < 5
    assert all(c % (T + Tp) == 0 for c in costos)                       # todas las iteraciones cuestan T + T'


def test_a_si_la_probabilidad_real_es_mayor_la_cota_sigue_valiendo():
    """§1.4: con p real 1/3 y la hipótesis p = 1/5, el esperado exacto (T+T')·3 está por debajo de (T+T')·5."""
    T, Tp = 8, 2
    assert E.esperado_exacto_geometrico(T, Tp, Fraction(1, 3)) == 30 <= E.cota_las_vegas(T, Tp, Fraction(1, 5)) == 50


def test_a_alta_probabilidad_es_la_amplificacion_del_capitulo_15():
    """§1.3: tras ceil(ln(1/δ)/p) iteraciones sigue sin terminar con probabilidad <= δ; con p = 1/C(n,2) es el N de §11."""
    for p in (Fraction(1, 2), Fraction(1, 28)):
        for delta in (Fraction(1, 100), Fraction(1, 10 ** 6)):
            k = E.iteraciones_para_error(float(p), float(delta))
            assert E.cola_iteraciones(p, k) <= delta
    n, delta = 8, 0.01
    assert E.iteraciones_para_error(2 / (n * (n - 1)), delta) == math.ceil(math.comb(n, 2) * math.log(1 / delta)) == 129


def test_a_la_misma_semilla_repite_la_misma_corrida():
    """§1.5: con las mismas monedas cada iteración devuelve exactamente el mismo corte."""
    for semilla in range(50):
        salidas = {tuple(E.M_karger((8, G8), random.Random(semilla))[0]) for _ in range(5)}
        assert len(salidas) == 1


def test_a_la_misma_semilla_no_termina_nunca_con_probabilidad_1_menos_p():
    """§1.5: con monedas repetidas, el bucle termina (en la primera iteración) solo para la fracción p de las semillas;
    para el resto no termina jamás, y el tiempo esperado es infinito."""
    pex = E.p_exito_exacta(8, G8)
    assert pex == Fraction(463, 2145)
    N = 4000
    terminan = sum(E.las_vegas_misma_semilla(E.M_karger, E.V_flujos, (8, G8), s, 25)[0] is not None for s in range(N))
    sigma = math.sqrt(float(pex * (1 - pex)) / N)
    assert desviaciones(terminan / N, float(pex), sigma) < 5
    for s in range(300):
        y, it, _ = E.las_vegas_misma_semilla(E.M_karger, E.V_flujos, (8, G8), s, 25)
        primera_ok = E.V_flujos((8, G8), E.M_karger((8, G8), random.Random(s))[0])[0]
        assert (y is not None) == primera_ok and (it == 1 or y is None)


def test_a_un_verificador_que_acepta_todo_rompe_la_garantia():
    """§1.5: sin soundness el resultado ya no es Las Vegas: devuelve un objeto malo con probabilidad 1 - p."""
    rng = random.Random(3)
    p = 0.3
    N = 20000
    malos = sum(E.las_vegas(E.M_moneda(p, 1), lambda x, y: (True, 0), None, rng)[0] == "mal" for _ in range(N))
    sigma = math.sqrt(p * (1 - p) / N)
    assert desviaciones(malos / N, 1 - p, sigma) < 5


def test_a_un_verificador_que_rechaza_correctos_baja_la_probabilidad_efectiva():
    """§1.5: si V rechaza la mitad de los objetos correctos, p efectiva = p/2 y el tiempo esperado se duplica."""
    rng = random.Random(4)
    p, T = 0.4, 5

    def V(x, y):
        return (y == "bien" and rng.random() < 0.5), 0

    costos = [E.las_vegas(E.M_moneda(p, T), V, None, rng)[2] for _ in range(30000)]
    media = sum(costos) / len(costos)
    sigma = (math.sqrt(1 - p / 2) / (p / 2) * T) / math.sqrt(len(costos))
    assert desviaciones(media, T / (p / 2), sigma) < 5


def test_a_si_p_es_cero_en_alguna_entrada_no_termina():
    """§1.5: sin p > 0 para toda entrada la conversión no termina: un M que nunca acierta agota cualquier tope."""
    rng = random.Random(22)
    y, it, costo = E.las_vegas(E.M_moneda(0.0, 1), E.V_moneda(1), None, rng, max_iter=5000)
    assert y is None and it == 5000 and costo == 5000 * 2


def test_a_con_T_esperado_hay_que_usar_wald_la_identidad_E_igual_c_sobre_q():
    """§1.4: si el costo de la iteración varía, el tiempo esperado es E[costo de una iteración]/q (no (T+T')/p): 
    con costo medio 1 y éxito 1/2 da 2, y la cota con el costo máximo (3) da 6."""
    rng = random.Random(5)

    def M(x, r):                                 # cuesta 0 o 2 con la misma probabilidad; acierta si cuesta 0
        return ("bien", 0) if r.random() < 0.5 else ("mal", 2)

    costos = [E.las_vegas(M, lambda x, y: (y == "bien", 1), None, rng)[2] for _ in range(40000)]
    media = sum(costos) / len(costos)
    assert abs(media - (0.5 * 0 + 0.5 * 2 + 1) / 0.5) < 0.1 and media <= E.cota_las_vegas(2, 1, 0.5)


# --------------------------------------------------------------------------- #
# §2 (b) Freivalds
# --------------------------------------------------------------------------- #
def test_b_freivalds_es_un_monte_carlo_con_p_un_medio():
    """§2.1: con AB = C responde "sí" siempre; con UNA entrada mala responde "no" con probabilidad exactamente 1/2
    (se enumeran los 2^n vectores r)."""
    rng = random.Random(6)
    for n in range(2, 9):
        A, B, C = E.instancia_freivalds(n, rng, True)
        assert E.prob_no_exacta(A, B, C) == 0
        A, B, C = E.instancia_freivalds(n, rng, False)
        assert E.prob_no_exacta(A, B, C) == Fraction(1, 2)


def test_b_el_verificador_de_un_si_es_el_problema():
    """§2.2: V_producto decide correctamente, y siempre cuesta n³: es el algoritmo determinista del problema."""
    rng = random.Random(7)
    for n in range(2, 9):
        for verdadera in (True, False):
            x = E.instancia_freivalds(n, rng, verdadera)
            for respuesta in ("sí", "no"):
                ok, costo = E.V_producto(x, respuesta)
                assert costo == n ** 3 and ok == ((respuesta == "sí") == verdadera)


def test_b_la_conversion_cuesta_mas_que_su_propio_verificador():
    """§2.2: cuesta 3n²+n³ por iteración (> n³); en sí-instancias 1 iteración, en no-instancias 2 en promedio."""
    rng = random.Random(8)
    for n in (4, 8, 12):
        T, Tp = 3 * n * n, n ** 3
        x = E.instancia_freivalds(n, rng, True)
        y, it, costo = E.las_vegas(E.M_freivalds, E.V_producto, x, rng)
        assert (y, it, costo) == ("sí", 1, T + Tp) and costo > Tp
        x = E.instancia_freivalds(n, rng, False)
        corridas = [E.las_vegas(E.M_freivalds, E.V_producto, x, rng) for _ in range(3000)]
        assert all(c[0] == "no" for c in corridas)
        media_it = sum(c[1] for c in corridas) / len(corridas)
        sigma = math.sqrt(0.5) / 0.5 / math.sqrt(len(corridas))
        assert desviaciones(media_it, 2.0, sigma) < 5
        assert all(c[2] == c[1] * (T + Tp) for c in corridas)
        assert sum(c[2] for c in corridas) / len(corridas) > Tp


def test_b_el_testigo_funciona_solo_de_un_lado():
    """§2.3: con AB ≠ C, parar solo con un testigo de "no" termina en 2 rondas esperadas y 6n² multiplicaciones;
    con AB = C no existe ningún testigo (se prueban los 2^n vectores) y el bucle no termina."""
    rng = random.Random(9)
    for n in (3, 5):
        A, B, C = E.instancia_freivalds(n, rng, True)
        assert not any(E.testigo_valido(A, B, C, list(r))[0] for r in itertools.product((0, 1), repeat=n))
        assert E.las_vegas_con_testigo((A, B, C), rng, 200)[0] is None
    n = 16
    x = E.instancia_freivalds(n, rng, False)
    corridas = [E.las_vegas_con_testigo(x, rng, 500) for _ in range(3000)]
    assert all(c[0] is not None and E.testigo_valido(*x, c[0])[0] for c in corridas)
    assert all(c[2] == c[1] * 3 * n * n for c in corridas)
    assert desviaciones(sum(c[1] for c in corridas) / len(corridas), 2.0, math.sqrt(0.5) / 0.5 / math.sqrt(3000)) < 5


def test_b_un_vector_fijo_no_verifica():
    """§2.2: para cualquier r fijo hay D ≠ 0 con Dr = 0 (cap. 15, §3: la fila (x2, -x1, 0, ..., 0), o (1, 0, ..., 0) si
    x1 = x2 = 0): un verificador determinista de 3n² multiplicaciones con r fijo no puede ser correcto."""
    for n in (3, 4, 5):
        for r in itertools.product((0, 1), repeat=n):
            fila = [r[1], -r[0]] + [0] * (n - 2) if (r[0] or r[1]) else [1] + [0] * (n - 1)
            D = [fila] + [[0] * n for _ in range(n - 1)]
            assert any(fila) and not any(E.por_vector(D, list(r)))
            A = [[1 if i == j else 0 for j in range(n)] for i in range(n)]       # A = B = I, C = I - D
            C = [[A[i][j] - D[i][j] for j in range(n)] for i in range(n)]
            assert C != A and E.ronda_freivalds(A, A, C, list(r))               # C ≠ AB, y esa r dice "sí"


# --------------------------------------------------------------------------- #
# §3 (c) Karger con el verificador por flujos
# --------------------------------------------------------------------------- #
def test_c_el_verificador_por_flujos_coincide_con_la_fuerza_bruta():
    """§3.1: λ por n-1 flujos = λ por los 2^(n-1) - 1 cortes, en 300 multigrafos conexos de 3 a 9 vértices."""
    rng = random.Random(10)
    for _ in range(300):
        n = rng.randint(3, 9)
        aristas = E.multigrafo_conexo(n, rng.randint(0, 10), rng)
        assert E.lambda_por_flujos(n, aristas)[0] == E.corte_bruto(n, aristas)


def test_c_con_s_de_grado_minimo_uno_de_los_n_menos_1_flujos_sobra():
    """§3.1: omitir CUALQUIERA de los n-1 flujos no cambia λ (con s de grado mínimo y n >= 3): si el único vértice del
    otro lado fuera t0, su grado sería λ >= δ >= λ, y entonces todos los flujos valen δ."""
    rng = random.Random(20)
    for _ in range(150):
        n = rng.randint(3, 9)
        aristas = E.multigrafo_conexo(n, rng.randint(0, 10), rng)
        lam = E.lambda_por_flujos(n, aristas)[0]
        grado = [sum((u == v0) + (w == v0) for u, w in aristas) for v0 in range(n)]
        s = min(range(n), key=lambda v0: grado[v0])
        for t0 in range(n):
            if t0 != s:
                assert E.lambda_por_flujos(n, aristas, omitir=t0)[0] == lam


def test_c_cuenta_de_operaciones_del_verificador_a_mano():
    """§3.1: el conteo de T' se verifica contra una simulación hecha a mano: en el triángulo, λ = 2 y 16 arcos examinados
    (8 por cada uno de los 2 flujos); en 3 aristas paralelas entre 2 vértices, λ = 3 y 12 arcos (3 aumentos + 1 búsqueda
    fallida, 3 arcos cada una)."""
    assert E.lambda_por_flujos(3, [(0, 1), (1, 2), (2, 0)]) == (2, 16)
    assert E.lambda_por_flujos(2, [(0, 1), (0, 1), (0, 1)]) == (3, 12)


def test_c_operaciones_de_una_corrida_de_karger():
    """§3.1: una corrida cuenta m (barajar) + las aristas examinadas (entre n-2 y m: el recorrido para al quedar 2 vértices, tras n-2 fusiones) + m (pasada final): ops en [2m+n-2, 3m]."""
    rng = random.Random(21)
    for _ in range(300):
        n = rng.randint(3, 12)
        aristas = E.multigrafo_conexo(n, rng.randint(0, 20), rng)
        m = len(aristas)
        corte, ops = E.karger(n, aristas, rng)
        assert 2 * m + n - 2 <= ops <= 3 * m and len(corte) >= E.lambda_por_flujos(n, aristas)[0]


def test_c_el_costo_del_verificador_esta_acotado_por_m_cuadrado():
    """§3.1: arcos examinados <= (n-1)(δ+1)·2m <= 6m²: el O(m²) de §8, con constantes."""
    rng = random.Random(11)
    for _ in range(200):
        n = rng.randint(3, 12)
        aristas = E.multigrafo_conexo(n, rng.randint(0, 25), rng)
        m = len(aristas)
        ops = E.lambda_por_flujos(n, aristas)[1]
        assert ops <= E.cota_ops_verificador(n, aristas) <= 6 * m * m


def test_c_la_distribucion_exacta_coincide_con_enumerar_todos_los_ordenes():
    """§3.2: la distribución exacta (DP sobre particiones) = enumerar los m! órdenes de las aristas, en el ciclo de 5
    y en multigrafos de hasta 7 aristas con aristas paralelas."""
    casos = [(5, E.ciclo(5)),
             (4, [(0, 1), (0, 1), (1, 2), (2, 3), (3, 0), (1, 3)]),
             (4, [(0, 1), (1, 2), (2, 0), (2, 0), (2, 3), (3, 1), (3, 1)]),
             (5, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (0, 2)])]
    for n, aristas in casos:
        cuenta = {}
        total = 0
        for orden in itertools.permutations(range(len(aristas))):
            v = E.corte_por_orden(n, aristas, orden)
            cuenta[v] = cuenta.get(v, 0) + 1
            total += 1
        assert E.distribucion_karger(n, aristas) == {v: Fraction(c, total) for v, c in cuenta.items()}


def test_c_la_distribucion_suma_uno_y_nunca_baja_de_lambda():
    """§3.2: las probabilidades suman 1 y el menor valor posible es λ."""
    rng = random.Random(12)
    for _ in range(60):
        n = rng.randint(3, 8)
        aristas = E.multigrafo_conexo(n, rng.randint(0, 8), rng)
        d = E.distribucion_karger(n, aristas)
        assert sum(d.values()) == 1 and min(d) == E.corte_bruto(n, aristas)


def test_c_la_cota_del_teorema_se_cumple_y_en_el_ciclo_es_exacta():
    """§3.2: p exacta >= 2/(n(n-1)) en 150 grafos; y en el ciclo cada par de aristas sale con probabilidad 1/C(n,2)."""
    rng = random.Random(13)
    for _ in range(150):
        n = rng.randint(3, 8)
        aristas = E.multigrafo_conexo(n, rng.randint(0, 8), rng)
        assert E.p_exito_exacta(n, aristas) >= Fraction(2, n * (n - 1))
    for n in (5, 6):
        aristas = E.ciclo(n)
        cuenta = {}
        for orden in itertools.permutations(range(n)):
            padre = list(range(n))

            def raiz(x):
                while padre[x] != x:
                    x = padre[x]
                return x
            vertices = n
            for i in orden:
                if vertices == 2:
                    break
                u, v = aristas[i]
                a, b = raiz(u), raiz(v)
                if a != b:
                    padre[b] = a
                    vertices -= 1
            par = tuple(i for i, (u, v) in enumerate(aristas) if raiz(u) != raiz(v))
            cuenta[par] = cuenta.get(par, 0) + 1
        assert len(cuenta) == math.comb(n, 2) and set(cuenta.values()) == {math.factorial(n) // math.comb(n, 2)}


def test_c_p_exacta_de_g8():
    """§3.2: p(G8) = 463/2145 ≈ 0,2159, unas seis veces la cota 1/28 del teorema."""
    p = E.p_exito_exacta(8, G8)
    assert p == Fraction(463, 2145) and 6.0 < float(p) / (2 / 56) < 6.1


def test_c_las_vegas_con_karger_necesita_1_sobre_p_iteraciones():
    """§3.3: sobre G8 las iteraciones tienen media 1/p = 2145/463 ≈ 4,633 (5σ) y el costo medio es (T̄+T')/p."""
    rng = random.Random(14)
    p = E.p_exito_exacta(8, G8)
    N = 6000
    corridas = [E.las_vegas(E.M_karger, E.V_flujos, (8, G8), rng) for _ in range(N)]
    its = [c[1] for c in corridas]
    sigma = math.sqrt(float(1 - p)) / float(p) / math.sqrt(N)
    assert desviaciones(sum(its) / N, float(1 / p), sigma) < 5
    tp = E.lambda_por_flujos(8, G8)[1]
    T_medio = E.costo_medio_M(8, G8, rng, 4000)
    teoria = (T_medio + tp) / float(p)
    medio = sum(c[2] for c in corridas) / N
    assert abs(medio - teoria) / teoria < 0.05
    assert medio <= E.cota_las_vegas(3 * len(G8), tp, 2 / 56)           # y por debajo de la cota de (a), con T <= 3m


def test_c_la_conversion_cuesta_n_n_menos_1_sobre_2_veces_el_verificador():
    """§3.3: con la p del teorema, (T+T')/p >= n(n-1)/2 · T' (cuesta al menos n(n-1)/2 veces su propio verificador),
    y la medida exacta con la p real tampoco baja de T'."""
    rng = random.Random(15)
    for nombre, n, aristas in (("G8", 8, G8), ("cd", 8, E.ciclo_doble(8)), ("2c", 9, E.dos_cliques(9)), ("c", 7, E.ciclo(7))):
        tp = E.lambda_por_flujos(n, aristas)[1]
        T = 3 * len(aristas)
        assert E.cota_las_vegas(T, tp, Fraction(2, n * (n - 1))) >= Fraction(n * (n - 1), 2) * tp
        p = E.p_exito_exacta(n, aristas)
        assert (E.costo_medio_M(n, aristas, rng, 300) + tp) / float(p) >= tp


def test_c_orden_de_magnitud_asintotico_n2_m2():
    """§3.3: (T+T')/p con T = O(m log* n), T' = O(m²), p = 2/(n(n-1)) es O(n²m²): cociente acotado por una constante
    sobre grafos al azar de hasta 40 vértices."""
    rng = random.Random(16)
    peor = 0
    for _ in range(120):
        n = rng.randint(4, 40)
        aristas = E.multigrafo_conexo(n, rng.randint(0, 3 * n), rng)
        m = len(aristas)
        tp = E.cota_ops_verificador(n, aristas)
        cota = (3 * m + tp) * n * (n - 1) / 2
        peor = max(peor, cota / (n * n * m * m))
    assert peor <= 4


# --------------------------------------------------------------------------- #
# §4 (d) El ejercicio 7 del capítulo 8
# --------------------------------------------------------------------------- #
def distribucion_al_azar(rng):
    k = rng.randint(1, 6)
    xs = rng.sample(range(0, 200), k)
    ws = [rng.randint(1, 9) for _ in xs]
    s = sum(ws)
    return {x: Fraction(w, s) for x, w in zip(xs, ws)}


def media(dist):
    return sum(x * p for x, p in dist.items())


def test_d_markov_da_un_medio():
    """§4.1: si E[X] <= T, Pr[X <= 2T] >= 1/2 (A_1 acierta con probabilidad >= 1/2), exacto en 500 distribuciones."""
    rng = random.Random(17)
    for _ in range(500):
        d = distribucion_al_azar(rng)
        T = max(1, math.ceil(media(d)))
        q, _ = E.exito_y_costo_con_corte(d, 2 * T)
        assert q >= Fraction(1, 2)


def test_d_repetir_k_veces_da_error_dos_a_la_menos_k():
    """§4.1: A_k falla solo si las k corridas independientes fallan: (1-q)^k <= 2^-k."""
    for T in (1, 10, 100):
        q, _ = E.exito_y_costo_con_corte(E.dist_dos_puntos(T), 2 * T)
        for k in range(1, 12):
            assert (1 - q) ** k <= Fraction(1, 2 ** k)


def test_d_aplicar_a_a_A1_da_4T_y_la_cuenta_refinada_da_2T():
    """§4.2: tiempo esperado exacto de (a) sobre A_1 <= 2(T+1) <= 2(2T+1) para 500 distribuciones con E[X] <= T."""
    rng = random.Random(18)
    for _ in range(500):
        d = distribucion_al_azar(rng)
        T = max(1, math.ceil(media(d)))
        exacto = E.tiempo_reiniciado_exacto(d, T)
        assert exacto <= E.cota_refinada_para_A1(T) <= E.cota_a_para_A1(T)


def test_d_la_cota_refinada_se_alcanza_en_el_limite():
    """§4.2: con X = 0 o 2T+1 (E[X] = T exacta), el cociente tiempo exacto / T baja hacia 2 desde arriba
    (2,5; 2,009; 2,0001; ...), siempre <= la cota refinada 2(T+1)/T, y la cota de (a) queda al doble."""
    previo = float("inf")
    for T in (1, 10, 100, 1000, 10 ** 5):
        d = E.dist_dos_puntos(T)
        assert media(d) == T
        exacto = E.tiempo_reiniciado_exacto(d, T)
        razon = float(exacto) / T
        assert 2 < razon < previo and exacto <= E.cota_refinada_para_A1(T)
        previo = razon
    assert abs(previo - 2) < 1e-4
    T = 10 ** 5
    assert abs(E.cota_a_para_A1(T) / float(E.tiempo_reiniciado_exacto(E.dist_dos_puntos(T), T)) - 2) < 1e-3


def test_d_forma_cerrada_del_caso_extremo():
    """§4.2: con X = 0 o 2T+1 (E[X] = T), el tiempo esperado exacto de (a) sobre A_1 es 2T + 1/(T+1)."""
    for T in (1, 2, 5, 10, 100, 1000):
        assert E.tiempo_reiniciado_exacto(E.dist_dos_puntos(T), T) == 2 * T + Fraction(1, T + 1)


def test_d_la_formula_exacta_coincide_con_la_simulacion():
    """§4.2: E = (E[min(X,2T)] + 1)/q se comprueba con 60 000 corridas simuladas (5σ aprox.)."""
    rng = random.Random(19)
    T = 20
    d = E.dist_dos_puntos(T)
    costos = [E.simular_reiniciado(d, T, rng) for _ in range(60000)]
    m = sum(costos) / len(costos)
    var = sum((c - m) ** 2 for c in costos) / (len(costos) - 1)
    assert abs(m - float(E.tiempo_reiniciado_exacto(d, T))) < 5 * math.sqrt(var / len(costos))


def test_d_cortar_a_2T_es_lo_mejor_que_da_markov():
    """§4.3: c²/(c-1) tiene mínimo 4 en c = 2 (rejilla fina)."""
    cs = [1 + i / 1000 for i in range(1, 8000)]
    mejor = min(cs, key=E.cota_con_corte_c)
    assert abs(mejor - 2) < 2e-3 and abs(E.cota_con_corte_c(2) - 4) < 1e-12


def test_d_repetir_dentro_empeora_la_cota():
    """§4.3: (a) aplicado a A_k da 2k/(1-2^-k)·T, creciente en k: 4, 16/3, 48/7, ... (k = 1 es lo mejor)."""
    valores = [E.ak_cota(k) for k in range(1, 30)]
    assert valores[0] == 4 and valores == sorted(valores) and valores[1] == 16 / 3


def test_d_el_reinicio_de_un_las_vegas_sin_memoria_cuesta_T_mas_1_sobre_q():
    """§4.4: si el tiempo es c·Geom(p) (sin memoria), cortar y reiniciar no cuesta casi nada: E = T + 1/q exacto."""
    for p in (Fraction(1, 2), Fraction(1, 10), Fraction(1, 100)):
        c = 3
        T = c / p                                           # E[X] = c/p
        corte = 2 * T
        R = int(corte // c)
        d = E.dist_geometrica(p, c, R + 5)
        q, ec = E.exito_y_costo_con_corte(d, corte)
        assert q == 1 - (1 - p) ** R and ec == T * q
        assert E.tiempo_reiniciado_exacto(d, T) == T + 1 / q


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
