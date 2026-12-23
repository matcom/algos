"""
Casos de prueba del ejercicio 5.   Correr con:   python3 -m unittest ej05_test -v

  TestEstructura     sección 1  (la lista en forma de ρ y el recorrido w_i)
  TestInvariante     sección 2  (invariante ejecutado en cada vuelta)
  TestCorrectitud    sección 3  (se encuentran si y solo si hay ciclo; dónde y cuándo)
  TestTerminacion    sección 4  (potenciales)
  TestCosto          sección 5  (desreferencias exactas, peor caso, memoria O(1))
  TestErrores        sección 6  (qué ven y qué no ven las pruebas)
  TestVelocidades    sección 7  (el argumento no usa que la velocidad sea exactamente 2)
"""

import itertools
import random
import tracemalloc
import unittest

from ej05_floyd import (
    Nodo, construir, derefs_con_ciclo, derefs_sin_ciclo, estructuras, floyd, floyd_por_valor,
    floyd_sin_chequeo, floyd_velocidades, gancho_invariante, iteraciones_sin_ciclo, k_estrella,
    k_estrella_velocidades, nodo_del_encuentro, potencial_con_ciclo, potencial_sin_ciclo,
    recorrido, tiene_ciclo_visitados,
)


class TestEstructura(unittest.TestCase):

    def test_construir_hace_la_forma_de_rho(self):
        for mu, lam in estructuras(12):
            cab, nodos = construir(mu, lam)
            self.assertEqual(len(nodos), mu + lam)
            if mu + lam == 0:
                self.assertIsNone(cab)
                continue
            for i in range(mu + lam - 1):
                self.assertIs(nodos[i]._sig, nodos[i + 1])
            ultimo = nodos[-1]._sig
            self.assertIs(ultimo, nodos[mu] if lam > 0 else None)

    def test_el_oraculo_dice_hay_ciclo_si_y_solo_si_lam_positivo(self):
        for mu, lam in estructuras(20):
            cab, _ = construir(mu, lam)
            self.assertEqual(tiene_ciclo_visitados(cab), lam > 0)

    def test_recorrido_coincide_con_seguir_los_punteros(self):
        for mu, lam in estructuras(12):
            cab, _ = construir(mu, lam)
            p = cab
            for i in range(80):
                esperado = recorrido(mu, lam, i)
                self.assertEqual(None if p is None else p.indice, esperado, f"mu={mu}, lam={lam}, i={i}")
                if p is not None:
                    p = p._sig

    def test_lema_del_recorrido_w_i_igual_w_j_si_y_solo_si(self):
        """
        Con ciclo:  w_i = w_j  <=>  i = j  o  (i, j >= mu  y  lam divide a i - j).
        Sin ciclo:  w_i = w_j  <=>  i = j  (todos los nodos son distintos).
        """
        for mu, lam in estructuras(12):
            for i in range(60):
                for j in range(60):
                    wi, wj = recorrido(mu, lam, i), recorrido(mu, lam, j)
                    if wi is None or wj is None:
                        continue
                    if lam == 0:
                        esperado = i == j
                    else:
                        esperado = i == j or (i >= mu and j >= mu and (i - j) % lam == 0)
                    self.assertEqual(wi == wj, esperado, f"mu={mu}, lam={lam}, i={i}, j={j}")


class TestInvariante(unittest.TestCase):

    def test_el_invariante_vale_en_cada_vuelta_de_todas_las_estructuras_de_hasta_14_nodos(self):
        """t = w_k, h = w_2k y ningún encuentro previo, en 120 estructuras (con y sin ciclo, la lista vacía incluida)."""
        casos = 0
        for mu, lam in estructuras(14):
            cab, _ = construir(mu, lam)
            floyd(cab, gancho=gancho_invariante(mu, lam))
            casos += 1
        self.assertEqual(casos, 120)

    def test_el_invariante_con_estructuras_grandes_al_azar(self):
        rng = random.Random(20)
        for _ in range(300):
            mu, lam = rng.randrange(0, 200), rng.randrange(0, 200)
            cab, _ = construir(mu, lam)
            floyd(cab, gancho=gancho_invariante(mu, lam))

    def test_el_verificador_atrapa_una_liebre_que_va_a_velocidad_3(self):
        """Un algoritmo con liebre a velocidad 3 viola t = w_k, h = w_2k: el verificador lo detecta."""
        cab, _ = construir(4, 5)
        verificar = gancho_invariante(4, 5)
        t = h = cab
        verificar(0, t, h)
        with self.assertRaises(AssertionError):
            h = h._sig._sig._sig
            t = t._sig
            verificar(1, t, h)

    def test_el_verificador_atrapa_comparar_antes_de_moverse(self):
        """Declarar encuentro en la configuración inicial (t = h = cabeza) sería falso con k >= 1."""
        cab, _ = construir(3, 0)
        verificar = gancho_invariante(3, 0)
        verificar(0, cab, cab)
        with self.assertRaises(AssertionError):
            verificar(1, cab, cab)                     # t y h no pueden ser el mismo nodo en k = 1 sin ciclo


class TestCorrectitud(unittest.TestCase):

    def test_se_encuentran_si_y_solo_si_hay_ciclo_exhaustivo(self):
        """Todas las estructuras (mu, lam) con mu + lam <= 40: 861 estructuras."""
        casos = 0
        for mu, lam in estructuras(40):
            cab, _ = construir(mu, lam)
            r = floyd(cab)
            self.assertEqual(r["ciclo"], lam > 0, f"mu={mu}, lam={lam}")
            self.assertEqual(r["ciclo"], tiene_ciclo_visitados(cab))
            casos += 1
        self.assertEqual(casos, 861)

    def test_estructuras_grandes_al_azar(self):
        rng = random.Random(21)
        for _ in range(400):
            mu, lam = rng.randrange(0, 2000), rng.randrange(0, 2000)
            cab, _ = construir(mu, lam)
            self.assertEqual(floyd(cab)["ciclo"], lam > 0)

    def test_la_vuelta_del_encuentro_es_exactamente_k_estrella(self):
        for mu, lam in estructuras(40):
            if lam == 0:
                continue
            cab, _ = construir(mu, lam)
            self.assertEqual(floyd(cab)["iteraciones"], k_estrella(mu, lam), f"mu={mu}, lam={lam}")

    def test_k_estrella_es_la_primera_vuelta_con_w_k_igual_a_w_2k(self):
        """Caracterización: primer k >= 1 con w_k = w_2k  <=>  menor múltiplo de lam que es >= mu (y >= 1)."""
        for mu, lam in estructuras(25):
            if lam == 0:
                continue
            primero = next(k for k in range(1, 10 * (mu + lam) + 2)
                           if recorrido(mu, lam, k) == recorrido(mu, lam, 2 * k))
            self.assertEqual(primero, k_estrella(mu, lam))
            self.assertEqual(primero % lam, 0)
            self.assertGreaterEqual(primero, mu)
            self.assertGreaterEqual(primero, 1)
            # y es el menor: ningún múltiplo de lam menor que él cumple las dos condiciones
            self.assertFalse(any(k % lam == 0 and k >= mu and k >= 1 for k in range(1, primero)))

    def test_el_nodo_del_encuentro_esta_en_el_ciclo_a_distancia_menos_mu_mod_lam_de_la_entrada(self):
        for mu, lam in estructuras(40):
            if lam == 0:
                continue
            cab, _ = construir(mu, lam)
            nodo = floyd(cab)["nodo"]
            self.assertEqual(nodo.indice, nodo_del_encuentro(mu, lam))
            self.assertGreaterEqual(nodo.indice, mu)                       # está en el ciclo
            self.assertEqual(nodo.indice - mu, (-mu) % lam)               # distancia a la entrada

    def test_sin_ciclo_nunca_hay_falso_positivo(self):
        for n in range(0, 200):
            cab, _ = construir(n, 0)
            self.assertFalse(floyd(cab)["ciclo"])
            self.assertIsNone(floyd(cab)["nodo"])

    def test_ejemplos_a_mano(self):
        casos = {(0, 0): False, (1, 0): False, (0, 1): True, (0, 2): True, (1, 1): True,
                 (3, 5): True, (5, 0): False}
        for (mu, lam), esperado in casos.items():
            cab, _ = construir(mu, lam)
            self.assertEqual(floyd(cab)["ciclo"], esperado)


class TestTerminacion(unittest.TestCase):

    def test_potencial_con_ciclo_baja_exactamente_1_por_vuelta_y_llega_a_0(self):
        for mu, lam in estructuras(30):
            if lam == 0:
                continue
            valores = []
            cab, _ = construir(mu, lam)
            floyd(cab, gancho=lambda k, t, h: valores.append(potencial_con_ciclo(mu, lam, k)))
            self.assertEqual(valores, list(range(k_estrella(mu, lam), -1, -1)), f"mu={mu}, lam={lam}")
            self.assertTrue(all(v >= 0 for v in valores))

    def test_el_potencial_se_descompone_en_las_dos_fases_cola_y_ciclo(self):
        """
        k* - k = (mu - k)+  +  ((-max(k, mu)) mod lam):  lo que le falta a la tortuga para entrar al ciclo,
        más lo que le falta a la liebre para alcanzarla dentro del ciclo (se acerca 1 nodo por vuelta).
        Vale para todo k >= 0 si mu >= 1, y para k >= 1 si mu = 0 (en k = 0 la tortuga y la liebre
        están en el mismo nodo pero eso no cuenta como encuentro).
        """
        for mu, lam in estructuras(30):
            if lam == 0:
                continue
            for k in range(0 if mu >= 1 else 1, k_estrella(mu, lam) + 1):
                fase_cola = max(mu - k, 0)
                fase_ciclo = (-max(k, mu)) % lam
                self.assertEqual(k_estrella(mu, lam) - k, fase_cola + fase_ciclo, f"mu={mu}, lam={lam}, k={k}")

    def test_potencial_sin_ciclo_baja_2_por_vuelta_y_la_vuelta_solo_corre_si_es_al_menos_2(self):
        for n in range(0, 60):
            valores = []
            cab, _ = construir(n, 0)
            floyd(cab, gancho=lambda k, t, h: valores.append(potencial_sin_ciclo(n, k)))
            self.assertTrue(all(a - b == 2 for a, b in zip(valores, valores[1:])))
            # cada vuelta que se ejecuta empezó con potencial >= 2 (la liebre tenía dos nodos por delante)
            self.assertTrue(all(v >= 2 for v in valores[:-1]))
            self.assertEqual(len(valores) - 1, iteraciones_sin_ciclo(n))

    def test_la_cota_de_vueltas_k_menor_o_igual_n_con_igualdad_solo_en_la_lista_circular(self):
        for mu, lam in estructuras(40):
            if lam == 0:
                continue
            n = mu + lam
            k = k_estrella(mu, lam)
            self.assertLessEqual(k, n)
            self.assertEqual(k == n, mu == 0)               # solo la lista circular tarda n vueltas
            if mu >= 1:
                self.assertLessEqual(k, n - 1)              # con cola, estrictamente menos de n
            else:
                self.assertEqual(k, lam)                    # circular: el encuentro es tras dar la vuelta completa

    def test_termina_siempre(self):
        """Ninguna estructura de hasta 60 nodos hace más de n vueltas (si no, el simulador no terminaría)."""
        for mu, lam in estructuras(60):
            cab, _ = construir(mu, lam)
            r = floyd(cab)
            self.assertLessEqual(r["iteraciones"], mu + lam)


class TestCosto(unittest.TestCase):

    def test_desreferencias_exactas_sin_ciclo(self):
        for n in range(0, 120):
            cab, _ = construir(n, 0)
            r = floyd(cab)
            self.assertEqual(r["iteraciones"], n // 2)
            self.assertEqual(r["derefs"], 3 * (n // 2) + (n % 2))
            self.assertEqual(r["derefs"], derefs_sin_ciclo(n))

    def test_desreferencias_exactas_con_ciclo(self):
        for mu, lam in estructuras(40):
            if lam == 0:
                continue
            cab, _ = construir(mu, lam)
            r = floyd(cab)
            self.assertEqual(r["derefs"], 3 * k_estrella(mu, lam))
            self.assertEqual(r["derefs"], derefs_con_ciclo(mu, lam))

    def test_peor_caso_con_n_nodos_es_la_lista_circular_con_3n(self):
        for n in range(1, 41):
            costos = {}
            for mu in range(0, n + 1):
                lam = n - mu
                cab, _ = construir(mu, lam)
                costos[(mu, lam)] = floyd(cab)["derefs"]
            self.assertEqual(max(costos.values()), 3 * n)
            self.assertEqual(costos[(0, n)], 3 * n)
            # cualquier otra estructura con n nodos cuesta estrictamente menos; con cola, 3(n-1) como máximo
            self.assertTrue(all(v < 3 * n for (mu, lam), v in costos.items() if mu > 0))
            if n >= 2:
                self.assertEqual(max(v for (mu, lam), v in costos.items() if mu > 0), 3 * (n - 1))

    def test_sin_ciclo_cuesta_alrededor_de_1_5_n(self):
        for n in range(2, 100):
            self.assertLessEqual(derefs_sin_ciclo(n), 1.5 * n + 1)
            self.assertGreaterEqual(derefs_sin_ciclo(n), 1.5 * n - 1)

    def test_caminar_hasta_el_final_cuesta_n_desreferencias(self):
        """La cota mínima de la sección 5: llegar al final de n nodos exige n desreferencias; Floyd usa ≈ 1,5 n."""
        for n in range(1, 60):
            cab, _ = construir(n, 0)
            Nodo.derefs = 0
            p = cab
            while p is not None:
                p = p.sig
            self.assertEqual(Nodo.derefs, n)
            self.assertGreaterEqual(derefs_sin_ciclo(n), n)                # Floyd nunca hace menos que la cota
            self.assertLessEqual(derefs_sin_ciclo(n), 1.5 * n)             # y a lo sumo 1,5 n

    def test_memoria_constante_frente_al_oraculo_de_visitados(self):
        cab, _ = construir(10000, 10000)
        tracemalloc.start()
        floyd(cab)
        _, pico_floyd = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        tracemalloc.start()
        tiene_ciclo_visitados(cab)
        _, pico_visitados = tracemalloc.get_traced_memory()
        tracemalloc.stop()
        self.assertLess(pico_floyd, 3000)                 # un puñado de variables locales y el diccionario de resultado
        self.assertGreater(pico_visitados, 100000)       # el conjunto de 20000 nodos visitados
        self.assertGreater(pico_visitados / pico_floyd, 50)


class TestErrores(unittest.TestCase):

    def test_por_valor_con_valores_distintos_es_indistinguible_del_correcto(self):
        for mu, lam in estructuras(25):
            cab, _ = construir(mu, lam)                     # valores = índices: todos distintos
            self.assertEqual(floyd_por_valor(cab), lam > 0, f"mu={mu}, lam={lam}")

    def test_por_valor_conteo_exhaustivo_con_dos_valores(self):
        """Listas sin ciclo de largo n con valores en {0, 1}: cuántas da por error 'hay ciclo'."""
        esperado = {0: 0, 1: 0, 2: 0, 3: 4, 4: 8, 5: 24, 6: 48, 7: 112, 8: 224}
        for n, fallan in esperado.items():
            obtenido = 0
            for vals in itertools.product((0, 1), repeat=n):
                cab, _ = construir(n, 0, list(vals))
                obtenido += floyd_por_valor(cab)
            self.assertEqual(obtenido, fallan, f"n = {n}")

    def test_por_valor_con_ciclo_siempre_responde_hay_ciclo_aunque_haya_repetidos(self):
        """Con ciclo el algoritmo nunca sale con False, así que el error solo produce falsos positivos."""
        rng = random.Random(23)
        for _ in range(1000):
            mu, lam = rng.randrange(0, 30), rng.randrange(1, 30)
            cab, _ = construir(mu, lam, [rng.randrange(2) for _ in range(mu + lam)])
            self.assertTrue(floyd_por_valor(cab))

    def test_por_valor_contraejemplo_minimo(self):
        """
        La primera comparación de Floyd es entre w_1 y w_2. Basta una lista de 3 nodos, sin ciclo,
        con v_1 = v_2:  [0, 1, 1].  En cambio [7, 5, 7] (v_0 = v_2) NO lo rompe, porque w_0 nunca se
        compara con w_2. Y ninguna lista de largo <= 2 lo rompe (la liebre se sale antes de comparar).
        """
        cab, _ = construir(3, 0, [0, 1, 1])
        self.assertTrue(floyd_por_valor(cab))                # falso positivo
        self.assertFalse(floyd(cab)["ciclo"])                # el algoritmo correcto compara nodos
        cab, _ = construir(3, 0, [7, 5, 7])
        self.assertFalse(floyd_por_valor(cab))
        for n in (0, 1, 2):
            for vals in itertools.product((0, 1), repeat=n):
                cab, _ = construir(n, 0, list(vals))
                self.assertFalse(floyd_por_valor(cab))

    def test_por_valor_la_tasa_de_deteccion_cae_con_el_rango_de_valores(self):
        rng = random.Random(22)

        def tasa(k, n=2000):
            malos = 0
            for _ in range(n):
                cab, _ = construir(20, 0, [rng.randrange(k) for _ in range(20)])
                malos += floyd_por_valor(cab)
            return malos / n

        self.assertGreater(tasa(2), 0.99)
        self.assertGreater(tasa(10), 0.5)
        self.assertLess(tasa(10 ** 6), 0.002)

    def test_sin_chequeo_se_rompe_exactamente_con_listas_sin_ciclo_de_largo_impar(self):
        for n in range(0, 52):
            cab, _ = construir(n, 0)
            if n % 2 == 1:
                with self.assertRaises(AttributeError):
                    floyd_sin_chequeo(cab)
            else:
                self.assertFalse(floyd_sin_chequeo(cab))

    def test_sin_chequeo_con_ciclo_nunca_se_rompe_y_es_correcto(self):
        for mu, lam in estructuras(25):
            if lam == 0:
                continue
            cab, _ = construir(mu, lam)
            self.assertTrue(floyd_sin_chequeo(cab))

    def test_una_bateria_de_largo_par_o_con_ciclos_no_ve_el_segundo_error(self):
        for mu, lam in estructuras(30):
            if lam > 0 or mu % 2 == 0:
                cab, _ = construir(mu, lam)
                self.assertEqual(floyd_sin_chequeo(cab), lam > 0)


class TestVelocidades(unittest.TestCase):
    """La demostración solo usa que k = 2k (mod lam) tenga solución con k >= mu: vale para otras velocidades."""

    def test_con_velocidades_1_y_2_coincide_con_floyd(self):
        for mu, lam in estructuras(30):
            cab, _ = construir(mu, lam)
            ciclo, k = floyd_velocidades(cab, 1, 2)
            self.assertEqual(ciclo, floyd(cab)["ciclo"])
            if lam > 0:
                self.assertEqual(k, floyd(cab)["iteraciones"])

    def test_se_encuentran_si_y_solo_si_hay_ciclo_para_cualquier_par_de_velocidades(self):
        for a in range(1, 5):
            for b in range(a + 1, 7):
                for mu, lam in estructuras(14):
                    cab, _ = construir(mu, lam)
                    ciclo, _ = floyd_velocidades(cab, a, b)
                    self.assertEqual(ciclo, lam > 0, f"a={a}, b={b}, mu={mu}, lam={lam}")

    def test_la_vuelta_del_encuentro_es_el_menor_k_con_a_k_mayor_o_igual_a_mu_y_lam_divide_a_b_menos_a_por_k(self):
        for a in range(1, 5):
            for b in range(a + 1, 6):
                for mu, lam in estructuras(12):
                    if lam == 0:
                        continue
                    cab, _ = construir(mu, lam)
                    self.assertEqual(floyd_velocidades(cab, a, b)[1], k_estrella_velocidades(mu, lam, a, b),
                                     f"a={a}, b={b}, mu={mu}, lam={lam}")

    def test_con_velocidades_1_y_3_a_veces_se_encuentran_antes(self):
        """Con lam par, (1,3) puede encontrarse en lam/2 vueltas: la velocidad 2 no es la única que funciona."""
        cab, _ = construir(0, 6)
        self.assertEqual(floyd_velocidades(cab, 1, 2)[1], 6)
        self.assertEqual(floyd_velocidades(cab, 1, 3)[1], 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
