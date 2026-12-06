"""Ejercicio 6 — Tareas con plazos y duraciones distintas

Código extraído de ejercicio-06.md, en el mismo orden en que aparece allí.
Ejecutar con:  python ejercicio-06.py
La salida esperada es la de la sección "Salida" de ejercicio-06.md.
"""

import sys
sys.stdout.reconfigure(encoding="utf-8")   # para que la consola de Windows imprima δ, ≤, ⌈⌉...

# ----------------------------------------------------------------------
# Del md, sección: 2. (a) El oráculo: el plazo más cercano
# ----------------------------------------------------------------------

def factible(S, t, d):
    """¿Se puede atender S entero a tiempo? Plazo más cercano primero."""
    fin = 0
    for i in sorted(S, key=lambda i: d[i]):
        fin += t[i]
        if fin > d[i]:
            return False
    return True

# ----------------------------------------------------------------------
# Del md, sección: 6. Casos de prueba
# ----------------------------------------------------------------------

import itertools, random

def factible_bruto(S, t, d):
    for orden in itertools.permutations(S):
        fin, ok = 0, True
        for i in orden:
            fin += t[i]
            ok = ok and fin <= d[i]
        if ok:
            return True
    return False

def familia(n, t, d):
    return {frozenset(C) for r in range(n + 1)
            for C in itertools.combinations(range(n), r) if factible(C, t, d)}

def es_matroide(I):
    if frozenset() not in I or any(A - {x} not in I for A in I for x in A):
        return False
    return all(any(A | {e} in I for e in B - A) for A in I for B in I if len(A) < len(B))

def par_que_rompe(I):
    return next((A, B) for A in I for B in I
                if len(A) < len(B) and not any(A | {e} in I for e in B - A))

def goloso(n, w, t, d):
    S = []
    for e in sorted(range(n), key=lambda e: -w[e]):
        if factible(S + [e], t, d):
            S.append(e)
    return S

def mejor(n, w, t, d):
    return max(sum(w[i] for i in C) for C in familia(n, t, d))

# 1) el oráculo
rng = random.Random(6)
for _ in range(3000):
    n = rng.randint(1, 6)
    t = [rng.randint(1, 4) for _ in range(n)]
    d = [rng.randint(1, 12) for _ in range(n)]
    S = [i for i in range(n) if rng.random() < 0.6]
    assert factible(S, t, d) == factible_bruto(S, t, d)
print("oráculo == fuerza bruta en 3000 conjuntos")

# 2) la instancia de (b)
t, d = [2, 1, 1], [2, 2, 2]
I = familia(3, t, d)
print("(b) factibles:", sorted(sorted(i + 1 for i in C) for C in I), "  matroide:", es_matroide(I))
A, B = par_que_rompe(I)
print("    par que rompe (I3): A =", sorted(i + 1 for i in A), " B =", sorted(i + 1 for i in B))

no_matroides = 0
for _ in range(500):
    n = rng.randint(2, 6)
    tt = [rng.randint(1, 4) for _ in range(n)]
    dd = [rng.randint(1, 12) for _ in range(n)]
    no_matroides += not es_matroide(familia(n, tt, dd))
print(f"duraciones al azar: {no_matroides} de 500 instancias no son matroide")

iguales_ok = 0
for _ in range(500):
    n, T = rng.randint(2, 6), rng.randint(1, 4)
    dd = [rng.randint(0, 12) for _ in range(n)]
    I = familia(n, [T] * n, dd)
    assert es_matroide(I)
    # (d) la reducción: factible con duración T y plazo d <=> unitaria con plazo d // T
    assert I == familia(n, [1] * n, [x // T for x in dd])
    iguales_ok += 1
print(f"duraciones iguales: {iguales_ok} de 500 son matroide, y coinciden con las unitarias de plazo ⌊d/t⌋")

# 3) los pesos del teorema, en la instancia de (b)
a = len(A)
w = [a + 2 if e in A else a + 1 if e in B else 0 for e in range(3)]
G = goloso(3, w, t, d)
print(f"(c) pesos {w}: el goloso toma {sorted(i + 1 for i in G)} (peso {sum(w[i] for i in G)}),"
      f" el óptimo pesa {mejor(3, w, t, d)}")
assert sum(w[i] for i in G) == 3 and mejor(3, w, t, d) == 4

fallan = probadas = 0
for _ in range(500):
    n = rng.randint(2, 6)
    tt = [rng.randint(1, 4) for _ in range(n)]
    dd = [rng.randint(1, 12) for _ in range(n)]
    I = familia(n, tt, dd)
    if es_matroide(I):
        continue
    A2, B2 = par_que_rompe(I)
    ww = [len(A2) + 2 if e in A2 else len(A2) + 1 if e in B2 else 0 for e in range(n)]
    probadas += 1
    fallan += sum(ww[i] for i in goloso(n, ww, tt, dd)) < mejor(n, ww, tt, dd)
print(f"    la construcción hace fallar al goloso en {fallan} de {probadas} instancias no matroide")

# 4) el goloso con penalizaciones al azar
for nombre, durac in [("duraciones distintas", lambda n: [rng.randint(1, 4) for _ in range(n)]),
                      ("duraciones iguales", lambda n: [rng.randint(1, 4)] * n)]:
    malas = 0
    for _ in range(1000):
        n = rng.randint(1, 7)
        tt = durac(n)
        dd = [rng.randint(1, 14) for _ in range(n)]
        ww = [rng.randint(1, 50) for _ in range(n)]
        malas += sum(ww[i] for i in goloso(n, ww, tt, dd)) < mejor(n, ww, tt, dd)
    print(f"{nombre:22}: el goloso no es óptimo en {malas} de 1000")
