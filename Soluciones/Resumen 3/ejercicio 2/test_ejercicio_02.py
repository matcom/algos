"""
Casos de prueba del ejercicio 2.  Se corren con `python3 test_ejercicio_02.py` (o con pytest).
Cada prueba dice qué afirmación de ejercicio-02.md respalda.  Los conteos se hacen con
métodos que NO pasan por la reducción (fuerza bruta o vuelta atrás genérica).
"""
import itertools
import random

from ejercicio_02 import (
    A_STAR, B, F, GADGET, INTERNOS, M, N, PHI, T, a_coloracion, a_independiente, a_suma,
    aristas_de_conflicto, aristas_de_triangulo, asignacion_leida_de_coloreo,
    asignacion_leida_de_independiente, asignacion_leida_de_subconjunto,
    asignaciones_que_cumplen, coloreos, coloreos_de_asignacion, con_nombres, contar_coloreos,
    cuenta_subconjuntos, cumple, es_coloreo, es_independiente, independientes_de_tamano,
    independientes_que_corresponden, literal_verdadero, max_independiente, literales_coloreados,
    subconjunto_de_asignacion, subconjuntos_que_suman, suma_por_columna, tres_colorear,
    todas_las_asignaciones, verdaderos_por_clausula)

FIJOS = {T: T, F: F, B: B}


# ------------------------------------------------------------------ la fórmula -----
def test_formula_seis_asignaciones_la_cumplen():
    buenas = asignaciones_que_cumplen(PHI, N)
    assert len(buenas) == 6
    malas = [a for a in todas_las_asignaciones(N) if not cumple(PHI, a)]
    # la cláusula 1 solo falla con x1=F, x2=F, x3=V; la cláusula 2 solo con x1=V, x2=F, x3=F
    assert malas == [{1: False, 2: False, 3: True}, {1: True, 2: False, 3: False}]


def test_formula_la_asignacion_del_enunciado():
    assert A_STAR == {1: False, 2: True, 3: False}
    assert cumple(PHI, A_STAR)
    assert verdaderos_por_clausula(PHI, A_STAR) == [2, 2]       # dos literales verdaderos en cada una
    assert [l for l in PHI[0] if literal_verdadero(l, A_STAR)] == [2, -3]
    assert [l for l in PHI[1] if literal_verdadero(l, A_STAR)] == [-1, 2]


# ----------------------------------------------- 1) conjunto independiente ---------
def test_is_tamano():
    V, E, k = a_independiente(PHI)
    assert (len(V), len(E), k) == (6, 8, 2) == (3 * M, 3 * M + 2, M)
    assert len(aristas_de_triangulo(E)) == 6 == 3 * M
    assert aristas_de_conflicto(E) == [((0, 0), (1, 0)), ((0, 2), (1, 2))]   # x1 – ¬x1 y ¬x3 – x3


def test_is_el_maximo_es_2_y_hay_siete():
    V, E, k = a_independiente(PHI)
    assert independientes_de_tamano(V, E, 3) == []              # tres vértices repiten triángulo
    sets2 = independientes_de_tamano(V, E, 2)
    assert len(sets2) == 7 == 3 * 3 - 2                         # 9 pares, menos 2 conflictos
    for S in sets2:                                             # y todos eligen un vértice por triángulo
        assert sorted(j for j, _ in S) == [0, 1]


def test_is_soluciones_de_a_star():
    V, E, k = a_independiente(PHI)
    sols = independientes_que_corresponden(PHI, A_STAR)
    assert len(sols) == 4 == 2 * 2                              # 2 literales verdaderos por cláusula
    assert sorted(map(sorted, sols)) == sorted(map(sorted, [
        {(0, 1), (1, 0)}, {(0, 1), (1, 1)}, {(0, 2), (1, 0)}, {(0, 2), (1, 1)}]))
    for S in sols:
        assert len(S) == k and es_independiente(S, E)
    assert all(S in independientes_de_tamano(V, E, 2) for S in sols)


def test_is_lectura_de_vuelta():
    S = {(0, 1), (1, 0)}                                        # x2 en la cláusula 1, ¬x1 en la 2
    assert asignacion_leida_de_independiente(PHI, S, N) == {1: False, 2: True, 3: None}
    S2 = {(0, 1), (1, 1)}                                       # x2 y x2: solo fuerza x2
    assert asignacion_leida_de_independiente(PHI, S2, N) == {1: None, 2: True, 3: None}
    # toda forma de completar lo no forzado cumple la fórmula (es el 'cualquier cosa' del teorema 1)
    for S in independientes_de_tamano(*a_independiente(PHI)[:2], 2):
        forz = asignacion_leida_de_independiente(PHI, S, N)
        libres = [i for i, v in forz.items() if v is None]
        for bits in itertools.product([False, True], repeat=len(libres)):
            a = {**{i: v for i, v in forz.items() if v is not None}, **dict(zip(libres, bits))}
            assert cumple(PHI, a)


def test_is_doble_conteo():
    """Sum_a prod_j t_j(a) = sum_S #asignaciones que hacen verdaderos todos los literales de S."""
    V, E, k = a_independiente(PHI)
    lado1 = sum(len(independientes_que_corresponden(PHI, a)) for a in todas_las_asignaciones(N))
    lado2 = 0
    for S in independientes_de_tamano(V, E, 2):
        lits = [PHI[j][i] for j, i in S]
        lado2 += sum(all(literal_verdadero(l, a) for l in lits) for a in todas_las_asignaciones(N))
    assert lado1 == lado2 == 16


# ------------------------------------------------------ 2) 3-coloración -----------
def test_col_tamano():
    E = a_coloracion(PHI, N)
    V = {v for e in E for v in e}
    assert (len(V), len(E)) == (21, 36) == (3 + 2 * N + 6 * M, 3 + 3 * N + 12 * M)
    assert len(GADGET) == 12 and len(INTERNOS) == 6
    assert len(set(map(frozenset, E))) == 36                    # sin aristas repetidas
    assert sorted(v for v in V if isinstance(v, int)) == [-3, -2, -1, 1, 2, 3]


def test_col_literales_de_a_star():
    lit = literales_coloreados(PHI, N, A_STAR)
    assert lit == {1: F, 2: T, 3: F, -1: T, -2: F, -3: T}


def test_col_cuantos_coloreos_por_clausula():
    lit = literales_coloreados(PHI, N, A_STAR)
    c1 = coloreos(GADGET, *(lit[l] for l in PHI[0]))            # (a, b, c) = (F, T, T)
    c2 = coloreos(GADGET, *(lit[l] for l in PHI[1]))            # (a, b, c) = (T, T, F)
    assert (len(c1), len(c2)) == (4, 2)
    assert all(c["r2"] == T for c in c1 + c2)                   # r2 forzado a T por sus vecinos F y B
    # a mano (ver §3 del md): clausula 1 -> r1 es B, F, T, T; clausula 2 -> r1 = T siempre
    assert sorted(c["r1"] for c in c1) == ["B", "F", "T", "T"]
    assert {c["r1"] for c in c2} == {"T"}


def test_col_soluciones_de_a_star():
    E = a_coloracion(PHI, N)
    sols = coloreos_de_asignacion(PHI, N, A_STAR)
    assert len(sols) == 8 == 4 * 2
    for col in sols:
        assert es_coloreo(col, E) and set(col.values()) == {T, F, B}
        assert asignacion_leida_de_coloreo(col, N) == A_STAR
    assert len({tuple(sorted(c.items(), key=str)) for c in sols}) == 8   # distintos entre sí


def test_col_conteo_independiente_de_la_reduccion():
    """Vuelta atrás genérica (no sabe de gadgets): mismos conteos que el producto por cláusula."""
    E = a_coloracion(PHI, N)
    lit = literales_coloreados(PHI, N, A_STAR)
    assert contar_coloreos(E, {**FIJOS, **lit}) == 8
    total_nombrada = contar_coloreos(E, FIJOS)
    assert total_nombrada == sum(len(coloreos_de_asignacion(PHI, N, a))
                                 for a in todas_las_asignaciones(N)) == 40
    assert contar_coloreos(E) == 6 * total_nombrada == 240       # los 3! renombres de los colores


def test_col_asignaciones_sin_coloreo():
    for a in todas_las_asignaciones(N):
        n_col = len(coloreos_de_asignacion(PHI, N, a))
        assert (n_col > 0) == cumple(PHI, a)


def test_col_el_decisor_del_libro():
    E = a_coloracion(PHI, N)
    col = tres_colorear(E)
    assert col is not None and es_coloreo(col, E)
    assert cumple(PHI, asignacion_leida_de_coloreo(col, N))


# --------------------------------------------- 3) suma de subconjuntos ------------
def test_suma_tamano_y_numeros():
    filas, numeros, meta_valor, meta = a_suma(PHI, N)
    assert (len(numeros), len(filas[0][1])) == (10, 5) == (2 * N + 2 * M, N + M)
    assert meta == [1, 1, 1, 4, 4] and meta_valor == 11144
    assert dict(zip([nm for nm, _ in filas], numeros)) == {
        "y1": 10010, "z1": 10001, "y2": 1011, "z2": 1000, "y3": 101, "z3": 110,
        "g1": 10, "h1": 20, "g2": 1, "h2": 2}


def test_suma_sin_acarreos():
    filas, numeros, meta_valor, meta = a_suma(PHI, N)
    todo = suma_por_columna(filas, {nm for nm, _ in filas})            # el peor caso: todos adentro
    assert todo == [2, 2, 2, 6, 6] and max(todo) < 10
    # por tanto «suma T» <=> «cada columna suma su dígito de T», comprobado en los 1024 subconjuntos
    nombres = [nm for nm, _ in filas]
    for r in range(len(nombres) + 1):
        for idx in itertools.combinations(range(len(nombres)), r):
            elegidos = {nombres[i] for i in idx}
            por_cols = suma_por_columna(filas, elegidos) == meta
            por_valor = sum(numeros[i] for i in idx) == meta_valor
            assert por_cols == por_valor


def test_suma_solucion_de_a_star():
    filas, numeros, meta_valor, meta = a_suma(PHI, N)
    elegidas = subconjunto_de_asignacion(PHI, N, A_STAR)
    assert elegidas == ["z1", "y2", "z3", "h1", "h2"]
    assert suma_por_columna(filas, elegidas) == [1, 1, 1, 4, 4]
    val = dict(zip([nm for nm, _ in filas], numeros))
    assert sum(val[x] for x in elegidas) == 10001 + 1011 + 110 + 20 + 2 == meta_valor
    assert asignacion_leida_de_subconjunto(filas, elegidas, N) == A_STAR


def test_suma_exactamente_una_solucion_por_asignacion():
    filas, numeros, meta_valor, meta = a_suma(PHI, N)
    nombres = [nm for nm, _ in filas]
    sols = subconjuntos_que_suman(numeros, meta_valor)
    assert len(sols) == cuenta_subconjuntos(numeros, meta_valor) == 6
    leidas = []
    for idx in sols:
        elegidos = [nombres[i] for i in idx]
        leidas.append(tuple(sorted(asignacion_leida_de_subconjunto(filas, elegidos, N).items())))
    assert len(set(leidas)) == 6                                  # inyectiva
    assert {l for l in leidas} == {tuple(sorted(a.items())) for a in asignaciones_que_cumplen(PHI, N)}
    for a in asignaciones_que_cumplen(PHI, N):                    # y es la que construye la demostración
        elegidas = subconjunto_de_asignacion(PHI, N, a)
        assert sorted(nombres.index(x) for x in elegidas) in map(sorted, sols)


def test_suma_las_holguras_son_unicas():
    """Por qué no hay más de una: las sumas de subconjuntos de {1, 2} son 0, 1, 2, 3 (distintas)."""
    sumas = {}
    for r in range(3):
        for sub in itertools.combinations([1, 2], r):
            sumas.setdefault(sum(sub), []).append(sub)
    assert sorted(sumas) == [0, 1, 2, 3] and all(len(v) == 1 for v in sumas.values())
    # y 4 - t cae en {1, 2, 3} exactamente cuando t cae en {1, 2, 3}
    assert {4 - t for t in (1, 2, 3)} == {1, 2, 3} and 4 - 0 not in sumas


# ------------------------------------------------- la comparación pedida ----------
def multiplicidades(a):
    n_is = len(independientes_que_corresponden(PHI, a))
    n_col = len(coloreos_de_asignacion(PHI, N, a))
    filas, numeros, meta_valor, _ = a_suma(PHI, N)
    nombres = [nm for nm, _ in filas]
    sub = [idx for idx in subconjuntos_que_suman(numeros, meta_valor)
           if asignacion_leida_de_subconjunto(filas, [nombres[i] for i in idx], N) == a]
    return n_is, n_col, len(sub)


def test_comparacion_a_star():
    assert multiplicidades(A_STAR) == (4, 8, 1)


def test_comparacion_todas_las_asignaciones():
    tabla = {tuple(int(v) for v in a.values()): multiplicidades(a) for a in todas_las_asignaciones(N)}
    assert tabla == {                                   # (independientes, coloreos, subconjuntos)
        (0, 0, 0): (1, 4, 1), (0, 0, 1): (0, 0, 0), (0, 1, 0): (4, 8, 1), (0, 1, 1): (3, 8, 1),
        (1, 0, 0): (0, 0, 0), (1, 0, 1): (1, 4, 1), (1, 1, 0): (3, 8, 1), (1, 1, 1): (4, 8, 1)}
    # lo que importa, con independencia de los números exactos de cada fila:
    for bits, (n_is, n_col, n_sub) in tabla.items():
        a = {i + 1: bool(b) for i, b in enumerate(bits)}
        assert (n_is > 0) == (n_col > 0) == (n_sub > 0) == cumple(PHI, a)   # satisfacible <=> hay solución
        assert n_sub <= 1                                                    # la suma NUNCA tiene más de una
    assert sum(t[1] for t in tabla.values()) == 40 and sum(t[2] for t in tabla.values()) == 6


# --------------------------------- batería: las tres reducciones contra el oráculo ----
def formula_al_azar(rng, n, m):
    return [[rng.choice([-1, 1]) * v for v in rng.sample(range(1, n + 1), 3)] for _ in range(m)]


def verifica_las_tres(phi, n):
    """Las tres reducciones contra el oráculo (fuerza bruta sobre asignaciones). Devuelve si es satisfacible."""
    m = len(phi)
    buenas = asignaciones_que_cumplen(phi, n)
    # conjunto independiente de tamaño m (oráculo genérico, que no sabe de triángulos)
    V, E, k = a_independiente(phi)
    assert (max_independiente(V, E) >= k) == bool(buenas)
    # 3-coloración
    Ec = a_coloracion(phi, n)
    col = tres_colorear(Ec)
    assert (col is not None) == bool(buenas)
    if col is not None:
        assert es_coloreo(col, Ec) and cumple(phi, asignacion_leida_de_coloreo(col, n))
    # suma de subconjuntos: y además, tantos subconjuntos como asignaciones
    _, numeros, meta_valor, _ = a_suma(phi, n)
    assert cuenta_subconjuntos(numeros, meta_valor) == len(buenas)
    return bool(buenas)


def test_bateria_las_tres_reducciones_son_correctas():
    rng = random.Random(2)
    si = no = 0
    for _ in range(120):                                  # fórmulas pequeñas, mayormente satisfacibles
        n, m = rng.choice([3, 4]), rng.randint(1, 4)
        ok = verifica_las_tres(formula_al_azar(rng, n, m), n)
        si += ok; no += not ok
    patrones = list(itertools.product([-1, 1], repeat=3))
    for _ in range(60):
        # n = 3: cada cláusula (con las 3 variables) prohíbe exactamente UNA de las 8 asignaciones;
        # con k patrones distintos quedan 8 - k asignaciones que cumplen (k = 8: insatisfacible)
        k = rng.randint(4, 8)
        elegidos = rng.sample(patrones, k)
        phi = [[s1 * 1, s2 * 2, s3 * 3] for s1, s2, s3 in elegidos]
        assert len(asignaciones_que_cumplen(phi, 3)) == 8 - k
        ok = verifica_las_tres(phi, 3)
        si += ok; no += not ok
    assert si > 100 and no > 5                             # la batería ejercita los dos casos


def test_bateria_la_insatisfacible_clasica():
    """Las 8 combinaciones de signos sobre x1, x2, x3 prohíben las 8 asignaciones."""
    phi = [[s1 * 1, s2 * 2, s3 * 3] for s1, s2, s3 in itertools.product([-1, 1], repeat=3)]
    assert asignaciones_que_cumplen(phi, 3) == []
    V, E, k = a_independiente(phi)
    assert (len(V), k) == (24, 8) and max_independiente(V, E) < 8
    assert tres_colorear(a_coloracion(phi, 3)) is None
    _, numeros, meta_valor, _ = a_suma(phi, 3)
    assert cuenta_subconjuntos(numeros, meta_valor) == 0


def test_bateria_conteo_de_coloreos_generico_vs_gadgets():
    rng = random.Random(5)
    for _ in range(25):
        n, m = 3, rng.randint(1, 3)
        phi = formula_al_azar(rng, n, m)
        Ec = a_coloracion(phi, n)
        esperado = sum(len(coloreos_de_asignacion(phi, n, a)) for a in todas_las_asignaciones(n))
        assert contar_coloreos(Ec, FIJOS) == esperado


if __name__ == "__main__":
    pruebas = [(nombre, f) for nombre, f in sorted(globals().items())
               if nombre.startswith("test_") and callable(f)]
    for nombre, f in pruebas:
        f()
        print(f"ok  {nombre}")
    print(f"\n{len(pruebas)} pruebas, todas pasan")
