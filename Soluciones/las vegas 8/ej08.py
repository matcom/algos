import math, random, json
import numpy as np
print("=== Ej 8: réplicas / coleccionista de cupones ===")
H = lambda n: sum(1 / k for k in range(1, n + 1))
H2 = lambda n: sum(1 / k ** 2 for k in range(1, n + 1))
n = 50
print(f"  n={n}: n H_n = {n*H(n):.3f}   n ln n + gamma n + 1/2 = {n*math.log(n) + 0.5772156649*n + 0.5:.3f}")
var = n * n * H2(n) - n * H(n)
print(f"  Var = n^2 H_n^(2) - n H_n = {var:.2f},  sd = {var**.5:.2f}")
rng = np.random.default_rng(8)
R = 200_000
tiempos = np.empty(R)
for t in range(R):
    d = rng.integers(0, n, 1500)
    _, idx = np.unique(d, return_index=True)
    assert len(idx) == n
    tiempos[t] = idx.max() + 1
print(f"  simulación ({R} corridas): media {tiempos.mean():.3f} ± {tiempos.std()/R**.5:.3f}   desviación {tiempos.std():.2f}")
# la parte geométrica: el tiempo de i -> i+1 réplicas vistas
print("  E[X_i] = n/(n-i):", [round(n / (n - i), 3) for i in (0, 1, 25, 49)])
for tam in (5, 10, 20, 50, 100):
    rr = np.random.default_rng(tam)
    m = np.mean([np.unique(rr.integers(0, tam, 20 * tam * 10), return_index=True)[1].max() + 1 for _ in range(20_000)])
    print(f"    n={tam:3}: simulación {m:8.3f}    n H_n = {tam*H(tam):8.3f}")
json.dump({"n": n, "teo": n * H(n), "sim": float(tiempos.mean()), "hist": np.bincount(tiempos.astype(int)).tolist()}, open("ej08_datos.json", "w"))
