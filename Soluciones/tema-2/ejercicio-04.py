"""
ejercicio-04: intervalos que no se solapan, matroides y programacion dinamica
============================================================================

Implementa lo que pide el ejercicio 4

Un intervalo es una tupla (s, f, w): empieza en s, termina en f (semiabierto
[s, f), con s < f) y pesa w >= 0. Dos intervalos se solapan si a.s < b.f y
b.s < a.f; si uno termina justo donde empieza el otro NO se solapan.

  (a) `es_independiente` y `violacion_I3`: se cumplen I1 e I2, y I3 falla.
  (b) `pesos_teorema_2`: los pesos que construye la demostracion del Teorema 2
      del capitulo 10 sobre el par (A, B) que rompe I3.
  (c) `goloso_por_peso` y `goloso_por_fin`, con una instancia donde falla cada uno.
  (d) `dp_pesos`: la programacion dinamica O(n log n), con reconstruccion.

"""

import itertools
import random
from bisect import bisect_right


# ----------------------------------------------------------------------------
# (a) Sistema de independencia
# ----------------------------------------------------------------------------

def solapan(a, b):
    """[s, f) y [s', f') se solapan si y solo si s < f' y s' < f."""
    return a[0] < b[1] and b[0] < a[1]


def es_independiente(conjunto):
    """Oraculo del capitulo 10: ningun par se solapa. Cuesta O(k^2)."""
    return all(not solapan(a, b) for a, b in itertools.combinations(conjunto, 2))


def independientes(intervalos):
    """Todos los independientes, como conjuntos de posiciones (fuerza bruta)."""
    n = len(intervalos)
    return [frozenset(c) for r in range(n + 1)
            for c in itertools.combinations(range(n), r)
            if es_independiente([intervalos[i] for i in c])]


def cumple_I1_I2(intervalos):
    ind = set(independientes(intervalos))
    i1 = frozenset() in ind
    i2 = all(frozenset(sub) in ind
             for B in ind for r in range(len(B))
             for sub in itertools.combinations(sorted(B), r))
    return i1, i2


def violacion_I3(intervalos):
    """Busca A, B independientes con |A| < |B| donde ningun e de B \\ A se puede
    agregar a A. Si existe, el sistema no es un matroide."""
    ind = independientes(intervalos)
    for A in ind:
        for B in ind:
            if len(A) < len(B) and all(frozenset(A | {e}) not in set(ind) for e in B - A):
                return A, B
    return None


# ----------------------------------------------------------------------------
# (b) Los pesos de la demostracion del Teorema 2 (capitulo 10, seccion 6)
# ----------------------------------------------------------------------------

def pesos_teorema_2(intervalos, A, B):
    """w(e) = a + 2 en A, a + 1 en B \\ A, 0 en el resto. Devuelve los intervalos
    con esos pesos."""
    a = len(A)
    nuevos = []
    for i, (s, f, _) in enumerate(intervalos):
        w = a + 2 if i in A else (a + 1 if i in B else 0)
        nuevos.append((s, f, w))
    return nuevos


# ----------------------------------------------------------------------------
# (c) Dos golosos
# ----------------------------------------------------------------------------

def peso_total(conjunto):
    return sum(w for _, _, w in conjunto)


def goloso_por_peso(intervalos):
    """El goloso del capitulo 10: de mayor a menor peso, si sigue independiente."""
    S = []
    for iv in sorted(intervalos, key=lambda iv: -iv[2]):
        if es_independiente(S + [iv]):
            S.append(iv)
    return S


def goloso_por_fin(intervalos):
    """El del ejercicio 6 del capitulo 9: el que termina primero, descartando
    los que se solapan con el. Ignora los pesos."""
    S, ultimo_fin = [], float("-inf")
    for s, f, w in sorted(intervalos, key=lambda iv: iv[1]):
        if s >= ultimo_fin:
            S.append((s, f, w))
            ultimo_fin = f
    return S


# ----------------------------------------------------------------------------
# (d) Programacion dinamica
# ----------------------------------------------------------------------------

def dp_pesos(intervalos):
    """Intervalos con pesos: peso maximo de un conjunto sin solapes.

    Se ordenan por f (no decreciente). Con la numeracion 1..n, para el intervalo j
    sea p(j) el mayor i < j con f_i <= s_j (0 si no hay). El estado es
        OPT(j) = peso maximo de un independiente entre los primeros j,
        OPT(0) = 0,
        OPT(j) = max(OPT(j - 1),  w_j + OPT(p(j))).
    Devuelve (valor, elegidos). Tiempo O(n log n), espacio O(n).
    """
    for s, f, w in intervalos:
        assert s < f and w >= 0, "intervalos [s, f) con s < f y peso >= 0"
    orden = sorted(intervalos, key=lambda iv: iv[1])
    n = len(orden)
    fines = [f for _, f, _ in orden]

    # p[j] = cuantos de los primeros j - 1 terminan a tiempo para ir antes del j.
    # Como `fines` esta ordenado, esos son justo los primeros p[j]: bisecta.
    p = [0] * (n + 1)
    for j in range(1, n + 1):
        p[j] = bisect_right(fines, orden[j - 1][0], 0, j - 1)

    opt = [0] * (n + 1)
    for j in range(1, n + 1):                       # iterativo: sin recursion
        opt[j] = max(opt[j - 1], orden[j - 1][2] + opt[p[j]])

    elegidos, j = [], n                             # reconstruccion hacia atras
    while j > 0:
        if orden[j - 1][2] + opt[p[j]] > opt[j - 1]:
            elegidos.append(orden[j - 1])
            j = p[j]
        else:
            j -= 1
    elegidos.reverse()
    return opt[n], elegidos


def optimo_bruto(intervalos):
    """Oraculo: el mayor peso entre todos los independientes (2^n subconjuntos)."""
    return max(peso_total([intervalos[i] for i in c])
               for r in range(len(intervalos) + 1)
               for c in itertools.combinations(range(len(intervalos)), r)
               if es_independiente([intervalos[i] for i in c]))


def aleatorios(rng, n, tope=20, pesos=True):
    out = []
    for _ in range(n):
        s = rng.randrange(tope)
        f = s + rng.randrange(1, 8)
        out.append((s, f, rng.randrange(1, 10) if pesos else 1))
    return out


# ----------------------------------------------------------------------------
# Pruebas
# ----------------------------------------------------------------------------

def prueba_a():
    print("(a) I1, I2 e I3 en el ejemplo A = {[0,10)}, B = {[1,2), [3,4)}")
    ivs = [(0, 10, 1), (1, 2, 1), (3, 4, 1)]
    print("    I1, I2:", cumple_I1_I2(ivs))
    A, B = violacion_I3(ivs)
    print(f"    I3 falla: A = {sorted(A)}, B = {sorted(B)}")
    rng = random.Random(1)
    for _ in range(200):                           # I1 e I2 siempre, en cualquier instancia
        assert cumple_I1_I2(aleatorios(rng, 6)) == (True, True)
    print("    200 instancias aleatorias de 6 intervalos: I1 e I2 siempre")


def prueba_b():
    print("\n(b) Pesos del Teorema 2 sobre el mismo par (A, B)")
    ivs = [(0, 10, 1), (1, 2, 1), (3, 4, 1)]
    A, B = violacion_I3(ivs)
    pesados = pesos_teorema_2(ivs, A, B)
    print("    pesos:", [w for _, _, w in pesados])
    print(f"    goloso por peso: {peso_total(goloso_por_peso(pesados))}   "
          f"optimo: {optimo_bruto(pesados)}")
    unit = ivs                                      # todos con peso 1
    print(f"    con peso 1 y el orden de f: {len(goloso_por_fin(unit))} intervalos, "
          f"optimo {optimo_bruto(unit)}")
    print(f"    con peso 1 y el orden de la entrada (el largo primero): "
          f"{len(goloso_por_peso(unit))} intervalos")


def prueba_c():
    print("\n(c) Una instancia donde falla cada goloso")
    falla_peso = [(0, 10, 3), (1, 2, 2), (3, 4, 2)]
    print(f"    por peso:  goloso {peso_total(goloso_por_peso(falla_peso))}, "
          f"optimo {dp_pesos(falla_peso)[0]}   en {falla_peso}")
    falla_fin = [(0, 2, 1), (1, 10, 10)]
    print(f"    por fin:   goloso {peso_total(goloso_por_fin(falla_fin))}, "
          f"optimo {dp_pesos(falla_fin)[0]}   en {falla_fin}")


def prueba_d():
    print("\n(d) La programacion dinamica contra la fuerza bruta")
    rng = random.Random(2)
    malos_peso = malos_fin = 0
    R = 500
    for _ in range(R):
        ivs = aleatorios(rng, rng.randrange(1, 11))
        valor, elegidos = dp_pesos(ivs)
        assert valor == optimo_bruto(ivs)           # es el optimo
        assert es_independiente(elegidos)           # lo reconstruido es factible
        assert peso_total(elegidos) == valor        # y pesa lo que dice la tabla
        malos_peso += peso_total(goloso_por_peso(ivs)) < valor
        malos_fin += peso_total(goloso_por_fin(ivs)) < valor
    print(f"    {R} instancias con pesos: la DP siempre igual al optimo")
    print(f"    el goloso por peso fallo en {malos_peso}, el de fin en {malos_fin}")

    for _ in range(R):                              # sin pesos: la DP y el goloso coinciden
        ivs = aleatorios(rng, rng.randrange(1, 11), pesos=False)
        assert dp_pesos(ivs)[0] == len(goloso_por_fin(ivs)) == optimo_bruto(ivs)
    print(f"    {R} instancias con peso 1: DP == goloso por fin == optimo")

    toca = [(0, 3, 5), (3, 6, 5), (6, 9, 5)]        # [0,3) y [3,6) no se solapan
    assert dp_pesos(toca)[0] == 15
    print("    intervalos que se tocan en un extremo no se solapan: 3 de 3")


def prueba_costo():
    import time
    print("\nTiempo de dp_pesos (O(n log n))")
    rng = random.Random(3)
    print(f"{'n':>9} {'segundos':>9}")
    for n in (10 ** 4, 10 ** 5, 10 ** 6):
        ivs = aleatorios(rng, n, tope=10 ** 6)
        t0 = time.perf_counter()
        dp_pesos(ivs)
        print(f"{n:>9} {time.perf_counter() - t0:>9.2f}")


if __name__ == "__main__":
    prueba_a()
    prueba_b()
    prueba_c()
    prueba_d()
    prueba_costo()
