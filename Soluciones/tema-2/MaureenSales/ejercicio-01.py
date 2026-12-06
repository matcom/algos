"""Ejercicio 1 — Comprobar un producto de polinomios en $mathbb Z_{17}$

Código extraído de ejercicio-01.md, en el mismo orden en que aparece allí.
Ejecutar con:  python ejercicio-01.py
La salida esperada es la de la sección "Salida" de ejercicio-01.md.
"""

import sys
sys.stdout.reconfigure(encoding="utf-8")   # para que la consola de Windows imprima δ, ≤, ⌈⌉...

# ----------------------------------------------------------------------
# Del md, sección: 6. Casos de prueba
# ----------------------------------------------------------------------

import itertools, random

P = 17

def evaluar(c, r, p=P):
    """Horner: c[0] + c[1] r + c[2] r^2 + ... módulo p."""
    v = 0
    for coef in reversed(c):
        v = (v * r + coef) % p
    return v

def producto(a, b):                     # el escolar, sobre los enteros
    c = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            c[i + j] += x * y
    return c

def ronda(a, b, c, r, p=P):
    return evaluar(a, r, p) * evaluar(b, r, p) % p == evaluar(c, r, p)

A, B = [1, 2, 3], [4, 5]
C = [6, 10, 23, 15]                     # la afirmación
AB = producto(A, B)
print("producto verdadero:", AB)

# (a) r = 4
print(f"(a) r = 4: A(4)B(4) = {evaluar(A, 4) * evaluar(B, 4) % P},  C(4) = {evaluar(C, 4)}"
      f"  -> {'sí' if ronda(A, B, C, 4) else 'no'}")
assert not ronda(A, B, C, 4)

# (b) todos los r que dicen sí
si = [r for r in range(P) if ronda(A, B, C, r)]
print(f"(b) dicen sí: {si}  fracción {len(si)}/{P} = {len(si) / P:.3f}   cota d/p = 3/17 = {3 / P:.3f}")
assert si == [1, 2]

# (c) C' = AB + (x-1)(x-2)(x-3)
D3 = producto(producto([-1, 1], [-2, 1]), [-3, 1])
Cp = [x + y for x, y in zip(AB, D3)]
si_p = [r for r in range(P) if ronda(A, B, Cp, r)]
print(f"(c) C' = {Cp}: dicen sí {si_p}  fracción {len(si_p)}/{P}")
assert Cp[3] % P != 0 and any((x - y) % P for x, y in zip(Cp, AB)) and si_p == [1, 2, 3]

# nadie pasa de 3/17: todos los C' de grado 3 en Z_17 distintos de AB
peor, cuantos = 0, 0
ab = [x % P for x in AB]
for cp in itertools.product(range(P), repeat=4):
    if cp[3] == 0 or list(cp) == ab:
        continue
    pasa = sum(ronda(A, B, cp, r) for r in range(P))
    peor = max(peor, pasa)
    cuantos += pasa == 3
print(f"    entre los {16 * P ** 3 - 1} polinomios de grado 3 distintos de AB: "
      f"el que más pasa lo hace en {peor} de 17 ({cuantos} alcanzan la cota)")
assert peor == 3

# afirmaciones falsas en Z que módulo 17 no se ven nunca
for falsa in ([21, 13, 22, 15], [4, 30, 22, 32]):
    assert falsa != AB and all(ronda(A, B, falsa, r) for r in range(P))
print("    [21, 13, 22, 15] y [4, 30, 22, 32] son falsas en Z y pasan los 17 r")
assert all(evaluar([0, -1] + [0] * 15 + [1], r) == 0 for r in range(P))   # x^17 - x
print("    x^17 - x se anula en todo Z_17 (grado 17 >= p)")

# (d) rondas
k = 1
while (3 / P) ** k > 1e-6:
    k += 1
print(f"(d) rondas para error <= 1e-6: k = {k}   (3/17)^{k - 1} = {(3 / P) ** (k - 1):.2e},"
      f"  (3/17)^{k} = {(3 / P) ** k:.2e}")
assert k == 8

random.seed(1)
T = 200_000
def pasa_k(c, k, misma_moneda):
    if misma_moneda:
        r = random.randrange(P)
        return all(ronda(A, B, c, r) for _ in range(k))
    return all(ronda(A, B, c, random.randrange(P)) for _ in range(k))

print(f"\n{'k':>3} {'monedas nuevas':>15} {'(3/17)^k':>10} {'mismo r':>9}")
for k in [1, 2, 3, 4]:
    nuevas = sum(pasa_k(Cp, k, False) for _ in range(T)) / T
    misma = sum(pasa_k(Cp, k, True) for _ in range(T)) / T
    print(f"{k:3} {nuevas:15.5f} {(3 / P) ** k:10.5f} {misma:9.4f}")

# 4 puntos distintos: determinista para grado <= 3
fallos = 0
for cp in itertools.product(range(P), repeat=4):
    if list(cp) != ab and all(ronda(A, B, cp, r) for r in (0, 1, 2, 3)):
        fallos += 1
print(f"\ncon los 4 puntos distintos 0, 1, 2, 3: {fallos} polinomios de grado <= 3 falsos pasan")
assert fallos == 0
