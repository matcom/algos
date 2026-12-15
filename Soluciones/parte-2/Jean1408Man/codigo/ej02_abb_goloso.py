"""Ejercicio 2: dos golosos para el árbol binario de búsqueda óptimo.

* abb_optimo(f): la programación dinámica c(i, j) = w(i, j) + min_k (c(i, k-1) + c(k, j)).
* goloso(f, regla): elige la raíz con la regla y sigue por recursión en cada lado. Su costo
  se calcula con la misma recurrencia, pero con la raíz fija:
  g(i, j) = w(i, j) + g(i, k-1) + g(k, j).
* Regla (i): la clave más buscada. Regla (ii): la que deja más liviano el más pesado de
  sus dos subárboles.
* Busca por fuerza bruta los contraejemplos más chicos y analiza la rotación que haría
  falta en el argumento de intercambio.

Uso:  python3 ej02_abb_goloso.py
"""
import itertools
import random


def prefijos(f):
    pre = [0]
    for x in f:
        pre.append(pre[-1] + x)
    return pre


def abb_optimo(f):
    """c[i][j]: costo mínimo con las claves i+1..j; K[i][j]: la mayor raíz óptima."""
    n, pre = len(f), prefijos(f)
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


class Empate(Exception):
    pass


def raiz_i(f, pre, i, j):
    return max(range(i + 1, j + 1), key=lambda k: f[k - 1])


def raiz_ii(f, pre, i, j):
    """La raíz que minimiza max(w(i, k-1), w(k, j)). Lanza Empate si no es única."""
    pesos = {k: max(pre[k - 1] - pre[i], pre[j] - pre[k]) for k in range(i + 1, j + 1)}
    m = min(pesos.values())
    ganadoras = [k for k, v in pesos.items() if v == m]
    if len(ganadoras) > 1:
        raise Empate
    return ganadoras[0]


REGLAS = {"i": raiz_i, "ii": raiz_ii}


def goloso(f, regla):
    """Devuelve (árbol, costo). El árbol es (raíz, izq, der) o None; el costo sale de
    g(i, j) = w(i, j) + g(i, k-1) + g(k, j)."""
    pre, elegir = prefijos(f), REGLAS[regla]

    def g(i, j):
        if i == j:
            return None, 0
        k = elegir(f, pre, i, j)
        ai, ci = g(i, k - 1)
        ad, cd = g(k, j)
        return (k, ai, ad), pre[j] - pre[i] + ci + cd

    return g(0, len(f))


def arboles(i, j):
    if i == j:
        yield None
        return
    for k in range(i + 1, j + 1):
        for izq in arboles(i, k - 1):
            for der in arboles(k, j):
                yield (k, izq, der)


def costo(arbol, f, nivel=1):
    """La definición: suma de f_k (p_k + 1)."""
    if arbol is None:
        return 0
    k, izq, der = arbol
    return f[k - 1] * nivel + costo(izq, f, nivel + 1) + costo(der, f, nivel + 1)


def claves(arbol):
    if arbol is None:
        return []
    k, izq, der = arbol
    return claves(izq) + [k] + claves(der)


def dibujo(arbol):
    if arbol is None:
        return "·"
    k, izq, der = arbol
    if izq is None and der is None:
        return str(k)
    return f"{k}({dibujo(izq)}, {dibujo(der)})"


def menor_contraejemplo(regla, n_max=5, m_max=12):
    """Frecuencias distintas (y sin empates en la regla ii) donde el goloso no es óptimo:
    primero el menor n, después el menor máximo, después la menor suma."""
    for n in range(1, n_max + 1):
        for M in range(n, m_max + 1):
            mejores = []
            for f in itertools.permutations(range(1, M + 1), n):
                if max(f) != M:
                    continue
                try:
                    _, cg = goloso(list(f), regla)
                except Empate:
                    continue
                c, _ = abb_optimo(f)
                if cg > c[0][n]:
                    mejores.append((sum(f), f))
            if mejores:
                return list(min(mejores)[1])
    return None


def rotar_hacia_arriba(arbol, m):
    """Sube la clave m un nivel con una rotación (m tiene que tener padre)."""
    k, izq, der = arbol
    if izq is not None and izq[0] == m:          # rotación a la derecha
        _, b, c = izq
        return (m, b, (k, c, der))
    if der is not None and der[0] == m:          # rotación a la izquierda
        _, b, c = der
        return (m, (k, izq, b), c)
    if m < k:
        return (k, rotar_hacia_arriba(izq, m), der)
    return (k, izq, rotar_hacia_arriba(der, m))


def probar(rng):
    for n in range(1, 8):
        for _ in range(60):
            f = rng.sample(range(1, 40), n)
            c, K = abb_optimo(f)
            assert c[0][n] == min(costo(a, f) for a in arboles(0, n))
            for regla in REGLAS:
                try:
                    a, cg = goloso(f, regla)
                except Empate:
                    continue
                assert claves(a) == list(range(1, n + 1))       # es un ABB de 1..n
                assert cg == costo(a, f) >= c[0][n]
    # Con dos claves los dos golosos ponen arriba la más buscada, que es lo óptimo.
    for a, b in itertools.permutations(range(1, 20), 2):
        for regla in REGLAS:
            assert goloso([a, b], regla)[1] == abb_optimo([a, b])[0][0][2]


def tasa_de_fallo(rng, n, veces=3000):
    fallos = {"i": 0, "ii": 0}
    peor = {"i": 1.0, "ii": 1.0}
    validas = {"i": 0, "ii": 0}
    for _ in range(veces):
        f = rng.sample(range(1, 1000), n)
        opt = abb_optimo(f)[0][0][n]
        for regla in REGLAS:
            try:
                _, cg = goloso(f, regla)
            except Empate:
                continue
            validas[regla] += 1
            fallos[regla] += cg > opt
            peor[regla] = max(peor[regla], cg / opt)
    return {r: (fallos[r] / validas[r], peor[r]) for r in REGLAS}


def familia_casi_iguales(n):
    """f_k = n^2 + k: todas casi iguales, la mayor siempre a la derecha."""
    return [n * n + k for k in range(1, n + 1)]


if __name__ == "__main__":
    rng = random.Random(2)
    probar(rng)
    print("pruebas: todas pasan (DP = enumeración; golosos dan ABB válidos con costo = definición)\n")

    for regla in REGLAS:
        f = menor_contraejemplo(regla)
        n = len(f)
        c, K = abb_optimo(f)
        a, cg = goloso(f, regla)
        print(f"regla ({regla}): contraejemplo más chico f = {f}")
        print(f"  goloso: {dibujo(a)}  costo {cg}")
        pre = prefijos(f)

        def optimo(i, j):
            if i == j:
                return None
            k = K[i][j]
            return (k, optimo(i, k - 1), optimo(k, j))

        print(f"  óptimo: {dibujo(optimo(0, n))}  costo c(0, {n}) = {c[0][n]}")
        print("  tabla c(i, j):")
        for i in range(n + 1):
            print("   ", "  ".join(f"{c[i][j]:>3}" if j >= i else "  ." for j in range(n + 1)))
        if regla == "ii":
            print("  pesos max(w izq, w der) en la raíz:",
                  {k: max(pre[k - 1], pre[n] - pre[k]) for k in range(1, n + 1)})
        print()

    f = [2, 3, 4]
    c, K = abb_optimo(f)
    opt = (2, (1, None, None), (3, None, None))
    rot = rotar_hacia_arriba(opt, 3)
    print("intercambio en f = [2, 3, 4]: subir la más buscada (3) a la raíz del óptimo")
    print(f"  óptimo {dibujo(opt)} costo {costo(opt, f)}; tras la rotación {dibujo(rot)} costo {costo(rot, f)}")
    print("  cambio = f_padre + w(otro subárbol del padre) - f_m - w(subárbol exterior de m)"
          f" = 3 + 2 - 4 - 0 = {costo(rot, f) - costo(opt, f)}\n")

    print("fracción de instancias al azar (frecuencias distintas 1..999) donde falla, y peor cociente:")
    print(f"{'n':>3} {'falla (i)':>10} {'peor (i)':>9} {'falla (ii)':>11} {'peor (ii)':>10}")
    for n in (3, 4, 6, 8, 12):
        t = tasa_de_fallo(rng, n, 2000)
        print(f"{n:>3} {t['i'][0]:>10.1%} {t['i'][1]:>9.3f} {t['ii'][0]:>11.1%} {t['ii'][1]:>10.3f}")
    print()

    print("familia f_k = n² + k (casi iguales): la regla (i) arma un camino")
    print(f"{'n':>5} {'goloso (i)':>12} {'óptimo':>12} {'cociente':>9} {'goloso (ii)':>12}")
    for n in (8, 16, 32, 64, 128):
        f = familia_casi_iguales(n)
        opt = abb_optimo(f)[0][0][n]
        ci = goloso(f, "i")[1]
        try:
            cii = f"{goloso(f, 'ii')[1] / opt:.3f}"
        except Empate:
            cii = "empate"
        print(f"{n:>5} {ci:>12} {opt:>12} {ci / opt:>9.2f} {cii:>12}")
