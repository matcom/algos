"""Control del apartado (a): las 10 000 corridas con el código LITERAL del libro (listas de Python).

Uso: python ejercicio_09_experimentos.py && python ejercicio_09_control.py      (unos 3 minutos)

Los experimentos usan la versión con numpy; este script repite el apartado (a) con
`quickselect_libro`, con la misma semilla, y comprueba que el número de comparaciones de cada
una de las 10 000 corridas es EXACTAMENTE el mismo.  También mide cuánto tarda el código del libro.
"""
from __future__ import annotations

import random
import time
from pathlib import Path

import numpy as np

import ejercicio_09 as E

AQUI = Path(__file__).resolve().parent
N, R = 10 ** 5, 10_000

datos = np.load(AQUI / "ejercicio-09-datos.npz")
numpy_C = np.rint(datos["a_C"] * N).astype(np.int64)            # comparaciones enteras, guardadas divididas entre n

A = E.entrada("azar", N).tolist()
k = E.mediana_idx(N)
r = random.Random(9)                                            # la misma semilla que parte_a()

t0 = time.perf_counter()
libro_C = []
for _ in range(R):
    cuenta = [0]
    E.quickselect_libro(A, k, cuenta, E.al_azar(r))
    libro_C.append(cuenta[0])
t_libro = time.perf_counter() - t0
libro_C = np.array(libro_C, dtype=np.int64)

iguales = int(np.sum(libro_C == numpy_C))
print(f"quickselect_libro, n = {N:,}, k = {k:,}, {R:,} corridas con Random(9): {t_libro:.0f} s")
print(f"corridas con el MISMO número de comparaciones que la versión con numpy: {iguales:,} de {R:,}")
print(f"media del código del libro {libro_C.mean() / N:.4f} n; máximo {libro_C.max() / N:.3f} n; Pr[C >= 4n] = {np.mean(libro_C >= 4 * N):.4f}")
assert iguales == R

for nombre, f in (("seleccionar_libro (mediana de medianas)", lambda: E.seleccionar_libro(A, k, [0])),
                  ("hibrido_libro (monedas al azar, presupuesto 4n)", lambda: E.hibrido_libro(A, k, E.al_azar(random.Random(1))))):
    t0 = time.perf_counter()
    f()
    print(f"{nombre}: {time.perf_counter() - t0:.2f} s por corrida sobre listas de Python")
