import json
from ej05 import prueba
filas = []
for seed in (101, 202, 303, 404):
    r = prueba(5, seed=seed)
    filas.append((seed, r["err"], r["malos"], r["producto_mal"]))
    print(f"k=5 semilla {seed}: err_max={r['err']:.3e}  coeficientes mal={r['malos']}  producto_mal={r['producto_mal']}", flush=True)
json.dump(filas, open("ej05_k5_semillas.json", "w"))
