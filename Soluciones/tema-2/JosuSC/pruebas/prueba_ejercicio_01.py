#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ejercicio 1 - Casos de prueba
Comprobar (1 + 2x + 3x^2)(4 + 5x) = 6 + 10x + 23x^2 + 15x^3 evaluando en Z_17.

Qué se comprueba:
  1. El producto verdadero es 4 + 13x + 22x^2 + 15x^3, y la diferencia
     D = C - AB es x^2 - 3x + 2 = (x - 1)(x - 2).
  2. (a) En r = 4: A(4) = 6, B(4) = 7, A(4)B(4) = 8 y C(4) = 14 en Z_17, así
     que la comprobación dice "no" y r = 4 es un testigo.
  3. (b) Los r de Z_17 que dicen "sí" son exactamente {1, 2}: fracción 2/17,
     por debajo de la cota d/p = 3/17 porque D tiene grado 2.
  4. (c) Enumerando los 17^4 - 1 polinomios D != 0 de grado <= 3 sobre Z_17,
     ninguno tiene más de 3 raíces: 3/17 es lo máximo posible. La afirmación
     C' = 4 + 15x + 19x^2 + 16x^3 (D = x(x - 1)(x - 2)) la alcanza.
     Una afirmación falsa en Z con D = 0 en Z_17 pasa con probabilidad 1.
  5. (d) Con la cota 3/17 hacen falta 8 rondas independientes para bajar de
     10^-6 (7 no alcanzan); con el mismo r en todas el error no baja nunca.
     Se mide también por simulación.
  6. Extra: 4 puntos distintos de Z_17 deciden la igualdad en Z_17 sin error
     (el teorema del capítulo 7, §2).

Ejecutar:  python3 prueba_ejercicio_01.py
Solo usa la biblioteca estándar.
"""

import itertools
import random
from fractions import Fraction

P = 17
A = [1, 2, 3]            # 1 + 2x + 3x^2   (coeficientes de grado 0 hacia arriba)
B = [4, 5]               # 4 + 5x
C = [6, 10, 23, 15]      # la afirmación


def multiplicar(a, b):
    """El producto escolar (capítulo 7, §1): el oráculo."""
    c = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            c[i + j] += x * y
    return c


def evaluar(poli, r, p=P):
    """Horner módulo p: O(grado) operaciones."""
    v = 0
    for coef in reversed(poli):
        v = (v * r + coef) % p
    return v


def ronda(a, b, c, r, p=P):
    """Una ronda de la comprobación: ¿A(r) B(r) = C(r) en Z_p?"""
    return evaluar(a, r, p) * evaluar(b, r, p) % p == evaluar(c, r, p)


def restar(c, d):
    n = max(len(c), len(d))
    c, d = c + [0] * (n - len(c)), d + [0] * (n - len(d))
    return [x - y for x, y in zip(c, d)]


def raices(poli, p=P):
    return [r for r in range(p) if evaluar(poli, r, p) == 0]


def rondas_necesarias(error_ronda, objetivo):
    """Menor k con error_ronda^k < objetivo, en aritmética exacta."""
    k, e = 0, Fraction(1)
    while e >= objetivo:
        k += 1
        e *= error_ronda
    return k


def main():
    # ------------------------------------------------------------------
    # 1) El producto verdadero y la diferencia
    # ------------------------------------------------------------------
    AB = multiplicar(A, B)
    assert AB == [4, 13, 22, 15], AB
    D = restar(C, AB)
    assert D == [2, -3, 1, 0], D
    # D = (x - 1)(x - 2) sobre los enteros
    assert multiplicar([-1, 1], [-2, 1]) == D[:3]

    # ------------------------------------------------------------------
    # 2) (a) Evaluar en r = 4
    # ------------------------------------------------------------------
    a4, b4, c4 = evaluar(A, 4), evaluar(B, 4), evaluar(C, 4)
    assert (a4, b4, a4 * b4 % P, c4) == (6, 7, 8, 14)
    assert 1 + 2 * 4 + 3 * 16 == 57 and 57 % 17 == 6
    assert 6 + 10 * 4 + 23 * 16 + 15 * 64 == 1374 and 1374 % 17 == 14
    assert not ronda(A, B, C, 4)                    # dice "no": r = 4 es testigo
    assert evaluar(D, 4) == (c4 - a4 * b4) % P == 6

    # ------------------------------------------------------------------
    # 3) (b) Todos los r que dicen "sí"
    # ------------------------------------------------------------------
    pasan = [r for r in range(P) if ronda(A, B, C, r)]
    assert pasan == [1, 2] == raices(D)
    assert Fraction(len(pasan), P) == Fraction(2, 17) < Fraction(3, 17)

    # ------------------------------------------------------------------
    # 4) (c) El máximo posible es 3/17 y C' lo alcanza
    # ------------------------------------------------------------------
    histograma = {}
    for coefs in itertools.product(range(P), repeat=4):
        if any(coefs):
            z = len(raices(list(coefs)))
            histograma[z] = histograma.get(z, 0) + 1
    assert max(histograma) == 3                       # nunca más de d = 3 raíces
    assert histograma[3] == 680 * 16                  # λ(x-a)(x-b)(x-c): C(17,3) * 16

    D2 = [0, 2, -3, 1]                                # x(x - 1)(x - 2) = x^3 - 3x^2 + 2x
    C2 = [x + y for x, y in zip(AB, D2)]
    assert C2 == [4, 15, 19, 16]
    assert C2[3] % P != 0                             # sigue siendo de grado 3 en Z_17
    assert any(x % P for x in restar(C2, AB))         # distinto del producto en Z_17
    assert [r for r in range(P) if ronda(A, B, C2, r)] == [0, 1, 2]

    # Una afirmación falsa en Z que coincide con AB en Z_17: pasa siempre.
    C3 = [AB[0] + 17, AB[1], AB[2] + 17, AB[3]]       # 21 + 13x + 39x^2 + 15x^3
    assert C3 == [21, 13, 39, 15] and C3 != AB
    assert all(ronda(A, B, C3, r) for r in range(P))

    # ------------------------------------------------------------------
    # 5) (d) Cuántas rondas
    # ------------------------------------------------------------------
    k_cota = rondas_necesarias(Fraction(3, 17), Fraction(1, 10**6))
    assert k_cota == 8
    assert Fraction(3, 17) ** 8 < Fraction(1, 10**6) <= Fraction(3, 17) ** 7
    k_esta = rondas_necesarias(Fraction(2, 17), Fraction(1, 10**6))
    assert k_esta == 7                                # para esta afirmación en concreto

    # Simulación: k rondas independientes contra k rondas con el mismo r
    rng = random.Random(17)
    T = 200_000
    indep = {k: 0 for k in (1, 2, 3)}
    mismo = {k: 0 for k in (1, 2, 3, 8)}
    for _ in range(T):
        rs = [rng.randrange(P) for _ in range(3)]
        for k in indep:
            indep[k] += all(ronda(A, B, C2, r) for r in rs[:k])
        r0 = rng.randrange(P)
        for k in mismo:
            mismo[k] += all(ronda(A, B, C2, r0) for _ in range(k))
    for k in indep:                                   # (3/17)^k, dentro del ruido
        esperado = (3 / 17) ** k
        assert abs(indep[k] / T - esperado) < 4 * (esperado / T) ** 0.5 + 1e-4
    for k in mismo:                                   # siempre 3/17, k da igual
        assert abs(mismo[k] / T - 3 / 17) < 0.005

    # ------------------------------------------------------------------
    # 6) Extra: 4 puntos distintos bastan en Z_17 (d + 1 puntos, capítulo 7, §2)
    # ------------------------------------------------------------------
    for coefs in itertools.product(range(P), repeat=4):
        if any(coefs):
            assert any(evaluar(list(coefs), r) for r in (0, 1, 2, 3))

    print("ejercicio 1: todo correcto")
    print(f"  AB = 4 + 13x + 22x^2 + 15x^3;  D = C - AB = (x - 1)(x - 2)")
    print(f"  (a) r = 4: A(4)B(4) = {a4 * b4 % P}, C(4) = {c4}  -> 'no'")
    print(f"  (b) r que pasan: {pasan}  -> 2/17 = {2 / 17:.4f}  (cota 3/17 = {3 / 17:.4f})")
    print(f"  (c) C' = 4 + 15x + 19x^2 + 16x^3 pasa en r = 0, 1, 2  -> 3/17")
    print(f"      polinomios D != 0 de grado <= 3 por número de raíces: "
          f"{dict(sorted(histograma.items()))}")
    print(f"  (d) rondas por la cota: {k_cota};  para esta afirmación: {k_esta};"
          f"  con el mismo r: nunca")
    print(f"      simulado con C': indep {[round(indep[k] / T, 5) for k in indep]}"
          f"  mismo r {[round(mismo[k] / T, 4) for k in mismo]}")


if __name__ == "__main__":
    main()
