"""Ej 5: multiplicar enteros de 10^6 digitos con numpy.fft agrupando en base 10^k."""
import sys, time, json, decimal
import numpy as np

DIG = 10 ** 6

def limbos(cadena, k):
    """cadena decimal -> lista de enteros base 10^k, el menos significativo primero."""
    pad = (-len(cadena)) % k
    s = "0" * pad + cadena
    return [int(s[i:i + k]) for i in range(len(s) - k, -1, -k)]

def exacto_decimal(a, b):
    """Coeficientes exactos de la convolucion por sustitucion de Kronecker en base 10^w con Decimal."""
    L = min(len(a), len(b))
    w = 2 * max(len(str(max(a))), len(str(max(b)))) + len(str(L)) + 1
    ctx = decimal.getcontext()
    ctx.prec = decimal.MAX_PREC; ctx.Emax = decimal.MAX_EMAX; ctx.Emin = decimal.MIN_EMIN
    A = decimal.Decimal("".join(str(x).zfill(w) for x in reversed(a)))
    B = decimal.Decimal("".join(str(x).zfill(w) for x in reversed(b)))
    C = A * B
    m = len(a) + len(b) - 1
    s = format(C, "f").zfill(m * w)
    T = len(s)
    return [int(s[T - (i + 1) * w:T - i * w]) for i in range(m)]

def acarreo(coefs, base):
    r, c = [], 0
    for v in coefs:
        c, d = divmod(v + c, base)
        r.append(d)
    while c:
        c, d = divmod(c, base)
        r.append(d)
    while len(r) > 1 and r[-1] == 0:
        r.pop()
    return r

def prueba(k, seed=7):
    rng = np.random.default_rng(seed + k)
    X = "".join(map(str, rng.integers(0, 10, DIG))); X = "1" + X[1:]
    Y = "".join(map(str, rng.integers(0, 10, DIG))); Y = "1" + Y[1:]
    a, b = limbos(X, k), limbos(Y, k)
    m = len(a) + len(b) - 1
    N = 1
    while N < m:
        N *= 2
    t0 = time.perf_counter()
    fa, fb = np.fft.rfft(np.array(a, dtype=np.float64), N), np.fft.rfft(np.array(b, dtype=np.float64), N)
    aprox = np.fft.irfft(fa * fb, N)[:m]
    t_fft = time.perf_counter() - t0
    t0 = time.perf_counter()
    c = exacto_decimal(a, b)
    t_ex = time.perf_counter() - t0
    assert sum(c) == sum(a) * sum(b)                       # C(1) = A(1) B(1)
    err = 0.0; malos = 0
    lista = aprox.tolist()
    for x, y in zip(lista, c):
        d = abs(x - y) if y < 2 ** 53 else abs(int(x) - y)
        if d > err: err = d
        if int(round(x)) != y: malos += 1
    base = 10 ** k
    prod_float = acarreo([int(round(x)) for x in lista], base)
    prod_exacto = acarreo(c, base)
    return dict(k=k, L=len(a), N=N, err=float(err), malos=malos, cmax=max(c), C1=sum(c),
                producto_mal=(prod_float != prod_exacto), t_fft=t_fft, t_exacto=t_ex)

if __name__ == "__main__":
    # validacion pequena del exacto con Decimal contra la convolucion directa
    import random
    from lib_fft import ingenua
    for _ in range(50):
        a = [random.randrange(10 ** 6) for _ in range(random.randint(1, 30))]
        b = [random.randrange(10 ** 6) for _ in range(random.randint(1, 30))]
        assert exacto_decimal(a, b) == ingenua(a, b)
    print("exacto_decimal == ingenua en 50 pares al azar")
    out = []
    for k in map(int, sys.argv[1:]):
        r = prueba(k); out.append(r)
        print(f"k={r['k']:2} L={r['L']:8} N=2^{r['N'].bit_length()-1:<2} err_max={r['err']:10.3e} "
              f"mal={r['malos']:8} cmax={r['cmax']:.3e} C(1)={r['C1']:.3e} "
              f"producto_mal={r['producto_mal']} fft={r['t_fft']:.2f}s exacto={r['t_exacto']:.1f}s", flush=True)
    json.dump(out, open(f"ej05_{'_'.join(sys.argv[1:])}.json", "w"))
