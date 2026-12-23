"""Ejercicio 10 del resumen de la Parte II: tareas unitarias con plazos en m máquinas.

Convenciones del capítulo 10, §8, extendidas a m máquinas:
  * hay n tareas de duración 1; la tarea i tiene plazo d[i] en {1..n} y penalización w[i];
  * el turno (j, t) es la máquina j durante el intervalo [t-1, t]; una tarea hecha en él
    termina en t, y llega a tiempo si y solo si t <= d[i];
  * N_t(S) = número de tareas de S con plazo <= t.

Todo se numera desde 0 (tareas, máquinas j = 0..m-1) menos los instantes, que van de 1 a T.
Se corre con `python ejercicio_10.py` y escribe el informe de las cuentas del texto.
"""
from __future__ import annotations

import itertools
import math
import random
import sys
from collections import deque
from math import ceil

sys.setrecursionlimit(100_000)

# La instancia de trabajo del documento: m = 2 máquinas, 8 tareas por penalización decreciente.
M_TRABAJO = 2
D_TRABAJO = [2, 2, 2, 1, 1, 3, 3, 3]
W_TRABAJO = [80, 70, 60, 50, 40, 30, 20, 10]


# --------------------------------------------------------------------------- #
# El oráculo de conteo: la generalización del Lema 3
# --------------------------------------------------------------------------- #
def cabe_conteo(S, d, m):
    """N_t(S) <= m t para todo t.  Una pasada sobre S y otra sobre los instantes: O(n)."""
    n = len(d)
    cuenta = [0] * (n + 1)
    for i in S:
        cuenta[d[i]] += 1
    acumulado = 0
    for t in range(1, n + 1):
        acumulado += cuenta[t]
        if acumulado > m * t:
            return False
    return True


def exceso_maximo(S, d, m):
    """delta(S) = max(0, max_t (N_t(S) - m t)): cuántas tareas de S sobran como mínimo."""
    n = len(d)
    cuenta = [0] * (n + 1)
    for i in S:
        cuenta[d[i]] += 1
    acumulado, mejor = 0, 0
    for t in range(1, n + 1):
        acumulado += cuenta[t]
        mejor = max(mejor, acumulado - m * t)
    return mejor


def primer_instante_violado(S, d, m):
    """El menor t con N_t(S) > m t, o None si S cabe.  Es el certificado de que no cabe."""
    n = len(d)
    cuenta = [0] * (n + 1)
    for i in S:
        cuenta[d[i]] += 1
    acumulado = 0
    for t in range(1, n + 1):
        acumulado += cuenta[t]
        if acumulado > m * t:
            return t
    return None


def horario_edf(S, d, m):
    """La construcción de la demostración directa: por plazo creciente, la p-ésima tarea
    (p = 1, 2, ...) va al instante ceil(p / m) en la máquina (p - 1) % m.  Devuelve
    {tarea: (máquina, instante)}.  Solo es un horario a tiempo si S cabe."""
    orden = sorted(S, key=lambda i: d[i])
    return {i: ((p - 1) % m, ceil(p / m)) for p, i in enumerate(orden, start=1)}


def horario_valido(horario, d, m):
    """Cada tarea llega a tiempo y dos tareas no comparten turno."""
    turnos = list(horario.values())
    return (len(set(turnos)) == len(turnos)
            and all(0 <= j < m and 1 <= t <= d[i] for i, (j, t) in horario.items()))


def tope(d, m):
    """Basta mirar hasta T = ceil(n/m) instantes: más allá m t >= n >= |S| y nada se viola."""
    return ceil(len(d) / m)


# --------------------------------------------------------------------------- #
# Un oráculo independiente de todos los demás: fuerza bruta sobre los turnos
# --------------------------------------------------------------------------- #
def factible_bruto(S, d, m, T=None):
    """Busca una asignación de las tareas de S a turnos distintos (j, t), t <= d[i], por
    retroceso.  No usa N_t, ni flujos, ni emparejamientos máximos: es el oráculo de las pruebas."""
    T = len(d) if T is None else T
    S = sorted(S, key=lambda i: d[i])
    usado = set()

    def colocar(k):
        if k == len(S):
            return True
        i = S[k]
        for t in range(1, min(d[i], T) + 1):
            for j in range(m):
                if (j, t) not in usado:
                    usado.add((j, t))
                    if colocar(k + 1):
                        return True
                    usado.discard((j, t))
        return False

    return colocar(0)


def penalizacion_bruta(d, w, m):
    """Penalización mínima: total menos el mayor peso de un subconjunto factible (§8 del capítulo 10)."""
    n = len(d)
    mejor = 0
    for r in range(n + 1):
        for C in itertools.combinations(range(n), r):
            if factible_bruto(C, d, m):
                mejor = max(mejor, sum(w[i] for i in C))
    return sum(w) - mejor


def penalizacion_de_horario(A, d, w, m):
    """Penalización que se paga si se atiende A a tiempo y lo demás tarde."""
    return sum(w) - sum(w[i] for i in A)


def es_matroide(I):
    """(I1), (I2) e (I3) por fuerza bruta, como en el capítulo 10, §4."""
    if frozenset() not in I:
        return False
    if any(A - {x} not in I for A in I for x in A):
        return False
    return all(any(A | {e} in I for e in B - A) for A in I for B in I if len(A) < len(B))


def familia_factible(d, m):
    n = len(d)
    return {frozenset(C) for r in range(n + 1) for C in itertools.combinations(range(n), r)
            if factible_bruto(C, d, m)}


# --------------------------------------------------------------------------- #
# El modelo bipartito (a) y la red de flujo
# --------------------------------------------------------------------------- #
def turnos(m, T):
    """Los m·T turnos (j, t), numerados por instante y luego por máquina: id = (t-1)·m + j."""
    return [(j, t) for t in range(1, T + 1) for j in range(m)]


def id_turno(j, t, m):
    return (t - 1) * m + j


def adyacencia(S, d, m, T):
    """adj[k] = turnos permitidos a la k-ésima tarea de S (t <= d[i]).  Vecindades anidadas."""
    return [[id_turno(j, t, m) for t in range(1, min(d[i], T) + 1) for j in range(m)] for i in S]


def red_de_flujo(S, d, m, T):
    """La red de (a): fuente 0, tareas 1..|S|, turnos |S|+1..|S|+mT, sumidero al final.
    Todas las capacidades valen 1.  Devuelve (n_vertices, aristas [(u, v, cap)], s, z)."""
    k = len(S)
    s, z = 0, k + m * T + 1
    A = [(s, 1 + a, 1) for a in range(k)]
    for a, i in enumerate(S):
        for q in adyacencia([i], d, m, T)[0]:
            A.append((1 + a, 1 + k + q, 1))
    A += [(1 + k + q, z, 1) for q in range(m * T)]
    return z + 1, A, s, z


def flujo_maximo(n, aristas, s, z):
    """Ford-Fulkerson con BFS (Edmonds-Karp) sobre la red residual del capítulo 13, §3-§4.
    Devuelve (valor, alcanzables desde s en la residual final, flujo por arista)."""
    ady = [[] for _ in range(n)]
    hacia, cap = [], []
    for u, v, c in aristas:
        ady[u].append(len(hacia)); hacia.append(v); cap.append(c)
        ady[v].append(len(hacia)); hacia.append(u); cap.append(0)
    valor = 0
    while True:
        previo = {s: None}
        cola = deque([s])
        while cola and z not in previo:
            u = cola.popleft()
            for e in ady[u]:
                if cap[e] > 0 and hacia[e] not in previo:
                    previo[hacia[e]] = e
                    cola.append(hacia[e])
        if z not in previo:
            break
        cuello, v = math.inf, z
        while v != s:
            e = previo[v]; cuello = min(cuello, cap[e]); v = hacia[e ^ 1]
        v = z
        while v != s:
            e = previo[v]; cap[e] -= cuello; cap[e ^ 1] += cuello; v = hacia[e ^ 1]
        valor += cuello
    alcanzables = set(previo)                       # el corte del teorema: lo alcanzable desde s
    flujo = [cap[2 * k + 1] for k in range(len(aristas))]
    return valor, alcanzables, flujo


def cabe_flujo(S, d, m, T=None):
    """S cabe si y solo si el flujo máximo de la red de (a) vale |S| (por (a) y la integralidad)."""
    S = list(S)
    T = len(d) if T is None else T
    n, A, s, z = red_de_flujo(S, d, m, T)
    return flujo_maximo(n, A, s, z)[0] == len(S)


def certificado_de_corte(S, d, m, T=None):
    """Para un S que NO cabe: corre el flujo máximo, toma A = lo alcanzable desde s y devuelve
    D = máx plazo de las tareas de S en A.  La demostración de (b) asegura N_D(S) > m D."""
    S = list(S)
    T = len(d) if T is None else T
    n, A, s, z = red_de_flujo(S, d, m, T)
    valor, alcanzables, _ = flujo_maximo(n, A, s, z)
    tareas_en_A = [i for a, i in enumerate(S) if 1 + a in alcanzables]
    cap_corte = sum(c for u, v, c in A if u in alcanzables and v not in alcanzables)
    D = max((d[i] for i in tareas_en_A), default=0)
    return valor, cap_corte, tareas_en_A, D


# --------------------------------------------------------------------------- #
# Hopcroft-Karp, y la versión incremental (un camino de aumento por consulta)
# --------------------------------------------------------------------------- #
def hopcroft_karp(adj, nR):
    """Hopcroft-Karp sobre el bipartito (capítulo 13, §12).  Devuelve (tamaño, emparejamiento
    de la izquierda, fases con aumento, aristas examinadas)."""
    nL = len(adj)
    matchL, matchR = [-1] * nL, [-1] * nR
    ops = 0
    fases = 0
    INF = 1 << 30
    while True:
        dist = [INF] * nL
        cola = deque()
        for u in range(nL):
            if matchL[u] == -1:
                dist[u] = 0
                cola.append(u)
        encontrado = False
        while cola:
            u = cola.popleft()
            for v in adj[u]:
                ops += 1
                w = matchR[v]
                if w == -1:
                    encontrado = True
                elif dist[w] == INF:
                    dist[w] = dist[u] + 1
                    cola.append(w)
        if not encontrado:
            break
        puntero = [0] * nL

        def dfs(u):
            nonlocal ops
            while puntero[u] < len(adj[u]):
                v = adj[u][puntero[u]]
                puntero[u] += 1
                ops += 1
                w = matchR[v]
                if w == -1 or (dist[w] == dist[u] + 1 and dfs(w)):
                    matchL[u], matchR[v] = v, u
                    return True
            dist[u] = INF
            return False

        aumentos = sum(1 for u in range(nL) if matchL[u] == -1 and dfs(u))
        if aumentos == 0:
            break
        fases += 1
    return sum(1 for x in matchL if x != -1), matchL, fases, ops


def cabe_hk(S, d, m, T=None):
    """Oráculo 2, desde cero: arma el bipartito de (a) y corre Hopcroft-Karp.
    Devuelve (cabe?, aristas examinadas incluida la construcción, fases, V, E)."""
    S = list(S)
    T = len(d) if T is None else T
    adj = adyacencia(S, d, m, T)
    E = sum(len(a) for a in adj)
    tam, _, fases, ops = hopcroft_karp(adj, m * T)
    return tam == len(S), ops + E, fases, len(S) + m * T + 2, E + len(S) + m * T


class EmparejamientoIncremental:
    """Oráculo 2 bien usado: se conserva el emparejamiento del conjunto actual y cada consulta
    busca UN camino de aumento que salga de la tarea nueva (capítulo 13, §3 y §6)."""

    def __init__(self, d, m, T=None):
        self.d, self.m = d, m
        self.T = len(d) if T is None else T
        self.turno_de = {}                         # tarea -> turno
        self.tarea_en = {}                         # turno -> tarea
        self.ops = 0

    def _vecinos(self, i):
        return [id_turno(j, t, self.m) for t in range(1, min(self.d[i], self.T) + 1) for j in range(self.m)]

    def intentar(self, x):
        """¿Cabe x además de lo ya aceptado?  Si sí, lo acepta y actualiza el emparejamiento."""
        visto = set()

        def aumenta(u):
            for q in self._vecinos(u):
                self.ops += 1
                if q in visto:
                    continue
                visto.add(q)
                if q not in self.tarea_en or aumenta(self.tarea_en[q]):
                    self.turno_de[u], self.tarea_en[q] = q, u
                    return True
            return False

        return aumenta(x)

    def camino_de_aumento_para(self, x):
        """Como `intentar`, pero sin modificar nada ni contar: devuelve el emparejamiento nuevo o None."""
        turno_de, tarea_en = dict(self.turno_de), dict(self.tarea_en)
        visto = set()

        def aumenta(u):
            for q in self._vecinos(u):
                if q in visto:
                    continue
                visto.add(q)
                if q not in tarea_en or aumenta(tarea_en[q]):
                    turno_de[u], tarea_en[q] = q, u
                    return True
            return False

        return turno_de if aumenta(x) else None


# --------------------------------------------------------------------------- #
# El goloso del capítulo 10, §1, y los tres oráculos
# --------------------------------------------------------------------------- #
def goloso(E, w, independiente):
    S = []
    for e in sorted(E, key=lambda e: -w[e]):          # sorted es estable: desempata por índice
        if independiente(S + [e]):
            S.append(e)
    return S


def tareas_multi(d, w, m, oraculo="conteo"):
    """Devuelve (aceptadas en orden de plazo, rechazadas) con el oráculo pedido:
    'conteo' (b), 'flujo' (Edmonds-Karp sobre la red de (a)), 'hk' (Hopcroft-Karp desde cero)
    o 'incremental' (un camino de aumento por consulta)."""
    E = list(range(len(d)))
    ww = dict(enumerate(w))
    if oraculo == "conteo":
        A = goloso(E, ww, lambda S: cabe_conteo(S, d, m))
    elif oraculo == "flujo":
        A = goloso(E, ww, lambda S: cabe_flujo(S, d, m))
    elif oraculo == "hk":
        A = goloso(E, ww, lambda S: cabe_hk(S, d, m)[0])
    elif oraculo == "incremental":
        empa = EmparejamientoIncremental(d, m)
        A = [x for x in sorted(E, key=lambda e: -ww[e]) if empa.intentar(x)]
    else:
        raise ValueError(oraculo)
    return sorted(A, key=lambda i: d[i]), [i for i in E if i not in A]


# --------------------------------------------------------------------------- #
# Las tres tentaciones (entradas que rompen)
# --------------------------------------------------------------------------- #
def cabe_atajo(S, d, x, m):
    """Solo comprueba el plazo de la tarea nueva: N_{d_x}(S + x) <= m d_x."""
    return sum(1 for i in S if d[i] <= d[x]) + 1 <= m * d[x]


def tareas_atajo(d, w, m):
    A = []
    for x in sorted(range(len(d)), key=lambda i: -w[i]):
        if cabe_atajo(A, d, x, m):
            A.append(x)
    return A


def cabe_sin_m(S, d, m):
    """Olvida las máquinas: N_t <= t (es el oráculo de una máquina)."""
    return cabe_conteo(S, d, 1)


def primer_ajuste_por_maquina(d, w, m):
    """'m problemas de una máquina': cada tarea, por penalización decreciente, va a la primera
    máquina donde su conjunto sigue cabiendo (Lema 3 con m = 1 en cada máquina)."""
    maquinas = [[] for _ in range(m)]
    for x in sorted(range(len(d)), key=lambda i: -w[i]):
        for A in maquinas:
            if cabe_conteo(A + [x], d, 1):
                A.append(x)
                break
    return [i for A in maquinas for i in A]


def penalizacion_real(A, d, w, m):
    """Lo que se paga de verdad si se intenta atender A (aunque no quepa entera): por plazo
    creciente, la p-ésima tarea termina en ceil(p/m); las que llegan tarde pagan, y las que
    no están en A también."""
    orden = sorted(A, key=lambda i: d[i])
    tarde = sum(w[i] for p, i in enumerate(orden, start=1) if ceil(p / m) > d[i])
    return tarde + sum(w[i] for i in range(len(d)) if i not in A)


# --------------------------------------------------------------------------- #
# Informe
# --------------------------------------------------------------------------- #
def informe():
    d, w, m = D_TRABAJO, W_TRABAJO, M_TRABAJO
    print("== Instancia de trabajo: m = 2, n = 8 ==")
    print("d =", d, " w =", w)
    A, R = tareas_multi(d, w, m)
    print("aceptadas (por plazo):", [i + 1 for i in A], " rechazadas:", [i + 1 for i in R])
    print("penalización:", sum(w[i] for i in R), " fuerza bruta:", penalizacion_bruta(d, w, m))
    print("\n== Traza del goloso ==")
    S = []
    for x in sorted(range(len(d)), key=lambda i: -w[i]):
        prueba = S + [x]
        nt = [sum(1 for i in prueba if d[i] <= t) for t in range(1, 4)]
        violado = primer_instante_violado(prueba, d, m)
        print(f"tarea {x + 1} (d={d[x]}, w={w[x]:>2}): N_1..N_3 = {nt}  m·t = {[m * t for t in (1, 2, 3)]}  ->",
              "entra" if violado is None else f"se rechaza (N_{violado} > {m * violado})")
        if violado is None:
            S.append(x)
    print("\n== Horario EDF ==")
    h = horario_edf(A, d, m)
    for i in A:
        print(f"tarea {i + 1}: máquina {h[i][0] + 1}, instante {h[i][1]} (plazo {d[i]})")
    print("válido:", horario_valido(h, d, m))
    print("\n== Certificado de corte para S + {tarea 5} ==")
    S5 = [0, 1, 2, 3, 4]
    valor, capacidad, en_A, D = certificado_de_corte(S5, d, m)
    print(f"flujo máximo {valor} de {len(S5)}; corte de capacidad {capacidad}; "
          f"tareas en A: {[i + 1 for i in en_A]}; D = {D}; N_D = "
          f"{sum(1 for i in S5 if d[i] <= D)} > m·D = {m * D}")
    print("\n== Las tres tentaciones: instancias donde pierden (de 1500) ==")
    tentaciones()



# --------------------------------------------------------------------------- #
# Generadores y conteo de operaciones para comparar los oráculos (d)
# --------------------------------------------------------------------------- #
def instancia_tensa(n, m, rng):
    """Plazos al azar en 1..max(1, n // (2m) + 1): caben a lo sumo la mitad de las tareas,
    así que el goloso rechaza muchas y las consultas que fallan recorren toda la red."""
    D = max(1, n // (2 * m) + 1)
    return [rng.randint(1, D) for _ in range(n)], [rng.randint(1, 100) for _ in range(n)]


def costo_conteo(d, w, m):
    """Operaciones del goloso con el oráculo de conteo: por consulta, |S| + 1 para repartir los
    plazos en cubetas y n para recorrer los instantes."""
    n, ops, S = len(d), 0, []
    for x in sorted(range(n), key=lambda i: -w[i]):
        ops += len(S) + 1 + n
        if cabe_conteo(S + [x], d, m):
            S.append(x)
    return ops, S


def costo_hk(d, w, m, T=None):
    """Operaciones con Hopcroft-Karp desde cero en cada consulta (red de (a))."""
    n, ops, S = len(d), 0, []
    maxV = maxE = 0
    for x in sorted(range(n), key=lambda i: -w[i]):
        cabe, o, _, V, E = cabe_hk(S + [x], d, m, T)
        ops += o
        maxV, maxE = max(maxV, V), max(maxE, E)
        if cabe:
            S.append(x)
    return ops, S, maxV, maxE


def costo_incremental(d, w, m, T=None):
    """Operaciones con un camino de aumento por consulta, conservando el emparejamiento."""
    emp = EmparejamientoIncremental(d, m, T)
    S = [x for x in sorted(range(len(d)), key=lambda i: -w[i]) if emp.intentar(x)]
    return emp.ops, S


# --------------------------------------------------------------------------- #
# Baterías para las tres tentaciones (una sola definición, la usan el informe y las pruebas)
# --------------------------------------------------------------------------- #
def gen_al_azar(rng):
    n, m = rng.randint(2, 8), rng.randint(1, 3)
    return [rng.randint(1, n) for _ in range(n)], [rng.randint(1, 50) for _ in range(n)], m


def gen_plazos_distintos(rng):
    n = rng.randint(2, 8)
    return rng.sample(range(1, n + 1), n), [rng.randint(1, 50) for _ in range(n)], rng.randint(1, 3)


def gen_urgentes_caras(rng):
    n = rng.randint(2, 8)
    return (sorted(rng.randint(1, n) for _ in range(n)),
            sorted(rng.sample(range(1, 100), n), reverse=True), rng.randint(1, 3))


def gen_tensa(rng):
    n, m = rng.randint(2, 8), rng.randint(1, 3)
    d, w = instancia_tensa(n, m, rng)
    return d, w, m


def contar_perdidas(construir, generar, N=1500, semilla=18):
    """En cuántas de N instancias la regla `construir(d, w, m) -> A` paga más que el óptimo.
    Se paga lo que cuesta atender A de verdad (`penalizacion_real`), aunque A no quepa."""
    rng = random.Random(semilla)
    peor = 0
    for _ in range(N):
        d, w, m = generar(rng)
        peor += penalizacion_real(construir(d, w, m), d, w, m) > sum(w[i] for i in tareas_multi(d, w, m)[1])
    return peor


def construir_sin_m(d, w, m):
    return goloso(list(range(len(d))), dict(enumerate(w)), lambda S: cabe_sin_m(S, d, m))


def tentaciones():
    """La tabla del §5: cuántas instancias pierde cada regla tentadora, por batería."""
    reglas = [("comprobar solo en d_x (atajo)", tareas_atajo),
              ("olvidar las máquinas (N_t <= t)", construir_sin_m),
              ("primer ajuste por máquina", primer_ajuste_por_maquina)]
    baterias = [("tensas", gen_tensa), ("al azar", gen_al_azar),
                ("plazos distintos", gen_plazos_distintos), ("urgentes caras", gen_urgentes_caras)]
    print(f"{'regla':34}" + "".join(f"{nombre:>18}" for nombre, _ in baterias))
    for nombre, regla in reglas:
        print(f"{nombre:34}" + "".join(f"{contar_perdidas(regla, g):>14} de 1500" for _, g in baterias))


def elemento_de_intercambio(A, B, d, m):
    """(I3) por conteo, como en el Lema 4 del capítulo 10: k es el mayor instante en 0..n con
    N_k(B) <= N_k(A); la tarea buscada es cualquiera de B \\ A con plazo mayor que k."""
    n = len(d)
    N = lambda X, t: sum(1 for i in X if d[i] <= t)
    k = max(t for t in range(n + 1) if N(B, t) <= N(A, t))
    return k, next(x for x in B if x not in A and d[x] > k)


if __name__ == "__main__":
    informe()
