"""Ejercicio 4 — Intervalos: un sistema de independencia que no es matroide

Código extraído de ejercicio-04.md, en el mismo orden en que aparece allí.
Ejecutar con:  python ejercicio-04.py
La salida esperada es la de la sección "Salida" de ejercicio-04.md.
"""

import sys
sys.stdout.reconfigure(encoding="utf-8")   # para que la consola de Windows imprima δ, ≤, ⌈⌉...

# ----------------------------------------------------------------------
# Del md, sección: 1. Modelo
# ----------------------------------------------------------------------

def se_solapan(a, b):
    return a[0] < b[1] and b[0] < a[1]

def independiente(S):
    return all(not se_solapan(S[i], S[j]) for i in range(len(S)) for j in range(i + 1, len(S)))

# ----------------------------------------------------------------------
# Del md, sección: 5. (d) Programación dinámica
# ----------------------------------------------------------------------

from bisect import bisect_right

def intervalos_con_peso(I, w):
    """Mayor peso de un conjunto de intervalos sin solapes, y el conjunto."""
    orden = sorted(range(len(I)), key=lambda i: I[i][1])          # por fin
    fines = [I[i][1] for i in orden]
    p = [bisect_right(fines, I[orden[j]][0], 0, j) for j in range(len(orden))]
    # p[j]: cuántos intervalos (en el orden) terminan antes de que empiece el j-ésimo
    OPT = [0] * (len(orden) + 1)
    for j in range(1, len(orden) + 1):
        i = orden[j - 1]
        OPT[j] = max(OPT[j - 1], w[i] + OPT[p[j - 1]])
    S, j = [], len(orden)                                          # reconstrucción
    while j > 0:
        i = orden[j - 1]
        if w[i] + OPT[p[j - 1]] >= OPT[j - 1]:
            S.append(i)
            j = p[j - 1]
        else:
            j -= 1
    return OPT[-1], sorted(S)

# ----------------------------------------------------------------------
# Del md, sección: 6. Casos de prueba
# ----------------------------------------------------------------------

import itertools, random

def familia(E, independiente):
    return {frozenset(C) for r in range(len(E) + 1)
            for C in itertools.combinations(E, r) if independiente(list(C))}

def es_sistema(I):
    return frozenset() in I and all(A - {x} in I for A in I for x in A)

def es_matroide(I):
    return es_sistema(I) and all(any(A | {e} in I for e in B - A)
                                 for A in I for B in I if len(A) < len(B))

def goloso_por_peso(E, w, ind):
    S = []
    for e in sorted(E, key=lambda e: -w[e]):          # empates: el orden de E
        if ind(S + [e]):
            S.append(e)
    return S

def el_que_termina_primero(E):
    S = []
    for e in sorted(E, key=lambda e: e[1]):
        if all(not se_solapan(e, x) for x in S):
            S.append(e)
    return S

def bruta(I, w):
    return max(sum(w[i] for i in C) for r in range(len(I) + 1)
               for C in itertools.combinations(range(len(I)), r)
               if independiente([I[i] for i in C]))

def intervalos_al_azar(n, rng, L=12):
    res = set()
    while len(res) < n:
        s = rng.randrange(L)
        res.add((s, rng.randint(s + 1, L)))
    return sorted(res)

# 1) axiomas
E2 = [(0, 10), (0, 5), (5, 10)]
I2 = familia(E2, independiente)
print("sección 2: sistema de independencia:", es_sistema(I2), "  matroide:", es_matroide(I2))
rng = random.Random(4)
sistemas = matroides = 0
for _ in range(300):
    E = intervalos_al_azar(rng.randint(2, 6), rng)
    I = familia(E, independiente)
    assert es_sistema(I)
    sistemas += 1
    matroides += es_matroide(I)
print(f"300 familias al azar: todas sistemas de independencia; {matroides} son matroides")

# 2) la construcción del Teorema 2 en las que no son matroide
fallan = probadas = 0
for _ in range(300):
    E = intervalos_al_azar(rng.randint(3, 6), rng)
    I = familia(E, independiente)
    if es_matroide(I):
        continue
    A, B = next((A, B) for A in I for B in I
                if len(A) < len(B) and not any(A | {e} in I for e in B - A))
    w = {e: len(A) + 2 if e in A else len(A) + 1 if e in B else 0 for e in E}
    probadas += 1
    g = sum(w[e] for e in goloso_por_peso(E, w, independiente))
    fallan += g < max(sum(w[e] for e in C) for C in I)
print(f"Teorema 2: el goloso por peso falla en {fallan} de {probadas} familias no matroide")
assert fallan == probadas

# 3) las dos instancias de (c)
w = {(0, 10): 3, (0, 5): 2, (5, 10): 2}
print("(c) goloso por peso:", goloso_por_peso(E2, w, independiente),
      "peso", sum(w[e] for e in goloso_por_peso(E2, w, independiente)),
      "  DP:", intervalos_con_peso(E2, [w[e] for e in E2])[0])
E3, w3 = [(0, 5), (0, 10)], [1, 10]
print("(c) el que termina primero:", el_que_termina_primero(E3),
      "peso", sum(w3[E3.index(e)] for e in el_que_termina_primero(E3)),
      "  DP:", intervalos_con_peso(E3, w3))

# 4) DP contra fuerza bruta, y los golosos contra la DP
falla_peso = falla_fin = 0
for _ in range(2000):
    I = intervalos_al_azar(rng.randint(1, 9), rng, L=20)
    w = [rng.randint(0, 9) for _ in I]
    v, S = intervalos_con_peso(I, w)
    assert v == bruta(I, w) and independiente([I[i] for i in S]) and sum(w[i] for i in S) == v
    wd = dict(zip(I, w))
    falla_peso += sum(wd[e] for e in goloso_por_peso(I, wd, independiente)) < v
    falla_fin += sum(wd[e] for e in el_que_termina_primero(I)) < v
print(f"DP == fuerza bruta en 2000 instancias;  el goloso por peso falla en {falla_peso},"
      f" el que termina primero en {falla_fin}")

# 5) con pesos 1
desempate_malo = 0
for _ in range(2000):
    I = intervalos_al_azar(rng.randint(1, 9), rng, L=20)
    uno = {e: 1 for e in I}
    v = intervalos_con_peso(I, [1] * len(I))[0]
    assert len(el_que_termina_primero(I)) == v
    largos_primero = sorted(I, key=lambda e: e[0] - e[1])          # desempate: el más largo
    desempate_malo += len(goloso_por_peso(largos_primero, uno, independiente)) < v
print(f"pesos 1: el que termina primero es óptimo en las 2000;"
      f" Rado-Edmonds desempatando por el más largo falla en {desempate_malo}")

# 6) el error: ordenar por inicio en vez de por fin
def dp_por_inicio(I, w):
    orden = sorted(range(len(I)), key=lambda i: I[i][0])
    OPT = [0] * (len(I) + 1)
    for j in range(1, len(I) + 1):
        i = orden[j - 1]
        p = max([k for k in range(j - 1) if I[orden[k]][1] <= I[i][0]], default=-1) + 1
        OPT[j] = max(OPT[j - 1], w[i] + OPT[p])
    return OPT[-1]

malas = sum(dp_por_inicio(I, w) != intervalos_con_peso(I, w)[0]
            for I, w in ((I, [rng.randint(0, 9) for _ in I])
                         for I in (intervalos_al_azar(rng.randint(2, 9), rng, L=20)
                                   for _ in range(2000))))
print(f"la misma recurrencia ordenando por inicio: {malas} de 2000 respuestas equivocadas")
I6, w6 = [(0, 3), (1, 2), (2, 3)], [2, 1, 1]
print("ejemplo:", I6, "pesos", w6, ": por inicio", dp_por_inicio(I6, w6),
      "  por fin", intervalos_con_peso(I6, w6)[0], "  fuerza bruta", bruta(I6, w6))
assert dp_por_inicio(I6, w6) == 3 and bruta(I6, w6) == 2
