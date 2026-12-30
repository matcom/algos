"""Ejercicio 5. Buscar en una matriz ordenada: búsqueda en escalera y pruebas."""
import random


def buscar(M, x, vigilar=None):
    """Decide si x está en M. Devuelve (respuesta, comparaciones). Una comparación
    es una consulta de x contra una celda, con respuesta <, = o >."""
    n = len(M)
    i, j, comparaciones = 0, n - 1, 0            # esquina superior derecha
    while i < n and j >= 0:
        if vigilar:
            vigilar(i, j)
        comparaciones += 1
        if M[i][j] == x:
            return True, comparaciones
        if M[i][j] > x:
            j -= 1                               # descarta la columna j
        else:
            i += 1                               # descarta la fila i
    if vigilar:
        vigilar(i, j)
    return False, comparaciones


def mi_invariante(M, x, i, j):
    """Ninguna aparición de x ha quedado fuera del rectángulo conservado."""
    n = len(M)
    return (0 <= i <= n and -1 <= j < n and
            all(v != x or (f >= i and c <= j)
                for f, fila in enumerate(M) for c, v in enumerate(fila)))


def mi_potencial(n, i, j):
    """Filas más columnas que quedan en el rectángulo."""
    return n - i + j + 1


def matriz(n, valores):
    M = [sorted(random.randrange(valores) for _ in range(n)) for _ in range(n)]
    columnas = [sorted(c) for c in zip(*M)]      # ordenar columnas conserva las filas
    return [list(f) for f in zip(*columnas)]


def pruebas():
    random.seed(5)
    estado = {"inv": 0, "pot": 0}
    print(f"{'n':>5}{'n²':>8}{'peor medido':>13}")
    for n in [1, 2, 3, 5, 10, 30, 100]:
        peor = 0
        for _ in range(3000 if n <= 10 else 300):
            valores = random.choice([n + 1, n * n + 1, 10 * n * n])
            M = matriz(n, valores)
            assert all(f == sorted(f) for f in M)
            assert all(list(c) == sorted(c) for c in zip(*M))
            x = random.randrange(-1, valores + 1)
            previo = [None]

            def vigilar(i, j):
                r, p = mi_invariante(M, x, i, j), mi_potencial(n, i, j)
                assert r is True, f"falla el invariante: M={M} x={x} i={i} j={j}"
                assert p is not None
                assert p >= 0, "tu potencial es negativo"
                assert previo[0] is None or p == previo[0] - 1, "tu potencial no baja"
                previo[0] = p
                estado["pot"] += 1
                estado["inv"] += r is True

            resp, c = buscar(M, x, vigilar if n <= 10 else None)
            assert resp == any(x in f for f in M)
            assert c <= 2 * n - 1
            peor = max(peor, c)
        print(f"{n:>5}{n * n:>8}{peor:>13}")
    print("respuesta igual a la de recorrer toda la matriz, en todos los casos")
    for clave, nombre in [("inv", "invariante"), ("pot", "potencial")]:
        k = estado[clave]
        print(f"{nombre}: comprobado en {k} estados")


if __name__ == "__main__":
    pruebas()
