"""
Casos de prueba del ejercicio 10.  `python3 test_ejercicio_10.py`  (o `pytest test_ejercicio_10.py`).
Cada prueba dice qué afirmación de ejercicio-10.md respalda.  Semillas fijas: todo es reproducible.
"""
import itertools
import math
import random
import time
from fractions import Fraction

from ejercicio_10 import (
    bateria_lpt, beneficios_noche, carga_optima, celdas_fptas, celdas_pesos, celdas_valores,
    christofides, christofides_edmonds, christofides_pasos, cierre, codicioso_densidad, cota_inferior,
    costo, distancias, doble_arbol, dos_opt, duraciones_noche, es_metrica, fptas_mochila,
    fuerza_bruta, gira_bruta, gira_optima, graham, held_karp, instancia_3particion,
    instancia_locales, k_largas, lpt, mkp_bruta, mochila_pesos, mochila_valores,
    mochilas_sucesivas, operaciones_held_karp, particion_a_mkp, peor_lpt, peso_arbol, prim,
    ptas_carga, reparto_optimo_peor_lpt, tres_particion, tres_particion_a_mkp, emparejamiento_minimo)

EPS = 1e-9


def es_perm(g, n):
    return sorted(g) == list(range(n))


# ============================================================ (a) makespan ===============
def test_a_graham_y_lpt_cumplen_su_razon_contra_el_oraculo():
    """Teorema 3 (2 - 1/m) y teorema 4 (4/3 - 1/(3m)) del cap. 21, contra el óptimo exacto."""
    rng = random.Random(1)
    for _ in range(1500):
        m = rng.randint(2, 4)
        t = [rng.randint(1, 20) for _ in range(rng.randint(m + 1, 9))]
        opt = carga_optima(t, m)
        assert graham(t, m)[0] <= (2 - Fraction(1, m)) * opt
        assert lpt(t, m)[0] <= (Fraction(4, 3) - Fraction(1, 3 * m)) * opt


def test_a_lpt_alcanza_exactamente_4_3_menos_1_3m():
    """La garantía no es teórica: con 2m+1 tareas 2m-1,2m-1,...,m+1,m+1,m,m,m, LPT = 4m-1 y OPT = 3m."""
    for m in range(2, 7):
        t = peor_lpt(m)
        assert len(t) == 2 * m + 1
        assert lpt(t, m)[0] == 4 * m - 1
        assert carga_optima(t, m) == 3 * m
        assert Fraction(4 * m - 1, 3 * m) == Fraction(4, 3) - Fraction(1, 3 * m)
    assert Fraction(lpt(peor_lpt(4), 4)[0], carga_optima(peor_lpt(4), 4)) == Fraction(5, 4)   # m = 4


def test_a_la_familia_de_peor_caso_es_justa_hasta_m_40():
    """Para cada m = 2..40: T = 3m^2, un reparto explícito con makespan 3m (que iguala la cota T/m, así que
    es el óptimo) y LPT = 4m-1: la razón es exactamente 4/3 - 1/(3m), la del teorema 4."""
    for m in range(2, 41):
        t = peor_lpt(m)
        assert sum(t) == 3 * m * m
        asign = reparto_optimo_peor_lpt(m)
        carga = [0] * m
        for j, i in enumerate(asign):
            carga[i] += t[j]
        assert all(c == 3 * m for c in carga)                     # las m cargas valen 3m
        assert cota_inferior(t, m) == 3 * m
        assert lpt(t, m)[0] == 4 * m - 1
        assert Fraction(4 * m - 1, 3 * m) == Fraction(4, 3) - Fraction(1, 3 * m)


def test_a_cota_inferior_es_cota():
    rng = random.Random(2)
    for _ in range(500):
        m = rng.randint(2, 4)
        t = [rng.randint(1, 20) for _ in range(rng.randint(m + 1, 9))]
        assert cota_inferior(t, m) <= carga_optima(t, m)


def test_a_lpt_certifica_su_propio_optimo_en_la_noche():
    """1000 noches de 200 trabajos y 4 servidores: LPT termina en la cota inferior en casi todas, y
    cuando una cota inferior coincide con un makespan alcanzable, ese makespan ES el óptimo."""
    filas = bateria_lpt(1000, n=200, m=4)
    assert all(L >= lb for L, lb in filas)                      # nada por debajo de una cota
    certificadas = sum(L == lb for L, lb in filas)
    assert certificadas == 990                                  # 990 de 1000 con óptimo demostrado
    assert all(L - lb <= 1 for L, lb in filas)                  # en las otras 10, a un minuto de la cota
    assert max(Fraction(L, lb) for L, lb in filas) < Fraction(101, 100)   # peor razón certificada < 1,01


def test_a_ptas_cumple_su_cota():
    """Teorema 7 del cap. 23: L <= (1 + (1 - 1/m) eps) OPT."""
    rng = random.Random(3)
    for eps in (Fraction(1, 2), Fraction(1, 3), Fraction(1, 4)):
        for _ in range(200):
            m = rng.randint(2, 3)
            t = [rng.randint(1, 30) for _ in range(rng.randint(m + 1, 10))]
            assert ptas_carga(t, m, eps)[0] <= (1 + (1 - Fraction(1, m)) * eps) * carga_optima(t, m)


def test_a_costo_del_ptas_con_m_4_y_con_m_200():
    # m = 4 (cap. 23, §11): k = m(q-1) tareas por fuerza bruta, m^k asignaciones
    esperado = {Fraction(1, 2): 4, Fraction(1, 3): 8, Fraction(1, 4): 12, Fraction(1, 5): 16, Fraction(1, 10): 36}
    for eps, k in esperado.items():
        assert k_largas(200, 4, eps) == k
    assert 4 ** 12 == 16_777_216 and 4 ** 16 == 4_294_967_296
    assert 4 ** 36 > 4.7e21
    # m = 200 con n = 200: ya para eps = 1/2 el esquema prueba TODAS las tareas
    for eps in (Fraction(1, 2), Fraction(1, 5), Fraction(1, 100)):
        assert k_largas(200, 200, eps) == 200
    assert k_largas(200, 200, Fraction(1)) == 0                 # eps = 1: Graham solo
    assert 200 * math.log10(200) > 460                          # 200^200 > 10^460


def test_a_el_ptas_solo_supera_a_lpt_con_eps_menor_que_un_tercio():
    m = 4
    lpt_cota = Fraction(4, 3) - Fraction(1, 3 * m)              # 5/4
    cota = lambda eps: 1 + (1 - Fraction(1, m)) * eps
    assert lpt_cota == Fraction(5, 4)
    assert cota(Fraction(1, 2)) == Fraction(11, 8) > lpt_cota   # peor que LPT
    assert cota(Fraction(1, 3)) == lpt_cota                     # igual
    assert cota(Fraction(1, 4)) == Fraction(19, 16) < lpt_cota  # mejor


def test_a_con_n_menor_o_igual_que_m_es_trivial():
    """Si hay un servidor por trabajo, cada uno va solo y OPT = mayor tarea; con m = 200 y 200 trabajos
    (la lectura literal del enunciado) no hay nada que decidir."""
    rng = random.Random(4)
    for _ in range(300):
        m = rng.randint(2, 8)
        t = [rng.randint(1, 50) for _ in range(rng.randint(1, m))]
        assert carga_optima(t, m) == max(t) == lpt(t, m)[0] == cota_inferior(t, m)
    t = duraciones_noche(random.Random(5), 200)
    assert lpt(t, 200)[0] == max(t)


def test_a_reduccion_de_3_particion_en_los_dos_sentidos():
    """Teorema 4 del cap. 23: 3-PARTICION <=> makespan <= B con m = q. Se prueba contra un
    oráculo de 3-partición que NO usa el makespan."""
    rng = random.Random(6)
    sies = nos = 0
    for q, B, lo, hi in ((2, 20, 6, 9), (3, 20, 6, 9), (3, 30, 8, 14)):
        for _ in range(40):
            a = [rng.randint(lo, hi) for _ in range(3 * q)]
            if sum(a) != q * B:
                continue
            si = tres_particion(a, q, B)
            assert (carga_optima(a, q) == B) == si
            sies += si
            nos += not si
    assert sies > 0 and nos > 0                                 # la prueba vio los dos casos
    for positiva in (True, False):
        a = instancia_3particion(random.Random(7), 3, 20, positiva)
        assert all(5 < x < 10 for x in a) and sum(a) == 60       # B/4 < a_i < B/2
        assert (carga_optima(a, 3) == 20) == positiva


def test_a_con_m_200_lpt_sigue_siendo_casi_optimo_en_la_practica():
    """Con 200 servidores y 5 000 trabajos la garantía de LPT es 4/3 - 1/600; medido contra la cota inferior."""
    rng = random.Random(8)
    t = duraciones_noche(rng, 5000)
    L, lb = lpt(t, 200)[0], cota_inferior(t, 200)
    assert L >= lb and Fraction(L, lb) < Fraction(105, 100)
    assert Fraction(4, 3) - Fraction(1, 600) < Fraction(4, 3)


# ============================================================ (b) mochila ================
def test_b_tabla_por_pesos_igual_fuerza_bruta():
    rng = random.Random(9)
    for _ in range(800):
        n = rng.randint(1, 8)
        p = [rng.randint(1, 30) for _ in range(n)]
        v = [rng.randint(1, 100) for _ in range(n)]
        W = rng.randint(1, sum(p))
        valor, S = mochila_pesos(p, v, W)
        assert valor == fuerza_bruta(p, v, W)
        assert sum(p[i] for i in S) <= W and sum(v[i] for i in S) == valor


def test_b_dos_tablas_exactas_coinciden_en_la_noche_de_200():
    """La tabla por pesos (nuestra) y la por valores (cap. 23, §2) son dos algoritmos exactos distintos."""
    rng = random.Random(10)
    for _ in range(6):
        dur = duraciones_noche(rng)
        ben = beneficios_noche(rng, dur)
        v1, S1 = mochila_pesos(dur, ben, 480)
        v2, S2 = mochila_valores(dur, ben, 480)
        assert v1 == v2
        for S, v in ((S1, v1), (S2, v2)):
            assert sum(dur[i] for i in S) <= 480 and sum(ben[i] for i in S) == v


def test_b_cuantas_celdas_cuesta_cada_tabla():
    """Una noche fija (semilla 11): la tabla por pesos es la más barata, incluso contra el FPTAS."""
    rng = random.Random(11)
    dur = duraciones_noche(rng)
    ben = beneficios_noche(rng, dur)
    assert (sum(dur), sum(ben), max(dur), max(ben)) == (2124, 2714, 56, 82)
    assert celdas_pesos(200, 480) == 96_200
    assert celdas_valores(ben) == 543_000                              # por valores: 5,6 veces más
    assert celdas_fptas(dur, ben, 480, Fraction(1, 2)) == 2_628_600    # FPTAS eps = 1/2: 27 veces más
    assert celdas_fptas(dur, ben, 480, Fraction(1, 10)) == 13_220_000  # eps = 1/10: 137 veces más
    assert celdas_fptas(dur, ben, 480, Fraction(1, 100)) == 132_370_200


def test_b_fptas_cumple_1_menos_eps_pero_no_hace_falta():
    rng = random.Random(12)
    for _ in range(4):
        dur = duraciones_noche(rng)
        ben = beneficios_noche(rng, dur)
        opt = mochila_pesos(dur, ben, 480)[0]
        for eps in (Fraction(1, 2), Fraction(1, 10)):
            val, S = fptas_mochila(dur, ben, 480, eps)
            assert sum(dur[i] for i in S) <= 480 and val >= (1 - eps) * opt


def test_b_el_codicioso_por_densidad_no_tiene_razon():
    """El error de leer «los de más beneficio» como un goloso: (p=1, v=2) y (p=W, v=W)."""
    for W in (10, 480, 10_000):
        p, v = [1, W], [2, W]
        valor, S = codicioso_densidad(p, v, W)
        assert valor == 2 and S == [0]
        assert mochila_pesos(p, v, W)[0] == W
        assert Fraction(W, valor) == Fraction(W, 2)                # la razón crece sin cota con W


def test_b_el_codicioso_nunca_supera_a_la_tabla_y_a_veces_pierde():
    rng = random.Random(13)
    estrictas = 0
    for _ in range(300):
        dur = duraciones_noche(rng, 30)
        ben = beneficios_noche(rng, dur)
        g, S = codicioso_densidad(dur, ben, 200)
        d = mochila_pesos(dur, ben, 200)[0]
        assert sum(dur[i] for i in S) <= 200 and g <= d
        estrictas += g < d
    assert estrictas > 0


def test_b_discretizar_las_duraciones_hacia_arriba_conserva_la_factibilidad():
    """Duraciones reales -> minutos enteros: techo en las duraciones, piso en la capacidad."""
    rng = random.Random(14)
    for _ in range(200):
        real = [rng.uniform(0.2, 90) for _ in range(rng.randint(1, 12))]
        W_real = 480.0
        ent = [math.ceil(x) for x in real]
        W_ent = math.floor(W_real)
        if sum(ent) <= W_ent:
            assert sum(real) <= W_real


def test_b_mochila_multiple_fuertemente_np_dura_por_3_particion():
    """Construcción de la §3b: con m = q servidores de capacidad B y a_i como duración y beneficio,
    se alcanza el valor q*B si y solo si hay 3-partición. Oráculo: (m+1)^n asignaciones."""
    for q, B, positiva in ((2, 20, True), (2, 20, False), (3, 20, True), (3, 20, False)):
        a = instancia_3particion(random.Random(15), q, B, positiva)
        p, v, caps, objetivo = tres_particion_a_mkp(a, q, B)
        assert objetivo == q * B
        assert (mkp_bruta(p, v, caps) == objetivo) == positiva == tres_particion(a, q, B)


def test_b_mochila_multiple_sin_fptas_ni_con_m_fijo():
    """Construcción de la §3b: PARTICION -> mochila múltiple con m servidores de capacidad S, n números
    y m-2 rellenos de duración S, todos con beneficio 1. Se aceptan los n+m-2 trabajos <=> hay partición."""
    rng = random.Random(16)
    vistos = {True: 0, False: 0}
    for m in (2, 3, 4):
        for _ in range(25):
            n = rng.randint(3, 5) if m < 4 else rng.randint(3, 4)
            a = [rng.randint(1, 9) for _ in range(n)]
            if sum(a) % 2:
                continue
            S = sum(a) // 2
            hay = any(sum(a[i] for i in sub) == S
                      for k in range(n + 1) for sub in itertools.combinations(range(n), k))
            p, v, caps, objetivo = particion_a_mkp(a, m)
            assert objetivo == n + m - 2 and caps == [S] * m
            assert (mkp_bruta(p, v, caps) == objetivo) == hay
            vistos[hay] += 1
    assert vistos[True] > 0 and vistos[False] > 0


def test_b_mochilas_sucesivas_es_factible_y_nunca_pasa_del_optimo():
    rng = random.Random(17)
    peor = Fraction(1)
    for _ in range(300):
        m = rng.randint(2, 3)
        n = rng.randint(m + 1, 7)
        p = [rng.randint(1, 12) for _ in range(n)]
        v = [rng.randint(1, 30) for _ in range(n)]
        caps = [rng.randint(5, 20) for _ in range(m)]
        val, asign = mochilas_sucesivas(p, v, caps)
        carga = [0] * m
        for i, s in asign.items():
            carga[s] += p[i]
        assert all(carga[s] <= caps[s] for s in range(m))
        assert sum(v[i] for i in asign) == val
        opt = mkp_bruta(p, v, caps)
        assert val <= opt
        if opt:
            peor = min(peor, Fraction(val, opt))
    assert peor > 0       # no se afirma ninguna garantía: solo que en estas 300 entradas nunca devolvió 0


# ============================================================ (c) TSP ====================
def test_c_held_karp_igual_fuerza_bruta():
    rng = random.Random(18)
    for _ in range(150):
        n = rng.randint(4, 8)
        d = distancias([(rng.random(), rng.random()) for _ in range(n)])
        assert abs(held_karp(d) - gira_bruta(d)) < EPS


def test_c_la_reconstruccion_de_held_karp_es_un_recorrido_optimo():
    rng = random.Random(19)
    for _ in range(60):
        n = rng.randint(4, 10)
        d = distancias([(rng.random(), rng.random()) for _ in range(n)])
        c, g = gira_optima(d)
        assert es_perm(g, n) and g[0] == 0
        assert abs(costo(d, g) - c) < EPS and abs(c - held_karp(d)) < EPS


def test_c_cotas_del_cap_22_con_12_locales():
    """Lema 2 (árbol <= OPT), teorema 3 (doble árbol <= 2 OPT) y teorema 5 (Christofides <= 3/2 OPT),
    contra el óptimo exacto de Held-Karp, en 20 mapas de 12 locales."""
    rng = random.Random(20)
    peor_d = peor_c = 0.0
    for _ in range(20):
        _, d = instancia_locales(rng, 12)
        opt = held_karp(d)
        T = prim(d)
        assert peso_arbol(d, T) <= opt + EPS
        gd, gc = doble_arbol(d), christofides(d)
        assert es_perm(gd, 12) and es_perm(gc, 12)
        assert costo(d, gd) <= 2 * peso_arbol(d, T) + EPS <= 2 * opt + 2 * EPS
        assert costo(d, gc) <= 1.5 * opt + EPS
        peor_d, peor_c = max(peor_d, costo(d, gd) / opt), max(peor_c, costo(d, gc) / opt)
    assert peor_d <= 2 and peor_c <= 1.5


def test_c_cuenta_de_operaciones_12_contra_120():
    assert operaciones_held_karp(12) == 589_824
    ops = operaciones_held_karp(120)
    assert ops == 2 ** 120 * 14_400 and 1.9e40 < ops < 1.92e40
    anios = ops / 1e9 / (365.25 * 24 * 3600)                     # a mil millones de operaciones por segundo
    assert anios > 6e23
    assert ops // operaciones_held_karp(12) > 10 ** 34


def test_c_held_karp_12_locales_corre_en_segundos():
    _, d = instancia_locales(random.Random(21), 12)
    t0 = time.perf_counter()
    held_karp(d)
    assert time.perf_counter() - t0 < 20                         # cota muy holgada; el tiempo medido va en el texto


def test_c_emparejamiento_de_edmonds_coincide_con_la_dp_del_libro():
    rng = random.Random(22)
    for _ in range(40):
        n = rng.randint(6, 12)
        d = distancias([(rng.random(), rng.random()) for _ in range(n)])
        g, T, M = christofides_edmonds(d)
        impares = sorted({x for e in M for x in e})
        _, _, I, M_dp = christofides_pasos(d)
        assert impares == sorted(I)
        assert abs(sum(d[a][b] for a, b in M) - sum(d[a][b] for a, b in M_dp)) < EPS
        assert es_perm(g, n)


def test_c_ciento_veinte_locales_con_certificado_a_posteriori():
    """n = 120: Held-Karp es imposible, pero el lema 2 y el lema 4 dan cotas inferiores que se calculan:
    OPT >= w(T) y OPT >= 2 w(M).  Con ellas cada recorrido trae su propia razón certificada."""
    _, d = instancia_locales(random.Random(23), 120)
    T = prim(d)
    wT = peso_arbol(d, T)
    gd = doble_arbol(d)
    gc, T2, M = christofides_edmonds(d)
    wM = sum(d[a][b] for a, b in M)
    assert es_perm(gd, 120) and es_perm(gc, 120)
    assert costo(d, gd) <= 2 * wT + EPS                          # teorema 3
    assert costo(d, gc) <= wT + wM + EPS                         # teorema 5, antes de acotar
    cota = max(wT, 2 * wM)                                        # OPT >= esto (lemas 2 y 4)
    assert costo(d, gc) / cota <= 1.5 + EPS                       # certificado: razón <= 3/2 en esta entrada
    g2 = dos_opt(d, gd)
    assert es_perm(g2, 120) and costo(d, g2) <= costo(d, gd) + EPS
    g3 = dos_opt(d, gc)
    assert costo(d, g3) <= costo(d, gc) + EPS


def test_c_los_tiempos_de_caminata_reales_pueden_no_ser_metricos_y_el_cierre_lo_arregla():
    """Tabla de 5 locales en minutos: la cuesta hace que ir de A a C directo (14) cueste más que pasar
    por B (5 + 5). No es métrica; su cierre (cap. 22, ej. 6) sí, y solo baja lo que debía bajar."""
    d = [[0, 5, 14, 9, 8],
         [5, 0, 5, 9, 7],
         [14, 5, 0, 4, 9],
         [9, 9, 4, 0, 6],
         [8, 7, 9, 6, 0]]
    assert not es_metrica(d)
    D = cierre(d)
    assert es_metrica(D)
    assert D[0][2] == 10 < d[0][2]
    assert all(D[i][j] <= d[i][j] for i in range(5) for j in range(5))


def test_c_sin_desigualdad_triangular_no_hay_razon_constante():
    """Teorema 1 del cap. 22 con alfa = 2 sobre el grafo de Petersen (sin ciclo hamiltoniano) y el cubo
    (con él): el óptimo de la entrada construida separa los dos casos, justo en 2n."""
    def entrada(n, aristas, alfa):
        caro = (alfa - 1) * n + 2
        E = {frozenset(e) for e in aristas}
        return [[0 if i == j else 1 if frozenset((i, j)) in E else caro for j in range(n)] for i in range(n)]
    petersen = [(i, (i + 1) % 5) for i in range(5)] + [(i, i + 5) for i in range(5)] \
        + [(5 + i, 5 + (i + 2) % 5) for i in range(5)]
    cubo = [(u, u ^ b) for u in range(8) for b in (1, 2, 4) if u < u ^ b]
    assert held_karp(entrada(10, petersen, 2)) == 21 > 2 * 10
    assert held_karp(entrada(8, cubo, 2)) == 8 <= 2 * 8


if __name__ == "__main__":
    pruebas = [(nombre, f) for nombre, f in sorted(globals().items())
               if nombre.startswith("test_") and callable(f)]
    for nombre, f in pruebas:
        f()
        print(f"ok  {nombre}")
    print(f"\n{len(pruebas)} pruebas, todas pasan")
