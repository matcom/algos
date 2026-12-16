import sys, json, time, random
sys.path.insert(0, '.')
from capitulo6_funciones import *
tam = [int(a) for a in sys.argv[1].split(",")]
reps = int(sys.argv[2])
umbrales = [1, 2, 4, 8, 16, 32, 64, 128]
random.seed(3)
res = {}
for n in tam:
    x, y = numero(n), numero(n)
    fila = {}
    # escolar
    t = float("inf")
    for _ in range(reps):
        i = time.perf_counter(); escolar(x, y, [0]); t = min(t, time.perf_counter() - i)
    fila["escolar"] = t
    for u in umbrales:
        if u >= n: continue          # con umbral >= n es la escolar
        t = float("inf")
        for _ in range(reps):
            i = time.perf_counter(); karatsuba(x, y, [0], umbral=u); t = min(t, time.perf_counter() - i)
        fila[u] = t
    res[n] = fila
    print(n, {k: round(v * 1000, 2) for k, v in fila.items()}, flush=True)
json.dump(res, open(f"tiempos_{tam[0]}_{tam[-1]}.json", "w"))
