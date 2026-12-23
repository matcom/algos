"""
Ejercicio 9 del Resumen de la Parte III: 3-SAT -> conjunto independiente, compuesto con
`independiente_max`, para decidir fórmulas al azar y contar las llamadas a `rec`.

Procedencia (todo lo marcado «libro» está copiado sin cambiar su lógica):
    a_independiente ............ cap. 18, §2   la reducción de 3-SAT a conjunto independiente
    independiente_max .......... cap. 20, §10  ramifica en el vértice de mayor grado; devuelve
                                               (tamaño del independiente máximo, nº de llamadas a rec)
    formula_al_azar, cumple,
    satisfacible, independiente,
    asignacion ................. cap. 18, §3   generador, oráculo de fuerza bruta y vuelta del teorema 1
    C(n), alfa ................. cap. 20, §11  recurrencia y raíz de x^4 = x^3 + 1 del teorema 7

Lo NUESTRO (marcado así) es solo el montaje: numerar los vértices, decidir con α = m, contar
los casos que prueba la fuerza bruta, un generador con su propio `random.Random` (para que cada
celda del experimento sea reproducible) y dos reducciones *defectuosas* (§6 del .md) que sirven
para comprobar que la batería de pruebas detecta una reducción mala.
"""
import itertools
import random
import time


# ================================================================================
# libro: cap. 18, §2 — 3-SAT <=p CONJUNTO-INDEPENDIENTE
# ================================================================================
def a_independiente(phi):
    """3-SAT -> conjunto independiente. phi es una lista de cláusulas de tres enteros:
    x_i es i y ¬x_i es -i. El vértice (j, i) es la aparición i de la cláusula j."""
    V = [(j, i) for j in range(len(phi)) for i in range(3)]
    E = [(u, v) for u, v in itertools.combinations(V, 2)
         if u[0] == v[0] or phi[u[0]][u[1]] == -phi[v[0]][v[1]]]
    return V, E, len(phi)


# ================================================================================
# libro: cap. 20, §10 — conjunto independiente máximo, ramificando en un vértice
# ================================================================================
def independiente_max(n, aristas):
    vec = [0] * n
    for a, b in aristas:
        vec[a] |= 1 << b
        vec[b] |= 1 << a
    llamadas = 0

    def caminos_y_ciclos(S, g):            # lema 5, componente por componente
        total, vistos = 0, 0
        for x in range(n):
            if S >> x & 1 and not vistos >> x & 1:
                comp, pila = 0, [x]
                vistos |= 1 << x
                while pila:
                    y = pila.pop()
                    comp |= 1 << y
                    r = vec[y] & S & ~vistos
                    while r:
                        z = (r & -r).bit_length() - 1
                        r &= r - 1
                        vistos |= 1 << z
                        pila.append(z)
                c = bin(comp).count("1")
                e = sum(g[y] for y in range(n) if comp >> y & 1) // 2
                total += c // 2 if e == c else (c + 1) // 2
        return total

    def rec(S):
        nonlocal llamadas
        llamadas += 1
        if not S:
            return 0
        g = {x: bin(vec[x] & S).count("1") for x in range(n) if S >> x & 1}
        v = max(g, key=lambda x: g[x])
        if g[v] <= 2:
            return caminos_y_ciclos(S, g)
        sin_v = rec(S & ~(1 << v))
        con_v = 1 + rec(S & ~(1 << v) & ~vec[v])       # lema 6
        return max(sin_v, con_v)

    return rec((1 << n) - 1), llamadas


def independiente_bruta(n, aristas):
    """libro, cap. 20, §10: el oráculo de fuerza bruta del conjunto independiente máximo."""
    return max(len(S) for t in range(n + 1)
               for S in itertools.combinations(range(n), t)
               if not any(a in S and b in S for a, b in aristas))


# ================================================================================
# libro: cap. 18, §3 — generador, oráculo de 3-SAT, decisor con testigo y vuelta
# ================================================================================
def formula_al_azar(n, m):
    return [[x * random.choice((1, -1)) for x in random.sample(range(1, n + 1), 3)]
            for _ in range(m)]


def cumple(phi, a):
    return all(any(a[abs(l)] == (l > 0) for l in c) for c in phi)


def satisfacible(phi, n):
    """El oráculo: una asignación que cumple phi, o None."""
    for bits in itertools.product([False, True], repeat=n):
        if cumple(phi, a := dict(enumerate(bits, 1))):
            return a
    return None


def independiente(V, E, k):
    """Un conjunto independiente de tamaño k, o None."""
    idx = {v: i for i, v in enumerate(V)}
    ady = [0] * len(V)
    for u, v in E:
        ady[idx[u]] |= 1 << idx[v]
        ady[idx[v]] |= 1 << idx[u]

    def bits(x):
        while x:
            b = x & -x
            yield b.bit_length() - 1
            x ^= b

    def rec(cand, k):
        if k == 0:
            return 0
        if cand.bit_count() < k:
            return None
        v = min(bits(cand), key=lambda i: (ady[i] & cand).bit_count())
        for w in [v, *bits(ady[v] & cand)]:
            s = rec(cand & ~ady[w] & ~(1 << w), k - 1)
            if s is not None:
                return s | 1 << w
        return None

    s = rec((1 << len(V)) - 1, k)
    return None if s is None else [v for v in V if s >> idx[v] & 1]


def asignacion(phi, S, n):
    """La vuelta del teorema 1: leer la asignación desde el independiente."""
    a = {x: False for x in range(1, n + 1)}
    for j, i in S:
        a[abs(phi[j][i])] = phi[j][i] > 0
    return a


# ================================================================================
# libro: cap. 20, §11 — la cota del teorema 7
# ================================================================================
def _alfa():
    a = 1.5
    for _ in range(60):                    # raíz de x^4 = x^3 + 1, por Newton
        a -= (a ** 4 - a ** 3 - 1) / (4 * a ** 3 - 3 * a ** 2)
    return a


ALFA = _alfa()                             # 1,380278...


def tabla_C(hasta):
    """C(n) = 1 + C(n-1) + C(n-4) para n >= 4, C(n) = 1 para n <= 3 (enteros exactos)."""
    C = [1, 1, 1, 1]
    for n in range(4, max(hasta, 3) + 1):
        C.append(1 + C[n - 1] + C[n - 4])
    return C[: hasta + 1]


def cota_teorema7(N):
    """2 * alfa^N, la cota del teorema 7 sobre las llamadas a rec en un grafo de N vértices."""
    return 2 * ALFA ** N


# ================================================================================
# NUESTRO: el montaje
# ================================================================================
def formula_con_rng(rng, n, m):
    """Igual que formula_al_azar, pero con un Random propio: cada celda es reproducible."""
    return [[x * rng.choice((1, -1)) for x in rng.sample(range(1, n + 1), 3)]
            for _ in range(m)]


def a_enteros(V, E):
    """Los vértices (j, i) del libro pasan a 0..N-1 en el orden de V, que es 3j + i."""
    idx = {v: i for i, v in enumerate(V)}
    return len(V), [(idx[u], idx[v]) for u, v in E]


def decidir(phi, reduccion=a_independiente):
    """phi -> grafo (reducción) -> independiente_max -> «sí» si alfa >= m.
    Devuelve un diccionario con todo lo que mide el experimento."""
    t0 = time.perf_counter()
    V, E, k = reduccion(phi)
    N, aristas = a_enteros(V, E)
    t1 = time.perf_counter()
    alfa, llamadas = independiente_max(N, aristas)
    t2 = time.perf_counter()
    return dict(sat=alfa >= k, alfa=alfa, llamadas=llamadas, N=N, E=len(aristas), m=k,
                t_reduccion=t1 - t0, t_rec=t2 - t1)


def satisfacible_contando(phi, n):
    """El oráculo del libro, con un contador: cuántas asignaciones prueba hasta parar
    (a lo sumo 2^n, y exactamente 2^n si la fórmula es insatisfacible)."""
    intentos = 0
    for bits in itertools.product([False, True], repeat=n):
        intentos += 1
        if cumple(phi, a := dict(enumerate(bits, 1))):
            return a, intentos
    return None, intentos


def aristas_de_conflicto(phi):
    """Número de aristas de conflicto = suma sobre variables de (apariciones de x) * (apariciones
    de ¬x). Lo usa un test para comprobar |E| = 3m + esa suma."""
    pos, neg = {}, {}
    for c in phi:
        for l in c:
            d = pos if l > 0 else neg
            d[abs(l)] = d.get(abs(l), 0) + 1
    return sum(pos.get(x, 0) * neg.get(x, 0) for x in set(pos) | set(neg))


# ================================================================================
# NUESTRO: dos reducciones DEFECTUOSAS (para el §6 del .md)
# ================================================================================
def a_independiente_sin_triangulos(phi):
    """Defecto 1: se olvidan las aristas de los triángulos (queda solo la coherencia).
    Entonces un independiente puede tomar varias apariciones de una cláusula y ninguna de otra,
    y alfa >= m deja de implicar «una por cláusula»."""
    V = [(j, i) for j in range(len(phi)) for i in range(3)]
    E = [(u, v) for u, v in itertools.combinations(V, 2)
         if u[0] != v[0] and phi[u[0]][u[1]] == -phi[v[0]][v[1]]]
    return V, E, len(phi)


def a_independiente_por_literal(phi):
    """Defecto 2: el «primer intento» del cap. 18, §2: un vértice por literal DISTINTO, no por
    aparición. Un literal que sirve de testigo a dos cláusulas se cuenta una sola vez."""
    lits = sorted({l for c in phi for l in c})
    V = [(0, l) for l in lits]            # (0, l): el segundo componente es el literal
    E = []
    for a, b in itertools.combinations(lits, 2):
        misma = any(a in c and b in c for c in phi)
        if a == -b or misma:
            E.append(((0, a), (0, b)))
    return V, E, len(phi)


if __name__ == "__main__":
    phi1 = [[1, -2, 3], [-1, 2, 3], [-1, -2, -3]]      # la fórmula del cap. 18, §2
    r = decidir(phi1)
    print("phi1:", r)
    print("alfa =", ALFA, "  2*alfa^9 =", cota_teorema7(9), "  C(9) =", tabla_C(9)[9])
