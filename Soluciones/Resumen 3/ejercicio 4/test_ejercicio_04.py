"""
Casos de prueba del ejercicio 4.  `python3 test_ejercicio_04.py`  (o pytest).
Cada prueba dice qué afirmación de ejercicio-04.md respalda.
"""
import itertools
import random
from fractions import Fraction

from ejercicio_04 import (
    H, a_kcentro, a_set_cover, cerrados, cover_desde_dominante, dominante_goloso,
    dominantes_minimos, es_dominante, es_metrica, estrella, familia_de, gamma, grado_maximo,
    grafo_al_azar, heuristica_por_k, mas_lejano, radio, radio_optimo, set_cover_a_dominante,
    set_cover_goloso, set_cover_optimo)

P5 = (5, [(0, 1), (0, 2), (1, 4), (2, 3)])          # el camino 4-1-0-2-3


def todos_los_grafos(n):
    pares = list(itertools.combinations(range(n), 2))
    for mask in range(1 << len(pares)):
        yield [p for i, p in enumerate(pares) if mask >> i & 1]


# ======================================================================= (a) ==========
def test_a_ejemplo_p5():
    n, E = P5
    U, S, c = a_set_cover(n, E)
    assert [sorted(s) for s in S] == [[0, 1, 2], [0, 1, 4], [0, 2, 3], [2, 3], [1, 4]]
    assert U == set(range(5)) and c == [1] * 5
    D, precio = dominante_goloso(n, E)
    assert D == [0, 1, 2]
    assert precio == {0: Fraction(1, 3), 1: Fraction(1, 3), 2: Fraction(1, 3), 3: 1, 4: 1}
    assert es_dominante(D, n, E) and gamma(n, E) == 2
    assert sorted(map(sorted, dominantes_minimos(n, E))) == [[1, 2], [1, 3], [2, 4]]


def test_a_reduccion_conserva_soluciones_y_costo():
    """Para TODO D ⊆ V:  D es dominante  <=>  la familia {N[v]: v ∈ D} cubre U,  y el costo
    de la familia es |D|.  Exhaustivo en todos los grafos de hasta 5 vértices."""
    for n in range(1, 6):
        for E in todos_los_grafos(n):
            U, S, c = a_set_cover(n, E)
            for t in range(n + 1):
                for D in itertools.combinations(range(n), t):
                    cubre = (set().union(*familia_de(D, S)) if D else set()) == U
                    assert es_dominante(D, n, E) == cubre
                    assert sum(c[v] for v in D) == len(D)


def test_a_los_optimos_coinciden():
    for n in range(1, 6):                                       # exhaustivo
        for E in todos_los_grafos(n):
            U, S, c = a_set_cover(n, E)
            assert gamma(n, E) == set_cover_optimo(U, S, c)
    rng = random.Random(4)                                      # y al azar hasta n = 9
    for _ in range(150):
        n = rng.randint(6, 9)
        E = grafo_al_azar(n, rng.choice([0.2, 0.35, 0.5]), rng)
        U, S, c = a_set_cover(n, E)
        assert gamma(n, E) == set_cover_optimo(U, S, c)


def test_a_el_goloso_del_libro_y_el_del_grafo_son_el_mismo():
    """dominante_goloso (en lenguaje de grafo) == set_cover_goloso del libro sobre la entrada
    reducida: mismos vértices en el mismo orden y mismos precios."""
    for n in range(1, 6):
        for E in todos_los_grafos(n):
            U, S, c = a_set_cover(n, E)
            D, precio = dominante_goloso(n, E)
            elegidos, precio_libro = set_cover_goloso(U, S, c)
            assert D == elegidos and precio == precio_libro
    rng = random.Random(1)
    for _ in range(300):
        n = rng.randint(6, 14)
        E = grafo_al_azar(n, rng.choice([0.1, 0.25, 0.5]), rng)
        U, S, c = a_set_cover(n, E)
        assert dominante_goloso(n, E) == set_cover_goloso(U, S, c)


def test_a_devuelve_dominante_y_el_costo_es_la_suma_de_precios():
    rng = random.Random(2)
    for _ in range(300):
        n = rng.randint(1, 14)
        E = grafo_al_azar(n, rng.random() * 0.6, rng)
        D, precio = dominante_goloso(n, E)
        assert es_dominante(D, n, E)
        assert len(D) == sum(precio.values()) and set(precio) == set(range(n))   # reparto de costos
        assert all(0 < p <= 1 for p in precio.values())
        assert len(D) <= n and len(set(D)) == len(D)                              # <= n iteraciones


def test_a_lema_8_en_el_grafo():
    """Para todo v: sum_{e in N[v]} precio(e) <= H_{|N[v]|} = H_{deg(v)+1}."""
    rng = random.Random(5)
    for _ in range(400):
        n = rng.randint(1, 14)
        E = grafo_al_azar(n, rng.random() * 0.7, rng)
        N = cerrados(n, E)
        _, precio = dominante_goloso(n, E)
        for v in range(n):
            assert sum(precio[e] for e in N[v]) <= H(len(N[v]))


def test_a_teorema_9_razon_Hn_y_mejor_aun_H_delta_mas_1():
    peor = Fraction(1)
    for n in range(1, 7):                                       # exhaustivo n <= 6
        for E in todos_los_grafos(n):
            D, _ = dominante_goloso(n, E)
            g = gamma(n, E)
            assert len(D) <= H(n) * g
            assert len(D) <= H(grado_maximo(n, E) + 1) * g
            peor = max(peor, Fraction(len(D), g))
    assert peor == Fraction(3, 2)                               # el peor caso con n <= 6 es 3/2
    rng = random.Random(6)
    for _ in range(300):
        n = rng.randint(7, 12)
        E = grafo_al_azar(n, rng.choice([0.15, 0.3]), rng)
        D, _ = dominante_goloso(n, E)
        assert len(D) <= H(grado_maximo(n, E) + 1) * gamma(n, E)


def test_a_con_pesos_tambien_vale():
    """Dominante con pesos w_v > 0: la misma reducción con c_v = w_v da razón H_n."""
    rng = random.Random(7)
    for _ in range(200):
        n = rng.randint(2, 9)
        E = grafo_al_azar(n, rng.choice([0.2, 0.4]), rng)
        w = [rng.randint(1, 9) for _ in range(n)]
        U, S, c = a_set_cover(n, E, w)
        elegidos, _ = set_cover_goloso(U, S, c)
        assert es_dominante(elegidos, n, E)
        assert sum(w[v] for v in elegidos) <= H(n) * set_cover_optimo(U, S, c)


def test_a_hay_que_usar_la_vecindad_cerrada():
    """Con N(v) (abierta) en vez de N[v] el problema cambia (domina TOTAL): en una sola arista
    gamma = 1 pero hacen falta 2 conjuntos abiertos; y un vértice aislado no se puede cubrir."""
    n, E = 2, [(0, 1)]
    abiertos = [{1}, {0}]
    assert gamma(n, E) == 1
    assert set_cover_optimo({0, 1}, abiertos, [1, 1]) == 2
    n, E = 3, [(0, 1)]                                          # el 2 está aislado
    abiertos = [{1}, {0}, set()]
    assert not any(2 in S for S in abiertos)                    # el elemento 2 no está en ningún conjunto
    assert gamma(n, E) == 2                                     # con vecindad cerrada sí es factible


# ======================================================================= (b) ==========
def test_b_la_reduccion_da_una_metrica_con_distancias_0_1_2():
    rng = random.Random(8)
    for _ in range(200):
        n = rng.randint(2, 9)
        E = grafo_al_azar(n, rng.random(), rng)
        d = a_kcentro(n, E)
        assert es_metrica(d)
        assert {x for fila in d for x in fila} <= {0, 1, 2}


def test_b_la_reduccion_conserva_solo_la_respuesta():
    """Teorema 7 (batería estilo cap. 18): para k < n,  gamma(G) <= k  <=>  OPT_kcentro = 1;
    y si no, OPT = 2.  El óptimo del k-center solo toma los valores 1 y 2."""
    rng = random.Random(9)
    for _ in range(150):
        n = rng.randint(2, 8)
        E = grafo_al_azar(n, rng.random() * 0.7, rng)
        d, g = a_kcentro(n, E), gamma(n, E)
        for k in range(1, n):
            assert radio_optimo(d, k) == (1 if g <= k else 2)


def test_b_la_reduccion_borra_el_valor_de_gamma():
    """Dos grafos con gamma muy distinto dan el MISMO óptimo de k-center para el mismo k."""
    n = 8
    E1 = estrella(n)                                            # gamma = 1
    E2 = [(2 * i, 2 * i + 1) for i in range(4)]                 # 4 aristas disjuntas, gamma = 4
    assert gamma(n, E1) == 1 and gamma(n, E2) == 4
    d1, d2 = a_kcentro(n, E1), a_kcentro(n, E2)
    for k in (4, 5, 6, 7):
        assert radio_optimo(d1, k) == radio_optimo(d2, k) == 1
    assert radio_optimo(d1, 3) == 1 and radio_optimo(d2, 3) == 2    # solo cambia el umbral, no el valor


def test_b_en_estas_instancias_cualquier_eleccion_de_k_centros_es_2_aproximacion():
    """Para k < n el óptimo es >= 1 y todo radio es <= 2: TODO conjunto de k vértices cumple
    radio <= 2·OPT.  La garantía 2 del más lejano no dice nada aquí."""
    rng = random.Random(10)
    for _ in range(120):
        n = rng.randint(3, 8)
        E = grafo_al_azar(n, rng.random() * 0.8, rng)
        d = a_kcentro(n, E)
        for k in range(1, n):
            opt = radio_optimo(d, k)
            assert opt >= 1
            for S in itertools.combinations(range(n), k):
                assert radio(d, S) <= 2 <= 2 * opt


def test_b_el_mas_lejano_cumple_su_garantia_y_aun_asi_no_domina():
    rng = random.Random(11)
    garantia = falsos_negativos = total = 0
    for _ in range(300):
        n = rng.randint(7, 11)
        E = grafo_al_azar(n, rng.choice([0.2, 0.3, 0.4]), rng)
        g = gamma(n, E)
        if g >= n:
            continue
        d = a_kcentro(n, E)
        C = mas_lejano(d, g)
        assert len(C) == g
        assert radio(d, C) <= 2 * radio_optimo(d, g)            # el teorema 6: se cumple siempre
        garantia += 1
        total += 1
        falsos_negativos += (radio(d, C) == 2)                  # existe dominante de tamaño g, y no lo vio
        assert (radio(d, C) == 1) == es_dominante(C, n, E)
    assert garantia == total and falsos_negativos > total // 2  # mayoría: la garantía no sirve de nada


def test_b_estrella_tabla_completa():
    n = 8
    E, d = estrella(n), a_kcentro(8, estrella(8))
    assert gamma(n, E) == 1
    tabla = [(k, mas_lejano(d, k), radio(d, mas_lejano(d, k)), radio_optimo(d, k)) for k in range(1, n)]
    assert [t[2] for t in tabla] == [2, 2, 2, 2, 2, 2, 1]
    assert [t[3] for t in tabla] == [1] * 7
    assert tabla[-1][1] == [0, 1, 2, 3, 4, 5, 6]               # todas las hojas, ninguna vez el centro


def test_b_la_heuristica_por_k_no_tiene_razon_acotada():
    for n in range(3, 41):
        E = estrella(n)
        k, C = heuristica_por_k(n, E)
        assert gamma(n, E) == 1
        assert k == n - 1 and es_dominante(C, n, E)             # un dominante válido, pero n-1 veces más grande
        assert set(C) == set(range(n - 1))                      # las n-1 hojas


def test_b_la_heuristica_por_k_siempre_da_un_dominante_pero_sin_garantia():
    rng = random.Random(12)
    peor = Fraction(1)
    for _ in range(300):
        n = rng.randint(4, 11)
        E = grafo_al_azar(n, rng.choice([0.2, 0.3, 0.4]), rng)
        k, C = heuristica_por_k(n, E)
        g = gamma(n, E)
        assert es_dominante(C, n, E) and k >= g
        peor = max(peor, Fraction(k, g))
    assert peor > 2                                             # ya al azar supera 2


# ================================================= reducción recíproca (set cover) =====
def instancia_sc(rng, m, t):
    S = [set(e for e in range(m) if rng.random() < 0.4) for _ in range(t)]
    S = [s for s in S if s]
    if set().union(*S) != set(range(m)):
        return None
    return S


def test_r_set_cover_a_dominante_conserva_el_optimo():
    rng = random.Random(13)
    vistos = 0
    for _ in range(400):
        m, t = rng.randint(2, 5), rng.randint(2, 5)
        S = instancia_sc(rng, m, t)
        if S is None:
            continue
        n, E = set_cover_a_dominante(m, S)
        assert n == m + len(S)
        assert gamma(n, E) == set_cover_optimo(set(range(m)), S, [1] * len(S))
        vistos += 1
    assert vistos > 100


def test_r_las_dos_direcciones_no_aumentan_el_tamano():
    """(i) todo set cover F da un dominante {m+j: j∈F} del mismo tamaño;
    (ii) todo dominante D da un set cover de tamaño <= |D|.  Se prueba con TODOS los D."""
    rng = random.Random(14)
    vistos = 0
    for _ in range(120):
        m, t = rng.randint(2, 4), rng.randint(2, 4)
        S = instancia_sc(rng, m, t)
        if S is None:
            continue
        n, E = set_cover_a_dominante(m, S)
        for r in range(1, len(S) + 1):                                      # (i)
            for F in itertools.combinations(range(len(S)), r):
                if set().union(*(S[j] for j in F)) == set(range(m)):
                    assert es_dominante({m + j for j in F}, n, E)
        for r in range(0, n + 1):                                           # (ii)
            for D in itertools.combinations(range(n), r):
                if es_dominante(D, n, E):
                    F = cover_desde_dominante(D, m, S)
                    assert set().union(*(S[j] for j in F)) == set(range(m)) and len(F) <= len(D)
        vistos += 1
    assert vistos > 30


if __name__ == "__main__":
    pruebas = [(nombre, f) for nombre, f in sorted(globals().items())
               if nombre.startswith("test_") and callable(f)]
    for nombre, f in pruebas:
        f()
        print(f"ok  {nombre}")
    print(f"\n{len(pruebas)} pruebas, todas pasan")
