import random, math, time, itertools

def contar_inversiones(A, cuenta=None):
    """Devuelve (A ordenado, número de pares i<j con A[i] > A[j]) en O(n log n)."""
    n = len(A)
    if n <= 1:
        return list(A), 0
    m = n // 2
    L, invL = contar_inversiones(A[:m], cuenta)
    R, invR = contar_inversiones(A[m:], cuenta)
    # combinar: L y R ordenados; cuenta los pares (l, r) con l en L, r en R, l > r
    S, cruzan, p, q = [], 0, 0, 0
    while p < len(L) and q < len(R):
        if cuenta is not None: cuenta[0] += 1
        if L[p] <= R[q]:                 # empate: sale primero el de L; un empate NO es inversión
            S.append(L[p]); p += 1
        else:                            # R[q] < L[p] <= L[p+1] <= ...: R[q] es inversión con los len(L)-p restantes
            S.append(R[q]); q += 1
            cruzan += len(L) - p
    S += L[p:] + R[q:]
    return S, invL + invR + cruzan

def fuerza_bruta(A):
    return sum(1 for i in range(len(A)) for j in range(i + 1, len(A)) if A[i] > A[j])

random.seed(2)
ok = True
for _ in range(3000):
    n = random.randint(0, 60)
    A = [random.randrange(random.choice([2, 5, 10**6])) for _ in range(n)]     # con muchos repetidos
    S, inv = contar_inversiones(A)
    ok &= (inv == fuerza_bruta(A)) and (S == sorted(A))
print("3000 arreglos al azar (con repetidos): coincide con fuerza bruta y devuelve el arreglo ordenado:", ok)
# casos extremos
for n in (0, 1, 2, 7, 100):
    asc = list(range(n)); desc = asc[::-1]; iguales = [5] * n
    print(f"n={n:>3}: ordenado -> {contar_inversiones(asc)[1]}, invertido -> {contar_inversiones(desc)[1]} (n(n-1)/2 = {n*(n-1)//2}), todos iguales -> {contar_inversiones(iguales)[1]}")
# todas las permutaciones de 6 elementos
tot = sum(contar_inversiones(list(p))[1] == fuerza_bruta(p) for p in itertools.permutations(range(6)))
print("todas las 720 permutaciones de 6:", tot, "correctas")
# el ejemplo de la nota: A=[2,4,1,3,5]
print("A=[2,4,1,3,5] ->", contar_inversiones([2, 4, 1, 3, 5])[1], "(pares: (2,1),(4,1),(4,3))")

# escalado: comparaciones vs n log2 n ; y tiempos contra O(n^2)
print(f"\n{'n':>8} {'comparaciones':>14} {'n log2 n':>11} {'cociente':>9} {'t merge (s)':>12} {'t bruta (s)':>12}")
datos = []
random.seed(5)
for k in range(4, 21, 2):
    n = 2 ** k
    A = random.sample(range(10 * n), n)
    c = [0]; t = time.perf_counter(); contar_inversiones(A, c); tm = time.perf_counter() - t
    tb = float("nan")
    if n <= 4096:
        t = time.perf_counter(); fuerza_bruta(A); tb = time.perf_counter() - t
    datos.append((n, c[0], tm, tb))
    print(f"{n:>8} {c[0]:>14} {n*math.log2(n):>11.0f} {c[0]/(n*math.log2(n)):>9.3f} {tm:>12.4f} {tb:>12.4f}")
import json; json.dump(datos, open("ex8_datos.json", "w"))
