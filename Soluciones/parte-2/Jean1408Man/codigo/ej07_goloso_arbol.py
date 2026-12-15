"""Ejercicio 7: el goloso "toma el más pesado y borra a sus vecinos" para el conjunto
independiente de peso máximo en un árbol.

* goloso(padre, w): toma el vértice vivo de mayor peso (empates: el de menor índice),
  borra a sus vecinos y repite.
* dp(padre, w): la recurrencia tom/no, exacta.
* fuerza_bruta(padre, w): los 2^n subconjuntos.
* dp_con_error(padre, w): la variante "si no tomo v, tomo a sus hijos".
* Comprueba: dp = fuerza bruta; goloso <= óptimo <= Delta * goloso (Delta = grado máximo).

Uso:  python3 ej07_goloso_arbol.py
"""
import itertools
import random


def hijos_de(padre):
    hijos = [[] for _ in padre]
    for v in range(1, len(padre)):
        hijos[padre[v]].append(v)
    return hijos


def vecinos_de(padre):
    vec = [set() for _ in padre]
    for v in range(1, len(padre)):
        vec[v].add(padre[v])
        vec[padre[v]].add(v)
    return vec


def goloso(padre, w):
    vec, vivos, elegido = vecinos_de(padre), set(range(len(padre))), []
    while vivos:
        v = max(vivos, key=lambda u: (w[u], -u))
        elegido.append(v)
        vivos -= vec[v] | {v}
    return elegido


def dp(padre, w):
    hijos = hijos_de(padre)
    tom, no = [0] * len(padre), [0] * len(padre)
    for v in reversed(range(len(padre))):
        tom[v] = w[v] + sum(no[c] for c in hijos[v])
        no[v] = sum(max(tom[c], no[c]) for c in hijos[v])
    return max(tom[0], no[0]), tom, no


def dp_con_error(padre, w):
    hijos = hijos_de(padre)
    t, n_ = [0] * len(padre), [0] * len(padre)
    for v in reversed(range(len(padre))):
        t[v] = w[v] + sum(n_[c] for c in hijos[v])
        n_[v] = sum(t[c] for c in hijos[v])        # el error: el hijo no queda libre
    return max(t[0], n_[0])


def fuerza_bruta(padre, w):
    n, mejor = len(padre), 0
    for m in range(1 << n):
        if any(m >> v & 1 and m >> padre[v] & 1 for v in range(1, n)):
            continue
        mejor = max(mejor, sum(w[v] for v in range(n) if m >> v & 1))
    return mejor


def coma(x, d=4):
    return f"{x:.{d}f}".replace(".", ",")


def peso(S, w):
    return sum(w[v] for v in S)


def grado_maximo(padre):
    return max(len(s) for s in vecinos_de(padre)) if len(padre) > 1 else 0


def forma(nombre, n, rng):
    if nombre == "azar":
        return [-1] + [rng.randrange(i) for i in range(1, n)]
    if nombre == "camino":
        return [-1] + list(range(n - 1))
    if nombre == "estrella":
        return [-1] + [0] * (n - 1)


def estrella(k, centro=2, hoja=1):
    """Estrella con k hojas: el vértice 0 es el centro."""
    return [-1] + [0] * k, [centro] + [hoja] * k


def independientes_camino3():
    """Los independientes del camino a - b - c y los pares (A, B) donde falla (I3)."""
    E, aristas = "abc", {frozenset("ab"), frozenset("bc")}
    I = [frozenset(S) for r in range(4) for S in itertools.combinations(E, r)
         if not any(frozenset(p) in aristas for p in itertools.combinations(S, 2))]
    fallas = [(A, B) for A in I for B in I if len(A) < len(B)
              and not any(A | {e} in I for e in B - A)]
    return I, fallas


def probar(rng):
    for _ in range(3000):
        n = rng.randint(1, 12)
        p = forma(rng.choice(["azar", "camino", "estrella"]), n, rng)
        w = [rng.randint(1, 9) for _ in range(n)]
        opt, tom, no = dp(p, w)
        assert opt == fuerza_bruta(p, w)
        G = goloso(p, w)
        vec = vecinos_de(p)
        assert all(u not in vec[v] for u in G for v in G)          # es independiente
        g = peso(G, w)
        assert g <= opt <= max(1, grado_maximo(p)) * g
    for k in range(2, 200):                                        # la familia
        p, w = estrella(k)
        assert peso(goloso(p, w), w) == 2 and dp(p, w)[0] == k


def tasa_de_fallo(algoritmo, nombre, rng, veces=2000, n=10):
    mal = 0
    for _ in range(veces):
        p = forma(nombre, n, rng)
        w = [rng.randint(1, 9) for _ in range(n)]
        mal += algoritmo(p, w) != dp(p, w)[0]
    return 100 * mal / veces


if __name__ == "__main__":
    rng = random.Random(7)
    probar(rng)
    print("pruebas: todas pasan (dp = fuerza bruta; goloso <= óptimo <= Delta * goloso)\n")

    I, fallas = independientes_camino3()
    print("independientes del camino a - b - c:",
          sorted("".join(sorted(S)) or "∅" for S in I))
    print("pares (A, B) con |A| < |B| donde falla (I3):",
          [("".join(sorted(A)), "".join(sorted(B))) for A, B in fallas])
    A, B = fallas[0]
    a = len(A)
    w = {e: a + 2 if e in A else a + 1 if e in B else 0 for e in "abc"}
    print(f"pesos del Teorema 2: {w}")
    p, ws = [-1, 0, 1], [w["a"], w["b"], w["c"]]               # a = 0, b = 1, c = 2
    G = goloso(p, ws)
    opt, tom, no = dp(p, ws)
    print(f"goloso toma {sorted('abc'[v] for v in G)}: peso {peso(G, ws)}")
    print(f"recurrencia (raíz en a): tom = {tom}, no = {no}, óptimo = {opt}\n")

    print("Familia: estrella con k hojas de peso 1 y centro de peso 2")
    print(f"{'k':>6} {'goloso':>7} {'óptimo':>7} {'razón':>8} {'1/Delta':>8}")
    for k in (2, 4, 8, 16, 64, 256, 1024):
        p, w = estrella(k)
        g, o = peso(goloso(p, w), w), dp(p, w)[0]
        print(f"{k:>6} {g:>7} {o:>7} {coma(g / o):>8} {coma(1 / k):>8}")
    print()

    peor = min(peso(goloso(p, w), w) / dp(p, w)[0]
               for p, w in ((forma("camino", 10, rng), [rng.randint(1, 9) for _ in range(10)])
                            for _ in range(20000)))
    print(f"caminos (Delta = 2): peor razón en 20000 caminos al azar de 10 vértices: {coma(peor, 3)}")
    p, w = [-1, 0, 1], [8, 9, 8]
    print(f"  camino 8 - 9 - 8: goloso {peso(goloso(p, w), w)}, óptimo {dp(p, w)[0]},"
          f" razón {coma(peso(goloso(p, w), w) / dp(p, w)[0], 3)}")
    print()

    print("Porcentaje de fallos, 2000 árboles de 10 vértices con pesos 1..9:")
    print(f"{'forma':>9} {'goloso':>8} {'dp con error':>13}")
    g = lambda p, w: peso(goloso(p, w), w)
    for nombre in ("estrella", "camino", "azar"):
        print(f"{nombre:>9} {coma(tasa_de_fallo(g, nombre, rng), 1):>7} % "
              f"{coma(tasa_de_fallo(dp_con_error, nombre, rng), 1):>11} %")
