"""Ejercicio 7: todos los números de la entrada en unario.

* (a) los algoritmos pseudopolinomiales son polinomiales en unario (suma de
  subconjuntos, partición, mochila); 3-PARTICIÓN y el makespan con m libre siguen
  duros: se mide cuántos estados necesita la tabla natural cuando crece m.
* (b) tamaño en unario de la salida de 3-SAT -> suma de subconjuntos (exponencial)
  y de 3-PARTICIÓN -> makespan (lineal).
* (c) el FPTAS de la mochila en este modelo: correcto, pero más lento que la tabla
  exacta cuando vmax < n/eps.

Escribe figuras/ej07_datos.json.

Uso:  python3 ej07_unario.py
"""
import itertools
import json
import os
import random
import time
from fractions import Fraction

from figuras_svg import CARPETA


# ---------------------------------------------------------------- (a)
def suma_subconjuntos(a, T):
    """Tabla de sumas alcanzables 0..T: O(n T) celdas. Devuelve (sí/no, celdas)."""
    alcanzable = [True] + [False] * T
    celdas = 0
    for x in a:
        for s in range(T, x - 1, -1):
            celdas += 1
            if alcanzable[s - x]:
                alcanzable[s] = True
    return alcanzable[T], celdas


def particion(a):
    S = sum(a)
    return S % 2 == 0 and suma_subconjuntos(a, S // 2)[0]


def mochila_decision(p, v, W, K):
    """¿hay un subconjunto con peso <= W y valor >= K?  Tabla por pesos, O(n W)."""
    mejor = [0] * (W + 1)
    for pi, vi in zip(p, v):
        for c in range(W, pi - 1, -1):
            mejor[c] = max(mejor[c], mejor[c - pi] + vi)
    return mejor[W] >= K


def sumas_bruta(a, T):
    return any(sum(x for x, b in zip(a, bits) if b) == T
               for bits in itertools.product((0, 1), repeat=len(a)))


def mochila_bruta(p, v, W):
    return max(sum(vi for vi, b in zip(v, bits) if b)
               for bits in itertools.product((0, 1), repeat=len(p))
               if sum(pi for pi, b in zip(p, bits) if b) <= W)


def estados_makespan(t, m, B):
    """Tabla natural del makespan con m máquinas: los vectores de cargas (ordenados,
    sin pasar de B) alcanzables.  Devuelve (hay asignación con makespan <= B,
    máximo de estados en una capa)."""
    capa = {tuple([0] * m)}
    maximo = 1
    for x in t:
        nueva = set()
        for cargas in capa:
            for i in range(m):
                if cargas[i] + x <= B and (i == 0 or cargas[i] != cargas[i - 1]):
                    c = list(cargas)
                    c[i] += x
                    nueva.add(tuple(sorted(c)))
        capa = nueva
        maximo = max(maximo, len(capa))
    return bool(capa), maximo


def instancia_3particion(q, B, rng):
    """Instancia de sí: q grupos de tres números en (B/4, B/2) que suman B."""
    a = []
    while len(a) < 3 * q:
        x = rng.randint(B // 4 + 1, (B - 1) // 2)
        y = rng.randint(B // 4 + 1, (B - 1) // 2)
        z = B - x - y
        if B / 4 < z < B / 2:
            a += [x, y, z]
    rng.shuffle(a)
    return a


# ---------------------------------------------------------------- (b)
def a_suma(clausulas, n, base=10, meta_clausula=4):
    """Copia de la reducción del capítulo 19, §8."""
    k = len(clausulas)
    filas = []
    for i in range(1, n + 1):
        for nombre, l in ((f"y{i}", i), (f"z{i}", -i)):
            filas.append((nombre, [int(c == i - 1) for c in range(n)] +
                                  [int(l in cl) for cl in clausulas]))
    for j in range(k):
        for nombre, h in ((f"g{j + 1}", 1), (f"h{j + 1}", 2)):
            filas.append((nombre, [0] * n + [h * (c == j) for c in range(k)]))
    meta = [1] * n + [meta_clausula] * k
    valor = lambda d: sum(x * base ** e for e, x in enumerate(reversed(d)))
    return [valor(d) for _, d in filas], valor(meta)


def formula_al_azar(n, k, rng):
    cl = []
    for _ in range(k):
        vs = rng.sample(range(1, n + 1), 3)
        cl.append(tuple(v if rng.random() < 0.5 else -v for v in vs))
    return cl


def satisfacible(clausulas, n):
    return any(all(any((l > 0) == bool(bits[abs(l) - 1]) for l in cl) for cl in clausulas)
               for bits in itertools.product((0, 1), repeat=n))


def tam_unario(numeros):
    """Símbolos de una lista de números en unario: x símbolos por x, más un separador."""
    return sum(numeros) + len(numeros)


# ---------------------------------------------------------------- (c)
def mochila_valores(p, v, W):
    V = sum(v)
    INF = float("inf")
    peso = [0] + [INF] * V
    for i in range(len(p)):
        for x in range(V, v[i] - 1, -1):
            if peso[x - v[i]] + p[i] < peso[x]:
                peso[x] = peso[x - v[i]] + p[i]
    return max(x for x in range(V + 1) if peso[x] <= W), len(p) * (V + 1)


def fptas_mochila(p, v, W, eps):
    caben = [i for i in range(len(p)) if p[i] <= W]
    n, vmax = len(caben), max(v[i] for i in caben)
    vr = [(v[i] * n * eps.denominator) // (eps.numerator * vmax) for i in caben]
    # el valor real del conjunto se reconstruye con una tabla que guarda objetos
    V = sum(vr)
    INF = float("inf")
    peso = [0] + [INF] * V
    elegido = [frozenset()] + [None] * V
    for j, i in enumerate(caben):
        for x in range(V, vr[j] - 1, -1):
            if peso[x - vr[j]] + p[i] < peso[x]:
                peso[x] = peso[x - vr[j]] + p[i]
                elegido[x] = elegido[x - vr[j]] | {i}
    mejor = max(x for x in range(V + 1) if peso[x] <= W)
    return sum(v[i] for i in elegido[mejor]), n * (V + 1)


if __name__ == "__main__":
    rng = random.Random(7)
    datos = {}

    # ---- (a) suma de subconjuntos, partición, mochila contra fuerza bruta
    for _ in range(400):
        n = rng.randint(1, 9)
        a = [rng.randint(1, 20) for _ in range(n)]
        T = rng.randint(0, sum(a) + 3)
        assert suma_subconjuntos(a, T)[0] == sumas_bruta(a, T)
        assert particion(a) == (sum(a) % 2 == 0 and sumas_bruta(a, sum(a) // 2))
        p = [rng.randint(1, 15) for _ in range(n)]
        v = [rng.randint(1, 30) for _ in range(n)]
        W = rng.randint(1, sum(p))
        opt = mochila_bruta(p, v, W)
        assert mochila_decision(p, v, W, opt) and not mochila_decision(p, v, W, opt + 1)
    print("(a) 400 instancias: suma de subconjuntos, partición y mochila coinciden con la fuerza bruta\n")

    print("    tabla de suma de subconjuntos con n números y T en unario: celdas <= n T")
    print("        n        T   tamaño unario   celdas    n*T")
    filas_a = []
    for n in (10, 20, 40, 80):
        a = [rng.randint(1, 50) for _ in range(n)]
        T = sum(a) // 2
        res, celdas = suma_subconjuntos(a, T)
        u = tam_unario(a) + T
        assert celdas <= n * T <= u * u
        filas_a.append((n, T, u, celdas))
        print(f"    {n:>5} {T:>8} {u:>15} {celdas:>8} {n * T:>6}")

    print("\n    makespan con m = q máquinas sobre 3-PARTICIÓN de sí, B = 40 (todo en unario):")
    print("      q   tareas   estados de la tabla (máximo por capa)")
    est = []
    for q in range(2, 7):
        a = instancia_3particion(q, 40, rng)
        ok, mx = estados_makespan(sorted(a, reverse=True), q, 40)
        assert ok
        est.append((q, mx))
        print(f"    {q:>3} {3 * q:>8} {mx:>10}")
    datos["estados"] = est

    # ---- (b) tamaños de salida
    print("\n(b) 3-SAT -> suma de subconjuntos (base 10), m = 2n cláusulas; tamaño en unario de la salida")
    # comprobación de que la copia de la reducción es correcta
    for _ in range(120):
        n = 3
        k = rng.randint(1, 3)
        cl = formula_al_azar(n, k, rng)
        nums, T = a_suma(cl, n)
        assert sumas_bruta(nums, T) == satisfacible(cl, n)
    print("    (la copia de la reducción coincide con 3-SAT en 120 fórmulas pequeñas)")
    print("      n   cláusulas  dígitos   bits de T   símbolos en unario   unario / 10^(n+k)")
    sat = []
    for n in range(3, 11):
        k = 2 * n
        cl = formula_al_azar(n, k, rng)
        nums, T = a_suma(cl, n)
        u = tam_unario(nums) + T
        sat.append((n, k, n + k, T.bit_length(), u))
        print(f"    {n:>3} {k:>10} {n + k:>8} {T.bit_length():>11} {u:>20} {u / 10 ** (n + k):>14.2f}")
    datos["sat"] = sat

    print("\n    3-PARTICIÓN (unario) -> makespan (unario): tamaño de entrada y de salida")
    print("      q   símbolos de entrada   símbolos de salida   salida/entrada")
    part = []
    for q in range(2, 11):
        B = 40
        a = instancia_3particion(q, B, rng)
        entrada = tam_unario(a) + B
        salida = tam_unario(a) + q + B           # tareas t_i = a_i, m = q, meta B
        assert salida <= 2 * entrada
        part.append((q, entrada, salida))
        print(f"    {q:>3} {entrada:>20} {salida:>20} {salida / entrada:>14.3f}")
    datos["part"] = part

    # ---- (c) FPTAS en unario
    print("\n(c) mochila con valores en unario (vmax <= n): tabla exacta contra FPTAS, n = 30")
    print("     1/eps   celdas exactas   celdas FPTAS   t exacta (s)   t FPTAS (s)   FPTAS / opt")
    n = 30
    p = [rng.randint(1, 30) for _ in range(n)]
    v = [rng.randint(1, n) for _ in range(n)]
    W = sum(p) // 2
    t0 = time.perf_counter()
    opt, celdas_ex = mochila_valores(p, v, W)
    t_ex = time.perf_counter() - t0
    mochila = []
    for k in (2, 4, 10, 20):
        t0 = time.perf_counter()
        val, celdas_f = fptas_mochila(p, v, W, Fraction(1, k))
        t_f = time.perf_counter() - t0
        assert val * k >= opt * (k - 1) and val <= opt
        mochila.append((k, celdas_ex, celdas_f, t_ex, t_f, val / opt))
        print(f"    {k:>6} {celdas_ex:>16} {celdas_f:>14} {t_ex:>14.4f} {t_f:>13.4f} {val / opt:>12.3f}")
    umbral = sum(1 for k, ce, cf, *_ in mochila if cf > ce)
    print(f"    el FPTAS usa más celdas que la tabla exacta en {umbral} de {len(mochila)} valores de eps")
    # barrido de vmax con 1/eps = 10 fijo
    print("\n    con 1/eps = 10 fijo y n = 30, ¿desde qué vmax gana el FPTAS?  (celdas)")
    print("     vmax   exactas   FPTAS")
    barrido = []
    for vmax in (10, 30, 100, 300, 1000, 3000):
        v2 = [rng.randint(1, vmax) for _ in range(n)]
        v2[0] = vmax
        _, ce = mochila_valores(p, v2, W)
        _, cf = fptas_mochila(p, v2, W, Fraction(1, 10))
        barrido.append((vmax, ce, cf))
        print(f"    {vmax:>5} {ce:>9} {cf:>7}")
    datos["barrido"] = barrido
    datos["mochila"] = mochila

    json.dump(datos, open(os.path.join(CARPETA, "ej07_datos.json"), "w"))
