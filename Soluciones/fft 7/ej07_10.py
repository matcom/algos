import math, random, cmath
from lib_fft import *

# ======================= Ej 7: FFT de base 3 =======================
w3 = cmath.exp(2j * math.pi / 3)
print("=== Ej 7 ===")
print("1 + w3 + w3^2 =", abs(1 + w3 + w3**2) < 1e-12, "  w3 = w_n^(n/3):",
      all(abs(raiz(n, n // 3) - w3) < 1e-12 for n in (3, 9, 27, 81)))

cnt = {"tw": 0, "w3": 0}
def fft3(a, truco, signo=1):
    n = len(a)
    if n == 1:
        return a[:]
    P0, P1, P2 = (fft3(a[r::3], truco, signo) for r in range(3))
    y = [0] * n
    th = w3 if signo == 1 else w3.conjugate()
    for k in range(n // 3):
        t = raiz(n, signo * k) * P1[k]; u = raiz(n, 2 * signo * k) * P2[k]; cnt["tw"] += 2
        if truco:
            d = th * (t - u); cnt["w3"] += 1
            y[k] = P0[k] + t + u
            y[k + n // 3] = P0[k] - u + d
            y[k + 2 * n // 3] = P0[k] - t - d
        else:
            y[k] = P0[k] + t + u
            y[k + n // 3] = P0[k] + th * t + th**2 * u
            y[k + 2 * n // 3] = P0[k] + th**2 * t + th**4 * u; cnt["w3"] += 4
    return y

random.seed(7)
for truco in (False, True):
    for e in range(0, 6):
        n = 3 ** e
        a = [complex(random.uniform(-1, 1), random.uniform(-1, 1)) for _ in range(n)]
        cnt["tw"] = cnt["w3"] = 0
        y = fft3(a, truco)
        assert max(abs(u - v) for u, v in zip(y, dft(a))) < 1e-8
        total = cnt["tw"] + cnt["w3"]
        print(f"  truco={truco!s:5} n=3^{e}={n:4}: mult twiddle={cnt['tw']:5}  mult por w3={cnt['w3']:5}  total={total:5}"
              f"   n*log3(n)={n*e:5}  2n*log3(n)={2*n*e:5}")
print("fft3 == dft para n = 3^0..3^5 (ambas variantes)")

# ======================= Ej 8: comodines =======================
print("\n=== Ej 8 ===")
def conv(a, b):
    return multiplicar_ntt(a, b)

def coincidencias(t, p):
    n, m = len(t), len(p)
    if m > n:
        return []
    V = max(max(t), max(p))
    assert m * V ** 4 < P                      # cada suma cabe en Z_P: sin falsos positivos
    pr = p[::-1]
    c1 = conv([x ** 3 for x in pr], t)
    c2 = conv([x ** 2 for x in pr], [x ** 2 for x in t])
    c3 = conv(pr, [x ** 3 for x in t])
    S = [c1[i + m - 1] - 2 * c2[i + m - 1] + c3[i + m - 1] for i in range(n - m + 1)]
    assert all(s >= 0 for s in S)
    return [i for i, s in enumerate(S) if s == 0]

def bruta(t, p):
    n, m = len(t), len(p)
    return [i for i in range(n - m + 1)
            if all(p[j] == 0 or t[i + j] == 0 or p[j] == t[i + j] for j in range(m))]

random.seed(8)
casos = 0
for _ in range(600):
    n = random.randint(1, 40); m = random.randint(1, n)
    q = random.choice([0.0, 0.2, 0.5])
    A = random.randint(1, 3)
    t = [0 if random.random() < q else random.randint(1, A) for _ in range(n)]
    p = [0 if random.random() < q else random.randint(1, A) for _ in range(m)]
    assert coincidencias(t, p) == bruta(t, p)
    casos += 1
print(f"coincidencias == fuerza bruta en {casos} casos al azar con comodines en texto y patron")
t = [1, 2, 3, 0, 2, 3, 1, 2]; p = [2, 0, 1]
print("t =", t, " p =", p, " -> posiciones", coincidencias(t, p), "(bruta:", bruta(t, p), ")")
# terminos individuales no negativos y suma 0 <=> coincide
print("p*t*(p-t)^2 = p^3 t - 2 p^2 t^2 + p t^3:",
      all(p_*t_*(p_-t_)**2 == p_**3*t_ - 2*p_**2*t_**2 + p_*t_**3 for p_ in range(6) for t_ in range(6)))

# ======================= Ej 9: invariante de fft_iter =======================
print("\n=== Ej 9 ===")
def rev(x, bits):
    return int(format(x, f"0{bits}b")[::-1], 2) if bits else 0

def fft_iter_traza(a, signo=1):
    n = len(a); b = n.bit_length() - 1
    a = [a[r] for r in invertir_bits(n)]
    estados = [(1, a[:])]
    m = 2
    while m <= n:
        w = [raiz(m, signo * k) for k in range(m // 2)]
        for s in range(0, n, m):
            for k in range(m // 2):
                i, j = s + k, s + k + m // 2
                t = w[k] * a[j]
                a[i], a[j] = a[i] + t, a[i] - t
        estados.append((m, a[:]))
        m *= 2
    return estados

random.seed(9)
for n in (1, 2, 4, 8, 16, 64):
    b = n.bit_length() - 1
    a = [complex(random.uniform(-1, 1), random.uniform(-1, 1)) for _ in range(n)]
    for m, estado in fft_iter_traza(a):
        s = m.bit_length() - 1
        for r in range(n // m):
            rho = rev(r, b - s)
            c = [a[rho + j * (n // m)] for j in range(m)]       # c_j = a_{rho + j n/m}
            esperado = dft(c)
            bloque = estado[r * m:(r + 1) * m]
            assert max(abs(u - v) for u, v in zip(bloque, esperado)) < 1e-9, (n, m, r)
print("invariante comprobado: tras la etapa m, el bloque r contiene DFT_m de (a_{rho + j n/m})_j, rho = rev_{b-s}(r)")
print("identidad rev_{L+1}(2r+e) = e*2^L + rev_L(r):",
      all(rev(2 * r + e_, L + 1) == e_ * 2 ** L + rev(r, L) for L in range(0, 7) for r in range(2 ** L) for e_ in (0, 1)))

# ======================= Ej 10: producto de (x - r_i) =======================
print("\n=== Ej 10 ===")
def desde_raices(rs, contar=None):
    if len(rs) == 1:
        return [(-rs[0]) % P, 1]
    h = len(rs) // 2
    A, B = desde_raices(rs[:h], contar), desde_raices(rs[h:], contar)
    return multiplicar_ntt(A, B)

def directo(rs):
    c = [1]
    for r in rs:
        c = [(x - r * y) % P for x, y in zip([0] + c, c + [0])]
    return c
random.seed(10)
for n in (1, 2, 3, 5, 8, 16, 33, 64):
    rs = [random.randrange(P) for _ in range(n)]
    assert desde_raices(rs) == directo(rs)
print("desde_raices (arbol + NTT) == producto directo mod P para n = 1..64")

def coste(n):                                # operaciones de las 3 FFT + productos punto a punto
    if n == 1:
        return 0
    h = n // 2
    m = (h + 1) + (n - h + 1) - 1             # coeficientes del producto
    N = 1
    while N < m:
        N *= 2
    return coste(h) + coste(n - h) + 3 * (N // 2) * int(math.log2(N)) + N
filas = []
for j in range(1, 17):
    n = 2 ** j
    T = coste(n)
    formula = n * (3 * j * (j + 1) // 2 + 5 * j) if True else 0
    filas.append((n, T))
    print(f"  n=2^{j:<2} T={T:12}  T/(n log^2 n)={T/(n*j*j):.3f}  T/(n log n)={T/(n*j):.2f}  formula n(3L(L+1)/2+5L)={formula}  igual: {T==formula}")
import json; json.dump(filas, open("ej10_costes.json", "w"))
