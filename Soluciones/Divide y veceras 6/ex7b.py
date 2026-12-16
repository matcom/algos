import sys, time, random, json
sys.path.insert(0, '.')
from capitulo6_funciones import *
random.seed(11)
def t_min(f, reps=15):
    m = float("inf")
    for _ in range(reps):
        i = time.perf_counter(); f(); m = min(m, time.perf_counter() - i)
    return m
print(f"{'s':>4} {'escolar':>9} {'1 nivel Karatsuba':>18} {'ratio':>7}")
filas = []
for s in (8, 12, 16, 20, 24, 28, 32, 40, 48, 64, 96, 128):
    x, y = numero(s), numero(s)
    te = t_min(lambda: escolar(x, y, [0]))
    tk = t_min(lambda: karatsuba(x, y, [0], umbral=(s + 1) // 2 + 1))   # una sola capa de recursión
    filas.append((s, te, tk))
    print(f"{s:>4} {te*1e6:>8.1f}µ {tk*1e6:>17.1f}µ {tk/te:>7.2f}")
json.dump(filas, open("equilibrio_un_nivel.json", "w"))
# cruce de la §5: umbral 16 vs escolar, con los datos de la tanda anterior
T = {}
for f in ("tiempos_16_256.json", "tiempos_512_1024.json"):
    T.update({int(k): v for k, v in json.load(open(f)).items()})
print("\nn  : t_escolar / t_karatsuba(16)  (>1 = Karatsuba gana)")
for n in sorted(T):
    if "16" in T[n]: print(f"{n:>5}: {T[n]['escolar'] / T[n]['16']:.2f}")
mejor = {n: min((k for k in T[n] if k != "escolar"), key=lambda k: T[n][k]) for n in sorted(T)}
print("mejor umbral por n:", mejor)
print("¿gana la escolar al mejor Karatsuba?", {n: T[n]['escolar'] < min(v for k, v in T[n].items() if k != 'escolar') for n in sorted(T)})
