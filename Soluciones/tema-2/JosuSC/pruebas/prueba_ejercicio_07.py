#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ejercicio 7 - Casos de prueba
El goloso "toma el de mayor peso, borra a sus vecinos y repite" para el
conjunto independiente de peso máximo en un árbol (capítulo 11, §2-§5).

Qué se comprueba:
  1. Ese goloso es el goloso genérico del capítulo 10, §1 sobre los conjuntos
     independientes del árbol (mismo resultado, mismo desempate).
  2. (a) En el camino a - b - c: A = {b}, B = {a, c} rompen (I3); los pesos
     del Teorema 2 son (2, 3, 2); el goloso da 3 y la recurrencia del
     capítulo 11, §3 da 4.
  3. (b) En la estrella con centro de peso 2 y k hojas de peso 1 el goloso da
     2 y el óptimo k: razón 2/k -> 0. La cota w(goloso) >= w(OPT)/Delta vale
     en 3000 árboles al azar, y con centro 1 + eps la estrella la alcanza.
  4. (c) Las ocho baterías del capítulo 11, §3 (mismas semillas): las
     estrellas no atrapan al error plantado de la §5 y sí atrapan al goloso,
     con pesos 1 y con pesos al azar.

Ejecutar:  python3 prueba_ejercicio_07.py
Solo usa la biblioteca estándar.
"""

import itertools
import random
from fractions import Fraction


# ----------------------------------------------------------------------
# El capítulo 11: árboles por padres (padre[i] < i), fuerza bruta, DP y error
# ----------------------------------------------------------------------
def hijos_de(padre):
    hijos = [[] for _ in padre]
    for v in range(1, len(padre)):
        hijos[padre[v]].append(v)
    return hijos


def fuerza_bruta(padre, w):
    n, mejor = len(padre), 0
    for m in range(1 << n):
        if any(m >> v & 1 and m >> padre[v] & 1 for v in range(1, n)):
            continue
        mejor = max(mejor, sum(w[v] for v in range(n) if m >> v & 1))
    return mejor


def dp(padre, w):
    """La recurrencia del capítulo 11, §3: tom y no."""
    hijos = hijos_de(padre)
    tom, no = [0] * len(padre), [0] * len(padre)
    for v in reversed(range(len(padre))):
        tom[v] = w[v] + sum(no[c] for c in hijos[v])
        no[v] = sum(max(tom[c], no[c]) for c in hijos[v])
    return max(tom[0], no[0]) if padre else 0


def dp_con_error(padre, w):
    """El error plantado del capítulo 11, §5: si no tomo v, tomo a sus hijos."""
    hijos = hijos_de(padre)
    t, n_ = [0] * len(padre), [0] * len(padre)
    for v in reversed(range(len(padre))):
        t[v] = w[v] + sum(n_[c] for c in hijos[v])
        n_[v] = sum(t[c] for c in hijos[v])
    return max(t[0], n_[0])


def forma(nombre, n, rng):
    if nombre == "azar":
        return [-1] + [rng.randrange(i) for i in range(1, n)]
    if nombre == "camino":
        return [-1] + list(range(n - 1))
    if nombre == "estrella":
        return [-1] + [0] * (n - 1)
    padre = [-1]
    for i in range(1, n):
        padre.append(rng.choice([0] + [j for j in range(1, i) if padre[j] == 0]))
    return padre


def baterias(resolver, semilla=11, por_bateria=100):
    rng, fallos = random.Random(semilla), {}
    for nombre in ["azar", "camino", "estrella", "altura 2"]:
        for pesos in ["unos", "al azar"]:
            mal = 0
            for _ in range(por_bateria):
                n = rng.randint(1, 10)
                p = forma(nombre, n, rng)
                ws = [1] * n if pesos == "unos" else [rng.randint(1, 9) for _ in range(n)]
                mal += resolver(p, ws) != fuerza_bruta(p, ws)
            fallos[(nombre, pesos)] = mal
    return fallos


# ----------------------------------------------------------------------
# El goloso del ejercicio, y el goloso genérico del capítulo 10
# ----------------------------------------------------------------------
def vecinos(padre):
    ady = [set() for _ in padre]
    for v in range(1, len(padre)):
        ady[v].add(padre[v])
        ady[padre[v]].add(v)
    return ady


def goloso_borrar(padre, w):
    """Toma el vértice vivo de mayor peso (empates: menor índice), borra sus vecinos."""
    ady, vivos, S = vecinos(padre), set(range(len(padre))), []
    while vivos:
        v = min(vivos, key=lambda u: (-w[u], u))
        S.append(v)
        vivos -= ady[v] | {v}
    return S


def goloso_generico(padre, w):
    """Capítulo 10, §1: por peso decreciente, agrega si sigue siendo independiente."""
    ady, S = vecinos(padre), []
    for v in sorted(range(len(padre)), key=lambda u: -w[u]):      # sorted es estable
        if not any(u in S for u in ady[v]):
            S.append(v)
    return S


def peso(S, w):
    return sum(w[v] for v in S)


def main():
    rng = random.Random(7)

    # ------------------------------------------------------------------
    # 1) El goloso del ejercicio es el genérico del capítulo 10
    # ------------------------------------------------------------------
    for _ in range(3000):
        n = rng.randint(1, 12)
        p = forma(rng.choice(["azar", "camino", "estrella", "altura 2"]), n, rng)
        w = [rng.randint(1, 5) for _ in range(n)]
        assert sorted(goloso_borrar(p, w)) == sorted(goloso_generico(p, w))

    # ------------------------------------------------------------------
    # 2) (a) El camino de tres vértices
    # ------------------------------------------------------------------
    P3 = [-1, 0, 1]                                   # a = 0, b = 1, c = 2
    ind = [frozenset(C) for r in range(4) for C in itertools.combinations(range(3), r)
           if not any(u in C and v in C for u, v in [(0, 1), (1, 2)])]
    assert sorted(map(sorted, ind)) == sorted([[], [0], [1], [2], [0, 2]])
    A, B = frozenset({1}), frozenset({0, 2})
    assert not any(A | {e} in ind for e in B - A)     # (I3) falla
    a = len(A)
    w3 = [a + 1, a + 2, a + 1]                        # Teorema 2: (2, 3, 2)
    assert w3 == [2, 3, 2]
    G = goloso_borrar(P3, w3)
    assert G == [1] and peso(G, w3) == 3
    assert dp(P3, w3) == 4 == fuerza_bruta(P3, w3)
    # la tabla de §3 con raíz a: c = (2, 0), b = (3, 2), a = (4, 3)
    hijos = hijos_de(P3)
    tom, no = [0] * 3, [0] * 3
    for v in reversed(range(3)):
        tom[v] = w3[v] + sum(no[c] for c in hijos[v])
        no[v] = sum(max(tom[c], no[c]) for c in hijos[v])
    assert (tom, no) == ([4, 3, 2], [3, 2, 0])

    # ------------------------------------------------------------------
    # 3) (b) Estrellas y la cota 1/Delta
    # ------------------------------------------------------------------
    razones = {}
    for k in (2, 5, 10, 100, 1000):
        p = [-1] + [0] * k
        w = [2] + [1] * k
        g = peso(goloso_borrar(p, w), w)
        opt = dp(p, w)
        assert (g, opt) == (2, k) if k >= 2 else True
        razones[k] = Fraction(g, opt)
    assert razones[1000] == Fraction(2, 1000)
    for _ in range(3000):
        n = rng.randint(2, 12)
        p = forma(rng.choice(["azar", "camino", "estrella", "altura 2"]), n, rng)
        w = [rng.randint(1, 20) for _ in range(n)]
        delta = max(len(s) for s in vecinos(p))
        assert delta * peso(goloso_borrar(p, w), w) >= fuerza_bruta(p, w)
    eps = Fraction(1, 1000)
    for k in (3, 10, 50):                             # centro 1 + eps: razón (1 + eps)/k
        p, w = [-1] + [0] * k, [1 + eps] + [1] * k
        assert Fraction(peso(goloso_borrar(p, w), w)) / dp(p, w) == (1 + eps) / k

    # ------------------------------------------------------------------
    # 4) (c) Las baterías del capítulo 11, §3, contra los dos
    # ------------------------------------------------------------------
    err = baterias(dp_con_error)
    gol = baterias(lambda p, w: peso(goloso_borrar(p, w), w))
    assert err[("estrella", "unos")] == err[("estrella", "al azar")] == 0
    assert err[("camino", "unos")] == 0
    assert gol[("estrella", "unos")] > 0 and gol[("estrella", "al azar")] > 0
    # en las estrellas el goloso falla exactamente cuando el centro es el más
    # pesado (o empata y gana el desempate) y las hojas suman más que él
    for k in range(1, 8):
        for w in itertools.product(range(1, 5), repeat=k + 1):
            p = [-1] + [0] * k
            falla = peso(goloso_borrar(p, list(w)), w) < dp(p, list(w))
            centro_primero = all(w[0] >= x for x in w[1:])
            assert falla == (centro_primero and sum(w[1:]) > w[0])

    print("ejercicio 7: todo correcto")
    print("  goloso 'borrar vecinos' = goloso genérico del capítulo 10 en 3000 árboles")
    print("  (a) camino a-b-c, pesos (2, 3, 2): goloso 3, recurrencia 4")
    print(f"  (b) estrella centro 2 + k hojas 1: razones {[str(razones[k]) for k in razones]}")
    print("      cota w(goloso) >= w(OPT)/Delta en 3000 árboles; centro 1+eps la alcanza")
    print("  (c) fallos por batería (de 100):")
    print(f"      {'batería':22s} {'error de §5':>12s} {'goloso':>8s}")
    for clave in err:
        print(f"      {clave[0] + ', ' + clave[1]:22s} {err[clave]:>12d} {gol[clave]:>8d}")


if __name__ == "__main__":
    main()
