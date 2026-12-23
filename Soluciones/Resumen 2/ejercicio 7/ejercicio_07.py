"""Ejercicio 7 del resumen de la Parte II: el goloso "toma el más pesado y borra a sus vecinos"
para el conjunto independiente de peso máximo en un árbol.

Convenciones del capítulo 11: un árbol enraizado en 0 es la lista `padre` con padre[0] = -1 y
padre[i] < i; los pesos son una lista `w` de enteros positivos.  Todo lo que ejercicio-07.md afirma
sale de una ejecución de este módulo o de test_ejercicio_07.py.  `python ejercicio_07.py` escribe el
informe con todas las cuentas.

Las funciones fuerza_bruta, un_valor, conjunto_independiente, reconstruir, dp_con_error, forma y la
generación de baterías son las del capítulo 11 (§2, §3, §5), copiadas sin cambios de comportamiento,
para poder medir el goloso sobre exactamente los mismos árboles que el libro.
"""
from __future__ import annotations

import heapq
import itertools
import random
from fractions import Fraction
from functools import lru_cache


# --------------------------------------------------------------------------- #
# Árboles
# --------------------------------------------------------------------------- #
def hijos_de(padre):
    hijos = [[] for _ in padre]
    for v in range(1, len(padre)):
        hijos[padre[v]].append(v)
    return hijos


def adyacencias(padre):
    """Listas de vecinos del árbol (sin orientar)."""
    adj = [[] for _ in padre]
    for v in range(1, len(padre)):
        adj[v].append(padre[v])
        adj[padre[v]].append(v)
    return adj


def grado_maximo(adj):
    return max((len(a) for a in adj), default=0)


def arbol_al_azar(n, rng):
    """padre[0] = -1 y padre[i] < i para i > 0 (capítulo 11, §2)."""
    return [-1] + [rng.randrange(max(0, i - 4), i) for i in range(1, n)]


def forma(nombre, n, rng):
    """Las cuatro formas de árbol de las baterías del capítulo 11, §3."""
    if nombre == "azar":
        return [-1] + [rng.randrange(i) for i in range(1, n)]
    if nombre == "camino":
        return [-1] + list(range(n - 1))
    if nombre == "estrella":
        return [-1] + [0] * (n - 1)
    padre = [-1]                                  # altura 2: cuelga de 0 o de un hijo de 0
    for i in range(1, n):
        padre.append(rng.choice([0] + [j for j in range(1, i) if padre[j] == 0]))
    return padre


FORMAS = ["azar", "camino", "estrella", "altura 2"]


def estrella(m, centro, hoja):
    """Estrella con m hojas, raíz en el centro: devuelve (padre, w)."""
    return [-1] + [0] * m, [centro] + [hoja] * m


def camino3():
    """El camino de tres vértices 0 - 1 - 2, enraizado en un extremo (la forma 'camino' del libro)."""
    return [-1, 0, 1]


# --------------------------------------------------------------------------- #
# Oráculo y programación dinámica del capítulo 11
# --------------------------------------------------------------------------- #
def peso(S, w):
    return sum(w[v] for v in S)


def fuerza_bruta(padre, w):
    n, mejor = len(padre), 0
    for m in range(1 << n):
        if any(m >> v & 1 and m >> padre[v] & 1 for v in range(1, n)):
            continue                              # v y su padre están los dos: no es independiente
        mejor = max(mejor, sum(w[v] for v in range(n) if m >> v & 1))
    return mejor


def un_valor(padre, w):
    """El primer intento del §2: un solo número por vértice.  Es incorrecto."""
    hijos, f = hijos_de(padre), [0] * len(padre)
    for v in reversed(range(len(padre))):
        f[v] = max(w[v], sum(f[c] for c in hijos[v]))
    return f[0]


def conjunto_independiente(padre, w):
    """tom y no del capítulo 11, §3."""
    hijos = hijos_de(padre)
    tom, no = [0] * len(padre), [0] * len(padre)
    for v in reversed(range(len(padre))):
        tom[v] = w[v] + sum(no[c] for c in hijos[v])
        no[v] = sum(max(tom[c], no[c]) for c in hijos[v])
    return tom, no


def reconstruir(padre, tom, no):
    dentro = set()
    for v in range(len(padre)):                   # los padres antes que los hijos
        libre = v == 0 or padre[v] not in dentro
        if libre and tom[v] > no[v]:
            dentro.add(v)
    return dentro


def dp(padre, w):
    t, n_ = conjunto_independiente(padre, w)
    return max(t[0], n_[0])


def dp_con_error(padre, w):
    """La variante del §5: 'si no tomo v, tomo a sus hijos'."""
    hijos = hijos_de(padre)
    t, n_ = [0] * len(padre), [0] * len(padre)
    for v in reversed(range(len(padre))):
        t[v] = w[v] + sum(n_[c] for c in hijos[v])
        n_[v] = sum(t[c] for c in hijos[v])       # el error: el hijo no queda libre
    return max(t[0], n_[0])


# --------------------------------------------------------------------------- #
# El goloso
# --------------------------------------------------------------------------- #
def goloso(adj, w, clave=lambda v: v):
    """'Toma el vértice de mayor peso, borra a sus vecinos y repite.'

    El enunciado no dice qué hacer con los empates.  `clave` es el desempate: entre los vivos de
    peso máximo se toma el de menor clave (por omisión, el de menor índice, que es lo que hace
    `sorted` en el goloso del capítulo 10)."""
    vivos, S = set(range(len(adj))), []
    while vivos:
        v = max(vivos, key=lambda u: (w[u], -clave(u)))
        S.append(v)
        vivos -= {v, *adj[v]}
    return S


def goloso_oraculo(E, w, independiente):
    """El goloso del capítulo 10, §1, tal cual: recorre de mayor a menor peso y agrega si sigue
    siendo independiente.  `sorted` es estable: los empates salen en el orden de E."""
    S = []
    for e in sorted(E, key=lambda e: -w[e]):
        if independiente(S + [e]):
            S.append(e)
    return S


def es_independiente(adj, S):
    S = set(S)
    return all(u not in S for v in S for u in adj[v])


def goloso_hoja_primero(adj, w):
    """Desempate dinámico: entre los vivos de peso máximo, el de menor grado en lo que queda."""
    vivos, S = set(range(len(adj))), []
    while vivos:
        top = max(w[u] for u in vivos)
        v = min((u for u in vivos if w[u] == top),
                key=lambda u: (sum(x in vivos for x in adj[u]), u))
        S.append(v)
        vivos -= {v, *adj[v]}
    return S


def extremos(adj, w):
    """(peor, mejor): el menor y el mayor peso que el goloso puede devolver sobre TODOS los
    desempates posibles.  Cada sucesión de elecciones entre empatados corresponde a un orden
    total de desempate, así que esto es exactamente el mínimo y el máximo sobre desempates."""
    n = len(adj)
    cerrado = [(1 << v) | sum(1 << u for u in adj[v]) for v in range(n)]

    @lru_cache(maxsize=None)
    def rec(mascara):
        if mascara == 0:
            return (0, 0)
        vs = [v for v in range(n) if mascara >> v & 1]
        tope = max(w[v] for v in vs)
        res = [rec(mascara & ~cerrado[v]) for v in vs if w[v] == tope]
        return (tope + min(r[0] for r in res), tope + max(r[1] for r in res))

    return rec((1 << n) - 1)


def fraccion(adj, w, opt):
    """(peor, mejor) fracción goloso/óptimo sobre desempates, como Fraction."""
    lo, hi = extremos(adj, w)
    return Fraction(lo, opt), Fraction(hi, opt)


# --------------------------------------------------------------------------- #
# Sistema de independencia, (I3) y los pesos del Teorema 2 del capítulo 10
# --------------------------------------------------------------------------- #
def independientes(adj):
    """Todos los conjuntos independientes del grafo, como frozensets."""
    n = len(adj)
    return [frozenset(C) for r in range(n + 1) for C in itertools.combinations(range(n), r)
            if es_independiente(adj, C)]


def cumple_I1_I2(I):
    I = set(I)
    return frozenset() in I and all(X - {x} in I for X in I for x in X)


def pares_que_rompen_I3(I):
    """Todos los pares (A, B), |A| < |B|, ambos independientes, donde NINGÚN e de B∖A se puede
    agregar a A."""
    Iset = set(I)
    return [(A, B) for A in I for B in I
            if len(A) < len(B) and not any(A | {e} in Iset for e in B - A)]


def es_matroide(I):
    return not pares_que_rompen_I3(I)


def pesos_teorema2(n, A, B):
    """w(e) = a+2 en A, a+1 en B∖A, 0 en otro caso, con a = |A| (capítulo 10, Teorema 2)."""
    a = len(A)
    return [a + 2 if e in A else a + 1 if e in B else 0 for e in range(n)]


def pesos_arbol_cualquiera(adj, v, u, x):
    """Pesos positivos que atrapan al goloso en cualquier árbol con un vértice v de grado >= 2 y
    dos vecinos suyos u, x: 3n en v, 2n en u y x, 1 en el resto."""
    n = len(adj)
    w = [1] * n
    w[v], w[u], w[x] = 3 * n, 2 * n, 2 * n
    return w


# --------------------------------------------------------------------------- #
# Baterías del capítulo 11 (§3 y §5) y todos los árboles pequeños
# --------------------------------------------------------------------------- #
def instancias_del_libro(semilla=11, por_bateria=100):
    """Los mismos 800 árboles que genera `baterias` del libro: {(forma, pesos): [(padre, w), ...]}."""
    rng, salida = random.Random(semilla), {}
    for nombre in FORMAS:
        for pesos in ["unos", "al azar"]:
            lista = []
            for _ in range(por_bateria):
                n = rng.randint(1, 10)
                p = forma(nombre, n, rng)
                ws = [1] * n if pesos == "unos" else [rng.randint(1, 9) for _ in range(n)]
                lista.append((p, ws))
            salida[(nombre, pesos)] = lista
    return salida


def instancias_distintas(semilla=12, por_bateria=100):
    """Pesos todos distintos (una permutación de 1..n): sin empates, así que no hay desempate."""
    rng, salida = random.Random(semilla), {}
    for nombre in FORMAS:
        lista = []
        for _ in range(por_bateria):
            n = rng.randint(1, 10)
            p = forma(nombre, n, rng)
            lista.append((p, rng.sample(range(1, n + 1), n)))
        salida[nombre] = lista
    return salida


def tabla_baterias(instancias):
    """Para cada batería: fallos de dp_con_error y del goloso con cuatro criterios de desempate."""
    filas = {}
    for clave, lista in instancias.items():
        e = ind_menor = ind_mayor = algun = todo = 0
        for p, ws in lista:
            adj, opt = adyacencias(p), fuerza_bruta(p, ws)
            e += dp_con_error(p, ws) != opt
            ind_menor += peso(goloso(adj, ws), ws) < opt
            ind_mayor += peso(goloso(adj, ws, clave=lambda v: -v), ws) < opt
            lo, hi = extremos(adj, ws)
            algun += lo < opt
            todo += hi < opt
        filas[clave] = dict(dp_con_error=e, indice_menor=ind_menor, indice_mayor=ind_mayor,
                            algun_desempate=algun, todo_desempate=todo)
    return filas


def _forma_canonica(adj):
    n = len(adj)
    grado = [len(a) for a in adj]
    hojas = [v for v in range(n) if grado[v] <= 1]
    resto = n
    while resto > 2:
        resto -= len(hojas)
        nuevas = []
        for h in hojas:
            for u in adj[h]:
                grado[u] -= 1
                if grado[u] == 1:
                    nuevas.append(u)
        hojas = nuevas

    def aho(v, p):
        return "(" + "".join(sorted(aho(u, v) for u in adj[v] if u != p)) + ")"

    return min(aho(c, -1) for c in hojas)


def _prufer(secuencia, n):
    grado = [1] * n
    for x in secuencia:
        grado[x] += 1
    adj = [[] for _ in range(n)]
    hojas = [v for v in range(n) if grado[v] == 1]
    heapq.heapify(hojas)
    for x in secuencia:
        h = heapq.heappop(hojas)
        adj[h].append(x)
        adj[x].append(h)
        grado[x] -= 1
        if grado[x] == 1:
            heapq.heappush(hojas, x)
    a, b = heapq.heappop(hojas), heapq.heappop(hojas)
    adj[a].append(b)
    adj[b].append(a)
    return adj


@lru_cache(maxsize=None)
def arboles_no_isomorfos(n):
    """Todos los árboles de n vértices, uno por clase de isomorfismo, como tupla de listas de
    adyacencia.  Se generan con códigos de Prüfer y se deduplican con la forma canónica."""
    if n == 1:
        return ([[]],)
    if n == 2:
        return ([[1], [0]],)
    vistos = {}
    for secuencia in itertools.product(range(n), repeat=n - 2):
        adj = _prufer(secuencia, n)
        vistos.setdefault(_forma_canonica(adj), adj)
    return tuple(vistos.values())


def padre_desde_adyacencias(adj, raiz=0):
    """Reetiqueta un árbol para que cumpla padre[i] < i (orden BFS desde la raíz).
    Devuelve (padre, etiqueta) con etiqueta[v_original] = índice nuevo."""
    orden, visto, cola = [], {raiz}, [raiz]
    while cola:
        v = cola.pop(0)
        orden.append(v)
        for u in adj[v]:
            if u not in visto:
                visto.add(u)
                cola.append(u)
    etiqueta = {v: i for i, v in enumerate(orden)}
    padre = [-1] * len(adj)
    for v in orden[1:]:
        padre[etiqueta[v]] = min(etiqueta[u] for u in adj[v] if etiqueta[u] < etiqueta[v])
    return padre, etiqueta


# --------------------------------------------------------------------------- #
# Informe
# --------------------------------------------------------------------------- #
def informe():
    print("== (a) El camino de tres vértices 0 - 1 - 2 ==")
    padre = camino3()
    adj = adyacencias(padre)
    I = independientes(adj)
    print("independientes:", sorted(map(sorted, I), key=lambda s: (len(s), s)))
    print("cumple (I1) y (I2):", cumple_I1_I2(I))
    print("pares (A, B) con |A| < |B|, ambos independientes:")
    for A in sorted(I, key=lambda s: (len(s), sorted(s))):
        for B in sorted(I, key=lambda s: (len(s), sorted(s))):
            if len(A) < len(B):
                agregables = sorted(e for e in B - A if A | {e} in set(I))
                print(f"  A = {sorted(A)!s:<6} B = {sorted(B)!s:<7} e agregable: {agregables or 'NINGUNO  <- falla (I3)'}")
    (A, B), = pares_que_rompen_I3(I)
    a, b, c = len(A), len(B), len(A & B)
    w = pesos_teorema2(3, A, B)
    print(f"par que rompe (I3): A = {sorted(A)}, B = {sorted(B)}; a = {a}, b = {b}, c = {c}")
    print(f"pesos del Teorema 2: w = {w}")
    adj = adyacencias(padre)
    S = goloso(adj, w)
    lo, hi = extremos(adj, w)
    print(f"goloso: {S} con peso {peso(S, w)}   (sobre todos los desempates: peor {lo}, mejor {hi})")
    print(f"óptimo (fuerza bruta): {fuerza_bruta(padre, w)};  a(a+2) = {a * (a + 2)};  "
          f"w(B) = {peso(B, w)};  w(B) - a(a+2) = {peso(B, w) - a * (a + 2)} = c + 1 = {c + 1}")
    for nombre, p, ww in (("raíz en un extremo", [-1, 0, 1], [2, 3, 2]), ("raíz en el centro", [-1, 0, 0], [3, 2, 2])):
        tom, no = conjunto_independiente(p, ww)
        S2 = sorted(reconstruir(p, tom, no))
        print(f"DP, {nombre}: padre = {p}, w = {ww}")
        print(f"   tom = {tom}  no = {no}  -> max(tom[0], no[0]) = {dp(p, ww)}; conjunto {S2} (peso {sum(ww[v] for v in S2)})")

    print("\n== (a) Qué tanto pierde en el camino de tres vértices ==")
    print("pesos de las hojas x = z = 100; peso del centro y:  goloso(peor/mejor desempate) / óptimo")
    for y in (50, 90, 100, 101, 120, 150, 199, 200, 250):
        ww = [100, y, 100]
        adj3 = adyacencias([-1, 0, 1])
        opt = fuerza_bruta([-1, 0, 1], ww)
        lo, hi = extremos(adj3, ww)
        print(f"  y = {y:>3}: {lo}/{opt} = {lo / opt:.3f}   {hi}/{opt} = {hi / opt:.3f}")

    print("\n== (b) Las estrellas ==")
    print("   m | (c,l)=(3,2) goloso/óptimo | (2,1) | (101,100) | cota 1/m")
    for m in (2, 3, 4, 8, 16, 64, 256, 1000):
        celdas = []
        for centro, hoja in ((3, 2), (2, 1), (101, 100)):
            p, ww = estrella(m, centro, hoja)
            g = peso(goloso(adyacencias(p), ww), ww)
            opt = dp(p, ww)
            celdas.append(f"{g}/{opt} = {g / opt:.4f}")
        print(f"{m:>5} | " + " | ".join(celdas) + f" | {1 / m:.4f}")

    print("\n== (c) Baterías del libro: fallos de 100 ==")
    filas = tabla_baterias(instancias_del_libro())
    print(f"{'forma':9s} {'pesos':8s} {'DP-error':>8s} {'ind.menor':>9s} {'ind.mayor':>9s} {'algún des.':>10s} {'todo des.':>9s}")
    for (nombre, pesos), f in filas.items():
        print(f"{nombre:9s} {pesos:8s} {f['dp_con_error']:8d} {f['indice_menor']:9d} {f['indice_mayor']:9d} "
              f"{f['algun_desempate']:10d} {f['todo_desempate']:9d}")
    print("\npesos todos distintos (sin empates):")
    for nombre, lista in instancias_distintas().items():
        mal = sum(peso(goloso(adyacencias(p), ws), ws) < fuerza_bruta(p, ws) for p, ws in lista)
        mal_dp = sum(dp_con_error(p, ws) != fuerza_bruta(p, ws) for p, ws in lista)
        print(f"  {nombre:9s} goloso: {mal:3d} de 100    dp_con_error: {mal_dp:3d} de 100")


if __name__ == "__main__":
    informe()
