"""Ejercicio 9: 3-SAT -> conjunto independiente (cap. 18, §2) compuesto con
`independiente_max` (cap. 20, §10), para decidir fórmulas al azar.

Cuenta las llamadas a `rec` y las compara con 2^n (fuerza bruta sobre la fórmula) y
con la cota 2 * alfa^(3m) del teorema 7 (alfa es la raíz de x^4 = x^3 + 1).
Escribe figuras/ej09_datos.json.

Uso:  python3 ej09_composicion.py
"""
import itertools
import json
import os
import random

from figuras_svg import CARPETA


def a_independiente(phi):
    """3-SAT -> conjunto independiente (capítulo 18, §2). Cláusulas de tres enteros."""
    V = [(j, i) for j in range(len(phi)) for i in range(3)]
    E = [(u, v) for u, v in itertools.combinations(V, 2)
         if u[0] == v[0] or phi[u[0]][u[1]] == -phi[v[0]][v[1]]]
    return V, E, len(phi)


def independiente_max(n, aristas):
    """Capítulo 20, §10: devuelve (tamaño máximo, llamadas a rec)."""
    vec = [0] * n
    for a, b in aristas:
        vec[a] |= 1 << b
        vec[b] |= 1 << a
    llamadas = 0

    def caminos_y_ciclos(S, g):            # lema 5, componente por componente
        total, vistos = 0, 0
        for x in range(n):
            if S >> x & 1 and not vistos >> x & 1:
                comp, pila = 0, [x]
                vistos |= 1 << x
                while pila:
                    y = pila.pop()
                    comp |= 1 << y
                    r = vec[y] & S & ~vistos
                    while r:
                        z = (r & -r).bit_length() - 1
                        r &= r - 1
                        vistos |= 1 << z
                        pila.append(z)
                c = bin(comp).count("1")
                e = sum(g[y] for y in range(n) if comp >> y & 1) // 2
                total += c // 2 if e == c else (c + 1) // 2
        return total

    def rec(S):
        nonlocal llamadas
        llamadas += 1
        if not S:
            return 0
        g = {x: bin(vec[x] & S).count("1") for x in range(n) if S >> x & 1}
        v = max(g, key=lambda x: g[x])
        if g[v] <= 2:
            return caminos_y_ciclos(S, g)
        sin_v = rec(S & ~(1 << v))
        con_v = 1 + rec(S & ~(1 << v) & ~vec[v])       # lema 6
        return max(sin_v, con_v)

    return rec((1 << n) - 1), llamadas


def decide(phi):
    """Decide 3-SAT: arma el grafo y pregunta si hay un independiente de tamaño m."""
    V, E, k = a_independiente(phi)
    idx = {v: i for i, v in enumerate(V)}
    tam, llamadas = independiente_max(len(V), [(idx[u], idx[v]) for u, v in E])
    return tam >= k, llamadas, len(V), len(E)


def satisfacible(phi, n):
    return any(all(any((l > 0) == bool(bits[abs(l) - 1]) for l in cl) for cl in phi)
               for bits in itertools.product((0, 1), repeat=n))


def formula_al_azar(n, m, rng):
    phi = []
    for _ in range(m):
        vs = rng.sample(range(1, n + 1), 3)
        phi.append([v if rng.random() < 0.5 else -v for v in vs])
    return phi


def alfa():
    lo, hi = 1.0, 2.0
    for _ in range(100):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if mid ** 4 - mid ** 3 - 1 < 0 else (lo, mid)
    return lo


def C(n, memo={}):
    """La recurrencia del teorema 7: C(n) = 1 + C(n-1) + C(n-4), C(n) = 1 para n <= 3."""
    if n <= 3:
        return 1
    if n not in memo:
        memo[n] = 1 + C(n - 1) + C(n - 4)
    return memo[n]


if __name__ == "__main__":
    rng = random.Random(9)
    a = alfa()
    print(f"alfa = {a:.6f}   alfa^3 = {a ** 3:.4f}   (alfa^3)^2 = {a ** 6:.3f}   (alfa^3)^4 = {a ** 12:.2f}\n")
    print("   n    m   N=3m  aristas   sat   llamadas: promedio   máximo     C(N)   2*a^N   |   2^n   2^N")
    datos = []
    for n in range(3, 7):
        for mult in (2, 4):
            m = mult * n
            prom = mx = nsat = aris = 0
            reps = 40
            for _ in range(reps):
                phi = formula_al_azar(n, m, rng)
                res, ll, N, E = decide(phi)
                assert res == satisfacible(phi, n)        # la composición decide 3-SAT
                assert ll <= C(N) < 2 * a ** N             # el teorema 7 sobre el grafo de N = 3m vértices
                prom += ll
                mx = max(mx, ll)
                nsat += res
                aris += E
            prom /= reps
            datos.append(dict(n=n, m=m, N=3 * m, prom=prom, maximo=mx, cota=2 * a ** (3 * m),
                              cn=C(3 * m), fb=2 ** n, fbN=2 ** (3 * m), sat=nsat / reps))
            print(f"  {n:>2} {m:>4} {3 * m:>5} {aris / reps:>8.0f} {nsat / reps:>5.2f} "
                  f"{prom:>20.0f} {mx:>8} {C(3 * m):>8} {2 * a ** (3 * m):>7.0f}   | {2 ** n:>5} {2 ** (3 * m):>9}")
    print("\n  base por variable de la cota 2 a^(3m) cuando m = c n:  a^(3c)")
    for c in (2, 4):
        print(f"    m = {c}n: {a ** (3 * c):.2f}   (contra 2 de la fuerza bruta)")
    print("\n  crecimiento medido del promedio de llamadas de n a n+1 (m = c n):")
    for c in (2, 4):
        fila = [d for d in datos if d["m"] == c * d["n"]]
        print(f"    m = {c}n: " + ", ".join(f"{fila[i + 1]['prom'] / fila[i]['prom']:.1f}" for i in range(len(fila) - 1)))
    json.dump(datos, open(os.path.join(CARPETA, "ej09_datos.json"), "w"))
