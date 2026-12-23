import math, random, cmath
from lib_fft import *

print("=== Ej 1: DFT de (1,2,3,4) ===")
a = [1, 2, 3, 4]
print("pares   (1,3) -> DFT2:", fft([1, 3]))
print("impares (2,4) -> DFT2:", fft([2, 4]))
y = fft(a)
print("fft      :", [complex(round(z.real, 12), round(z.imag, 12)) for z in y])
print("directa  :", [complex(round(z.real, 12), round(z.imag, 12)) for z in dft(a)])
for x in (1, 1j, -1, -1j):
    print(f"  A({x}) =", 1 + 2*x + 3*x**2 + 4*x**3)

print("\n=== Ej 2: multiplicaciones por potencias de w en la fft ===")
cuenta = 0
def fft_contada(a, signo=1):
    global cuenta
    n = len(a)
    if n == 1:
        return a[:]
    pares, impares = fft_contada(a[0::2], signo), fft_contada(a[1::2], signo)
    y = [0] * n
    for k in range(n // 2):
        cuenta += 1                                    # una multiplicación por w_n^k
        t = raiz(n, signo * k) * impares[k]
        y[k], y[k + n // 2] = pares[k] + t, pares[k] - t
    return y
# recurrencia exacta M(1)=0, M(n)=2M(n/2)+n/2
def M(n):
    return 0 if n == 1 else 2 * M(n // 2) + n // 2
ok = True
for e in range(0, 11):
    n = 2 ** e
    cuenta = 0
    fft_contada([1.0] * n)
    ok &= (cuenta == M(n) == n * e // 2)
    print(f"n=2^{e:<2} contadas={cuenta:6}  M(n)={M(n):6}  (n/2)log2 n={n*e//2:6}")
print("todo coincide:", ok)

print("\n=== Ej 3: DFT dos veces ===")
random.seed(3)
for n in (1, 2, 4, 8, 16, 32):
    a = [random.randint(-9, 9) for _ in range(n)]
    dd = fft(fft(a))
    esperado = [n * a[(-l) % n] for l in range(n)]
    assert max(abs(u - v) for u, v in zip(dd, esperado)) < 1e-8
print("F(F(a)) = n*(a0, a_{n-1}, ..., a1) comprobado para n = 1..32")

def multiplicar_signo_mal(a, b):          # la 3a fft con signo=+1
    m = len(a) + len(b) - 1
    N = 1
    while N < m:
        N *= 2
    fa = fft(a + [0] * (N - len(a)))
    fb = fft(b + [0] * (N - len(b)))
    c = fft([u * v for u, v in zip(fa, fb)], signo=1)
    return [round((z / N).real) for z in c[:m]], N

def predicho(a, b):                        # c'_l = c_{(-l) mod N}, l < m
    c = ingenua(a, b); m = len(c)
    N = 1
    while N < m:
        N *= 2
    cp = c + [0] * (N - m)
    return [cp[(-l) % N] for l in range(m)]

malos = 0; total = 0
for na in range(1, 14):
    for nb in range(1, 14):
        a = [random.randint(1, 9) for _ in range(na)]
        b = [random.randint(1, 9) for _ in range(nb)]
        got, N = multiplicar_signo_mal(a, b)
        assert got == predicho(a, b)
        total += 1; malos += got != ingenua(a, b)
print(f"salida con signo=+1 == prediccion c_(-l mod N) en los {total} pares; "
      f"distinta del producto en {malos}")
ej = [1, 1], [1, 1, 2]
print("ejemplo inadvertido:", ingenua(*ej), "->", multiplicar_signo_mal(*ej)[0])
print("(1+x)(1+x):", ingenua([1,1],[1,1]), "->", multiplicar_signo_mal([1,1],[1,1])[0])
print("(1+x)(1+x+x^2):", ingenua([1,1],[1,1,1]), "->", multiplicar_signo_mal([1,1],[1,1,1])[0])
print("m=2: (1)(3,5):", ingenua([1],[3,5]), "->", multiplicar_signo_mal([1],[3,5])[0])

print("\n=== Ej 4: NTT con p = 998244353 ===")
p = P
print("p primo (division de prueba hasta sqrt):", all(p % q for q in range(2, int(p**0.5) + 1)))
print("p-1 == 119*2^23:", p - 1 == 119 * 2**23, " 119 =", factores_primos(119))
def v2(x):
    c = 0
    while x % 2 == 0:
        x //= 2; c += 1
    return c
print("v2(p-1) =", v2(p - 1), "-> 2^23 | p-1:", (p - 1) % 2**23 == 0, " 2^24 | p-1:", (p - 1) % 2**24 == 0)
g = raiz_primitiva(p)
print("factores primos de p-1:", factores_primos(p - 1), " raiz primitiva g =", g)
w8 = pow(g, (p - 1) // 8, p)
print("w8 = g^((p-1)/8) =", w8)
print("w8^8 =", pow(w8, 8, p), " w8^4 =", pow(w8, 4, p), "(= p-1:", pow(w8, 4, p) == p - 1, ")")
print("ordenes: ", {d: pow(w8, d, p) for d in (1, 2, 4, 8)})
print("potencias w8^k, k=0..7 distintas:", len({pow(w8, k, p) for k in range(8)}) == 8)
w_23 = pow(g, (p - 1) // 2**23, p)
print("w de orden 2^23: w^(2^23) =", pow(w_23, 2**23, p), " w^(2^22) =", pow(w_23, 2**22, p) == p - 1)
# no hay elemento de orden 2^24: ningun x cumple x^(2^24)=1 con x^(2^23)!=1 (probamos g^k)
print("g^((p-1)/2^24) no es entero: (p-1) mod 2^24 =", (p - 1) % 2**24)
