"""
Casos de prueba del ejercicio 12.   Correr con:   python3 -m unittest ej12_test -v

Cada clase prueba una afirmación de ejercicio-12.md. Las instancias marcadas "PDF" salen
de la conferencia 3 (sección 7: la traza de 4×4; sección 9: la instancia de 3×3 con tres
emparejamientos estables).
"""

import random
import unittest

from ej12_gale_shapley import (
    EJEMPLO_A, EJEMPLO_B, es_emparejamiento, es_estable, es_estable_sin_racionalidad,
    es_individualmente_racional, gale_shapley_completo, gale_shapley_incompleto,
    instancia_incompleta, longitud_total, mejor_pareja_valida, pares_bloqueantes,
    pares_bloqueantes_ignorando_solos, potencial, todos_estables,
    todos_los_emparejamientos, validar_instancia,
)

ORDENES = [("cola", 0), ("pila", 0), ("azar", 1), ("azar", 2)]

# PDF, conferencia 3, sección 7 (índices desde 0): a1: b4>b1>b3>b2 ...
PDF_A = [[3, 0, 2, 1], [3, 0, 1, 2], [2, 3, 1, 0], [0, 2, 3, 1]]
PDF_B = [[1, 2, 3, 0], [0, 2, 3, 1], [3, 1, 0, 2], [3, 0, 2, 1]]
# PDF, sección 9: la instancia con tres emparejamientos estables
PDF3_A = [[0, 1, 2], [1, 2, 0], [2, 0, 1]]
PDF3_B = [[1, 2, 0], [2, 0, 1], [0, 1, 2]]


def instancias(semilla, cuantas, nmax, mmax, receptores_completos=None):
    """Instancias al azar con densidades variadas y receptores completos o no."""
    rng = random.Random(semilla)
    for i in range(cuantas):
        n, m = rng.randint(1, nmax), rng.randint(1, mmax)
        p = rng.choice([0.0, 0.2, 0.4, 0.6, 0.8, 1.0])
        completos = rng.random() < 0.5 if receptores_completos is None else receptores_completos
        yield instancia_incompleta(n, m, p, rng, receptores_completos=completos, q=rng.choice([0.5, 0.8, 1.0]))


class TestDefiniciones(unittest.TestCase):
    """La definición de pareja bloqueante adaptada, caso por caso."""

    def test_pareja_bloqueante_clasica(self):
        # a0 prefiere b1 a b0, b1 prefiere a0 a a1:  (a0, b1) bloquea
        pa, pb = [[1, 0], [1]], [[0], [0, 1]]
        self.assertEqual(pares_bloqueantes([0, 1], pa, pb), [(0, 1)])

    def test_receptor_soltero_puede_bloquear(self):
        # a0 lista a b0 y b0 lista a a0, pero M los deja solos: bloquean
        self.assertEqual(pares_bloqueantes([None], [[0]], [[0]]), [(0, 0)])

    def test_proponente_soltero_puede_bloquear(self):
        # b0 tiene a a1 pero prefiere a a0, que está solo y la lista
        pa, pb = [[0], [0]], [[0, 1]]
        self.assertEqual(pares_bloqueantes([None, 0], pa, pb), [(0, 0)])

    def test_pareja_inaceptable_no_bloquea(self):
        # a0 lista a b0 pero b0 no lista a a0: dejarlos solos es estable
        self.assertEqual(pares_bloqueantes([None], [[0]], [[]]), [])
        self.assertTrue(es_estable([None], [[0]], [[]]))
        # b0 lista a a0 pero a0 no lista a b0
        self.assertEqual(pares_bloqueantes([None], [[]], [[0]]), [])
        self.assertTrue(es_estable([None], [[]], [[0]]))

    def test_receptor_que_prefiere_a_su_pareja_no_bloquea(self):
        pa, pb = [[0], [0]], [[1, 0]]
        self.assertEqual(pares_bloqueantes([None, 0], pa, pb), [])

    def test_racionalidad_individual(self):
        pa, pb = [[]], [[0]]                      # a0 no lista a b0
        self.assertFalse(es_individualmente_racional([0], pa, pb))
        self.assertTrue(es_individualmente_racional([None], pa, pb))
        pa, pb = [[0]], [[]]                      # b0 no lista a a0
        self.assertFalse(es_individualmente_racional([0], pa, pb))
        self.assertTrue(es_individualmente_racional([0], [[0]], [[0]]))

    def test_emparejamiento_invalido(self):
        self.assertFalse(es_emparejamiento([0, 0], [[0], [0]], [[0, 1]]))       # b0 dos veces
        self.assertFalse(es_emparejamiento([0], [[0], [0]], [[0, 1]]))          # largo equivocado

    def test_definicion_ingenua_que_ignora_solos_declara_estable_al_vacio(self):
        """Por qué hace falta la cláusula 'está solo': sin ella el emparejamiento vacío siempre pasa."""
        pa, pb = [[0]], [[0]]
        self.assertEqual(pares_bloqueantes_ignorando_solos([None], pa, pb), [])      # MAL: no ve nada
        self.assertEqual(pares_bloqueantes([None], pa, pb), [(0, 0)])                # BIEN
        rng = random.Random(1)
        distintos = 0
        for _ in range(200):
            pa, pb = instancia_incompleta(5, 5, 0.6, rng)
            vacio = [None] * 5
            ingenuo = not pares_bloqueantes_ignorando_solos(vacio, pa, pb)
            bien = not pares_bloqueantes(vacio, pa, pb)
            self.assertTrue(ingenuo)                    # la ingenua siempre dice "estable"
            distintos += ingenuo != bien
        self.assertGreater(distintos, 150)              # y se equivoca casi siempre

    def test_definicion_sin_racionalidad_permite_emparejar_a_quien_no_se_lista(self):
        """Por qué hace falta la cláusula 'racionalidad individual'."""
        pa, pb = [[]], [[0]]
        self.assertTrue(es_estable_sin_racionalidad([0], pa, pb))      # MAL: a0 está con alguien que no listó
        self.assertFalse(es_estable([0], pa, pb))                      # BIEN


class TestAlgoritmoAMano(unittest.TestCase):
    def test_instancia_del_documento_y_su_traza(self):
        traza = []
        M, k = gale_shapley_incompleto(EJEMPLO_A, EJEMPLO_B, traza=traza)
        self.assertEqual(M, [1, 0, None, 2, None])          # a1–b2, a2–b1, a4–b3; a3 y a5 solos
        self.assertEqual(k, 6)
        self.assertEqual(longitud_total(EJEMPLO_A), 9)
        self.assertEqual(traza, [(0, 0, None, 0), (1, 0, 0, 1), (2, 0, 1, 1),
                                 (3, 2, None, 3), (4, 2, 3, 3), (0, 1, None, 0)])
        self.assertTrue(es_estable(M, EJEMPLO_A, EJEMPLO_B))
        self.assertEqual(todos_estables(EJEMPLO_A, EJEMPLO_B), [M])         # y es el único estable

    def test_listas_vacias(self):
        M, k = gale_shapley_incompleto([[], [], []], [[0, 1, 2], [0, 1, 2]])
        self.assertEqual((M, k), ([None, None, None], 0))
        self.assertTrue(es_estable(M, [[], [], []], [[0, 1, 2], [0, 1, 2]]))

    def test_sin_receptores(self):
        self.assertEqual(gale_shapley_incompleto([[], []], []), ([None, None], 0))

    def test_sin_proponentes(self):
        self.assertEqual(gale_shapley_incompleto([], [[], []]), ([], 0))

    def test_dos_proponentes_para_una_receptora_no_hay_emparejamiento_perfecto(self):
        pa, pb = [[0], [0]], [[1, 0]]
        M, k = gale_shapley_incompleto(pa, pb)
        self.assertEqual(M, [None, 0])                       # b0 prefiere a a1
        self.assertEqual(k, 2)
        self.assertTrue(es_estable(M, pa, pb))
        for E in todos_los_emparejamientos(pa, pb):          # ningún emparejamiento tiene 2 parejas
            self.assertLessEqual(sum(b is not None for b in E), 1)

    def test_receptora_que_no_lista_al_proponente_lo_rechaza(self):
        pa, pb = [[0, 1]], [[], [0]]                         # b0 no lista a a0; b1 sí
        M, k = gale_shapley_incompleto(pa, pb)
        self.assertEqual((M, k), ([1], 2))                  # a0 propone a b0 (rechazado), luego a b1
        self.assertTrue(es_estable(M, pa, pb))

    def test_mas_receptores_que_proponentes_y_al_reves(self):
        rng = random.Random(5)
        for n, m in [(2, 6), (6, 2), (1, 5), (5, 1)]:
            pa, pb = instancia_incompleta(n, m, 0.8, rng)
            M, _ = gale_shapley_incompleto(pa, pb, vigilar=True)
            self.assertTrue(es_estable(M, pa, pb))
            self.assertLessEqual(sum(b is not None for b in M), min(n, m))

    def test_instancia_del_pdf_4x4_seccion_7(self):
        """PDF: resultado a1–b4, a2–b1, a3–b2, a4–b3 en 8 propuestas."""
        M, k = gale_shapley_incompleto(PDF_A, PDF_B)
        self.assertEqual((M, k), ([3, 0, 1, 2], 8))

    def test_instancia_del_pdf_3x3_seccion_9(self):
        """PDF: tres emparejamientos estables, y Gale-Shapley devuelve el de los proponentes."""
        self.assertEqual(len(todos_estables(PDF3_A, PDF3_B)), 3)
        self.assertEqual(gale_shapley_incompleto(PDF3_A, PDF3_B)[0], [0, 1, 2])

    def test_con_listas_completas_reproduce_el_programa_del_pdf(self):
        rng = random.Random(21)
        for _ in range(300):
            n = rng.randint(1, 9)
            pa = [rng.sample(range(n), n) for _ in range(n)]
            pb = [rng.sample(range(n), n) for _ in range(n)]
            for orden, sem in ORDENES:
                self.assertEqual(gale_shapley_incompleto(pa, pb, orden, sem),
                                 gale_shapley_completo(pa, pb, orden, sem))

    def test_instancias_mal_formadas(self):
        with self.assertRaises(ValueError):
            validar_instancia([[0, 0]], [[0]])           # repetido
        with self.assertRaises(ValueError):
            validar_instancia([[1]], [[0]])              # receptor que no existe
        with self.assertRaises(ValueError):
            validar_instancia([[0]], [[3]])              # proponente que no existe


class TestPotencial(unittest.TestCase):
    """Φ = pares (a, b) con b en la lista de a que a todavía no ha propuesto."""

    def test_vigilado_en_800_instancias(self):
        """El assert interno comprueba (P), (I1) y (I2) en cada vuelta."""
        total = 0
        for pa, pb in instancias(1, 800, 12, 12):
            for orden, sem in ORDENES:
                gale_shapley_incompleto(pa, pb, orden, sem, vigilar=True)
                total += 1
        self.assertEqual(total, 3200)

    def test_baja_exactamente_uno_por_vuelta(self):
        for pa, pb in instancias(2, 300, 10, 10):
            hist = []
            M, k = gale_shapley_incompleto(pa, pb, historial_phi=hist)
            self.assertEqual(hist[0], longitud_total(pa))
            self.assertEqual(len(hist), k + 1)
            for antes, despues in zip(hist, hist[1:]):
                self.assertEqual(despues, antes - 1)
            self.assertGreaterEqual(hist[-1], 0)
            self.assertEqual(hist[-1], longitud_total(pa) - k)

    def test_propuestas_a_lo_sumo_la_suma_de_las_listas(self):
        for pa, pb in instancias(3, 600, 14, 14):
            for orden, sem in ORDENES:
                self.assertLessEqual(gale_shapley_incompleto(pa, pb, orden, sem)[1], longitud_total(pa))

    def test_la_cota_se_alcanza_y_a_veces_sobra(self):
        self.assertEqual(gale_shapley_incompleto([[0], [0]], [[0, 1]])[1], 2)      # = ℓ
        self.assertEqual(gale_shapley_incompleto([[0, 1]], [[0], [0]])[1], 1)      # < ℓ = 2

    def test_la_cota_es_n_por_m_con_listas_completas(self):
        """n proponentes con la misma lista y receptores que prefieren por índice: n(n+1)/2 propuestas."""
        for n in range(1, 25):
            pa = [list(range(n)) for _ in range(n)]
            pb = [list(range(n)) for _ in range(n)]
            M, k = gale_shapley_incompleto(pa, pb, orden="cola")
            self.assertLessEqual(k, n * n)
            self.assertEqual(M, list(range(n)))

    def test_postcondicion_quien_queda_solo_agoto_su_lista(self):
        """Todo proponente solo le propuso a todos los de su lista; los que lo rechazaron lo prefieren menos que a su pareja."""
        for pa, pb in instancias(4, 500, 9, 9):
            M, _ = gale_shapley_incompleto(pa, pb)
            pareja_de_b = {b: a for a, b in enumerate(M) if b is not None}
            for a, b_a in enumerate(M):
                if b_a is not None:
                    continue
                for b in pa[a]:
                    if a not in pb[b]:
                        continue                                  # inaceptable para b
                    self.assertIn(b, pareja_de_b)                 # b está comprometida...
                    self.assertLess(pb[b].index(pareja_de_b[b]), pb[b].index(a))   # ...con alguien mejor


class TestEstabilidad(unittest.TestCase):
    """El resultado es estable: el teorema central del ejercicio."""

    def test_2000_instancias_aleatorias_todos_los_ordenes(self):
        total = 0
        for pa, pb in instancias(10, 2000, 9, 9):
            for orden, sem in ORDENES:
                M, _ = gale_shapley_incompleto(pa, pb, orden, sem)
                self.assertTrue(es_emparejamiento(M, pa, pb))
                self.assertTrue(es_individualmente_racional(M, pa, pb))
                self.assertEqual(pares_bloqueantes(M, pa, pb), [])
                total += 1
        self.assertEqual(total, 8000)

    def test_solo_el_caso_del_enunciado_receptores_completos(self):
        for pa, pb in instancias(11, 800, 10, 10, receptores_completos=True):
            self.assertTrue(es_estable(gale_shapley_incompleto(pa, pb)[0], pa, pb))

    def test_el_resultado_esta_entre_los_estables_que_enumera_la_fuerza_bruta(self):
        for pa, pb in instancias(12, 300, 5, 5):
            M, _ = gale_shapley_incompleto(pa, pb)
            self.assertIn(M, todos_estables(pa, pb))

    def test_siempre_existe_un_estable(self):
        for pa, pb in instancias(13, 300, 5, 5):
            self.assertGreaterEqual(len(todos_estables(pa, pb)), 1)

    def test_el_resultado_no_depende_del_orden(self):
        for pa, pb in instancias(14, 500, 10, 10):
            resultados = [gale_shapley_incompleto(pa, pb, o, s)[0] for o, s in ORDENES]
            self.assertTrue(all(M == resultados[0] for M in resultados))

    def test_el_emparejamiento_vacio_casi_nunca_es_estable(self):
        """Si existe al menos una pareja aceptable, el vacío tiene una bloqueante."""
        for pa, pb in instancias(15, 400, 6, 6):
            hay_aceptable = any(a in pb[b] for a, lista in enumerate(pa) for b in lista)
            vacio = [None] * len(pa)
            self.assertEqual(es_estable(vacio, pa, pb), not hay_aceptable)

    def test_perturbar_el_resultado_lo_vuelve_inestable_o_estable_pero_el_chequeo_es_consistente(self):
        """es_estable(M') coincide con 'M' está en la lista de la fuerza bruta' para TODO M'."""
        for pa, pb in instancias(16, 120, 4, 4):
            estables = todos_estables(pa, pb)
            for M in todos_los_emparejamientos(pa, pb):
                self.assertEqual(es_estable(M, pa, pb), M in estables)


class TestOptimalidad(unittest.TestCase):
    """Lo que se conserva (y lo que cambia) del teorema de optimalidad de la sección 9 de la conferencia 3."""

    def test_cada_proponente_recibe_su_mejor_pareja_valida(self):
        for pa, pb in instancias(20, 400, 5, 5):
            M, _ = gale_shapley_incompleto(pa, pb)
            self.assertEqual(M, mejor_pareja_valida(pa, pb))

    def test_quedar_solo_equivale_a_no_tener_pareja_valida(self):
        """Un proponente queda solo en Gale-Shapley <=> queda solo en todos los estables."""
        for pa, pb in instancias(21, 400, 5, 5):
            M, _ = gale_shapley_incompleto(pa, pb)
            estables = todos_estables(pa, pb)
            for a in range(len(pa)):
                self.assertEqual(M[a] is None, all(E[a] is None for E in estables))

    def test_ningun_proponente_prefiere_otro_estable(self):
        for pa, pb in instancias(22, 300, 5, 5):
            M, _ = gale_shapley_incompleto(pa, pb)
            for E in todos_estables(pa, pb):
                for a in range(len(pa)):
                    r_gs = len(pa[a]) if M[a] is None else pa[a].index(M[a])
                    r_e = len(pa[a]) if E[a] is None else pa[a].index(E[a])
                    self.assertLessEqual(r_gs, r_e)

    def test_mismos_agentes_emparejados_en_todos_los_estables(self):
        """
        Propiedad conocida (teorema de los hospitales rurales, Roth 1986): no la demostramos
        aquí, pero la verificamos por enumeración. Quien queda solo, queda solo en TODOS.
        """
        for pa, pb in instancias(23, 400, 5, 5):
            estables = todos_estables(pa, pb)
            proponentes = {frozenset(a for a, b in enumerate(E) if b is not None) for E in estables}
            receptores = {frozenset(b for b in E if b is not None) for E in estables}
            self.assertEqual(len(proponentes), 1)
            self.assertEqual(len(receptores), 1)


class TestGeneradores(unittest.TestCase):
    def test_densidades_extremas(self):
        rng = random.Random(0)
        pa, pb = instancia_incompleta(6, 5, 0.0, rng)
        self.assertEqual(pa, [[]] * 6)
        pa, pb = instancia_incompleta(6, 5, 1.0, rng)
        self.assertTrue(all(sorted(l) == list(range(5)) for l in pa))
        self.assertTrue(all(sorted(l) == list(range(6)) for l in pb))

    def test_las_instancias_generadas_son_validas(self):
        for pa, pb in instancias(30, 300, 15, 15):
            validar_instancia(pa, pb)

    def test_potencial_inicial_es_la_longitud_total(self):
        for pa, _ in instancias(31, 100, 10, 10):
            self.assertEqual(potencial(pa, [0] * len(pa)), longitud_total(pa))


if __name__ == "__main__":
    unittest.main(verbosity=2)
