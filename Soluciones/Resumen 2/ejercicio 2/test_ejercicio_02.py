"""Casos de prueba del ejercicio 2.

Se corren con `python test_ejercicio_02.py` (sin dependencias) o con `pytest`.
Cada docstring dice qué afirmación de ejercicio-02.md respalda.
"""
from __future__ import annotations

import itertools
import random
import sys
from math import floor, log2

import ejercicio_02 as E
from ejercicio_02 import REGLAS, abb_optimo, arboles, costo, en_texto, goloso

F_I = (4, 3, 2)          # contraejemplo mínimo de la regla (i)
F_II = (4, 2, 5)         # contraejemplo mínimo de la regla (ii)
F_AMBAS = (3, 4, 2, 6)   # rompe las dos a la vez


def optimo(f):
    return abb_optimo(f)[0][0][len(f)]


# --------------------------------------------------------------------------- #
# §0 El modelo: la DP contra el oráculo de enumeración
# --------------------------------------------------------------------------- #
def test_dp_contra_enumeracion():
    """§0: c(0, n) de la recurrencia es el mínimo de los Catalan(n) árboles, con el costo por definición."""
    rng = random.Random(12)
    for _ in range(300):
        n = rng.randint(1, 7)
        f = [rng.randint(0, 9) for _ in range(n)]
        assert optimo(f) == min(costo(a, f) for a in arboles(0, n))


def test_catalan():
    """§0: para 3 claves hay 5 árboles; para 7, 429."""
    assert sum(1 for _ in arboles(0, 3)) == 5
    assert sum(1 for _ in arboles(0, 7)) == 429


def test_el_costo_de_un_goloso_por_la_recurrencia_es_el_de_la_definicion():
    """§0: g(i,j) = w + g(i,k-1) + g(k,j) coincide con sum f_k (p_k + 1) del árbol que se construye."""
    rng = random.Random(1)
    for _ in range(500):
        n = rng.randint(1, 9)
        f = [rng.randint(0, 20) for _ in range(n)]
        for regla in REGLAS.values():
            arbol, g, _ = goloso(f, regla)
            assert g == costo(arbol, f)
            assert E.es_de_busqueda(arbol) and sorted(E.claves_en_orden(arbol)) == list(range(1, n + 1))
            assert g >= optimo(f)                              # un goloso es UN árbol: nunca gana al óptimo


# --------------------------------------------------------------------------- #
# §1 La regla (i)
# --------------------------------------------------------------------------- #
def test_i_tablas_a_mano():
    """§1: las tablas c y K de (4, 3, 2), llenadas a mano en el texto."""
    c, K = abb_optimo(F_I)
    assert [c[0][1], c[0][2], c[0][3], c[1][2], c[1][3], c[2][3]] == [4, 10, 15, 3, 7, 2]
    assert [K[0][1], K[0][2], K[0][3], K[1][2], K[1][3], K[2][3]] == [1, 1, 2, 2, 2, 3]


def test_i_contraejemplo():
    """§1: f = (4, 3, 2), distintas entre sí. La regla (i) da la cadena (1 . (2 . 3)) con costo 16; el óptimo es 15."""
    assert len(set(F_I)) == 3
    arbol, g, sin_empates = goloso(F_I, REGLAS["i"])
    assert sin_empates and en_texto(arbol) == "(1 . (2 . 3))" and g == 16 == costo(arbol, F_I)
    assert optimo(F_I) == 15


def test_i_los_cinco_arboles():
    """§1: los 5 árboles de 3 claves cuestan 15, 16, 17, 19, 20, y el único óptimo es (2 1 3)."""
    costos = sorted((costo(a, F_I), en_texto(a)) for a in arboles(0, 3))
    assert costos == [(15, "(2 1 3)"), (16, "(1 . (2 . 3))"), (17, "(1 . (3 2 .))"),
                      (19, "(3 (1 . 2) .)"), (20, "(3 (2 1 .) .)")]


def test_i_ningun_optimo_tiene_la_clave_mas_buscada_en_la_raiz():
    """§1 y §3: la clave más buscada es 1; el mejor árbol CON raíz 1 cuesta 16 > 15, y la única raíz óptima es 2."""
    assert E.costo_con_raiz(F_I, 1) == 16
    assert E.raices_optimas(F_I, 0, 3) == [2]


def test_i_minimalidad():
    """§1: con 1 o 2 claves la regla (i) siempre es óptima; con 3 el contraejemplo de menor suma es (2,3,4) / (4,3,2)."""
    for n in (1, 2):
        assert E.contraejemplos("i", n, 12) == []
    h = E.contraejemplos("i", 3, 12)
    assert [x[1] for x in h[:2]] == [(2, 3, 4), (4, 3, 2)] and h[0][0] == 9
    h0 = E.contraejemplos("i", 3, 12, positivas=False)                 # con un 0 permitido, igual
    assert h0[0] == h[0]


def test_i_n2_elige_la_mas_pesada_y_es_optima():
    """§1: la demostración de n = 2: ambas reglas ponen de raíz la clave más pesada."""
    for a in range(0, 15):
        for b in range(0, 15):
            if a != b:
                pre = E.prefijos((a, b))
                esperado = 1 if a > b else 2
                assert E.candidatas_regla_i((a, b), pre, 0, 2) == [esperado]
                assert E.candidatas_regla_ii((a, b), pre, 0, 2) == [esperado]


def test_i_familia_decreciente():
    """§1: f = (n, ..., 1): la regla (i) arma una cadena de costo n(n+1)(n+2)/6; el óptimo cuesta a lo sumo W(⌊log2 n⌋+1);
    el cociente crece sin cota."""
    for n in range(1, 41):
        f = E.frecuencias_decrecientes(n)
        arbol, g, sin_empates = goloso(f, REGLAS["i"])
        assert sin_empates and g == E.costo_cadena_decreciente(n)
        assert E.claves_en_orden(arbol) == list(range(1, n + 1))
        assert E.profundidad(arbol, n) == n - 1                         # una cadena: la clave n a profundidad n-1
        assert optimo(f) <= E.cota_superior_optimo(n)
        if n >= 4:
            assert g > optimo(f)
    for n in (16, 32, 64, 128):
        f = E.frecuencias_decrecientes(n)
        assert E.costo_cadena_decreciente(n) / optimo(f) >= (n + 2) / (3 * (floor(log2(n)) + 1))
    cocientes = [E.costo_cadena_decreciente(n) / optimo(E.frecuencias_decrecientes(n)) for n in (8, 16, 32, 64, 128)]
    assert cocientes == sorted(cocientes) and cocientes[-1] > 7


def test_i_arbol_equilibrado_tiene_profundidad_log2():
    """§1: el árbol que toma la clave del medio en cada intervalo tiene profundidad <= floor(log2 n); con eso el óptimo
    de la familia decreciente cuesta a lo sumo W(floor(log2 n) + 1)."""
    def equilibrado(i, j):
        if i == j:
            return None
        k = i + (j - i + 1) // 2
        return (k, equilibrado(i, k - 1), equilibrado(k, j))

    for n in range(1, 130):
        a = equilibrado(0, n)
        assert E.claves_en_orden(a) == list(range(1, n + 1))
        assert max(E.profundidad(a, k) for k in range(1, n + 1)) <= floor(log2(n))
        f = E.frecuencias_decrecientes(n)
        assert costo(a, f) <= E.cota_superior_optimo(n)


def test_ii_en_la_familia_decreciente_queda_cerca_del_optimo():
    """§1.4: sobre f = (n, ..., 1), n = 1..128 sin empates, la regla (ii) queda a menos del 1 % del óptimo
    (máximo 1,0095, en n = 14), mientras la regla (i) llega a 7,4 veces el óptimo."""
    peor, donde, con_empates = 1.0, None, 0
    for n in range(1, 129):
        f = E.frecuencias_decrecientes(n)
        _, g, sin_empates = goloso(f, REGLAS["ii"])
        if not sin_empates:
            con_empates += 1
            continue
        if g / optimo(f) > peor:
            peor, donde = g / optimo(f), n
    assert donde == 14 and 1.0095 < peor < 1.0096 and con_empates == 39


# --------------------------------------------------------------------------- #
# §2 La regla (ii)
# --------------------------------------------------------------------------- #
def test_ii_contraejemplo():
    """§2: f = (4, 2, 5). Los máximos de los dos pesos son 7, 5, 6: elige la clave 2 (la MENOS buscada).
    Árbol (2 1 3), costo 20; el óptimo, (3 (1 . 2) .), cuesta 19."""
    pre = E.prefijos(F_II)
    assert [E.valor_regla_ii(pre, 0, 3, k) for k in (1, 2, 3)] == [7, 5, 6]
    assert len(set(F_II)) == 3
    arbol, g, sin_empates = goloso(F_II, REGLAS["ii"])
    assert sin_empates and en_texto(arbol) == "(2 1 3)" and g == 20 == costo(arbol, F_II)
    assert optimo(F_II) == 19 and E.raices_optimas(F_II, 0, 3) == [3]


def test_ii_tablas_a_mano():
    """§2: las tablas de (4, 2, 5)."""
    c, K = abb_optimo(F_II)
    assert [c[0][1], c[0][2], c[0][3], c[1][2], c[1][3], c[2][3]] == [4, 8, 19, 2, 9, 5]
    assert [K[0][3], K[1][3], K[0][2]] == [3, 3, 1]


def test_ii_los_cinco_arboles():
    """§2: los 5 árboles cuestan 19, 20, 20, 21, 23: el goloso empata con el segundo mejor."""
    assert sorted(costo(a, F_II) for a in arboles(0, 3)) == [19, 20, 20, 21, 23]


def test_ii_minimalidad():
    """§2: con 1 o 2 claves la regla (ii) es óptima; con 3 el de menor suma es (4,2,5) / (5,2,4)."""
    for n in (1, 2):
        assert E.contraejemplos("ii", n, 12) == []
    h = E.contraejemplos("ii", 3, 12)
    assert [x[1] for x in h[:2]] == [(4, 2, 5), (5, 2, 4)] and h[0][0] == 11


def test_las_reglas_se_equivocan_en_instancias_distintas():
    """§2: (4,3,2) la rompe solo la (i); (4,2,5) la rompe solo la (ii)."""
    assert E.es_optimo(F_I, REGLAS["ii"]) and not E.es_optimo(F_I, REGLAS["i"])
    assert E.es_optimo(F_II, REGLAS["i"]) and not E.es_optimo(F_II, REGLAS["ii"])


def test_ambas_fallan_a_la_vez():
    """§2: f = (3, 4, 2, 6): costos 29 (regla i), 31 (regla ii), 28 el óptimo; sin empates, frecuencias distintas."""
    assert len(set(F_AMBAS)) == 4
    (a1, g1, s1), (a2, g2, s2) = goloso(F_AMBAS, REGLAS["i"]), goloso(F_AMBAS, REGLAS["ii"])
    assert (g1, g2, optimo(F_AMBAS)) == (29, 31, 28) and s1 and s2
    assert en_texto(a1) == "(4 (2 1 3) .)" and en_texto(a2) == "(3 (2 1 .) 4)"


def test_empates_se_detectan():
    """§0: si la regla tiene empate, `sin_empates` es falso y el ejemplo no vale (hay que elegir cómo desempatar)."""
    assert goloso((5, 1, 6), REGLAS["ii"])[2] is False          # raíces 2 y 3 dan el mismo máximo, 6
    assert goloso((3, 3, 1), REGLAS["i"])[2] is False
    assert goloso(F_II, REGLAS["ii"])[2] and goloso(F_I, REGLAS["i"])[2]


def test_simetria_de_espejo():
    """§2: invertir el orden de las claves no cambia ni el óptimo ni el costo de las reglas (sin empates)."""
    rng = random.Random(5)
    for _ in range(300):
        n = rng.randint(1, 9)
        f = rng.sample(range(1, 40), n)
        assert optimo(f) == optimo(f[::-1])
        assert goloso(f, REGLAS["i"])[1] == goloso(f[::-1], REGLAS["i"])[1]
        a, b = goloso(f, REGLAS["ii"]), goloso(f[::-1], REGLAS["ii"])
        if a[2] and b[2]:
            assert a[1] == b[1]


def test_tasas_exhaustivas():
    """§2: sobre las n! permutaciones de 1..n, cuántas rompe cada regla (la (ii) cuenta solo las sin empates)."""
    esperado = {3: (0, 0, 4), 4: (10, 0, 8), 5: (62, 22, 16), 6: (444, 116, 192), 7: (3562, 958, 2112)}
    for n, (fallos_i, fallos_ii, empates) in esperado.items():
        fi = fii = emp = 0
        for f in itertools.permutations(range(1, n + 1)):
            o = optimo(f)
            fi += goloso(f, REGLAS["i"])[1] > o
            _, g, sin = goloso(f, REGLAS["ii"])
            if sin:
                fii += g > o
            else:
                emp += 1
        assert (fi, fii, emp) == (fallos_i, fallos_ii, empates), n


# --------------------------------------------------------------------------- #
# §3 (b) El argumento de intercambio para la regla (i)
# --------------------------------------------------------------------------- #
def test_rotacion_formula():
    """§3: subir un hijo sobre su padre cambia el costo en (f_padre + w(C)) - (f_hijo + w(A)), en las dos direcciones,
    y el resultado sigue siendo un árbol de búsqueda."""
    rng = random.Random(7)
    vistos = 0
    for n in range(2, 9):                                       # los 2 054 árboles de 2 a 8 claves
        for t in arboles(0, n):
            f = [rng.randint(0, 9) for _ in range(n)]
            k, izq, der = t
            if izq is not None:
                r = E.rotar_derecha(t)
                assert E.es_de_busqueda(r) and costo(r, f) - costo(t, f) == E.delta_rotar_derecha(t, f)
                vistos += 1
            if der is not None:
                r = E.rotar_izquierda(t)
                assert E.es_de_busqueda(r) and costo(r, f) - costo(t, f) == E.delta_rotar_izquierda(t, f)
                vistos += 1
    assert vistos == 2858                                       # una por cada hijo de la raíz de esos 2 054 árboles


def test_rotacion_en_el_contraejemplo_sube_el_costo_en_uno():
    """§3: en (4,3,2), subir la clave 1 sobre la raíz 2 es una rotación: 15 -> 16, aunque f_1 = 4 > f_2 = 3."""
    optimo_ = (2, (1, None, None), (3, None, None))
    r = E.rotar_derecha(optimo_)
    assert en_texto(r) == "(1 . (2 . 3))" and costo(optimo_, F_I) == 15 and costo(r, F_I) == 16
    assert E.delta_rotar_derecha(optimo_, F_I) == (3 + 2) - (4 + 0) == 1


def test_intercambio_de_etiquetas_baja_el_costo_pero_no_es_un_arbol_de_busqueda():
    """§3: cambiar entre sí las claves de la raíz r y de la más buscada m (a profundidad p) cambia el costo en
    -(f_m - f_r)·p <= 0, pero el resultado NUNCA es un árbol de búsqueda."""
    rng = random.Random(8)
    casos = 0
    for n in range(2, 7):
        for t in arboles(0, n):
            f = rng.sample(range(1, 30), n)                     # distintas: la más buscada es única
            m = f.index(max(f)) + 1
            r = t[0]
            if m == r:
                continue
            p = E.profundidad(t, m)
            s = E.intercambiar_etiquetas(t, r, m)
            assert costo(s, f) - costo(t, f) == -(f[m - 1] - f[r - 1]) * p
            assert costo(s, f) < costo(t, f)
            assert not E.es_de_busqueda(s)
            casos += 1
    assert casos > 100


def test_etiquetas_en_el_ejemplo():
    """§3: sobre el óptimo (2 1 3) de (4,3,2), cambiar 2 y 1 da (1 2 3): en orden sale 2, 1, 3."""
    optimo_ = (2, (1, None, None), (3, None, None))
    s = E.intercambiar_etiquetas(optimo_, 2, 1)
    assert en_texto(s) == "(1 2 3)" and E.claves_en_orden(s) == [2, 1, 3]
    assert costo(s, F_I) == 4 * 1 + 3 * 2 + 2 * 2 == 14      # un costo que ningún árbol de búsqueda alcanza
    assert 14 < optimo(F_I) and not E.es_de_busqueda(s)


def test_la_afirmacion_del_intercambio_es_falsa_en_muchas_instancias():
    """§3: "existe un óptimo con la clave más buscada en la raíz" es falsa en 10, 62, 392, 2772 de las n! permutaciones
    (n = 4..7); hasta n = 5 coincide con los fallos de la regla, desde n = 6 hay fallos más abajo."""
    esperado = {3: (0, 0), 4: (10, 10), 5: (62, 62), 6: (392, 444), 7: (2772, 3562)}
    for n, (primera_mala, regla_falla) in esperado.items():
        a = b = 0
        for f in itertools.permutations(range(1, n + 1)):
            m = f.index(max(f)) + 1
            a += m not in E.raices_optimas(f, 0, n)
            b += not E.es_optimo(f, REGLAS["i"])
        assert (a, b) == (primera_mala, regla_falla), n


def test_la_subestructura_optima_si_vale():
    """§3: lo que SÍ se puede demostrar: si la raíz es k, los dos subárboles de un óptimo son óptimos, así que
    c(0, n) = min_k costo_con_raiz(k). Es la recurrencia, y el goloso la reemplaza por una sola k."""
    rng = random.Random(9)
    for _ in range(200):
        n = rng.randint(1, 8)
        f = [rng.randint(0, 9) for _ in range(n)]
        assert optimo(f) == min(E.costo_con_raiz(f, k) for k in range(1, n + 1))
        mejor_por_raiz = {k: min(costo(a, f) for a in arboles(0, n) if a[0] == k) for k in range(1, n + 1)}
        assert all(mejor_por_raiz[k] == E.costo_con_raiz(f, k) for k in range(1, n + 1))


# --------------------------------------------------------------------------- #
# Ejecución sin pytest
# --------------------------------------------------------------------------- #
if __name__ == "__main__":
    pruebas = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]
    fallos = 0
    for nombre, f in pruebas:
        try:
            f()
            print(f"ok    {nombre}")
        except AssertionError as e:
            fallos += 1
            print(f"FALLA {nombre}: {e!r}")
    print(f"\n{len(pruebas) - fallos} de {len(pruebas)} pruebas pasan")
    sys.exit(1 if fallos else 0)
