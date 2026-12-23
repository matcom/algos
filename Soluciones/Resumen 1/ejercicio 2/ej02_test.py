"""
Casos de prueba del ejercicio 2.   Correr con:   python3 -m unittest ej02_test -v

Cada clase prueba una parte del ejercicio-02.md:
  TestInvariante          sección 1  (invariante: inicialización, mantenimiento, conclusión)
  TestPotencial           sección 2  (potencial hi - lo: terminación y número de vueltas)
  TestCotaInformacion     sección 3  (lemas 1 y 4, teorema, optimalidad)
  TestDetectorDeErrores   sección 5  (qué ven y qué no ven las pruebas)
"""

import bisect
import itertools
import math
import random
import unittest

from ej02_busqueda import (
    arreglo_canonico, buscar, buscar_con_limite, buscar_lo_igual_m, consultas,
    es_hueco, maximo_de_comparaciones, numero_de_hueco, secuencia_de_respuestas,
    secuencias_de_huecos, verificar_postcondicion, vueltas_necesarias,
)


def piso_log2_mas_1(n):
    """floor(log2 n) + 1 calculado dividiendo por 2 (independiente de bit_length)."""
    k = 0
    while n >= 1:
        n //= 2
        k += 1
    return k


def techo_log2(m):
    """ceil(log2 m) para m >= 1: el menor h con 2^h >= m (independiente de math.log2)."""
    h = 0
    while 2 ** h < m:
        h += 1
    return h


class TestInvariante(unittest.TestCase):
    """El invariante vale antes de la primera vuelta, tras cada vuelta, y al salir da la postcondición."""

    def test_exhaustivo_con_arreglos_canonicos(self):
        """
        Un algoritmo de comparaciones solo ve el orden relativo, así que [2,4,...,2n] con
        todos los x posibles (los n en el arreglo y los n+1 huecos) agota los casos de
        un arreglo de n valores distintos. `vigilar=True` comprueba el invariante en cada vuelta.
        """
        for n in range(0, 41):
            A = arreglo_canonico(n)
            for x in consultas(n):
                r = buscar(A, x, vigilar=True)
                self.assertTrue(verificar_postcondicion(A, x, r), f"n={n}, x={x}, r={r}")

    def test_la_primera_pasada_de_los_huecos_da_el_hueco_correcto(self):
        for n in range(0, 60):
            A = arreglo_canonico(n)
            for x in consultas(n):
                if es_hueco(x):
                    tipo, j, _ = buscar(A, x)
                    self.assertEqual((tipo, j), ("hueco", numero_de_hueco(x)))

    def test_con_repetidos_el_invariante_tambien_vale(self):
        """Todos los arreglos no decrecientes de largo <= 6 con valores 0..3, y x en -1..4."""
        casos = 0
        for n in range(0, 7):
            for A in itertools.combinations_with_replacement(range(4), n):
                A = list(A)
                for x in range(-1, 5):
                    r = buscar(A, x, vigilar=True)
                    self.assertTrue(verificar_postcondicion(A, x, r), f"A={A}, x={x}, r={r}")
                    self.assertEqual(r[0] == "está", x in A)
                    casos += 1
        self.assertEqual(casos, 1260)          # (1+4+10+20+35+56+84) arreglos · 6 valores de x

    def test_contra_bisect_en_arreglos_aleatorios(self):
        rng = random.Random(12)
        for _ in range(2000):
            n = rng.randint(0, 60)
            A = sorted(rng.randint(0, 100) for _ in range(n))
            x = rng.randint(-5, 105)
            tipo, valor, _ = buscar(A, x)
            self.assertEqual(tipo == "está", x in A)
            if tipo == "está":
                self.assertEqual(A[valor], x)
            else:
                self.assertEqual(valor, bisect.bisect_left(A, x))

    def test_el_indice_m_siempre_esta_dentro_de_lo_hi(self):
        """Sin esto el acceso A[m] podría salirse del arreglo; es parte del mantenimiento."""
        for n in range(1, 120):
            A = arreglo_canonico(n)
            for x in consultas(n):
                traza = []
                buscar(A, x, traza=traza)
                for lo, hi, m, _ in traza:
                    self.assertTrue(0 <= lo <= m < hi <= n)

    def test_el_invariante_necesita_la_precondicion(self):
        """Sobre un arreglo desordenado el contrato no dice nada, y el invariante se rompe."""
        with self.assertRaises(AssertionError):
            buscar([3, 1, 2], 2, vigilar=True)           # lo = 2 con A[0] = 3 > 2
        # y sin vigilar, la salida puede ser directamente falsa:
        self.assertEqual(buscar([2, 3, 1], 1)[0], "hueco")   # pero 1 está en la posición 2

    def test_conclusion_al_salir_lo_es_igual_a_hi_y_x_no_esta(self):
        """
        La conclusión: si el ciclo termina sin '=', el último paso dejó el intervalo vacío
        (lo' == hi'), y por el invariante todo A[:lo'] < x y todo A[lo':] > x: x no está
        y lo' es su hueco.
        """
        for n in range(0, 60):
            A = arreglo_canonico(n)
            for x in consultas(n):
                if not es_hueco(x):
                    continue
                traza = []
                _, j, _ = buscar(A, x, traza=traza)
                if n == 0:
                    self.assertEqual(j, 0)
                    continue
                lo, hi, m, r = traza[-1]
                lo2, hi2 = (lo, m) if r == "<" else (m + 1, hi)
                self.assertEqual(lo2, hi2)
                self.assertEqual(lo2, j)
                self.assertTrue(all(a < x for a in A[:lo2]) and all(a > x for a in A[hi2:]))


class TestPotencial(unittest.TestCase):
    """Φ = hi - lo es un entero >= 0 que baja a la mitad en cada vuelta."""

    def test_potencial_baja_a_la_mitad_con_vigilancia(self):
        """`vigilar=True` hace assert de Φ' <= floor(Φ/2) en cada vuelta."""
        for n in range(0, 61):
            A = arreglo_canonico(n)
            for x in consultas(n):
                buscar(A, x, vigilar=True)

    def test_phi_en_la_vuelta_k_es_a_lo_sumo_n_sobre_2_a_la_k(self):
        for n in range(1, 301):
            A = arreglo_canonico(n)
            for x in consultas(n):
                traza = []
                buscar(A, x, traza=traza)
                for k, (lo, hi, _, _) in enumerate(traza):
                    self.assertLessEqual(hi - lo, n >> k, f"n={n}, x={x}, k={k}")
                    self.assertGreaterEqual(hi - lo, 1)

    def test_numero_de_vueltas_a_lo_sumo_piso_log2_n_mas_1(self):
        for n in range(1, 301):
            A = arreglo_canonico(n)
            for x in consultas(n):
                self.assertLessEqual(buscar(A, x)[2], piso_log2_mas_1(n))

    def test_la_cota_de_vueltas_se_alcanza(self):
        """No es solo una cota: para cada n hay un x que fuerza exactamente floor(log2 n) + 1."""
        for n in range(1, 301):
            self.assertEqual(maximo_de_comparaciones(n), piso_log2_mas_1(n), f"n = {n}")
        self.assertEqual(maximo_de_comparaciones(0), 0)

    def test_el_peor_caso_lo_alcanza_cualquier_x_menor_que_todos(self):
        """
        Demostración de que la cota es exacta: con x < a_1 siempre se va a la izquierda, y entonces
        Φ_k = floor(n / 2^k) exactamente; el ciclo corre mientras Φ >= 1: floor(log2 n) + 1 vueltas.
        """
        for n in range(1, 301):
            A = arreglo_canonico(n)
            traza = []
            tipo, j, comparaciones = buscar(A, 1, traza=traza)      # x = 1 < a_1 = 2
            self.assertEqual((tipo, j), ("hueco", 0))
            self.assertEqual(comparaciones, n.bit_length())
            self.assertEqual([hi - lo for lo, hi, _, _ in traza],
                             [n >> k for k in range(n.bit_length())])

    def test_bit_length_es_piso_log2_mas_1(self):
        for n in range(1, 5000):
            self.assertEqual(vueltas_necesarias(n), piso_log2_mas_1(n))

    def test_variante_lo_igual_m_no_termina(self):
        """Con lo = m el potencial se queda en 1 para siempre: no termina para ciertos x."""
        for n in range(1, 31):
            A = arreglo_canonico(n)
            colgados = []
            for x in consultas(n):
                resultado, phis = buscar_lo_igual_m(A, x, tope=200)
                if resultado is None:
                    colgados.append(x)
                    self.assertEqual(len(phis), 200)
                    self.assertTrue(all(p == 1 for p in phis[-150:]))   # Φ clavado en 1
            self.assertTrue(colgados, f"n = {n}: debía colgarse en algún x")
            # y todos los x colgados son huecos (no elementos): por eso las pruebas con x presente no lo ven
            self.assertTrue(all(es_hueco(x) for x in colgados))

    def test_variante_lo_igual_m_si_termina_cuando_x_esta(self):
        for n in range(1, 31):
            A = arreglo_canonico(n)
            for x in consultas(n):
                if not es_hueco(x):
                    resultado, _ = buscar_lo_igual_m(A, x, tope=200)
                    self.assertIsNotNone(resultado)
                    self.assertEqual(A[resultado[1]], x)


class TestCotaInformacion(unittest.TestCase):
    """La cota ceil(log2(n+1)) y sus ingredientes."""

    def test_huecos_distintos_llegan_a_hojas_distintas(self):
        """Lema 4 (verificado, no solo citado): n + 1 huecos, n + 1 secuencias distintas."""
        for n in range(0, 101):
            seqs = secuencias_de_huecos(n)
            self.assertEqual(len(seqs), n + 1)
            self.assertEqual(len(set(seqs.values())), n + 1, f"n = {n}")

    def test_los_huecos_solo_usan_menor_y_mayor(self):
        """Ninguna comparación puede responder '=' para un hueco: el árbol que usan es binario."""
        for n in range(0, 101):
            for seq in secuencias_de_huecos(n).values():
                self.assertTrue(set(seq) <= {"<", ">"})

    def test_lema_1_sobre_el_arbol_real(self):
        """Un árbol binario de altura h tiene a lo sumo 2^h hojas: aquí, n + 1 <= 2^(altura de los huecos)."""
        for n in range(0, 101):
            h = max((len(s) for s in secuencias_de_huecos(n).values()), default=0)
            self.assertLessEqual(n + 1, 2 ** h)

    def test_altura_del_arbol_de_huecos_es_la_cota(self):
        for n in range(1, 101):
            h = max(len(s) for s in secuencias_de_huecos(n).values())
            self.assertEqual(h, techo_log2(n + 1), f"n = {n}")

    def test_la_cota_inferior_y_la_cota_superior_son_la_misma_funcion(self):
        """ceil(log2(n+1)) = floor(log2 n) + 1 para todo n >= 1."""
        for n in range(1, 20001):
            self.assertEqual(techo_log2(n + 1), piso_log2_mas_1(n), f"n = {n}")

    def test_la_cota_ingenua_con_tres_ramas_es_mas_debil(self):
        """Sin la observación de los huecos: 2n+1 salidas y 3 ramas dan solo ceil(log3(2n+1))."""
        def techo_log3(m):
            h = 0
            while 3 ** h < m:
                h += 1
            return h
        for n in range(1, 2000):
            self.assertLessEqual(techo_log3(2 * n + 1), techo_log2(n + 1))
        self.assertEqual(techo_log3(2 * 1000 + 1), 7)
        self.assertEqual(techo_log2(1000 + 1), 10)

    def test_lema_4_constructivo(self):
        """
        Con una comparación menos que la cota, dos huecos comparten hoja (pigeonhole);
        el elemento que queda entre los dos huecos recorre el MISMO camino, y el algoritmo
        lo declara ausente aunque está. Es la demostración del lema, ejecutada.
        """
        for n in range(1, 65):
            limite = techo_log2(n + 1) - 1
            algoritmo = lambda A, x, traza=None, lim=limite: buscar_con_limite(A, x, lim, traza)
            seqs = secuencias_de_huecos(n, algoritmo)
            self.assertGreater(n + 1, 2 ** limite)                      # pigeonhole
            vistos = {}
            colision = None
            for j, s in seqs.items():
                if s in vistos:
                    colision = (vistos[s], j)
                    break
                vistos[s] = j
            self.assertIsNotNone(colision, f"n = {n}")
            j1, j2 = colision
            A = arreglo_canonico(n)
            x = A[j1]                                    # a_{j1+1}: el primer elemento entre h_{j1} y h_{j2}
            self.assertEqual(secuencia_de_respuestas(A, x, algoritmo), seqs[j1])   # mismo camino
            self.assertEqual(buscar_con_limite(A, x, limite)[0], "hueco")          # y se equivoca

    def test_ningun_limite_menor_que_la_cota_funciona_y_el_de_la_cota_si(self):
        def incorrecto(A, x, res):
            if es_hueco(x):
                return res[0] != "hueco"
            return res[0] != "está" or A[res[1]] != x

        for n in range(1, 101):
            A = arreglo_canonico(n)
            cota = techo_log2(n + 1)
            for limite in range(0, cota + 1):
                malas = [x for x in consultas(n) if incorrecto(A, x, buscar_con_limite(A, x, limite))]
                if limite < cota:
                    self.assertTrue(malas, f"n={n}, limite={limite}: debía fallar")
                else:
                    self.assertFalse(malas, f"n={n}, limite={limite}: no debía fallar")


class TestDetectorDeErrores(unittest.TestCase):
    """Quien lee la cota sabe que 'una iteración menos' está mal. ¿Y las pruebas?"""

    @staticmethod
    def _fallos(n):
        A = arreglo_canonico(n)
        presentes = [x for x in consultas(n) if not es_hueco(x)]
        ausentes = [x for x in consultas(n) if es_hueco(x)]
        f_pres = sum(buscar_con_limite(A, x)[0] != "está" for x in presentes)
        f_aus = sum(buscar_con_limite(A, x)[0] == "está" for x in ausentes)
        return f_pres, len(presentes), f_aus, len(ausentes)

    def test_pruebas_con_x_ausente_nunca_ven_el_error(self):
        for n in range(1, 301):
            _, _, f_aus, _ = self._fallos(n)
            self.assertEqual(f_aus, 0, f"n = {n}")

    def test_pruebas_con_x_presente_siempre_lo_ven_si_las_hacen_todas(self):
        for n in range(1, 301):
            f_pres, _, _, _ = self._fallos(n)
            self.assertGreaterEqual(f_pres, 1, f"n = {n}")

    def test_para_n_igual_2_a_k_menos_1_falla_la_mitad_de_los_presentes(self):
        """El último nivel del árbol tiene 2^(k-1) de los 2^k - 1 nodos."""
        for k in range(1, 9):
            n = 2 ** k - 1
            f_pres, total, _, _ = self._fallos(n)
            self.assertEqual(f_pres, 2 ** (k - 1))
            self.assertEqual(total, n)

    def test_para_n_potencia_de_2_falla_un_solo_elemento(self):
        """Con n = 2^k solo UN elemento está a profundidad k+1: una prueba al azar casi nunca lo ve."""
        for k in range(1, 9):
            n = 2 ** k
            f_pres, total, _, _ = self._fallos(n)
            self.assertEqual(f_pres, 1)
            self.assertEqual(total, n)


if __name__ == "__main__":
    unittest.main(verbosity=2)
