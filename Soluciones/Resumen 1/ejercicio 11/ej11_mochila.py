"""
Ejercicio 11 del Tema 1: la mochila entera con programación dinámica en O(nW).

    Mide el tamaño de la entrada en bits, como en la sección 8 de la conferencia 1.
    ¿Es polinomial ese algoritmo? ¿En qué se parece a la primalidad por división?

Este módulo tiene:

1. La mochila 0/1 (cada objeto entero: se toma o no) por programación dinámica,
   con un contador de celdas y con reconstrucción de la solución.
2. La variante ilimitada (cada objeto se puede repetir): mismo costo, mismo análisis.
3. Fuerza bruta para las dos (el oráculo de las pruebas, como en la conferencia 2).
4. `tamano_bits`: el tamaño de la entrada en bits, y su relación con el costo.
5. La primalidad por división de la sección 1 de la conferencia 1, con su contador.
6. Tablas de tiempo y memoria en función de los bits de W.
"""

import math
from itertools import product

# ---------------------------------------------------------------------------
# 0. Bits de un número y tamaño de la entrada
# ---------------------------------------------------------------------------


def bits(x):
    """Cantidad de bits para escribir x >= 0 en binario (el 0 ocupa 1 bit)."""
    return max(1, x.bit_length())


def tamano_bits(W, pesos, valores):
    """
    Tamaño de la entrada en bits.

    La entrada es: la capacidad W, y n pares (peso, valor), todos enteros >= 0
    escritos en binario. Se cuenta, para cada número, sus bits más 1 bit de
    separador (hace falta algún delimitador para saber dónde termina cada número;
    cualquier codificación razonable cuesta O(1) por número).

        L = (bits(W) + 1) + sum_i (bits(w_i) + 1 + bits(v_i) + 1)

    Lo importante es la forma: L = Θ(n log W + n log V) y, en particular,
    el número W aporta log2 W al tamaño, NO W.
    """
    assert len(pesos) == len(valores)
    L = bits(W) + 1
    for w, v in zip(pesos, valores):
        L += bits(w) + 1 + bits(v) + 1
    return L


# ---------------------------------------------------------------------------
# 1. Mochila 0/1 por programación dinámica
# ---------------------------------------------------------------------------


def mochila_01(W, pesos, valores, contador=None):
    """
    Valor máximo con capacidad W, cada objeto a lo sumo una vez. Memoria O(W).

    dp[c] = mejor valor con los objetos vistos hasta ahora y capacidad c.
    Invariante del ciclo exterior (después de procesar los objetos 0..i):
        dp[c] = max { sum_{j in S} v_j : S ⊆ {0..i}, sum_{j in S} w_j <= c }.
    Se recorre c de mayor a menor para que dp[c - w] siga siendo el de i-1.

    Si `contador` es una lista [k], suma 1 por cada celda (i, c) visitada:
    exactamente n·(W + 1) en total, que es el O(nW) del enunciado.
    """
    dp = [0] * (W + 1)
    for w, v in zip(pesos, valores):
        for c in range(W, -1, -1):
            if contador is not None:
                contador[0] += 1
            if c >= w and dp[c - w] + v > dp[c]:
                dp[c] = dp[c - w] + v
    return dp[W]


def mochila_01_con_solucion(W, pesos, valores):
    """
    Lo mismo con la tabla completa T[i][c] (i objetos, capacidad c), para poder
    reconstruir qué objetos se eligen. Devuelve (valor, lista de índices).

        T[i][c] = max( T[i-1][c],  T[i-1][c - w_i] + v_i  si c >= w_i )
    """
    n = len(pesos)
    T = [[0] * (W + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        w, v = pesos[i - 1], valores[i - 1]
        for c in range(W + 1):
            T[i][c] = T[i - 1][c]
            if c >= w and T[i - 1][c - w] + v > T[i][c]:
                T[i][c] = T[i - 1][c - w] + v
    elegidos, c = [], W
    for i in range(n, 0, -1):
        if T[i][c] != T[i - 1][c]:          # el objeto i-1 está en la solución
            elegidos.append(i - 1)
            c -= pesos[i - 1]
    return T[n][W], sorted(elegidos)


def mochila_ilimitada(W, pesos, valores, contador=None):
    """
    Variante con repetición: cada objeto se puede tomar cuantas veces se quiera.
    Mismo costo n·(W + 1), misma conclusión sobre los bits. Recorre c de menor
    a mayor para que dp[c - w] ya incluya al objeto actual.
    """
    dp = [0] * (W + 1)
    for w, v in zip(pesos, valores):
        for c in range(W + 1):
            if contador is not None:
                contador[0] += 1
            if c >= w and dp[c - w] + v > dp[c]:
                dp[c] = dp[c - w] + v
    return dp[W]


def celdas(n, W):
    """El costo exacto del algoritmo, en celdas: n·(W + 1)."""
    return n * (W + 1)


# ---------------------------------------------------------------------------
# 2. Fuerza bruta (oráculo de las pruebas)
# ---------------------------------------------------------------------------


def fuerza_bruta_01(W, pesos, valores):
    """Prueba los 2^n subconjuntos. Sólo para n chico."""
    n = len(pesos)
    mejor = 0
    for mascara in range(1 << n):
        peso = valor = 0
        for i in range(n):
            if mascara >> i & 1:
                peso += pesos[i]
                valor += valores[i]
        if peso <= W and valor > mejor:
            mejor = valor
    return mejor


def fuerza_bruta_ilimitada(W, pesos, valores):
    """Prueba todos los vectores de cantidades (k_i) con sum k_i·w_i <= W."""
    n = len(pesos)
    cotas = [W // w + 1 if w > 0 else 1 for w in pesos]   # w = 0 se trata aparte
    mejor = 0
    for ks in product(*[range(c) for c in cotas]):
        if sum(k * w for k, w in zip(ks, pesos)) <= W:
            mejor = max(mejor, sum(k * v for k, v in zip(ks, valores)))
    return mejor


# ---------------------------------------------------------------------------
# 3. La primalidad por división (sección 1 de la conferencia 1), con contador
# ---------------------------------------------------------------------------


def es_primo(n):
    """Exactamente el programa del PDF. Devuelve (es_primo, divisiones)."""
    divisiones = 0
    d = 2
    while d * d <= n:
        divisiones += 1
        if n % d == 0:
            return False, divisiones
        d += 1
    return n >= 2, divisiones


def mayor_primo_menor_que(limite):
    """El mayor primo < limite: la entrada de b bits donde la división peor se porta."""
    n = limite - 1
    while not es_primo(n)[0]:
        n -= 1
    return n


# ---------------------------------------------------------------------------
# 4. Tiempo y memoria en función de los bits de W
# ---------------------------------------------------------------------------

OPS_POR_SEGUNDO = 10 ** 9
SEGUNDOS_POR_ANIO = 3600 * 24 * 365
HORA = 3600 * OPS_POR_SEGUNDO


def celdas_con_bits(n, b):
    """Celdas de la tabla cuando W = 2^b - 1 (el mayor W de b bits): n·2^b."""
    return n * 2 ** b


def segundos_mochila(n, b):
    return celdas_con_bits(n, b) / OPS_POR_SEGUNDO


def segundos_division(b):
    """Divisiones en el peor caso para un número de b bits: ~2^(b/2)."""
    return 2 ** (b / 2) / OPS_POR_SEGUNDO


def mayor_b_en_una_hora(divisiones_por_b):
    """El mayor b con divisiones_por_b(b) <= HORA (búsqueda lineal: b es chico)."""
    b = 1
    while divisiones_por_b(b + 1) <= HORA:
        b += 1
    return b


def memoria_bytes(n, b, bytes_por_celda=8, completa=False):
    """Memoria de la tabla: (W + 1) celdas con la versión de una fila, n·(W + 1) con la completa."""
    celdas_ = (n if completa else 1) * 2 ** b
    return celdas_ * bytes_por_celda


def legible_tiempo(segundos):
    """Texto corto para un tiempo en segundos."""
    if segundos < 1e-3:
        return f"{segundos * 1e6:.3g} µs"
    if segundos < 60:
        return f"{segundos:.3g} s"
    if segundos < 3600:
        return f"{segundos / 60:.3g} min"
    if segundos < 86400:
        return f"{segundos / 3600:.3g} h"
    if segundos < SEGUNDOS_POR_ANIO:
        return f"{segundos / 86400:.3g} días"
    return f"{segundos / SEGUNDOS_POR_ANIO:.3g} años"


def primer_k_donde_gana_la_potencia(d):
    """
    El menor k con 2^k > (k + 5)^d. Para la familia n = 1, objeto (1, 1), W = 2^k - 1
    el tamaño es L = k + 5 bits (k de W, 2 de peso, 2 de valor, 1 de separador de W
    y 1 de cada uno de los otros dos... ver tamano_bits) y el costo es 2^k: a partir de ese k,
    el costo supera a L^d y sigue superándolo siempre.
    """
    k = 1
    while 2 ** k <= (k + 5) ** d:
        k += 1
    return k


if __name__ == "__main__":
    print("costo de la mochila (n = 100 objetos, W = 2^b - 1) a 10^9 celdas/s\n")
    print(f"{'b':>3} {'celdas':>10} {'tiempo':>10}   {'división: tiempo':>17}")
    for b in [10, 20, 30, 32, 40, 50, 64]:
        print(f"{b:>3} {celdas_con_bits(100, b):>10.3g} {legible_tiempo(segundos_mochila(100, b)):>10}   "
              f"{legible_tiempo(segundos_division(b)):>17}")
