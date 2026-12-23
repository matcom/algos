import math, json
import numpy as np
print("=== Ej 9: lista más larga con n claves en n cubetas, cubeta uniforme e independiente ===")
rng = np.random.default_rng(9)
def poisson_tail(k):                  # Pr[Poisson(1) >= k]
    return 1 - sum(math.exp(-1) / math.factorial(i) for i in range(k))
def umbral(n):                        # menor k con n*Pr[Poi(1)>=k] < ln 2 : mediana aproximada del máximo (aprox. de Poisson)
    k = 1
    while n * poisson_tail(k) >= math.log(2):
        k += 1
    return k
def x_factorial(n):                   # x real con Gamma(x+1) = n, es decir x! = n
    lo, hi = 1.0, 30.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if math.lgamma(mid + 1) < math.log(n): lo = mid
        else: hi = mid
    return lo

filas = []
print(f"{'n':>8} {'min':>4} {'media':>6} {'max':>4} {'ln n/ln ln n':>13} {'razón media/ref':>16} {'x! = n':>7} {'umbral Poisson':>15}")
for n in (10**3, 10**4, 10**5, 10**6):
    maxs = [int(np.bincount(rng.integers(0, n, n), minlength=n).max()) for _ in range(20)]
    ref = math.log(n) / math.log(math.log(n))
    media = sum(maxs) / len(maxs)
    filas.append(dict(n=n, minimo=min(maxs), media=media, maximo=max(maxs), ref=ref, x=x_factorial(n), umbral=umbral(n), todos=maxs))
    print(f"{n:>8} {min(maxs):>4} {media:>6.2f} {max(maxs):>4} {ref:>13.3f} {media/ref:>16.3f} {x_factorial(n):>7.2f} {umbral(n):>15}")
json.dump(filas, open("ej09_datos.json", "w"))
# distribución observada de la carga de una cubeta ~ Poisson(1)
n = 10**6
carga = np.bincount(np.bincount(rng.integers(0, n, n), minlength=n))
print("  fracción de cubetas con carga i (n=10^6):", [round(c / n, 4) for c in carga[:8]], " Poisson(1):", [round(math.exp(-1) / math.factorial(i), 4) for i in range(8)])
# valores grandes de n con la fórmula (sin simular): como crece la razón
print("  razón (x! = n) / (ln n / ln ln n) para n más grandes (solo fórmula):")
for e in (3, 6, 9, 12, 18, 30, 60, 100):
    n = 10.0 ** e
    ref = math.log(n) / math.log(math.log(n))
    xv = (lambda lo, hi: [None])(0, 0)
    lo, hi = 1.0, 200.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if math.lgamma(mid + 1) < math.log(n): lo = mid
        else: hi = mid
    print(f"    n=10^{e:<3}: x!=n -> x = {lo:7.2f},  ln n/ln ln n = {ref:7.2f},  razón = {lo/ref:.3f}")
