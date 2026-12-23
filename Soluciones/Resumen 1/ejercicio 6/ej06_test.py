"""
Casos de prueba del ejercicio 6.   Correr con:   python3 -m unittest ej06_test -v

Cada clase prueba una afirmación del ejercicio-06.md. El minimax exacto para n = 5
(9 comparaciones, 1683 formas) tarda unos 50 s y no está aquí: ver ej06_busqueda.py.
"""

import random
import unittest
from itertools import product

from ej06_busqueda import (
    Matriz, adversario, binaria_por_filas, caso_aleatorio, celdas_criticas, con_x_en,
    escalera, escalera_con_presupuesto, escalera_descarta_mal,
    escalera_esquina_superior_izquierda, escalera_inferior_izquierda, escalera_vigilada,
    esta_ordenada, etiquetados_consistentes, fuerza_bruta, matriz_adversaria,
    matriz_aleatoria, valor_del_juego, x_adversario,
)

CORRECTOS = [escalera, escalera_inferior_izquierda, binaria_por_filas, fuerza_bruta]


def todas_las_matrices(n, valores, estricta):
    """Todas las matrices n×n con filas y columnas crecientes y entradas en range(valores)."""
    A = [[0] * n for _ in range(n)]

    def rec(k):
        if k == n * n:
            yield [fila[:] for fila in A]
            return
        i, j = divmod(k, n)
        minimo = 0
        for previo in ((A[i - 1][j] if i else None), (A[i][j - 1] if j else None)):
            if previo is not None:
                minimo = max(minimo, previo + (1 if estricta else 0))
        for v in range(minimo, valores):
            A[i][j] = v
            yield from rec(k + 1)

    yield from rec(0)


class TestGeneradoresYPrecondicion(unittest.TestCase):
    def test_matrices_aleatorias_cumplen_la_precondicion(self):
        rng = random.Random(1)
        for n in [1, 2, 5, 30]:
            self.assertTrue(esta_ordenada(matriz_aleatoria(n, rng, estricta=True), True))
            self.assertTrue(esta_ordenada(matriz_aleatoria(n, rng, estricta=False), False))

    def test_el_verificador_de_precondicion_rechaza_lo_desordenado(self):
        self.assertFalse(esta_ordenada([[1, 3], [2, 2]], True))      # la segunda fila
        self.assertFalse(esta_ordenada([[1, 2], [0, 3]], True))      # la primera columna
        self.assertTrue(esta_ordenada([[1, 1], [1, 1]], False))
        self.assertFalse(esta_ordenada([[1, 1], [1, 1]], True))

    def test_la_matriz_adversaria_es_estricta_y_no_tiene_a_x(self):
        for n in range(1, 40):
            A = matriz_adversaria(n)
            self.assertTrue(esta_ordenada(A, True), f"n = {n}")
            self.assertNotIn(x_adversario(n), [v for fila in A for v in fila], f"n = {n}")

    def test_cada_instancia_con_x_es_estricta_y_tiene_exactamente_un_x(self):
        for n in range(1, 25):
            for c in celdas_criticas(n):
                A = con_x_en(n, c)
                self.assertTrue(esta_ordenada(A, True), f"n = {n}, c = {c}")
                self.assertEqual([v for fila in A for v in fila].count(x_adversario(n)), 1)
                self.assertEqual(A[c[0]][c[1]], x_adversario(n))

    def test_hay_exactamente_2n_menos_1_celdas_criticas(self):
        for n in range(1, 60):
            cs = celdas_criticas(n)
            self.assertEqual(len(cs), 2 * n - 1)
            self.assertEqual(len(set(cs)), 2 * n - 1)

    def test_poner_x_en_una_celda_no_critica_rompe_el_orden(self):
        """Por eso la prueba solo puede usar las celdas de las dos diagonales."""
        for n in range(2, 12):
            criticas = set(celdas_criticas(n))
            for i in range(n):
                for j in range(n):
                    if (i, j) in criticas:
                        continue
                    A = matriz_adversaria(n)
                    A[i][j] = x_adversario(n)
                    self.assertFalse(esta_ordenada(A, True), f"n = {n}, c = {(i, j)}")


class TestCorrectitud(unittest.TestCase):
    """El algoritmo contra el oráculo de fuerza bruta (`contiene_x`)."""

    def comprobar(self, algoritmo, A, x):
        M = Matriz(A, x)
        self.assertEqual(algoritmo(M), M.contiene_x(), f"{algoritmo.__name__}, x = {x}, A = {A}")

    def test_exhaustivo_n_1_2_3_estricto_y_no_estricto(self):
        """Todas las matrices pequeñas y todos los x (incluidos los de afuera del rango)."""
        casos = matrices = 0
        # (n, cantidad de valores, estricta): las estrictas de 3×3 necesitan >= 5 valores,
        # así que se les da más rango para que no quede una sola matriz
        for n, valores, estricta in [(1, 4, True), (1, 4, False), (2, 6, True), (2, 6, False),
                                     (3, 8, True), (3, 5, False)]:
            for A in todas_las_matrices(n, valores, estricta):
                matrices += 1
                for x in range(-1, valores + 1):
                    for algoritmo in (escalera, escalera_inferior_izquierda):
                        self.comprobar(algoritmo, A, x)
                    casos += 1
        self.assertGreater(matrices, 4000)
        self.assertGreater(casos, 30_000)

    def test_aleatorio_contra_fuerza_bruta(self):
        rng = random.Random(2)
        for n in [1, 2, 3, 7, 16, 40]:
            for estricta in (True, False):
                for _ in range(150):
                    A, x = caso_aleatorio(n, rng, estricta)
                    for algoritmo in CORRECTOS:
                        self.comprobar(algoritmo, A, x)

    def test_casos_borde(self):
        A = [[5]]
        self.comprobar(escalera, A, 5)
        self.comprobar(escalera, A, 4)
        self.comprobar(escalera, A, 6)
        B = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
        for x in range(0, 11):                   # todos, incluidos los que están afuera
            self.comprobar(escalera, B, x)
        for (i, j) in [(0, 0), (0, 2), (2, 0), (2, 2), (1, 1)]:     # esquinas y centro
            self.comprobar(escalera, B, B[i][j])

    def test_matriz_con_todos_los_valores_iguales(self):
        n = 6
        A = [[5] * n for _ in range(n)]
        self.comprobar(escalera, A, 5)
        self.comprobar(escalera, A, 4)
        self.comprobar(escalera, A, 6)
        M = Matriz(A, 5)
        escalera(M)
        self.assertEqual(M.costo, 1)             # la primera celda ya es igual a x

    def test_x_en_las_cuatro_esquinas_de_una_matriz_grande(self):
        n = 50
        A = matriz_aleatoria(n, random.Random(3))
        for (i, j) in [(0, 0), (0, n - 1), (n - 1, 0), (n - 1, n - 1)]:
            self.comprobar(escalera, A, A[i][j])
            self.comprobar(escalera_inferior_izquierda, A, A[i][j])

    def test_una_matriz_por_cada_x_posible(self):
        """Con valores 0..99, cada x de -1 a 100 (los que están y los que no)."""
        n = 8
        A = matriz_aleatoria(n, random.Random(4))
        for x in range(-1, A[-1][-1] + 2):
            self.comprobar(escalera, A, x)


class TestInvarianteYPotencial(unittest.TestCase):
    def test_la_version_vigilada_no_dispara_ninguna_asercion(self):
        rng = random.Random(5)
        for n in [1, 2, 3, 5, 12, 30]:
            for estricta in (True, False):
                for _ in range(120):
                    A, x = caso_aleatorio(n, rng, estricta)
                    respuesta, vueltas = escalera_vigilada(Matriz(A, x), A)
                    self.assertEqual(respuesta, Matriz(A, x).contiene_x())
                    self.assertLessEqual(vueltas, 2 * n - 1)

    def test_el_invariante_se_rompe_con_el_error_plantado(self):
        """Si se descarta la fila en vez de la columna, la vigilancia lo detecta."""
        def vigilada_mala(M, datos):
            n, x = M.n, M.x
            i, j = 0, n - 1
            vivas = {(r, c) for r in range(n) for c in range(n) if datos[r][c] == x}
            while i < n and j >= 0:
                if vivas:
                    assert any(r >= i and c <= j for (r, c) in vivas), "invariante roto"
                r = M.comparar(i, j)
                if r == 0:
                    return True
                if r < 0:
                    i += 1       # MAL
                else:
                    j -= 1       # MAL
            return False

        rng = random.Random(6)
        rotos = 0
        for _ in range(200):
            A, x = caso_aleatorio(8, rng)
            try:
                vigilada_mala(Matriz(A, x), A)
            except AssertionError:
                rotos += 1
        self.assertGreater(rotos, 10)


class TestCosto(unittest.TestCase):
    def test_nunca_mas_de_2n_menos_1_comparaciones(self):
        rng = random.Random(7)
        for n in [1, 2, 3, 10, 25, 60]:
            for estricta in (True, False):
                for _ in range(200):
                    A, x = caso_aleatorio(n, rng, estricta)
                    for algoritmo in (escalera, escalera_inferior_izquierda):
                        M = Matriz(A, x)
                        algoritmo(M)
                        self.assertLessEqual(M.costo, 2 * n - 1)

    def test_exactamente_2n_menos_1_sobre_la_instancia_adversaria(self):
        for n in range(1, 61):
            M = Matriz(matriz_adversaria(n), x_adversario(n))
            self.assertFalse(escalera(M))
            self.assertEqual(M.costo, 2 * n - 1, f"n = {n}")

    def test_sobre_la_instancia_adversaria_consulta_exactamente_las_celdas_criticas(self):
        for n in range(1, 40):
            M = Matriz(matriz_adversaria(n), x_adversario(n))
            escalera(M)
            self.assertEqual(sorted(M.consultas), sorted(celdas_criticas(n)))
            self.assertEqual(len(set(M.consultas)), len(M.consultas))      # sin repetir celdas

    def test_el_recorrido_en_zigzag_sobre_la_instancia_adversaria(self):
        """La escalera visita (0,n-1), (0,n-2), (1,n-2), (1,n-3), ... (n-1,0)."""
        n = 6
        M = Matriz(matriz_adversaria(n), x_adversario(n))
        escalera(M)
        esperado = []
        i, j = 0, n - 1
        for paso in range(2 * n - 1):
            esperado.append((i, j))
            if paso % 2 == 0:
                j -= 1
            else:
                i += 1
        self.assertEqual(M.consultas, esperado)

    def test_n_log_n_y_n_cuadrado_cuestan_mas(self):
        n = 64
        M = Matriz(matriz_adversaria(n), x_adversario(n))
        binaria_por_filas(M)
        self.assertGreater(M.costo, 2 * n - 1)
        M = Matriz(matriz_adversaria(n), x_adversario(n))
        fuerza_bruta(M)
        self.assertEqual(M.costo, n * n)


class TestAdversario(unittest.TestCase):
    """La cota inferior de 2n - 1, ejecutada."""

    def test_todo_algoritmo_correcto_consulta_las_2n_menos_1_celdas_criticas(self):
        for n in range(1, 17):
            for algoritmo in CORRECTOS:
                veredicto = adversario(algoritmo, n)
                self.assertEqual(veredicto[0], "ok", f"{algoritmo.__name__}, n = {n}")

    def test_un_presupuesto_menor_que_2n_menos_1_siempre_tiene_contraejemplo(self):
        for n in range(1, 16):
            for k in range(0, 2 * n - 1):
                veredicto = adversario(escalera_con_presupuesto(k), n)
                self.assertEqual(veredicto[0], "contraejemplo", f"n = {n}, k = {k}")
                _, celda, A = veredicto
                self.assertIn(celda, celdas_criticas(n))
                self.assertTrue(esta_ordenada(A, True))
                M = Matriz(A, x_adversario(n))
                self.assertTrue(M.contiene_x())
                self.assertFalse(escalera_con_presupuesto(k)(M))

    def test_con_presupuesto_2n_menos_1_ya_no_hay_contraejemplo(self):
        for n in range(1, 16):
            self.assertEqual(adversario(escalera_con_presupuesto(2 * n - 1), n)[0], "ok")

    def test_la_optimizacion_inocente_falla_justo_en_la_ultima_celda(self):
        """Ahorrarse la última comparación (2n - 2) se equivoca cuando x está en (n-1, 0)."""
        for n in range(2, 20):
            _, celda, A = adversario(escalera_con_presupuesto(2 * n - 2), n)
            self.assertEqual(celda, (n - 1, 0))
            self.assertEqual(A[n - 1][0], x_adversario(n))

    def test_los_algoritmos_incorrectos_tambien_son_atrapados(self):
        for n in range(2, 12):
            for algoritmo in (escalera_descarta_mal, escalera_esquina_superior_izquierda):
                self.assertEqual(adversario(algoritmo, n)[0], "contraejemplo", algoritmo.__name__)

    def test_el_contraejemplo_es_lo_que_la_prueba_dice(self):
        """Mismas respuestas en N0 y en M_c: el algoritmo no puede distinguirlas."""
        n = 9
        c = (3, 5)                                              # diagonal n - 1 = 8: crítica
        x = x_adversario(n)
        a, b = Matriz(matriz_adversaria(n), x), Matriz(con_x_en(n, c), x)
        for (i, j) in [(r, s) for r in range(n) for s in range(n) if (r, s) != c]:
            self.assertEqual(a.comparar(i, j), b.comparar(i, j))
        self.assertNotEqual(a.comparar(*c), b.comparar(*c))


class TestMinimaxExacto(unittest.TestCase):
    """Comprobación independiente: el mejor algoritmo posible, calculado por fuerza bruta."""

    def test_el_valor_del_juego_es_2n_menos_1(self):
        for n in (1, 2, 3, 4):
            valor, formas = valor_del_juego(n)
            self.assertEqual(valor, 2 * n - 1, f"n = {n}")

    def test_las_formas_consistentes_son_los_numeros_de_delannoy_centrales(self):
        """3, 13, 63, 321, 1683 (curiosidad: cuenta las formas de cortar la matriz por una escalera)."""
        for n, esperado in [(1, 3), (2, 13), (3, 63), (4, 321)]:
            self.assertEqual(len(etiquetados_consistentes(n)), esperado)

    def test_cada_forma_es_realizable_por_una_matriz_estricta(self):
        """Si no, el minimax contaría matrices que no existen."""
        for n in (1, 2, 3):
            for forma in etiquetados_consistentes(n):
                A = [[0] * n for _ in range(n)]
                for i in range(n):
                    for j in range(n):
                        e = forma[i * n + j]
                        A[i][j] = (i + j - 1000) if e == 0 else (0 if e == 1 else i + j + 1000)
                self.assertTrue(esta_ordenada(A, True), (n, forma))
                for i in range(n):
                    for j in range(n):
                        v = A[i][j]
                        self.assertEqual(forma[i * n + j], 0 if 0 > v else (1 if v == 0 else 2))

    def test_el_escalera_alcanza_el_valor_del_juego(self):
        for n in (1, 2, 3, 4):
            M = Matriz(matriz_adversaria(n), x_adversario(n))
            escalera(M)
            self.assertEqual(M.costo, valor_del_juego(n)[0])


class TestErroresPlantados(unittest.TestCase):
    """Lo que ven (y lo que no ven) las pruebas al azar."""

    def tasa_de_fallos(self, algoritmo, n, pruebas, semilla):
        rng = random.Random(semilla)
        malos = 0
        for _ in range(pruebas):
            A, x = caso_aleatorio(n, rng)
            M = Matriz(A, x)
            if algoritmo(M) != M.contiene_x():
                malos += 1
        return malos / pruebas

    def test_la_escalera_correcta_no_falla_nunca(self):
        self.assertEqual(self.tasa_de_fallos(escalera, 10, 2000, 1), 0)

    def test_el_error_de_intercambio_lo_ven_las_pruebas_al_azar_enseguida(self):
        self.assertGreater(self.tasa_de_fallos(escalera_descarta_mal, 10, 1000, 2), 0.30)

    def test_la_optimizacion_de_2n_menos_2_es_casi_invisible_para_pruebas_al_azar(self):
        for n in (10, 20, 40):
            self.assertLess(self.tasa_de_fallos(escalera_con_presupuesto(2 * n - 2), n, 2000, n), 0.01)

    def test_un_presupuesto_de_n_se_nota_mas_pero_no_siempre(self):
        tasa = self.tasa_de_fallos(escalera_con_presupuesto(20), 20, 3000, 3)
        self.assertGreater(tasa, 0.005)
        self.assertLess(tasa, 0.25)


if __name__ == "__main__":
    unittest.main(verbosity=2)
