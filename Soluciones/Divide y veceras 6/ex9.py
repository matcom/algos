import random, math, itertools, json

def kesimo(A, B, k, cuenta=None):
    """k-ésimo menor (k = 0 es el mínimo) de la unión de A y B, ambos ordenados.
       Cada paso compara UNA vez y descarta h = min(largo, K//2) elementos, con K = k+1."""
    a0, b0 = 0, 0                                   # A[a0:], B[b0:] siguen en juego
    pasos = 0
    while True:
        la, lb = len(A) - a0, len(B) - b0
        if la == 0: return B[b0 + k], pasos
        if lb == 0: return A[a0 + k], pasos
        if k == 0:
            if cuenta is not None: cuenta[0] += 1
            return min(A[a0], B[b0]), pasos
        K = k + 1
        i, j = min(la, K // 2), min(lb, K // 2)
        if cuenta is not None: cuenta[0] += 1
        pasos += 1
        if A[a0 + i - 1] <= B[b0 + j - 1]:          # A[a0..a0+i-1] están todos entre los k menores
            a0 += i; k -= i
        else:                                        # B[b0..b0+j-1] también
            b0 += j; k -= j

# 1) exhaustivo con repetidos: n, m pequeños, alfabeto {0,1,2,3}
ok, casos = True, 0
for la in range(0, 6):
    for lb in range(0, 6):
        if la + lb == 0: continue
        for A in itertools.combinations_with_replacement(range(4), la):
            for B in itertools.combinations_with_replacement(range(4), lb):
                U = sorted(A + B)
                for k in range(la + lb):
                    ok &= kesimo(list(A), list(B), k)[0] == U[k]; casos += 1
print(f"exhaustivo (largos 0..5, alfabeto 4, todas las k): {casos} casos, todos correctos: {ok}")

# 2) aleatorio con largos distintos y repetidos; y cota de comparaciones ceil(log2 K) + 1
random.seed(9); peor_exceso = -10; viol = 0; ok = True
for _ in range(20000):
    la, lb = random.randint(0, 400), random.randint(0, 400)
    if la + lb == 0: continue
    A = sorted(random.randrange(random.choice([5, 50, 10**6])) for _ in range(la))
    B = sorted(random.randrange(random.choice([5, 50, 10**6])) for _ in range(lb))
    k = random.randrange(la + lb)
    c = [0]; v, _ = kesimo(A, B, k, c)
    ok &= v == sorted(A + B)[k]
    cota = math.ceil(math.log2(k + 1)) + 1
    viol += c[0] > cota; peor_exceso = max(peor_exceso, c[0] - cota)
print("20000 pares al azar con repetidos y largos distintos: correctos =", ok,
      "| violaciones de ceil(log2 K)+1:", viol, "| máx(comparaciones - cota) =", peor_exceso)

# 3) dos arreglos de largo n: peor número de comparaciones sobre muchas k vs. log2(2n)
print(f"\n{'n':>8} {'máx comparaciones':>18} {'ceil(log2 2n)+1':>16} {'log2 n':>7}")
datos = []
for e in range(1, 21):
    n = 2 ** e
    A = sorted(random.sample(range(10 * n), n)); B = sorted(random.sample(range(10 * n), n))
    peor = 0
    for k in set([0, 1, n - 1, n, 2 * n - 1, 2 * n - 2] + [random.randrange(2 * n) for _ in range(60)]):
        c = [0]; v, _ = kesimo(A, B, k, c)
        peor = max(peor, c[0])
    datos.append((n, peor))
    if e in (1, 2, 4, 8, 12, 16, 20): print(f"{n:>8} {peor:>18} {math.ceil(math.log2(2*n)) + 1:>16} {e:>7}")
json.dump(datos, open("ex9_datos.json", "w"))
# un ejemplo trazado
A = [1, 3, 5, 7, 9, 11, 13, 15]; B = [2, 4, 6, 8, 10, 12, 14, 16]
print("\nmediana (k = n-1 = 7) de", A, "y", B, "->", kesimo(A, B, 7))
