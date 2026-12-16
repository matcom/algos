"""
Casos de prueba del ejercicio 7.   Correr con:   python3 -m unittest ej07_test -v

Cada clase prueba una afirmación de ejercicio-07.md. Los algoritmos se comparan
siempre contra el oráculo (mezclar y ordenar) y, donde hace falta, contra el
óptimo exacto calculado por minimax en ej07_optimo.py, que no usa ninguno de los dos.
"""

import itertools
import math
import random
import unittest

from ej07_mediana import (
    Virtual, a_antes_que_b, b_antes_que_a, cota_informacion, intercalados,
    mediana_a_antes_que_b, mediana_descarte, mediana_descarte_p_igual_q,
    mediana_descarte_sin_final, mediana_oraculo, mediana_particion, mediana_por_mezcla, particion,
    techo_log2,
)
from ej07_optimo import altura, arbol_de_decision, hojas, optimo_exacto

ALGORITMOS = {"partición": mediana_particion, "descarte": mediana_descarte}


def todas_las_intercalaciones(n):
    """Entradas con valores distintos 0..2n-1: A ocupa las posiciones `pos`."""
    for pos in itertools.combinations(range(2 * n), n):
        s = set(pos)
        yield list(pos), [x for x in range(2 * n) if x not in s]


class TestCasosAMano(unittest.TestCase):
    def test_ejemplos_chicos(self):
        casos = [
            ([1, 3], [2, 4], 2),            # intercalados: el 2º menor de {1,2,3,4}
            ([1, 2], [3, 4], 2),            # todo A antes que B
            ([3, 4], [1, 2], 2),            # todo B antes que A
            ([5], [7], 5),                  # n = 1: el menor de los dos
            ([7], [5], 5),
            ([2, 2], [2, 2], 2),            # todo igual
            ([1, 1, 1], [1, 1, 1], 1),
            ([1, 2, 2], [2, 2, 3], 2),      # empates por el medio
            ([2, 5, 9, 11, 13, 14, 20, 22], [1, 3, 4, 7, 8, 15, 16, 18], 9),   # el ejemplo de la figura 1
        ]
        for A, B, esperado in casos:
            self.assertEqual(mediana_oraculo(A, B), esperado)
            for nombre, f in ALGORITMOS.items():
                self.assertEqual(f(A, B), esperado, f"{nombre}: A={A} B={B}")

    def test_la_traza_del_ejemplo_de_la_figura_1(self):
        A = [2, 5, 9, 11, 13, 14, 20, 22]
        B = [1, 3, 4, 7, 8, 15, 16, 18]
        traza, ventanas, c = [], [], [0]
        self.assertEqual(mediana_descarte(A, B, c, traza=traza, ventanas=ventanas), 9)
        self.assertEqual(c[0], 4)                                   # ⌈log2 16⌉
        self.assertEqual(ventanas, [(0, 0, 8), (0, 4, 4), (2, 4, 2), (2, 5, 1)])
        self.assertEqual(traza, [(3, 3, False), (1, 5, True), (2, 4, False), (2, 5, True)])
        self.assertEqual(particion(A, B), 3)                        # 3 elementos de A en la mitad baja


class TestExhaustivoDistintos(unittest.TestCase):
    """TODAS las intercalaciones de valores distintos, n <= 9 (hasta 48 620 entradas por n)."""

    def test_los_dos_algoritmos_contra_el_oraculo(self):
        for n in range(1, 10):
            for A, B in todas_las_intercalaciones(n):
                esperado = mediana_oraculo(A, B)
                for nombre, f in ALGORITMOS.items():
                    self.assertEqual(f(A, B), esperado, f"{nombre} n={n} A={A}")

    def test_invariante_vigilado_en_cada_vuelta(self):
        """La mediana de las ventanas es la de los arreglos originales, en TODA vuelta."""
        for n in range(1, 9):
            for A, B in todas_las_intercalaciones(n):
                mediana_descarte(A, B, vigilar=True)                # el assert interno es la prueba

    def test_la_particion_encontrada_es_valida(self):
        """A[i-1] <= B[j] y B[j-1] <= A[i], con infinitos en los bordes (lema 1 del .md)."""
        for n in range(1, 9):
            for A, B in todas_las_intercalaciones(n):
                i = particion(A, B)
                j = n - i
                self.assertTrue(0 <= i <= n)
                if i >= 1 and j < n:
                    self.assertLessEqual(A[i - 1], B[j])
                if j >= 1 and i < n:
                    self.assertLessEqual(B[j - 1], A[i])

    def test_Q_es_verdadero_en_un_prefijo(self):
        """La monotonía de Q (lema 2 del .md): Q(i) = A[i] < B[n-i-1] es V...VF...F."""
        rng = random.Random(1)
        for _ in range(3000):
            n = rng.randint(1, 30)
            A = sorted(rng.randint(0, 40) for _ in range(n))
            B = sorted(rng.randint(0, 40) for _ in range(n))
            Q = [A[i] < B[n - i - 1] for i in range(n)]
            self.assertEqual(Q, sorted(Q, reverse=True), f"A={A} B={B}")


class TestConRepetidos(unittest.TestCase):
    """Valores repetidos permitidos: se prueban TODOS los pares de arreglos con un alfabeto chico."""

    def test_todos_los_pares_con_alfabeto_chico(self):
        for n, k in [(1, 4), (2, 4), (3, 4), (4, 3), (5, 3), (6, 2)]:
            arreglos = list(itertools.combinations_with_replacement(range(k), n))
            for A, B in itertools.product(arreglos, repeat=2):
                esperado = mediana_oraculo(A, B)
                for nombre, f in ALGORITMOS.items():
                    self.assertEqual(f(A, B), esperado, f"{nombre} A={A} B={B}")

    def test_aleatorios_con_muchos_empates(self):
        rng = random.Random(2)
        for _ in range(4000):
            n = rng.randint(1, 120)
            k = rng.choice([1, 2, 3, 10, 1000])
            A = sorted(rng.randrange(k) for _ in range(n))
            B = sorted(rng.randrange(k) for _ in range(n))
            esperado = mediana_oraculo(A, B)
            for nombre, f in ALGORITMOS.items():
                self.assertEqual(f(A, B), esperado, f"{nombre} A={A} B={B}")

    def test_vigilando_el_invariante_con_empates(self):
        rng = random.Random(3)
        for _ in range(1500):
            n = rng.randint(1, 60)
            A = sorted(rng.randrange(5) for _ in range(n))
            B = sorted(rng.randrange(5) for _ in range(n))
            mediana_descarte(A, B, vigilar=True)


class TestGrandes(unittest.TestCase):
    def test_n_cien_mil_aleatorio(self):
        rng = random.Random(4)
        n = 100_000
        A = sorted(rng.randrange(10 ** 9) for _ in range(n))
        B = sorted(rng.randrange(10 ** 9) for _ in range(n))
        esperado = mediana_oraculo(A, B)
        for nombre, f in ALGORITMOS.items():
            self.assertEqual(f(A, B), esperado, nombre)

    def test_arreglos_virtuales_de_10_a_la_18(self):
        """Arreglos de 10^18 elementos que no caben en memoria: A[i] = i, B[i] = n + i."""
        for n in [10 ** 6, 10 ** 12, 10 ** 18]:
            A, B = a_antes_que_b(n)
            for nombre, f in ALGORITMOS.items():
                self.assertEqual(f(A, B), mediana_a_antes_que_b(n), f"{nombre}, n = {n:,}")
            A, B = b_antes_que_a(n)
            for nombre, f in ALGORITMOS.items():
                self.assertEqual(f(A, B), n - 1, f"{nombre}, n = {n:,}")

    def test_intercalados_virtuales(self):
        """A = pares, B = impares. Los n menores son 0..n-1: el n-ésimo menor es n-1."""
        for n in [7, 1000, 10 ** 9, 10 ** 15]:
            A, B = intercalados(n)
            for nombre, f in ALGORITMOS.items():
                self.assertEqual(f(A, B), n - 1, f"{nombre}, n = {n:,}")


class TestCosto(unittest.TestCase):
    """Cuántas comparaciones hacen, exactamente."""

    def test_algoritmo_2_nunca_pasa_de_la_cota_y_la_alcanza(self):
        for n in range(1, 11):
            peor = 0
            for A, B in todas_las_intercalaciones(n):
                c = [0]
                mediana_descarte(A, B, c)
                self.assertLessEqual(c[0], techo_log2(n) + 1)
                peor = max(peor, c[0])
            self.assertEqual(peor, cota_informacion(n), f"n = {n}")

    def test_algoritmo_2_peor_caso_exacto_hasta_n_grande(self):
        """Con todo A antes que todo B se toma siempre la rama de ⌈m/2⌉: ⌈log2 n⌉ + 1 comparaciones."""
        for n in list(range(1, 400)) + [1000, 1024, 1025, 10 ** 6, 2 ** 20, 2 ** 20 + 1, 10 ** 18]:
            A, B = a_antes_que_b(n)
            c = [0]
            mediana_descarte(A, B, c)
            self.assertEqual(c[0], techo_log2(n) + 1, f"n = {n}")
            self.assertEqual(c[0], cota_informacion(n), f"n = {n}")

    def test_algoritmo_2_nunca_pasa_de_la_cota_en_entradas_aleatorias(self):
        rng = random.Random(5)
        for _ in range(2000):
            n = rng.randint(1, 5000)
            A = sorted(rng.randrange(10 ** 6) for _ in range(n))
            B = sorted(rng.randrange(10 ** 6) for _ in range(n))
            c = [0]
            mediana_descarte(A, B, c)
            self.assertLessEqual(c[0], cota_informacion(n))

    def test_algoritmo_1_cumple_su_cota_y_a_veces_pasa_la_de_informacion(self):
        """⌈log2(n+1)⌉ + 1 se alcanza (n >= 2) y supera la cota de información sólo si n es potencia de 2."""
        for n in range(2, 11):
            peor = 0
            for A, B in todas_las_intercalaciones(n):
                c = [0]
                mediana_particion(A, B, c)
                peor = max(peor, c[0])
            self.assertEqual(peor, techo_log2(n + 1) + 1, f"n = {n}")
            es_potencia_de_2 = (n & (n - 1)) == 0
            self.assertEqual(peor - cota_informacion(n), 1 if es_potencia_de_2 else 0, f"n = {n}")

    def test_algoritmo_1_n_igual_1(self):
        c = [0]
        self.assertEqual(mediana_particion([5], [7], c), 5)
        self.assertEqual(c[0], 1)                  # sin comparación final: i es 0 o 1

    def test_logaritmo_entero_sin_errores_de_punto_flotante(self):
        """math.ceil(math.log2(2**49 + 1)) da 49 (error de redondeo); el entero exacto es 50."""
        for k in range(2, 120):
            self.assertEqual(techo_log2(2 ** k), k)
            self.assertEqual(techo_log2(2 ** k + 1), k + 1)
            self.assertEqual(techo_log2(2 ** k - 1), k)
            self.assertEqual(cota_informacion(2 ** k), k + 1)
            self.assertEqual(cota_informacion(2 ** k + 1), k + 2)
        for n in range(1, 3000):
            self.assertEqual(techo_log2(n), math.ceil(math.log2(n)))      # donde el flotante no falla
        self.assertEqual(math.ceil(math.log2(2 ** 49 + 1)), 49)           # el error que se evita
        self.assertEqual(techo_log2(2 ** 49 + 1), 50)
        self.assertEqual([cota_informacion(n) for n in (1, 2, 3, 4, 5, 8, 9)], [1, 2, 3, 3, 4, 4, 5])


class TestLineaBase(unittest.TestCase):
    """Mezclar hasta el n-ésimo elemento: correcto, pero exactamente n comparaciones en el peor caso."""

    def test_correcto_y_lineal(self):
        for n in range(1, 9):
            peor = 0
            for A, B in todas_las_intercalaciones(n):
                c = [0]
                self.assertEqual(mediana_por_mezcla(A, B, c), mediana_oraculo(A, B))
                peor = max(peor, c[0])
            self.assertEqual(peor, n)

    def test_con_repetidos(self):
        rng = random.Random(8)
        for _ in range(1500):
            n = rng.randint(1, 50)
            A = sorted(rng.randrange(4) for _ in range(n))
            B = sorted(rng.randrange(4) for _ in range(n))
            self.assertEqual(mediana_por_mezcla(A, B), mediana_oraculo(A, B))


class TestCotaDeInformacion(unittest.TestCase):
    """Las 2n posiciones son posibles, el árbol del algoritmo 2 tiene exactamente 2n hojas, y el óptimo coincide."""

    def test_las_2n_posiciones_son_posibles(self):
        """
        Construcción explícita: para cada k hay una entrada donde A[k] (y otra donde B[k])
        es el n-ésimo menor. A = k valores chicos, el 100, y n-1-k valores grandes;
        B = n-1-k valores chicos y k+1 grandes. Exactamente n-1 elementos son menores que 100.
        """
        for n in range(1, 13):
            for k in range(n):
                A = [1 + x for x in range(k)] + [100] + [1000 + x for x in range(n - 1 - k)]
                B = [10 + x for x in range(n - 1 - k)] + [500 + x for x in range(k + 1)]
                self.assertEqual((len(A), len(B)), (n, n))
                self.assertEqual(A, sorted(A))
                self.assertEqual(B, sorted(B))
                self.assertEqual(A[k], 100)
                self.assertEqual(sum(x < 100 for x in A + B), n - 1)
                self.assertEqual(mediana_oraculo(A, B), 100)             # A[k] es el n-ésimo
                self.assertEqual(mediana_oraculo(B, A), 100)             # y con los roles al revés, B[k]

    def test_cada_posicion_aparece_como_mediana_en_alguna_intercalacion(self):
        for n in range(1, 9):
            vistas = set()
            for pos in itertools.combinations(range(2 * n), n):
                s = set(pos)
                A = [r for r in range(2 * n) if r in s]
                B = [r for r in range(2 * n) if r not in s]
                m = sorted(A + B)[n - 1]
                vistas.add(("A", A.index(m)) if m in s else ("B", B.index(m)))
            self.assertEqual(len(vistas), 2 * n, f"n = {n}")

    def test_el_arbol_del_algoritmo_2_tiene_exactamente_2n_hojas_distintas(self):
        for n in range(1, 9):
            arbol = arbol_de_decision(n)
            sal = hojas(arbol)
            self.assertEqual(len(sal), 2 * n, f"n = {n}")
            self.assertEqual(len(set(sal)), 2 * n, f"n = {n}")
            self.assertEqual(altura(arbol), cota_informacion(n), f"n = {n}")
            self.assertGreaterEqual(2 ** altura(arbol), len(sal))      # lema 1 de la conferencia 5

    def test_el_arbol_para_n_igual_4_es_perfecto(self):
        """2n = 8 = 2^3: ocho hojas a profundidad 3, ni una hoja desperdiciada."""
        def profundidades(a, d=0):
            return [d] if "salida" in a else profundidades(a["si"], d + 1) + profundidades(a["no"], d + 1)
        self.assertEqual(profundidades(arbol_de_decision(4)), [3] * 8)

    def test_el_optimo_exacto_por_minimax_es_la_cota_de_informacion(self):
        """Ningún algoritmo de comparaciones puede ser mejor: n = 1..5 (el script llega a 6)."""
        for n in range(1, 6):
            self.assertEqual(optimo_exacto(n), cota_informacion(n), f"n = {n}")


class TestErroresPlantados(unittest.TestCase):
    """La cota de información como detector (sección 7 del .md)."""

    def test_sin_comparacion_final_usa_menos_que_la_cota(self):
        for n in [2, 5, 100, 1024]:
            A, B = a_antes_que_b(n)
            c = [0]
            mediana_descarte_sin_final(A, B, c)
            self.assertEqual(c[0], cota_informacion(n) - 1)

    def test_sin_comparacion_final_falla_exactamente_en_la_mitad_de_las_intercalaciones(self):
        for n in range(1, 9):
            malas = total = 0
            for A, B in todas_las_intercalaciones(n):
                total += 1
                malas += mediana_descarte_sin_final(A, B) != mediana_oraculo(A, B)
            self.assertEqual(2 * malas, total, f"n = {n}")

    def test_sin_comparacion_final_pasa_todas_las_pruebas_con_A_antes_que_B(self):
        """La familia 'todo A antes que todo B' es un generador que casi todo el mundo escribe... y no lo ve."""
        for n in list(range(1, 300)) + [10 ** 6, 10 ** 18]:
            A, B = a_antes_que_b(n)
            self.assertEqual(mediana_descarte_sin_final(A, B), mediana_oraculo(A, B) if n < 1000 else n - 1)

    def test_sin_comparacion_final_pasa_con_entradas_con_todo_igual(self):
        for n in range(1, 50):
            A = B = [7] * n
            self.assertEqual(mediana_descarte_sin_final(A, B), 7)

    def test_el_adversario_encuentra_dos_entradas_en_la_misma_hoja(self):
        """
        Argumento de la cota: si un algoritmo termina con sólo las comparaciones de
        `traza[:-1]` (todas menos la última), hay dos entradas con el mismo recorrido
        y respuestas DISTINTAS. La respuesta es qué elemento es la mediana ("A", i) o
        ("B", j), no su valor (con valores 0..2n-1 el valor de la mediana es siempre n-1).
        """
        def identidad(A, B):
            m = mediana_oraculo(A, B)
            return ("A", A.index(m)) if m in A else ("B", B.index(m))

        for n in range(2, 7):
            sin_ultima, completos = {}, {}
            for A, B in todas_las_intercalaciones(n):
                traza = []
                mediana_descarte(A, B, traza=traza)
                sin_ultima.setdefault(tuple(traza[:-1]), set()).add(identidad(A, B))
                completos.setdefault(tuple(traza), set()).add(identidad(A, B))
            self.assertTrue(any(len(v) >= 2 for v in sin_ultima.values()), f"n = {n}")
            self.assertTrue(all(len(v) == 1 for v in completos.values()), f"n = {n}")

    def test_p_igual_q_pasa_con_n_potencia_de_2(self):
        """Con n = 2^k todos los m son pares y p + q = m - 2 se cumple: el error no se ve."""
        for n in [1, 2, 4, 8]:
            for A, B in todas_las_intercalaciones(n):
                self.assertEqual(mediana_descarte_p_igual_q(A, B), mediana_oraculo(A, B), f"n = {n}")
        rng = random.Random(6)
        for k in range(0, 11):
            n = 2 ** k
            for _ in range(200):
                A = sorted(rng.randrange(10 ** 6) for _ in range(n))
                B = sorted(rng.randrange(10 ** 6) for _ in range(n))
                self.assertEqual(mediana_descarte_p_igual_q(A, B), mediana_oraculo(A, B), f"n = {n}")

    def test_p_igual_q_falla_siempre_con_n_impar(self):
        for n in [3, 5, 7, 9]:
            for A, B in todas_las_intercalaciones(n):
                self.assertNotEqual(mediana_descarte_p_igual_q(A, B), mediana_oraculo(A, B), f"n = {n}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
