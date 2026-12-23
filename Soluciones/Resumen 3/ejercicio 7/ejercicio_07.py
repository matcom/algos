"""
Ejercicio 7 del Resumen de la Parte III: «¿qué cambia si los números se escriben en unario?»

Este módulo reúne lo que el ejercicio necesita, sin cambiar la lógica de lo que viene del
libro, más las piezas propias (marcadas «NUESTRO»). Procedencia:

    a_suma, held_karp ..................... cap. 19, §7 y §8 (3-SAT -> suma de subconjuntos,
                                            TSP con distancias 1 y 2)
    mochila_dp, fuerza_bruta .............. cap. 20, §2 y cap. 23, §2
    mochila_valores, fptas_mochila ........ cap. 23, §2 y §3
    suma_subconjuntos, particion,
      mochila_decision ..................... NUESTRO: las tablas pseudopolinomiales de la
                                            parte (a), con conteo exacto de celdas
    tres_particion_decide, makespan_decide,
      a_makespan ........................... NUESTRO: oráculos independientes y la reducción
                                            del cap. 23, §8
    tam_*  ................................. NUESTRO: tamaño de una instancia, en bits y en unario

Solo biblioteca estándar. Todo es entero (o Fraction): ningún número del texto sale de un float.

Convención de tamaño. Un número a >= 1 ocupa `a + 1` símbolos en unario (a unos y un
separador) y `a.bit_length() + 1` en binario (los bits y un separador). El tamaño de una
instancia es la suma de lo que ocupan todos sus números.
"""
import itertools
import math
import random
from fractions import Fraction


# ====================================================================================
# 0. Tamaños de entrada
# ====================================================================================
def tam_bin(a):
    return a.bit_length() + 1


def tam_un(a):
    return a + 1


def tam(numeros, f):
    """Tamaño de una lista de números con la codificación f (tam_bin o tam_un)."""
    return sum(f(a) for a in numeros)


# ====================================================================================
# 1. Parte (a): las tablas pseudopolinomiales (los tres problemas que quedan en P)
# ====================================================================================
def suma_subconjuntos(a, T):
    """SUMA-DE-SUBCONJUNTOS: ¿algún subconjunto de a suma exactamente T?
    Tabla de booleanos R[s] = «algún subconjunto de lo visto suma s», recorrida de derecha
    a izquierda (cada número se usa una vez).  Devuelve (respuesta, celdas) con
    celdas = m * (T + 1), el tamaño de la tabla."""
    R = [True] + [False] * T
    for x in a:
        for s in range(T, x - 1, -1):
            if R[s - x]:
                R[s] = True
    return R[T], len(a) * (T + 1)


def suma_subconjuntos_certificado(a, T):
    """Igual, pero devuelve un subconjunto (lista de índices) que suma T, o None.
    Guarda una fila por número y reconstruye de atrás hacia adelante."""
    m = len(a)
    filas = [[True] + [False] * T]
    for x in a:
        prev = filas[-1]
        filas.append([prev[s] or (s >= x and prev[s - x]) for s in range(T + 1)])
    if not filas[m][T]:
        return None
    S, s = [], T
    for i in range(m, 0, -1):
        if not filas[i - 1][s]:        # el número i-1 era necesario
            S.append(i - 1)
            s -= a[i - 1]
    return S[::-1]


def suma_subconjuntos_bits(a, T):
    """Misma respuesta con un entero de Python como vector de bits (para entradas grandes)."""
    mascara = (1 << (T + 1)) - 1
    alcanzables = 1
    for x in a:
        alcanzables |= (alcanzables << x) & mascara
    return bool(alcanzables >> T & 1)


def particion(a):
    """PARTICIÓN: ¿se pueden repartir en dos grupos de igual suma?  Se reduce a suma de
    subconjuntos con T = S/2 (si S es impar, no).  Devuelve (respuesta, celdas)."""
    S = sum(a)
    if S % 2:
        return False, 0
    return suma_subconjuntos(a, S // 2)


def mochila_dp(pesos, valores, W):                 # cap. 20, §2, tal cual
    mejor = [0] * (W + 1)
    for p, v in zip(pesos, valores):
        for c in range(W, p - 1, -1):
            mejor[c] = max(mejor[c], mejor[c - p] + v)
    return mejor[W]


def mochila_decision(p, v, W, V):
    """MOCHILA (decisión): ¿hay un subconjunto de peso <= W y valor >= V?  Tabla del cap. 20.
    Devuelve (respuesta, celdas) con celdas = n * (W + 1)."""
    return mochila_dp(p, v, W) >= V, len(p) * (W + 1)


def fuerza_bruta(p, v, W):                         # cap. 23, §2, tal cual
    n, mejor = len(p), 0
    for mask in range(1 << n):
        S = [i for i in range(n) if mask >> i & 1]
        if sum(p[i] for i in S) <= W:
            mejor = max(mejor, sum(v[i] for i in S))
    return mejor


def suma_fuerza_bruta(a, T):                       # NUESTRO: el oráculo de suma de subconjuntos
    return any(sum(S) == T for r in range(len(a) + 1) for S in itertools.combinations(a, r))


def particion_fuerza_bruta(a):                     # NUESTRO
    S = sum(a)
    return S % 2 == 0 and suma_fuerza_bruta(a, S // 2)


# ====================================================================================
# 2. Parte (a): 3-PARTICIÓN y makespan
# ====================================================================================
def tres_particion_decide(a, B):
    """Oráculo de 3-PARTICIÓN: ¿se puede repartir `a` en grupos de tres que sumen B?
    Backtracking: el primer número libre se junta con dos más.  No usa makespan."""
    a = sorted(a, reverse=True)
    n = len(a)
    if n % 3 or sum(a) != (n // 3) * B:
        return False
    usado = [False] * n

    def rec():
        i = next((j for j in range(n) if not usado[j]), None)
        if i is None:
            return True
        usado[i] = True
        for j in range(i + 1, n):
            if usado[j]:
                continue
            for k in range(j + 1, n):
                if not usado[k] and a[i] + a[j] + a[k] == B:
                    usado[j] = usado[k] = True
                    if rec():
                        return True
                    usado[j] = usado[k] = False
        usado[i] = False
        return False

    return rec()


def triples_validos(B):
    """Todas las ternas (x <= y <= z) con B/4 < x, y, z < B/2 y x + y + z = B."""
    xs = [x for x in range(1, B) if 4 * x > B and 2 * x < B]
    return [(x, y, z) for x in xs for y in xs for z in xs if x <= y <= z and x + y + z == B]


def instancia_3part_si(q, B, rng):
    """Una instancia de 3-PARTICIÓN que sí tiene solución: q ternas válidas, mezcladas."""
    ternas = triples_validos(B)
    a = [x for _ in range(q) for x in rng.choice(ternas)]
    rng.shuffle(a)
    return a


def instancia_3part_perturbada(q, B, rng, pasos=8):
    """Parte de una instancia sí y hace hasta `pasos` movimientos de una unidad de un número a
    otro, sin salirse de las cotas B/4 < a_i < B/2.  La suma no cambia; la respuesta puede ser
    sí o no (la decide el oráculo).  Con varios movimientos salen muchas instancias no."""
    a = instancia_3part_si(q, B, rng)
    for _ in range(pasos):
        i, j = rng.sample(range(len(a)), 2)
        if 4 * (a[i] + 1) > B and 2 * (a[i] + 1) < B and 4 * (a[j] - 1) > B and 2 * (a[j] - 1) < B:
            a[i] += 1
            a[j] -= 1
    return a


def es_3part_valida(a, B):
    q = len(a) // 3
    return (len(a) == 3 * q and sum(a) == q * B
            and all(4 * x > B and 2 * x < B for x in a))


def makespan_decide(t, m, B):
    """MAKESPAN (decisión): ¿hay una asignación de las tareas t a m máquinas con carga
    máxima <= B?  DP sobre el vector de cargas, ordenado porque las máquinas son idénticas.
    Devuelve (respuesta, maximo_de_estados_en_un_paso, estados_en_total).
    Para m fijo hay a lo sumo (B+1)^m estados: polinomial en B (unario) con el exponente m."""
    estados = {tuple([0] * m)}
    maximo, total = 1, 1
    for x in sorted(t, reverse=True):
        nuevos = set()
        for e in estados:
            vistos = set()
            for i in range(m):
                if e[i] in vistos:
                    continue
                vistos.add(e[i])
                if e[i] + x <= B:
                    l = list(e)
                    l[i] += x
                    nuevos.add(tuple(sorted(l)))
        estados = nuevos
        maximo = max(maximo, len(estados))
        total += len(estados)
        if not estados:
            return False, maximo, total
    return True, maximo, total


def makespan_fuerza_bruta(t, m, B):
    """Oráculo de makespan para entradas diminutas: prueba las m^n asignaciones."""
    for asign in itertools.product(range(m), repeat=len(t)):
        carga = [0] * m
        for x, i in zip(t, asign):
            carga[i] += x
        if max(carga) <= B:
            return True
    return False


def a_makespan(a, B):
    """Reducción 3-PARTICIÓN -> MAKESPAN (cap. 23, §8, teorema 4): una tarea de duración a_i
    por número, q = |a|/3 máquinas y cota B.  Devuelve (tareas, máquinas, cota)."""
    return list(a), len(a) // 3, B


def tam_un_3part(a, B):
    return tam(a, tam_un) + tam_un(B)


def tam_un_makespan(t, m, B):
    return tam(t, tam_un) + tam_un(m) + tam_un(B)


def tam_bin_3part(a, B):
    return tam(a, tam_bin) + tam_bin(B)


def tam_bin_makespan(t, m, B):
    return tam(t, tam_bin) + tam_bin(m) + tam_bin(B)


# ====================================================================================
# 3. Parte (a): TSP con distancias 1 y 2 (cap. 19, §7)
# ====================================================================================
def ciclo_a_tsp(n, E):
    """CICLO-HAMILTONIANO -> TSP (cap. 19, teorema 4): d = 1 en las aristas, 2 en las demás,
    presupuesto B = n.  Devuelve (d, B)."""
    ady = {frozenset(e) for e in E}
    d = [[0 if u == v else (1 if frozenset((u, v)) in ady else 2) for v in range(n)]
         for u in range(n)]
    return d, n


def tiene_ciclo_ham(n, E):
    """Oráculo: fuerza bruta sobre las permutaciones (n >= 3)."""
    ady = {frozenset(e) for e in E}
    for perm in itertools.permutations(range(1, n)):
        ruta = (0,) + perm + (0,)
        if all(frozenset((ruta[i], ruta[i + 1])) in ady for i in range(n)):
            return True
    return False


def held_karp(d):                                   # cap. 19, §7, tal cual
    n = len(d)
    g = {(1, 0): 0}
    for S in range(1, 1 << n):
        if not S & 1:
            continue
        for v in range(n):
            if (S, v) not in g:
                continue
            for w in range(n):
                if not S >> w & 1:
                    T = S | 1 << w
                    g[T, w] = min(g.get((T, w), math.inf), g[S, v] + d[v][w])
    todo = (1 << n) - 1
    return min(g[todo, v] + d[v][0] for v in range(1, n))


def tam_tsp(d, B, f):
    n = len(d)
    return tam([d[u][v] for u in range(n) for v in range(u + 1, n)], f) + f(B)


# ====================================================================================
# 4. Parte (b): 3-SAT -> suma de subconjuntos, y lo que pasa con su tamaño
# ====================================================================================
PHI = [[1, -2, 3], [-1, 2, 3]]          # (x1 ∨ ¬x2 ∨ x3) ∧ (¬x1 ∨ x2 ∨ x3), la del cap. 19, §8


def a_suma(clausulas, n, base=10, meta_clausula=4):       # cap. 19, §8, tal cual
    """3-SAT -> suma de subconjuntos. Devuelve las filas (nombre, dígitos), los números y la
    meta. Columnas: x_1..x_n, después C_1..C_k."""
    k = len(clausulas)
    filas = []
    for i in range(1, n + 1):
        for nombre, l in ((f"y{i}", i), (f"z{i}", -i)):
            filas.append((nombre, [int(c == i - 1) for c in range(n)] +
                                  [int(l in cl) for cl in clausulas]))
    for j in range(k):
        for nombre, h in ((f"g{j + 1}", 1), (f"h{j + 1}", 2)):
            filas.append((nombre, [0] * n + [h * (c == j) for c in range(k)]))
    meta = [1] * n + [meta_clausula] * k
    valor = lambda digitos: sum(d * base ** e for e, d in enumerate(reversed(digitos)))
    return filas, [valor(d) for _, d in filas], valor(meta), meta


def tam_suma(numeros, T, f):
    return tam(numeros, f) + f(T)


def sat_fuerza_bruta(clausulas, n):
    return any(all(any(bits[abs(l) - 1] == (l > 0) for l in c) for c in clausulas)
               for bits in itertools.product([False, True], repeat=n))


def formula_al_azar(n, k, rng):
    """k cláusulas de tres variables distintas, con signos al azar (n >= 3)."""
    return [[v if rng.random() < 0.5 else -v for v in rng.sample(range(1, n + 1), 3)]
            for _ in range(k)]


def meta_suma(n, k, base=10):
    """El valor de la meta T de la reducción: n unos y luego k cuatros, en la base dada."""
    return sum(1 * base ** (k + n - 1 - i) for i in range(n)) + \
        sum(4 * base ** (k - 1 - j) for j in range(k))


# ====================================================================================
# 5. Parte (c): el FPTAS de la mochila (cap. 23) y su tabla frente a la exacta
# ====================================================================================
def mochila_valores(p, v, W):                       # cap. 23, §2, tal cual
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


def fptas_mochila(p, v, W, eps):                    # cap. 23, §3, tal cual
    caben = [i for i in range(len(p)) if p[i] <= W]
    if not caben:
        return 0, []
    n, vmax = len(caben), max(v[i] for i in caben)
    vr = [(v[i] * n * eps.denominator) // (eps.numerator * vmax) for i in caben]
    _, S = mochila_valores([p[i] for i in caben], vr, W)
    S = [caben[j] for j in S]
    return sum(v[i] for i in S), S


def valores_redondeados(p, v, W, eps):
    """NUESTRO: los v'_i que usa fptas_mochila (después de tirar los que no caben)."""
    caben = [i for i in range(len(p)) if p[i] <= W]
    n, vmax = len(caben), max(v[i] for i in caben)
    return [(v[i] * n * eps.denominator) // (eps.numerator * vmax) for i in caben], caben


def celdas_exacta(v):
    """Tamaño de la tabla por valores del cap. 23, §2 sobre los valores v: n * (V + 1)."""
    return len(v) * (sum(v) + 1)


def celdas_fptas(p, v, W, eps):
    """Tamaño de la tabla por valores que construye el FPTAS (sobre los valores redondeados)."""
    vr, caben = valores_redondeados(p, v, W, eps)
    return len(caben) * (sum(vr) + 1)


def tam_un_mochila(p, v, W):
    return tam(p, tam_un) + tam(v, tam_un) + tam_un(W)


if __name__ == "__main__":
    print("suma de subconjuntos en unario:", suma_subconjuntos([3, 34, 4, 12, 5, 2], 9))
    print("partición:", particion([3, 1, 1, 2, 2, 1]))
    a = [6, 6, 7, 7, 7, 7]
    print("3-PARTICIÓN [6,6,7,7,7,7] con B=20:", tres_particion_decide(a, 20),
          " makespan:", makespan_decide(*a_makespan(a, 20))[0])
    filas, nums, T, _ = a_suma(PHI, 3)
    print("3-SAT -> suma (φ del cap. 19): T =", T, " unario:", tam_suma(nums, T, tam_un),
          "símbolos; binario:", tam_suma(nums, T, tam_bin), "bits")
