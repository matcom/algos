"""
Casos de prueba del ejercicio 10.   Correr con:   python3 -m unittest ej10_test -v

Cada clase prueba una afirmación de ejercicio-10.md.
"""

import math
import random
import statistics
import unittest
from itertools import permutations, product

from ej01_factores import peor_mergesort
from ej10_cercano import (
    Entrada, contraejemplo_por_vecinos, distincion_con_ventana, distincion_ordenando,
    distincion_via_par, entrada_armonica, esperanza_reconstrucciones, esperanza_trabajo,
    fuerza_bruta, ordenar_modelo, ordenar_y_recorrer, par_modelo, par_radix, par_rejilla,
    pares_vecinos_en_orden, profundidad_optima_distincion,
)


def realiza_la_distancia(xs, d, par):
    """El par devuelto son dos índices distintos y su distancia es d."""
    i, j = par
    return i != j and abs(xs[i] - xs[j]) == d


class TestAlgoritmosClasicos(unittest.TestCase):
    """Sección 1: ordenar y recorrer es correcto (lema de los consecutivos, con empates)."""

    def test_casos_a_mano(self):
        self.assertEqual(fuerza_bruta([5, 1, 9, 4]), (1, 0, 3))        # 5 y 4
        self.assertEqual(ordenar_y_recorrer([5, 1, 9, 4])[0], 1)
        self.assertEqual(fuerza_bruta([7, 7])[0], 0)
        self.assertEqual(ordenar_y_recorrer([3, 0])[0], 3)

    def test_menos_de_dos_elementos_es_error(self):
        for f in (fuerza_bruta, ordenar_y_recorrer):
            with self.assertRaises(ValueError):
                f([1])

    def test_exhaustivo_con_empates_y_repetidos(self):
        """Todas las listas de longitud 2..6 con valores en 0..4: hay repetidos y empates por todas partes."""
        for n in range(2, 7):
            for xs in product(range(5), repeat=n):
                d, i, j = ordenar_y_recorrer(xs)
                self.assertEqual(d, fuerza_bruta(xs)[0], xs)
                self.assertTrue(realiza_la_distancia(xs, d, (i, j)), xs)

    def test_aleatorio_con_negativos_y_flotantes(self):
        rng = random.Random(1)
        for _ in range(500):
            n = rng.randint(2, 40)
            xs = [rng.uniform(-100, 100) for _ in range(n)]
            self.assertEqual(ordenar_y_recorrer(xs)[0], fuerza_bruta(xs)[0])

    def test_el_par_mas_cercano_es_consecutivo_en_el_orden(self):
        """Lema de la conferencia 2, sección 3: SIEMPRE existe un par mínimo consecutivo."""
        rng = random.Random(2)
        for _ in range(300):
            xs = [rng.randint(0, 30) for _ in range(rng.randint(2, 12))]
            minimo = fuerza_bruta(xs)[0]
            orden = sorted(xs)
            self.assertEqual(min(b - a for a, b in zip(orden, orden[1:])), minimo)


class TestModeloAlgebraico(unittest.TestCase):
    """Sección 1 y 3: el algoritmo O(n log n) está en el modelo, con costo contable."""

    def test_la_entrada_no_expone_los_valores(self):
        e = Entrada([3, 1, 2])
        for nombre in ("xs", "_xs", "valores", "x"):
            self.assertFalse(hasattr(e, nombre), nombre)
        self.assertEqual(e.pruebas, 0)

    def test_cada_prueba_cuesta_uno_y_da_el_signo_correcto(self):
        e = Entrada([10, 4, 4])
        self.assertEqual(e.signo_resta(0, 1), 1)
        self.assertEqual(e.signo_resta(1, 2), 0)
        self.assertEqual(e.signo_resta(1, 0), -1)
        # (x1 − x0) − (x2 − x1) = (4−10) − (4−4) = −6
        self.assertEqual(e.signo_dif(0, 1, 1, 2), -1)
        self.assertEqual(e.pruebas, 4)

    def test_ordenar_modelo_ordena_y_el_peor_caso_es_W(self):
        for n in range(2, 8):
            peor = 0
            for p in permutations(range(n)):
                e = Entrada(p)
                orden = ordenar_modelo(e)
                self.assertEqual([p[i] for i in orden], sorted(p))
                peor = max(peor, e.pruebas)
            self.assertEqual(peor, peor_mergesort(n), n)

    def test_par_modelo_es_correcto_en_todas_las_entradas_pequenas(self):
        for n in range(2, 7):
            for xs in product(range(5), repeat=n):
                e = Entrada(xs)
                i, j = par_modelo(e)
                self.assertTrue(i < j)
                self.assertEqual(abs(xs[i] - xs[j]), fuerza_bruta(xs)[0], xs)

    def test_costo_del_par_modelo_peor_caso_W_mas_n_menos_2(self):
        for n in range(2, 8):
            peor = 0
            for p in permutations(range(n)):
                e = Entrada(p)
                par_modelo(e)
                peor = max(peor, e.pruebas)
            self.assertEqual(peor, peor_mergesort(n) + n - 2, n)

    def test_el_costo_crece_como_n_log_n(self):
        """pruebas / (n log2 n) se mantiene acotado y cerca de 1 para n grande."""
        rng = random.Random(3)
        razones = []
        for k in (8, 10, 12, 14):
            n = 2 ** k
            e = Entrada([rng.random() for _ in range(n)])
            par_modelo(e)
            razones.append(e.pruebas / (n * math.log2(n)))
        self.assertTrue(all(0.9 < r < 1.1 for r in razones), razones)


class TestReduccion(unittest.TestCase):
    """Sección 2: distinción de elementos se resuelve con UNA prueba más que el par más cercano."""

    def test_la_reduccion_decide_distincion_en_todas_las_entradas_pequenas(self):
        for n in range(0, 7):
            for xs in product(range(5), repeat=n):
                esperado = len(set(xs)) == len(xs)
                self.assertEqual(distincion_via_par(Entrada(xs)), esperado, xs)

    def test_costo_exacto_es_el_del_par_mas_una_prueba(self):
        """pruebas(distinción) = pruebas(par más cercano) + 1, EXACTAMENTE, en cada entrada."""
        for n in range(2, 7):
            for xs in product(range(4), repeat=n):
                e1, e2 = Entrada(xs), Entrada(xs)
                par_modelo(e1)
                distincion_via_par(e2)
                self.assertEqual(e2.pruebas, e1.pruebas + 1, xs)

    def test_n_menor_que_2_no_cuesta_nada(self):
        for xs in ([], [5]):
            e = Entrada(xs)
            self.assertTrue(distincion_via_par(e))
            self.assertEqual(e.pruebas, 0)

    def test_si_hay_repetidos_cualquier_par_minimo_tiene_distancia_cero(self):
        """Por qué sirve cualquier desempate: con un repetido, TODO par mínimo es de iguales."""
        rng = random.Random(4)
        for _ in range(300):
            n = rng.randint(2, 12)
            xs = [rng.randint(0, 6) for _ in range(n)]
            if len(set(xs)) < n:
                i, j = par_modelo(Entrada(xs))
                self.assertEqual(xs[i], xs[j])

    def test_coincide_con_la_distincion_directa(self):
        rng = random.Random(5)
        for _ in range(300):
            xs = [rng.randint(0, 40) for _ in range(rng.randint(0, 14))]
            self.assertEqual(distincion_via_par(Entrada(xs)), distincion_ordenando(Entrada(xs)))

    def test_la_reduccion_no_funciona_si_se_promete_que_no_hay_repetidos(self):
        """
        Con la promesa 'todos distintos' el par más cercano nunca tiene distancia 0 y la
        prueba final dice siempre 'distintos': la reducción solo prueba la cota para la
        versión de LISTA con repetidos (ver sección 2 del .md).
        """
        rng = random.Random(6)
        for _ in range(100):
            xs = rng.sample(range(100), rng.randint(2, 10))
            self.assertTrue(distincion_via_par(Entrada(xs)))


class TestSubmodeloDeComparaciones(unittest.TestCase):
    """Sección 4: lema de los vecinos y profundidad óptima exacta."""

    def test_los_algoritmos_correctos_comparan_todos_los_vecinos(self):
        """En toda permutación, un algoritmo correcto compara cada par de vecinos del orden."""
        for n in range(2, 7):
            for p in permutations(range(n)):
                for algoritmo in (distincion_ordenando, distincion_via_par):
                    e = Entrada(p)
                    self.assertTrue(algoritmo(e))
                    for par in pares_vecinos_en_orden(p):
                        self.assertIn(par, e.comparados, (algoritmo.__name__, p))

    def test_el_adversario_encuentra_contraejemplo_para_ventanas_cortas(self):
        for n in range(3, 7):
            for w in range(1, n - 1):                      # ventana demasiado corta
                r = contraejemplo_por_vecinos(distincion_con_ventana(w), n)
                self.assertIsNotNone(r, (n, w))
                original, modificada = r
                self.assertEqual(len(set(original)), n)    # la original no tiene repetidos
                self.assertLess(len(set(modificada)), n)   # la modificada sí
                self.assertTrue(distincion_con_ventana(w)(Entrada(modificada)))  # y el algoritmo dice 'distintos'

    def test_el_adversario_no_encuentra_nada_contra_el_algoritmo_completo(self):
        for n in range(2, 7):
            self.assertIsNone(contraejemplo_por_vecinos(distincion_con_ventana(n - 1), n))
            self.assertIsNone(contraejemplo_por_vecinos(distincion_ordenando, n))

    def test_profundidad_optima_es_log2_factorial_techo_para_n_2_a_6(self):
        esperado = {2: 1, 3: 3, 4: 5, 5: 7, 6: 10}
        for n, k in esperado.items():
            self.assertEqual(profundidad_optima_distincion(n), k, n)
            self.assertEqual(k, math.ceil(math.log2(math.factorial(n))), n)

    def test_el_algoritmo_de_ordenar_esta_por_encima_del_optimo(self):
        for n in range(2, 7):
            self.assertGreaterEqual(peor_mergesort(n) + n - 1, profundidad_optima_distincion(n))


class TestRejilla(unittest.TestCase):
    """Secciones 5 y 6: el algoritmo que rompe la cota, en una dimensión."""

    def test_correcto_en_todas_las_entradas_pequenas_con_todas_las_semillas(self):
        for n in range(2, 6):
            for xs in product(range(6), repeat=n):
                esperado = fuerza_bruta(xs)[0]
                for semilla in range(3):
                    r = par_rejilla(xs, semilla)
                    self.assertEqual(r["d"], esperado, (xs, semilla))
                    self.assertTrue(realiza_la_distancia(xs, r["d"], r["par"]), (xs, semilla))

    def test_correcto_sin_barajar(self):
        rng = random.Random(7)
        for _ in range(300):
            xs = [rng.randint(0, 50) for _ in range(rng.randint(2, 30))]
            self.assertEqual(par_rejilla(xs, barajar=False)["d"], fuerza_bruta(xs)[0])

    def test_correcto_con_enteros_grandes_negativos_y_clusters(self):
        rng = random.Random(8)
        for _ in range(100):
            xs = [rng.randint(-10 ** 15, 10 ** 15) for _ in range(rng.randint(2, 60))]
            self.assertEqual(par_rejilla(xs)["d"], ordenar_y_recorrer(xs)[0])
        for _ in range(100):                               # dos nubes muy separadas
            xs = ([rng.randint(0, 1000) for _ in range(20)]
                  + [rng.randint(10 ** 12, 10 ** 12 + 1000) for _ in range(20)])
            self.assertEqual(par_rejilla(xs, semilla=_)["d"], ordenar_y_recorrer(xs)[0])

    def test_correcto_con_flotantes_uniformes(self):
        rng = random.Random(9)
        for _ in range(300):
            xs = [rng.random() for _ in range(rng.randint(2, 200))]
            r = par_rejilla(xs, semilla=rng.randrange(10 ** 6))
            self.assertEqual(r["d"], ordenar_y_recorrer(xs)[0])

    def test_con_repetidos_devuelve_cero_y_un_par_de_iguales(self):
        rng = random.Random(10)
        for _ in range(200):
            xs = [rng.randint(0, 25) for _ in range(rng.randint(3, 40))]
            if len(set(xs)) < len(xs):
                r = par_rejilla(xs, semilla=_)
                self.assertEqual(r["d"], 0)
                i, j = r["par"]
                self.assertTrue(i != j and xs[i] == xs[j])

    def test_dos_elementos(self):
        self.assertEqual(par_rejilla([4, 10])["d"], 6)
        self.assertEqual(par_rejilla([4, 4])["d"], 0)
        with self.assertRaises(ValueError):
            par_rejilla([1])

    def test_la_misma_semilla_da_el_mismo_resultado(self):
        xs = [random.Random(11).random() for _ in range(50)]
        self.assertEqual(par_rejilla(xs, semilla=5), par_rejilla(xs, semilla=5))

    def test_esperanza_de_reconstrucciones_es_2Hn_menos_3(self):
        """Análisis hacia atrás: Σ_{k=3}^{n} 2/k.  Se compara con el promedio medido."""
        self.assertAlmostEqual(esperanza_reconstrucciones(3), 2 / 3)
        for n in (100, 1000):
            cuentas = [par_rejilla([random.Random(1000 * s + i).random() for i in range(n)],
                                   semilla=s)["reconstrucciones"] for s in range(80)]
            self.assertAlmostEqual(statistics.mean(cuentas), esperanza_reconstrucciones(n), delta=1.0, msg=n)

    def test_trabajo_esperado_es_lineal_con_constante_cerca_de_6(self):
        n = 1500
        trabajos = [par_rejilla([random.Random(7 * s + i).random() for i in range(n)],
                                semilla=s)["trabajo"] for s in range(100)]
        media = statistics.mean(trabajos)
        self.assertLess(abs(media / esperanza_trabajo(n) - 1), 0.05)
        self.assertLess(media, 6.3 * n)

    def test_consultas_son_exactamente_3_por_insercion(self):
        rng = random.Random(12)
        for _ in range(50):
            n = rng.randint(3, 100)
            xs = [rng.random() for _ in range(n)]
            r = par_rejilla(xs, semilla=_)
            self.assertEqual(r["consultas"], 3 * (n - 2))

    def test_sin_barajar_la_entrada_armonica_reconstruye_n_menos_2_veces(self):
        for n in (50, 200, 500):
            xs = entrada_armonica(n)
            r = par_rejilla(xs, barajar=False)
            self.assertEqual(r["reconstrucciones"], n - 2)
            self.assertEqual(r["d"], ordenar_y_recorrer(xs)[0])
            self.assertGreater(r["trabajo"], n * n / 4)          # cuadrático

    def test_barajando_la_misma_entrada_cuesta_casi_lineal(self):
        n = 500
        xs = entrada_armonica(n)
        malo = par_rejilla(xs, barajar=False)["trabajo"]
        buenos = [par_rejilla(xs, semilla=s)["trabajo"] for s in range(20)]
        self.assertLess(statistics.mean(buenos), 8 * n)
        self.assertGreater(malo / statistics.mean(buenos), 10)

    def test_la_entrada_armonica_tiene_distancias_estrictamente_decrecientes(self):
        for n in (10, 1000, 5000):
            p = entrada_armonica(n)
            huecos = [b - a for a, b in zip(p, p[1:])]
            self.assertTrue(all(x > y for x, y in zip(huecos, huecos[1:])), n)


class TestRadix(unittest.TestCase):
    """Sección 5: la otra salida del modelo, para enteros."""

    def test_correcto_exhaustivo_y_aleatorio(self):
        for n in range(2, 6):
            for xs in product(range(6), repeat=n):
                self.assertEqual(par_radix(list(xs))[0], fuerza_bruta(xs)[0], xs)
        rng = random.Random(13)
        for _ in range(300):
            xs = [rng.randint(-10 ** 9, 10 ** 9) for _ in range(rng.randint(2, 60))]
            d, i, j = par_radix(xs, base=rng.choice([2, 10, 256]))
            self.assertEqual(d, fuerza_bruta(xs)[0])
            self.assertTrue(realiza_la_distancia(xs, d, (i, j)))

    def test_rechaza_flotantes(self):
        with self.assertRaises(TypeError):
            par_radix([1.5, 2.5])


class TestLosTresAcuerdan(unittest.TestCase):
    def test_todas_las_implementaciones_dan_la_misma_distancia(self):
        rng = random.Random(14)
        for _ in range(200):
            xs = [rng.randint(-500, 500) for _ in range(rng.randint(2, 80))]
            d = fuerza_bruta(xs)[0]
            self.assertEqual(ordenar_y_recorrer(xs)[0], d)
            self.assertEqual(par_rejilla(xs, semilla=_)["d"], d)
            self.assertEqual(par_radix(xs)[0], d)
            i, j = par_modelo(Entrada(xs))
            self.assertEqual(abs(xs[i] - xs[j]), d)


if __name__ == "__main__":
    unittest.main(verbosity=2)
