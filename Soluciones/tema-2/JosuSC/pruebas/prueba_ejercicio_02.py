#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ejercicio 2 - Casos de prueba
Dos golosos para el árbol binario de búsqueda óptimo (capítulo 12, §2):
  (i)  la raíz es la clave más buscada;
  (ii) la raíz es la clave que deja más liviano el más pesado de sus subárboles.

Qué se comprueba:
  1. La DP de la §2 coincide con la enumeración de todos los árboles (oráculo).
  2. (a) f = (4, 3, 2): la regla (i) cuesta 16 y el óptimo 15.
         f = (4, 2, 5): la regla (ii) cuesta 20 y el óptimo 19, sin empates.
     Cada instancia separa las reglas: la otra regla sí es óptima en ella.
  3. Con n <= 2 las dos reglas son óptimas siempre; con n = 3 y frecuencias
     distintas en 1..9, (4, 3, 2) y su espejo son los fallos de (i) con el
     menor máximo, y (4, 2, 5) y su espejo los de (ii).
  4. (b) La rotación que sube a m sobre su padre p cambia el costo en
     exactamente f_p + w(C) - f_m - w(A) (se comprueba en miles de árboles
     al azar), y en el óptimo de (4, 3, 2) subir la clave más buscada a la
     raíz SUBE el costo de 15 a 16: el intercambio no se puede escribir.
  5. Intercambiar las etiquetas de la raíz y de m rompe el orden de búsqueda.
  6. Extra: con f = (n, n-1, ..., 1) la regla (i) arma una cadena de costo
     n(n+1)(n+2)/6, y la razón contra el óptimo crece sin cota.

Ejecutar:  python3 prueba_ejercicio_02.py
Solo usa la biblioteca estándar.
"""

import itertools
import math
import random


def abb_optimo(f):
    """La DP de la §2: c[i][j] = w(i, j) + min_k (c[i][k-1] + c[k][j])."""
    n = len(f)
    pre = [0]
    for x in f:
        pre.append(pre[-1] + x)
    c = [[0] * (n + 1) for _ in range(n + 1)]
    K = [[0] * (n + 1) for _ in range(n + 1)]
    for d in range(1, n + 1):
        for i in range(n - d + 1):
            j = i + d
            mejor = None
            for k in range(i + 1, j + 1):
                v = c[i][k - 1] + c[k][j]
                if mejor is None or v <= mejor:
                    mejor, K[i][j] = v, k
            c[i][j] = mejor + pre[j] - pre[i]
    return c, K


def arboles(i, j):
    """Todos los árboles con las claves i+1..j, como (raíz, izq, der)."""
    if i == j:
        yield None
        return
    for k in range(i + 1, j + 1):
        for izq in arboles(i, k - 1):
            for der in arboles(k, j):
                yield (k, izq, der)


def costo(arbol, f, nivel=1):
    """La definición: sum f_k (p_k + 1)."""
    if arbol is None:
        return 0
    k, izq, der = arbol
    return f[k - 1] * nivel + costo(izq, f, nivel + 1) + costo(der, f, nivel + 1)


def goloso(f, regla):
    """Construye el árbol de la regla y lo evalúa con la recurrencia de la §2.
    Devuelve (costo, árbol, hubo_empate)."""
    pre = [0]
    for x in f:
        pre.append(pre[-1] + x)
    w = lambda i, j: pre[j] - pre[i]
    empate = [False]

    def rec(i, j):
        if i == j:
            return 0, None
        claves = range(i + 1, j + 1)
        if regla == "i":
            valor = {k: -f[k - 1] for k in claves}                   # la más buscada
        else:
            valor = {k: max(w(i, k - 1), w(k, j)) for k in claves}   # min del más pesado
        mejor = min(valor.values())
        candidatas = [k for k in claves if valor[k] == mejor]
        empate[0] |= len(candidatas) > 1
        k = candidatas[0]
        ci, ti = rec(i, k - 1)
        cd, td = rec(k, j)
        return w(i, j) + ci + cd, (k, ti, td)

    c, arbol = rec(0, len(f))
    return c, arbol, empate[0]


# ----------------------------------------------------------------------
# Rotaciones (parte (b))
# ----------------------------------------------------------------------
def peso(arbol, f):
    if arbol is None:
        return 0
    k, izq, der = arbol
    return f[k - 1] + peso(izq, f) + peso(der, f)


def subir_hijo(arbol, lado):
    """Rota el hijo `lado` ('izq' o 'der') de la raíz por encima de ella."""
    k, izq, der = arbol
    if lado == "izq":                 # p(m(A, B), C)  ->  m(A, p(B, C))
        m, A, Bm = izq
        return (m, A, (k, Bm, der))
    m, Bm, A = der                    # p(C, m(B, A))  ->  m(p(C, B), A)
    return (m, (k, izq, Bm), A)


def en_orden(arbol):
    if arbol is None:
        return []
    k, izq, der = arbol
    return en_orden(izq) + [k] + en_orden(der)


def arbol_al_azar(claves, rng):
    if not claves:
        return None
    i = rng.randrange(len(claves))
    return (claves[i], arbol_al_azar(claves[:i], rng), arbol_al_azar(claves[i + 1:], rng))


def arbol_de_K(K, i, j):
    if i == j:
        return None
    k = K[i][j]
    return (k, arbol_de_K(K, i, k - 1), arbol_de_K(K, k, j))


def main():
    # ------------------------------------------------------------------
    # 1) La DP contra la enumeración
    # ------------------------------------------------------------------
    rng = random.Random(12)
    for n in range(1, 8):
        for _ in range(15):
            f = [rng.randint(0, 9) for _ in range(n)]
            assert abb_optimo(f)[0][0][n] == min(costo(a, f) for a in arboles(0, n))

    # ------------------------------------------------------------------
    # 2) (a) Las dos instancias
    # ------------------------------------------------------------------
    f1 = [4, 3, 2]
    c_opt1 = abb_optimo(f1)[0][0][3]
    c_i1, arbol_i1, emp = goloso(f1, "i")
    assert (c_i1, c_opt1) == (16, 15) and not emp
    assert arbol_i1 == (1, None, (2, None, (3, None, None)))      # una cadena
    assert costo(arbol_i1, f1) == 16
    assert goloso(f1, "ii")[0] == 15                              # (ii) acierta aquí

    f2 = [4, 2, 5]
    c_opt2 = abb_optimo(f2)[0][0][3]
    c_ii2, arbol_ii2, emp = goloso(f2, "ii")
    assert (c_ii2, c_opt2) == (20, 19) and not emp                # sin empates en (ii)
    assert arbol_ii2 == (2, (1, None, None), (3, None, None))     # la clave liviana arriba
    assert costo(arbol_ii2, f2) == 20
    assert goloso(f2, "i")[0] == 19                               # (i) acierta aquí
    # El óptimo de f2 es la cadena 3 -> 1 -> 2
    assert costo((3, (1, None, (2, None, None)), None), f2) == 19

    # ------------------------------------------------------------------
    # 3) Minimalidad
    # ------------------------------------------------------------------
    for a, b in itertools.permutations(range(1, 30), 2):          # n = 2
        for r in ("i", "ii"):
            assert goloso([a, b], r)[0] == abb_optimo([a, b])[0][0][2]
    fallos = {"i": [], "ii": []}
    for f in itertools.permutations(range(1, 10), 3):             # n = 3, distintas
        f = list(f)
        opt = abb_optimo(f)[0][0][3]
        for r in ("i", "ii"):
            c, _, emp = goloso(f, r)
            if not emp and c > opt:
                fallos[r].append(f)
    menor_max = {r: min(max(f) for f in fallos[r]) for r in fallos}
    assert menor_max == {"i": 4, "ii": 5}
    assert sorted(f for f in fallos["i"] if max(f) == 4) == [[2, 3, 4], [4, 3, 2]]
    assert sorted(f for f in fallos["ii"] if max(f) == 5) == [[4, 2, 5], [5, 2, 4]]

    # ------------------------------------------------------------------
    # 4) (b) La fórmula de la rotación y el intercambio que sube el costo
    # ------------------------------------------------------------------
    rng = random.Random(2)
    rotaciones = 0
    for _ in range(3000):
        n = rng.randint(2, 9)
        f = [rng.randint(0, 20) for _ in range(n)]
        T = arbol_al_azar(list(range(1, n + 1)), rng)
        k, izq, der = T
        for lado, hijo, otro in (("izq", izq, der), ("der", der, izq)):
            if hijo is None:
                continue
            m, h_izq, h_der = hijo
            A = h_izq if lado == "izq" else h_der      # el que sube con m
            T2 = subir_hijo(T, lado)
            assert en_orden(T2) == en_orden(T) == list(range(1, n + 1))
            delta = costo(T2, f) - costo(T, f)
            assert delta == f[k - 1] + peso(otro, f) - f[m - 1] - peso(A, f)
            rotaciones += 1

    # En el óptimo de (4, 3, 2): raíz 2, hijos 1 y 3. La más buscada es 1.
    c, K = abb_optimo(f1)
    T_opt = arbol_de_K(K, 0, 3)
    assert T_opt == (2, (1, None, None), (3, None, None)) and costo(T_opt, f1) == 15
    T_sub = subir_hijo(T_opt, "izq")                   # 1 sube, 2 y {3} bajan
    assert T_sub == (1, None, (2, None, (3, None, None)))
    assert costo(T_sub, f1) == 16                      # Δ = 3 + 2 - 4 - 0 = +1
    # La afirmación "hay un óptimo con la más buscada en la raíz" es falsa aquí
    costos = sorted(costo(a, f1) for a in arboles(0, 3))
    assert costos == [15, 16, 17, 19, 20]
    assert min(costo(a, f1) for a in arboles(0, 3) if a[0] == 1) == 16
    # Una instancia donde fallan las dos reglas a la vez
    f3 = [3, 4, 2, 6]
    assert (goloso(f3, "i")[0], goloso(f3, "ii")[0], abb_optimo(f3)[0][0][4]) == (29, 31, 28)
    assert not goloso(f3, "ii")[2]

    # ------------------------------------------------------------------
    # 5) Cambiar las etiquetas no da un árbol de búsqueda
    # ------------------------------------------------------------------
    T_etiquetas = (1, (2, None, None), (3, None, None))
    assert en_orden(T_etiquetas) != sorted(en_orden(T_etiquetas))

    # ------------------------------------------------------------------
    # 6) Extra: la familia decreciente
    # ------------------------------------------------------------------
    razones, razones_ii = [], []
    for n in (4, 8, 16, 32, 64, 128):
        f = list(range(n, 0, -1))
        ci = goloso(f, "i")[0]
        cii = goloso(f, "ii")[0]
        opt = abb_optimo(f)[0][0][n]
        assert ci == n * (n + 1) * (n + 2) // 6
        # el óptimo no pasa del árbol equilibrado: todas a profundidad <= piso(log2 n)
        assert opt <= (math.floor(math.log2(n)) + 1) * n * (n + 1) // 2
        assert ci / opt >= (n + 2) / (3 * (math.floor(math.log2(n)) + 1))
        razones.append(round(ci / opt, 2))
        razones_ii.append(round(cii / opt, 3))
    assert razones == sorted(razones) and razones[-1] > 7
    assert max(razones_ii) < 1.01

    print("ejercicio 2: todo correcto")
    print(f"  (a) regla (i),  f = {f1}: goloso {c_i1}, óptimo {c_opt1}  (la (ii) da 15)")
    print(f"      regla (ii), f = {f2}: goloso {c_ii2}, óptimo {c_opt2}  (la (i) da 19)")
    print(f"      n = 3: menor frecuencia máxima con fallo: {menor_max}")
    print(f"  (b) fórmula de la rotación comprobada en {rotaciones} rotaciones;")
    print(f"      subir la clave 1 en el óptimo de (4, 3, 2): costo 15 -> 16")
    print(f"  extra: cadena de (i) / óptimo con f = (n, ..., 1), n = 4..128: {razones}")
    print(f"         la regla (ii) / óptimo en la misma familia:            {razones_ii}")


if __name__ == "__main__":
    main()
