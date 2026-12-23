"""
Ejercicio 10 del Resumen de la Parte III: el laboratorio de cómputo (modelar).

    (a) 4 servidores iguales, ~200 trabajos con duración: repartirlos para que el último
        termine lo antes posible                         -> makespan, m = 4   (cap. 21, 23)
    (b) más trabajo del que cabe en 8 horas: aceptar los de más beneficio sin pasarse,
        con un solo servidor                             -> mochila 0-1       (cap. 20, 23)
    (c) un técnico recorre 12 locales y vuelve al inicio -> TSP, n = 12       (cap. 11, 22)
    y qué cambia con 200 servidores / 120 locales.

Procedencia de cada función (SIN cambiar la lógica del libro; lo propio va marcado NUESTRO):

    graham, lpt, carga_optima, carga_optima_asign, ptas_carga ... cap. 21 §5-7, cap. 23 §10
    mochila_valores, fuerza_bruta, fptas_mochila ................. cap. 23 §2-3
    held_karp, prim, euleriano, emparejamiento_minimo, atajos,
    christofides_pasos, christofides, cierre, es_metrica ......... cap. 22 §1, 3, 7 (vía ejercicio_06)
    preorden, doble_arbol ........................................ cap. 22 §4

    mochila_pesos ................ NUESTRO: la tabla por pesos del cap. 20, §2 (O(nW)) con reconstrucción
    cota_inferior ................ NUESTRO: max(mayor tarea, techo(T/m)), la cota de cap. 21 §5 con enteros
    peor_lpt, tres_particion_* ... NUESTRO: la entrada donde LPT alcanza 4/3 - 1/(3m) y la reducción del
                                   cap. 23, §8 usada como generador de entradas difíciles
    mkp_*, particion_a_mkp ....... NUESTRO: la mochila con varios servidores (NO está en el libro) y la
                                   reducción de PARTICION que demuestra que no admite FPTAS
    gira_optima, dos_opt,
    christofides_edmonds ......... NUESTRO: Held-Karp con reconstrucción; búsqueda local 2-opt (NO está en
                                   el libro); Christofides con el emparejamiento de Edmonds (networkx)

Solo biblioteca estándar, salvo `christofides_edmonds` (networkx) que se usa únicamente para n = 120.
Las duraciones son enteros (minutos), así que las comparaciones de razones son exactas (Fraction).
"""
import itertools
import math
import random
from fractions import Fraction

from ejercicio_06 import (atajos, christofides, christofides_pasos, cierre, costo,   # noqa: F401
                          emparejamiento_minimo, es_metrica, euleriano, held_karp, prim)


# ====================================================================================
# (a) Makespan con m máquinas idénticas
# ====================================================================================
def graham(t, m):                                  # cap. 21, §5
    carga, asign = [0] * m, []
    for x in t:
        i = min(range(m), key=lambda i: carga[i])   # la menos cargada
        carga[i] += x
        asign.append(i)
    return max(carga), asign


def lpt(t, m):                                     # cap. 21, §6
    return graham(sorted(t, reverse=True), m)


def lpt_asignacion(t, m):
    """NUESTRO: LPT con la asignación referida a los índices ORIGINALES de las tareas."""
    orden = sorted(range(len(t)), key=lambda j: -t[j])
    carga, asign = [0] * m, [None] * len(t)
    for j in orden:
        i = min(range(m), key=lambda i: carga[i])
        carga[i] += t[j]
        asign[j] = i
    return max(carga), asign


def carga_optima_asign(t, m):                      # cap. 23, §10: ramificación con poda
    """Makespan mínimo y una asignación que lo alcanza."""
    orden = sorted(range(len(t)), key=lambda j: -t[j])
    mejor, mejor_asign = sum(t) + 1, None
    asign = [0] * len(t)

    def poner(k, carga):
        nonlocal mejor, mejor_asign
        if max(carga) >= mejor:
            return
        if k == len(orden):
            mejor, mejor_asign = max(carga), asign[:]
            return
        j = orden[k]
        for i in range(m):
            if carga[i] not in carga[:i]:           # máquinas con igual carga son iguales
                carga[i] += t[j]
                asign[j] = i
                poner(k + 1, carga)
                carga[i] -= t[j]
    poner(0, [0] * m)
    return mejor, mejor_asign


def carga_optima(t, m):                            # cap. 21, §6 (solo el valor)
    return carga_optima_asign(t, m)[0]


def ptas_carga(t, m, eps, k=None):                 # cap. 23, §10
    if k is None:
        k = min(len(t), m * (math.ceil(1 / eps) - 1))
    orden = sorted(range(len(t)), key=lambda j: -t[j])
    largas, cortas = orden[:k], orden[k:]
    asign = [None] * len(t)
    carga = [0] * m
    if largas:
        _, a = carga_optima_asign([t[j] for j in largas], m)
        for pos, j in enumerate(largas):
            asign[j] = a[pos]
            carga[a[pos]] += t[j]
    for j in cortas:                                # la regla de Graham
        i = min(range(m), key=lambda i: carga[i])
        carga[i] += t[j]
        asign[j] = i
    return max(carga), asign, largas


def cota_inferior(t, m):
    """NUESTRO. OPT >= max t_j y OPT >= T/m (cap. 21, §5). Con duraciones enteras el makespan
    es entero, así que OPT >= techo(T/m)."""
    return max(max(t), -(-sum(t) // m))


def k_largas(n, m, eps):
    """Cuántas tareas largas prueba el PTAS por fuerza bruta: k = min(n, m(q - 1)), q = techo(1/eps)."""
    return min(n, m * (math.ceil(1 / eps) - 1))


def peor_lpt(m):
    """NUESTRO. La entrada de 2m+1 tareas donde LPT alcanza 4/3 - 1/(3m):
    duraciones 2m-1, 2m-1, 2m-2, 2m-2, ..., m+1, m+1, m, m, m.  OPT = 3m, LPT = 4m - 1."""
    t = []
    for x in range(2 * m - 1, m, -1):
        t += [x, x]
    return t + [m, m, m]


def reparto_optimo_peor_lpt(m):
    """NUESTRO. Un reparto de `peor_lpt(m)` con makespan 3m: m-1 máquinas con dos tareas (x, 3m - x) y la
    última con las tres tareas de duración m. Como T = 3m^2, 3m = T/m es cota inferior: es el óptimo."""
    t = peor_lpt(m)
    por_valor = {}
    for j, x in enumerate(t):
        por_valor.setdefault(x, []).append(j)
    asign, maq = [None] * len(t), 0
    for x in range(m + 1, 2 * m):
        y = 3 * m - x
        if x < y:
            for _ in range(2):
                for j in (por_valor[x].pop(), por_valor[y].pop()):
                    asign[j] = maq
                maq += 1
        elif x == y:
            for j in (por_valor[x].pop(), por_valor[x].pop()):
                asign[j] = maq
            maq += 1
    for j in por_valor[m]:
        asign[j] = m - 1
    return asign


# ---- la reducción del cap. 23, §8 (3-PARTICION -> makespan), como generador de entradas difíciles
def tres_particion(a, q, B):
    """NUESTRO. Oráculo independiente: ¿se pueden repartir los 3q números en q grupos de suma B?
    Cada grupo lleva al primer número aún sin usar, más dos más (las cotas B/4 < a_i < B/2
    fuerzan tríos)."""
    a = list(a)

    def rec(resto):
        if not resto:
            return True
        x, otros = resto[0], resto[1:]
        for i, j in itertools.combinations(range(len(otros)), 2):
            if x + otros[i] + otros[j] == B:
                if rec([y for k, y in enumerate(otros) if k not in (i, j)]):
                    return True
        return False
    return rec(a)


def instancia_3particion(rng, q, B, positiva):
    """Una instancia válida (B/4 < a_i < B/2, suma q*B) que es (o no es) 3-particionable."""
    lo, hi = B // 4 + 1, (B - 1) // 2
    while True:
        if positiva:
            a = []
            for _ in range(q):
                while True:
                    x, y = rng.randint(lo, hi), rng.randint(lo, hi)
                    if lo <= B - x - y <= hi:
                        a += [x, y, B - x - y]
                        break
        else:
            a = [rng.randint(lo, hi) for _ in range(3 * q)]
            if sum(a) != q * B:
                continue
        if sum(a) == q * B and tres_particion(a, q, B) == positiva:
            rng.shuffle(a)
            return a


def tres_particion_a_makespan(a, q):
    """La construcción del teorema 4 del cap. 23: 3q tareas de duración a_i y m = q máquinas."""
    return list(a), q


# ---- escenarios "de la noche" del laboratorio (los usan las pruebas y las figuras)
def duraciones_noche(rng, n=200):
    """Duraciones estimadas, en minutos enteros: cola larga (lognormal), entre 1 y 120."""
    return [max(1, min(120, round(rng.lognormvariate(2.0, 0.8)))) for _ in range(n)]


def beneficios_noche(rng, dur):
    """Beneficio de cada trabajo: entero, correlacionado con la duración pero con ruido."""
    return [max(1, round(d * rng.uniform(0.5, 2.0))) for d in dur]


def bateria_lpt(veces=1000, n=200, m=4, semilla=10):
    """Para `veces` noches al azar: (makespan LPT, cota inferior) de cada una."""
    rng = random.Random(semilla)
    filas = []
    for _ in range(veces):
        t = duraciones_noche(rng, n)
        filas.append((lpt(t, m)[0], cota_inferior(t, m)))
    return filas


# ====================================================================================
# (b) Mochila 0-1
# ====================================================================================
def mochila_pesos(p, v, W):
    """NUESTRO. La tabla por pesos del cap. 20, §2: mejor valor con capacidad exacta <= c.
    O(n W). Devuelve (valor, objetos) reconstruyendo con una fila de bits por objeto."""
    mejor = [0] * (W + 1)
    tomo = []
    for i in range(len(p)):
        fila = bytearray(W + 1)
        for c in range(W, p[i] - 1, -1):
            if mejor[c - p[i]] + v[i] > mejor[c]:
                mejor[c] = mejor[c - p[i]] + v[i]
                fila[c] = 1
        tomo.append(fila)
    S, c = [], W
    for i in reversed(range(len(p))):
        if tomo[i][c]:
            S.append(i)
            c -= p[i]
    return mejor[W], S[::-1]


def mochila_valores(p, v, W):                      # cap. 23, §2
    V = sum(v)
    INF = float("inf")
    peso = [0] + [INF] * V
    mejoro = []
    for i in range(len(p)):
        fila = bytearray(V + 1)
        for x in range(V, v[i] - 1, -1):
            if peso[x - v[i]] + p[i] < peso[x]:
                peso[x] = peso[x - v[i]] + p[i]
                fila[x] = 1
        mejoro.append(fila)
    mejor = max(x for x in range(V + 1) if peso[x] <= W)
    S, x = [], mejor
    for i in reversed(range(len(p))):
        if mejoro[i][x]:
            S.append(i)
            x -= v[i]
    return mejor, S[::-1]


def fuerza_bruta(p, v, W):                         # cap. 23, §2
    n, mejor = len(p), 0
    for mask in range(1 << n):
        S = [i for i in range(n) if mask >> i & 1]
        if sum(p[i] for i in S) <= W:
            mejor = max(mejor, sum(v[i] for i in S))
    return mejor


def fptas_mochila(p, v, W, eps):                   # cap. 23, §3 (eps es una Fraction)
    caben = [i for i in range(len(p)) if p[i] <= W]
    if not caben:
        return 0, []
    n, vmax = len(caben), max(v[i] for i in caben)
    vr = [(v[i] * n * eps.denominator) // (eps.numerator * vmax) for i in caben]
    _, S = mochila_valores([p[i] for i in caben], vr, W)
    S = [caben[j] for j in S]
    return sum(v[i] for i in S), S


def celdas_pesos(n, W):
    return n * (W + 1)


def celdas_valores(v):
    return len(v) * (sum(v) + 1)


def celdas_fptas(p, v, W, eps):
    """Celdas de la tabla por valores redondeados del FPTAS (cap. 23, §3), contadas como en §5."""
    caben = [i for i in range(len(p)) if p[i] <= W]
    n, vmax = len(caben), max(v[i] for i in caben)
    vr = [(v[i] * n * eps.denominator) // (eps.numerator * vmax) for i in caben]
    return n * (sum(vr) + 1)


def codicioso_densidad(p, v, W):
    """NUESTRO. La lectura ingenua de «aceptar los que más beneficio dan»: por densidad v/p,
    cada uno que quepa."""
    S, carga = [], 0
    for i in sorted(range(len(p)), key=lambda i: Fraction(-v[i], p[i])):
        if carga + p[i] <= W:
            S.append(i)
            carga += p[i]
    return sum(v[i] for i in S), S


# ---- varios servidores: la mochila múltiple (NO está en el libro)
def mkp_bruta(p, v, caps):
    """NUESTRO. Óptimo de la mochila múltiple por fuerza bruta: (m+1)^n asignaciones (0 = no se acepta)."""
    n, m = len(p), len(caps)
    mejor = 0
    for asign in itertools.product(range(m + 1), repeat=n):
        carga = [0] * (m + 1)
        for i, a in enumerate(asign):
            carga[a] += p[i]
        if all(carga[s + 1] <= caps[s] for s in range(m)):
            mejor = max(mejor, sum(v[i] for i, a in enumerate(asign) if a))
    return mejor


def mochilas_sucesivas(p, v, caps):
    """NUESTRO. Heurística: mochila exacta para el servidor 1, quitar lo elegido, repetir.
    Factible siempre; el libro no demuestra ninguna razón para ella."""
    libres = list(range(len(p)))
    total, asign = 0, {}
    for s, W in enumerate(caps):
        if not libres:
            break
        valor, S = mochila_pesos([p[i] for i in libres], [v[i] for i in libres], W)
        for j in S:
            asign[libres[j]] = s
        total += valor
        quitar = {libres[j] for j in S}
        libres = [i for i in libres if i not in quitar]
    return total, asign


def particion_a_mkp(a, m):
    """NUESTRO. PARTICION (sumar 2S) -> mochila múltiple con m servidores de capacidad S: los n
    números con beneficio 1 y m-2 «rellenos» de duración S y beneficio 1. Aceptar los n+m-2 trabajos
    <=> hay partición. Devuelve (duraciones, beneficios, capacidades, objetivo n+m-2)."""
    S = sum(a) // 2
    p = list(a) + [S] * (m - 2)
    return p, [1] * len(p), [S] * m, len(p)


def tres_particion_a_mkp(a, q, B):
    """La misma construcción del teorema 4 (cap. 23), ahora para la mochila múltiple con m = q:
    duraciones = beneficios = a_i, q servidores de capacidad B; valor q*B <=> 3-partición."""
    return list(a), list(a), [B] * q, q * B


# ====================================================================================
# (c) TSP
# ====================================================================================
def distancias(P):
    return [[math.dist(p, q) for q in P] for p in P]


def preorden(n, arbol, raiz=0):                    # cap. 22, §4
    vecinos = [[] for _ in range(n)]
    for u, v in arbol:
        vecinos[u].append(v)
        vecinos[v].append(u)
    orden, visto = [], [False] * n

    def bajar(u):
        visto[u] = True
        orden.append(u)
        for v in sorted(vecinos[u]):
            if not visto[v]:
                bajar(v)
    bajar(raiz)
    return orden


def doble_arbol(d):                                # cap. 22, §4
    return preorden(len(d), prim(d))


def peso_arbol(d, T):
    return sum(d[u][v] for u, v in T)


def gira_optima(d):
    """NUESTRO. Held-Karp (cap. 11 §9, cap. 22 §1) con reconstrucción: (costo, recorrido)."""
    n = len(d)
    todas = (1 << (n - 1)) - 1
    g = [[math.inf] * n for _ in range(todas + 1)]
    pad = [[None] * n for _ in range(todas + 1)]
    for j in range(1, n):
        g[1 << (j - 1)][j] = d[0][j]
    for S in range(1, todas + 1):
        for j in range(1, n):
            bit = 1 << (j - 1)
            if S & bit and S != bit:
                resto = S ^ bit
                mejor, quien = math.inf, None
                for i in range(1, n):
                    if resto >> (i - 1) & 1 and g[resto][i] + d[i][j] < mejor:
                        mejor, quien = g[resto][i] + d[i][j], i
                g[S][j], pad[S][j] = mejor, quien
    mejor, ult = min((g[todas][j] + d[j][0], j) for j in range(1, n))
    gira, S, j = [], todas, ult
    while j is not None:
        gira.append(j)
        S, j = S ^ (1 << (j - 1)), pad[S][j]
    return mejor, [0] + gira[::-1]


def gira_bruta(d):
    """NUESTRO. Oráculo del oráculo: todas las (n-1)! permutaciones (solo n <= 9)."""
    n = len(d)
    return min(costo(d, [0] + list(p)) for p in itertools.permutations(range(1, n)))


def dos_opt(d, gira):
    """NUESTRO. Búsqueda local 2-opt (NO está en el libro): mientras invertir un tramo
    acorte el recorrido, invertirlo."""
    g = gira[:]
    n = len(g)
    mejora = True
    while mejora:
        mejora = False
        for i in range(n - 1):
            for j in range(i + 2, n):
                a, b, c, e = g[i], g[i + 1], g[j], g[(j + 1) % n]
                if a == e:
                    continue
                if d[a][c] + d[b][e] < d[a][b] + d[c][e] - 1e-12:
                    g[i + 1:j + 1] = reversed(g[i + 1:j + 1])
                    mejora = True
    return g


def christofides_edmonds(d):
    """NUESTRO. Christofides con el emparejamiento perfecto mínimo de Edmonds (networkx), polinomial:
    el paso 2 del cap. 22, §7, que el libro cita sin estudiar. Devuelve (recorrido, T, M)."""
    import networkx as nx
    n, T = len(d), prim(d)
    grado = [0] * n
    for u, v in T:
        grado[u] += 1
        grado[v] += 1
    impares = [v for v in range(n) if grado[v] % 2]
    G = nx.Graph()
    for a, b in itertools.combinations(impares, 2):
        G.add_edge(a, b, weight=d[a][b])
    M = list(nx.min_weight_matching(G, weight="weight"))
    assert len(M) * 2 == len(impares)
    return atajos(euleriano(n, T + M)), T, M


def operaciones_held_karp(n):
    """Cota del cap. 22, §1: O(2^n n^2) pasos."""
    return 2 ** n * n * n


def instancia_locales(rng, n):
    """NUESTRO. n locales al azar en un campus de 1 km x 1 km; tiempos de caminata = distancia / 80 m/min
    (distancia euclídea: ya es métrica)."""
    P = [(rng.random() * 1000, rng.random() * 1000) for _ in range(n)]
    return P, [[x / 80 for x in fila] for fila in distancias(P)]


if __name__ == "__main__":
    rng = random.Random(10)
    t = duraciones_noche(rng)
    print("(a) n =", len(t), "T =", sum(t), "LPT =", lpt(t, 4)[0], "cota =", cota_inferior(t, 4))
    dur = t
    ben = beneficios_noche(rng, dur)
    print("(b) mochila 480 min:", mochila_pesos(dur, ben, 480)[0])
    P, d = instancia_locales(rng, 12)
    print("(c) Held-Karp 12 locales:", round(held_karp(d), 3), "min")
