"""
ejercicio-07: el goloso "mayor peso, borra a los vecinos" en un arbol
=====================================================================

Implementa lo que pide el ejercicio 7.

El arbol se da como la lista `padre` (padre[0] = -1 y padre[i] < i), con un peso
positivo w[v] por vertice. Un conjunto de vertices es independiente si no tiene dos
vecinos, y queremos el de mayor peso.

  - `dp`: la recurrencia con dos valores por vertice (tom y no), iterativa, O(n).
  - `goloso`: toma el vertice de mayor peso, borra a sus vecinos y repite.
  - (a) `violacion_I3` y `pesos_teorema_2`: el camino de tres vertices.
  - (b) `estrella`: la familia de arboles donde el goloso obtiene una fraccion tan
        chica como se quiera.
  - (c) `baterias`: las ocho baterias de arboles y pesos, para el goloso y para la
        variante con error de la recurrencia (no(v) = suma de tom(c)).

Se corre con:  python3 ejercicio-07.py
"""

import itertools
import random
import time


# ----------------------------------------------------------------------------
# El arbol y la programacion dinamica
# ----------------------------------------------------------------------------

def hijos_de(padre):
    hijos = [[] for _ in padre]
    for v in range(1, len(padre)):
        hijos[padre[v]].append(v)
    return hijos


def vecinos_de(padre):
    vec = [[] for _ in padre]
    for v in range(1, len(padre)):
        vec[v].append(padre[v])
        vec[padre[v]].append(v)
    return vec


def tom_no(padre, w):
    """tom[v]: mejor independiente de T_v que contiene a v; no[v]: el mejor que no.
    Como padre[v] < v, recorrer de mayor a menor calcula los hijos antes que el padre."""
    hijos = hijos_de(padre)
    tom, no = [0] * len(padre), [0] * len(padre)
    for v in reversed(range(len(padre))):
        tom[v] = w[v] + sum(no[c] for c in hijos[v])
        no[v] = sum(max(tom[c], no[c]) for c in hijos[v])
    return tom, no


def dp(padre, w):
    """(valor, conjunto) optimos. Tiempo O(n), espacio O(n)."""
    tom, no = tom_no(padre, w)
    dentro = set()
    for v in range(len(padre)):                  # los padres antes que los hijos
        libre = v == 0 or padre[v] not in dentro
        if libre and tom[v] > no[v]:
            dentro.add(v)
    return max(tom[0], no[0]), dentro


def dp_con_error(padre, w):
    """La variante rota: 'si no tomo v, tomo a sus hijos' (no(v) = suma de tom(c))."""
    hijos = hijos_de(padre)
    t, n_ = [0] * len(padre), [0] * len(padre)
    for v in reversed(range(len(padre))):
        t[v] = w[v] + sum(n_[c] for c in hijos[v])
        n_[v] = sum(t[c] for c in hijos[v])      # el error: el hijo no queda libre
    return max(t[0], n_[0])


def fuerza_bruta(padre, w):
    n, mejor = len(padre), 0
    for m in range(1 << n):
        if any(m >> v & 1 and m >> padre[v] & 1 for v in range(1, n)):
            continue                             # v y su padre estan los dos
        mejor = max(mejor, sum(w[v] for v in range(n) if m >> v & 1))
    return mejor


def es_independiente(padre, S):
    S = set(S)
    return not any(v in S and padre[v] in S for v in range(1, len(padre)))


# ----------------------------------------------------------------------------
# El goloso
# ----------------------------------------------------------------------------

def goloso(padre, w, desempate=None):
    """Toma el vertice de mayor peso, borra a sus vecinos y repite.

    Es lo mismo que recorrer los vertices de mayor a menor peso y quedarse con los que
    no estan borrados. Ordenar es O(n log n); cada vertice tomado marca a sus vecinos
    y la suma de los grados es 2(n - 1), asi que lo demas es O(n). Espacio O(n).
    `desempate[v]` decide entre pesos iguales (por omision, el indice menor)."""
    n = len(padre)
    vec = vecinos_de(padre)
    clave = (lambda v: (-w[v], v)) if desempate is None else (lambda v: (-w[v], desempate[v]))
    borrado, S = [False] * n, []
    for v in sorted(range(n), key=clave):
        if not borrado[v]:
            S.append(v)
            borrado[v] = True
            for u in vec[v]:
                borrado[u] = True
    return S


def goloso_ingenuo(padre, w):
    """El enunciado al pie de la letra, O(n^2): buscar el maximo entre los que quedan,
    borrarlo con sus vecinos y repetir. Sirve para comprobar `goloso`."""
    vec = vecinos_de(padre)
    quedan, S = set(range(len(padre))), []
    while quedan:
        v = min(quedan, key=lambda u: (-w[u], u))
        S.append(v)
        quedan -= {v, *vec[v]}
    return S


def peso(S, w):
    return sum(w[v] for v in S)


# ----------------------------------------------------------------------------
# (a) El sistema de independencia y el Teorema 2
# ----------------------------------------------------------------------------

def independientes(padre):
    n = len(padre)
    return [frozenset(c) for r in range(n + 1)
            for c in itertools.combinations(range(n), r) if es_independiente(padre, c)]


def violacion_I3(padre):
    """A, B independientes con |A| < |B| y ningun e de B \\ A que se pueda agregar a A."""
    ind = independientes(padre)
    conjunto = set(ind)
    for A in ind:
        for B in ind:
            if len(A) < len(B) and all(A | {e} not in conjunto for e in B - A):
                return A, B
    return None


def pesos_teorema_2(n, A, B):
    """w = a + 2 en A, a + 1 en B \\ A, 0 en el resto (a = |A|)."""
    a = len(A)
    return [a + 2 if v in A else (a + 1 if v in B else 0) for v in range(n)]


# ----------------------------------------------------------------------------
# (b) y (c) Estrellas y baterias
# ----------------------------------------------------------------------------

def estrella(k, centro, hoja):
    """Un centro de peso `centro` con k hojas de peso `hoja`."""
    return [-1] + [0] * k, [centro] + [hoja] * k


def forma(nombre, n, rng):
    if nombre == "azar":
        return [-1] + [rng.randrange(i) for i in range(1, n)]
    if nombre == "camino":
        return [-1] + list(range(n - 1))
    if nombre == "estrella":
        return [-1] + [0] * (n - 1)
    padre = [-1]                                 # altura 2: cuelga de 0 o de un hijo de 0
    for i in range(1, n):
        padre.append(rng.choice([0] + [j for j in range(1, i) if padre[j] == 0]))
    return padre


def baterias(resolver, semilla=11, por_bateria=100):
    """Cuantas veces `resolver(padre, w)` se aparta del optimo, por forma y por pesos."""
    rng, fallos = random.Random(semilla), {}
    for nombre in ["azar", "camino", "estrella", "altura 2"]:
        for pesos in ["unos", "al azar"]:
            mal = 0
            for _ in range(por_bateria):
                n = rng.randint(1, 10)
                p = forma(nombre, n, rng)
                ws = [1] * n if pesos == "unos" else [rng.randint(1, 9) for _ in range(n)]
                mal += resolver(p, ws) != fuerza_bruta(p, ws)
            fallos[(nombre, pesos)] = mal
    return fallos


def tabla(titulo, columnas):
    print(titulo)
    print(f"    {'bateria':>9} {'pesos':>8} " + " ".join(f"{c:>12}" for c in columnas[0]))
    for clave in columnas[1][0]:
        print(f"    {clave[0]:>9} {clave[1]:>8} "
              + " ".join(f"{d[clave]:>12}" for d in columnas[1]))


# ----------------------------------------------------------------------------
# Pruebas
# ----------------------------------------------------------------------------

def prueba_goloso():
    print("El goloso rapido contra el enunciado al pie de la letra, y contra la DP")
    rng = random.Random(1)
    for _ in range(1000):
        n = rng.randint(1, 12)
        p = forma(rng.choice(["azar", "camino", "estrella", "altura 2"]), n, rng)
        w = [rng.randint(1, 9) for _ in range(n)]
        S = goloso(p, w)
        assert sorted(S) == sorted(goloso_ingenuo(p, w))       # es el mismo algoritmo
        assert es_independiente(p, S)                          # y devuelve un factible
        assert peso(S, w) <= dp(p, w)[0] == fuerza_bruta(p, w)  # nunca pasa al optimo
        v, D = dp(p, w)
        assert es_independiente(p, D) and peso(D, w) == v      # la DP reconstruye bien
    print("    1000 arboles: mismo algoritmo, independiente, <= optimo; DP == fuerza bruta")


def prueba_a():
    print("\n(a) Camino de tres vertices 0 - 1 - 2")
    padre = [-1, 0, 1]
    ind = sorted(sorted(c) for c in independientes(padre))
    print("    independientes:", ind)
    A, B = violacion_I3(padre)
    print(f"    (I3) falla con A = {sorted(A)} y B = {sorted(B)}")
    for e in sorted(B - A):
        print(f"      A + vertice {e}: independiente = {es_independiente(padre, A | {e})}")
    w = pesos_teorema_2(3, A, B)
    print(f"    pesos del Teorema 2: {w}")
    S = goloso(padre, w)
    print(f"    goloso: {sorted(S)} con peso {peso(S, w)}")
    tom, no = tom_no(padre, w)
    v, D = dp(padre, w)
    print(f"    recurrencia: tom = {tom}, no = {no}")
    print(f"    recurrencia: respuesta max(tom[0], no[0]) = {v}, conjunto {sorted(D)}")
    assert (peso(S, w), v) == (3, 4)


def prueba_b():
    print("\n(b) Estrellas: centro de peso c, k hojas de peso h")
    print(f"    {'centro':>7} {'hoja':>5} {'k':>6} {'goloso':>8} {'optimo':>8} {'fraccion':>9}")
    for centro, hoja in [(2, 1), (1001, 1000)]:
        for k in (2, 5, 10, 100, 1000):
            p, w = estrella(k, centro, hoja)
            g, opt = peso(goloso(p, w), w), dp(p, w)[0]
            assert g == centro and opt == max(centro, k * hoja)
            print(f"    {centro:>7} {hoja:>5} {k:>6} {g:>8} {opt:>8} {g / opt:>9.4f}")


def prueba_c():
    print("\n(c) Las ocho baterias (100 arboles de hasta 10 vertices cada una)")
    g = baterias(lambda p, w: peso(goloso(p, w), w))
    e = baterias(dp_con_error)
    tabla("    fallos sobre 100:", (["goloso", "DP con error"], [g, e]))

    # un desempate distinto: el centro de la estrella y el medio del camino al final
    inv = baterias(lambda p, w: peso(goloso(p, w, desempate=[-v for v in range(len(p))]), w))
    print("\n    goloso con el desempate al reves (indice mayor primero), pesos 'unos':")
    for k in ("azar", "camino", "estrella", "altura 2"):
        print(f"      {k:>9}: {inv[(k, 'unos')]:>3} fallos (con indice menor: {g[(k, 'unos')]})")

    # por que las estrellas: falla exactamente cuando el centro se toma primero
    # y las hojas suman mas que el
    rng = random.Random(7)
    for _ in range(2000):
        k = rng.randint(1, 8)
        w = [rng.randint(1, 9) for _ in range(k + 1)]
        p = [-1] + [0] * k
        centro_primero = goloso(p, w)[0] == 0
        falla = peso(goloso(p, w), w) < dp(p, w)[0]
        assert falla == (centro_primero and sum(w[1:]) > w[0])
    print("\n    estrellas al azar: el goloso falla <=> toma primero el centro y las hojas suman mas")
    print("    camino con pesos 5, 1, 1, 5 (donde falla la DP con error):",
          f"DP {dp([-1, 0, 1, 2], [5, 1, 1, 5])[0]}, DP con error",
          f"{dp_con_error([-1, 0, 1, 2], [5, 1, 1, 5])}, goloso",
          f"{peso(goloso([-1, 0, 1, 2], [5, 1, 1, 5]), [5, 1, 1, 5])}")


def prueba_costo():
    print("\nCosto: goloso O(n log n), DP O(n)")
    rng = random.Random(3)
    print(f"    {'n':>8} {'goloso (s)':>11} {'DP (s)':>8}")
    for n in (10 ** 4, 10 ** 5, 10 ** 6):
        p = [-1] + [rng.randrange(max(0, i - 4), i) for i in range(1, n)]
        w = [rng.randint(1, 9) for _ in range(n)]
        t0 = time.perf_counter()
        goloso(p, w)
        t1 = time.perf_counter()
        dp(p, w)
        t2 = time.perf_counter()
        print(f"    {n:>8} {t1 - t0:>11.2f} {t2 - t1:>8.2f}")
    camino = [-1] + list(range(2999))             # profundidad 3000: la recursion no llega
    print("    camino de 3000 vertices, DP iterativa:", dp(camino, [1] * 3000)[0])


if __name__ == "__main__":
    prueba_goloso()
    prueba_a()
    prueba_b()
    prueba_c()
    prueba_costo()
