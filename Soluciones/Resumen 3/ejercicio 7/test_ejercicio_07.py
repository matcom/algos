"""
Casos de prueba del ejercicio 7.  Se corren con `python3 test_ejercicio_07.py`
(o con `pytest test_ejercicio_07.py`).  Cada prueba dice qué afirmación de
ejercicio-07.md respalda.
"""
import itertools
import math
import random
import statistics
from fractions import Fraction

from ejercicio_07 import (
    PHI, a_makespan, a_suma, celdas_exacta, celdas_fptas, ciclo_a_tsp, formula_al_azar,
    es_3part_valida, fptas_mochila, fuerza_bruta, held_karp, instancia_3part_perturbada,
    instancia_3part_si, makespan_decide, makespan_fuerza_bruta, meta_suma, mochila_decision,
    mochila_dp, mochila_valores, particion, particion_fuerza_bruta, sat_fuerza_bruta,
    suma_fuerza_bruta, suma_subconjuntos, suma_subconjuntos_bits, suma_subconjuntos_certificado,
    tam, tam_bin, tam_bin_3part, tam_bin_makespan, tam_suma, tam_tsp, tam_un, tam_un_3part,
    tam_un_makespan, tam_un_mochila, tiene_ciclo_ham, tres_particion_decide,
    triples_validos, valores_redondeados)


# ------------------------------------------------------------ tamaños y unario ------
def test_unario_nunca_es_mas_corto_que_binario():
    """§0: |I|_bin <= |I|_un, porque a >= bits(a) para todo a >= 1."""
    for a in range(1, 5000):
        assert tam_bin(a) <= tam_un(a)


def test_unario_es_exponencial_en_los_bits():
    """§0: el número 2^k ocupa k+2 símbolos en binario y 2^k+1 en unario."""
    for k in range(1, 30):
        assert tam_bin(2 ** k) == k + 2 and tam_un(2 ** k) == 2 ** k + 1


# ----------------------------------------------------- (a) los tres que quedan en P --
def test_a_suma_tabla_igual_a_fuerza_bruta():
    rng = random.Random(1)
    for _ in range(600):
        a = [rng.randint(1, 12) for _ in range(rng.randint(0, 9))]
        T = rng.randint(0, 50)
        assert suma_subconjuntos(a, T)[0] == suma_fuerza_bruta(a, T)


def test_a_suma_certificado_suma_T():
    rng = random.Random(2)
    vistos_si = 0
    for _ in range(400):
        a = [rng.randint(1, 15) for _ in range(rng.randint(1, 9))]
        T = rng.randint(1, 60)
        S = suma_subconjuntos_certificado(a, T)
        assert (S is not None) == suma_fuerza_bruta(a, T)
        if S is not None:
            vistos_si += 1
            assert len(set(S)) == len(S) and sum(a[i] for i in S) == T
    assert vistos_si > 50


def test_a_suma_version_de_bits_coincide():
    rng = random.Random(3)
    for _ in range(300):
        a = [rng.randint(1, 200) for _ in range(rng.randint(1, 15))]
        T = rng.randint(1, 1500)
        assert suma_subconjuntos_bits(a, T) == suma_subconjuntos(a, T)[0]


def test_a_suma_celdas_son_polinomiales_en_unario():
    """§1.1: celdas = m(T+1) <= N^2, con N el tamaño en unario de la entrada."""
    rng = random.Random(4)
    for _ in range(300):
        a = [rng.randint(1, 40) for _ in range(rng.randint(1, 20))]
        T = rng.randint(1, 400)
        N = tam(a, tam_un) + tam_un(T)
        assert suma_subconjuntos(a, T)[1] <= N * N


def test_a_particion_igual_a_fuerza_bruta():
    rng = random.Random(5)
    si = 0
    for _ in range(600):
        a = [rng.randint(1, 10) for _ in range(rng.randint(1, 10))]
        r = particion(a)[0]
        assert r == particion_fuerza_bruta(a)
        si += r
    assert 50 < si < 550                                   # la prueba ve las dos respuestas


def test_a_particion_suma_impar_es_no():
    assert particion([1, 2, 4])[0] is False and particion([5])[0] is False


def test_a_mochila_decision_igual_a_fuerza_bruta():
    rng = random.Random(6)
    for _ in range(500):
        n = rng.randint(1, 8)
        p = [rng.randint(1, 20) for _ in range(n)]
        v = [rng.randint(1, 20) for _ in range(n)]
        W = rng.randint(1, sum(p))
        opt = fuerza_bruta(p, v, W)
        for V in (opt, opt + 1, max(0, opt - 1)):
            assert mochila_decision(p, v, W, V)[0] == (V <= opt)


def test_a_mochila_celdas_polinomiales_en_unario():
    rng = random.Random(7)
    for _ in range(200):
        n = rng.randint(1, 15)
        p = [rng.randint(1, 30) for _ in range(n)]
        v = [rng.randint(1, 30) for _ in range(n)]
        W = rng.randint(1, sum(p))
        assert mochila_decision(p, v, W, 1)[1] <= tam_un_mochila(p, v, W) ** 2


def test_a_mochila_valores_igual_que_por_pesos():
    rng = random.Random(8)
    for _ in range(300):
        n = rng.randint(1, 8)
        p = [rng.randint(1, 15) for _ in range(n)]
        v = [rng.randint(1, 15) for _ in range(n)]
        W = rng.randint(1, sum(p))
        assert mochila_valores(p, v, W)[0] == mochila_dp(p, v, W) == fuerza_bruta(p, v, W)


# ------------------------------------------------ (a) 3-PARTICIÓN y makespan ---------
def test_a_tres_particion_oraculo():
    rng = random.Random(9)
    for B in (20, 24, 30):
        assert triples_validos(B)
        for q in (2, 3, 4):
            a = instancia_3part_si(q, B, rng)
            assert es_3part_valida(a, B) and tres_particion_decide(a, B)
    # una instancia válida sin solución: ninguna terna suma 24
    no = [7, 7, 7, 9, 9, 9]
    assert es_3part_valida(no, 24) and not tres_particion_decide(no, 24)


def test_a_makespan_dp_igual_a_fuerza_bruta():
    rng = random.Random(10)
    for _ in range(300):
        m = rng.randint(1, 3)
        t = [rng.randint(1, 9) for _ in range(rng.randint(1, 7))]
        B = rng.randint(max(t), sum(t))
        assert makespan_decide(t, m, B)[0] == makespan_fuerza_bruta(t, m, B)


def test_a_makespan_con_dos_maquinas_es_particion():
    """§1.5: con m = 2 y B = S/2 el makespan es PARTICIÓN, que ya está en P en unario."""
    rng = random.Random(11)
    for _ in range(400):
        a = [rng.randint(1, 12) for _ in range(rng.randint(1, 10))]
        S = sum(a)
        if S % 2 == 0:
            assert makespan_decide(a, 2, S // 2)[0] == particion(a)[0]


def test_a_makespan_m_fijo_estados_acotados_por_B_a_la_m_menos_1():
    """§1.5: con m fijo la tabla guarda m-1 cargas: a lo sumo (B+1)^(m-1) estados."""
    rng = random.Random(12)
    for m in (2, 3, 4):
        for _ in range(60):
            t = [rng.randint(1, 10) for _ in range(rng.randint(5, 25))]
            B = -(-sum(t) // m)
            _, maximo, _ = makespan_decide(t, m, B)
            assert maximo <= (B + 1) ** (m - 1)


def _mediana_estados(m, lo, hi, semilla, reps=6):
    rng = random.Random(semilla)
    xs = []
    for _ in range(reps):
        t = [rng.randint(lo, hi) for _ in range(3 * m)]
        xs.append(makespan_decide(t, m, -(-sum(t) // m))[1])
    return statistics.median(xs)


def test_a_makespan_m_libre_estados_crecen_exponencialmente():
    """§1.5 y figura 3: con números acotados por 12 (y por 20), los estados de la tabla crecen
    con m por un factor casi constante: miles de veces más con m = 8 que con m = 2."""
    for lo, hi, semilla in ((5, 12, 5), (8, 20, 5)):
        med = [_mediana_estados(m, lo, hi, semilla + m) for m in range(2, 9)]
        assert med[-1] >= 500 * med[0]
        # crece (casi) en cada paso: nunca baja a menos de la mitad
        assert all(b >= a / 2 for a, b in zip(med, med[1:]))
        # factor medio por máquina: mayor que 2 (exponencial, no polinomial)
        factor = (med[-1] / med[0]) ** (1 / 6)
        assert factor > 2


# --------------------------------------------------------- (a) TSP con 1 y 2 ---------
def test_a_tsp12_reduccion_correcta():
    """§1.6: costo <= n exactamente cuando hay ciclo hamiltoniano (cap. 19, teorema 4)."""
    rng = random.Random(13)
    si = 0
    for _ in range(150):
        n = rng.randint(4, 7)
        E = [e for e in itertools.combinations(range(n), 2) if rng.random() < 0.5]
        d, B = ciclo_a_tsp(n, E)
        r = held_karp(d) <= B
        assert r == tiene_ciclo_ham(n, E)
        si += r
    assert 10 < si < 140


def test_a_tsp12_unario_es_el_mismo_problema():
    """§1.6: las distancias valen 1 o 2, así que unario y binario ocupan lo mismo salvo el
    presupuesto B = n: N_un <= N_bin + n, y las dos son Theta(n^2)."""
    for n in range(3, 40):
        E = [(i, (i + 1) % n) for i in range(n)]
        d, B = ciclo_a_tsp(n, E)
        un, bi = tam_tsp(d, B, tam_un), tam_tsp(d, B, tam_bin)
        assert max(max(f) for f in d) <= 2          # (con n = 3 el ciclo es completo: todo vale 1)
        assert bi <= un <= bi + n
        assert un <= 3 * n * n


# ------------------------------------------------ (b) 3-SAT -> suma de subconjuntos ---
def test_b_meta_tiene_n_mas_k_digitos():
    rng = random.Random(14)
    for n in range(3, 12):
        for k in (2, n, 2 * n):
            f = formula_al_azar(n, k, rng)
            _, nums, T, meta = a_suma(f, n)
            assert T == meta_suma(n, k) and len(str(T)) == n + k and T >= 10 ** (n + k - 1)
            assert meta == [1] * n + [4] * k


def test_b_ejemplo_del_libro():
    """La fórmula del cap. 19, §8: diez números de cinco dígitos y meta 11 144."""
    filas, nums, T, _ = a_suma(PHI, 3)
    assert len(nums) == 10 and T == 11144 and all(len(str(x)) <= 5 for x in nums)
    assert tam_suma(nums, T, tam_un) == 33421 and tam_suma(nums, T, tam_bin) == 99


def test_b_salida_en_unario_es_exponencial():
    """§2.1: la salida ocupa entre 3·10^(n+k-1) y 4·10^(n+k-1) símbolos en unario, y solo
    O((n+k)^2) bits en binario."""
    rng = random.Random(15)
    for n in range(3, 21):
        for k in (2 * n, 4 * n):
            f = formula_al_azar(n, k, rng)
            _, nums, T, _ = a_suma(f, n)
            un = tam_suma(nums, T, tam_un)
            assert 3 * 10 ** (n + k - 1) <= un <= 4 * 10 ** (n + k - 1)
            assert tam_suma(nums, T, tam_bin) <= 4 * (n + k + 1) * (2 * n + 2 * k + 1)


def test_b_formula_exacta_del_tamano_unario():
    """§3.1: para una 3-CNF con tres variables distintas por cláusula, el tamaño unario de la
    salida es EXACTAMENTE (10^(n+k) - 10^k)/3 + 10(10^k - 1)/9 + 2n + 2k + 1."""
    rng = random.Random(99)
    for n in range(3, 25):
        for k in (1, 2, n, 2 * n, 4 * n):
            f = formula_al_azar(n, k, rng)
            _, nums, T, _ = a_suma(f, n)
            exacto = (10 ** (n + k) - 10 ** k) // 3 + 10 * (10 ** k - 1) // 9 + 2 * n + 2 * k + 1
            assert tam_suma(nums, T, tam_un) == exacto
    _, nums, T, _ = a_suma(PHI, 3)
    assert tam_suma(nums, T, tam_un) == 33300 + 110 + 11


def test_b_ningun_polinomio_acota_la_salida_unaria():
    """§2.1: para cada grado d = 1..6 hay un k a partir del cual la salida unaria supera
    |φ|^d (con n = k variables y |φ| = 3k(bits(n)+2) bits)."""
    for d in range(1, 7):
        cruces = []
        for k in range(3, 60):
            tam_formula = 3 * k * (k.bit_length() + 2)
            salida = 3 * 10 ** (2 * k - 1)            # cota inferior de la §2.1 con n = k
            cruces.append(salida > tam_formula ** d)
        primero = cruces.index(True)
        assert all(cruces[primero:])                 # y ya no vuelve a bajar
        assert primero + 3 <= 30


def _formula_corta(n, k, rng):
    """Cláusulas de 1 a 3 literales (la reducción las admite: la columna suma 0..3 y las
    holguras 1 y 2 completan hasta 4 desde cualquier t_j >= 1).  Con cláusulas cortas
    aparecen fórmulas insatisfacibles pequeñas, por ejemplo (x1)(¬x1)."""
    out = []
    for _ in range(k):
        vs = rng.sample(range(1, n + 1), rng.randint(1, min(3, n)))
        out.append([v if rng.random() < 0.5 else -v for v in vs])
    return out


def test_b_la_reduccion_sigue_siendo_correcta():
    """Antes de culparla de nada: la reducción decide bien, en las DOS direcciones.
    SAT <=> la tabla de suma de subconjuntos acepta (tabla de bits, T hasta ~10^7)."""
    assert not suma_subconjuntos_bits(*a_suma([[1], [-1]], 1)[1:3])          # (x1)(¬x1): no
    assert suma_subconjuntos_bits(*a_suma([[1], [1]], 1)[1:3])               # (x1)(x1): sí
    rng = random.Random(16)
    si = no = 0
    for _ in range(200):
        n = rng.choice([2, 3])
        f = _formula_corta(n, rng.randint(2, 5), rng)
        _, nums, T, _ = a_suma(f, n)
        sat = sat_fuerza_bruta(f, n)
        assert suma_subconjuntos_bits(nums, T) == sat
        si += sat
        no += not sat
    assert si > 50 and no > 20


def test_b_componer_con_la_tabla_cuesta_10_a_la_n_mas_k():
    """§2.2: decidir SAT con reducción + tabla toca (2n+2k)(T+1) celdas, y esa cantidad se
    multiplica por ~10 al agregar una cláusula: es exponencial en el tamaño de la fórmula."""
    for n in range(3, 11):
        for k in range(2, 20):
            c = lambda kk: (2 * n + 2 * kk) * (meta_suma(n, kk) + 1)
            assert 9.5 < c(k + 1) / c(k) < 12


# ------------------------------------- (b) 3-PARTICIÓN -> makespan en unario --------
def _instancias_3part(rng, cuantas):
    """Instancias válidas de 3-PARTICIÓN, todas perturbadas: ~70 % sí y ~30 % no."""
    out = []
    for _ in range(cuantas):
        B = rng.choice([20, 24, 30])
        q = rng.choice([2, 3, 4])
        out.append((instancia_3part_perturbada(q, B, rng), B))
    return out


def test_b_3part_a_makespan_es_correcta():
    """§2.3: 3-PARTICIÓN sí <=> makespan <= B, con dos oráculos independientes."""
    rng = random.Random(17)
    si = no = 0
    for a, B in _instancias_3part(rng, 400):
        assert es_3part_valida(a, B)
        r = tres_particion_decide(a, B)
        t, m, cota = a_makespan(a, B)
        assert makespan_decide(t, m, cota)[0] == r
        si += r
        no += not r
    assert si > 30 and no > 30                           # las dos direcciones se ejercitan


def test_b_3part_a_makespan_copia_los_numeros():
    rng = random.Random(18)
    for a, B in _instancias_3part(rng, 100):
        t, m, cota = a_makespan(a, B)
        assert t == a and m == len(a) // 3 and cota == B
        assert max(max(t), m, cota) <= max(max(a), len(a) // 3, B)


def test_b_3part_a_makespan_conserva_el_tamano_unario():
    """§2.3: N_out = N_in + q + 1 exactamente, y N_out <= 2 N_in; lo mismo en binario."""
    rng = random.Random(19)
    for a, B in _instancias_3part(rng, 200):
        q = len(a) // 3
        t, m, cota = a_makespan(a, B)
        assert tam_un_makespan(t, m, cota) == tam_un_3part(a, B) + q + 1
        assert tam_un_makespan(t, m, cota) <= 2 * tam_un_3part(a, B)
        assert tam_bin_makespan(t, m, cota) <= 2 * tam_bin_3part(a, B)


# ----------------------------------------------------------- (c) el FPTAS -----------
def test_c_fptas_sigue_cumpliendo_su_garantia_con_numeros_chicos():
    rng = random.Random(20)
    for eps in (Fraction(1, 2), Fraction(1, 4), Fraction(1, 10)):
        for _ in range(250):
            n = rng.randint(1, 8)
            p = [rng.randint(1, 30) for _ in range(n)]
            v = [rng.randint(1, 30) for _ in range(n)]
            W = rng.randint(1, sum(p))
            opt = mochila_dp(p, v, W)
            val, S = fptas_mochila(p, v, W, eps)
            assert sum(p[i] for i in S) <= W and sum(v[i] for i in S) == val
            assert val >= (1 - eps) * opt


def _instancia_mochila(rng, n, vmax):
    p = [rng.randint(1, 40) for _ in range(n)]
    v = [rng.randint(1, vmax) for _ in range(n)]
    return p, v, max(1, sum(p) // 2)


def test_c_eps_chico_el_fptas_no_achica_la_tabla():
    """§3.2: si mu = eps*vmax/n <= 1, cada v'_i >= v_i; la tabla del FPTAS es al menos tan
    grande como la exacta.  Y si mu >= 1, cada v'_i <= v_i: es más chica (o igual)."""
    rng = random.Random(21)
    vistos_chico = vistos_grande = 0
    for _ in range(600):
        n = rng.randint(2, 15)
        p, v, W = _instancia_mochila(rng, n, rng.choice([10, 50, 200]))
        eps = Fraction(1, rng.choice([2, 3, 5, 8, 16, 50, 200]))
        vr, caben = valores_redondeados(p, v, W, eps)
        vc = [v[i] for i in caben]
        mu = eps * max(vc) / len(caben)
        if mu <= 1:
            vistos_chico += 1
            assert all(a >= b for a, b in zip(vr, vc))
            assert celdas_fptas(p, v, W, eps) >= celdas_exacta(vc)
        if mu >= 1:
            vistos_grande += 1
            assert all(a <= b for a, b in zip(vr, vc))
            assert celdas_fptas(p, v, W, eps) <= celdas_exacta(vc)
    assert vistos_chico > 100 and vistos_grande > 100


def test_c_suma_de_valores_redondeados_entre_V_sobre_mu_menos_n_y_V_sobre_mu():
    rng = random.Random(22)
    for _ in range(400):
        n = rng.randint(2, 12)
        p, v, W = _instancia_mochila(rng, n, rng.choice([20, 100, 500]))
        eps = Fraction(1, rng.choice([2, 4, 10, 30]))
        vr, caben = valores_redondeados(p, v, W, eps)
        vc = [v[i] for i in caben]
        mu = eps * max(vc) / len(caben)
        V = sum(vc)
        assert V / mu - len(caben) < sum(vr) <= V / mu


def test_c_teorema_5_corre_al_reves_y_da_el_optimo():
    """§3.3: con eps = 1/(n*vmax + 1) el FPTAS devuelve el óptimo exacto (teorema 5), pero su
    tabla es mucho mayor que la exacta: no compite con el algoritmo de la §2 del cap. 23."""
    rng = random.Random(23)
    for _ in range(200):
        n = rng.randint(1, 7)
        p = [rng.randint(1, 15) for _ in range(n)]
        v = [rng.randint(1, 15) for _ in range(n)]
        W = rng.randint(max(p), sum(p))
        eps = Fraction(1, n * max(v) + 1)
        assert fptas_mochila(p, v, W, eps)[0] == fuerza_bruta(p, v, W)
        assert celdas_fptas(p, v, W, eps) >= celdas_exacta(v)


def test_c_el_exacto_es_polinomial_en_unario_y_el_fptas_tambien():
    """§3.1: en unario, V <= N, así que n(V+1) <= N^2 (exacto); y el FPTAS cuesta
    n * n * floor(n/eps) celdas como mucho: polinomial en N y 1/eps."""
    rng = random.Random(24)
    for _ in range(200):
        n = rng.randint(2, 15)
        p, v, W = _instancia_mochila(rng, n, rng.choice([10, 50, 100]))
        N = tam_un_mochila(p, v, W)
        assert celdas_exacta(v) <= N * N
        eps = Fraction(1, rng.choice([2, 5, 20]))
        caben = [i for i in range(n) if p[i] <= W]
        assert celdas_fptas(p, v, W, eps) <= len(caben) * (len(caben) * math.floor(len(caben) / eps) + 1)


# -------------------------------------------------------------------------------
if __name__ == "__main__":
    pruebas = [(nombre, f) for nombre, f in sorted(globals().items())
               if nombre.startswith("test_") and callable(f)]
    for nombre, f in pruebas:
        f()
        print(f"ok  {nombre}")
    print(f"\n{len(pruebas)} pruebas, todas pasan")
