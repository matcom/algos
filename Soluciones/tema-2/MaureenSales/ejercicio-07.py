"""Ejercicio 7 — El goloso del vértice más pesado en un árbol

Código extraído de ejercicio-07.md, en el mismo orden en que aparece allí.
Ejecutar con:  python ejercicio-07.py
La salida esperada es la de la sección "Salida" de ejercicio-07.md.
"""

import sys
sys.stdout.reconfigure(encoding="utf-8")   # para que la consola de Windows imprima δ, ≤, ⌈⌉...

# ----------------------------------------------------------------------
# Del md, sección: 1. El goloso y la recurrencia
# ----------------------------------------------------------------------

def hijos_de(padre):
    hijos = [[] for _ in padre]
    for v in range(1, len(padre)):
        hijos[padre[v]].append(v)
    return hijos

def vecinos_de(padre):
    vec = [[] for _ in padre]
    for v in range(1, len(padre)):
        vec[v].append(padre[v]); vec[padre[v]].append(v)
    return vec

def goloso(padre, w):
    vec, dentro = vecinos_de(padre), set()
    for v in sorted(range(len(padre)), key=lambda v: -w[v]):   # empates: menor índice
        if not any(u in dentro for u in vec[v]):
            dentro.add(v)
    return dentro

def dp(padre, w):
    hijos = hijos_de(padre)
    tom, no = [0] * len(padre), [0] * len(padre)
    for v in reversed(range(len(padre))):          # los hijos antes que el padre
        tom[v] = w[v] + sum(no[c] for c in hijos[v])
        no[v] = sum(max(tom[c], no[c]) for c in hijos[v])
    return max(tom[0], no[0])

# ----------------------------------------------------------------------
# Del md, sección: 5. Casos de prueba
# ----------------------------------------------------------------------

import random

def fuerza_bruta(padre, w):
    n, mejor = len(padre), 0
    for m in range(1 << n):
        if any(m >> v & 1 and m >> padre[v] & 1 for v in range(1, n)):
            continue
        mejor = max(mejor, sum(w[v] for v in range(n) if m >> v & 1))
    return mejor

def forma(nombre, n, rng):
    if nombre == "azar":
        return [-1] + [rng.randrange(i) for i in range(1, n)]
    if nombre == "camino":
        return [-1] + list(range(n - 1))
    if nombre == "estrella":
        return [-1] + [0] * (n - 1)
    padre = [-1]                                     # altura 2
    for i in range(1, n):
        padre.append(rng.choice([0] + [j for j in range(1, i) if padre[j] == 0]))
    return padre

def dp_con_error(p, ws):
    hijos = hijos_de(p)
    t, n_ = [0] * len(p), [0] * len(p)
    for v in reversed(range(len(p))):
        t[v] = ws[v] + sum(n_[c] for c in hijos[v])
        n_[v] = sum(t[c] for c in hijos[v])         # el hijo no queda libre
    return max(t[0], n_[0])

def peso_goloso(p, ws):
    return sum(ws[v] for v in goloso(p, ws))

rng = random.Random(11)
print(f"{'forma':9} {'pesos':8} {'DP':>4} {'goloso':>7} {'error plantado':>15}")
for nombre in ["azar", "camino", "estrella", "altura 2"]:
    for pesos in ["unos", "al azar"]:
        mal = {"dp": 0, "goloso": 0, "error": 0}
        for _ in range(100):
            n = rng.randint(1, 10)
            p = forma(nombre, n, rng)
            ws = [1] * n if pesos == "unos" else [rng.randint(1, 9) for _ in range(n)]
            opt = fuerza_bruta(p, ws)
            mal["dp"] += dp(p, ws) != opt
            mal["goloso"] += peso_goloso(p, ws) != opt
            mal["error"] += dp_con_error(p, ws) != opt
        print(f"{nombre:9} {pesos:8} {mal['dp']:4} {mal['goloso']:7} {mal['error']:15}")

# (a) el camino a - b - c enraizado en b: vértices b = 0, a = 1, c = 2
p3, w3 = [-1, 0, 0], [3, 2, 2]
print(f"\n(a) camino con w(b)=3, w(a)=w(c)=2: goloso {peso_goloso(p3, w3)}"
      f" (toma {sorted('bac'[v] for v in goloso(p3, w3))}), recurrencia {dp(p3, w3)}")
assert peso_goloso(p3, w3) == 3 and dp(p3, w3) == 4

# (b) las estrellas S_k: centro 2, hojas 1
print(f"\n{'k':>6} {'goloso':>7} {'óptimo':>7} {'fracción':>9} {'1/Δ':>7}")
for k in (2, 5, 10, 100, 1000):
    p, ws = [-1] + [0] * k, [2] + [1] * k
    g, o = peso_goloso(p, ws), dp(p, ws)
    print(f"{k:6} {g:7} {o:7} {g / o:9.4f} {1 / k:7.4f}")
    assert g == 2 and o == k

# la cota 1/Δ en árboles al azar
peor = 1.0
for _ in range(3000):
    n = rng.randint(2, 12)
    p = forma(rng.choice(["azar", "camino", "estrella", "altura 2"]), n, rng)
    ws = [rng.randint(1, 20) for _ in range(n)]
    Delta = max(len(v) for v in vecinos_de(p))
    g, o = peso_goloso(p, ws), dp(p, ws)
    assert Delta * g >= o
    peor = min(peor, Delta * g / o)
print(f"\ncota goloso >= óptimo/Δ en 3000 árboles; menor Δ·goloso/óptimo = {peor:.3f}")
