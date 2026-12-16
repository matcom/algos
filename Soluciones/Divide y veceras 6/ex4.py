import math
from math import comb, log2, log, floor, ceil

def trabajo_niveles(x):
    """Modelo real: T(x)=0 si x<1; T(x)=T(x/3)+T(2x/3)+x si x>=1.
    Devuelve el trabajo de cada nivel del árbol: sum de tamaños >= 1 en ese nivel."""
    niveles, i = [], 0
    while True:
        w = 0.0
        for j in range(i + 1):                     # j hijos 'izquierdos' (÷3), i-j 'derechos' (×2/3)
            s = x * (1 / 3) ** j * (2 / 3) ** (i - j)
            if s >= 1: w += comb(i, j) * s
        if w == 0: break
        niveles.append(w); i += 1
    return niveles

print("Modelo real: cota inferior x(floor(log3 x)+1) <= T(x) <= x(floor(log_{3/2} x)+1) y  T(x) >= x log2 x")
ok1 = ok2 = ok3 = True
import random
random.seed(4)
xs = [1, 1.2, 1.5, 2, 2.9, 3, 3.1, 5, 9, 10, 27, 100, 243, 1000, 59049, 10**5, 10**6] + [random.uniform(1, 10**5) for _ in range(300)]
for x in xs:
    T = sum(trabajo_niveles(x))
    lo = x * (floor(log(x, 3) + 1e-12) + 1)
    hi = x * (floor(log(x, 1.5) + 1e-12) + 1)
    ok1 &= (lo <= T * (1 + 1e-9)); ok2 &= (T <= hi * (1 + 1e-9)); ok3 &= (T >= x * log2(x) * (1 - 1e-9))
print("  cota inferior:", ok1, "  cota superior:", ok2, "  T(x) >= x log2 x:", ok3)

# trabajo por nivel de n = 3^10
n = 3 ** 10
w = trabajo_niveles(n)
print("\nn = 3^10 = 59049: niveles", len(w), " log3 n =", log(n, 3), " log_{3/2} n =", round(log(n, 1.5), 2))
print("trabajo/n por nivel:", [round(v / n, 3) for v in w])
print("T(n)/n =", round(sum(w) / n, 3), "  T(n)/(n log2 n) =", round(sum(w) / (n * log2(n)), 3))

# Modelo entero: T(n) = T(ceil(n/3)) + T(floor(2n/3)) + n, T(1)=1
N = 10 ** 6
T = [0] * (N + 1); T[1] = 1
for m in range(2, N + 1):
    T[m] = T[-(-m // 3)] + T[(2 * m) // 3] + m
def log3ceil(n):                       # ceil(log_3 n) exacto
    k, p = 0, 1
    while p < n: p *= 3; k += 1
    return k
ok = all(T[m] >= m * log3ceil(m) for m in range(2, N + 1))
print("\nEnteros: T(n) >= n·ceil(log3 n) para 2 <= n <= 10^6:", ok)
print(f"{'n':>9} {'T(n)/n':>8} {'log3 n':>7} {'log2 n':>7} {'log1.5 n':>8} {'T/(n log2 n)':>13}")
for m in (10**2, 10**3, 10**4, 10**5, 10**6):
    print(f"{m:>9} {T[m]/m:>8.2f} {log(m,3):>7.2f} {log2(m):>7.2f} {log(m,1.5):>8.2f} {T[m]/(m*log2(m)):>13.3f}")
H = log2(3) - 2/3
print("entropía H(1/3) = log2 3 - 2/3 =", round(H, 4), " 1/H =", round(1 / H, 4))
