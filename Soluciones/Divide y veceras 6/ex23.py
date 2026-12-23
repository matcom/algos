import math
from fractions import Fraction

# ---------- Ej 2: T(n) = 2T(n/2) + n/log2 n, T(1)=1, n = 2^L ----------
def T2(L):
    # T(2^L) por la recurrencia, con Fracciones para comparar exacto
    T = Fraction(1)
    for l in range(1, L + 1):
        n = 2 ** l
        T = 2 * T + Fraction(n, l)          # f(n) = n / log2 n = 2^l / l
    return T
def H(L): return sum(Fraction(1, j) for j in range(1, L + 1))
ok = all(T2(L) == 2 ** L * (1 + H(L)) for L in range(0, 60))
print("Ej2: T(2^L) == 2^L (1 + H_L) para L=0..59:", ok)
print(f"{'L':>3} {'n':>12} {'T(n)/n':>9} {'1+H_L':>8} {'T/(n log2 log2 n)':>18} {'T/(n log2 n)':>13}")
for L in (2, 4, 8, 16, 32, 64, 128, 256, 1024):
    T = T2(L); n = 2 ** L
    r = float(T / n)                         # T(n)/n sin desbordar
    print(f"{L:>3} {'2^'+str(L):>12} {r:>9.3f} {float(1+H(L)):>8.3f} {r / math.log2(L):>18.3f} {r / L:>13.3f}")
# acotación de H_L: ln(L+1) <= H_L <= 1 + ln L
print("ln(L+1) <= H_L <= 1+ln L  (L=1..2000):",
      all(math.log(L + 1) <= float(H(L)) <= 1 + math.log(L) for L in range(1, 2001)))

# ---------- Ej 3: T(n) = 2 T(sqrt n) + log2 n, T(2)=1; n = 2^(2^k) ----------
def T3(k):
    # S(m) = T(2^m) ; m = 2^k ; S(1)=T(2)=1 ; S(2^j) = 2 S(2^(j-1)) + 2^j
    S = 1
    for j in range(1, k + 1): S = 2 * S + 2 ** j
    return S
print("\nEj3: T(2^(2^k)) = 2^k (k+1)?", all(T3(k) == 2 ** k * (k + 1) for k in range(0, 40)))
print(f"{'k':>2} {'n':>14} {'log2 n':>10} {'T(n)':>14} {'log n * (loglog n + 1)':>24}")
for k in range(0, 7):
    m = 2 ** k
    print(f"{k:>2} {'2^'+str(m):>14} {m:>10} {T3(k):>14} {m * (math.log2(m) + 1):>24.0f}")
# Chequeo directo contra la recurrencia en n (enteros exactos, n = 2^(2^k) con k<=4: n=2^16)
def T_dir(n):
    if n <= 2: return 1
    r = math.isqrt(n); assert r * r == n
    return 2 * T_dir(r) + (n.bit_length() - 1)
print("directo con n=2^(2^k), k<=5:", all(T_dir(2 ** (2 ** k)) == T3(k) for k in range(0, 6)))
