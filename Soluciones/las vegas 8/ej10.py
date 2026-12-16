import random, math, time
from lib_lv import *

def construir(n, indices):
    """Entrada de n distintos tal que, si en la llamada t (tamaño n-t+1) el pivote es la posición indices[t],
    cada pivote es el mínimo del subarreglo actual (todas las particiones salen 0 | n-1)."""
    L = [n - 1]
    for m in range(2, n + 1):
        L.insert(indices[m], n - m)          # indices[m] = posición elegida cuando el tamaño es m
    return L

print("=== Ej 10, parte 1: adversario que ve las monedas de random.choice ===")
n = 600
semilla = 12345
# el adversario conoce las monedas: simula las llamadas a random.choice para tamaños n, n-1, ..., 2
random.seed(semilla)
indices = {}
for m in range(n, 1, -1):
    indices[m] = random.choice(range(m))     # random.choice(A) consume los mismos bits que con una lista de largo m
x = construir(n, indices)
assert sorted(x) == list(range(n))
random.seed(semilla)                          # el algoritmo corre con las mismas monedas
c_ataque = comparaciones(x, random.choice)
print(f"  n={n}: comparaciones con la entrada del adversario = {c_ataque}   n(n-1)/2 = {n*(n-1)//2}   igual: {c_ataque == n*(n-1)//2}")
# la misma entrada con otras monedas (semillas distintas): la garantía de la sección 5 vuelve a valer
costes = []
for s in range(200):
    random.seed(1000 + s)
    costes.append(comparaciones(x, random.choice))
form = 2 * (n + 1) * sum(1 / k for k in range(1, n + 1)) - 4 * n
print(f"  misma entrada, 200 monedas nuevas: media {sum(costes)/len(costes):.0f}  máx {max(costes)}  (formula {form:.0f})")
# varias semillas del adversario
ok = True
for s in (0, 1, 2, 3, 42, 99999):
    random.seed(s)
    ind = {m: random.choice(range(m)) for m in range(n, 1, -1)}
    y = construir(n, ind)
    random.seed(s)
    ok &= comparaciones(y, random.choice) == n * (n - 1) // 2
print("  funciona para 6 semillas distintas:", ok)

print("\n=== Ej 10, parte 2: barajar con random.seed(0) y luego pivote = primero ===")
def ordenar_barajando(A):
    B = list(A)
    random.seed(0)
    random.shuffle(B)
    c = [0]
    assert quicksort(B, primero, c) == sorted(A)
    return c[0]

for n in (200, 1000):
    idx = list(range(n))
    random.seed(0); random.shuffle(idx)       # idx[j] = posición de la entrada que acaba en la posición j
    x = [0] * n
    for j, i in enumerate(idx):
        x[i] = j                              # tras barajar, x queda ordenada
    random.seed(0); B = list(x); random.shuffle(B)
    assert B == list(range(n))
    casos = {"entrada del adversario": ordenar_barajando(x),
             "ordenada": ordenar_barajando(list(range(n))),
             "inversa": ordenar_barajando(list(range(n))[::-1])}
    rnd = [ordenar_barajando(random.sample(range(n), n)) for _ in range(10)]
    print(f"  n={n}: " + ", ".join(f"{k}: {v}" for k, v in casos.items())
          + f", al azar (media 10): {sum(rnd)/10:.0f}, n(n-1)/2 = {n*(n-1)//2}")
