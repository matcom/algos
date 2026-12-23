"""
Casos de prueba del ejercicio 5.  `python3 test_ejercicio_05.py` (o `pytest test_ejercicio_05.py`).

Ninguna prueba «demuestra» un teorema de complejidad (eso lo hace el texto); cada una ejecuta un
paso concreto de una demostración sobre instancias chicas, para que el paso no sea un acto de fe:
las reducciones separan los casos como se afirma, las aritmética de las constantes es exacta, y la
tabla de veredictos es coherente con la escalera P = NP ⇒ ¬ETH ⇒ ¬SETH.
"""
import math
import random
from fractions import Fraction

from ejercicio_05 import (
    ALFAS, VEREDICTOS, a_3cnf, a_suma, bits, costo_no_arista, dinur_safra_mayor_que_1_3606,
    distancias_kcenter, dominante_minimo, entrada_tsp, es_metrica, escalera_coherente, exponente,
    formula_al_azar, formula_k_al_azar, fptas_exacto_aritmetica, hamiltoniano, instancia_3p,
    kcenter_optimo, makespan_optimo, mayor_que_raiz2, menor_que_raiz2, n0_raiz, satisfacible,
    suma_fuerza_bruta, suma_tabla, todos_los_grafos, tres_particion, tsp_optimo)


# ================================================================ 0. la tabla de veredictos ====
def test_escalera_coherente():
    assert escalera_coherente(VEREDICTOS)


def test_escalera_detecta_incoherencias():
    malo = {"x": dict(pne=True, eth=False, seth=True)}       # refutar P≠NP sin refutar ETH: imposible
    assert not escalera_coherente(malo)
    malo = {"x": dict(pne=False, eth=True, seth=False)}      # refutar ETH sin refutar SETH: imposible
    assert not escalera_coherente(malo)


def test_tabla_de_veredictos_fijada():
    esperado = {
        "a": (False, False, False), "b": (False, True, True), "c": (False, False, False),
        "d": (False, False, True), "e": (True, True, True), "f": (True, True, True),
        "g": (False, False, False), "h": (True, True, True), "i": (False, False, False),
        "j": (True, True, True),
    }
    assert {k: (v["pne"], v["eth"], v["seth"]) for k, v in VEREDICTOS.items()} == esperado
    assert sorted(k for k, v in VEREDICTOS.items() if v["pne"]) == ["e", "f", "h", "j"]
    assert sorted(k for k, v in VEREDICTOS.items() if not v["seth"]) == ["a", "c", "g", "i"]


# ======================================================================= (h) TSP, razón n ====
def test_h_costo_para_alfa_n():
    for n in range(3, 40):
        c = costo_no_arista(n, ALFAS["n"](n))
        assert c == n * n - n + 2
        assert (n - 1) + c == n * n + 1 > n * n            # lo único que usa la demostración


def test_h_costo_general_cumple_la_desigualdad_clave():
    """(n − 1) + c > α(n)·n para toda α, entera o no: es el paso que el cap. 23, §12 dice que se usa."""
    for nombre, alfa in ALFAS.items():
        for n in range(3, 25):
            c = costo_no_arista(n, alfa(n))
            assert (n - 1) + c > alfa(n) * n, (nombre, n)


def test_h_c_cabe_en_pocos_bits():
    """La reducción es polinomial solo si c se escribe con poco: O(log n) bits para α = n,
    y aun para α = 2^n son n + O(log n) bits, polinomial en n."""
    for n in (10, 100, 1000, 10 ** 6):
        assert bits(costo_no_arista(n, Fraction(n))) <= 2 * math.log2(n) + 2
    for n in (10, 100, 500):
        assert bits(costo_no_arista(n, Fraction(2 ** n))) <= n + 2 * math.log2(n) + 3


def test_h_brecha_exhaustiva_todos_los_grafos_n_hasta_5():
    """Para TODO grafo de 3, 4 y 5 vértices y cada α de la tabla: si hay ciclo hamiltoniano, OPT = n;
    si no, OPT ≥ α n + 1.  Así «costo ≤ α n» decide hamiltoniano."""
    total = 0
    for n in (3, 4, 5):
        for aristas in todos_los_grafos(n):
            ham = hamiltoniano(n, aristas)
            for nombre, alfa in ALFAS.items():
                a = alfa(n)
                opt = tsp_optimo(entrada_tsp(n, aristas, a))
                if ham:
                    assert opt == n
                else:
                    assert opt >= a * n + 1, (n, aristas, nombre)
                assert (opt <= a * n) == ham
                total += 1
    assert total == 6 * (8 + 64 + 1024)


def test_h_brecha_en_muestras_n6_n7():
    rng = random.Random(7)
    for n, muestras in ((6, 200), (7, 80)):
        pares = [(i, j) for i in range(n) for j in range(i + 1, n)]
        for _ in range(muestras):
            aristas = [p for p in pares if rng.random() < 0.55]
            ham = hamiltoniano(n, aristas)
            for nombre in ("2", "n", "2ⁿ"):
                a = ALFAS[nombre](n)
                opt = tsp_optimo(entrada_tsp(n, aristas, a))
                assert (opt <= a * n) == ham


def test_h_casi_hamiltonianos():
    """El caso difícil: un ciclo al que le falta UNA arista (un camino) no es hamiltoniano, y la
    reducción lo separa por un solo tramo caro."""
    for n in range(4, 8):
        camino = [(i, i + 1) for i in range(n - 1)]
        assert not hamiltoniano(n, camino)
        a = ALFAS["n"](n)
        opt = tsp_optimo(entrada_tsp(n, camino, a))
        assert opt == (n - 1) + costo_no_arista(n, a) == n * n + 1
        ciclo = camino + [(0, n - 1)]
        assert hamiltoniano(n, ciclo) and tsp_optimo(entrada_tsp(n, ciclo, a)) == n


def test_h_cualquier_salida_permitida_del_algoritmo_decide():
    """Un algoritmo de razón α devuelve un costo v con OPT ≤ v ≤ α·OPT. Con la regla «v ≤ α n» la
    respuesta es la correcta para TODO v permitido, en particular en los dos extremos."""
    for n in (4, 5):
        for aristas in todos_los_grafos(n):
            ham = hamiltoniano(n, aristas)
            a = ALFAS["n"](n)
            opt = tsp_optimo(entrada_tsp(n, aristas, a))
            for v in (opt, int(a * opt)):                   # mejor y peor salida permitidas
                assert (v <= a * n) == ham


def test_h_con_costo_fijo_no_alcanza():
    """Por qué c tiene que crecer con α: con el costo de α = 2 (c = n + 2) un algoritmo de razón n
    puede devolver, en un grafo hamiltoniano, un costo mayor que el óptimo de uno que no lo es."""
    for n in range(4, 12):
        c2 = costo_no_arista(n, ALFAS["2"](n))
        peor_si_ham = n * n                                 # lo máximo que puede devolver (razón n, OPT = n)
        mejor_si_no_ham = (n - 1) + c2                      # = 2n + 1
        assert mejor_si_no_ham <= peor_si_ham               # los rangos se solapan: no separa


# ===================================================================== (f) k-center métrico ====
def test_f_distancias_son_metrica_en_todos_los_grafos_n_hasta_5():
    for n in (2, 3, 4, 5):
        for aristas in todos_los_grafos(n):
            assert es_metrica(distancias_kcenter(n, aristas))


def test_f_optimo_1_si_y_solo_si_hay_dominante_de_tamano_k():
    cuenta = 0
    for n in (3, 4, 5):
        for aristas in todos_los_grafos(n):
            gamma = dominante_minimo(n, aristas)
            d = distancias_kcenter(n, aristas)
            for k in range(1, n):
                opt = kcenter_optimo(d, k)
                assert opt in (1, 2)                         # sin término medio
                assert (opt == 1) == (gamma <= k)
                cuenta += 1
    assert cuenta == 2 * 8 + 3 * 64 + 4 * 1024                  # n=3: k=1,2; n=4: k=1..3; n=5: k=1..4


def test_f_un_algoritmo_mejor_que_2_decide_dominante():
    """Cualquier conjunto de k centros con radio ≤ (2 − ε)·OPT tiene radio ≤ 1 exactamente cuando OPT ≤ 1,
    para ε = 0,1 (el caso (f): razón 1,9) y también para ε = 0,001."""
    import itertools
    for razon in (Fraction(19, 10), Fraction(1999, 1000)):
        for n in (3, 4, 5):
            for aristas in todos_los_grafos(n):
                d = distancias_kcenter(n, aristas)
                for k in range(1, n):
                    opt = kcenter_optimo(d, k)
                    for C in itertools.combinations(range(n), k):
                        r = max(min(d[v][c] for c in C) for v in range(n))
                        if r <= razon * opt:                 # C es una salida permitida del algoritmo
                            assert (r <= 1) == (opt <= 1)


# ========================================================== (e) makespan: 3-PARTICIÓN y FPTAS ====
def test_e_tres_particion_es_makespan_B():
    rng = random.Random(3)
    visto_si = visto_no = 0
    for q, B in ((2, 20), (2, 30), (3, 20), (3, 26), (3, 30), (4, 20)):
        for si in (True, False):
            for _ in range(4):
                a = instancia_3p(q, B, rng, si)
                if a is None:
                    continue
                hay = tres_particion(a, B)
                assert hay == si
                opt = makespan_optimo(a, q)
                assert (opt == B) == hay                      # 3-partición ⇔ makespan B
                assert opt >= B                               # las cargas suman qB en q máquinas
                if not hay:
                    assert opt >= B + 1                       # la brecha entera
                    visto_no += 1
                else:
                    visto_si += 1
    assert visto_si > 10 and visto_no > 5


def test_e_la_reduccion_no_agranda_los_numeros():
    """Teorema 4: el mayor número de la instancia de makespan es max(max a_i, q) ≤ B."""
    rng = random.Random(5)
    for q, B in ((2, 20), (3, 26), (4, 30)):
        a = instancia_3p(q, B, rng, True)
        assert max(max(a), q) <= B


def test_e_brecha_decide_con_epsilon_menor_que_1_sobre_B():
    """Prueba directa: con ε = 1/(B+1) < 1/B, (1+ε)·B < B+1, así que un (1+ε)-aproximador devuelve ≤ B
    en las afirmativas (OPT = B) y ≥ B+1 en las negativas (OPT ≥ B+1)."""
    for B in range(8, 200):
        eps = Fraction(1, B + 1)
        assert (1 + eps) * B < B + 1
        assert Fraction(1, B + 1) < Fraction(1, B)


def test_e_aritmetica_del_teorema_5():
    """Con ε = 1/(r+1) y OPT ≤ r, todo entero c con OPT ≤ c ≤ (1+ε)OPT es OPT."""
    for r in (1, 2, 3, 10, 57, 200):
        assert fptas_exacto_aritmetica(r)


def test_e_sin_integridad_la_aritmetica_falla():
    """Con ε demasiado grande (1/2), c puede ser mayor que OPT: por eso hace falta 1/(r+1)."""
    eps = Fraction(1, 2)
    assert any(c > opt and c <= (1 + eps) * opt for opt in range(2, 10) for c in range(opt, 3 * opt))


# ======================================================== (g) suma de subconjuntos, T ≤ n^5 ====
def test_g_tabla_correcta_contra_fuerza_bruta():
    rng = random.Random(11)
    for _ in range(300):
        n = rng.randint(0, 9)
        a = [rng.randint(1, 30) for _ in range(n)]
        T = rng.randint(0, 60)
        assert suma_tabla(a, T)[0] == suma_fuerza_bruta(a, T)


def test_g_tiempo_polinomial_cuando_T_es_n_a_la_5():
    """celdas ≤ n·T = n^6 con T = n^5: polinomial en el número de números."""
    rng = random.Random(2)
    for n in range(1, 8):
        T = n ** 5
        a = [rng.randint(1, T) for _ in range(n)]
        _, celdas = suma_tabla(a, T)
        assert celdas <= n * T == n ** 6


def test_g_numeros_enormes_se_descartan_sin_costo():
    """Los a_i > T no pueden usarse: un número de 100 000 bits no cambia la tabla ni su costo."""
    base = [3, 5, 8, 13]
    T = 21
    ok0, c0 = suma_tabla(base, T)
    ok1, c1 = suma_tabla(base + [10 ** 30000, 2 ** 100000], T)
    assert (ok0, c0) == (ok1, c1)


def test_g_la_reduccion_de_3sat_es_correcta():
    rng = random.Random(4)
    for n in (3, 4):
        for k in (1, 2, 3):
            for _ in range(12):
                F = formula_al_azar(n, k, rng)
                nums, T = a_suma(F, n)
                assert len(nums) == 2 * n + 2 * k
                assert suma_fuerza_bruta(nums, T) == satisfacible(F, n)


def test_g_la_meta_de_la_reduccion_es_exponencial():
    """T ≈ 1,1·10^(n+k−1) contra N^5, con N = 2n + 2k números y k = n. Para fórmulas chicas T ≤ N^5
    (ahí la tabla sirve); desde n = 4 T supera a N^5 y la distancia crece sin límite."""
    def meta(n):
        k = n
        T = int("1" * n + "4" * k)                              # n unos y k cuatros: la meta del cap. 19, §8
        return T, (2 * n + 2 * k) ** 5
    assert all(meta(n)[0] <= meta(n)[1] for n in range(1, 4))
    assert all(meta(n)[0] > meta(n)[1] for n in range(4, 81))
    razones = [meta(n)[0] / meta(n)[1] for n in range(4, 81)]
    assert all(r2 > r1 for r1, r2 in zip(razones, razones[1:]))


def test_g_la_meta_coincide_con_la_del_libro():
    nums, T = a_suma([(1, -2, 3), (-1, 2, 3)], 3)
    assert T == 11144 and len(nums) == 10                      # §8 del cap. 19: diez números y meta 11 144
    assert nums[:6] == [10010, 10001, 1001, 1010, 111, 100]


def test_g_inflar_n_con_relleno_no_es_polinomial():
    """Para que T ≤ N'^5 con T ≈ 10^(n+k−1) hacen falta N' ≥ 10^((n+k−1)/5) números: exponencial en n + k."""
    rellenos = [10 ** ((s - 1) / 5) for s in (20, 50, 100, 200)]
    assert all(r2 > 10 ** 2 * r1 for r1, r2 in zip(rellenos, rellenos[1:]))      # crece exponencialmente
    for s in (50, 100, 200):
        assert 10 ** ((s - 1) / 5) > (2 * s) ** 3                                  # y supera todo polinomio chico


# ==================================================================== (i), (j) vertex cover ====
def test_vc_umbrales_exactos():
    assert menor_que_raiz2(Fraction(14, 10))                    # 1,4 < √2
    assert mayor_que_raiz2(Fraction(15, 10))                    # 1,5 > √2
    assert mayor_que_raiz2(2)                                   # la razón 2 del cap. 21 está por encima
    assert not menor_que_raiz2(Fraction(15, 10))
    assert Fraction(14, 10) ** 2 == Fraction(196, 100) < 2


def test_vc_j_tiene_epsilon():
    """1,4 ≤ √2 − ε para algún ε > 0 (ε = 0,01 sirve porque 1,41 < √2): el teorema √2 − ε lo cubre."""
    assert menor_que_raiz2(Fraction(14, 10) + Fraction(1, 100))


def test_vc_dinur_safra_no_alcanza_para_1_4():
    assert dinur_safra_mayor_que_1_3606()                       # el umbral exacto está por encima de 1,3606
    assert Fraction(14, 10) > Fraction(13606, 10000)            # y 1,4 queda por encima: Dinur-Safra solo NO basta
    assert Fraction(136, 100) < Fraction(13606, 10000)          # 1,36 sí quedaría cubierto


def test_vc_i_esta_en_la_zona_abierta():
    """1,5 > √2 y 1,5 < 2: entre √2 y 2 «no se sabe» (cap. 23, §12)."""
    assert mayor_que_raiz2(Fraction(3, 2)) and Fraction(3, 2) < 2


# ============================================================ (a)-(d) exponentes y ETH/SETH ====
def test_a_el_exponente_es_lineal_en_k_no_o_de_k():
    d = exponente(1.1)
    assert abs(d - 0.13750352374993502) < 1e-12
    for k in (10, 10 ** 3, 10 ** 6):
        assert abs(math.log2(1.1 ** min(k, 5000)) / min(k, 5000) - d) < 1e-9   # cociente constante
    for k in (10 ** 2, 10 ** 4, 10 ** 6):
        assert math.sqrt(k) / k <= 0.1 + 1e-12 and math.sqrt(k) / k < d  # √k/k → 0, 1,1^k no


def test_b_raiz_de_N_es_2_a_la_o_de_N():
    for eps in (Fraction(1, 2), Fraction(1, 10), Fraction(1, 100), Fraction(1, 1000)):
        N0 = n0_raiz(float(eps))
        assert all(math.sqrt(N) <= float(eps) * N for N in (N0, N0 + 1, 2 * N0, 10 * N0))
        assert math.sqrt(N0 - 1) > float(eps) * (N0 - 1)        # y N0 es el primero que sirve


def test_c_exponente_de_1_3():
    d = exponente(1.3)
    assert 0.378 < d < 0.379 and d > 0                           # s_3 ≤ 0,3785 es compatible con s_3 > 0
    assert d < exponente(1.308)                                  # mejoraría la cota conocida, sin tocar la ETH


def test_d_exponente_de_1_99():
    eps0 = 1 - exponente(1.99)
    assert 0.0072 < eps0 < 0.0073                                # techo uniforme 1 − ε0 < 1 para todo k


def test_d_contraste_bases_que_dependen_de_k_no_refutan_la_seth():
    """Una familia de exponentes 1 − 1/k es < 1 para cada k pero su límite es 1: compatible con la SETH.
    Un techo uniforme 0,99277 no lo es."""
    eps0 = 1 - exponente(1.99)
    k_malo = math.ceil(1 / eps0) + 1
    assert all(1 - 1 / k < 1 for k in range(2, 10 ** 5))
    assert 1 - 1 / k_malo > 1 - eps0                              # la familia supera el techo uniforme
    assert exponente(1.99) < 1 - 1 / k_malo


def test_escalera_formula_3sat_tiene_tamano_polinomial_en_n():
    """P = NP ⇒ s_3 = 0: una fórmula sin cláusulas repetidas tiene a lo sumo 8·C(n,3) ≤ 8n³ cláusulas."""
    for n in range(3, 60):
        assert 8 * math.comb(n, 3) <= 8 * n ** 3


def test_escalera_division_de_clausulas_es_equisatisfacible():
    """Paso del lema ¬ETH ⇒ ¬SETH: cada cláusula de j > 3 literales pasa a j − 2 de tres literales con
    j − 3 variables nuevas; la satisfacibilidad se conserva y n' ≤ n + (k − 3)·m."""
    rng = random.Random(8)
    for _ in range(200):
        k = rng.randint(4, 5)
        n = rng.randint(k, 6)                                    # hay variables distintas para cláusulas de k literales
        m = rng.randint(1, 3)
        F = formula_k_al_azar(n, m, k, rng)
        G, n2 = a_3cnf(F, n)
        assert all(len(c) == 3 for c in G)
        assert n2 <= n + (k - 3) * m
        assert satisfacible(F, n) == satisfacible(G, n2)


if __name__ == "__main__":
    pruebas = [(nombre, f) for nombre, f in sorted(globals().items()) if nombre.startswith("test_") and callable(f)]
    for nombre, f in pruebas:
        f()
        print(f"ok  {nombre}")
    print(f"\n{len(pruebas)} pruebas, todas pasan")
