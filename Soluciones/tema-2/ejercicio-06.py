"""
ejercicio-06: tareas con duraciones, plazos y el matroide que se rompe
======================================================================

Implementa lo que pide el ejercicio 6

La tarea i dura t[i] >= 1, tiene plazo d[i] y una penalizacion/peso w[i]. Un conjunto
S de tareas es FACTIBLE si se pueden hacer una tras otra, desde el instante 0 y sin
huecos, terminando cada una a tiempo (f_i <= d_i).

  (a) `factible`: el oraculo O(n log n) con el teorema del retraso maximo del capitulo 9
      (plazo mas cercano primero). `retraso` y `factible_bruto` lo contrastan.
  (b) `violacion_I3`: busca por fuerza bruta un par A, B que rompe el intercambio.
  (c) `pesos_teorema_2` y `goloso`: los pesos de la demostracion del Teorema 2 del
      capitulo 10 y el goloso con el oraculo de (a).
  (d) `a_unitarias`: con duraciones iguales, d' = d // t lleva el problema al del
      capitulo 10, seccion 8 (que si es un matroide).

"""

import itertools
import random
import time


# ----------------------------------------------------------------------------
# (a) El oraculo: plazo mas cercano primero
# ----------------------------------------------------------------------------

def factible(S, t, d):
    """Oraculo del capitulo 10 para este problema. Atiende S por plazo creciente
    (el orden que minimiza el retraso maximo, capitulo 9, seccion 2) y mira si cada
    tarea termina a tiempo. Tiempo O(k log k) con k = |S|, espacio O(k)."""
    fin = 0
    for i in sorted(S, key=lambda i: d[i]):
        fin += t[i]
        if fin > d[i]:
            return False
    return True


def detalle(orden, t, d):
    """Retraso de cada tarea en un orden dado (capitulo 9, seccion 2)."""
    fin, retrasos = 0, []
    for i in orden:
        fin += t[i]
        retrasos.append(max(0, fin - d[i]))
    return retrasos


def retraso(orden, t, d):
    return max(detalle(orden, t, d), default=0)


def factible_bruto(S, t, d):
    """Oraculo de fuerza bruta: algun orden (de los |S|!) deja a todos a tiempo,
    es decir con retraso maximo 0."""
    return min((retraso(p, t, d) for p in itertools.permutations(S)), default=0) == 0


def carga(S, t, d, plazo):
    """Suma de las duraciones de las tareas de S con plazo <= `plazo`."""
    return sum(t[i] for i in S if d[i] <= plazo)


def factible_por_carga(S, t, d):
    """La misma condicion, por demanda: la carga con plazo <= T cabe en T para
    todo T (el analogo de N_t(A) <= t del capitulo 10, seccion 8)."""
    return all(carga(S, t, d, d[i]) <= d[i] for i in S)


# ----------------------------------------------------------------------------
# (b) El sistema de independencia y (I3)
# ----------------------------------------------------------------------------

def independientes(t, d):
    """Todos los conjuntos factibles (como frozenset de posiciones)."""
    n = len(t)
    return [frozenset(c) for r in range(n + 1)
            for c in itertools.combinations(range(n), r) if factible(c, t, d)]


def cumple_I1_I2(t, d):
    ind = set(independientes(t, d))
    i1 = frozenset() in ind
    i2 = all(frozenset(sub) in ind
             for B in ind for r in range(len(B))
             for sub in itertools.combinations(sorted(B), r))
    return i1, i2


def violacion_I3(t, d):
    """A, B factibles con |A| < |B| y ningun e de B \\ A que se pueda agregar a A."""
    ind = independientes(t, d)
    conjunto = set(ind)
    for A in ind:
        for B in ind:
            if len(A) < len(B) and all(A | {e} not in conjunto for e in B - A):
                return A, B
    return None


# ----------------------------------------------------------------------------
# (c) Teorema 2 del capitulo 10 y el goloso
# ----------------------------------------------------------------------------

def pesos_teorema_2(n, A, B):
    """w = a + 2 en A, a + 1 en B \\ A, 0 en el resto (a = |A|)."""
    a = len(A)
    return [a + 2 if i in A else (a + 1 if i in B else 0) for i in range(n)]


def goloso(t, d, w):
    """El goloso del capitulo 10, seccion 1, con el oraculo de (a). Devuelve el
    conjunto elegido en el orden en que lo tomo."""
    S = []
    for i in sorted(range(len(t)), key=lambda i: -w[i]):
        if factible(S + [i], t, d):
            S.append(i)
    return S


def peso(S, w):
    return sum(w[i] for i in S)


def optimo_bruto(t, d, w):
    """Mayor peso entre todos los conjuntos factibles (2^n subconjuntos)."""
    return max(peso(S, w) for S in independientes(t, d))


# ----------------------------------------------------------------------------
# (d) Duraciones iguales: se vuelve al capitulo 10, seccion 8
# ----------------------------------------------------------------------------

def a_unitarias(t_comun, d):
    """Con t_i = t, la k-esima tarea termina en k t, y k t <= d <=> k <= d // t.
    Es el problema de tareas unitarias con plazo d_i // t."""
    return [di // t_comun for di in d]


def cabe_unitaria(S, d1, n):
    """Lema 3 del capitulo 10, seccion 8: N_u(S) <= u para u = 1..n. Los plazos
    mayores que n se bajan a n; un plazo 0 nunca cabe."""
    cuenta = [0] * (n + 1)
    for i in S:
        if d1[i] <= 0:
            return False
        cuenta[min(d1[i], n)] += 1
    acumulado = 0
    for u in range(1, n + 1):
        acumulado += cuenta[u]
        if acumulado > u:
            return False
    return True


# ----------------------------------------------------------------------------
# Generadores
# ----------------------------------------------------------------------------

def aleatoria(rng, n, tmax=4, iguales=None):
    t = [iguales if iguales else rng.randint(1, tmax) for _ in range(n)]
    d = [rng.randint(1, sum(t)) for _ in range(n)]
    w = [rng.randint(1, 30) for _ in range(n)]
    return t, d, w


# ----------------------------------------------------------------------------
# Pruebas
# ----------------------------------------------------------------------------

def prueba_a():
    print("(a) El oraculo O(n log n) contra la fuerza bruta")
    rng = random.Random(1)
    N = 0
    for _ in range(1500):
        t, d, _ = aleatoria(rng, rng.randint(1, 6))
        S = [i for i in range(len(t)) if rng.random() < 0.8]
        assert factible(S, t, d) == factible_bruto(S, t, d)   # el teorema del cap. 9
        assert factible(S, t, d) == factible_por_carga(S, t, d)
        mezcla = sorted(S, key=lambda i: (d[i], rng.random()))  # desempates al azar
        assert (retraso(mezcla, t, d) == 0) == factible(S, t, d)
        N += 1
    print(f"    {N} instancias: factible == algun orden con L = 0 == condicion de carga")


def prueba_b():
    print("\n(b) Tres tareas que rompen (I3)")
    t, d = [3, 1, 1], [3, 1, 2]
    print(f"    duraciones {t}, plazos {d}")
    ind = independientes(t, d)
    print("    conjuntos factibles:", sorted(sorted(c) for c in ind))
    print("    (I1), (I2):", cumple_I1_I2(t, d))
    A, B = violacion_I3(t, d)
    print(f"    I3 falla con A = {sorted(A)} y B = {sorted(B)} (tareas numeradas desde 0)")
    for e in sorted(B - A):
        print(f"      A + tarea {e}: factible = {factible(list(A | {e}), t, d)}")

    rng = random.Random(2)
    I1I2, rotos, N = 0, 0, 500
    for _ in range(N):
        tt, dd, _ = aleatoria(rng, rng.randint(2, 6))
        I1I2 += cumple_I1_I2(tt, dd) == (True, True)
        rotos += violacion_I3(tt, dd) is not None
    print(f"    {N} instancias aleatorias: (I1) e (I2) en {I1I2}; (I3) falla en {rotos}")


def prueba_c():
    print("\n(c) Los pesos del Teorema 2 en la instancia de (b)")
    t, d = [3, 1, 1], [3, 1, 2]
    A, B = violacion_I3(t, d)
    w = pesos_teorema_2(len(t), A, B)
    elegido = goloso(t, d, w)
    print(f"    pesos {w}: el goloso toma {elegido} con peso {peso(elegido, w)}; "
          f"el optimo es {optimo_bruto(t, d, w)}")

    rng = random.Random(3)
    malos, N = 0, 500
    for _ in range(N):
        tt, dd, ww = aleatoria(rng, rng.randint(2, 7))
        malos += peso(goloso(tt, dd, ww), ww) < optimo_bruto(tt, dd, ww)
    print(f"    con duraciones y pesos al azar, el goloso no es optimo en {malos} de {N}")


def prueba_d():
    print("\n(d) Duraciones iguales: se recupera el matroide")
    rng = random.Random(4)
    N = 400
    ok_i3, ok_red, ok_gol = 0, 0, 0
    for _ in range(N):
        n = rng.randint(1, 7)
        tc = rng.randint(1, 5)
        t, d, w = aleatoria(rng, n, iguales=tc)
        d = [rng.randint(1, n * tc + 3) for _ in range(n)]
        ok_i3 += violacion_I3(t, d) is None
        d1 = a_unitarias(tc, d)
        todos = [list(c) for r in range(n + 1) for c in itertools.combinations(range(n), r)]
        ok_red += all(factible(S, t, d) == cabe_unitaria(S, d1, n) for S in todos)
        ok_gol += peso(goloso(t, d, w), w) == optimo_bruto(t, d, w)
    print(f"    {N} instancias con t_i = t: (I3) se cumple en {ok_i3}; "
          f"factible == cabe_unitaria(d // t) en {ok_red}; goloso optimo en {ok_gol}")

    # contraste: basta que UNA tarea dure una unidad mas para romper (I3)
    t, d = [3, 2, 2], [3, 2, 4]
    v = violacion_I3(t, d)
    print(f"    contraste, duraciones {t} (casi iguales) y plazos {d}: "
          f"(I3) falla = {v is not None}")


def prueba_costo():
    print("\nCosto del oraculo (O(n log n)) y del goloso (n consultas)")
    rng = random.Random(5)
    print(f"    {'n':>8} {'oraculo (s)':>12}")
    for n in (10 ** 4, 10 ** 5, 10 ** 6):
        t = [rng.randint(1, 3) for _ in range(n)]
        d = [3 * n + rng.randint(0, n) for _ in range(n)]      # todo es factible
        t0 = time.perf_counter()
        assert factible(range(n), t, d)
        print(f"    {n:>8} {time.perf_counter() - t0:>12.3f}")
    print(f"    {'n':>8} {'goloso (s)':>12}")
    for n in (100, 200, 400, 800):
        t = [rng.randint(1, 3) for _ in range(n)]
        d = [rng.randint(1, 2 * n) for _ in range(n)]
        w = [rng.randint(1, 100) for _ in range(n)]
        t0 = time.perf_counter()
        goloso(t, d, w)
        print(f"    {n:>8} {time.perf_counter() - t0:>12.3f}")


if __name__ == "__main__":
    prueba_a()
    prueba_b()
    prueba_c()
    prueba_d()
    prueba_costo()
