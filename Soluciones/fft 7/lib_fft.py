"""Funciones de la conferencia (copiadas tal cual) para reutilizarlas en las comprobaciones."""
import cmath, math, random

def ingenua(a, b):
    c = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            c[i + j] += x * y
    return c

def raiz(n, k):
    return cmath.exp(2j * math.pi * k / n)

def dft(a, signo=1):
    n = len(a)
    return [sum(a[j] * raiz(n, signo * j * k) for j in range(n)) for k in range(n)]

def fft(a, signo=1):
    n = len(a)
    if n == 1:
        return a[:]
    pares, impares = fft(a[0::2], signo), fft(a[1::2], signo)
    y = [0] * n
    for k in range(n // 2):
        t = raiz(n, signo * k) * impares[k]
        y[k], y[k + n // 2] = pares[k] + t, pares[k] - t
    return y

def multiplicar(a, b):
    m = len(a) + len(b) - 1
    N = 1
    while N < m:
        N *= 2
    fa = fft(a + [0] * (N - len(a)))
    fb = fft(b + [0] * (N - len(b)))
    c = fft([u * v for u, v in zip(fa, fb)], signo=-1)
    return [round((z / N).real) for z in c[:m]]

def invertir_bits(n):
    b = n.bit_length() - 1
    return [int(format(p, f"0{b}b")[::-1], 2) if b else 0 for p in range(n)]

def fft_iter(a, signo=1, registro=None):
    n = len(a)
    a = [a[r] for r in invertir_bits(n)]
    m = 2
    while m <= n:
        w = [raiz(m, signo * k) for k in range(m // 2)]
        etapa = []
        for s in range(0, n, m):
            for k in range(m // 2):
                i, j = s + k, s + k + m // 2
                t = w[k] * a[j]
                a[i], a[j] = a[i] + t, a[i] - t
                etapa.append((i, j, k, m))
        if registro is not None:
            registro.append(etapa)
        m *= 2
    return a

def exacto(a, b):
    s = (max(max(a), max(b)) ** 2 * min(len(a), len(b))).bit_length() + 1
    A = B = 0
    for x in reversed(a):
        A = (A << s) | x
    for x in reversed(b):
        B = (B << s) | x
    C, mascara = A * B, (1 << s) - 1
    return [(C >> (s * i)) & mascara for i in range(len(a) + len(b) - 1)]

def con_floats(a, b):
    m = len(a) + len(b) - 1
    N = 1
    while N < m:
        N *= 2
    fa, fb = fft_iter(a + [0] * (N - len(a))), fft_iter(b + [0] * (N - len(b)))
    return [(z / N).real for z in fft_iter([u * v for u, v in zip(fa, fb)], -1)[:m]]

def factores_primos(n):
    f, q = [], 2
    while q * q <= n:
        if n % q == 0:
            f.append(q)
            while n % q == 0:
                n //= q
        q += 1
    return f + [n] if n > 1 else f

def raiz_primitiva(p):
    g = 2
    while any(pow(g, (p - 1) // q, p) == 1 for q in factores_primos(p - 1)):
        g += 1
    return g

def ntt(a, w, p):
    n = len(a)
    if n == 1:
        return a[:]
    pares, impares = ntt(a[0::2], w * w % p, p), ntt(a[1::2], w * w % p, p)
    y, x = [0] * n, 1
    for k in range(n // 2):
        t = x * impares[k] % p
        y[k], y[k + n // 2] = (pares[k] + t) % p, (pares[k] - t) % p
        x = x * w % p
    return y

P = 998244353

def multiplicar_ntt(a, b, p=P):
    m = len(a) + len(b) - 1
    N = 1
    while N < m:
        N *= 2
    assert (p - 1) % N == 0, "no hay raíz de orden N"
    w = pow(raiz_primitiva(p), (p - 1) // N, p)
    fa, fb = ntt(a + [0] * (N - len(a)), w, p), ntt(b + [0] * (N - len(b)), w, p)
    c = ntt([u * v % p for u, v in zip(fa, fb)], pow(w, p - 2, p), p)
    n_inv = pow(N, p - 2, p)
    return [x * n_inv % p for x in c[:m]]
