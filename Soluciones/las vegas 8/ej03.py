import math, random, json
import numpy as np
from lib_lv import *

N = 2000
# E[n][k] = esperanza exacta de comparaciones de quickselect (distintos) para n elementos y rango k (0-indexado)
#   E[n][k] = (n-1) + (1/n) * ( sum_{r=k+1}^{n-1} E[r][k] + sum_{r=0}^{k-1} E[n-1-r][k-1-r] )
E = np.zeros((N + 1, N + 1))
S = np.zeros((N + 2, N + 1))        # S[r+1][k] = sum_{r'<=r} E[r'][k]  (sumas acumuladas por columna)
DS = np.zeros((N + 1, N + 1))       # DS[d][b+1] = sum_{b'<=b} E[b'+d][b']  (diagonales a-b=d)
for n in range(1, N + 1):
    ks = np.arange(n)
    A = S[n, ks] - S[ks + 1, ks]                       # sum_{r=k+1}^{n-1} E[r][k]
    B = np.zeros(n)
    B[1:] = DS[n - ks[1:], ks[1:]]                     # sum_{r=0}^{k-1} E[n-1-r][k-1-r]
    E[n, :n] = (n - 1) + (A + B) / n
    S[n + 1, :] = S[n, :]
    S[n + 1, :n] += E[n, :n]
    for k in range(n):                                 # actualizar diagonales d = n-k con b = k
        d = n - k
        DS[d, k + 1] = DS[d, k] + E[n, k]

T = [E[n, :n].max() for n in range(1, N + 1)]          # T(n) = max_k E_k(n)
print("n=1..8  T(n):", [round(float(t), 4) for t in T[:8]])
ok = all(T[n - 1] <= 4 * n - 3 + 1e-9 for n in range(1, N + 1))
print("T(n) <= 4n - 3 para todo n = 1..2000:", ok)
for n in (10, 100, 500, 1000, 2000):
    k = int(E[n, :n].argmax())
    print(f"  n={n:5}: T(n)={T[n-1]:10.2f}  T/n={T[n-1]/n:.4f}  4n-3={4*n-3}  argmax k={k} (n/2={n//2})  "
          f"E_0/n={E[n,0]/n:.3f}  E_(n-1)/n={E[n,n-1]/n:.3f}")
print("  limite teorico de T(n)/n (mediana) = 2 + 2 ln 2 =", round(2 + 2 * math.log(2), 4))

# recurrencia del enunciado: T(n) <= n-1 + (1/n) sum_r T(max(r,n-1-r)), con la suma exacta
def S_max(n):
    return sum(max(r, n - 1 - r) for r in range(n))
print("  S(n)=sum max(r,n-1-r):  par (3n^2-2n)/4 ->", all(S_max(n) == (3*n*n - 2*n)//4 for n in range(2, 300, 2)),
      "  impar (3n^2-2n-1)/4 ->", all(S_max(n) == (3*n*n - 2*n - 1)//4 for n in range(1, 300, 2)))
Tn = [0.0]
ok2 = True
for n in range(1, 400):                                 # la cota de recurrencia R(n) = n-1 + (1/n) sum R(max) crece como 3n
    Tn.append((n - 1) + sum(Tn[max(r, n - 1 - r)] for r in range(n)) / n)
print("  R(n) (recurrencia con igualdad) para n=400-1:", round(Tn[-1], 1), " 4n-3 =", 4 * 399 - 3, " R<=4n-3:",
      all(Tn[n] <= 4 * n - 3 + 1e-9 for n in range(1, 400)))

# comprobación contra el quickselect de la conferencia (simulación)
random.seed(3)
n = 1000
A = random.sample(range(10 ** 6), n)
for k in (0, 500, 999):
    c = [0]
    R = 400
    for _ in range(R):
        quickselect(A, k, c)
    print(f"  simulación n=1000 k={k}: {c[0]/R/n:.3f}  exacto: {E[n,k]/n:.3f}")
json.dump({"T_sobre_n": [float(T[n-1]/n) for n in range(1, N + 1)]}, open("ej03_datos.json", "w"))
