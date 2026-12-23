"""
Casos de prueba del ejercicio 11.   Correr con:   python3 -m unittest ej11_test -v

Cada clase prueba una afirmación de ejercicio-11.md. Los valores marcados "PDF"
vienen del documento de la conferencia 1 (sección 1: divisiones de es_primo;
sección 8: tabla de divisiones por bits).
"""

import math
import random
import unittest

from ej11_experimentos import medir_division, medir_mochila, pendiente
from ej11_mochila import (
    HORA, bits, celdas, celdas_con_bits, es_primo, fuerza_bruta_01,
    fuerza_bruta_ilimitada, mayor_b_en_una_hora, mayor_primo_menor_que,
    memoria_bytes, mochila_01, mochila_01_con_solucion, mochila_ilimitada,
    primer_k_donde_gana_la_potencia, segundos_division, segundos_mochila,
    tamano_bits, SEGUNDOS_POR_ANIO,
)


class TestMochilaCorrecta(unittest.TestCase):
    """El algoritmo hace lo que dice (antes de hablar de su costo)."""

    def test_casos_a_mano(self):
        # W = 10; objetos (peso, valor): (5,10) (4,40) (6,30) (3,50)  -> mejor: {4,3} y... 
        # {1,3}: peso 7, valor 90;  {0,1,3}: peso 12 > 10;  {2,1}: peso 10, valor 70
        self.assertEqual(mochila_01(10, [5, 4, 6, 3], [10, 40, 30, 50]), 90)

    def test_bordes(self):
        self.assertEqual(mochila_01(0, [1, 2], [5, 6]), 0)            # capacidad 0
        self.assertEqual(mochila_01(10, [], []), 0)                    # sin objetos
        self.assertEqual(mochila_01(5, [6, 7], [100, 200]), 0)         # nada cabe
        self.assertEqual(mochila_01(100, [1, 2, 3], [4, 5, 6]), 15)    # todo cabe
        self.assertEqual(mochila_01(5, [5], [7]), 7)                   # cabe justo
        self.assertEqual(mochila_01(4, [0, 0], [3, 4]), 7)             # pesos 0: entran gratis

    def test_empates_y_valores_cero(self):
        self.assertEqual(mochila_01(5, [3, 3], [4, 4]), 4)             # sólo cabe uno
        self.assertEqual(mochila_01(5, [1, 1], [0, 0]), 0)

    def test_contra_fuerza_bruta_en_600_instancias_al_azar(self):
        rng = random.Random(7)
        for _ in range(600):
            n = rng.randint(0, 9)
            W = rng.randint(0, 30)
            pesos = [rng.randint(0, 12) for _ in range(n)]
            valores = [rng.randint(0, 20) for _ in range(n)]
            self.assertEqual(mochila_01(W, pesos, valores), fuerza_bruta_01(W, pesos, valores),
                             (W, pesos, valores))

    def test_solucion_reconstruida_es_factible_y_optima(self):
        rng = random.Random(8)
        for _ in range(300):
            n = rng.randint(1, 9)
            W = rng.randint(1, 30)
            pesos = [rng.randint(1, 12) for _ in range(n)]
            valores = [rng.randint(0, 20) for _ in range(n)]
            valor, elegidos = mochila_01_con_solucion(W, pesos, valores)
            self.assertEqual(valor, fuerza_bruta_01(W, pesos, valores))
            self.assertLessEqual(sum(pesos[i] for i in elegidos), W)          # factible
            self.assertEqual(sum(valores[i] for i in elegidos), valor)        # y vale lo que dice
            self.assertEqual(len(set(elegidos)), len(elegidos))               # sin repetir

    def test_las_dos_versiones_del_dp_coinciden(self):
        rng = random.Random(9)
        for _ in range(200):
            n, W = rng.randint(0, 12), rng.randint(0, 60)
            pesos = [rng.randint(0, 20) for _ in range(n)]
            valores = [rng.randint(0, 50) for _ in range(n)]
            self.assertEqual(mochila_01(W, pesos, valores), mochila_01_con_solucion(W, pesos, valores)[0])

    def test_variante_ilimitada_contra_fuerza_bruta(self):
        rng = random.Random(10)
        for _ in range(250):
            n = rng.randint(1, 4)
            W = rng.randint(0, 25)
            pesos = [rng.randint(1, 9) for _ in range(n)]
            valores = [rng.randint(0, 15) for _ in range(n)]
            self.assertEqual(mochila_ilimitada(W, pesos, valores),
                             fuerza_bruta_ilimitada(W, pesos, valores), (W, pesos, valores))

    def test_ilimitada_nunca_vale_menos_que_01(self):
        rng = random.Random(11)
        for _ in range(100):
            n, W = rng.randint(1, 6), rng.randint(1, 40)
            pesos = [rng.randint(1, 10) for _ in range(n)]
            valores = [rng.randint(0, 30) for _ in range(n)]
            self.assertGreaterEqual(mochila_ilimitada(W, pesos, valores), mochila_01(W, pesos, valores))


class TestCostoExacto(unittest.TestCase):
    """El O(nW) del enunciado, medido: n·(W + 1) celdas, siempre."""

    def test_celdas_exactas_01_e_ilimitada(self):
        rng = random.Random(1)
        for _ in range(100):
            n, W = rng.randint(0, 10), rng.randint(0, 80)
            pesos = [rng.randint(1, 20) for _ in range(n)]
            valores = [rng.randint(0, 20) for _ in range(n)]
            for f in (mochila_01, mochila_ilimitada):
                c = [0]
                f(W, pesos, valores, c)
                self.assertEqual(c[0], celdas(n, W), (f.__name__, n, W))

    def test_el_costo_no_depende_de_los_valores_ni_de_los_pesos(self):
        W, n = 50, 6
        cuentas = set()
        for semilla in range(20):
            rng = random.Random(semilla)
            c = [0]
            mochila_01(W, [rng.randint(0, 60) for _ in range(n)], [rng.randint(0, 99) for _ in range(n)], c)
            cuentas.add(c[0])
        self.assertEqual(cuentas, {n * (W + 1)})

    def test_duplicar_W_duplica_el_costo(self):
        """W = 2^b - 1  =>  W + 1 = 2^b  =>  un bit más, el doble de celdas (exacto)."""
        for b in range(1, 12):
            self.assertEqual(celdas(5, 2 ** (b + 1) - 1), 2 * celdas(5, 2 ** b - 1))


class TestTamanoEnBits(unittest.TestCase):
    """Sección 8 de la conferencia 1: el tamaño es la cantidad de bits, no el valor."""

    def test_bits_de_numeros_conocidos(self):
        for x, esperado in [(0, 1), (1, 1), (2, 2), (3, 2), (4, 3), (255, 8), (256, 9), (10 ** 9, 30)]:
            self.assertEqual(bits(x), esperado, x)

    def test_tamano_de_una_instancia_a_mano(self):
        # W = 10 (4 bits) -> 4+1 = 5;  (w,v) = (5,10): 3+1+4+1 = 9;  (3,1): 2+1+1+1 = 5  => 19
        self.assertEqual(tamano_bits(10, [5, 3], [10, 1]), 19)

    def test_W_aporta_log_W_y_no_W(self):
        base = tamano_bits(1, [1], [1])
        for k in (10, 20, 40, 80, 200):
            L = tamano_bits(2 ** k - 1, [1], [1])
            self.assertEqual(L - base, k - 1)         # exactamente k bits en vez de 1

    def test_el_tamano_es_al_menos_n(self):
        rng = random.Random(3)
        for _ in range(100):
            n = rng.randint(1, 30)
            L = tamano_bits(rng.randint(0, 10 ** 6), [rng.randint(0, 99) for _ in range(n)],
                            [rng.randint(0, 99) for _ in range(n)])
            self.assertGreaterEqual(L, n)

    def test_el_tamano_crece_con_cada_objeto(self):
        self.assertLess(tamano_bits(100, [1], [1]), tamano_bits(100, [1, 1], [1, 1]))


class TestNoEsPolinomial(unittest.TestCase):
    """El resultado central: el costo es exponencial en el tamaño en bits."""

    def familia(self, k):
        """n = 1 objeto (1,1), W = 2^k - 1:  tamaño L, costo T = n·(W+1)."""
        W = 2 ** k - 1
        return tamano_bits(W, [1], [1]), celdas(1, W)

    def test_costo_es_exactamente_2_a_la_L_menos_5(self):
        for k in range(1, 60):
            L, T = self.familia(k)
            self.assertEqual(L, k + 5)        # (k + 1) de W, (1 + 1) del peso, (1 + 1) del valor
            self.assertEqual(T, 2 ** k)
            self.assertEqual(T, 2 ** (L - 5))

    def test_ningun_polinomio_de_grado_d_con_constante_1_acota_a_partir_de_cierto_k(self):
        for d in (1, 2, 3, 5, 10):
            k0 = primer_k_donde_gana_la_potencia(d)
            for k in range(k0, k0 + 200):
                self.assertGreater(2 ** k, (k + 5) ** d)           # y después sigue ganando
            self.assertEqual(k0, {1: 4, 2: 8, 3: 13, 5: 25, 10: 61}[d])
            self.assertLessEqual(2 ** (k0 - 1), (k0 + 4) ** d)     # y justo antes no

    def test_cociente_T_sobre_L_a_la_d_diverge(self):
        for d in (1, 2, 3, 5, 10):
            L, T = self.familia(400)
            self.assertGreater(T / L ** d, 1e50)
            L1, T1 = self.familia(200)
            self.assertGreater(T / L ** d, T1 / L1 ** d)          # y sigue creciendo

    def test_si_se_agregan_objetos_tampoco_se_arregla(self):
        """n = k objetos de peso W = 2^k - 1: L = Θ(k²), pero T = k·2^k le gana a L³."""
        for k in (40, 60, 80, 120):
            W = 2 ** k - 1
            L = tamano_bits(W, [W] * k, [1] * k)
            self.assertLess(L, 4 * k * k)                          # el tamaño es cuadrático en k
            self.assertGreater(celdas(k, W), L ** 3, k)

    def test_regla_general_costo_polinomial_en_el_valor_es_exponencial_en_bits(self):
        """T(x) = x^c y b = bits(x): 2^(c(b-1)) <= x^c < 2^(cb)."""
        for c in (0.5, 1, 2, 3):
            for x in (2, 3, 10, 1000, 123456789, 10 ** 15):
                b = bits(x)
                self.assertLessEqual(2 ** (c * (b - 1)), x ** c * (1 + 1e-12))
                self.assertLess(x ** c, 2 ** (c * b) * (1 + 1e-12))


class TestPseudopolinomial(unittest.TestCase):
    """Si W es polinomial en n (o se escribe en unario), SÍ es polinomial."""

    def test_W_igual_n_cuadrado_da_costo_menor_que_2_L_cubo(self):
        rng = random.Random(4)
        for n in range(2, 60):
            W = n * n
            pesos = [rng.randint(1, W) for _ in range(n)]
            valores = [rng.randint(1, 100) for _ in range(n)]
            L = tamano_bits(W, pesos, valores)
            self.assertLessEqual(celdas(n, W), 2 * L ** 3)       # n(n²+1) <= 2 n³ <= 2 L³

    def test_con_W_en_unario_el_tamano_es_al_menos_W(self):
        """Codificación unaria: L_unario >= W, y T = n(W+1) <= (n+1)·L_unario."""
        for n, W in [(1, 10), (5, 1000), (20, 10 ** 5)]:
            L_unario = W + n * 4
            self.assertLessEqual(celdas(n, W), (n + 1) * L_unario)


class TestPrimalidadPorDivision(unittest.TestCase):
    """La comparación del enunciado: mismo patrón, otra constante en el exponente."""

    def test_divisiones_del_pdf_seccion_1(self):
        """PDF: 97 -> 8, 10 007 -> 99, 1 000 003 -> 999, 1 000 000 007 -> 31 621."""
        for n, d in [(97, 8), (10_007, 99), (1_000_003, 999), (1_000_000_007, 31_621)]:
            primo, divisiones = es_primo(n)
            self.assertTrue(primo)
            self.assertEqual(divisiones, d, n)

    def test_es_primo_es_correcto(self):
        primos = {2, 3, 5, 7, 11, 13, 97, 7919}
        for n in range(0, 200):
            esperado = n >= 2 and all(n % d for d in range(2, int(n ** 0.5) + 1))
            self.assertEqual(es_primo(n)[0], esperado, n)
        for p in primos:
            self.assertTrue(es_primo(p)[0])

    def test_divisiones_en_el_peor_caso_son_casi_2_a_b_medios(self):
        """Un primo de b bits cuesta entre 2^((b-1)/2) y 2^(b/2) divisiones."""
        for b in range(4, 36):
            p = mayor_primo_menor_que(2 ** b)
            self.assertEqual(bits(p), b)
            d = es_primo(p)[1]
            self.assertLessEqual(d, 2 ** (b / 2))
            self.assertGreater(d, 2 ** ((b - 1) / 2) - 2)

    def test_tabla_de_la_seccion_8_del_pdf(self):
        """PDF: 32 bits -> 6,55·10^4 divisiones; 64 bits -> 4,29·10^9; 128 -> 1,84·10^19."""
        self.assertAlmostEqual(2 ** (32 // 2) / 6.55e4, 1, delta=0.005)
        self.assertAlmostEqual(2 ** (64 // 2) / 4.29e9, 1, delta=0.005)
        self.assertAlmostEqual(2 ** (128 // 2) / 1.84e19, 1, delta=0.005)
        self.assertAlmostEqual(segundos_division(128) / SEGUNDOS_POR_ANIO / 585, 1, delta=0.01)


class TestPendientes(unittest.TestCase):
    """Lo que se ve al graficar log2(costo) contra los bits."""

    def test_mochila_pendiente_exactamente_1(self):
        m = medir_mochila(n=5, bmax=12)
        self.assertAlmostEqual(pendiente(m), 1.0, delta=1e-9)
        for (b1, c1), (b2, c2) in zip(m, m[1:]):
            self.assertEqual(c2, 2 * c1)                 # cada bit duplica el costo, exacto

    def test_division_pendiente_cerca_de_un_medio(self):
        d = medir_division(4, 34)
        self.assertAlmostEqual(pendiente(d, 8), 0.5, delta=0.03)

    def test_la_mochila_crece_mas_rapido_por_bit_que_la_division(self):
        self.assertGreater(pendiente(medir_mochila(5, 12)), pendiente(medir_division(4, 34), 8) + 0.4)

    def test_un_polinomio_en_los_bits_tiene_pendiente_que_tiende_a_cero(self):
        """b^3: la pendiente de log2(b^3) entre b y 2b es 3·log2(2)/b -> 0."""
        pend = [(3 * math.log2(2 * b) - 3 * math.log2(b)) / b for b in (4, 16, 64, 256, 1024)]
        self.assertEqual(pend, sorted(pend, reverse=True))
        self.assertLess(pend[-1], 0.003)


class TestTiempoYMemoria(unittest.TestCase):
    def test_numeros_de_la_tabla(self):
        self.assertEqual(celdas_con_bits(100, 32), 100 * 2 ** 32)
        self.assertAlmostEqual(segundos_mochila(100, 64) / SEGUNDOS_POR_ANIO / 5.85e4, 1, delta=0.005)
        self.assertAlmostEqual(segundos_mochila(100, 40) / 86400 / 1.27, 1, delta=0.01)

    def test_mayor_b_que_cabe_en_una_hora(self):
        self.assertEqual(mayor_b_en_una_hora(lambda b: 100 * 2 ** b), 35)   # 100·2^35 = 3,4·10^12 <= 3,6·10^12
        self.assertEqual(mayor_b_en_una_hora(lambda b: 2 ** (b / 2)), 83)
        self.assertEqual(mayor_b_en_una_hora(lambda b: 2 ** b), 41)
        self.assertLessEqual(100 * 2 ** 35, HORA)
        self.assertGreater(100 * 2 ** 36, HORA)

    def test_memoria(self):
        GiB = 2 ** 30
        self.assertEqual(memoria_bytes(100, 30) / GiB, 8)                       # una fila, 8 B/celda
        self.assertEqual(memoria_bytes(100, 30, completa=True) / GiB, 800)      # tabla n×W


if __name__ == "__main__":
    unittest.main(verbosity=2)
