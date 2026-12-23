import random, math, json
from lib_fft import *

B = 10**6

def evaluar(a, b):
    aprox, bueno = con_floats(a, b), exacto(a, b)
    err = max(abs(x - y) for x, y in zip(aprox, bueno))
    malos = sum(round(x) != y for x, y in zip(aprox, bueno))
    return err, malos, max(bueno)

# 0) Reproducir el dato de la conferencia: base 10^6, N = 2^14, seed(10*e+k) con e=14, k=6
e, k = 14, 6
random.seed(10 * e + k)
N = 2 ** e
a = [random.randrange(10 ** k) for _ in range(N // 2)]
b = [random.randrange(10 ** k) for _ in range(N // 2)]
err, malos, cmax = evaluar(a, b)
print(f"[conferencia] N=2^14 al azar: {malos} coeficientes mal, err max {err:.3f}, c_max {cmax:.3e}")

# 1) familias de entradas, N = 2^e (factores de N/2 coeficientes)
def familias(L, rng):
    top = B - 1
    return {
        "azar uniforme [0,B)":           ([rng.randrange(B) for _ in range(L)], [rng.randrange(B) for _ in range(L)]),
        "todo B-1":                      ([top] * L, [top] * L),
        "B-1 menos ruido en {0,1}":      ([top - rng.randrange(2) for _ in range(L)], [top - rng.randrange(2) for _ in range(L)]),
        "B-1 menos ruido en [0,1000)":   ([top - rng.randrange(1000) for _ in range(L)], [top - rng.randrange(1000) for _ in range(L)]),
        "bits {0, B-1} al azar":         ([top * rng.randrange(2) for _ in range(L)], [top * rng.randrange(2) for _ in range(L)]),
    }

resultados = {}
for e in range(6, 15):
    N = 2 ** e; L = N // 2
    for nombre, (a, b) in familias(L, random.Random(100 + e)).items():
        err, malos, cmax = evaluar(a, b)
        resultados.setdefault(nombre, []).append((N, err, malos))
for nombre, filas in resultados.items():
    print(f"\n{nombre}")
    for N, err, malos in filas:
        print(f"   N=2^{int(math.log2(N)):<2} err_max={err:10.5f}  coeficientes mal={malos}")
json.dump(resultados, open("ej06_resultados.json", "w"))
