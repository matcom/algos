"""Ejercicio 6: buscar x en una matriz n x n con filas y columnas crecientes.

* escalera(A, x): empieza en la esquina superior derecha; cada comparación descarta
  una fila o una columna. A lo sumo 2n - 1 comparaciones de tres vías.
* Se vigila el invariante: si x está en A, está en la submatriz de filas [i, n) y
  columnas [0, j].
* Adversario de la antidiagonal: fuerza a cualquier algoritmo a mirar las n celdas de
  la antidiagonal, así que hacen falta al menos n comparaciones.

Uso:  python3 ej06_matriz.py
"""
import random


class Matriz:
    """Envuelve una matriz y cuenta las celdas que se leen (cada lectura = una comparación)."""

    def __init__(self, filas):
        self.filas, self.n = filas, len(filas)
        self.lecturas = 0
        self.vistas = []

    def __call__(self, i, j):
        self.lecturas += 1
        self.vistas.append((i, j))
        return self.filas[i][j]


def escalera(A, x, vigilar=None):
    """Devuelve (i, j) con A(i, j) == x, o None. A es un Matriz (o algo llamable)."""
    n = A.n
    i, j = 0, n - 1
    while i < n and j >= 0:
        if vigilar is not None:
            vigilar(i, j)
        v = A(i, j)
        if v == x:
            return (i, j)
        if v > x:      # toda la columna j desde la fila i hacia abajo es >= v > x
            j -= 1
        else:          # toda la fila i desde la columna j hacia la izquierda es <= v < x
            i += 1
    return None


def ordenada(n, rango, rng):
    """Matriz n x n al azar con filas y columnas no decrecientes."""
    A = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            base = max(A[i - 1][j] if i else 0, A[i][j - 1] if j else 0)
            A[i][j] = base + rng.randint(0, rango)
    return A


def esta(A, x):
    return any(x in fila for fila in A)


def probar(rng):
    for n in range(1, 13):
        for _ in range(150):
            filas = ordenada(n, rng.choice([0, 1, 3, 10]), rng)
            valores = sorted({v for f in filas for v in f})
            for x in valores + [v + 1 for v in valores] + [-1]:
                A = Matriz(filas)

                def vigilar(i, j):
                    # Invariante: toda aparición de x está en filas [i, n) y columnas [0, j]
                    for a in range(n):
                        for b in range(n):
                            if filas[a][b] == x:
                                assert a >= i and b <= j, (a, b, i, j)

                r = escalera(A, x, vigilar)
                assert (r is not None) == esta(filas, x)
                if r is not None:
                    assert filas[r[0]][r[1]] == x
                assert A.lecturas <= 2 * n - 1


class Adversario:
    """La matriz de la antidiagonal con x = 2(n - 1).

    Fuera de la antidiagonal, A[i][j] = 2(i + j): menor que x arriba, mayor abajo.
    En la antidiagonal (i + j = n - 1) el valor puede ser 2n - 3, x o 2n - 1, sin
    romper el orden. El adversario contesta "2n - 3" (distinto de x) a cada consulta
    de la antidiagonal hasta que solo queda una celda sin mirar."""

    def __init__(self, n):
        self.n = n
        self.x = 2 * (n - 1)
        self.lecturas = 0
        self.diag = {}          # celdas de la antidiagonal ya contestadas
        self.vistas = []

    def __call__(self, i, j):
        self.lecturas += 1
        self.vistas.append((i, j))
        if i + j != self.n - 1:
            return 2 * (i + j)
        self.diag.setdefault(i, 2 * self.n - 3)
        return self.diag[i]

    def matrices_consistentes(self):
        """Dos matrices que dan las mismas respuestas: una sin x y otra con x en una
        celda de la antidiagonal no mirada (si la hay)."""
        n = self.n
        base = [[2 * (i + j) for j in range(n)] for i in range(n)]
        for i in range(n):
            base[i][n - 1 - i] = 2 * n - 3
        sin_mirar = [i for i in range(n) if i not in self.diag]
        if not sin_mirar:
            return base, None
        con = [fila[:] for fila in base]
        con[sin_mirar[0]][n - 1 - sin_mirar[0]] = self.x
        return base, con


def es_ordenada(F):
    n = len(F)
    return all(F[i][j] <= F[i][j + 1] for i in range(n) for j in range(n - 1)) and \
        all(F[i][j] <= F[i + 1][j] for i in range(n - 1) for j in range(n))


def tramposo(A, x):
    """Un algoritmo que se salta la última celda de la antidiagonal (para el adversario)."""
    n = A.n
    for i in range(n - 1):
        if A(i, n - 1 - i) == x:
            return (i, n - 1 - i)
    return None


def probar_adversario():
    for n in range(1, 40):
        adv = Adversario(n)
        adv.n = n
        escalera(adv, adv.x)
        base, con = adv.matrices_consistentes()
        assert es_ordenada(base) and con is None          # escalera miró toda la diagonal
        assert adv.lecturas >= n
        if n >= 2:
            adv = Adversario(n)
            adv.n = n
            r = tramposo(adv, adv.x)
            base, con = adv.matrices_consistentes()
            assert r is None and es_ordenada(con) and esta(con, adv.x) and not esta(base, adv.x)
            # las dos matrices contestan igual a todo lo que miró el tramposo
            assert all(base[i][j] == con[i][j] for i, j in adv.vistas)


if __name__ == "__main__":
    rng = random.Random(6)
    probar(rng)
    probar_adversario()
    print("pruebas: todas pasan (n <= 12 con invariante vigilado; adversario para n < 40)\n")

    filas = [[1, 4, 7, 11, 15],
             [2, 5, 8, 12, 19],
             [3, 6, 9, 16, 22],
             [10, 13, 14, 17, 24],
             [18, 21, 23, 26, 30]]
    for x in (14, 20):
        A = Matriz(filas)
        r = escalera(A, x)
        print(f"buscar {x}: celdas vistas {A.vistas} -> {r}  ({A.lecturas} comparaciones)")
    print()

    print(f"{'n':>5} {'peor caso escalera':>19} {'2n - 1':>7} {'adversario fuerza':>18}")
    for n in (1, 2, 5, 10, 50, 100, 500):
        # peor caso: x mayor que todo menos la esquina inferior izquierda
        filas = [[i * n + j for j in range(n)] for i in range(n)]
        A = Matriz(filas)
        escalera(A, filas[n - 1][0] + 0.5 if n > 1 else -1)
        adv = Adversario(n)
        escalera(adv, adv.x)
        print(f"{n:>5} {A.lecturas:>19} {2 * n - 1:>7} {adv.lecturas:>18}")
