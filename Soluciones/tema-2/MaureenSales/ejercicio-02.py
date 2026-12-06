"""Ejercicio 2 — Dos golosos para el árbol binario de búsqueda óptimo

Código extraído de ejercicio-02.md, en el mismo orden en que aparece allí.
Ejecutar con:  python ejercicio-02.py
La salida esperada es la de la sección "Salida" de ejercicio-02.md.
"""

import sys
sys.stdout.reconfigure(encoding="utf-8")   # para que la consola de Windows imprima δ, ≤, ⌈⌉...

# ----------------------------------------------------------------------
# Del md, sección: 1. El problema y la recurrencia
# ----------------------------------------------------------------------

from functools import lru_cache

def prefijos(f):
    pre = [0]
    for x in f:
        pre.append(pre[-1] + x)               # w(i, j) = pre[j] - pre[i]
    return pre

def abb_optimo(f):
    """c(0, n) con la recurrencia de intervalos, y una raíz óptima de cada intervalo."""
    n, pre = len(f), prefijos(f)
    c = [[0] * (n + 1) for _ in range(n + 1)]
    raiz = [[0] * (n + 1) for _ in range(n + 1)]
    for d in range(1, n + 1):                 # d = j - i claves
        for i in range(n - d + 1):
            j = i + d
            mejor = min(range(i + 1, j + 1), key=lambda k: c[i][k - 1] + c[k][j])
            raiz[i][j] = mejor
            c[i][j] = pre[j] - pre[i] + c[i][mejor - 1] + c[mejor][j]
    return c[0][n], raiz

def mas_buscada(f, pre, i, j):
    return max(range(i + 1, j + 1), key=lambda k: f[k - 1])

def mas_equilibrada(f, pre, i, j):
    return min(range(i + 1, j + 1), key=lambda k: max(pre[k - 1] - pre[i], pre[j] - pre[k]))

def goloso(f, regla):
    """Árbol (raíz, izquierdo, derecho) que construye la regla, y su costo."""
    pre = prefijos(f)
    def construir(i, j):
        if i == j:
            return None
        k = regla(f, pre, i, j)
        return (k, construir(i, k - 1), construir(k, j))
    arbol = construir(0, len(f))
    return arbol, costo(arbol, f)

def costo(arbol, f, nivel=1):
    if arbol is None:
        return 0
    k, izq, der = arbol
    return f[k - 1] * nivel + costo(izq, f, nivel + 1) + costo(der, f, nivel + 1)

# ----------------------------------------------------------------------
# Del md, sección: 5. Casos de prueba
# ----------------------------------------------------------------------

import itertools, random

def arboles(i, j):
    """Todos los árboles con las claves i+1..j, como (raíz, izquierdo, derecho)."""
    if i == j:
        yield None
        return
    for k in range(i + 1, j + 1):
        for izq in arboles(i, k - 1):
            for der in arboles(k, j):
                yield (k, izq, der)

def empate_en_ii(f):
    """¿Hay empate en la regla (ii) en algún intervalo que visita el goloso?"""
    pre = prefijos(f)
    def visita(i, j):
        if i == j:
            return False
        vals = sorted(max(pre[k - 1] - pre[i], pre[j] - pre[k]) for k in range(i + 1, j + 1))
        if len(vals) > 1 and vals[0] == vals[1]:
            return True
        k = mas_equilibrada(f, pre, i, j)
        return visita(i, k - 1) or visita(k, j)
    return visita(0, len(f))

# 1) recurrencia contra enumeración
random.seed(2)
for n in range(1, 8):
    for _ in range(30):
        f = [random.randint(0, 9) for _ in range(n)]
        assert abb_optimo(f)[0] == min(costo(a, f) for a in arboles(0, n))
print("recurrencia == enumeración en 210 instancias de 1 a 7 claves")

# 2) las instancias de las secciones 2 y 3
for nombre, regla, f in [("(i) ", mas_buscada, [2, 3, 4]), ("(ii)", mas_equilibrada, [4, 2, 5])]:
    arbol, cg = goloso(f, regla)
    co, raiz = abb_optimo(f)
    print(f"regla {nombre} f = {f}: goloso {arbol} costo {cg}   óptimo {co} (raíz {raiz[0][3]})")
assert goloso([2, 3, 4], mas_buscada)[1] == 16 and abb_optimo([2, 3, 4])[0] == 15
assert goloso([4, 2, 5], mas_equilibrada)[1] == 20 and abb_optimo([4, 2, 5])[0] == 19
assert not empate_en_ii([4, 2, 5])

# ... y son las mínimas: frecuencias distintas en 1..9, sin empates en (ii)
for nombre, regla in [("(i) ", mas_buscada), ("(ii)", mas_equilibrada)]:
    fallos = {}
    for n in (2, 3):
        for f in itertools.permutations(range(1, 10), n):
            f = list(f)
            if regla is mas_equilibrada and empate_en_ii(f):
                continue
            if goloso(f, regla)[1] > abb_optimo(f)[0]:
                fallos.setdefault(n, []).append(f)
    menor = min(fallos[3], key=sum)
    print(f"regla {nombre}: fallos con 2 claves: {len(fallos.get(2, []))};"
          f" con 3 claves: {len(fallos[3])}; el de menor suma: {menor}")

# 3) la rotación: Δ = (f_y + w(C)) - (f_x + w(A))
def rotar_derecha(arbol):
    """Sube el hijo izquierdo x de la raíz y. ((x, A, B), y, C) -> (x, A, (y, B, C))."""
    y, (x, A, B), C = arbol
    return (x, A, (y, B, C))

def peso(arbol, f):
    return 0 if arbol is None else f[arbol[0] - 1] + peso(arbol[1], f) + peso(arbol[2], f)

def claves(arbol):
    return [] if arbol is None else claves(arbol[1]) + [arbol[0]] + claves(arbol[2])

co, raiz = abb_optimo([2, 3, 4])                 # óptimo: 2 en la raíz, 1 y 3 hojas
optimo = (2, (1, None, None), (3, None, None))
rotado = (3, (2, (1, None, None), None), None)    # subir la 3: rotación izquierda
print(f"\nsección 4: óptimo {costo(optimo, [2, 3, 4])}, con la 3 arriba {costo(rotado, [2, 3, 4])}")

comprobadas = 0
for _ in range(3000):
    n = random.randint(2, 9)
    f = [random.randint(0, 20) for _ in range(n)]
    arbol = random.choice(list(itertools.islice(arboles(0, n), 200)))
    if arbol[1] is None:
        continue
    y, (x, A, B), C = arbol
    nuevo = rotar_derecha(arbol)
    assert claves(nuevo) == claves(arbol)        # sigue siendo de búsqueda
    delta = (f[y - 1] + peso(C, f)) - (f[x - 1] + peso(A, f))
    assert costo(nuevo, f) - costo(arbol, f) == delta
    comprobadas += 1
print(f"fórmula de la rotación comprobada en {comprobadas} árboles al azar")

# 4) intercambiar etiquetas rompe el orden
def cambiar_etiquetas(arbol, a, b):
    if arbol is None:
        return None
    k, izq, der = arbol
    k = b if k == a else a if k == b else k
    return (k, cambiar_etiquetas(izq, a, b), cambiar_etiquetas(der, a, b))

malo = cambiar_etiquetas(optimo, 2, 3)
print(f"cambiar las etiquetas 2 y 3 en el óptimo: {malo}, en orden simétrico {claves(malo)}")
assert claves(malo) != sorted(claves(malo))

# 5) con qué frecuencia falla cada regla
print(f"\n{'n':>3} {'regla (i) falla':>16} {'peor cociente':>14} {'regla (ii) falla':>17} {'peor cociente':>14}")
random.seed(9)
for n in (4, 8, 16, 32):
    res = []
    for regla in (mas_buscada, mas_equilibrada):
        fallan, peor = 0, 1.0
        for _ in range(500):
            f = random.sample(range(1, 1000), n)          # distintas entre sí
            g, o = goloso(f, regla)[1], abb_optimo(f)[0]
            fallan += g > o
            peor = max(peor, g / o)
        res += [fallan / 500, peor]
    print(f"{n:3} {res[0]:16.1%} {res[1]:14.3f} {res[2]:17.1%} {res[3]:14.3f}")
