"""Ejercicio 1 (Parte II): comprobar un producto de polinomios evaluando en Z_17.

* (a) evalúa los dos lados de la afirmación en r = 4, módulo 17.
* (b) recorre los 17 valores de r y cuenta cuántos dicen "sí"; compara con d/p.
* (c) busca por fuerza bruta, entre los 17^4 polinomios de grado a lo sumo 3 módulo 17,
  los de grado 3 distintos del producto que pasan con la mayor probabilidad.
* (d) rondas necesarias según la cota, y la simulación de rondas independientes
  frente a rondas que reutilizan el mismo r (el error plantado).

Uso:  python3 ej01_polinomios.py
"""
import itertools
import math
import random

P = 17
A = [1, 2, 3]            # 1 + 2x + 3x^2  (coeficientes de grado 0 en adelante)
B = [4, 5]               # 4 + 5x
AFIRMADO = [6, 10, 23, 15]


def producto(a, b):
    c = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            c[i + j] += x * y
    return c


def horner(c, r, p=P):
    v = 0
    for x in reversed(c):
        v = (v * r + x) % p
    return v


def comprobar(a, b, c, r, p=P):
    """Una ronda: ¿A(r) B(r) = C(r) en Z_p?"""
    return horner(a, r, p) * horner(b, r, p) % p == horner(c, r, p)


def pasan(a, b, c, p=P):
    return [r for r in range(p) if comprobar(a, b, c, r, p)]


def resta(c, d):
    n = max(len(c), len(d))
    c, d = c + [0] * (n - len(c)), d + [0] * (n - len(d))
    return [x - y for x, y in zip(c, d)]


def rondas_pasadas(c, k, rng, mismo_r):
    r = rng.randrange(P)
    for t in range(k):
        if not mismo_r:
            r = rng.randrange(P)
        if not comprobar(A, B, c, r):
            return t
    return k


def fraccion(c, K, T, rng, mismo_r):
    pas = [rondas_pasadas(c, K, rng, mismo_r) for _ in range(T)]
    return [sum(x >= k for x in pas) / T for k in range(1, K + 1)]


def fuerza_bruta_grado3(C):
    """Todos los polinomios de grado exactamente 3 en Z_17 distintos de C mod 17,
    agrupados por cuántos r los aceptan."""
    Cm = [x % P for x in C]
    por_cuenta = {}
    for q in itertools.product(range(P), repeat=4):
        q = list(q)
        if q[3] == 0 or q == Cm:
            continue
        s = sum(horner(q, r) == horner(Cm, r) for r in range(P))
        por_cuenta.setdefault(s, []).append(q)
    return por_cuenta


if __name__ == "__main__":
    C = producto(A, B)
    assert C == [4, 13, 22, 15]
    D = resta(AFIRMADO, C)
    assert D == [2, -3, 1, 0]                      # (x - 1)(x - 2)
    print(f"producto verdadero C = {C}   afirmado = {AFIRMADO}")
    print(f"diferencia afirmado - C = {D}  =  (x - 1)(x - 2)\n")

    # (a)
    r = 4
    ia, ib, ic = horner(A, r), horner(B, r), horner(AFIRMADO, r)
    print(f"(a) r = 4: A(4) = {ia}, B(4) = {ib}, A(4)B(4) = {ia * ib} = {ia * ib % P} (mod 17); "
          f"lado derecho = {ic} (mod 17) -> {'sí' if ia * ib % P == ic else 'no'}")
    assert not comprobar(A, B, AFIRMADO, 4)

    # (b)
    ok = pasan(A, B, AFIRMADO)
    assert ok == [1, 2]
    print(f"\n(b) r que dicen 'sí': {ok}  ->  {len(ok)}/17 = {len(ok) / 17:.4f};  cota d/p = 3/17 = {3 / 17:.4f}")
    print("    r : A(r)B(r)  lado derecho")
    for r in range(P):
        print(f"   {r:>2} : {horner(A, r) * horner(B, r) % P:>7}  {horner(AFIRMADO, r):>12}"
              f"{'   <- sí' if r in ok else ''}")

    # (c)
    grupos = fuerza_bruta_grado3(C)
    mejor = max(grupos)
    print(f"\n(c) fuerza bruta sobre los polinomios de grado 3 mod 17 distintos de C:")
    for s in sorted(grupos):
        print(f"    aceptados por {s} valores de r: {len(grupos[s]):>6} polinomios")
    assert mejor == 3 and len(grupos[3]) == 15 * math.comb(17, 3)
    Q = [x + y for x, y in zip(C, [-6, 11, -6, 1])]  # C + (x-1)(x-2)(x-3)
    assert pasan(A, B, Q) == [1, 2, 3]
    print(f"    ejemplo: Q = C + (x-1)(x-2)(x-3) = {Q}: acepta r = {pasan(A, B, Q)} -> 3/17, alcanza la cota")
    Z = [C[0] + 17] + C[1:]
    assert pasan(A, B, Z) == list(range(17))
    print(f"    falso en Z pero invisible mod 17: {Z} (difiere en 17): acepta los 17 valores")

    # (d)
    k = next(k for k in itertools.count(1) if (3 / 17) ** k < 1e-6)
    assert k == 8
    k_real = next(k for k in itertools.count(1) if (2 / 17) ** k < 1e-6)
    print(f"\n(d) rondas según la cota (3/17)^k < 1e-6: k = {k}  ((3/17)^8 = {(3 / 17) ** 8:.2e}, "
          f"(3/17)^7 = {(3 / 17) ** 7:.2e})")
    print(f"    para esta afirmación concreta (2/17)^k < 1e-6 ya con k = {k_real}")

    rng = random.Random(1)
    K, T = 8, 200000
    for nombre, c, q in (("afirmación del enunciado", AFIRMADO, 2), ("Q de (c)", Q, 3)):
        nuevo = fraccion(c, K, T, rng, False)
        mismo = fraccion(c, K, T, rng, True)
        print(f"\n    {nombre}, {T} corridas: fracción que pasa k rondas")
        print(f"     k   r nuevo cada ronda   mismo r   ({q}/17)^k")
        for kk in (1, 2, 3, 4, 6, 8):
            print(f"    {kk:>2}   {nuevo[kk - 1]:>18.6f}   {mismo[kk - 1]:>7.4f}   {(q / 17) ** kk:.6f}")
