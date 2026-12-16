"""Funciones del capítulo «Divide y vencerás y recurrencias», extraídas tal cual de notas.md."""
import math, os, random, sys, time
from collections import defaultdict
from functools import lru_cache

def a_digitos(x):
    return [int(c) for c in reversed(str(x))]

def a_entero(d):
    return int("".join(map(str, reversed(d))))

def recortar(r):                                     # quita ceros a la izquierda
    while len(r) > 1 and r[-1] == 0:
        r.pop()
    return r

def sumar(x, y):
    r, acarreo = [], 0
    for i in range(max(len(x), len(y))):
        s = (x[i] if i < len(x) else 0) + (y[i] if i < len(y) else 0) + acarreo
        r.append(s % 10)
        acarreo = s // 10
    return r + [acarreo] if acarreo else r

def restar(x, y):                                    # supone x >= y
    r, prestado = [], 0
    for i in range(len(x)):
        s = x[i] - (y[i] if i < len(y) else 0) - prestado
        prestado = 1 if s < 0 else 0
        r.append(s + 10 * prestado)
    return recortar(r)

def desplazar(x, k):                                 # x por 10^k
    return [0] * k + x

def escolar(x, y, cuenta):
    r = [0] * (len(x) + len(y))
    for i, xi in enumerate(x):
        acarreo = 0
        for j, yj in enumerate(y):
            cuenta[0] += 1                           # una multiplicación de un dígito
            s = r[i + j] + xi * yj + acarreo
            r[i + j], acarreo = s % 10, s // 10
        r[i + len(y)] += acarreo
    return recortar(r)

def partir(x, y):
    n = max(len(x), len(y))
    x, y = x + [0] * (n - len(x)), y + [0] * (n - len(y))
    m = n // 2
    return n, m, x[m:], x[:m], y[m:], y[:m]

def cuatro_productos(x, y, cuenta):
    if max(len(x), len(y)) == 1:
        return escolar(x, y, cuenta)
    n, m, a, b, c, d = partir(x, y)
    ac, ad = cuatro_productos(a, c, cuenta), cuatro_productos(a, d, cuenta)
    bc, bd = cuatro_productos(b, c, cuenta), cuatro_productos(b, d, cuenta)
    r = sumar(sumar(desplazar(ac, 2 * m), desplazar(sumar(ad, bc), m)), bd)
    return recortar(r)

def numero(n):                                       # n dígitos al azar
    return a_digitos(random.randrange(10 ** (n - 1), 10 ** n))

def karatsuba(x, y, cuenta, umbral=1, niveles=None, prof=0):
    n = max(len(x), len(y))
    if niveles is not None:
        niveles[prof].append(n)                      # para la figura del árbol
    if n <= umbral:
        return escolar(x, y, cuenta)
    n, m, a, b, c, d = partir(x, y)
    ac = karatsuba(a, c, cuenta, umbral, niveles, prof + 1)
    bd = karatsuba(b, d, cuenta, umbral, niveles, prof + 1)
    s = karatsuba(sumar(a, b), sumar(c, d), cuenta, umbral, niveles, prof + 1)
    medio = restar(restar(s, ac), bd)                # ad + bc
    return recortar(sumar(sumar(desplazar(ac, 2 * m), desplazar(medio, m)), bd))

def suma_mitades(x, n):                      # a + b al partir x como lo hace partir()
    d = a_digitos(x) + [0] * (n - len(str(x)))
    return a_entero(sumar(d[n // 2:], d[:n // 2]))

def medir(f, x, y, repeticiones):
    mejor = float("inf")
    for _ in range(repeticiones):
        inicio = time.perf_counter()
        f(x, y, [0])
        mejor = min(mejor, time.perf_counter() - inicio)
    return mejor

def cruce(lento, rapido):
    """El menor n > 16 desde el que `rapido` gana siempre (hasta 16, mismo código)."""
    desde = None
    for (n, a), (_, b) in zip(tiempos[lento], tiempos[rapido]):
        if n <= 16:
            continue
        if b >= a:
            desde = None
        elif desde is None:
            desde = n
    return desde

def trabajo_por_nivel(a, b, d, n):
    """El trabajo de cada nivel del árbol de aT(n/b) + n^d, hasta tamaño 1."""
    niveles, tam, nodos = [], n, 1
    while tam >= 1:
        niveles.append(nodos * tam ** d)
        tam, nodos = tam / b, nodos * a
    return niveles

def seleccionar_ingenuo(A, k, cuenta):
    while True:                              # sin recursión: la entrada ordenada
        x = A[0]                             # la haría de profundidad n
        menores = [a for a in A if a < x]
        iguales = [a for a in A if a == x]
        cuenta[0] += len(A)                  # una comparación por elemento y ronda
        if k < len(menores):
            A = menores
        elif k < len(menores) + len(iguales):
            return x
        else:
            k -= len(menores) + len(iguales)
            A = [a for a in A if a > x]

def ordenar_grupo(G, cuenta):                # inserción, contando comparaciones
    G = list(G)
    for i in range(1, len(G)):
        j = i
        while j > 0:
            cuenta[0] += 1
            if G[j] >= G[j - 1]:
                break
            G[j], G[j - 1] = G[j - 1], G[j]
            j -= 1
    return G

def pivote(A, cuenta, g=5, niveles=None, prof=0):
    """La mediana de las medianas de los grupos de g."""
    medianas = []
    for i in range(0, len(A), g):
        G = ordenar_grupo(A[i:i + g], cuenta)
        medianas.append(G[(len(G) - 1) // 2])
    return seleccionar(medianas, (len(medianas) - 1) // 2, cuenta, g, niveles, prof)

def seleccionar(A, k, cuenta, g=5, niveles=None, prof=0):
    """El k-ésimo menor de A; k = 0 es el mínimo."""
    if niveles is not None:
        niveles[prof] += len(A)              # para la figura del final
    if len(A) <= g:
        return ordenar_grupo(A, cuenta)[k]
    x = pivote(A, cuenta, g, niveles, prof + 1)
    menores, iguales, mayores = [], [], []
    for a in A:
        cuenta[0] += 1
        if a < x:
            menores.append(a)
        else:
            cuenta[0] += 1
            (iguales if a == x else mayores).append(a)
    if k < len(menores):
        return seleccionar(menores, k, cuenta, g, niveles, prof + 1)
    if k < len(menores) + len(iguales):
        return x
    return seleccionar(mayores, k - len(menores) - len(iguales), cuenta, g,
                       niveles, prof + 1)

def reparto(A, g=5):
    """El tamaño de las cubetas de menores y de mayores en el primer nivel."""
    x = pivote(A, [0], g)
    return sum(a < x for a in A), sum(a > x for a in A)

def construida(g, grupos):
    """grupos impar: (grupos-1)/2 grupos todo chicos, el resto con (g-1)/2 chicos."""
    A, chico, grande = [], 0, 10 ** 6
    for t in range(grupos):
        chicos = g if t < (grupos - 1) // 2 else (g - 1) // 2
        A += list(range(chico, chico + chicos))
        A += list(range(grande, grande + g - chicos))
        chico, grande = chico + chicos, grande + g - chicos
    return A

def comparaciones_por_elemento(g, n, tipo):
    """Seleccionar la mediana; la entrada al azar depende solo de n."""
    A = random.Random(n).sample(range(10 * n), n) if tipo == "azar" else list(range(n))
    cuenta = [0]
    assert seleccionar(A, n // 2, cuenta, g) == sorted(A)[n // 2]
    return cuenta[0] / n

@lru_cache(None)
def cota(n, g):
    """La recurrencia de la mediana de medianas con grupos de g."""
    if n < 140:
        return n
    medianas = -(-n // g)                                # techo de n / g
    lado = n - (g + 1) // 2 * (-(-medianas // 2) - 2)    # n menos los descartados
    return cota(medianas, g) + cota(lado, g) + n
