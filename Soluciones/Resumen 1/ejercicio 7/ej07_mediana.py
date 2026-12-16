"""
Ejercicio 7 del Tema 1: mediana de dos arreglos ordenados de largo n.

    Dados A[0..n-1] y B[0..n-1] ordenados (de forma no decreciente, con
    repetidos permitidos), devolver el n-ésimo menor de los 2n elementos.

Este módulo tiene:

  * `mediana_particion`  Algoritmo 1: búsqueda binaria sobre cuántos elementos
                         de A caen en la mitad baja.  <= ⌈log2(n+1)⌉ + 1 comparaciones.
  * `mediana_descarte`   Algoritmo 2: descartar la mitad de los candidatos con
                         cada comparación.        <= ⌈log2 n⌉ + 1 = ⌈log2 2n⌉ comparaciones,
                         exactamente la cota de información.
  * versiones con un error plantado, para la sección "la cota como detector".
  * `Virtual`: arreglos que no existen en memoria (A[i] se calcula), para correr
    el algoritmo con n = 10^18.

Las comparaciones entre un elemento de A y uno de B se cuentan en `cuenta[0]`,
como en las conferencias 2 a 5. Las comparaciones dentro de un mismo arreglo no
cuestan: ya se sabe su resultado (el arreglo está ordenado).
"""

import math


# ---------------------------------------------------------------------------
# Oráculo y cota de información
# ---------------------------------------------------------------------------
def mediana_oraculo(A, B):
    """El n-ésimo menor por fuerza bruta: mezclar y ordenar. Es el árbitro de las pruebas."""
    n = len(A)
    return sorted(list(A) + list(B))[n - 1]


def cota_informacion(n):
    """⌈log2 2n⌉ = ⌈log2 n⌉ + 1, calculado con enteros (sin errores de punto flotante)."""
    return (2 * n - 1).bit_length()


def techo_log2(n):
    """⌈log2 n⌉ para n >= 1."""
    return (n - 1).bit_length()


# ---------------------------------------------------------------------------
# Algoritmo 1: búsqueda binaria sobre la partición
# ---------------------------------------------------------------------------
def particion(A, B, cuenta=None):
    """
    Devuelve i*, el menor i en [0, n] con Q(i) falso, donde

        Q(i)  :=  A[i] < B[n-i-1]     (para 0 <= i <= n-1; Q(n) := falso)

    "Q(i) verdadero" significa "i es demasiado chico: hay que tomar más de A".
    Q es verdadero en un prefijo de [0, n-1] porque A[i] sube y B[n-i-1] baja al
    crecer i. Invariante de la búsqueda binaria:
        Q(k) es verdadero para todo k < lo,   y   Q(hi) es falso.
    """
    c = cuenta if cuenta is not None else [0]
    n = len(A)
    lo, hi = 0, n
    while lo < hi:
        mid = (lo + hi) // 2           # mid <= n-1 porque mid < hi <= n
        c[0] += 1
        if A[mid] < B[n - mid - 1]:
            lo = mid + 1
        else:
            hi = mid
    return lo


def mediana_particion(A, B, cuenta=None):
    """
    Algoritmo 1. La mitad baja (los n menores) toma i elementos de A y j = n - i de B.
    La partición es válida si
        A[i-1] <= B[j]   y   B[j-1] <= A[i]      (con -inf / +inf en los bordes).
    `particion` encuentra una i así; la mediana es el mayor de los dos extremos
    de la izquierda, max(A[i-1], B[j-1]).
    """
    c = cuenta if cuenta is not None else [0]
    n = len(A)
    i = particion(A, B, c)
    j = n - i
    if i == 0:                         # la mitad baja es B[0..n-1] entera
        return B[n - 1]
    if j == 0:                         # la mitad baja es A[0..n-1] entera
        return A[n - 1]
    c[0] += 1
    return max(A[i - 1], B[j - 1])


# ---------------------------------------------------------------------------
# Algoritmo 2: descartar la mitad de los candidatos
# ---------------------------------------------------------------------------
def mediana_descarte(A, B, cuenta=None, traza=None, vigilar=False, ventanas=None):
    """
    Invariante: el n-ésimo menor de A ∪ B es el m-ésimo menor de
        A[la .. la+m)  ∪  B[lb .. lb+m)            (dos ventanas del mismo largo m).

    Con p + q = m - 2 se compara a = A[la+p] con b = B[lb+q]:
      * a <= b: a y los p elementos anteriores de A son menores que la mediana
                (se descartan, p+1 elementos); los elementos de B posteriores
                a b son mayores (se descartan). Quedan A[la+p+1 ..) y B[lb .. lb+q],
                ambas de largo q+1.
      * a >  b: simétrico. Quedan A[la .. la+p] y B[lb+q+1 ..), ambas de largo p+1.
    Con p = ⌊(m-2)/2⌋ el nuevo m es ⌈m/2⌉ (si cae a la rama a <= b) o ⌊m/2⌋.
    Cuando m = 1 la mediana es el menor de los dos elementos que quedan.

    `vigilar=True` comprueba el invariante en cada vuelta (sólo para listas).
    `traza` recibe (i, j, A[i] <= B[j]) por cada comparación, con índices absolutos.
    `ventanas` recibe (la, lb, m) al empezar cada vuelta y al terminar (para dibujar).
    """
    c = cuenta if cuenta is not None else [0]
    n = len(A)
    objetivo = mediana_oraculo(A, B) if vigilar else None
    la = lb = 0
    m = n
    while m > 1:
        if ventanas is not None:
            ventanas.append((la, lb, m))
        if vigilar:
            assert mediana_oraculo(A[la:la + m], B[lb:lb + m]) == objetivo, "invariante roto"
        p = (m - 2) // 2
        q = m - 2 - p
        c[0] += 1
        menor_o_igual = A[la + p] <= B[lb + q]
        if traza is not None:
            traza.append((la + p, lb + q, menor_o_igual))
        if menor_o_igual:
            la += p + 1
            m = q + 1
        else:
            lb += q + 1
            m = p + 1
    if ventanas is not None:
        ventanas.append((la, lb, m))
    c[0] += 1
    if traza is not None:
        traza.append((la, lb, A[la] <= B[lb]))
    return min(A[la], B[lb])


# ---------------------------------------------------------------------------
# La línea base: mezclar hasta sacar el n-ésimo elemento (tiempo lineal)
# ---------------------------------------------------------------------------
def mediana_por_mezcla(A, B, cuenta=None):
    """
    El algoritmo obvio: la mezcla de la conferencia 5 detenida en el n-ésimo
    elemento. Cada elemento sacado cuesta una comparación: n comparaciones, Θ(n).
    """
    c = cuenta if cuenta is not None else [0]
    n = len(A)
    i = j = 0
    ultimo = None
    for _ in range(n):
        if j >= n or (i < n and A[i] <= B[j]):
            if j < n and i < n:
                c[0] += 1
            ultimo = A[i]
            i += 1
        else:
            if i < n:
                c[0] += 1
            ultimo = B[j]
            j += 1
    return ultimo


# ---------------------------------------------------------------------------
# Variantes con un error plantado (sección 7 del .md)
# ---------------------------------------------------------------------------
def mediana_descarte_sin_final(A, B, cuenta=None):
    """
    El "atajo": cuando queda una ventana de un solo elemento por arreglo, devolver
    A[la] sin compararlo con B[lb]. Usa ⌈log2 n⌉ comparaciones, UNA MENOS que la
    cota de información ⌈log2 2n⌉; por eso tiene que estar mal.
    """
    c = cuenta if cuenta is not None else [0]
    n = len(A)
    la = lb = 0
    m = n
    while m > 1:
        p = (m - 2) // 2
        q = m - 2 - p
        c[0] += 1
        if A[la + p] <= B[lb + q]:
            la += p + 1
            m = q + 1
        else:
            lb += q + 1
            m = p + 1
    return A[la]


def mediana_descarte_p_igual_q(A, B, cuenta=None):
    """
    Otro error plausible: "comparar las dos medianas", es decir p = q = ⌊m/2⌋ - 1
    en todas las vueltas. Para m par coincide con el algoritmo (p + q = m - 2); para m
    impar p + q = m - 3 y el invariante deja de valer.
    """
    c = cuenta if cuenta is not None else [0]
    n = len(A)
    la = lb = 0
    m = n
    while m > 1:
        p = q = m // 2 - 1
        c[0] += 1
        if A[la + p] <= B[lb + q]:
            la += p + 1
            m = q + 1
        else:
            lb += q + 1
            m = p + 1
    c[0] += 1
    return min(A[la], B[lb])


# ---------------------------------------------------------------------------
# Arreglos virtuales: A[i] se calcula, no se guarda
# ---------------------------------------------------------------------------
class Virtual:
    """Arreglo de largo n cuyo elemento i es f(i). Permite probar con n = 10^18."""

    def __init__(self, n, f):
        self.n, self.f = n, f

    def __len__(self):
        return self.n

    def __getitem__(self, i):
        if not 0 <= i < self.n:
            raise IndexError(i)
        return self.f(i)


def a_antes_que_b(n):
    """A[i] = i,  B[i] = n + i: todo A es menor que todo B. Es el peor caso del algoritmo 2."""
    return Virtual(n, lambda i: i), Virtual(n, lambda i: n + i)


def b_antes_que_a(n):
    return Virtual(n, lambda i: n + i), Virtual(n, lambda i: i)


def intercalados(n):
    """A = pares, B = impares: la mezcla perfecta."""
    return Virtual(n, lambda i: 2 * i), Virtual(n, lambda i: 2 * i + 1)


def mediana_a_antes_que_b(n):
    """Respuesta conocida sin calcular nada: el n-ésimo menor es el último de A, n - 1."""
    return n - 1


if __name__ == "__main__":
    for n in [1, 2, 3, 4, 8, 1000, 10 ** 6, 10 ** 12, 10 ** 18]:
        A, B = a_antes_que_b(n)
        c1, c2 = [0], [0]
        r1 = mediana_particion(A, B, c1)
        r2 = mediana_descarte(A, B, c2)
        assert r1 == r2 == n - 1
        print(f"n = {n:>20,}   partición: {c1[0]:>3} comparaciones   descarte: {c2[0]:>3}   "
              f"cota de información: {cota_informacion(n):>3}")
