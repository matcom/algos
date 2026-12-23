"""Casos de prueba del ejercicio 7.

Se corren con `python test_ejercicio_07.py` (sin dependencias) o con `pytest`.  Cada prueba dice qué
afirmación de ejercicio-07.md respalda.
"""
from __future__ import annotations

import itertools
import random
import sys
from fractions import Fraction

import ejercicio_07 as E
from ejercicio_07 import (adyacencias, dp, dp_con_error, extremos, forma, fuerza_bruta, goloso, peso)


def todos_los_arboles(hasta):
    return [(n, adj) for n in range(1, hasta + 1) for adj in E.arboles_no_isomorfos(n)]


# --------------------------------------------------------------------------- #
# §0. El goloso y su lugar en el capítulo 10
# --------------------------------------------------------------------------- #
def test_arboles_no_isomorfos_conteo():
    """§0: el generador de árboles da 1, 1, 1, 2, 3, 6, 11, 23 clases (sucesión conocida)."""
    assert [len(E.arboles_no_isomorfos(n)) for n in range(1, 9)] == [1, 1, 1, 2, 3, 6, 11, 23]


def test_goloso_equivale_al_del_capitulo_10():
    """§0: 'toma y borra' y el goloso con oráculo del capítulo 10 devuelven el mismo conjunto
    cuando comparten el orden de desempate (2000 árboles al azar)."""
    rng = random.Random(1)
    for _ in range(2000):
        n = rng.randint(1, 12)
        p = forma("azar", n, rng)
        w = [rng.randint(1, 4) for _ in range(n)]
        adj = adyacencias(p)
        indep = lambda S: E.es_independiente(adj, S)
        assert sorted(E.goloso_oraculo(range(n), w, indep)) == sorted(goloso(adj, w))


def test_goloso_devuelve_independiente_y_maximal():
    """§0: el resultado es independiente y maximal (todo vértice fuera tiene un vecino dentro)."""
    rng = random.Random(2)
    for _ in range(1000):
        n = rng.randint(1, 14)
        p = forma(rng.choice(E.FORMAS), n, rng)
        adj = adyacencias(p)
        S = set(goloso(adj, [rng.randint(1, 5) for _ in range(n)]))
        assert E.es_independiente(adj, S)
        assert all(v in S or any(u in S for u in adj[v]) for v in range(n))


def test_sistema_de_independencia_I1_I2_en_todo_arbol():
    """§0: los independientes de cualquier árbol (n <= 8) cumplen (I1) y (I2): el goloso es legal."""
    for n, adj in todos_los_arboles(8):
        assert E.cumple_I1_I2(E.independientes(adj))


def test_dp_del_capitulo_11_es_exacta():
    """§0: la recurrencia del capítulo 11 §3, que se usa como oráculo en todo el documento, coincide con
    la fuerza bruta en TODO árbol de hasta 7 vértices con TODO peso en {1,2,3} (enraizado en cada vértice
    si n <= 6, y en dos raíces si n = 7) y en las 800 instancias del libro.  Un camino de 3 vértices o una estrella
    no bastarían: ahí la variante con error también acierta."""
    for n, adj in todos_los_arboles(7):
        for raiz in (range(n) if n <= 6 else (0, n - 1)):
            p, etiqueta = E.padre_desde_adyacencias(adj, raiz)
            for w in itertools.product((1, 2, 3), repeat=n):
                assert dp(p, list(w)) == fuerza_bruta(p, list(w))
    for lista in E.instancias_del_libro().values():
        assert all(dp(p, ws) == fuerza_bruta(p, ws) for p, ws in lista)



# --------------------------------------------------------------------------- #
# (a) El camino de tres vértices
# --------------------------------------------------------------------------- #
def test_a_independientes_del_camino():
    """§1.1: el camino 0-1-2 tiene exactamente 5 independientes."""
    I = E.independientes(adyacencias(E.camino3()))
    assert sorted(map(sorted, I), key=lambda s: (len(s), s)) == [[], [0], [1], [2], [0, 2]]


def test_a_unico_par_que_rompe_I3():
    """§1.2: el único par donde falla (I3) es A = {1}, B = {0, 2}."""
    I = E.independientes(adyacencias(E.camino3()))
    assert E.pares_que_rompen_I3(I) == [(frozenset({1}), frozenset({0, 2}))]
    assert not E.es_matroide(I)


def test_a_pesos_del_teorema_2():
    """§1.3: con a = 1, b = 2, c = 0 los pesos son (2, 3, 2); el goloso da 3 y B pesa 4 = a(a+2) + c + 1."""
    A, B = frozenset({1}), frozenset({0, 2})
    w = E.pesos_teorema2(3, A, B)
    assert w == [2, 3, 2]
    adj = adyacencias(E.camino3())
    assert goloso(adj, w) == [1] and peso(goloso(adj, w), w) == 3 == len(A) * (len(A) + 2)
    assert peso(B, w) == 4 and peso(B, w) - 3 == len(A & B) + 1


def test_a_recurrencia_da_4_con_cualquier_raiz():
    """§1.4: tom/no a mano en las dos raíces; las dos dan 4 y reconstruyen un conjunto óptimo."""
    t, n_ = E.conjunto_independiente([-1, 0, 1], [2, 3, 2])
    assert (t, n_) == ([4, 3, 2], [3, 2, 0])
    assert E.reconstruir([-1, 0, 1], t, n_) == {0, 2}
    t, n_ = E.conjunto_independiente([-1, 0, 0], [3, 2, 2])
    assert (t, n_) == ([3, 2, 2], [4, 0, 0])
    assert E.reconstruir([-1, 0, 0], t, n_) == {1, 2}
    assert dp([-1, 0, 1], [2, 3, 2]) == dp([-1, 0, 0], [3, 2, 2]) == fuerza_bruta([-1, 0, 1], [2, 3, 2]) == 4


def test_a_falla_con_todo_desempate():
    """§1.3: con los pesos del Teorema 2 el goloso da 3 con CUALQUIER desempate; con pesos iguales no."""
    adj = adyacencias(E.camino3())
    assert extremos(adj, [2, 3, 2]) == (3, 3)
    assert extremos(adj, [1, 1, 1]) == (1, 2)           # pesos iguales: depende del desempate


def test_a_region_de_fallo_en_el_camino_de_tres():
    """§1.6: con hojas x, z y centro y (todos enteros 1..12), con m = max(x, z):
       falla con todo desempate  <=>  m < y < x + z;   falla con algún desempate <=> m <= y < x + z;
       y cuando falla con todo desempate, la fracción es y/(x+z) > 1/2."""
    adj = adyacencias([-1, 0, 1])
    for x, y, z in itertools.product(range(1, 13), repeat=3):
        w = [x, y, z]
        opt = max(y, x + z)
        assert fuerza_bruta([-1, 0, 1], w) == opt
        lo, hi = extremos(adj, w)
        m = max(x, z)
        assert (hi < opt) == (m < y < x + z)
        assert (lo < opt) == (m <= y < x + z)
        if hi < opt:
            assert Fraction(hi, opt) == Fraction(y, x + z) > Fraction(1, 2)


# --------------------------------------------------------------------------- #
# (b) Familias de árboles
# --------------------------------------------------------------------------- #
def test_b_estrellas_fraccion_exacta():
    """§2.1: en la estrella con centro c > l y m >= 2 hojas, el goloso da c con cualquier desempate
    y el óptimo es max(c, m·l); para (3,2), (2,1) y (101,100) hasta m = 1000."""
    for centro, hoja in ((3, 2), (2, 1), (101, 100)):
        for m in (2, 3, 4, 5, 8, 16, 100, 1000):
            p, w = E.estrella(m, centro, hoja)
            adj = adyacencias(p)
            assert peso(goloso(adj, w), w) == centro
            opt = dp(p, w)
            assert opt == max(centro, m * hoja)
        for m in (2, 3, 4, 5, 8):                         # el desempate no importa (el centro es el único máximo)
            p, w = E.estrella(m, centro, hoja)
            assert extremos(adyacencias(p), w) == (centro, centro)


def test_b_fraccion_tan_chica_como_se_quiera():
    """§2.1: para todo ε = 1/N existe m con goloso/óptimo < ε; con los pesos (3,2), m = N."""
    for N in (2, 10, 100, 1000):
        m = 3 * N // 2 + 1                                    # el m del documento: m > 3/(2ε)
        p, w = E.estrella(m, 3, 2)
        r = Fraction(peso(goloso(adyacencias(p), w), w), dp(p, w))
        assert r == Fraction(3, 2 * m) < Fraction(1, N)


def test_b_teorema_2_en_estrellas():
    """§2.1: en la estrella K_{1,m}, A = {centro}, B = hojas rompe (I3); los pesos del Teorema 2
    son (3 en el centro, 2 en las hojas): goloso 3, óptimo 2m."""
    for m in range(2, 9):
        adj = adyacencias(E.estrella(m, 1, 1)[0])
        I = E.independientes(adj)
        A, B = frozenset({0}), frozenset(range(1, m + 1))
        assert (A, B) in E.pares_que_rompen_I3(I)
        w = E.pesos_teorema2(m + 1, A, B)
        assert w == [3] + [2] * m
        assert extremos(adj, w) == (3, 3)
        assert dp(E.estrella(m, 1, 1)[0], w) == 2 * m


def test_b_cota_un_sobre_delta_exhaustiva():
    """§2.2: en TODO árbol de hasta 7 vértices y TODO peso en {1,2,3}, para todo desempate:
    Δ · goloso >= óptimo."""
    for n, adj in todos_los_arboles(7):
        if n == 1:
            continue
        p, etiqueta = E.padre_desde_adyacencias(adj)
        adj2 = adyacencias(p)
        D = E.grado_maximo(adj2)
        for w in itertools.product((1, 2, 3), repeat=n):
            lo, _ = extremos(adj2, list(w))
            assert D * lo >= dp(p, list(w))


def test_b_cota_un_sobre_delta_al_azar():
    """§2.2: lo mismo en 3000 árboles al azar de hasta 13 vértices, con pesos de varias escalas."""
    rng = random.Random(3)
    for _ in range(3000):
        n = rng.randint(2, 13)
        p = forma(rng.choice(E.FORMAS), n, rng)
        w = [rng.randint(1, rng.choice([1, 3, 9, 50])) for _ in range(n)]
        adj = adyacencias(p)
        lo, _ = extremos(adj, w)
        assert E.grado_maximo(adj) * lo >= dp(p, w)


def test_b_cota_un_sobre_delta_es_ajustada():
    """§2.2: la estrella con pesos iguales y el desempate adverso da exactamente 1/Δ;
    con centro 1+ε la fracción se acerca a 1/Δ por encima."""
    for m in range(2, 13):
        p, w = E.estrella(m, 1, 1)
        adj = adyacencias(p)
        lo, hi = extremos(adj, w)
        assert Fraction(lo, dp(p, w)) == Fraction(1, m)
        assert Fraction(hi, dp(p, w)) == 1
        p, w = E.estrella(m, 1001, 1000)
        r = Fraction(peso(goloso(adj, w), w), dp(p, w))
        assert Fraction(1, m) < r < Fraction(101, 100) / m


# --------------------------------------------------------------------------- #
# (c) Estrellas, la variante del capítulo 11 y el goloso
# --------------------------------------------------------------------------- #
def test_c_replica_del_libro():
    """§3.2: la réplica de las baterías es fiel: 28 contra 35 en el árbol de §2 (semilla 24),
    28 de 100 de la variante en árboles al azar con pesos, 0 en estrellas y caminos sin pesos,
    y la DP correcta en 0 de 800."""
    rng = random.Random(24)
    padre = E.arbol_al_azar(10, rng)
    w = [rng.randint(1, 9) for _ in range(10)]
    assert E.un_valor(padre, w) == 28 and fuerza_bruta(padre, w) == 35 == dp(padre, w)
    assert dp_con_error([-1, 0, 1, 2], [5, 1, 1, 5]) == 6 and dp([-1, 0, 1, 2], [5, 1, 1, 5]) == 10
    inst = E.instancias_del_libro()
    assert sum(len(v) for v in inst.values()) == 800
    for lista in inst.values():
        assert all(dp(p, ws) == fuerza_bruta(p, ws) for p, ws in lista)
    fallos = {k: sum(dp_con_error(p, ws) != fuerza_bruta(p, ws) for p, ws in lista) for k, lista in inst.items()}
    assert fallos[("azar", "al azar")] == 28
    assert fallos[("estrella", "unos")] == fallos[("estrella", "al azar")] == fallos[("camino", "unos")] == 0


def test_c_variante_exacta_en_toda_estrella():
    """§3.3: la variante del §5 es exacta en toda estrella enraizada en el centro (n <= 7, pesos 1..4)."""
    for n in range(1, 8):
        p = [-1] + [0] * (n - 1)
        for w in itertools.product(range(1, 5), repeat=n):
            assert dp_con_error(p, list(w)) == dp(p, list(w))


def test_c_arbol_mas_chico_donde_falla_la_variante():
    """§3.2: la variante del §5 no falla en ningún árbol de hasta 3 vértices ni en ninguna estrella de hasta
    6 vértices, con ninguna raíz (pesos 1..4); el árbol más chico donde falla es el camino de 4 vértices
    (con cualquier raíz), por ejemplo con pesos 5, 1, 1, 5."""
    for n, adj in todos_los_arboles(6):
        es_estrella = max(len(a) for a in adj) == n - 1
        for raiz in range(n):
            p, _ = E.padre_desde_adyacencias(adj, raiz)
            fallo = any(dp_con_error(p, list(w)) != fuerza_bruta(p, list(w)) for w in itertools.product(range(1, 5), repeat=n))
            if n <= 3 or es_estrella:
                assert not fallo
            if n == 4 and not es_estrella:
                assert fallo
    assert dp_con_error([-1, 0, 1, 2], [5, 1, 1, 5]) == 6 < dp([-1, 0, 1, 2], [5, 1, 1, 5]) == 10


def test_c_toda_estrella_atrapa_al_goloso():
    """§3.4: para cada estrella con m >= 2 hojas hay pesos (3, 2, ..., 2) con los que el goloso falla
    con todo desempate; y se prueban todos los pesos 1..4 en m <= 5 para ver cuántos la atrapan."""
    for m in range(2, 9):
        p, w = E.estrella(m, 3, 2)
        lo, hi = extremos(adyacencias(p), w)
        assert hi < dp(p, w)
    for m in range(2, 6):
        p = [-1] + [0] * m
        adj = adyacencias(p)
        malos = sum(extremos(adj, list(w))[1] < dp(p, list(w)) for w in itertools.product(range(1, 5), repeat=m + 1))
        assert malos > 0


def test_c_todo_arbol_de_3_o_mas_vertices_atrapa():
    """§3.4: en los 46 árboles de 3 a 8 vértices, con 3n en v, 2n en dos vecinos y 1 en el resto,
    el goloso falla con todo desempate."""
    cuenta = 0
    for n, adj in todos_los_arboles(8):
        if n < 3:
            continue
        v = next(v for v in range(n) if len(adj[v]) >= 2)
        u, x = adj[v][:2]
        w = E.pesos_arbol_cualquiera(adj, v, u, x)
        p, etiqueta = E.padre_desde_adyacencias(adj)
        w2 = [0] * n
        for i in range(n):
            w2[etiqueta[i]] = w[i]
        adj2 = adyacencias(p)
        lo, hi = extremos(adj2, w2)
        assert hi < dp(p, w2)
        cuenta += 1
    assert cuenta == 1 + 2 + 3 + 6 + 11 + 23 == 46


def test_c_k1_y_k2_son_los_unicos_exactos():
    """§3.4: en K1 y K2 el goloso acierta con todo peso y desempate; ningún árbol con n >= 3 es matroide
    y todos tienen un par (A, B) = ({v}, {u, x}) que rompe (I3)."""
    for w in itertools.product(range(1, 7), repeat=2):
        p = [-1, 0]
        assert extremos(adyacencias(p), list(w))[0] == fuerza_bruta(p, list(w))
    for n, adj in todos_los_arboles(8):
        I = E.independientes(adj)
        assert E.es_matroide(I) == (n <= 2)
        if n >= 3:
            v = next(v for v in range(n) if len(adj[v]) >= 2)
            u, x = adj[v][:2]
            assert (frozenset({v}), frozenset({u, x})) in E.pares_que_rompen_I3(I)


def test_c_baterias_del_goloso():
    """§3.2: la tabla de fallos de 100 del documento (regresión de las baterías con semilla fija)."""
    filas = E.tabla_baterias(E.instancias_del_libro())
    esperado = {
        ("azar", "unos"): (9, 26, 0, 63, 0),       ("azar", "al azar"): (28, 25, 24, 30, 20),
        ("camino", "unos"): (0, 0, 0, 72, 0),      ("camino", "al azar"): (19, 16, 17, 22, 12),
        ("estrella", "unos"): (0, 86, 0, 86, 0),   ("estrella", "al azar"): (0, 27, 13, 27, 13),
        ("altura 2", "unos"): (15, 23, 0, 61, 0),  ("altura 2", "al azar"): (30, 27, 17, 28, 16),
    }
    for k, (e, a, b, c, d) in esperado.items():
        f = filas[k]
        assert (f["dp_con_error"], f["indice_menor"], f["indice_mayor"], f["algun_desempate"], f["todo_desempate"]) == (e, a, b, c, d), k


def test_c_baterias_con_pesos_distintos():
    """§3.2: sin empates no hay desempate (peor = mejor); el goloso falla en 11, 16, 10 y 14 de 100;
    la variante del capítulo 11 en 38, 20, 0 y 27."""
    inst = E.instancias_distintas()
    goloso_mal, variante_mal = {}, {}
    for nombre, lista in inst.items():
        g = v = 0
        for p, ws in lista:
            adj, opt = adyacencias(p), fuerza_bruta(p, ws)
            lo, hi = extremos(adj, ws)
            assert lo == hi == peso(goloso(adj, ws), ws)
            g += lo < opt
            v += dp_con_error(p, ws) != opt
        goloso_mal[nombre], variante_mal[nombre] = g, v
    assert goloso_mal == {"azar": 11, "camino": 16, "estrella": 10, "altura 2": 14}
    assert variante_mal == {"azar": 38, "camino": 20, "estrella": 0, "altura 2": 27}


def test_c_pesos_iguales_el_mejor_desempate_es_exacto():
    """§3.5: con todos los pesos 1, el desempate 'hoja primero' (menor grado actual) es exacto en todo árbol
    de hasta 8 vértices y en 2000 árboles al azar de hasta 40; coincide con el mejor desempate posible."""
    for n, adj in todos_los_arboles(8):
        w = [1] * n
        p, etiqueta = E.padre_desde_adyacencias(adj)
        adj2 = adyacencias(p)
        opt = dp(p, [1] * n)
        assert peso(E.goloso_hoja_primero(adj2, [1] * n), [1] * n) == opt == extremos(adj2, [1] * n)[1]
    rng = random.Random(4)
    for _ in range(2000):
        n = rng.randint(1, 40)
        p = forma(rng.choice(E.FORMAS), n, rng)
        assert len(E.goloso_hoja_primero(adyacencias(p), [1] * n)) == dp(p, [1] * n)


def test_c_el_desempate_por_indice_engana_en_caminos():
    """§3.5: con pesos iguales, en el camino 0-1-...-(n-1) los desempates por índice (de un extremo o del
    otro) acertan siempre, pero con algún otro desempate el goloso falla exactamente cuando n = 3 o n >= 5."""
    for n in range(1, 11):
        p = [-1] + list(range(n - 1))
        adj, w = adyacencias(p), [1] * n
        opt = dp(p, w)
        assert peso(goloso(adj, w), w) == opt
        assert peso(goloso(adj, w, clave=lambda v: -v), w) == opt
        assert (extremos(adj, w)[0] < opt) == (n == 3 or n >= 5)


def test_c_pesos_rotos_del_teorema_2():
    """§3.6: con pesos iguales en A ∪ B (el Teorema 2 'roto') el goloso acierta con los dos desempates
    por índice; solo el desempate 'centro primero' lo hace fallar.  Con a+2 / a+1 falla con todos."""
    adj = adyacencias(E.camino3())
    w = [1, 1, 1]
    assert peso(goloso(adj, w), w) == 2 and peso(goloso(adj, w, clave=lambda v: -v), w) == 2
    assert peso(goloso(adj, w, clave=lambda v: abs(v - 1)), w) == 1       # centro primero
    assert extremos(adj, [2, 3, 2]) == (3, 3)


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
