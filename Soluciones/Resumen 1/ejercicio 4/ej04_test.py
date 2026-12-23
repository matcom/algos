"""
Casos de prueba del ejercicio 4.   Correr con:   python3 -m unittest ej04_test -v

  TestMaquina        sección 2  (la máquina es correcta: invariantes paso a paso)
  TestCostoExacto    sección 3  (un incremento cuesta exactamente 2t + 2; peor caso Θ(log m))
  TestPotencial      sección 4  (m incrementos cuestan exactamente 4m - 2·popcount(m): tres métodos)
  TestCotaMinima     sección 5  (la máquina es óptima salvo +2 por incremento)
  TestErrores        sección 6  (qué ven y qué no ven las pruebas)
"""

import math
import random
import unittest

from ej04_turing import (
    BLANCO, INCREMENTAR, SIN_DESBORDE, SIN_RETORNO, cinta_desde_entero, correr, costo_exacto,
    decodificar, gancho_invariantes, incrementos_encadenados, peor_costo_con_k_bits, potencial,
    texto_cinta, total_exacto, un_incremento, unos, unos_finales,
)


class TestMaquina(unittest.TestCase):

    def test_la_maquina_tiene_exactamente_6_transiciones_y_3_estados(self):
        self.assertEqual(len(INCREMENTAR), 6)
        estados = {e for (e, _) in INCREMENTAR} | {nuevo for (_, _, nuevo) in INCREMENTAR.values()}
        self.assertEqual(estados, {"inc", "ret", "fin"})
        # determinista: una sola transición por (estado, símbolo), y "fin" no tiene salidas
        self.assertTrue(all(e != "fin" for (e, _) in INCREMENTAR))

    def test_ejemplos_a_mano(self):
        for n, esperado in [(0, "1"), (1, "10"), (2, "11"), (3, "100"), (5, "110"), (7, "1000"), (23, "11000")]:
            r = un_incremento(n)
            self.assertEqual(texto_cinta(r["cinta"]), esperado, f"n = {n}")

    def test_un_incremento_exhaustivo_n_menor_que_4096(self):
        """Resultado correcto, cabezal de vuelta en el bit menos significativo, estado final, forma canónica."""
        for n in range(4096):
            r = un_incremento(n)
            self.assertEqual(r["estado"], "fin")
            self.assertEqual(r["x"], 0, f"n = {n}: el cabezal no volvió al bit menos significativo")
            self.assertEqual(decodificar(r["cinta"]), n + 1, f"n = {n}")

    def test_los_invariantes_paso_a_paso(self):
        """valor + 2^i = n + 1 durante el acarreo; valor = n + 1 al volver; cabezal en x = 0 al terminar."""
        for n in range(1024):
            un_incremento(n, gancho=gancho_invariantes(n))

    def test_el_verificador_de_invariantes_atrapa_una_maquina_mal_escrita(self):
        """Una máquina que en el acarreo escribe 1 en vez de 0 rompe valor + 2^i = n + 1."""
        mala = dict(INCREMENTAR)
        mala[("inc", "1")] = ("1", "L", "inc")
        with self.assertRaises(AssertionError):
            un_incremento(7, mala, gancho=gancho_invariantes(7))

    def test_el_acarreo_es_un_ciclo_de_t_vueltas_y_el_potencial_distancia_baja(self):
        """
        Terminación del modo acarreo: hay exactamente t + 1 configuraciones en estado `inc` (la inicial
        y una por cada 1 que se pone en 0), y t <= k (el largo de n), porque el acarreo se acaba al
        llegar a un 0 o al blanco a la izquierda del bit más significativo. Potencial: k - i.
        """
        for n in range(2048):
            estados = []
            un_incremento(n, gancho=lambda e, x, c, p: estados.append(e))
            self.assertEqual(estados.count("inc"), unos_finales(n) + 1)
            self.assertLessEqual(unos_finales(n), n.bit_length() or 1)

    def test_el_resultado_siempre_tiene_la_forma_canonica(self):
        """Sin ceros a la izquierda, sin celdas a la derecha de x = 0, sin huecos."""
        for n in range(0, 2 ** 12, 7):
            self.assertIsNotNone(decodificar(un_incremento(n)["cinta"]))

    def test_encadenado_cada_resultado_intermedio_es_correcto(self):
        r = incrementos_encadenados(5000)
        self.assertIsNone(r["primer_error"])
        self.assertEqual(decodificar(r["cinta"]), 5000)
        self.assertEqual(r["x"], 0)


class TestCostoExacto(unittest.TestCase):

    def test_un_incremento_cuesta_exactamente_2t_mas_2(self):
        for n in range(8192):
            self.assertEqual(un_incremento(n)["pasos"], 2 * unos_finales(n) + 2, f"n = {n}")
            self.assertEqual(un_incremento(n)["pasos"], costo_exacto(n))

    def test_unos_finales_es_la_valuacion_2_adica_de_n_mas_1(self):
        for n in range(1, 5000):
            v2 = ((n + 1) & -(n + 1)).bit_length() - 1
            self.assertEqual(unos_finales(n), v2)

    def test_el_peor_caso_con_k_bits_es_2k_mas_2_y_lo_da_2_a_la_k_menos_1(self):
        for k in range(1, 13):
            costos = [un_incremento(n)["pasos"] for n in range(2 ** (k - 1), 2 ** k)] if k > 1 else [un_incremento(1)["pasos"]]
            self.assertEqual(max(costos), 2 * k + 2)
            self.assertEqual(un_incremento(2 ** k - 1)["pasos"], peor_costo_con_k_bits(k))
            # y es el único con ese costo entre los de k bits
            self.assertEqual(costos.count(2 * k + 2), 1)

    def test_el_mayor_costo_entre_los_primeros_m_incrementos_es_2_piso_log2_m_mas_2(self):
        pasos = incrementos_encadenados(4096)["pasos"]
        for m in (1, 2, 3, 4, 5, 7, 8, 9, 100, 1000, 4095, 4096):
            self.assertEqual(max(pasos[:m]), 2 * (m.bit_length() - 1) + 2, f"m = {m}")

    def test_un_solo_incremento_puede_costar_theta_de_log_m(self):
        """El costo máximo crece como log2 m: al duplicar m el máximo sube exactamente 2."""
        pasos = incrementos_encadenados(2 ** 14)["pasos"]
        maximos = [max(pasos[:2 ** j]) for j in range(1, 15)]
        self.assertEqual([b - a for a, b in zip(maximos, maximos[1:])], [2] * 13)


class TestPotencial(unittest.TestCase):
    """Φ = 2 · (unos en la cinta): costo amortizado exactamente 4."""

    def test_phi_es_cero_al_principio_y_nunca_negativo(self):
        self.assertEqual(potencial(cinta_desde_entero(0)), 0)
        for n in range(4096):
            self.assertGreaterEqual(potencial(cinta_desde_entero(n)), 0)

    def test_el_costo_amortizado_es_exactamente_4_en_cada_incremento(self):
        for n in range(8192):
            r = un_incremento(n)
            amortizado = r["pasos"] + potencial(r["cinta"]) - potencial(cinta_desde_entero(n))
            self.assertEqual(amortizado, 4, f"n = {n}")

    def test_la_suma_telescopa_y_da_la_formula_exacta(self):
        """Σ costo real = 4m + Φ(0) - Φ(m) = 4m - 2·popcount(m), para todo m <= 3000, en una sola corrida."""
        r = incrementos_encadenados(3000)
        acumulado = 0
        for m, pasos in enumerate(r["pasos"], start=1):
            acumulado += pasos
            self.assertEqual(acumulado, total_exacto(m), f"m = {m}")
            self.assertEqual(acumulado, 4 * m - 2 * bin(m).count("1"))
            self.assertLessEqual(acumulado, 4 * m)

    def test_formula_exacta_con_65536_incrementos(self):
        m = 2 ** 16
        self.assertEqual(sum(incrementos_encadenados(m)["pasos"]), total_exacto(m))       # 4m - 2
        self.assertEqual(sum(incrementos_encadenados(m - 1)["pasos"]), total_exacto(m - 1))   # popcount(2^16 - 1) = 16

    def test_metodo_agregado_la_suma_de_t_es_m_menos_popcount(self):
        """Σ_{n<m} t(n) = m - popcount(m) (fórmula de Legendre: ν₂(m!) = m - s₂(m)); cada paso de acarreo es un 1 -> 0."""
        for m in range(1, 5000):
            self.assertEqual(sum(unos_finales(n) for n in range(m)), m - bin(m).count("1"))

    def test_metodo_agregado_los_pasos_son_el_doble_de_los_cambios_de_bit(self):
        """Cada cambio de bit cuesta 2 pasos (ir y volver). Cambios totales en m incrementos = 2m - popcount(m)."""
        for m in range(1, 3000):
            cambios = sum(bin(n ^ (n + 1)).count("1") for n in range(m))
            self.assertEqual(cambios, 2 * m - bin(m).count("1"))
            self.assertEqual(cambios, sum(m // 2 ** i for i in range(m.bit_length())))    # el bit i cambia m // 2^i veces
            self.assertEqual(2 * cambios, total_exacto(m))

    def test_metodo_de_contabilidad_cada_uno_tiene_2_de_credito(self):
        """
        Se cobra 4 por incremento. Cada vez que se escribe un 1 (siempre exactamente uno por incremento)
        se le pega 2 de crédito. Cada 1 que pasa a 0 paga sus 2 pasos con ese crédito. El saldo es
        exactamente 2·(unos), que nunca es negativo.
        """
        saldo, cinta_n = 0, 0
        for n in range(5000):
            t = unos_finales(n)
            real = 2 * t + 2
            saldo += 4 - real
            cinta_n = n + 1
            self.assertEqual(saldo, 2 * bin(cinta_n).count("1"))
            self.assertGreaterEqual(saldo, 0)

    def test_la_cota_ingenua_es_mucho_peor(self):
        """m incrementos de costo <= 2 log2 m + 2 cada uno darían O(m log m): la peor operación miente."""
        m = 2 ** 16
        total = total_exacto(m)
        ingenua = m * (2 * 16 + 2)
        self.assertLess(total, 4 * m)
        self.assertGreater(ingenua / total, 8)


class TestCotaMinima(unittest.TestCase):
    """Cualquier máquina que cumpla el enunciado necesita al menos 2t pasos: la nuestra usa 2t + 2."""

    def test_la_nuestra_esta_a_distancia_2_de_la_cota(self):
        for n in range(4096):
            self.assertEqual(un_incremento(n)["pasos"] - 2 * unos_finales(n), 2)

    def test_el_cabezal_llega_a_la_celda_que_cambia_y_vuelve(self):
        """La celda del bit t es la más lejana que se escribe: está a distancia t del bit menos significativo."""
        for n in range(1, 2048):
            t = unos_finales(n)
            xs = []
            un_incremento(n, gancho=lambda e, x, c, p: xs.append(x))
            self.assertEqual(min(xs), -t)                 # llegó exactamente hasta el bit t (x = -t)
            self.assertGreaterEqual(len(xs) - 1, 2 * t)   # y la distancia total recorrida >= 2t


class TestErrores(unittest.TestCase):

    def test_sin_retorno_un_solo_incremento_siempre_sale_bien(self):
        """Una batería de incrementos aislados (cabezal siempre puesto a mano) NO ve el error."""
        for n in range(4096):
            r = un_incremento(n, SIN_RETORNO)
            self.assertEqual(r["estado"], "fin")
            self.assertEqual(decodificar(r["cinta"]), n + 1)

    def test_sin_retorno_el_encadenado_falla_en_el_segundo_incremento(self):
        r = incrementos_encadenados(10, SIN_RETORNO)
        self.assertEqual(r["primer_error"], 0)             # ya el primero: el cabezal queda en x != 0
        # el primer RESULTADO incorrecto de valor aparece en el segundo incremento
        cinta = cinta_desde_entero(0)
        x = 0
        valores = []
        for _ in range(2):
            res = correr(SIN_RETORNO, cinta, x, "inc")
            x = res["x"]
            valores.append(decodificar(cinta))
        self.assertEqual(valores[0], 1)
        self.assertNotEqual(valores[1], 2)

    def test_sin_desborde_solo_falla_en_2_a_la_k_menos_1(self):
        """Entre n < 4096, falla exactamente en los 12 números 1, 3, 7, ..., 4095."""
        fallan = [n for n in range(4096) if un_incremento(n, SIN_DESBORDE)["estado"] == "atascada"]
        self.assertEqual(fallan, [2 ** k - 1 for k in range(1, 13)])

    def test_sin_desborde_falla_en_exactamente_los_20_numeros_2_a_la_k_menos_1_de_hasta_20_bits(self):
        """
        Entre los n < 2^20 hay 20 números "todo unos" (2^k - 1, k = 1..20): ahí la máquina se atasca.
        En cualquier otro n termina bien. (La probabilidad por muestra es 20 / 2^20, no 2^-20: todo
        unos se puede dar con cualquier largo.)
        """
        for k in range(1, 21):
            self.assertEqual(un_incremento(2 ** k - 1, SIN_DESBORDE)["estado"], "atascada", f"k = {k}")
        rng = random.Random(17)
        for _ in range(5000):
            n = rng.randrange(2 ** 20)
            if (n + 1) & n:                                   # n + 1 no es potencia de 2: no es todo unos
                self.assertEqual(un_incremento(n, SIN_DESBORDE)["estado"], "fin")

    def test_sin_desborde_un_lote_de_2000_enteros_al_azar_no_lo_ve(self):
        """Probabilidad de verlo en un lote: 1 - (1 - 20/2^20)^2000, unos 3,7 %. Con esta semilla, no lo ve."""
        rng = random.Random(15)
        for _ in range(2000):
            n = rng.randrange(2 ** 20)
            self.assertEqual(un_incremento(n, SIN_DESBORDE)["estado"], "fin")
        self.assertAlmostEqual(1 - (1 - 20 / 2 ** 20) ** 2000, 0.0366, delta=0.001)

    def test_sin_desborde_el_encadenado_desde_cero_lo_ve_al_segundo_incremento(self):
        r = incrementos_encadenados(100, SIN_DESBORDE)
        self.assertEqual(r["primer_error"], 1)             # n = 1 = "1" ya es todo unos

    def test_la_maquina_correcta_pasa_todas_las_baterias(self):
        self.assertIsNone(incrementos_encadenados(2000, INCREMENTAR)["primer_error"])
        rng = random.Random(16)
        for _ in range(2000):
            self.assertEqual(un_incremento(rng.randrange(2 ** 30))["estado"], "fin")


if __name__ == "__main__":
    unittest.main(verbosity=2)
