"""Ejercicio 2 del resumen de la Parte II: dos golosos para el árbol de búsqueda óptimo.

Modelo del capítulo 12, §2: claves 1..n con frecuencias f_1..f_n (f[k-1] es la de la clave k);
buscar una clave a profundidad p cuesta p+1.  c(i, j) es el costo mínimo con las claves
i+1..j y
    c(i, j) = w(i, j) + min_{i<k<=j} ( c(i, k-1) + c(k, j) ),   c(i, i) = 0.
Un árbol se guarda como (raíz, izquierdo, derecho), con None para el árbol vacío.

Las dos reglas del enunciado eligen la raíz del intervalo y siguen por recursión:
  (i)  la clave más buscada;
  (ii) la clave que minimiza el peso del más pesado de sus dos subárboles.
El costo de un goloso se calcula con la MISMA recurrencia, sin el min:
    g(i, j) = w(i, j) + g(i, k-1) + g(k, j),   k = lo que decida la regla.
Se corre con `python ejercicio_02.py` y escribe el informe de todas las cuentas.
"""
from __future__ import annotations

import itertools
from math import floor, log2

# --------------------------------------------------------------------------- #
# La DP del capítulo 12 (con el oráculo de enumeración)
# --------------------------------------------------------------------------- #
def prefijos(f):
    pre = [0]
    for x in f:
        pre.append(pre[-1] + x)
    return pre                                        # w(i, j) = pre[j] - pre[i]


def abb_optimo(f):
    """c[i][j]: costo mínimo con las claves i+1..j.  K[i][j]: la MAYOR raíz óptima."""
    n = len(f)
    pre = prefijos(f)
    c = [[0] * (n + 1) for _ in range(n + 1)]
    K = [[0] * (n + 1) for _ in range(n + 1)]
    for d in range(1, n + 1):
        for i in range(n - d + 1):
            j = i + d
            mejor = None
            for k in range(i + 1, j + 1):
                v = c[i][k - 1] + c[k][j]
                if mejor is None or v <= mejor:
                    mejor, K[i][j] = v, k
            c[i][j] = mejor + pre[j] - pre[i]
    return c, K


def raices_optimas(f, i, j):
    """TODAS las raíces k que alcanzan el mínimo de c(i, j)."""
    c, _ = abb_optimo(f)
    valores = {k: c[i][k - 1] + c[k][j] for k in range(i + 1, j + 1)}
    m = min(valores.values())
    return [k for k, v in valores.items() if v == m]


def costo_con_raiz(f, k, i=None, j=None):
    """Mejor costo de un árbol de las claves i+1..j OBLIGADO a tener la raíz k."""
    i = 0 if i is None else i
    j = len(f) if j is None else j
    c, _ = abb_optimo(f)
    pre = prefijos(f)
    return pre[j] - pre[i] + c[i][k - 1] + c[k][j]


def arboles(i, j):
    """Todos los árboles con las claves i+1..j (Catalan(n) de ellos)."""
    if i == j:
        yield None
        return
    for k in range(i + 1, j + 1):
        for izq in arboles(i, k - 1):
            for der in arboles(k, j):
                yield (k, izq, der)


def costo(arbol, f, nivel=1):
    """El costo POR DEFINICIÓN: suma de f_k * (profundidad + 1).  Sirve para cualquier
    árbol etiquetado, sea o no de búsqueda."""
    if arbol is None:
        return 0
    k, izq, der = arbol
    return f[k - 1] * nivel + costo(izq, f, nivel + 1) + costo(der, f, nivel + 1)


def peso(arbol, f):
    if arbol is None:
        return 0
    k, izq, der = arbol
    return f[k - 1] + peso(izq, f) + peso(der, f)


def claves_en_orden(arbol):
    if arbol is None:
        return []
    k, izq, der = arbol
    return claves_en_orden(izq) + [k] + claves_en_orden(der)


def profundidad(arbol, clave, p=0):
    """Profundidad de una clave (la raíz tiene profundidad 0), o None si no está."""
    if arbol is None:
        return None
    k, izq, der = arbol
    if k == clave:
        return p
    r = profundidad(izq, clave, p + 1)
    return r if r is not None else profundidad(der, clave, p + 1)


def es_de_busqueda(arbol):
    ordenadas = claves_en_orden(arbol)
    return ordenadas == sorted(ordenadas)


def en_texto(arbol):
    """(raíz izq der) en una línea; '.' es el árbol vacío."""
    if arbol is None:
        return "."
    k, izq, der = arbol
    if izq is None and der is None:
        return str(k)
    return f"({k} {en_texto(izq)} {en_texto(der)})"


# --------------------------------------------------------------------------- #
# Las dos reglas golosas
# --------------------------------------------------------------------------- #
def candidatas_regla_i(f, pre, i, j):
    """Raíces que la regla (i) permite en [i, j]: las de frecuencia máxima (más de una = empate)."""
    claves = range(i + 1, j + 1)
    m = max(f[k - 1] for k in claves)
    return [k for k in claves if f[k - 1] == m]


def valor_regla_ii(pre, i, j, k):
    """Peso del más pesado de los dos subárboles si la raíz es k."""
    return max(pre[k - 1] - pre[i], pre[j] - pre[k])


def candidatas_regla_ii(f, pre, i, j):
    """Raíces que la regla (ii) permite en [i, j]: las que minimizan el máximo de los dos pesos."""
    claves = list(range(i + 1, j + 1))
    v = {k: valor_regla_ii(pre, i, j, k) for k in claves}
    m = min(v.values())
    return [k for k in claves if v[k] == m]


REGLAS = {"i": candidatas_regla_i, "ii": candidatas_regla_ii}


def goloso(f, regla):
    """Construye el árbol de la regla.  Devuelve (árbol, costo por la recurrencia g, sin_empates).

    `sin_empates` es verdadero si en TODAS las llamadas recursivas la regla tenía una sola
    candidata; si no, "el" goloso no está bien definido y el ejemplo no vale."""
    pre = prefijos(f)
    n = len(f)
    sin_empates = True

    def g(i, j):
        nonlocal sin_empates
        if i == j:
            return None, 0
        candidatas = regla(f, pre, i, j)
        if len(candidatas) > 1:
            sin_empates = False
        k = candidatas[0]
        izq, ci = g(i, k - 1)
        der, cd = g(k, j)
        return (k, izq, der), pre[j] - pre[i] + ci + cd             # g(i,j) = w + g(i,k-1) + g(k,j)

    arbol, costo_g = g(0, n)
    return arbol, costo_g, sin_empates


def decisiones(f, regla):
    """Cada decisión que toma la regla: (i, j, raíz elegida, valores de todas las claves del intervalo)."""
    pre = prefijos(f)
    salida = []

    def g(i, j):
        if i == j:
            return
        k = regla(f, pre, i, j)[0]
        salida.append((i, j, k))
        g(i, k - 1)
        g(k, j)

    g(0, len(f))
    return salida


def es_optimo(f, regla):
    return goloso(f, regla)[1] == abb_optimo(f)[0][0][len(f)]


# --------------------------------------------------------------------------- #
# Búsqueda del contraejemplo más pequeño
# --------------------------------------------------------------------------- #
def contraejemplos(regla_nombre, n, M, distintas=True, positivas=True):
    """Todas las frecuencias de n claves, en 1..M (o 0..M), distintas entre sí, sin empates
    en la regla, para las que el goloso NO es óptimo.  Se devuelven ordenadas por (suma, lista)."""
    regla = REGLAS[regla_nombre]
    base = range(1 if positivas else 0, M + 1)
    candidatos = itertools.permutations(base, n) if distintas else itertools.product(base, repeat=n)
    hallados = []
    for f in candidatos:
        _, costo_g, sin_empates = goloso(f, regla)
        if sin_empates and costo_g > abb_optimo(f)[0][0][n]:
            hallados.append((sum(f), f))
    return sorted(hallados)


# --------------------------------------------------------------------------- #
# Para la parte (b): qué hace cada intento de intercambio
# --------------------------------------------------------------------------- #
def intercambiar_etiquetas(arbol, a, b):
    """Cambia entre sí las claves a y b, dejando la FORMA del árbol igual."""
    if arbol is None:
        return None
    k, izq, der = arbol
    k = b if k == a else a if k == b else k
    return (k, intercambiar_etiquetas(izq, a, b), intercambiar_etiquetas(der, a, b))


def rotar_derecha(arbol):
    """Sube el hijo izquierdo x sobre la raíz y:  y(x(A, B), C)  ->  x(A, y(B, C))."""
    y, x_, C = arbol
    x, A, B = x_
    return (x, A, (y, B, C))


def rotar_izquierda(arbol):
    """Sube el hijo derecho x sobre la raíz y:  y(A, x(B, C))  ->  x(y(A, B), C)."""
    y, A, x_ = arbol
    x, B, C = x_
    return (x, (y, A, B), C)


def delta_rotar_derecha(arbol, f):
    """Lo que dice la fórmula: costo nuevo - costo viejo = (f_y + w(C)) - (f_x + w(A))."""
    y, (x, A, B), C = arbol
    return (f[y - 1] + peso(C, f)) - (f[x - 1] + peso(A, f))


def delta_rotar_izquierda(arbol, f):
    """Espejo: y(A, x(B, C)) -> x(y(A, B), C):  (f_y + w(A)) - (f_x + w(C))."""
    y, A, (x, B, C) = arbol
    return (f[y - 1] + peso(A, f)) - (f[x - 1] + peso(C, f))


# --------------------------------------------------------------------------- #
# La familia que hace fallar a la regla (i) sin límite
# --------------------------------------------------------------------------- #
def frecuencias_decrecientes(n):
    return tuple(range(n, 0, -1))                    # n, n-1, ..., 1: todas distintas


def costo_cadena_decreciente(n):
    """La regla (i) siempre toma la clave 1 de su intervalo: una cadena a la derecha.
    Costo = sum_k (n+1-k) * k = n(n+1)(n+2)/6."""
    return n * (n + 1) * (n + 2) // 6


def cota_superior_optimo(n):
    """Un árbol de altura minima (equilibrado por posición) tiene profundidad <= floor(log2 n),
    así que cuesta a lo sumo W (floor(log2 n) + 1), con W = n(n+1)/2."""
    return n * (n + 1) // 2 * (floor(log2(n)) + 1)


# --------------------------------------------------------------------------- #
# Informe
# --------------------------------------------------------------------------- #
def tablas_texto(f):
    n = len(f)
    c, K = abb_optimo(f)
    lineas = ["c(i, j) con i = fila, j = columna:"]
    for i in range(n):
        lineas.append(f"  i={i}: " + " ".join(f"{c[i][j]:3d}" if j > i else "  ." for j in range(1, n + 1)))
    lineas.append("K(i, j), la mayor raíz óptima:")
    for i in range(n):
        lineas.append(f"  i={i}: " + " ".join(f"{K[i][j]:3d}" if j > i else "  ." for j in range(1, n + 1)))
    return "\n".join(lineas)


def informe():
    for titulo, f, regla in (("Regla (i)", (4, 3, 2), "i"), ("Regla (ii)", (4, 2, 5), "ii")):
        n = len(f)
        print(f"== {titulo}: f = {f} ==")
        print(tablas_texto(f))
        arbol, g, sin = goloso(f, REGLAS[regla])
        opt = abb_optimo(f)[0][0][n]
        print(f"árbol del goloso {en_texto(arbol)}  costo g(0,{n}) = {g}  sin empates: {sin}")
        print(f"óptimo c(0,{n}) = {opt}; raíces óptimas de [0,{n}]: {raices_optimas(f, 0, n)}")
        print("los árboles posibles:", sorted((costo(a, f), en_texto(a)) for a in arboles(0, n)))
        print()

    print("== Regla (ii) en (4, 2, 5): el valor que mira cada candidata ==")
    f = (4, 2, 5)
    pre = prefijos(f)
    for k in (1, 2, 3):
        print(f"  raíz {k}: izquierda {pre[k - 1]}, derecha {pre[3] - pre[k]}, máximo {valor_regla_ii(pre, 0, 3, k)}")

    print("\n== Un ejemplo que rompe las dos reglas a la vez: f = (3, 4, 2, 6) ==")
    f = (3, 4, 2, 6)
    for nombre in ("i", "ii"):
        arbol, g, sin = goloso(f, REGLAS[nombre])
        print(f"regla ({nombre}): {en_texto(arbol)} costo {g} sin empates {sin}")
    print("óptimo:", abb_optimo(f)[0][0][4])

    print("\n== Los más pequeños (distintas entre sí, sin empates) ==")
    for nombre in ("i", "ii"):
        for n in (1, 2, 3):
            h = contraejemplos(nombre, n, 12)
            print(f"regla ({nombre}), n = {n}: {len(h)} contraejemplos con frecuencias en 1..12; "
                  f"primeros {[x[1] for x in h[:4]]}")

    print("\n== (b) La familia decreciente: regla (i) contra el óptimo ==")
    print(f"{'n':>4} {'regla (i)':>10} {'óptimo':>8} {'cociente':>9} {'cota inf.':>9}")
    for n in (3, 4, 8, 16, 32, 64, 128):
        f = frecuencias_decrecientes(n)
        g = goloso(f, REGLAS["i"])[1]
        opt = abb_optimo(f)[0][0][n]
        cota = (n + 2) / (3 * (floor(log2(n)) + 1))
        print(f"{n:>4} {g:>10} {opt:>8} {g / opt:>9.2f} {cota:>9.2f}")


if __name__ == "__main__":
    informe()
