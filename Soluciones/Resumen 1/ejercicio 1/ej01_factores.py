"""
Ejercicio 1 del Tema 1: una computadora mil veces más rápida.

¿Cuánto crece el tamaño de entrada que se resuelve en una hora con un algoritmo
Θ(n²)? ¿Y con uno Θ(n log n)?

Este módulo tiene tres cosas:

1. `mayor_n`: el programa de la sección 7 de la conferencia 1 (búsqueda binaria
   del mayor n con costo(n) <= presupuesto), con un caso borde arreglado.
2. Las fórmulas cerradas que se deducen en el .md: sqrt(a) para n², la
   ecuación de punto fijo y la forma con la función W de Lambert para n log n.
3. Familias de funciones que son Θ(n²) y Θ(n log n) pero con constantes y
   términos de orden menor distintos, para ver qué fija Θ y qué no.
"""

import math

# ---------------------------------------------------------------------------
# Presupuesto: el de la sección 7 de la conferencia 1.
# ---------------------------------------------------------------------------
OPS_POR_SEGUNDO = 10**9
HORA = 3600 * OPS_POR_SEGUNDO          # 3,6 · 10¹² operaciones
ACELERACION = 1000                      # "mil veces más rápida"


# ---------------------------------------------------------------------------
# 1. El programa de la conferencia
# ---------------------------------------------------------------------------
def mayor_n(costo, presupuesto):
    """
    El mayor n >= 1 con costo(n) <= presupuesto, por búsqueda binaria.

    Precondición: `costo` es no decreciente. Devuelve 0 si ni siquiera n = 1
    cabe en el presupuesto (el programa de la conferencia no cubría ese caso).

    Invariante del segundo ciclo: costo(bajo) <= presupuesto < costo(alto).
    """
    if costo(1) > presupuesto:
        return 0
    alto = 2
    while costo(alto) <= presupuesto:    # galope: duplicar hasta pasarnos
        alto *= 2
    bajo = alto // 2                     # aquí costo(bajo) <= presupuesto
    while bajo + 1 < alto:
        medio = (bajo + alto) // 2
        if costo(medio) <= presupuesto:
            bajo = medio
        else:
            alto = medio
    return bajo


def factor(costo, presupuesto, aceleracion=ACELERACION):
    """Cuántas veces crece el mayor n que cabe, si el presupuesto se multiplica."""
    return mayor_n(costo, presupuesto * aceleracion) / mayor_n(costo, presupuesto)


# ---------------------------------------------------------------------------
# Los costos de la sección 7 (con constante 1: una operación por unidad)
# ---------------------------------------------------------------------------
COSTOS = {
    "n": lambda n: n,
    "n log n": lambda n: n * math.log2(n),
    "n^2": lambda n: n ** 2,
    "n^3": lambda n: n ** 3,
    "2^n": lambda n: 2 ** n,
}


# ---------------------------------------------------------------------------
# 2. Fórmulas cerradas
# ---------------------------------------------------------------------------
def factor_potencia(k, aceleracion=ACELERACION):
    """Para costo ~ n^k el factor límite es a^(1/k). Con k = 2: sqrt(a)."""
    return aceleracion ** (1.0 / k)


def lambert_w(x):
    """
    W(x) para x >= 1: la solución w > 0 de w·e^w = x.

    Se resuelve w + ln w = ln x por Newton. La función es cóncava y creciente,
    así que las iteraciones se acercan a la raíz por la izquierda y no pueden
    pasarse (no hay overflow de e^w para presupuestos enormes).
    """
    if x < 1:
        raise ValueError("lambert_w está implementada para x >= 1")
    L = math.log(x)
    w = max(L, 1.0)
    for _ in range(200):
        paso = (w + math.log(w) - L) / (1 + 1 / w)
        w -= paso
        if abs(paso) <= 1e-15 * w:
            break
    return w


def n_nlogn_cerrado(presupuesto):
    """
    Solución real de n·log2(n) = presupuesto:   n = x / W(x),  x = presupuesto·ln 2.
    (Porque ln n = W(x), ya que W(x)·e^W(x) = x.)
    """
    x = presupuesto * math.log(2)
    return x / lambert_w(x)


def factor_nlogn(N, aceleracion=ACELERACION):
    """
    Factor f = N'/N para n·log n, dado el tamaño base N (real, > e).

    Sale de N'·log N' = a·N·log N con N' = f·N:
        f · (1 + log f / log N) = a
    que se resuelve por iteración de punto fijo f ← a / (1 + log f / log N).
    Es una contracción de constante 1/ln N, así que converge muy rápido.
    La base del logaritmo no aparece: sólo entra el cociente log f / log N.
    """
    f = float(aceleracion)
    for _ in range(200):
        nuevo = aceleracion / (1 + math.log(f) / math.log(N))
        if abs(nuevo - f) <= 1e-14 * f:
            return nuevo
        f = nuevo
    return f


def cotas_factor_nlogn(N, aceleracion=ACELERACION):
    """
    Cotas demostrables (1 < f < a):
        a / (1 + log a / log N)  <  f  <  a
    """
    return aceleracion / (1 + math.log(aceleracion) / math.log(N)), float(aceleracion)


# ---------------------------------------------------------------------------
# 3. Familias Θ(n²) y Θ(n log n): ¿qué fija Θ y qué no?
# ---------------------------------------------------------------------------
def peor_mergesort(n):
    """
    Comparaciones de mergesort en el peor caso (Knuth):
        W(n) = n·⌈log2 n⌉ − 2^⌈log2 n⌉ + 1.
    Coincide con la tabla exhaustiva de la conferencia 5 (1, 3, 5, 8, 11, 14, 17
    para n = 2..8). Es un Θ(n log n) real, con sus términos de orden menor.
    """
    if n <= 1:
        return 0
    k = (n - 1).bit_length()             # ⌈log2 n⌉ sin errores de punto flotante
    return n * k - 2 ** k + 1


VARIANTES_CUADRATICAS = {
    "n²": lambda n: n ** 2,
    "5 n²": lambda n: 5 * n ** 2,
    "n² + 1000 n": lambda n: n ** 2 + 1000 * n,
    "n² + 50 n log n": lambda n: n ** 2 + 50 * n * math.log2(max(n, 2)),
    "n(n−1)/2  (pares)": lambda n: n * (n - 1) // 2,
}

VARIANTES_NLOGN = {
    "n log₂ n": lambda n: n * math.log2(n),
    "7 n log₂ n": lambda n: 7 * n * math.log2(n),
    "n log₂ n + 20 n": lambda n: n * math.log2(n) + 20 * n,
    "mergesort, peor caso": peor_mergesort,
}


if __name__ == "__main__":
    print(f"presupuesto: {HORA:.3g} operaciones (1 hora a 10^9 ops/s), aceleración {ACELERACION}×\n")
    print(f"{'costo':>8} {'actual':>12} {'1000x':>12} {'factor':>9}")
    for nombre, costo in COSTOS.items():
        a, b = mayor_n(costo, HORA), mayor_n(costo, HORA * ACELERACION)
        print(f"{nombre:>8} {a:>12.3g} {b:>12.3g} {b / a:>9.2f}")
