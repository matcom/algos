"""
Casos de prueba del ejercicio 9.   Correr con:   python3 -m unittest ej09_test -v

Cada clase prueba una afirmación de ejercicio-09.md.
"""

import unittest
from math import comb

from ej09_mezcla import (
    GENERADORES, MEZCLAS, adversario, correr, es_correcta_en, gen_a_despues_de_b, gen_al_azar,
    gen_b_despues_de_a, gen_con_repetidos, gen_maximo_plantado_en_a, intercaladas,
    mezcla_con_insercion_binaria, mezcla_estandar, mezcla_optimizada, pares_vecinos,
    tasa_de_fallo, todas_las_entradas,
)


class TestMezclaEstandar(unittest.TestCase):
    """La referencia: la mezcla de la conferencia 5."""

    def test_ordena_todas_las_entradas_hasta_n_8(self):
        for n in range(1, 9):
            for A, B in todas_las_entradas(n):
                self.assertTrue(es_correcta_en(mezcla_estandar, A, B), (A, B))

    def test_peor_caso_es_2n_menos_1(self):
        for n in range(1, 9):
            peor = max(correr(mezcla_estandar, A, B)[1] for A, B in todas_las_entradas(n))
            self.assertEqual(peor, 2 * n - 1, n)

    def test_en_la_intercalada_compara_exactamente_los_pares_de_vecinos(self):
        for n in range(1, 10):
            r = adversario(mezcla_estandar, n)
            self.assertEqual(r["comparaciones"], 2 * n - 1)
            self.assertEqual(r["sin_comparar"], [])


class TestOptimizadaConteo(unittest.TestCase):
    """Pregunta 1: ¿cuántas comparaciones en el peor caso?  Respuesta: 2n − 2."""

    def test_casos_a_mano(self):
        self.assertEqual(correr(mezcla_optimizada, [1], [2])[1], 0)             # n = 1: ninguna
        self.assertEqual(correr(mezcla_optimizada, [1, 3], [2, 4])[1], 1)
        # B se agota con dos elementos de A todavía sin sacar: 2n − 2 = 2
        self.assertEqual(correr(mezcla_optimizada, [3, 4], [1, 2])[1], 2)

    def test_peor_caso_exacto_por_fuerza_bruta_n_hasta_9(self):
        """Todas las entradas posibles: el máximo es exactamente 2n − 2, ni más ni menos."""
        for n in range(1, 10):
            peor = max(correr(mezcla_optimizada, A, B)[1] for A, B in todas_las_entradas(n))
            self.assertEqual(peor, 2 * n - 2, n)

    def test_nunca_mas_que_la_estandar_y_a_veces_menos(self):
        for n in range(1, 8):
            menos = 0
            for A, B in todas_las_entradas(n):
                co, ce = correr(mezcla_optimizada, A, B)[1], correr(mezcla_estandar, A, B)[1]
                self.assertLessEqual(co, ce)
                menos += co < ce
            self.assertGreater(menos, 0)

    def test_entrada_que_alcanza_el_peor_caso(self):
        """a1<b1<...<a_{n-2}<b_{n-2}<b_{n-1}<b_n < a_{n-1}<a_n  (B se agota con 2 de A sin sacar)."""
        for n in range(2, 12):
            A = [2 * i for i in range(n - 2)] + [2 * n - 2, 2 * n - 1]
            ocupados = set(A)
            B = [x for x in range(2 * n) if x not in ocupados]
            self.assertEqual(correr(mezcla_optimizada, A, B)[1], 2 * n - 2, n)

    def test_una_comparacion_por_vuelta_y_una_salida_por_comparacion(self):
        """Cota superior de la demostración: cada comparación saca un elemento y no se sacan más de 2n−2."""
        for A, B in todas_las_entradas(6):
            _, c = correr(mezcla_optimizada, A, B)
            self.assertLessEqual(c, 2 * 6 - 2)


class TestOptimizadaIncorrecta(unittest.TestCase):
    """Pregunta 2: ¿es correcta?  No: contradice la cota de 2n − 1 de la conferencia 5, §6."""

    def test_contradice_la_cota_minima(self):
        for n in range(1, 10):
            peor = max(correr(mezcla_optimizada, A, B)[1] for A, B in todas_las_entradas(n))
            self.assertLess(peor, 2 * n - 1)       # hace menos que lo que cualquier mezcla correcta necesita

    def test_contraejemplo_minimo(self):
        salida, _ = correr(mezcla_optimizada, [1, 3], [2, 4])
        self.assertEqual(salida, [1, 2, 4, 3])
        self.assertNotEqual(salida, [1, 2, 3, 4])

    def test_n_igual_1_falla_cuando_a_es_menor_que_b(self):
        self.assertEqual(correr(mezcla_optimizada, [1], [2])[0], [2, 1])
        self.assertEqual(correr(mezcla_optimizada, [2], [1])[0], [1, 2])

    def test_caracterizacion_exacta_correcta_si_y_solo_si_el_maximo_esta_en_A(self):
        for n in range(1, 9):
            for A, B in todas_las_entradas(n):
                self.assertEqual(es_correcta_en(mezcla_optimizada, A, B), A[-1] > B[-1], (A, B))

    def test_falla_en_exactamente_la_mitad_de_las_entradas(self):
        for n in range(1, 9):
            fallos = sum(not es_correcta_en(mezcla_optimizada, A, B) for A, B in todas_las_entradas(n))
            self.assertEqual(fallos, comb(2 * n - 1, n))
            self.assertEqual(2 * fallos, comb(2 * n, n))

    def test_cuando_falla_el_unico_dano_es_que_a_n_queda_al_final_de_todo(self):
        """
        El resto de la salida está bien ordenado; el error es exactamente que a_n
        (el último de A) se coloca detrás de todo B en vez de en su lugar.
        """
        for A, B in todas_las_entradas(6):
            salida, _ = correr(mezcla_optimizada, A, B)
            esperado = sorted(A + B)
            if salida != esperado:
                self.assertEqual(salida[-1], A[-1])
                self.assertEqual(salida[:-1], sorted(set(A + B) - {A[-1]}))


class TestAdversario(unittest.TestCase):
    """Pregunta 3: la entrada en la que falla, construida con el adversario de la conferencia 5, §6."""

    def test_la_intercalada_deja_exactamente_dos_pares_sin_comparar(self):
        for n in range(2, 12):
            r = adversario(mezcla_optimizada, n)
            self.assertEqual(r["comparaciones"], 2 * n - 3)
            self.assertEqual(r["sin_comparar"], [(2 * n - 3, 2 * n - 2), (2 * n - 2, 2 * n - 1)])

    def test_n_igual_1_el_unico_par_queda_sin_comparar(self):
        r = adversario(mezcla_optimizada, 1)
        self.assertEqual(r["comparaciones"], 0)
        self.assertEqual(r["sin_comparar"], [(0, 1)])

    def test_la_salida_sobre_la_intercalada_es_incorrecta(self):
        for n in range(1, 12):
            r = adversario(mezcla_optimizada, n)
            self.assertNotEqual(r["salida"], list(range(2 * n)))
            self.assertEqual(r["salida"][:-2], list(range(2 * n - 2)))    # el prefijo está bien
            self.assertEqual(r["salida"][-2:], [2 * n - 1, 2 * n - 2])    # el final, invertido

    def test_las_entradas_gemelas_dan_las_mismas_respuestas_y_las_mismas_posiciones(self):
        """La esencia del argumento: el algoritmo no puede distinguir una entrada de su gemela."""
        for n in range(1, 10):
            for g in adversario(mezcla_optimizada, n)["gemelas"]:
                self.assertTrue(g["mismas_preguntas"])
                self.assertTrue(g["mismas_posiciones"])

    def test_en_cada_par_de_gemelas_al_menos_una_salida_es_incorrecta(self):
        for n in range(1, 10):
            for g in adversario(mezcla_optimizada, n)["gemelas"]:
                self.assertFalse(g["original_correcta"] and g["gemela_correcta"])

    def test_el_adversario_no_encuentra_nada_contra_las_mezclas_correctas(self):
        for nombre in ("estándar", "con inserción binaria"):
            for n in range(1, 10):
                r = adversario(MEZCLAS[nombre], n)
                self.assertEqual(r["sin_comparar"], [], f"{nombre}, n={n}")
                self.assertEqual(r["salida"], list(range(2 * n)))

    def test_la_cadena_tiene_2n_menos_1_pares(self):
        for n in range(1, 12):
            self.assertEqual(len(pares_vecinos(n)), 2 * n - 1)


class TestVarianteCorrecta(unittest.TestCase):
    """Una optimización que sí funciona, y por qué no rompe la cota."""

    def test_es_correcta_en_todas_las_entradas(self):
        for n in range(1, 9):
            for A, B in todas_las_entradas(n):
                self.assertTrue(es_correcta_en(mezcla_con_insercion_binaria, A, B), (A, B))

    def test_su_peor_caso_sigue_siendo_2n_menos_1(self):
        for n in range(1, 9):
            peor = max(correr(mezcla_con_insercion_binaria, A, B)[1] for A, B in todas_las_entradas(n))
            self.assertEqual(peor, 2 * n - 1, n)

    def test_nunca_pasa_de_2n_menos_1(self):
        for n in range(1, 9):
            for A, B in todas_las_entradas(n):
                self.assertLessEqual(correr(mezcla_con_insercion_binaria, A, B)[1], 2 * n - 1)

    def test_no_domina_a_la_estandar_a_veces_ahorra_y_a_veces_gasta_mas(self):
        """
        Si el elemento solitario es chico, la estándar lo ubica con 1 comparación y la
        búsqueda binaria gasta ⌈log2(m+1)⌉. Si es grande, pasa al revés.
        """
        ahorra = gasta = 0
        for A, B in todas_las_entradas(6):
            cb = correr(mezcla_con_insercion_binaria, A, B)[1]
            ce = correr(mezcla_estandar, A, B)[1]
            ahorra += cb < ce
            gasta += cb > ce
        self.assertGreater(ahorra, 0)
        self.assertGreater(gasta, 0)


class TestGeneradoresDePruebas(unittest.TestCase):
    """Qué baterías de pruebas atrapan el error y cuáles no (ver §5 del .md)."""

    def test_al_azar_lo_atrapa_la_mitad_de_las_veces(self):
        t = tasa_de_fallo(mezcla_optimizada, gen_al_azar, casos=2000)
        self.assertAlmostEqual(t, 0.5, delta=0.05)

    def test_a_despues_de_b_no_lo_ve_nunca(self):
        self.assertEqual(tasa_de_fallo(mezcla_optimizada, gen_a_despues_de_b, casos=2000), 0.0)

    def test_b_despues_de_a_lo_ve_siempre(self):
        self.assertEqual(tasa_de_fallo(mezcla_optimizada, gen_b_despues_de_a, casos=2000), 1.0)

    def test_maximo_plantado_en_a_no_lo_ve_nunca(self):
        self.assertEqual(tasa_de_fallo(mezcla_optimizada, gen_maximo_plantado_en_a, casos=2000), 0.0)

    def test_las_mezclas_correctas_pasan_todos_los_generadores(self):
        for m in (mezcla_estandar, mezcla_con_insercion_binaria):
            for g in GENERADORES.values():
                self.assertEqual(tasa_de_fallo(m, g, casos=500), 0.0)

    def test_con_valores_repetidos_el_ordenamiento_por_valor_ve_menos_fallos(self):
        """Con empates la salida puede estar ordenada por valor aunque las posiciones estén mal."""
        t = tasa_de_fallo(mezcla_optimizada, gen_con_repetidos, casos=2000, n_max=8)
        self.assertLess(t, 0.40)


if __name__ == "__main__":
    unittest.main(verbosity=2)
