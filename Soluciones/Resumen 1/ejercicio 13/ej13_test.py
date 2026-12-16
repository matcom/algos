"""
Casos de prueba del ejercicio 13.   Correr con:   python3 -m unittest ej13_test -v

Cada clase prueba una afirmación de ejercicio-13.md. Los valores marcados "PDF" vienen
de la conferencia 4 (sección 6: tabla de costo por acceso de splay y de subir a la raíz).
"""

import math
import random
import unittest

from ej13_splay import (
    Nodo, acceso_secuencial, analisis_secuencial, camino, costo_aleatorio_por_acceso,
    costo_por_acceso_como_en_la_conferencia, costo_total, cota_con_periodicidad,
    cota_con_rangos_reales, cota_seccion_5, cuantos_nodos_hay_a_profundidad_al_menos,
    es_camino_izquierdo, espina_izquierda, forma, forma_del_camino, in_orden,
    log2_factorial, potencial, profundidad, rotar, splay, subir_a_la_raiz, tamano_subarbol,
)


def arbol_al_azar(n, rng):
    """Un árbol de búsqueda con claves 1..n insertadas en orden aleatorio (sin balanceo)."""
    claves = list(range(1, n + 1))
    rng.shuffle(claves)
    raiz = None
    nodos = {}
    for k in claves:
        nuevo = Nodo(k)
        nodos[k] = nuevo
        if raiz is None:
            raiz = nuevo
            continue
        x = raiz
        while True:
            if k < x.clave:
                if x.izq is None:
                    x.izq, nuevo.padre = nuevo, x
                    break
                x = x.izq
            else:
                if x.der is None:
                    x.der, nuevo.padre = nuevo, x
                    break
                x = x.der
    return raiz, nodos


def padres_consistentes(raiz):
    pila = [raiz]
    while pila:
        x = pila.pop()
        for h in (x.izq, x.der):
            if h is not None:
                if h.padre is not x:
                    return False
                pila.append(h)
    return raiz.padre is None


class TestSplayBasico(unittest.TestCase):
    """La implementación hace lo que dice la conferencia (antes de analizar nada)."""

    def test_rotar_y_splay_preservan_orden_y_punteros(self):
        rng = random.Random(1)
        for n in [1, 2, 3, 10, 60]:
            raiz, nodos = arbol_al_azar(n, rng)
            for _ in range(80):
                x = nodos[rng.randint(1, n)]
                splay(x)
                raiz = x
                self.assertEqual(in_orden(raiz), list(range(1, n + 1)))
                self.assertTrue(padres_consistentes(raiz))

    def test_splay_deja_al_nodo_en_la_raiz_y_cuesta_su_profundidad(self):
        rng = random.Random(2)
        raiz, nodos = arbol_al_azar(50, rng)
        for _ in range(100):
            x = nodos[rng.randint(1, 50)]
            d = profundidad(x)
            self.assertEqual(splay(x), d)               # cada rotación sube un nivel
            self.assertIsNone(x.padre)

    def test_un_zig_zig_rota_primero_el_padre(self):
        """Camino de 3 nodos a la izquierda; splay de 1: zig-zig. Resultado: 1 con derecha 2 con derecha 3."""
        raiz, nodos = camino(3)
        self.assertEqual(forma(raiz), "3(2(1,.),.)")
        self.assertEqual(splay(nodos[0]), 2)
        self.assertEqual(forma(nodos[0]), "1(.,2(.,3))")
        # subir a la raíz con rotaciones simples da OTRA forma (la diferencia de la conferencia):
        raiz, nodos = camino(3)
        subir_a_la_raiz(nodos[0])
        self.assertEqual(forma(nodos[0]), "1(.,3(2,.))")

    def test_camino_y_su_potencial(self):
        for n in [1, 2, 5, 40, 300]:
            raiz, nodos = camino(n)
            self.assertEqual(forma(raiz), forma_del_camino(n))
            self.assertEqual(profundidad(nodos[0]), n - 1)             # la clave 1 es la hoja
            self.assertAlmostEqual(potencial(raiz), log2_factorial(n), places=6)   # Φ_0 = log2 n!
            self.assertEqual([tamano_subarbol(nodos[k - 1]) for k in (1, n)], [1, n])

    def test_forma_a_mano_n_igual_8(self):
        """Los árboles que salen en cada paso para n = 8 (los de la figura 4 del .md)."""
        esperado = [
            "1(.,8(6(4(2(.,3),5),7),.))",
            "2(1,8(4(3,6(5,7)),.))",
            "3(2(1,.),4(.,8(6(5,7),.)))",
            "4(3(2(1,.),.),8(6(5,7),.))",
            "5(4(3(2(1,.),.),.),6(.,8(7,.)))",
            "6(5(4(3(2(1,.),.),.),.),8(7,.))",
            "7(6(5(4(3(2(1,.),.),.),.),.),8)",
            "8(7(6(5(4(3(2(1,.),.),.),.),.),.),.)",
        ]
        raiz, nodos = camino(8)
        for k in range(1, 9):
            splay(nodos[k - 1])
            self.assertEqual(forma(nodos[k - 1]), esperado[k - 1], f"tras acceder a {k}")


class TestSeccion6(unittest.TestCase):
    """Lo que mide la conferencia 4, sección 6, reproducido y explicado."""

    def test_tabla_del_pdf_por_acceso(self):
        """PDF: n = 100, 200, 400, 800  ->  splay 4,2  4,2  4,3  4,4  /  subir a la raíz 50,5  100,5  200,5  400,5."""
        esperado = {100: (4.2, 50.5), 200: (4.2, 100.5), 400: (4.3, 200.5), 800: (4.4, 400.5)}
        for n, (s, r) in esperado.items():
            self.assertEqual(round(costo_por_acceso_como_en_la_conferencia(splay, n), 1), s, n)
            self.assertEqual(round(costo_por_acceso_como_en_la_conferencia(subir_a_la_raiz, n), 1), r, n)

    def test_el_costo_de_3_rondas_es_exactamente_el_de_1_ronda(self):
        """Las tres rondas de la conferencia cuestan lo mismo, porque el árbol vuelve al camino."""
        for n in [8, 33, 100]:
            c = acceso_secuencial(n, rondas=3)
            self.assertEqual(c[:n], c[n:2 * n])
            self.assertEqual(c[:n], c[2 * n:])

    def test_valores_exactos_de_T_de_n(self):
        T = {2: 2, 3: 4, 4: 8, 8: 22, 16: 54, 64: 256, 100: 416, 1000: 4374}
        for n, t in T.items():
            self.assertEqual(costo_total(n), t, n)

    def test_subir_a_la_raiz_cuesta_n_cuadrado_sobre_2(self):
        """Sobre el camino y en orden: la rotación simple cuesta exactamente n(n-1)/... por ronda: ~n²/2."""
        for n in [10, 50, 100]:
            T = costo_total(n, reorganizar=subir_a_la_raiz)
            self.assertGreaterEqual(T, n * (n - 1) // 2)
            self.assertLessEqual(T, n * n // 2 + n)


class TestInvarianteEstructural(unittest.TestCase):
    """Lema 1 del .md: tras acceder a 1..k el árbol es  k( camino k-1..1 ,  R_k )."""

    def test_invariante_tras_cada_acceso(self):
        for n in range(1, 151):
            raiz, nodos = camino(n)
            for k in range(1, n + 1):
                splay(nodos[k - 1])
                raiz = nodos[k - 1]
                self.assertEqual(raiz.clave, k)
                self.assertTrue(es_camino_izquierdo(raiz.izq, k - 1, 1), (n, k))
                self.assertEqual(in_orden(raiz.der) if raiz.der else [], list(range(k + 1, n + 1)), (n, k))

    def test_periodicidad_el_arbol_vuelve_al_camino(self):
        for n in range(1, 301):
            raiz, nodos = camino(n)
            for k in range(1, n + 1):
                splay(nodos[k - 1])
            self.assertEqual(forma(nodos[n - 1]), forma_del_camino(n), n)

    def test_potencial_final_igual_al_inicial(self):
        for n in [2, 7, 64, 100, 200]:
            a = analisis_secuencial(n)
            self.assertAlmostEqual(a["phif"], a["phi0"], places=6)

    def test_el_costo_es_la_profundidad_de_la_clave_que_viene(self):
        """Acceder a k+1 cuesta la profundidad de k+1 = nodos de la espina izquierda de R_k."""
        for n in [10, 40, 100]:
            raiz, nodos = camino(n)
            splay(nodos[0])
            for k in range(1, n):
                sigma = len(espina_izquierda(nodos[k - 1].der))
                self.assertEqual(profundidad(nodos[k]), sigma, (n, k))
                self.assertEqual(splay(nodos[k]), sigma, (n, k))


class TestRecurrenciaDeCostos(unittest.TestCase):
    """Lema 2 del .md:  c_1 = n-1,  c_2 = ⌊n/2⌋,  c_{j+1} = ⌊c_j/2⌋ + λ_j."""

    def test_los_dos_primeros_costos(self):
        for n in range(2, 301):
            c = acceso_secuencial(n)
            self.assertEqual(c[0], n - 1)
            self.assertEqual(c[1], n // 2)

    def test_recurrencia_para_todo_j(self):
        for n in range(3, 301):
            f = analisis_secuencial(n)["filas"]
            c = [r["costo"] for r in f]
            for j in range(2, n):                      # j = 2..n-1 (1-indexado): c[j] es c_{j+1}
                self.assertEqual(c[j], c[j - 1] // 2 + f[j - 1]["lam"], (n, j))

    def test_lambda_es_cero_en_los_accesos_impares(self):
        for n in range(3, 301):
            f = analisis_secuencial(n)["filas"]
            for r in f:
                if r["k"] % 2 == 1:
                    self.assertEqual(r["lam"], 0, (n, r["k"]))

    def test_despues_de_un_acceso_impar_el_costo_se_divide_a_la_mitad(self):
        """Consecuencia: c_{j+1} = ⌊c_j / 2⌋ para j impar, j >= 3."""
        for n in range(4, 301):
            c = acceso_secuencial(n)
            for j in range(3, n, 2):
                self.assertEqual(c[j], c[j - 1] // 2, (n, j))


class TestHojas(unittest.TestCase):
    """Lema 3 del .md: los accesos impares son a hojas (rango 0), así que el lema los cobra de más."""

    def test_los_accesos_impares_son_a_hojas(self):
        for n in range(1, 301):
            f = analisis_secuencial(n)["filas"] if n > 1 else [{"k": 1, "tamano": 1}]
            for r in f:
                if r["k"] % 2 == 1:
                    self.assertEqual(r["tamano"], 1, (n, r["k"]))

    def test_los_impares_siguen_siendo_hojas_en_R_k(self):
        """Invariante: en cada momento toda clave impar > k es hoja."""
        for n in range(2, 121):
            raiz, nodos = camino(n)
            for k in range(1, n + 1):
                splay(nodos[k - 1])
                for key in range(k + 1, n + 1):
                    if key % 2 == 1:
                        nd = nodos[key - 1]
                        self.assertTrue(nd.izq is None and nd.der is None, (n, k, key))

    def test_hay_al_menos_la_mitad_de_accesos_a_hojas(self):
        for n in range(2, 201):
            f = analisis_secuencial(n)["filas"]
            self.assertGreaterEqual(sum(r["tamano"] == 1 for r in f), (n + 1) // 2)


class TestLemaDeAcceso(unittest.TestCase):
    """Lo que dice el lema y la cuenta de la sección 5, aplicados a esta secuencia."""

    def test_el_lema_se_cumple_en_cada_acceso(self):
        for n in [2, 5, 16, 33, 64, 100, 150]:
            for r in analisis_secuencial(n)["filas"]:
                self.assertLessEqual(r["amortizado"], r["cota"] + 1e-9, (n, r["k"]))

    def test_suma_de_amortizados_es_exactamente_el_costo(self):
        """Φ vuelve a su valor inicial, así que la suma telescópica no deja resto."""
        for n in [8, 40, 100]:
            f = analisis_secuencial(n)["filas"]
            self.assertAlmostEqual(sum(r["amortizado"] for r in f), sum(r["costo"] for r in f), places=6)

    def test_las_cotas_en_orden(self):
        """T  <=  Σ cotas con rangos reales  <=  n(3 log n + 1)  <=  cota de la sección 5."""
        for n in [4, 16, 64, 100, 256]:
            a = analisis_secuencial(n)
            f = a["filas"]
            T = sum(r["costo"] for r in f)
            reales = cota_con_rangos_reales([r["tamano"] for r in f], n)
            self.assertLessEqual(T, reales)
            self.assertLessEqual(reales, cota_con_periodicidad(n))
            self.assertLessEqual(cota_con_periodicidad(n), cota_seccion_5(n))

    def test_cota_de_la_seccion_5_a_mano(self):
        """n = 100: 100·(3·log2 100 + 1) + log2 100!  =  2093,2 + 524,8."""
        self.assertAlmostEqual(cota_con_periodicidad(100), 2093.2, delta=0.1)
        self.assertAlmostEqual(log2_factorial(100), 524.76, delta=0.01)
        self.assertAlmostEqual(cota_seccion_5(100), 2618.0, delta=0.2)

    def test_la_cota_con_rangos_reales_sigue_siendo_n_log_n(self):
        """Los accesos a hojas ya aportan ⌈n/2⌉·(3 log2 n + 1) = Ω(n log n): el exceso no es solo 'r(x) >= 0'."""
        for n in [16, 64, 256, 512]:
            f = analisis_secuencial(n)["filas"]
            reales = cota_con_rangos_reales([r["tamano"] for r in f], n)
            self.assertGreaterEqual(reales, ((n + 1) // 2) * (3 * math.log2(n) + 1))
        # y por acceso la brecha con el costo real crece con n
        brechas = []
        for n in [16, 64, 256, 512]:
            f = analisis_secuencial(n)["filas"]
            brechas.append(cota_con_rangos_reales([r["tamano"] for r in f], n) / sum(r["costo"] for r in f))
        self.assertEqual(brechas, sorted(brechas))


class TestLaCotaNoEsAjustada(unittest.TestCase):
    """El costo real es Θ(n): cota inferior trivial, cota superior medida y citada."""

    def test_cota_inferior_2n_menos_2(self):
        for n in range(2, 300):
            self.assertGreaterEqual(costo_total(n), 2 * n - 2)       # c_1 = n-1 y los otros n-1 cuestan >= 1

    def test_costo_por_acceso_acotado_por_4_5_hasta_n_4096(self):
        for k in range(2, 13):
            n = 2 ** k
            self.assertLess(costo_total(n) / n, 4.5, n)

    def test_costo_por_acceso_crece_y_se_estabiliza(self):
        r = [costo_total(2 ** k) / 2 ** k for k in range(2, 13)]
        self.assertEqual(r, sorted(r))                                # creciente
        self.assertGreater(r[-1] - r[-2], 0)
        self.assertLess(r[-1] - r[-2], 0.01)                          # y se aplana
        self.assertAlmostEqual(r[-1], 4.4053, delta=0.001)

    def test_el_cociente_con_la_cota_del_lema_crece_sin_limite(self):
        """cota/real: la cota crece como log n y el costo real como 1."""
        q = [cota_con_periodicidad(2 ** k) / costo_total(2 ** k) for k in range(4, 12)]
        self.assertEqual(q, sorted(q))
        self.assertGreater(q[-1], 2 * q[0])


class TestAccesosAleatoriosSiLoSonAjustados(unittest.TestCase):
    """Donde el lema es ajustado: en accesos aleatorios cualquier árbol paga ~ log n."""

    def test_mas_de_la_mitad_de_los_nodos_estan_a_profundidad_al_menos_floor_log_n_menos_1(self):
        rng = random.Random(5)
        for n in [2, 3, 7, 8, 100, 1000, 1023, 1024]:
            formas = []
            raiz, _ = camino(n)
            formas.append(raiz)                                        # el camino
            for _ in range(3):
                formas.append(arbol_al_azar(n, rng)[0])                # árboles de búsqueda al azar
            # el árbol casi completo
            claves = list(range(1, n + 1))
            def construir(lo, hi, padre):
                if lo > hi:
                    return None
                m = (lo + hi) // 2
                x = Nodo(m)
                x.padre = padre
                x.izq, x.der = construir(lo, m - 1, x), construir(m + 1, hi, x)
                return x
            formas.append(construir(1, n, None))
            d = int(math.floor(math.log2(n))) - 1
            for r in formas:
                self.assertGreater(2 * cuantos_nodos_hay_a_profundidad_al_menos(r, d), n - 1, (n, d))

    def test_accesos_aleatorios_cuestan_entre_la_cota_inferior_y_la_del_lema(self):
        n = 1024
        c = costo_aleatorio_por_acceso(n, 4 * n, semilla=3, calentamiento=2 * n)
        inferior = 0.5 * (math.floor(math.log2(n)) - 1)
        self.assertGreater(c, inferior)
        self.assertLess(c, 3 * math.log2(n) + 1)

    def test_secuencial_es_mucho_mas_barato_que_aleatorio(self):
        n = 4096
        sec = costo_total(n) / n
        ale = costo_aleatorio_por_acceso(n, 2 * n, semilla=4, calentamiento=2 * n)
        self.assertGreater(ale, 2.5 * sec)


if __name__ == "__main__":
    unittest.main(verbosity=2)
