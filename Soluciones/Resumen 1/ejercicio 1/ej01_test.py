"""
Casos de prueba del ejercicio 1.   Correr con:   python3 -m unittest ej01_test -v

Cada clase prueba una afirmación del ejercicio-01.md, y el nombre del test dice
cuál. Los números esperados que vienen del PDF (tabla de la sección 7 de la
conferencia 1, tabla exhaustiva de mergesort de la conferencia 5) están marcados.
"""

import math
import random
import unittest
from itertools import permutations

from ej01_factores import (
    ACELERACION, COSTOS, HORA, VARIANTES_CUADRATICAS, VARIANTES_NLOGN,
    cotas_factor_nlogn, factor, factor_nlogn, factor_potencia, lambert_w,
    mayor_n, n_nlogn_cerrado, peor_mergesort,
)
from ej01_conteo import (
    comparaciones_mergesort, experimento, mergesort, pares_iguales,
)


class TestBusquedaBinaria(unittest.TestCase):
    """`mayor_n` es la pieza sobre la que se apoya todo lo demás."""

    def test_casos_pequenos_a_mano(self):
        self.assertEqual(mayor_n(lambda n: n * n, 100), 10)     # 10² = 100 cabe
        self.assertEqual(mayor_n(lambda n: n * n, 99), 9)       # 10² = 100 ya no
        self.assertEqual(mayor_n(lambda n: n * n, 101), 10)
        self.assertEqual(mayor_n(lambda n: 2 ** n, 1023), 9)
        self.assertEqual(mayor_n(lambda n: 2 ** n, 1024), 10)

    def test_presupuesto_que_no_alcanza_ni_para_n_igual_1(self):
        # el programa original de la conferencia no cubría este caso
        self.assertEqual(mayor_n(lambda n: n * n, 0), 0)
        self.assertEqual(mayor_n(lambda n: 5 * n, 4), 0)

    def test_frontera_exacta_para_todos_los_costos(self):
        """Propiedad: costo(N) <= P < costo(N+1), con presupuestos al azar."""
        rng = random.Random(1)
        for nombre, c in COSTOS.items():
            for _ in range(200):
                P = 10 ** rng.uniform(1, 13)
                N = mayor_n(c, P)
                self.assertLessEqual(c(N), P, nombre)
                self.assertGreater(c(N + 1), P, nombre)

    def test_monotonia_en_el_presupuesto(self):
        """Más presupuesto nunca resuelve menos."""
        for nombre, c in COSTOS.items():
            previo = 0
            for e in range(1, 16):
                N = mayor_n(c, 10 ** e)
                self.assertGreaterEqual(N, previo, nombre)
                previo = N

    def test_tabla_de_la_seccion_7_de_la_conferencia_1(self):
        """Valores impresos en el PDF (3 cifras): n, n log n, n², n³, 2ⁿ."""
        esperado = {            # (actual, 1000x)
            "n": (3.6e12, 3.6e15),
            "n log n": (9.86e10, 7.8e13),
            "n^2": (1.9e6, 6e7),
            "n^3": (1.53e4, 1.53e5),
            "2^n": (41, 51),
        }
        for nombre, (a, b) in esperado.items():
            c = COSTOS[nombre]
            self.assertAlmostEqual(mayor_n(c, HORA) / a, 1, delta=0.01, msg=nombre)
            self.assertAlmostEqual(mayor_n(c, HORA * 1000) / b, 1, delta=0.01, msg=nombre)


class TestCuadratico(unittest.TestCase):
    """Θ(n²): el factor es sqrt(1000) ≈ 31,62."""

    def test_respuesta_del_ejercicio(self):
        f = factor(COSTOS["n^2"], HORA)
        self.assertAlmostEqual(f, math.sqrt(1000), delta=1e-3)
        self.assertAlmostEqual(f, 31.62, delta=0.01)

    def test_independiente_de_la_constante(self):
        """Cambiar c en c·n² cambia N pero no el factor."""
        for c in [1, 3, 10, 0.01, 1234.5]:
            f = factor(lambda n: c * n ** 2, HORA)
            self.assertAlmostEqual(f, math.sqrt(1000), delta=1e-3, msg=f"c = {c}")

    def test_independiente_del_presupuesto_base(self):
        for e in range(6, 22, 3):
            f = factor(COSTOS["n^2"], 10 ** e)
            self.assertAlmostEqual(f / math.sqrt(1000), 1, delta=1e-3, msg=f"10^{e}")

    def test_para_cualquier_aceleracion_es_raiz_de_a(self):
        for a in [2, 10, 100, 1000, 10 ** 6]:
            f = factor(COSTOS["n^2"], HORA, a)
            self.assertAlmostEqual(f / math.sqrt(a), 1, delta=1e-3, msg=f"a = {a}")

    def test_potencias_en_general(self):
        """n^k: el factor es a^(1/k).  (n, n², n³ de la tabla.)"""
        for k, nombre in [(1, "n"), (2, "n^2"), (3, "n^3")]:
            self.assertAlmostEqual(factor(COSTOS[nombre], HORA) / factor_potencia(k), 1, delta=1e-3)

    def test_exponencial_suma_en_vez_de_multiplicar(self):
        """2ⁿ: N' − N = ⌊log2 a⌋ o ⌈log2 a⌉ = 9 o 10, no un factor."""
        N, N2 = mayor_n(COSTOS["2^n"], HORA), mayor_n(COSTOS["2^n"], HORA * 1000)
        self.assertIn(N2 - N, (9, 10))
        self.assertEqual((N, N2), (41, 51))                     # tabla de la conferencia


class TestNlogn(unittest.TestCase):
    """Θ(n log n): el factor es < 1000 y depende del tamaño base."""

    def test_respuesta_del_ejercicio(self):
        f = factor(COSTOS["n log n"], HORA)
        self.assertAlmostEqual(f, 791.4, delta=0.1)
        self.assertLess(f, 1000)
        self.assertGreater(f, 31.62 * 20)       # mucho más que el cuadrático

    def test_forma_cerrada_con_lambert_coincide_con_la_busqueda_binaria(self):
        for P in [1e3, 1e6, 1e9, HORA, HORA * 1000, 1e20]:
            N = mayor_n(COSTOS["n log n"], P)
            # N es entero y la forma cerrada es real: difieren en menos de 1 unidad
            self.assertLess(abs(n_nlogn_cerrado(P) - N), 1, msg=f"P = {P:g}")
            self.assertLessEqual(N, n_nlogn_cerrado(P) + 1e-9 * N, msg=f"P = {P:g}")

    def test_lambert_w_cumple_su_definicion(self):
        for x in [1, 2, math.e, 10, 1e3, 1e12, 1e100, 1e300]:
            w = lambert_w(x)
            # w·e^w = x  <=>  w + ln w = ln x  (esta forma no desborda)
            self.assertAlmostEqual(w + math.log(w), math.log(x), delta=1e-12 * max(1.0, math.log(x)),
                                   msg=f"x = {x:g}")

    def test_ecuacion_de_punto_fijo(self):
        """f·(1 + log f / log N) = a se cumple con el f que devuelve la función."""
        for N in [10, 1e3, 1e6, 9.857e10, 1e20]:
            f = factor_nlogn(N)
            self.assertAlmostEqual(f * (1 + math.log(f) / math.log(N)), 1000, delta=1e-9)

    def test_formula_vs_busqueda_binaria_en_el_caso_del_ejercicio(self):
        N = mayor_n(COSTOS["n log n"], HORA)
        self.assertAlmostEqual(factor_nlogn(N) / factor(COSTOS["n log n"], HORA), 1, delta=1e-6)

    def test_cotas_demostradas(self):
        """a/(1 + log a / log N) < f < a, para muchos N y varios a."""
        for a in [2, 10, 100, 1000, 10 ** 6]:
            for N in [5, 10, 100, 1e4, 1e8, 1e12, 1e30]:
                inf, sup = cotas_factor_nlogn(N, a)
                f = factor_nlogn(N, a)
                self.assertLess(inf, f, f"a={a}, N={N:g}")
                self.assertLess(f, sup, f"a={a}, N={N:g}")

    def test_con_enteros_tambien_cumple_las_cotas(self):
        N = mayor_n(COSTOS["n log n"], HORA)
        inf, sup = cotas_factor_nlogn(N)
        self.assertTrue(inf < factor(COSTOS["n log n"], HORA) < sup)

    def test_el_factor_crece_con_el_tamano_base_y_tiende_a_a(self):
        valores = [factor_nlogn(10.0 ** e) for e in range(1, 60, 3)]
        self.assertEqual(valores, sorted(valores))               # creciente
        self.assertLess(valores[0], 300)                         # N = 10: ~289
        self.assertGreater(valores[-1], 940)                     # N = 10^58: casi 1000
        self.assertLess(valores[-1], 1000)                       # pero nunca llega

    def test_la_base_del_logaritmo_no_importa(self):
        """Mismo tamaño base N0 con log en base 2, e y 10: mismo factor."""
        N0 = 10 ** 6
        resultados = []
        for log in (math.log2, math.log, math.log10):
            c = lambda n, log=log: n * log(n)
            resultados.append(factor(c, c(N0)))
        for r in resultados[1:]:
            self.assertAlmostEqual(r / resultados[0], 1, delta=1e-5)

    def test_el_factor_es_menor_que_el_lineal_pero_mayor_que_el_cuadratico(self):
        lineal = factor(COSTOS["n"], HORA)
        nlogn = factor(COSTOS["n log n"], HORA)
        cuad = factor(COSTOS["n^2"], HORA)
        self.assertGreater(lineal, nlogn)
        self.assertGreater(nlogn, cuad)


class TestFamiliasTheta(unittest.TestCase):
    """Θ no fija el factor a tamaños finitos, pero sí en el límite (n²)."""

    def test_peor_caso_de_mergesort_coincide_con_la_tabla_exhaustiva(self):
        """Valores del PDF (conferencia 5, §3): peor caso recorriendo TODAS las permutaciones."""
        tabla = {2: 1, 3: 3, 4: 5, 5: 8, 6: 11, 7: 14, 8: 17}
        for n, w in tabla.items():
            self.assertEqual(peor_mergesort(n), w)

    def test_peor_caso_de_mergesort_contra_enumeracion_propia(self):
        """Recomputamos la tabla corriendo el mergesort sobre todas las permutaciones."""
        for n in range(2, 8):
            peor = max(comparaciones_mergesort(list(P)) for P in permutations(range(n)))
            self.assertEqual(peor, peor_mergesort(n), f"n = {n}")

    def test_peor_caso_de_mergesort_satisface_su_recurrencia(self):
        W = peor_mergesort
        for n in range(2, 3000):
            self.assertEqual(W(n), W(n // 2) + W(n - n // 2) + n - 1, f"n = {n}")

    def test_peor_caso_de_mergesort_es_no_decreciente(self):
        self.assertTrue(all(peor_mergesort(n) <= peor_mergesort(n + 1) for n in range(1, 5000)))

    def test_variantes_cuadraticas_convergen_a_raiz_de_1000(self):
        for nombre, c in VARIANTES_CUADRATICAS.items():
            f_grande = factor(c, 10 ** 24)
            self.assertAlmostEqual(f_grande / math.sqrt(1000), 1, delta=1e-3, msg=nombre)

    def test_variantes_cuadraticas_con_terminos_menores_se_desvian_a_escala_chica(self):
        """Con presupuesto 10^6, n² + 1000n da un factor muy distinto de 31,62."""
        f = factor(VARIANTES_CUADRATICAS["n² + 1000 n"], 10 ** 6)
        self.assertGreater(f, 40)

    def test_variantes_nlogn_quedan_en_la_banda_demostrada(self):
        """Cada variante tiene su propio N base; aun así f < 1000 y f > cota con su N."""
        for nombre, c in VARIANTES_NLOGN.items():
            N = mayor_n(c, HORA)
            f = factor(c, HORA)
            self.assertLess(f, 1000, nombre)
            self.assertGreater(f, 700, nombre)

    def test_mergesort_exacto_da_casi_el_mismo_factor_que_el_modelo_puro(self):
        f_puro = factor(COSTOS["n log n"], HORA)
        f_w = factor(peor_mergesort, HORA)
        self.assertAlmostEqual(f_w / f_puro, 1, delta=0.01)


class TestConteoReal(unittest.TestCase):
    """Corremos algoritmos de verdad y contamos operaciones."""

    def test_pares_iguales_cuenta_n_por_n_menos_1_sobre_2(self):
        for n in [0, 1, 2, 5, 50]:
            _, comparaciones = pares_iguales(list(range(n)))
            self.assertEqual(comparaciones, n * (n - 1) // 2)

    def test_pares_iguales_es_correcto(self):
        self.assertEqual(pares_iguales([1, 1, 1])[0], 3)
        self.assertEqual(pares_iguales([1, 2, 3])[0], 0)
        self.assertEqual(pares_iguales([4, 4, 7, 4])[0], 3)

    def test_mergesort_ordena_y_respeta_el_peor_caso(self):
        rng = random.Random(3)
        for n in [1, 2, 3, 10, 100, 1000]:
            A = [rng.random() for _ in range(n)]
            self.assertLessEqual(comparaciones_mergesort(A), peor_mergesort(n))

    def test_mil_veces_el_presupuesto_cuadratico(self):
        r = experimento()["cuadratico"]
        self.assertEqual(r["n1"], 3162)
        # n0 = 100 es chico: n(n−1)/2 vs n²/2 deja ~1 % de desvío, no más
        self.assertAlmostEqual(r["razon"] / 1000, 1, delta=0.02)

    def test_mil_veces_el_presupuesto_nlogn_con_el_modelo_puro(self):
        """
        Con el modelo n log n a secas y n0 = 100 el error es grande (~13 %), porque
        mergesort hace más bien n log n − 1,25 n y a n0 = 100 ese término pesa.
        Se acota con holgura y se documenta: lo que aprendemos es que Θ no ve ese término.
        """
        r = experimento()["nlogn"]
        self.assertGreater(r["razon"], 1000)
        self.assertLess(r["razon"], 1000 * 1.20)

    def test_mil_veces_el_presupuesto_nlogn_con_el_costo_exacto(self):
        """Usando W(n) en vez de n log n el error baja a ~3 %."""
        r = experimento()["nlogn_con_W"]
        self.assertAlmostEqual(r["razon"] / 1000, 1, delta=0.06)


if __name__ == "__main__":
    unittest.main(verbosity=2)
