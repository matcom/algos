"""
Casos de prueba del ejercicio 8.   Correr con:   python3 -m unittest ej08_test -v

Cada clase prueba una afirmación de ejercicio-08.md.
"""

import random
import unittest
from collections import Counter
from itertools import product

from ej08_pesados import (
    GENERADORES, boyer_moore, clasificar_exhaustivo, gen_dos_pesados, misra_gries,
    oraculo, partir_ciclico, pesados, pesados_k, primera_pasada,
    primera_pasada_vigilada, primera_pasada_vigilada_k, se_parte_a_fuerza_bruta,
    se_parte_en_grupos, sin_verificar, tasa_de_fallos, todos_los_arreglos,
)


class TestLemaDeLaParticion(unittest.TestCase):
    """Un multiconjunto se parte en grupos de k distintos  <=>  |S| = 0 mod k y máx. multiplicidad <= |S|/k."""

    def test_condicion_contra_busqueda_exhaustiva_k3(self):
        for cuentas in product(range(5), repeat=4):          # multiplicidades de 4 símbolos
            S = Counter({s: m for s, m in enumerate(cuentas)})
            self.assertEqual(se_parte_en_grupos(S, 3), se_parte_a_fuerza_bruta(S, 3), cuentas)

    def test_condicion_contra_busqueda_exhaustiva_k2_y_k4(self):
        for k, simbolos, tope in [(2, 3, 5), (4, 5, 3)]:
            for cuentas in product(range(tope + 1), repeat=simbolos):
                S = Counter({s: m for s, m in enumerate(cuentas)})
                self.assertEqual(se_parte_en_grupos(S, k), se_parte_a_fuerza_bruta(S, k), (k, cuentas))

    def test_el_reparto_ciclico_construye_la_particion(self):
        rng = random.Random(1)
        comprobados = 0
        for _ in range(3000):
            k = rng.choice([2, 3, 4, 5])
            S = Counter({s: rng.randint(0, 6) for s in range(rng.randint(k, 8))})
            if not se_parte_en_grupos(S, k):
                continue
            grupos = partir_ciclico(S, k)
            self.assertEqual(sum(len(g) for g in grupos), sum(S.values()))
            self.assertEqual(Counter(x for g in grupos for x in g), +S)
            for g in grupos:
                self.assertEqual(len(g), k)
                self.assertEqual(len(set(g)), k, "un grupo repite un elemento")
            comprobados += 1
        self.assertGreater(comprobados, 100)

    def test_casos_a_mano(self):
        self.assertTrue(se_parte_en_grupos(Counter("ABC"), 3))
        self.assertTrue(se_parte_en_grupos(Counter("AABBCC"), 3))
        self.assertFalse(se_parte_en_grupos(Counter("AAABC"), 3))        # no es múltiplo de 3... y A ocupa 3 > 5/3
        self.assertFalse(se_parte_en_grupos(Counter("AAABBB"), 3))       # A ocupa 3 > 6/3
        self.assertFalse(se_parte_en_grupos(Counter("AB"), 3))
        self.assertTrue(se_parte_en_grupos(Counter(), 3))                # el vacío se parte en 0 grupos


class TestInvarianteReforzado(unittest.TestCase):
    """Cada paso de la primera pasada mantiene: prefijo = k1·c1 + k2·c2 + ternas de distintos."""

    def test_exhaustivo_tres_simbolos(self):
        for A in todos_los_arreglos(3, 9):
            primera_pasada_vigilada(list(A))

    def test_exhaustivo_cuatro_simbolos(self):
        for A in todos_los_arreglos(4, 7):
            primera_pasada_vigilada(list(A))

    def test_exhaustivo_cinco_simbolos(self):
        for A in todos_los_arreglos(5, 6):
            primera_pasada_vigilada(list(A))

    def test_arreglos_largos_al_azar(self):
        rng = random.Random(2)
        for _ in range(300):
            s = rng.randint(2, 8)
            A = [rng.randrange(s) for _ in range(rng.randint(20, 80))]
            primera_pasada_vigilada(A)

    def test_los_candidatos_nunca_coinciden(self):
        for A in todos_los_arreglos(4, 8):
            traza = []
            primera_pasada(list(A), traza)
            for _, _, _, c1, _, c2, _ in traza:
                self.assertNotEqual(c1, c2)

    def test_un_invariante_falso_si_se_detecta(self):
        """El assert no es decorativo: con un contador alterado, el invariante falla."""
        A = list("ABACBAD")
        c1, k1, c2, k2 = primera_pasada(A)
        resto = Counter(A)
        if k1:
            resto[c1] -= k1 + 1              # una copia de más
        if k2:
            resto[c2] -= k2
        self.assertFalse(min(resto.values()) >= 0 and se_parte_en_grupos(resto, 3))


class TestTeorema(unittest.TestCase):
    """Todo elemento con más de n/3 apariciones es un candidato vivo al terminar."""

    def test_los_pesados_estan_entre_los_candidatos_exhaustivo(self):
        for A in todos_los_arreglos(4, 9):
            if A:
                self.assertLessEqual(oraculo(A), set(sin_verificar(list(A))), A)

    def test_la_version_con_verificacion_coincide_con_el_oraculo_exhaustivo(self):
        for A in todos_los_arreglos(4, 8):
            self.assertEqual(set(pesados(list(A))), oraculo(A), A)

    def test_la_version_con_verificacion_en_arreglos_grandes(self):
        rng = random.Random(3)
        for nombre, g in GENERADORES.items():
            for _ in range(500):
                A = g(rng, rng.randint(1, 400))
                self.assertEqual(set(pesados(A)), oraculo(A), nombre)

    def test_a_lo_sumo_dos_pesados(self):
        for A in todos_los_arreglos(4, 9):
            self.assertLessEqual(len(oraculo(A)), 2)

    def test_certificado_del_contador(self):
        """k_i <= apariciones de c_i, y por tanto k_i > n/3 certifica que c_i es pesado."""
        for A in todos_los_arreglos(4, 8):
            A = list(A)
            c1, k1, c2, k2 = primera_pasada(A)
            for c, k in ((c1, k1), (c2, k2)):
                if k > 0:
                    self.assertLessEqual(k, A.count(c))
                    if 3 * k > len(A):
                        self.assertIn(c, oraculo(A))

    def test_casos_a_mano(self):
        self.assertEqual(pesados([]), [])
        self.assertEqual(pesados(["A"]), ["A"])
        self.assertEqual(set(pesados(list("AB"))), {"A", "B"})          # n=2: 1 > 2/3
        self.assertEqual(pesados(list("ABC")), [])                       # n=3: 1 > 1 es falso
        self.assertEqual(pesados(list("AABC")), ["A"])                   # 2 > 4/3
        self.assertEqual(set(pesados(list("ABCABDABCAB"))), {"A", "B"})  # 4 > 11/3 las dos


class TestGeneralizacion(unittest.TestCase):
    """Misra-Gries con k-1 candidatos: pesados = más de n/k."""

    def test_k3_coincide_paso_a_paso_con_la_version_de_dos_variables(self):
        for A in todos_los_arreglos(4, 8):
            A = list(A)
            c1, k1, c2, k2 = primera_pasada(A)
            (g1, m1), (g2, m2) = misra_gries(A, 3)
            self.assertEqual((k1, k2), (m1, m2), A)
            if k1:
                self.assertEqual(c1, g1)
            if k2:
                self.assertEqual(c2, g2)

    def test_k2_es_boyer_moore(self):
        for A in todos_los_arreglos(3, 9):
            A = list(A)
            cand, c = boyer_moore(A)
            (g, m), = misra_gries(A, 2)
            self.assertEqual(c, m, A)
            if c:
                self.assertEqual(cand, g)

    def test_invariante_general(self):
        rng = random.Random(4)
        for k in [2, 3, 4, 5, 6]:
            for _ in range(60):
                s = rng.randint(2, 9)
                A = [rng.randrange(s) for _ in range(rng.randint(0, 40))]
                primera_pasada_vigilada_k(A, k)

    def test_pesados_k_contra_el_oraculo(self):
        rng = random.Random(5)
        for k in [2, 3, 4, 5, 6]:
            for _ in range(300):
                s = rng.randint(1, 8)
                A = [rng.randrange(s) for _ in range(rng.randint(0, 60))]
                verdad = {x for x, m in Counter(A).items() if k * m > len(A)}
                self.assertEqual(set(pesados_k(A, k)), verdad, (k, A))
                self.assertLessEqual(len(verdad), k - 1)


class TestElAtajo(unittest.TestCase):
    """Devolver los candidatos con contador positivo, sin verificar."""

    def test_contraejemplos_minimos(self):
        self.assertEqual(sin_verificar(list("ABCD")), ["D"])
        self.assertEqual(oraculo(list("ABCD")), set())                   # n=4: ninguno pasa de 4/3
        self.assertEqual(sin_verificar(list("ABCDE")), ["D", "E"])
        self.assertEqual(oraculo(list("ABCDE")), set())
        self.assertEqual(sin_verificar(list("ABCDB")), ["D", "B"])
        self.assertEqual(oraculo(list("ABCDB")), {"B"})
        self.assertEqual(sin_verificar(list("AAAAB")), ["A", "B"])
        self.assertEqual(oraculo(list("AAAAB")), {"A"})

    def test_ningun_contraejemplo_con_n_menor_o_igual_a_2(self):
        """Con n <= 2 todo elemento presente es pesado (1 > 2/3), así que el atajo acierta."""
        for A in todos_los_arreglos(4, 2):
            self.assertEqual(set(sin_verificar(list(A))), oraculo(A), A)

    def test_el_contraejemplo_mas_chico_tiene_n_igual_3(self):
        self.assertEqual(sin_verificar(list("AAB")), ["A", "B"])
        self.assertEqual(oraculo(list("AAB")), {"A"})                   # B: 1 > 3/3 es falso
        malos = [A for A in todos_los_arreglos(3, 3, 3) if set(sin_verificar(list(A))) != oraculo(A)]
        self.assertGreater(len(malos), 0)
        # con 3 símbolos y n = 3 son exactamente los arreglos con un símbolo repetido dos veces
        self.assertEqual(len(malos), 18)

    def test_nunca_hay_falsos_negativos_solo_falsos_positivos(self):
        _, falsos_negativos = clasificar_exhaustivo(4, 9)
        self.assertEqual(falsos_negativos, 0)

    def test_con_exactamente_dos_pesados_el_atajo_nunca_falla_exhaustivo(self):
        """La mitad buena del argumento: |pesados| = 2 = |candidatos| fuerza la igualdad."""
        for simbolos, largo in [(3, 11), (4, 9), (5, 7)]:
            tabla, _ = clasificar_exhaustivo(simbolos, largo)
            self.assertGreater(tabla[2][0], 1000)
            self.assertEqual(tabla[2][1], 0, f"{simbolos} símbolos, largo <= {largo}")

    def test_con_cero_o_un_pesado_el_atajo_si_falla(self):
        tabla, _ = clasificar_exhaustivo(4, 9)
        self.assertGreater(tabla[0][1], 0)
        self.assertGreater(tabla[1][1], 0)
        # fracciones medidas (ver el .md): ~38 % con 0 pesados y ~75 % con 1
        self.assertAlmostEqual(tabla[0][1] / tabla[0][0], 0.377, delta=0.01)
        self.assertAlmostEqual(tabla[1][1] / tabla[1][0], 0.751, delta=0.01)

    def test_conteo_exacto_de_la_tabla_exhaustiva(self):
        tabla, _ = clasificar_exhaustivo(4, 9)
        self.assertEqual(tabla, {0: [103968, 39240], 1: [212484, 159504], 2: [33072, 0]})


class TestGeneradoresDePruebas(unittest.TestCase):
    """El análogo de la tabla de la conferencia 3, §5."""

    def tasa(self, nombre, n_min, n_max, casos):
        return tasa_de_fallos(GENERADORES[nombre], sin_verificar, n_min, n_max, casos, 5)

    def test_dos_pesados_plantados_no_atrapa_nunca(self):
        self.assertEqual(self.tasa("dos pesados plantados", 1, 15, 4000), 0.0)
        self.assertEqual(self.tasa("dos pesados plantados", 999, 999, 300), 0.0)
        self.assertEqual(self.tasa("dos pesados plantados", 4, 60, 3000), 0.0)

    def test_un_pesado_plantado_si_atrapa(self):
        self.assertGreater(self.tasa("un pesado plantado", 1, 15, 4000), 0.35)
        self.assertGreater(self.tasa("un pesado plantado", 999, 999, 300), 0.5)

    def test_el_analogo_binario_si_atrapa_con_n_chico(self):
        """Lo que advierte el enunciado: con alfabeto binario y n <= 15 el atajo cae."""
        self.assertGreater(self.tasa("binario", 1, 15, 4000), 0.25)

    def test_pero_el_binario_deja_de_atraparlo_con_n_grande(self):
        """Con n = 999 los dos símbolos casi seguro pesan más de n/3 cada uno: ya no hay falso positivo."""
        self.assertEqual(self.tasa("binario", 999, 999, 300), 0.0)

    def test_tres_y_cinco_simbolos_atrapan(self):
        self.assertGreater(self.tasa("3 símbolos", 1, 15, 4000), 0.25)
        self.assertGreater(self.tasa("5 símbolos", 1, 15, 4000), 0.4)
        self.assertGreater(self.tasa("3 símbolos", 999, 999, 300), 0.3)
        self.assertGreater(self.tasa("5 símbolos", 999, 999, 300), 0.5)

    def test_el_algoritmo_correcto_pasa_todos_los_generadores(self):
        for nombre, g in GENERADORES.items():
            self.assertEqual(tasa_de_fallos(g, pesados, 1, 15, 2000, 6), 0.0, nombre)

    def test_el_generador_de_dos_pesados_cumple_lo_que_promete(self):
        rng = random.Random(7)
        for n in range(4, 60):
            A = gen_dos_pesados(rng, n)
            self.assertEqual(len(A), n)
            self.assertEqual(len(oraculo(A)), 2)


class TestCostoYCotaInferior(unittest.TestCase):
    def test_a_lo_sumo_dos_comparaciones_por_elemento_en_la_primera_pasada(self):
        rng = random.Random(8)
        for _ in range(500):
            A = [rng.randrange(rng.randint(1, 6)) for _ in range(rng.randint(0, 100))]
            cuenta = [0]
            primera_pasada(A, cuenta=cuenta)
            self.assertLessEqual(cuenta[0], 2 * len(A))

    def test_a_lo_sumo_cuatro_comparaciones_por_elemento_en_total(self):
        rng = random.Random(9)
        for _ in range(500):
            A = [rng.randrange(rng.randint(1, 6)) for _ in range(rng.randint(0, 100))]
            cuenta = [0]
            pesados(A, cuenta=cuenta)
            self.assertLessEqual(cuenta[0], 4 * len(A))

    def test_el_adversario_de_la_cota_inferior(self):
        """
        Cota: hay que leer al menos n - floor(n/3) posiciones. Arreglo base: floor(n/3)
        copias de 'A' y el resto distintos entre sí: no hay pesados. Un algoritmo que NO lee la
        posición p (cualquiera sin 'A') da la misma salida si cambiamos A[p] por 'A'... pero
        entonces 'A' sí es pesado.
        """
        for n in range(3, 40):
            m = n // 3
            base = ["A"] * m + [f"x{i}" for i in range(n - m)]
            self.assertEqual(oraculo(base), set())
            for p in range(m, n):                                   # cada posición sin 'A'
                cambiado = base[:p] + ["A"] + base[p + 1:]
                self.assertEqual(oraculo(cambiado), {"A"}, (n, p))
                # lo que ve un algoritmo que se salta p es idéntico en los dos arreglos:
                self.assertEqual(base[:p] + base[p + 1:], cambiado[:p] + cambiado[p + 1:])
                self.assertEqual(Counter(base[:p] + base[p + 1:])["A"], m)


if __name__ == "__main__":
    unittest.main(verbosity=2)
