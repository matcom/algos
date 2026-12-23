"""
Ejercicio 6 del Tema 1: búsqueda en una matriz n×n con filas y columnas ordenadas.

    Una matriz n×n tiene filas y columnas ordenadas de forma creciente. Diseña un
    algoritmo que decida si contiene un valor x en O(n) comparaciones, demuestra
    su correctitud con un invariante, y demuestra con un adversario que no se
    puede en o(n).                                                      (C3, C5)

Contenido:

1. `Matriz`: el oráculo. El algoritmo NO ve los valores: solo puede preguntar
   cómo se compara x con A[i][j] (tres respuestas: <, =, >) y cada pregunta se
   cuenta. Es el modelo de comparaciones de la conferencia 5.
2. Algoritmos: la búsqueda en escalera (la solución), una versión vigilada que
   comprueba el invariante y el potencial mientras corre, y los algoritmos con
   los que se compara (fuerza bruta, búsqueda binaria por filas).
3. Variantes con errores plantados (como en las conferencias 2 a 5).
4. El adversario de la cota inferior, como código: `matriz_adversaria`,
   `con_x_en`, `celdas_criticas` y `adversario(algoritmo, n)`, que construye
   el contraejemplo para cualquier algoritmo que haga menos de 2n−1 preguntas.
5. `valor_del_juego(n)`: el mínimo exacto de preguntas en el peor caso,
   calculado por fuerza bruta (minimax) para n pequeño, como comprobación
   independiente de la cota.
"""

import random
from functools import lru_cache
from itertools import product


# ---------------------------------------------------------------------------
# 1. El oráculo
# ---------------------------------------------------------------------------
class Matriz:
    """
    Una matriz n×n escondida y un valor x. Solo se puede llamar a `comparar`.

    comparar(i, j) devuelve  -1 si x < A[i][j],  0 si x == A[i][j],  +1 si x > A[i][j]
    y registra la celda consultada en `consultas`.
    """

    def __init__(self, datos, x):
        self._datos = [list(fila) for fila in datos]
        self.n = len(self._datos)
        self.x = x
        self.consultas = []

    def comparar(self, i, j):
        self.consultas.append((i, j))
        v = self._datos[i][j]
        return -1 if self.x < v else (0 if self.x == v else 1)

    @property
    def costo(self):
        return len(self.consultas)

    def contiene_x(self):
        """Solo para pruebas: la respuesta correcta mirando todo (no cuenta como consulta)."""
        return any(v == self.x for fila in self._datos for v in fila)


# ---------------------------------------------------------------------------
# 2. Algoritmos
# ---------------------------------------------------------------------------
def escalera(M):
    """
    Búsqueda en escalera desde la esquina superior derecha. Es el algoritmo del ejercicio.

    Invariante: si x está en la matriz, está en el rectángulo de filas i..n-1 y
    columnas 0..j.  Potencial: (n - i) + (j + 1), baja en 1 por vuelta.
    """
    n = M.n
    i, j = 0, n - 1
    while i < n and j >= 0:
        r = M.comparar(i, j)
        if r == 0:
            return True
        if r < 0:           # x < A[i][j]: lo de la columna j, de la fila i para abajo, es >= A[i][j] > x
            j -= 1
        else:               # x > A[i][j]: lo de la fila i, de la columna j para la izquierda, es <= A[i][j] < x
            i += 1
    return False


def escalera_inferior_izquierda(M):
    """La versión simétrica: empezar abajo a la izquierda. Misma prueba, con los ejes cambiados."""
    n = M.n
    i, j = n - 1, 0
    while i >= 0 and j < n:
        r = M.comparar(i, j)
        if r == 0:
            return True
        if r < 0:           # x < A[i][j]: lo de la fila i, de la columna j a la derecha, es > x
            i -= 1
        else:               # x > A[i][j]: lo de la columna j, de la fila i hacia arriba, es < x
            j += 1
    return False


def escalera_vigilada(M, datos):
    """
    Lo mismo que `escalera`, pero comprobando en cada vuelta lo que la demostración afirma.
    `datos` es la matriz real (solo para vigilar; el algoritmo en sí no la usa).

    Comprueba:
      * invariante: si x está en la matriz, está dentro del rectángulo vivo;
      * potencial: es entero, >= 2 dentro del ciclo, y baja exactamente 1 por vuelta;
      * costo: nunca más de 2n - 1 comparaciones.
    Devuelve (respuesta, vueltas).
    """
    n = M.n
    x = M.x
    i, j = 0, n - 1
    celdas_con_x = {(r, c) for r in range(n) for c in range(n) if datos[r][c] == x}
    vueltas = 0
    potencial_previo = None
    while i < n and j >= 0:
        # invariante
        assert (not celdas_con_x) or any(r >= i and c <= j for (r, c) in celdas_con_x), \
            f"invariante roto en ({i},{j})"
        phi = (n - i) + (j + 1)
        assert phi >= 2
        if potencial_previo is not None:
            assert phi == potencial_previo - 1, "el potencial no bajó exactamente 1"
        potencial_previo = phi
        r = M.comparar(i, j)
        vueltas += 1
        assert vueltas <= 2 * n - 1
        if r == 0:
            return True, vueltas
        if r < 0:
            j -= 1
        else:
            i += 1
    # al salir el rectángulo está vacío: por el invariante, x no está
    assert not celdas_con_x
    return False, vueltas


def fuerza_bruta(M):
    """Θ(n²): mirar todo."""
    for i in range(M.n):
        for j in range(M.n):
            if M.comparar(i, j) == 0:
                return True
    return False


def binaria_por_filas(M):
    """O(n log n): una búsqueda binaria en cada fila (ignora que las columnas también están ordenadas)."""
    for i in range(M.n):
        lo, hi = 0, M.n
        while lo < hi:
            m = (lo + hi) // 2
            r = M.comparar(i, m)
            if r == 0:
                return True
            if r < 0:
                hi = m
            else:
                lo = m + 1
    return False


# ---------------------------------------------------------------------------
# 3. Errores plantados
# ---------------------------------------------------------------------------
def escalera_con_presupuesto(k):
    """
    Una escalera que se rinde (devuelve False) después de k comparaciones.
    Con k >= 2n - 1 es la escalera de verdad. Con k = 2n - 2 es la "optimización"
    que se ahorra la última comparación: parece inofensiva.
    """
    def algoritmo(M):
        n = M.n
        i, j = 0, n - 1
        while i < n and j >= 0:
            if M.costo >= k:
                return False
            r = M.comparar(i, j)
            if r == 0:
                return True
            if r < 0:
                j -= 1
            else:
                i += 1
        return False
    algoritmo.__name__ = f"escalera_con_presupuesto({k})"
    return algoritmo


def escalera_descarta_mal(M):
    """Error de intercambio: cuando x < A[i][j] descarta la fila, y cuando x > A[i][j], la columna."""
    n = M.n
    i, j = 0, n - 1
    while i < n and j >= 0:
        r = M.comparar(i, j)
        if r == 0:
            return True
        if r < 0:
            i += 1          # MAL: debería ser j -= 1
        else:
            j -= 1          # MAL: debería ser i += 1
    return False


def escalera_esquina_superior_izquierda(M):
    """
    Empezar en una esquina donde ambos órdenes crecen en la misma dirección: si x > A[0][0]
    no se puede descartar una fila ni una columna enteras (la celda es el MÍNIMO de las dos,
    no el máximo). Esta versión "adivina" igual y avanza en diagonal; es incorrecta.
    """
    n = M.n
    i = j = 0
    while i < n and j < n:
        r = M.comparar(i, j)
        if r == 0:
            return True
        if r < 0:
            return False    # MAL: x < A[0][0] sí implica que no está, pero en otra celda no
        i += 1
        j += 1
    return False


# ---------------------------------------------------------------------------
# Generadores de matrices
# ---------------------------------------------------------------------------
def matriz_aleatoria(n, rng, estricta=True, salto=5):
    """
    Matriz con filas y columnas crecientes.  A[i][j] = max(arriba, izquierda) + incremento,
    con incremento >= 1 (estricta) o >= 0 (no decreciente, admite repetidos).
    """
    A = [[0] * n for _ in range(n)]
    minimo = 1 if estricta else 0
    for i in range(n):
        for j in range(n):
            base = max(A[i - 1][j] if i else 0, A[i][j - 1] if j else 0)
            A[i][j] = base + rng.randint(minimo, salto)
    return A


def caso_aleatorio(n, rng, estricta=True):
    """
    Una instancia "de prueba típica": matriz aleatoria y un x que con probabilidad 1/2 es
    una entrada elegida al azar (respuesta "sí") y con probabilidad 1/2 es un valor que
    no está (respuesta "no"). Es lo que casi todo el mundo escribe como generador.
    """
    A = matriz_aleatoria(n, rng, estricta)
    if rng.random() < 0.5:
        return A, A[rng.randrange(n)][rng.randrange(n)]
    presentes = {v for fila in A for v in fila}
    while True:
        x = rng.randint(0, A[-1][-1] + 1)
        if x not in presentes:
            return A, x


def esta_ordenada(A, estricta=True):
    """Comprueba la precondición: filas y columnas crecientes."""
    n = len(A)
    for i in range(n):
        for j in range(n):
            if j + 1 < n and not (A[i][j] < A[i][j + 1] if estricta else A[i][j] <= A[i][j + 1]):
                return False
            if i + 1 < n and not (A[i][j] < A[i + 1][j] if estricta else A[i][j] <= A[i + 1][j]):
                return False
    return True


# ---------------------------------------------------------------------------
# 4. El adversario de la cota inferior
# ---------------------------------------------------------------------------
def x_adversario(n):
    """El valor buscado en las instancias adversarias."""
    return n - 1


def matriz_adversaria(n):
    """
    La instancia N0 de la prueba. Con d = i + j (la diagonal de la celda):
        A[i][j] = d       si d <= n - 2     (celdas "<" x: están por debajo de x = n - 1)
        A[i][j] = d + 1   si d >= n - 1     (celdas ">" x: están por encima de x)
    Es estricta en filas y columnas, y NO contiene a x = n - 1: la respuesta correcta es "no".
    """
    return [[(i + j) if i + j <= n - 2 else (i + j + 1) for j in range(n)] for i in range(n)]


def celdas_criticas(n):
    """Las 2n - 1 celdas de las diagonales d = n - 2 (n - 1 celdas) y d = n - 1 (n celdas)."""
    return [(i, j) for i in range(n) for j in range(n) if i + j in (n - 2, n - 1)]


def con_x_en(n, celda):
    """
    La instancia M_c de la prueba: igual a N0 salvo que la celda crítica c pasa a valer x.
    Sigue siendo estricta en filas y columnas, y ahora x está (en c): la respuesta correcta es "sí".
    """
    i, j = celda
    assert (i + j) in (n - 2, n - 1), "solo las celdas críticas admiten x sin romper el orden"
    A = matriz_adversaria(n)
    A[i][j] = x_adversario(n)
    return A


def adversario(algoritmo, n):
    """
    La prueba de la cota como un programa.  Corre `algoritmo` contra la instancia N0 (donde
    la respuesta es "no") y mira qué celdas consultó.

      * Si consultó las 2n - 1 celdas críticas, devuelve ("ok", consultas).
      * Si no consultó alguna celda c, devuelve ("contraejemplo", c, A): en M_c = `A`
        la respuesta correcta es "sí" y el algoritmo ve exactamente las mismas respuestas
        que en N0, así que responde "no" y se equivoca. (Se comprueba corriéndolo.)
    """
    x = x_adversario(n)
    M0 = Matriz(matriz_adversaria(n), x)
    algoritmo(M0)
    vistas = set(M0.consultas)
    faltantes = [c for c in celdas_criticas(n) if c not in vistas]
    if not faltantes:
        return ("ok", list(M0.consultas))
    c = faltantes[0]
    A = con_x_en(n, c)
    M1 = Matriz(A, x)
    respuesta = algoritmo(M1)
    assert M1.consultas == M0.consultas, "el algoritmo debió ver exactamente lo mismo"
    assert respuesta is False and M1.contiene_x(), "el algoritmo debió equivocarse"
    return ("contraejemplo", c, A)


# ---------------------------------------------------------------------------
# 5. El juego exacto para n pequeño (minimax)
# ---------------------------------------------------------------------------
def etiquetados_consistentes(n):
    """
    Todas las "formas" posibles de cómo se compara x con cada celda de una matriz n×n estricta:
    etiqueta 0 = "x > celda" (celda <  x), 1 = "x = celda", 2 = "x < celda" (celda > x).
    Una asignación es realizable por una matriz con filas y columnas estrictamente crecientes
    si y solo si es no decreciente hacia abajo y hacia la derecha, y dos celdas vecinas
    nunca valen 1 a la vez (las iguales a x forman una antícadena).
    """
    resultado = []
    etiqueta = [[0] * n for _ in range(n)]

    def rec(k):
        if k == n * n:
            resultado.append(tuple(v for fila in etiqueta for v in fila))
            return
        i, j = divmod(k, n)
        for e in (0, 1, 2):
            if i and (etiqueta[i - 1][j] > e or (e == 1 and etiqueta[i - 1][j] == 1)):
                continue
            if j and (etiqueta[i][j - 1] > e or (e == 1 and etiqueta[i][j - 1] == 1)):
                continue
            etiqueta[i][j] = e
            rec(k + 1)
        etiqueta[i][j] = 0

    rec(0)
    return resultado


def valor_del_juego(n, limite=None):
    """
    Mínimo número de comparaciones que garantiza decidir si x está, en el peor caso,
    sobre TODAS las matrices n×n estrictas, para el mejor algoritmo posible.
    Es un minimax: el algoritmo elige una celda, el adversario elige la etiqueta
    (< = >) que más le conviene; el juego termina cuando todas las formas que
    quedan dan la misma respuesta ("hay una celda con x" o "no hay").
    """
    formas = etiquetados_consistentes(n)
    celdas = n * n

    def respuesta(f):
        return 1 in f

    @lru_cache(maxsize=None)
    def alcanza(conjunto, d):
        # ¿se puede decidir con d preguntas a partir de este conjunto de formas posibles?
        if len({respuesta(f) for f in conjunto}) == 1:
            return True
        if d == 0:
            return False
        for c in range(celdas):
            partes = {}
            for f in conjunto:
                partes.setdefault(f[c], []).append(f)
            if len(partes) < 2:
                continue            # esa celda no informa nada
            if all(alcanza(frozenset(p), d - 1) for p in partes.values()):
                return True
        return False

    todo = frozenset(formas)
    d = 0
    while not alcanza(todo, d):
        d += 1
        if limite is not None and d > limite:
            return None
    return d, len(formas)


if __name__ == "__main__":
    rng = random.Random(6)
    n = 8
    A = matriz_aleatoria(n, rng)
    x = A[5][2]
    M = Matriz(A, x)
    print("matriz de ejemplo (n = 8):")
    for fila in A:
        print("  ", " ".join(f"{v:3d}" for v in fila))
    print(f"buscar x = {x}: escalera -> {escalera(M)} con {M.costo} comparaciones (cota: {2 * n - 1})")
    for k in (1, 2, 3, 4):
        d, formas = valor_del_juego(k)
        print(f"n = {k}: {formas} formas consistentes, valor exacto del juego = {d}  (2n-1 = {2 * k - 1})")
