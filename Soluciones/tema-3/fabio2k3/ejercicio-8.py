
import random
import time
import itertools
from fractions import Fraction


# RELAJACIÓN LINEAL 
def simplex(A, b, c):
    """Resuelve max c*z sujeto a A*z <= b y z >= 0"""
    m, n = len(A), len(c)

    T = [
        [Fraction(x) for x in A[i]]
        + [Fraction(int(i == k)) for k in range(m)]
        + [Fraction(b[i])]
        for i in range(m)
    ]

    obj = [Fraction(-x) for x in c] + [Fraction(0)] * (m + 1)
    base = list(range(n, n + m))

    while (e := next((j for j in range(n + m) if obj[j] < 0), None)) is not None:
        r = min(
            (i for i in range(m) if T[i][e] > 0),
            key=lambda i: (T[i][-1] / T[i][e], base[i])
        )

        T[r] = [x / T[r][e] for x in T[r]]

        for i in range(m):
            if i != r and T[i][e] != 0:
                T[i] = [
                    a - T[i][e] * b
                    for a, b in zip(T[i], T[r])
                ]

        obj = [a - obj[e] * b for a, b in zip(obj, T[r])]
        base[r] = e

    z = [Fraction(0)] * n

    for i, v in enumerate(base):
        if v < n:
            z[v] = T[i][-1]

    return obj[-1], z


def relajacion(n, aristas, w):
    """Calcula el óptimo de la relajación de vertex cover"""
    A = (
        [[int(k in a) for k in range(n)] for a in aristas]
        + [[int(k == v) for k in range(n)] for v in range(n)]
    )

    valor, z = simplex(A, [1] * (len(aristas) + n), w)

    return sum(w) - valor, [1 - zi for zi in z]


# COTAS INFERIORES
def cota_emparejamiento(aristas):
    """Tamaño de un emparejamiento maximal"""
    usados = set()
    cantidad = 0

    for u, v in aristas:
        if u not in usados and v not in usados:
            usados.add(u)
            usados.add(v)
            cantidad += 1

    return cantidad


def cota_relajacion(n, aristas):
    """Calcula la cota LP sobre los vértices que siguen activos"""
    # Quitar los vértices aislados del grafo restante
    vertices = sorted({v for arista in aristas for v in arista})
    indices = {v: i for i, v in enumerate(vertices)}

    aristas_nuevas = [
        (indices[u], indices[v]) for u, v in aristas
    ]

    cantidad = len(vertices)

    valor, _ = relajacion(
        cantidad,
        aristas_nuevas,
        [1] * cantidad
    )

    return valor



# SOLUCIÓN INICIAL (cubrimiento válido)
def cubrimiento_inicial(aristas):
    """Construye un vertex cover usando emparejamiento maximal"""
    C = set()

    for u, v in aristas:
        if u not in C and v not in C:
            C.add(u)
            C.add(v)

    return C


# BRANCH AND BOUND
def branch_and_bound(n, aristas, usar_lp=False):

    mejor = cubrimiento_inicial(aristas)
    nodos = 0

    def buscar(elegidos, restantes):
        nonlocal mejor, nodos

        nodos += 1

        # Si no quedan aristas encontramos un cover
        if not restantes:
            if len(elegidos) < len(mejor):
                mejor = set(elegidos)
            return

        # Si ya no podemos mejorar la solución actual
        if len(elegidos) >= len(mejor):
            return

        # Calculamos la cota inferior
        if usar_lp:
            cota = cota_relajacion(n, restantes)
        else:
            cota = cota_emparejamiento(restantes)

        # Poda => este nodo no puede mejorar la mejor solución
        if len(elegidos) + cota >= len(mejor):
            return

        # Ramificamos sobre una arista
        u, v = restantes[0]

        # Primera rama => elegimos u
        restantes_u = [
            (a, b) for a, b in restantes
            if a != u and b != u
        ]

        buscar(elegidos | {u}, restantes_u)

        # Segunda rama => elegimos v
        restantes_v = [
            (a, b) for a, b in restantes
            if a != v and b != v
        ]

        buscar(elegidos | {v}, restantes_v)

    buscar(set(), list(aristas))

    return mejor, nodos


# GENERACIÓN DE GRAFOS ALEATORIOS
def grafo_aleatorio(n, p, rng):
    aristas = [
        (u, v)
        for u in range(n)
        for v in range(u + 1, n)
        if rng.random() < p
    ]

    return aristas


# EXPERIMENTO Y COMPARACIÓN
def experimento():

    rng = random.Random(42)

    probabilidad = 0.10
    repeticiones = 10

    print("Comparación de Branch and Bound para Vertex Cover")
    print("=" * 85)

    print(
        f"{'n':>4} {'m':>5} "
        f"{'Óptimo':>8} "
        f"{'Nodos emp.':>12} {'Tiempo emp.':>13} "
        f"{'Nodos LP':>12} {'Tiempo LP':>12}"
    )

    print("-" * 85)

    for n in range(10, 31, 2):

        nodos_emp = []
        tiempos_emp = []

        nodos_lp = []
        tiempos_lp = []

        tamanos = []
        cantidad_aristas = []

        for _ in range(repeticiones):

            aristas = grafo_aleatorio(n, probabilidad, rng)

            # Branch and Bound con emparejamiento maximal
            inicio = time.perf_counter()

            cover_emp, cuenta_emp = branch_and_bound(
                n, aristas, usar_lp=False
            )

            tiempo_emp = time.perf_counter() - inicio

            # Branch and Bound con relajación lineal
            inicio = time.perf_counter()

            cover_lp, cuenta_lp = branch_and_bound(
                n, aristas, usar_lp=True
            )

            tiempo_lp = time.perf_counter() - inicio

            # Comprobar que ambos algoritmos son exactos
            assert len(cover_emp) == len(cover_lp)

            tamanos.append(len(cover_emp))
            cantidad_aristas.append(len(aristas))

            nodos_emp.append(cuenta_emp)
            tiempos_emp.append(tiempo_emp)

            nodos_lp.append(cuenta_lp)
            tiempos_lp.append(tiempo_lp)

        print(
            f"{n:4d} "
            f"{sum(cantidad_aristas) / repeticiones:5.1f} "
            f"{sum(tamanos) / repeticiones:8.1f} "
            f"{sum(nodos_emp) / repeticiones:12.1f} "
            f"{sum(tiempos_emp) / repeticiones:13.6f} "
            f"{sum(nodos_lp) / repeticiones:12.1f} "
            f"{sum(tiempos_lp) / repeticiones:12.6f}"
        )


experimento()
