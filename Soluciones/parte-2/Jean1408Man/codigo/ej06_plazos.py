"""Ejercicio 6: tareas con duraciones y plazos. Oráculo, no-matroide, pesos que rompen
el goloso y el caso de duraciones iguales.

* factible(S, t, d): ordena S por plazo y comprueba que cada tarea termine a tiempo.
  O(|S| log |S|). Se compara con la fuerza bruta sobre todas las permutaciones.
* menor_contraejemplo(): la instancia de tres tareas, con números lo más chicos
  posible, donde falla el intercambio (I3).
* pesos_teorema_2(A, B): los pesos a+2 / a+1 / 0 y el goloso que falla con ellos.
* Duraciones iguales t: S es factible si y solo si lo es con tareas unitarias y plazos
  floor(d_i / t). Se comprueba exhaustivamente, y también que es un matroide.
* oraculo_con_error: ordena por duración en vez de por plazo; rechaza conjuntos factibles.

Uso:  python3 ej06_plazos.py
"""
import itertools
import random


def a_tiempo(orden, t, d):
    """¿Termina cada tarea de `orden`, atendidas una tras otra desde 0, antes de su plazo?"""
    fin = 0
    for i in orden:
        fin += t[i]
        if fin > d[i]:
            return False
    return True


def factible(S, t, d):
    """Oráculo: el plazo más cercano primero. Costo O(|S| log |S|)."""
    return a_tiempo(sorted(S, key=lambda i: d[i]), t, d)


def factible_fb(S, t, d):
    return any(a_tiempo(p, t, d) for p in itertools.permutations(S))


def oraculo_con_error(S, t, d):
    """Error plantado: la más corta primero."""
    return a_tiempo(sorted(S, key=lambda i: t[i]), t, d)


def independientes(n, t, d, oraculo=factible):
    return {frozenset(S) for r in range(n + 1) for S in itertools.combinations(range(n), r)
            if oraculo(S, t, d)}


def falla_intercambio(I):
    """Un par (A, B) de independientes con |A| < |B| que no se puede extender, o None."""
    for A in sorted(I, key=len):
        for B in I:
            if len(A) < len(B) and not any(A | {e} in I for e in B - A):
                return A, B
    return None


def es_sistema(I):
    return frozenset() in I and all(X - {x} in I for X in I for x in X)


def goloso(E, w, independiente):
    S = []
    for e in sorted(E, key=lambda e: -w[e]):
        if independiente(S + [e]):
            S.append(e)
    return S


def pesos_teorema_2(n, A, B):
    a = len(A)
    return [a + 2 if e in A else a + 1 if e in B else 0 for e in range(n)]


def menor_contraejemplo(cota=4):
    """Busca entre todas las instancias de 3 tareas con t, d en 1..cota la de menor
    suma de números que no es matroide."""
    mejores = []
    for t in itertools.product(range(1, cota + 1), repeat=3):
        for d in itertools.product(range(1, cota + 1), repeat=3):
            I = independientes(3, t, d)
            par = falla_intercambio(I)
            if par:
                mejores.append((sum(t) + sum(d), t, d, par))
    mejores.sort(key=lambda m: (m[0], m[1], m[2]))
    return mejores


def probar(rng):
    # 1. El oráculo coincide con la fuerza bruta.
    for _ in range(3000):
        n = rng.randint(1, 6)
        t = [rng.randint(1, 4) for _ in range(n)]
        d = [rng.randint(1, 12) for _ in range(n)]
        for r in range(n + 1):
            for S in itertools.combinations(range(n), r):
                assert factible(S, t, d) == factible_fb(S, t, d)
    # 2. Con dos tareas siempre es matroide (hacen falta tres para romperlo).
    for t in itertools.product(range(1, 5), repeat=2):
        for d in itertools.product(range(1, 9), repeat=2):
            I = independientes(2, t, d)
            assert es_sistema(I) and falla_intercambio(I) is None
    # 3. En cada instancia no matroide de 3 tareas (t, d <= 4), los pesos del Teorema 2
    #    hacen fallar al goloso.
    for _, t, d, (A, B) in menor_contraejemplo():
        I = independientes(3, t, d)
        w = pesos_teorema_2(3, A, B)
        g = goloso(range(3), w, lambda S: factible(S, t, d))
        assert sum(w[e] for e in g) < max(sum(w[e] for e in X) for X in I)


def duraciones_iguales(n_max=4, t_max=3):
    """Comprueba, para todas las instancias con n <= n_max tareas de duración t <= t_max y
    plazos 1..n*t, que la factibilidad coincide con la de tareas unitarias con plazos
    floor(d/t) y que los factibles forman un matroide. Devuelve el número de instancias."""
    total = 0
    for n in range(1, n_max + 1):
        for tt in range(1, t_max + 1):
            t = [tt] * n
            for d in itertools.product(range(1, n * tt + 1), repeat=n):
                du = [x // tt for x in d]
                I = independientes(n, t, d)
                assert I == independientes(n, [1] * n, du)
                assert es_sistema(I) and falla_intercambio(I) is None
                total += 1
    return total


def fraccion_no_matroide(rng, n=4, reps=3000):
    malos = 0
    for _ in range(reps):
        t = [rng.randint(1, 3) for _ in range(n)]
        d = [rng.randint(1, 3 * n) for _ in range(n)]
        malos += falla_intercambio(independientes(n, t, d)) is not None
    return malos / reps


if __name__ == "__main__":
    rng = random.Random(6)
    probar(rng)
    print("pruebas: todas pasan (oráculo = fuerza bruta en 3000 instancias; 2 tareas siempre "
          "matroide; Teorema 2 falla en cada no matroide de 3 tareas)\n")

    lista = menor_contraejemplo()
    print(f"instancias de 3 tareas con t, d en 1..4 que no son matroide: {len(lista)} de {4 ** 6}")
    _, t, d, (A, B) = lista[0]
    nombres = "xyz"
    print(f"la de números más chicos: t = {list(t)}, d = {list(d)}")
    print(f"  A = {{{', '.join(nombres[e] for e in sorted(A))}}}, "
          f"B = {{{', '.join(nombres[e] for e in sorted(B))}}}")
    for e in sorted(B - A):
        S = sorted(A | {e})
        print(f"  A + {nombres[e]}: duración total {sum(t[i] for i in S)}, plazo mayor "
              f"{max(d[i] for i in S)}, factible: {factible(S, t, d)}")
    w = pesos_teorema_2(3, A, B)
    g = goloso(range(3), w, lambda S: factible(S, t, d))
    I = independientes(3, t, d)
    opt = max(I, key=lambda X: sum(w[e] for e in X))
    print(f"  pesos del Teorema 2: {dict(zip(nombres, w))}")
    print(f"  goloso toma {{{', '.join(nombres[e] for e in g)}}} con peso {sum(w[e] for e in g)};"
          f" óptimo {{{', '.join(nombres[e] for e in sorted(opt))}}} con peso "
          f"{sum(w[e] for e in opt)}")
    print(f"  penalización: goloso paga {sum(w) - sum(w[e] for e in g)}, "
          f"óptimo paga {sum(w) - sum(w[e] for e in opt)}\n")

    print(f"fracción de instancias al azar de 4 tareas (t en 1..3) que no son matroide: "
          f"{fraccion_no_matroide(rng):.3f}\n")

    total = duraciones_iguales()
    print(f"duraciones iguales: {total} instancias (n <= 4, t <= 3, todos los plazos 1..nt):")
    print("  factibilidad = la de tareas unitarias con plazos floor(d/t), y siempre matroide\n")

    # Error plantado: el contraejemplo más chico.
    for n in range(1, 4):
        hallado = None
        for t in itertools.product(range(1, 4), repeat=n):
            if len(set(t)) < n:         # duraciones distintas: sin empates que oculten el orden
                continue
            for d in itertools.product(range(1, 7), repeat=n):
                for S in [tuple(range(n))]:
                    if factible(S, t, d) != oraculo_con_error(S, t, d):
                        hallado = (t, d)
                        break
                if hallado:
                    break
            if hallado:
                break
        if hallado:
            t, d = hallado
            print(f"error plantado (la más corta primero, duraciones distintas): falla con n = {n}, t = {list(t)}, "
                  f"d = {list(d)}")
            print(f"  más corta primero: {oraculo_con_error(range(n), t, d)}; "
                  f"plazo más cercano: {factible(range(n), t, d)}")
            break
