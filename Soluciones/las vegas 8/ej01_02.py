import math, random
from fractions import Fraction as F
from lib_lv import *

def H(n):
    return sum(F(1, k) for k in range(1, n + 1))

# ---------------- Ej 1: enumeración exacta para n = 3 ----------------
print("=== Ej 1 ===")
def enumerar(elementos):
    """Todas las secuencias de pivotes posibles: lista de (secuencia, probabilidad, comparaciones)."""
    A = sorted(elementos)
    if len(A) <= 1:
        return [((), F(1), 0)]
    res = []
    for x in A:
        menores = [a for a in A if a < x]; mayores = [a for a in A if a > x]
        for sm, pm, cm in enumerar(menores):
            for sM, pM, cM in enumerar(mayores):
                res.append(((x,) + sm + sM, F(1, len(A)) * pm * pM, (len(A) - 1) + cm + cM))
    return res

maneras = enumerar([1, 2, 3])
for seq, p, c in maneras:
    print(f"  pivotes {seq}: prob {p}, comparaciones {c}")
print("  suma de probabilidades:", sum(p for _, p, _ in maneras))
esperado = sum(p * c for _, p, c in maneras)
print("  E[C] exacto =", esperado, " formula 2(n+1)H_n-4n =", 2 * 4 * H(3) - 12)

# recurrencia exacta E(n) = (n-1) + (1/n) sum_r (E(r) + E(n-1-r)) frente a la formula, en Fractions
E = [F(0)]
for n in range(1, 41):
    E.append((n - 1) + F(1, n) * sum(E[r] + E[n - 1 - r] for r in range(n)))
print("  recurrencia == 2(n+1)H_n-4n exacta para n = 1..40:",
      all(E[n] == 2 * (n + 1) * H(n) - 4 * n for n in range(1, 41)))
# 2 ln n >= formula
print("  formula <= 2 n ln n para n=1..40:", all(float(E[n]) <= 2 * n * math.log(n) + 1e-12 for n in range(1, 41)))

# ---------------- Ej 2: E[P_k] ----------------
print("\n=== Ej 2 ===")
def EP(n, k):                      # k = 1..n
    return 2 * (H(k) + H(n + 1 - k)) - 4

# 1) forma cerrada = suma de probabilidades 2/(|j-k|+1)
for n in (1, 2, 3, 7, 20):
    for k in range(1, n + 1):
        assert EP(n, k) == sum(F(2, abs(j - k) + 1) for j in range(1, n + 1) if j != k)
print("  E[P_k] = 2(H_k + H_{n+1-k}) - 4 == suma de 2/(|j-k|+1): ok")
# 2) maximo / minimo
for n in (2, 3, 4, 5, 10, 11, 50, 51):
    v = [EP(n, k) for k in range(1, n + 1)]
    mx, mn = max(v), min(v)
    arg_mx = [k for k in range(1, n + 1) if v[k - 1] == mx]
    arg_mn = [k for k in range(1, n + 1) if v[k - 1] == mn]
    print(f"  n={n:3}: max en k={arg_mx}  (valor {float(mx):.3f})   min en k={arg_mn} (valor {float(mn):.3f} = 2H_n-2 = {float(2*H(n)-2):.3f})")
# 3) suma = 2 E[C]
for n in (1, 2, 3, 10, 100):
    s = sum(EP(n, k) for k in range(1, n + 1))
    assert s == 2 * (2 * (n + 1) * H(n) - 4 * n) == 4 * (n + 1) * H(n) - 8 * n
print("  sum_k E[P_k] = 4(n+1)H_n - 8n = 2 * (2(n+1)H_n - 4n): ok")
print("  sum_k H_k = (n+1)H_n - n:", all(sum(H(k) for k in range(1, n + 1)) == (n + 1) * H(n) - n for n in (1, 5, 30)))

# 4) simulación con el quicksort de la conferencia: cuántas comparaciones involucran a cada rango
random.seed(11)
n, R = 20, 60_000
acum = [0] * n
tot = 0
for _ in range(R):
    A = random.sample(range(n), n)
    reg = []
    cuenta = [0]
    quicksort(A, al_azar, cuenta, reg)
    tot += cuenta[0]
    for x, B in reg:
        acum[x] += len(B) - 1                    # el pivote x participa en len(B)-1 comparaciones
        for a in B:
            if a != x:
                acum[a] += 1                     # cada otro elemento, en una
sim = [a / R for a in acum]
teo = [float(EP(n, k)) for k in range(1, n + 1)]
print("  simulación (n=20, 60 000 corridas): max |sim - teoria| =", round(max(abs(s - t) for s, t in zip(sim, teo)), 3))
print("  sum sim =", round(sum(sim), 2), " 2*media comparaciones =", round(2 * tot / R, 2),
      " 2*formula =", round(2 * float(2 * (n + 1) * H(n) - 4 * n), 2))
import json; json.dump({"n": n, "sim": sim, "teo": teo}, open("ej02_datos.json", "w"))
