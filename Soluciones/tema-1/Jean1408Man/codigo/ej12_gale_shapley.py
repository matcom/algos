"""Ejercicio 12: Gale-Shapley con listas incompletas.

Cada proponente lista solo algunos receptores (prefiere quedarse solo antes que con uno
que no listó). Los receptores pueden tener listas completas o, en general, también
incompletas: el código acepta los dos casos.

* gale_shapley(pref_a, pref_b, orden): la adaptación. Devuelve (M, propuestas).
* bloqueantes(M, ...): las parejas bloqueantes según la definición adaptada.
* estables(...): todos los emparejamientos estables, por fuerza bruta (n chico).
* adaptacion_perezosa(...): completar las listas con los no listados al final, correr el
  Gale-Shapley clásico y borrar las parejas inaceptables. No es estable.

Uso:  python3 ej12_gale_shapley.py
"""
import itertools
import random
from collections import deque


def gale_shapley(pref_a, pref_b, orden="cola", semilla=0):
    na, nb = len(pref_a), len(pref_b)
    rango = [{a: k for k, a in enumerate(pref_b[b])} for b in range(nb)]
    siguiente = [0] * na
    pareja_de_b = [None] * nb
    libres = deque(range(na))
    azar = random.Random(semilla)
    propuestas = 0
    while libres:
        if orden == "cola":
            a = libres.popleft()
        elif orden == "pila":
            a = libres.pop()
        else:
            k = azar.randrange(len(libres))
            libres[k], libres[-1] = libres[-1], libres[k]
            a = libres.pop()
        if siguiente[a] == len(pref_a[a]):    # agotó su lista: se queda solo para siempre
            continue
        b = pref_a[a][siguiente[a]]
        siguiente[a] += 1
        propuestas += 1
        if a not in rango[b]:                 # b no listó a a: rechazo
            libres.append(a)
        elif pareja_de_b[b] is None:
            pareja_de_b[b] = a
        elif rango[b][a] < rango[b][pareja_de_b[b]]:
            libres.append(pareja_de_b[b])
            pareja_de_b[b] = a
        else:
            libres.append(a)
    M = {a: b for b, a in enumerate(pareja_de_b) if a is not None}
    return M, propuestas


def prefiere(lista, x, y):
    """¿La lista prefiere x a y? y = None significa quedarse solo."""
    if x not in lista:
        return False
    return y is None or lista.index(x) < lista.index(y)


def bloqueantes(M, pref_a, pref_b):
    """Pares (a, b) que se aceptan mutuamente, no están juntos, y cada uno está solo o
    prefiere al otro antes que a su pareja. También devuelve parejas inaceptables de M."""
    pareja_de_b = {b: a for a, b in M.items()}
    inaceptables = [(a, b) for a, b in M.items() if b not in pref_a[a] or a not in pref_b[b]]
    bl = [(a, b) for a in range(len(pref_a)) for b in pref_a[a]
          if M.get(a) != b and prefiere(pref_a[a], b, M.get(a))
          and prefiere(pref_b[b], a, pareja_de_b.get(b))]
    return inaceptables + bl


def estables(pref_a, pref_b):
    """Todos los emparejamientos estables (fuerza bruta sobre emparejamientos aceptables)."""
    na, nb = len(pref_a), len(pref_b)
    aceptables = [(a, b) for a in range(na) for b in pref_a[a] if a in pref_b[b]]
    res = []

    def rec(k, usados_a, usados_b, M):
        if k == len(aceptables):
            if not bloqueantes(M, pref_a, pref_b):
                res.append(dict(M))
            return
        rec(k + 1, usados_a, usados_b, M)
        a, b = aceptables[k]
        if a not in usados_a and b not in usados_b:
            M[a] = b
            rec(k + 1, usados_a | {a}, usados_b | {b}, M)
            del M[a]

    rec(0, frozenset(), frozenset(), {})
    return res


def adaptacion_perezosa(pref_a, pref_b):
    """Completar listas, correr el clásico y borrar lo inaceptable (incorrecto)."""
    na, nb = len(pref_a), len(pref_b)
    comp_a = [p + [b for b in range(nb) if b not in p] for p in pref_a]
    comp_b = [p + [a for a in range(na) if a not in p] for p in pref_b]
    M, _ = gale_shapley(comp_a, comp_b)
    return {a: b for a, b in M.items() if b in pref_a[a] and a in pref_b[b]}


def instancia(na, nb, rng, receptores_completos=True, p=0.5):
    pref_a = []
    for _ in range(na):
        lista = [b for b in range(nb) if rng.random() < p]
        rng.shuffle(lista)
        pref_a.append(lista)
    pref_b = []
    for _ in range(nb):
        lista = list(range(na)) if receptores_completos else [a for a in range(na) if rng.random() < p]
        rng.shuffle(lista)
        pref_b.append(lista)
    return pref_a, pref_b


def probar(rng):
    for _ in range(3000):
        na, nb = rng.randint(1, 6), rng.randint(1, 6)
        completos = rng.random() < 0.5
        pa, pb = instancia(na, nb, rng, completos, rng.choice([0.2, 0.5, 0.8, 1.0]))
        L = sum(len(l) for l in pa)
        todos = estables(pa, pb)
        assert todos, "toda instancia con listas incompletas tiene un estable"
        emparejados = {frozenset(M) for M in todos}
        receptores = {frozenset(M.values()) for M in todos}
        assert len(emparejados) == 1 and len(receptores) == 1   # mismos agentes emparejados
        for orden in ("cola", "pila", "azar"):
            M, prop = gale_shapley(pa, pb, orden, rng.randrange(10 ** 6))
            assert not bloqueantes(M, pa, pb)
            assert prop <= L                                     # el potencial
            assert all(M[a] in pa[a] for a in M)                 # nadie con un no listado
            # óptimo para los proponentes: cada a obtiene su mejor pareja estable
            for a in range(na):
                mejores = [S.get(a) for S in todos]
                ranking = lambda b: pa[a].index(b) if b is not None else len(pa[a])
                assert ranking(M.get(a)) == min(ranking(b) for b in mejores)


def tasa_perezosa(rng, casos=4000):
    fallos = 0
    ejemplo = None
    for _ in range(casos):
        pa, pb = instancia(4, 4, rng, receptores_completos=True, p=0.5)
        M = adaptacion_perezosa(pa, pb)
        if bloqueantes(M, pa, pb):
            fallos += 1
            if ejemplo is None or sum(map(len, pa)) < sum(map(len, ejemplo[0])):
                ejemplo = (pa, pb, M)
    return 100 * fallos / casos, ejemplo


def menor_contraejemplo():
    """El contraejemplo de la adaptación perezosa con menos agentes y listas más cortas."""
    for na, nb in [(1, 1), (2, 1), (1, 2), (2, 2), (3, 2), (2, 3), (3, 3)]:
        mejores = None
        listas_a = []
        for r in range(nb + 1):
            for sub in itertools.combinations(range(nb), r):
                listas_a += [list(q) for q in itertools.permutations(sub)]
        listas_b = [list(q) for q in itertools.permutations(range(na))]
        for pa in itertools.product(listas_a, repeat=na):
            for pb in itertools.product(listas_b, repeat=nb):
                pa_l, pb_l = [list(x) for x in pa], [list(x) for x in pb]
                M = adaptacion_perezosa(pa_l, pb_l)
                if bloqueantes(M, pa_l, pb_l):
                    tam = sum(map(len, pa_l))
                    if mejores is None or tam < mejores[0]:
                        mejores = (tam, pa_l, pb_l, M)
        if mejores:
            return mejores[1:]


def nombre(lista, letra):
    return " > ".join(f"{letra}{x + 1}" for x in lista) or "(nadie)"


if __name__ == "__main__":
    rng = random.Random(12)
    probar(rng)
    print("pruebas: todas pasan (3000 instancias, 3 órdenes, contra todos los estables)\n")

    pa = [[0, 1], [0], [1, 2], [2]]
    pb = [[1, 0, 2, 3], [0, 2, 1, 3], [3, 2, 0, 1]]
    M, prop = gale_shapley(pa, pb)
    print("Instancia de ejemplo (receptores con listas completas)")
    for a, l in enumerate(pa):
        print(f"  a{a + 1}: {nombre(l, 'b')}")
    for b, l in enumerate(pb):
        print(f"  b{b + 1}: {nombre(l, 'a')}")
    print(f"  resultado: {sorted((f'a{a + 1}', f'b{b + 1}') for a, b in M.items())}, "
          f"solos: {[f'a{a + 1}' for a in range(len(pa)) if a not in M]}; "
          f"{prop} propuestas (cota L = {sum(map(len, pa))})\n")

    tasa, _ = tasa_perezosa(rng)
    print(f"adaptación perezosa (completar, correr el clásico, borrar): inestable en el "
          f"{tasa:.1f}% de 4000 instancias de 4 x 4")
    pa, pb, M = menor_contraejemplo()
    print("contraejemplo mínimo:")
    for a, l in enumerate(pa):
        print(f"  a{a + 1}: {nombre(l, 'b')}")
    for b, l in enumerate(pb):
        print(f"  b{b + 1}: {nombre(l, 'a')}")
    print(f"  perezosa: {sorted((f'a{a + 1}', f'b{b + 1}') for a, b in M.items())}; "
          f"bloqueantes: {[(f'a{a + 1}', f'b{b + 1}') for a, b in bloqueantes(M, pa, pb)]}")
    M2, _ = gale_shapley(pa, pb)
    print(f"  adaptada:  {sorted((f'a{a + 1}', f'b{b + 1}') for a, b in M2.items())}; "
          f"bloqueantes: {bloqueantes(M2, pa, pb)}")
