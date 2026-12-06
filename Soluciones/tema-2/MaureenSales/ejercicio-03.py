"""Ejercicio 3 — De Monte Carlo a Las Vegas con un verificador

Código extraído de ejercicio-03.md, en el mismo orden en que aparece allí.
Ejecutar con:  python ejercicio-03.py
La salida esperada es la de la sección "Salida" de ejercicio-03.md.
"""

import sys
sys.stdout.reconfigure(encoding="utf-8")   # para que la consola de Windows imprima δ, ≤, ⌈⌉...

# ----------------------------------------------------------------------
# Del md, sección: 2. (a) Repetir hasta que el verificador apruebe
# ----------------------------------------------------------------------

def las_vegas(x, M, V):
    """Corre M con monedas nuevas hasta que V aprueba. Devuelve el objeto y las corridas."""
    corridas = 0
    while True:
        corridas += 1
        y = M(x)                 # cada llamada tira sus propias monedas
        if V(x, y):
            return y, corridas

# ----------------------------------------------------------------------
# Del md, sección: 6. Casos de prueba
# ----------------------------------------------------------------------

import math, random
from collections import deque

# 1) Monte Carlo sintético: acierta con probabilidad p
def mc_sintetico(p, rng):
    return lambda x: "bien" if rng.random() < p else "mal"
verifica = lambda x, y: y == "bien"

print(f"{'p':>6} {'E[N] medido':>12} {'1/p':>7}")
rng = random.Random(3)
for p in (0.5, 0.1, 0.01):
    M = mc_sintetico(p, rng)
    media = sum(las_vegas(None, M, verifica)[1] for _ in range(20000)) / 20000
    print(f"{p:6} {media:12.2f} {1 / p:7.1f}")

# las mismas monedas en cada corrida: si la primera falla, fallan todas
def mc_misma_moneda(p, semilla):
    return lambda x: "bien" if random.Random(semilla).random() < p else "mal"
atascadas = 0
for semilla in range(1000):
    M = mc_misma_moneda(0.3, semilla)
    if not any(verifica(None, M(None)) for _ in range(100)):
        atascadas += 1
print(f"monedas repetidas, p = 0.3: {atascadas} de 1000 no aprueban en 100 corridas"
      f" (con monedas nuevas: {1000 * 0.7 ** 100:.1e} esperadas)")

def karger(n, aristas, rng):
    padre = list(range(n))
    def raiz(x):
        while padre[x] != x:
            padre[x] = padre[padre[x]]
            x = padre[x]
        return x
    orden = aristas[:]
    rng.shuffle(orden)
    vertices = n
    for u, v in orden:
        if vertices == 2:
            break
        a, b = raiz(u), raiz(v)
        if a != b:
            padre[b] = a
            vertices -= 1
    return [(u, v) for u, v in aristas if raiz(u) != raiz(v)]

def flujo_max(n, aristas, s, t, trabajo):
    cap = [dict() for _ in range(n)]
    for u, v in aristas:
        cap[u][v] = cap[u].get(v, 0) + 1
        cap[v][u] = cap[v].get(u, 0) + 1
    valor = 0
    while True:
        previo = {s: None}
        cola = deque([s])
        while cola and t not in previo:
            u = cola.popleft()
            for v, c in cap[u].items():
                trabajo[0] += 1
                if c > 0 and v not in previo:
                    previo[v] = u
                    cola.append(v)
        if t not in previo:
            return valor
        v = t
        while previo[v] is not None:
            u = previo[v]
            cap[u][v] -= 1
            cap[v][u] += 1
            v = u
        valor += 1

def lambda_por_flujos(n, aristas, trabajo):
    grado = [0] * n
    for u, v in aristas:
        grado[u] += 1; grado[v] += 1
    s = min(range(n), key=grado.__getitem__)          # grado mínimo
    return min(flujo_max(n, aristas, s, t, trabajo) for t in range(n) if t != s)

def multigrafo(n, extra, rng):
    E = [(v, rng.randrange(v)) for v in range(1, n)]   # un árbol: conexo
    E += [tuple(rng.sample(range(n), 2)) for _ in range(extra)]
    return E

rng = random.Random(15)
print(f"\n{'n':>3} {'m':>4} {'corridas medias':>16} {'cota n(n-1)/2':>14} "
      f"{'trabajo LV / verificador solo':>30}")
for n, extra in [(6, 8), (8, 14), (10, 25), (12, 40)]:
    corridas_tot, cociente_tot, G = 0, 0, 40
    for _ in range(G):
        E = multigrafo(n, extra, rng)
        trabajo_solo = [0]
        lam = lambda_por_flujos(n, E, trabajo_solo)
        trabajo = [0]
        def V(x, corte):                               # el verificador del enunciado
            return len(corte) == lambda_por_flujos(n, E, trabajo)
        corte, corridas = las_vegas(None, lambda x: karger(n, E, rng), V)
        assert len(corte) == lam                       # Las Vegas: siempre correcto
        corridas_tot += corridas
        cociente_tot += trabajo[0] / trabajo_solo[0]
    print(f"{n:3} {len(E):4} {corridas_tot / G:16.2f} {n * (n - 1) // 2:14} "
          f"{cociente_tot / G:30.2f}")

class SinPresupuesto(Exception):
    pass

def quickselect(A, k, rng, presupuesto):
    """El k-ésimo menor (k desde 0). Cuenta comparaciones y se rinde si pasa el presupuesto."""
    comps = 0
    while True:
        if len(A) == 1:
            return A[0], comps
        pivote = A[rng.randrange(len(A))]
        menores = [x for x in A if x < pivote]
        mayores = [x for x in A if x > pivote]
        comps += len(A) - 1
        if comps > presupuesto:
            raise SinPresupuesto
        if k < len(menores):
            A = menores
        elif k >= len(A) - len(mayores):
            k -= len(A) - len(mayores)
            A = mayores
        else:
            return pivote, comps

n = 2000
A = random.Random(4).sample(range(10 ** 6), n)
mediana = sorted(A)[n // 2]
T = 8 * n
rng = random.Random(8)

def truncado(x):                                       # Monte Carlo: termina en 2T
    try:
        return quickselect(A, n // 2, rng, 2 * T)
    except SinPresupuesto:
        return "no sé"

def acepta(x, y):                                      # verificador O(1)
    return y != "no sé"

libre = [quickselect(A, n // 2, rng, math.inf)[1] for _ in range(3000)]
no_se = sum(truncado(None) == "no sé" for _ in range(3000))
ida_vuelta = []
for _ in range(3000):
    (valor, comps), corridas = las_vegas(None, truncado, acepta)
    assert valor == mediana
    ida_vuelta.append(comps + 2 * T * (corridas - 1))  # las corridas tiradas gastaron 2T
print(f"\nquickselect libre: {sum(libre) / len(libre) / n:.2f} n comparaciones en promedio"
      f" (cota T = 8n)")
print(f"truncado en 2T = 16n: 'no sé' en {no_se} de 3000 (Markov permite hasta 1500)")
print(f"ida y vuelta: {sum(ida_vuelta) / len(ida_vuelta) / n:.2f} n en promedio (cota 4T = 32n)")
