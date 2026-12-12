"""Ejercicio 1: una computadora mil veces más rápida.

Calcula, para un presupuesto de B operaciones, el mayor n con costo(n) <= B
(búsqueda binaria sobre enteros, como en la tabla de la eficiencia), y compara
los factores medidos con las fórmulas de la solución:

* costo c n^2:       factor exacto sqrt(1000), salvo el redondeo de n a entero;
* costo c n log2 n:  factor x con x (L + log2 x) = 1000 L, L = log2 n0, que
                     cumple 1000 L / (L + log2 1000) < x < 1000.

Uso:  python3 ej01_crecimiento.py          (imprime las tablas y corre las pruebas)
"""
import math

ACELERACION = 1000
HORA = 3600 * 10**9                      # 10^9 operaciones por segundo, una hora


def mayor_n(costo, presupuesto):
    """El mayor entero n >= 1 con costo(n) <= presupuesto (costo creciente)."""
    alto = 2
    while costo(alto) <= presupuesto:
        alto *= 2
    bajo = alto // 2
    while bajo + 1 < alto:               # invariante: costo(bajo) <= P < costo(alto)
        medio = (bajo + alto) // 2
        if costo(medio) <= presupuesto:
            bajo = medio
        else:
            alto = medio
    return bajo


def cuadratico(n):
    return n * n


def casi_lineal(n):
    return n * math.log2(n)


def factor_punto_fijo(L, k=ACELERACION, iteraciones=60):
    """Resuelve x (L + log2 x) = k L iterando x <- k L / (L + log2 x)."""
    x = k
    for _ in range(iteraciones):
        x = k * L / (L + math.log2(x))
    return x


def cotas_factor(L, k=ACELERACION):
    """Las cotas inferior y superior del factor para n log n."""
    return k * L / (L + math.log2(k)), k


# ----------------------------------------------------------------------------
# Pruebas
# ----------------------------------------------------------------------------

def probar_mayor_n():
    # Casos a mano: el mayor n con n^2 <= 99 es 9; con n^2 <= 100 es 10.
    assert mayor_n(cuadratico, 99) == 9
    assert mayor_n(cuadratico, 100) == 10
    assert mayor_n(cuadratico, 4) == 2
    # n log2 n <= 24: 8 log2 8 = 24 entra, 9 log2 9 = 28.5 no.
    assert mayor_n(casi_lineal, 24) == 8
    # Definición: costo(n) <= P < costo(n + 1), para muchos presupuestos.
    for P in [10, 1000, 12345, 10**9, HORA]:
        for f in (cuadratico, casi_lineal):
            n = mayor_n(f, P)
            assert f(n) <= P < f(n + 1)


def probar_cuadratico():
    for B in [10**8, 10**10, HORA, 10**15]:
        n0, n1 = mayor_n(cuadratico, B), mayor_n(cuadratico, ACELERACION * B)
        # n0 = floor(sqrt(B)) y n1 = floor(sqrt(1000 B)): el redondeo a entero
        # mueve el factor en O(1/n0) respecto de sqrt(1000).
        assert n0 == math.isqrt(B) and n1 == math.isqrt(ACELERACION * B)
        assert abs(n1 / n0 - math.sqrt(ACELERACION)) < 2 * math.sqrt(ACELERACION) / n0


def probar_casi_lineal():
    for B in [10**6, 10**9, HORA, 10**18, 10**30]:
        n0, n1 = mayor_n(casi_lineal, B), mayor_n(casi_lineal, ACELERACION * B)
        medido = n1 / n0
        L = math.log2(n0)
        abajo, arriba = cotas_factor(L)
        assert abajo < medido < arriba, (B, medido, abajo)
        assert abs(medido - factor_punto_fijo(L)) / medido < 1e-3


def probar_constantes_y_terminos_bajos():
    """La constante c no cambia el factor; los términos de orden menor solo lo
    cambian un poco, y menos cuanto mayor es el presupuesto."""
    for c in [1, 5, 1000]:
        f = lambda n, c=c: c * n * n
        B = c * HORA
        assert abs(mayor_n(f, 1000 * B) / mayor_n(f, B) - math.sqrt(1000)) < 1e-3
    g = lambda n: 3 * n * n + 1000 * n                 # Theta(n^2), con término lineal
    anterior = None
    for B in [10**6, 10**9, 10**12, 10**15]:
        error = abs(mayor_n(g, 1000 * B) / mayor_n(g, B) - math.sqrt(1000))
        assert anterior is None or error < anterior     # el error baja con B
        anterior = error


def escalonado(n):
    """Theta(n^2) y creciente, pero con "constante" que oscila entre 1 y 4:
    (2^ceil(log2 n))^2, el cuadrado de la menor potencia de 2 que es >= n."""
    return 4 ** (n - 1).bit_length()


def probar_theta_solo():
    """Con solo Theta(n^2) el factor no está determinado."""
    for n in range(1, 5000):
        assert n * n <= escalonado(n) <= 4 * n * n           # c1 = 1, c2 = 4
        assert escalonado(n) <= escalonado(n + 1)            # creciente
    factores = {}
    for B in [10**12, 4**20, int(4**20 * 1.02), int(4**20 * 1.05), 4**21]:
        x = mayor_n(escalonado, 1000 * B) / mayor_n(escalonado, B)
        cota_inf, cota_sup = math.sqrt(1000 / 4), math.sqrt(1000 * 4)
        assert cota_inf <= x <= cota_sup
        factores[B] = x
    return factores


if __name__ == "__main__":
    probar_mayor_n()
    probar_cuadratico()
    probar_casi_lineal()
    probar_constantes_y_terminos_bajos()
    probar_theta_solo()
    print("pruebas: todas pasan\n")

    print(f"Presupuesto: una hora a 10^9 op/s, B = {HORA:.1e} operaciones\n")
    print(f"{'costo':>10} {'n0 (B)':>16} {'n1 (1000 B)':>18} {'n1 / n0':>9} {'fórmula':>9}")
    n0, n1 = mayor_n(cuadratico, HORA), mayor_n(cuadratico, 1000 * HORA)
    print(f"{'n^2':>10} {n0:>16,} {n1:>18,} {n1 / n0:>9.2f} {math.sqrt(1000):>9.2f}")
    n0, n1 = mayor_n(casi_lineal, HORA), mayor_n(casi_lineal, 1000 * HORA)
    L = math.log2(n0)
    print(f"{'n log2 n':>10} {n0:>16,} {n1:>18,} {n1 / n0:>9.2f} "
          f"{factor_punto_fijo(L):>9.2f}")
    abajo, _ = cotas_factor(L)
    print(f"\nn log n: L = log2 n0 = {L:.2f}; cotas {abajo:.1f} < x < 1000\n")

    print("El factor de n log n depende del presupuesto (el de n^2 no):")
    print(f"{'B':>8} {'n0':>12} {'log2 n0':>8} {'factor n log n':>15} {'cota inf.':>10}"
          f" {'factor n^2':>11}")
    for e in [6, 9, 12, 15, 18, 24, 30]:
        B = 10**e
        n0 = mayor_n(casi_lineal, B)
        x = mayor_n(casi_lineal, 1000 * B) / n0
        q = mayor_n(cuadratico, 1000 * B) / mayor_n(cuadratico, B)
        L = math.log2(n0)
        print(f"{'10^' + str(e):>8} {n0:>12.3g} {L:>8.1f} {x:>15.1f} "
              f"{cotas_factor(L)[0]:>10.1f} {q:>11.2f}")

    print("\nCon solo Theta(n^2): costo (2^ceil(log2 n))^2, entre n^2 y 4 n^2")
    for B, x in probar_theta_solo().items():
        print(f"   B = {B:>17,}   factor {x:>3.0f}")
