"""
Casos de prueba del ejercicio 3.   Correr con:   python3 -m unittest ej03_test -v

  TestEspecificacion   sección 1-2  (los diseños cumplen el contrato frente al modelo)
  TestInvariante       sección 3    (el invariante de representación, ejecutado)
  TestCosto            sección 4    (O(1) en el PEOR caso, no amortizado)
  TestErrores          sección 6    (qué ven y qué no ven las pruebas)
  TestCodificada       sección 7    (la variante con una sola variable extra)
"""

import random
import unittest

from ej03_pila import (
    ModeloReferencia, PilaIngenua, PilaMinimo, PilaMinimoAux, PilaMinimoCodificada,
    PilaMinimoSinRestaurar, aplicar, costos_push_arreglo, generar_secuencia,
    primer_desacuerdo, todas_las_secuencias,
)

BUENOS = {
    "A (pares)": PilaMinimo,
    "B (auxiliar con <=)": lambda: PilaMinimoAux(estricto=False),
    "C (codificada)": PilaMinimoCodificada,
    "E (ingenua)": PilaIngenua,
}


class TestEspecificacion(unittest.TestCase):

    def test_exhaustivo_todas_las_secuencias_de_largo_8(self):
        """
        Todas las secuencias válidas de 8 operaciones con push de {0,1,2} y pop: 44 388
        secuencias. Tres valores alcanzan para todos los patrones de orden y de repetición
        entre los elementos. Se compara contra el modelo después de CADA operación.
        """
        secuencias = list(todas_las_secuencias(8, (0, 1, 2)))
        self.assertEqual(len(secuencias), 44388)
        for nombre, fabrica in BUENOS.items():
            for s in secuencias:
                self.assertIsNone(primer_desacuerdo(fabrica, s, vigilar=True), f"{nombre}: {s}")

    def test_aleatorio_con_distinta_cantidad_de_repetidos(self):
        rng = random.Random(3)
        for k in (1, 2, 3, 10, 10 ** 6):
            for _ in range(300):
                s = generar_secuencia(rng, 150, k)
                for nombre, fabrica in BUENOS.items():
                    self.assertIsNone(primer_desacuerdo(fabrica, s), f"{nombre}, k={k}")

    def test_aleatorio_con_reales_distintos(self):
        rng = random.Random(4)
        for _ in range(300):
            s = generar_secuencia(rng, 150, None)
            for nombre in ("A (pares)", "B (auxiliar con <=)", "E (ingenua)"):   # C es para enteros
                self.assertIsNone(primer_desacuerdo(BUENOS[nombre], s), nombre)

    def test_secuencias_monotonas(self):
        """Todo creciente y todo decreciente, y luego vaciar: los dos extremos del orden."""
        for valores in (list(range(100)), list(range(100, 0, -1)), [7] * 100):
            ops = [("push", v) for v in valores] + [("pop",)] * len(valores)
            for nombre, fabrica in BUENOS.items():
                self.assertIsNone(primer_desacuerdo(fabrica, ops), nombre)

    def test_precondiciones_pop_top_minimo_sobre_vacia(self):
        p = PilaMinimo()
        for operacion in (p.pop, p.top, p.minimo):
            with self.assertRaises(IndexError):
                operacion()
        p.push(1)
        p.pop()
        with self.assertRaises(IndexError):
            p.minimo()


class TestInvariante(unittest.TestCase):
    """m_i = min(v_0..v_i) para todo i."""

    def test_el_invariante_vale_tras_cada_operacion_en_secuencias_largas(self):
        rng = random.Random(5)
        for k in (2, 5, 50):
            for _ in range(60):
                p = PilaMinimo()
                p.verificar_invariante()                          # inicialización: pila vacía
                for op in generar_secuencia(rng, 300, k):
                    aplicar(p, op)
                    p.verificar_invariante()                      # mantenimiento

    def test_el_verificador_atrapa_un_nodo_corrupto(self):
        p = PilaMinimo()
        for v in (5, 3, 7):
            p.push(v)
        p.cabeza.minimo = 7                                       # debería ser 3
        with self.assertRaises(AssertionError):
            p.verificar_invariante()

    def test_pop_no_toca_los_nodos_que_quedan(self):
        """
        El invariante es sobre PREFIJOS (m_i depende solo de v_0..v_i), así que quitar el tope
        no puede romperlo: es lo que hace trivial el mantenimiento de pop.
        """
        rng = random.Random(6)
        p = PilaMinimo()
        for _ in range(200):
            p.push(rng.randrange(20))
        while not p.vacia():
            antes = []
            nodo = p.cabeza.siguiente
            while nodo is not None:
                antes.append((id(nodo), nodo.valor, nodo.minimo))
                nodo = nodo.siguiente
            p.pop()
            despues = []
            nodo = p.cabeza
            while nodo is not None:
                despues.append((id(nodo), nodo.valor, nodo.minimo))
                nodo = nodo.siguiente
            self.assertEqual(antes, despues)

    def test_invariante_de_la_pila_auxiliar(self):
        """B: M = [ s_i : s_i = min(s_0..s_i) ] (récords no estrictos) tras cada operación."""
        rng = random.Random(7)
        for k in (2, 3, 10):
            for _ in range(100):
                p, modelo = PilaMinimoAux(), ModeloReferencia()
                for op in generar_secuencia(rng, 200, k):
                    aplicar(p, op)
                    aplicar(modelo, op)
                    s = modelo.s
                    esperado = [s[i] for i in range(len(s)) if s[i] == min(s[:i + 1])]
                    self.assertEqual(p.M, esperado)

    def test_la_formulacion_debil_no_es_inductiva(self):
        """
        "minimo() devuelve el mínimo de la pila" no se puede demostrar por inducción si solo se guarda
        el mínimo global: para pop hace falta el mínimo de lo que QUEDA. Con una variable
        sola (diseño D) la afirmación se rompe en la secuencia push 2, push 1, pop.
        """
        d = PilaMinimoSinRestaurar()
        d.push(2)
        d.push(1)
        d.pop()
        modelo = ModeloReferencia()
        for op in [("push", 2), ("push", 1), ("pop",)]:
            aplicar(modelo, op)
        self.assertEqual(modelo.minimo(), 2)                      # lo correcto: queda [2]
        self.assertEqual(d.minimo(), 1)                           # lo que devuelve D: un valor que ya no está
        self.assertNotEqual(d.minimo(), modelo.minimo())


class TestCosto(unittest.TestCase):
    """Peor caso O(1) para cada operación, independiente del tamaño de la pila."""

    def test_costo_exacto_por_operacion_en_100000_operaciones(self):
        rng = random.Random(8)
        p = PilaMinimo()
        maximos = {"push": 0, "pop": 0, "top": 0, "minimo": 0}
        comparaciones = {"push": 0, "pop": 0, "top": 0, "minimo": 0}
        tam_max = 0
        for i in range(100000):
            if len(p) > 0 and rng.random() < 0.3:
                nombre = "pop"
                p.pop()
            else:
                nombre = "push"
                p.push(rng.randrange(1000))
            maximos[nombre] = max(maximos[nombre], p.costo_ultima)
            comparaciones[nombre] = max(comparaciones[nombre], p.comparaciones_ultima)
            if len(p) > 0 and i % 7 == 0:
                p.top()
                maximos["top"] = max(maximos["top"], p.costo_ultima)
                p.minimo()
                maximos["minimo"] = max(maximos["minimo"], p.costo_ultima)
            tam_max = max(tam_max, len(p))
        self.assertGreater(tam_max, 20000)                        # la pila llegó a ser grande
        self.assertEqual(maximos, {"push": 7, "pop": 4, "top": 2, "minimo": 2})
        self.assertEqual(comparaciones["push"], 1)                # push: 1 comparación; el resto, 0
        self.assertEqual(comparaciones["pop"], 0)

    def test_el_costo_no_depende_del_tamano(self):
        for n in (1, 10, 1000, 100000):
            p = PilaMinimo()
            for v in range(n):
                p.push(v)
            p.push(-1)
            self.assertEqual(p.costo_ultima, 7)
            p.minimo()
            self.assertEqual(p.costo_ultima, 2)
            p.pop()
            self.assertEqual(p.costo_ultima, 4)

    def test_la_solucion_ingenua_cuesta_2n_menos_1(self):
        for n in (1, 10, 100, 5000):
            p = PilaIngenua()
            for v in range(n):
                p.push(v)
            p.minimo()
            self.assertEqual(p.costo_ultima, 2 * n - 1)

    def test_con_arreglo_dinamico_el_push_es_amortizado_no_de_peor_caso(self):
        """Un push puede costar n/2 + 1 (la copia), aunque el promedio sea < 3 (conferencia 4)."""
        n = 4096
        costos = costos_push_arreglo(n)
        self.assertEqual(max(costos), 2048 + 1)
        self.assertLess(sum(costos) / n, 3)
        # en la lista enlazada, ningún push pasa de 7
        p = PilaMinimo()
        peor = 0
        for v in range(n):
            p.push(v)
            peor = max(peor, p.costo_ultima)
        self.assertEqual(peor, 7)


class TestErrores(unittest.TestCase):
    """Dos errores plausibles y qué baterías de pruebas los ven."""

    def test_conteo_exhaustivo_de_fallos(self):
        """Números de la sección 6 (secuencias válidas de largo 6 con valores {0,1,2})."""
        secuencias = list(todas_las_secuencias(6, (0, 1, 2)))
        self.assertEqual(len(secuencias), 2808)
        b_estricto = lambda: PilaMinimoAux(estricto=True)
        self.assertEqual(sum(primer_desacuerdo(b_estricto, s) is not None for s in secuencias), 678)
        self.assertEqual(sum(primer_desacuerdo(PilaMinimoSinRestaurar, s) is not None for s in secuencias), 441)
        # y de largo 8 (44 388 secuencias)
        secuencias = list(todas_las_secuencias(8, (0, 1, 2)))
        self.assertEqual(sum(primer_desacuerdo(b_estricto, s) is not None for s in secuencias), 15783)
        self.assertEqual(sum(primer_desacuerdo(PilaMinimoSinRestaurar, s) is not None for s in secuencias), 8622)

    def test_contraejemplos_minimos(self):
        """push 1, push 1, pop  rompe '<';   push 2, push 1, pop  rompe 'sin restaurar'."""
        s1 = [("push", 1), ("push", 1), ("pop",)]
        s2 = [("push", 2), ("push", 1), ("pop",)]
        b_estricto = lambda: PilaMinimoAux(estricto=True)
        self.assertEqual(primer_desacuerdo(b_estricto, s1), 2)
        self.assertEqual(primer_desacuerdo(PilaMinimoSinRestaurar, s2), 2)
        for fabrica in (PilaMinimo, lambda: PilaMinimoAux(False), PilaMinimoCodificada):
            self.assertIsNone(primer_desacuerdo(fabrica, s1))
            self.assertIsNone(primer_desacuerdo(fabrica, s2))

    def test_no_hay_secuencia_mas_corta_que_3_que_los_rompa(self):
        for largo in (1, 2):
            for s in todas_las_secuencias(largo, (0, 1, 2)):
                self.assertIsNone(primer_desacuerdo(lambda: PilaMinimoAux(True), s))
                self.assertIsNone(primer_desacuerdo(PilaMinimoSinRestaurar, s))

    def test_una_bateria_sin_repetidos_nunca_ve_el_error_de_menor_estricto(self):
        rng = random.Random(9)
        for _ in range(3000):
            s = generar_secuencia(rng, 40, None)                  # reales distintos
            self.assertIsNone(primer_desacuerdo(lambda: PilaMinimoAux(True), s))

    def test_la_tasa_de_deteccion_cae_al_crecer_el_rango_de_valores(self):
        rng = random.Random(10)

        def tasa(fabrica, k, n=2000):
            return sum(primer_desacuerdo(fabrica, generar_secuencia(rng, 40, k)) is not None
                       for _ in range(n)) / n

        estricto = lambda: PilaMinimoAux(estricto=True)
        self.assertEqual(tasa(estricto, 1), 1.0)                  # todos iguales: falla siempre
        self.assertGreater(tasa(estricto, 3), 0.9)
        self.assertLess(tasa(estricto, 1000), 0.03)
        self.assertEqual(tasa(estricto, 10 ** 6), 0.0)

    def test_una_bateria_solo_de_push_nunca_ve_el_error_de_no_restaurar(self):
        rng = random.Random(11)
        for _ in range(2000):
            s = [("push", rng.randrange(50)) for _ in range(30)]
            self.assertIsNone(primer_desacuerdo(PilaMinimoSinRestaurar, s))

    def test_no_restaurar_falla_en_la_mayoria_de_las_mezclas(self):
        rng = random.Random(12)
        n = 2000
        fallos = sum(primer_desacuerdo(PilaMinimoSinRestaurar, generar_secuencia(rng, 40, None)) is not None
                     for _ in range(n)) / n
        self.assertTrue(0.70 < fallos < 0.86, fallos)
        # y con todos los valores iguales nunca falla: el mínimo no puede "perderse"
        for _ in range(500):
            self.assertIsNone(primer_desacuerdo(PilaMinimoSinRestaurar, generar_secuencia(rng, 40, 1)))


class TestCodificada(unittest.TestCase):

    def test_el_ejemplo_de_la_seccion_7(self):
        p = PilaMinimoCodificada()
        for v in (5, 3, 7, 3, 1):
            p.push(v)
        self.assertEqual(p.almacenado(), ([5, 1, 7, 3, -1], 1))

    def test_el_invariante_de_representacion(self):
        rng = random.Random(13)
        for _ in range(200):
            p, modelo = PilaMinimoCodificada(), ModeloReferencia()
            for op in generar_secuencia(rng, 120, 30):
                op = ("push", op[1] - 15) if op[0] == "push" else op        # incluye negativos
                aplicar(p, op)
                aplicar(modelo, op)
                s = modelo.s
                E, m = p.almacenado()
                self.assertEqual(len(E), len(s))
                if not s:
                    continue
                self.assertEqual(m, min(s))
                mu = None
                for i, v in enumerate(s):
                    if i == 0:
                        esperado, mu = v, v
                    elif v >= mu:
                        esperado = v
                    else:
                        esperado, mu = 2 * v - mu, v
                    self.assertEqual(E[i], esperado)
                # clave: la entrada del tope está codificada  <=>  E[top] < m
                self.assertEqual(E[-1] < m, E[-1] != s[-1])

    def test_contra_el_modelo_con_negativos_y_repetidos(self):
        rng = random.Random(14)
        for _ in range(500):
            s = [(op[0], op[1] - 40) if op[0] == "push" else op for op in generar_secuencia(rng, 100, 80)]
            self.assertIsNone(primer_desacuerdo(PilaMinimoCodificada, s))

    def test_sale_del_rango_de_64_bits_con_valores_que_si_caben(self):
        """
        Con palabras de 64 bits (conferencia 1, sección 9) los valores caben en int64 pero el
        valor codificado 2x - m puede no caber: la variante C necesita un bit más.
        """
        INT64_MIN = -2 ** 63
        p = PilaMinimoCodificada()
        p.push(2 ** 62)
        p.push(-2 ** 62)                       # ambos están en [-2^63, 2^63 - 1]
        E, _ = p.almacenado()
        self.assertLess(E[-1], INT64_MIN)      # 2·(-2^62) - 2^62 = -3·2^62
        # el diseño A guardaría solo valores originales y mínimos: siempre dentro del rango
        a = PilaMinimo()
        a.push(2 ** 62)
        a.push(-2 ** 62)
        self.assertTrue(all(INT64_MIN <= v <= 2 ** 63 - 1 for v in (a.cabeza.valor, a.cabeza.minimo)))
        self.assertEqual(p.minimo(), -2 ** 62)   # en Python, sin límite, sigue siendo correcto


if __name__ == "__main__":
    unittest.main(verbosity=2)
