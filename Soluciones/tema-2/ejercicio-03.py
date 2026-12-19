"""
ejercicio-03: de Monte Carlo a Las Vegas con un verificador
===========================================================

Implementa lo que pide el ejercicio 3 (capitulos 8, 13 y 15):

  (a) `las_vegas`: dado un Monte Carlo M y un verificador determinista, repite M con
      monedas nuevas hasta que el verificador acepta. Tiempo esperado <= (T + T')/p.
  (b) Freivalds como M: el verificador tiene que calcular el producto, O(n^3).
  (c) Karger como M y "n - 1 flujos maximos" como verificador.
  (d) El ejercicio 7 del capitulo 8 (Las Vegas -> Monte Carlo cortando a 2T) y de
      vuelta con (a).

Tambien esta el error plantado de (a): reutilizar la misma semilla en cada corrida.

Se corre con:  python3 ejercicio-03.py
"""

import itertools
import math
import random
from collections import Counter, deque


# ----------------------------------------------------------------------------
# (a) El algoritmo Las Vegas
# ----------------------------------------------------------------------------

def las_vegas(monte_carlo, verificar, entrada, rng, max_iter=None):
    """Repite `monte_carlo` hasta que `verificar` acepte el objeto.

    monte_carlo(entrada, rng) -> objeto    (tiempo <= T, correcto con prob. >= p)
    verificar(entrada, objeto) -> bool     (determinista, tiempo T')

    Devuelve (objeto, iteraciones). Si el verificador es correcto, el objeto
    devuelto siempre es correcto; lo unico aleatorio es cuantas vueltas da.
    `max_iter` es solo una guarda para las demos que NO terminan (error plantado).
    """
    iteraciones = 0
    while max_iter is None or iteraciones < max_iter:
        iteraciones += 1
        objeto = monte_carlo(entrada, rng)      # monedas nuevas: rng sigue avanzando
        if verificar(entrada, objeto):
            return objeto, iteraciones
    raise RuntimeError(f"sin respuesta correcta tras {max_iter} corridas")


# ----------------------------------------------------------------------------
# (c) Karger como Monte Carlo
# ----------------------------------------------------------------------------

def karger(n, aristas, rng):
    """Una corrida de la contraccion: baraja las aristas y las recorre con
    union-find (union por rango y compresion), saltando los lazos.
    Devuelve las aristas entre los dos grupos finales: un corte."""
    padre, rango = list(range(n)), [0] * n

    def raiz(x):
        r = x
        while padre[r] != r:
            r = padre[r]
        while padre[x] != r:                    # compresion de caminos
            padre[x], x = r, padre[x]
        return r

    orden = aristas[:]
    rng.shuffle(orden)
    vertices = n
    for u, v in orden:
        if vertices == 2:
            break
        a, b = raiz(u), raiz(v)
        if a == b:
            continue                            # un lazo: ya no existe
        if rango[a] < rango[b]:
            a, b = b, a
        padre[b] = a                            # contraer {u, v}
        rango[a] += rango[a] == rango[b]
        vertices -= 1
    return [(u, v) for u, v in aristas if raiz(u) != raiz(v)]


# ----------------------------------------------------------------------------
# (c) El verificador: n - 1 flujos maximos
# ----------------------------------------------------------------------------

def flujo_maximo(n, aristas, s, t):
    """Flujo maximo s-t en el grafo no dirigido (cada arista = dos arcos de
    capacidad 1, uno por sentido). Ford-Fulkerson con busqueda en anchura.
    El arco 2i es u->v, el 2i+1 es v->u, y la gemela de e es e ^ 1."""
    dest, cap = [], []
    adj = [[] for _ in range(n)]
    for i, (u, v) in enumerate(aristas):
        dest += [v, u]
        cap += [1, 1]
        adj[u].append(2 * i)
        adj[v].append(2 * i + 1)

    valor = 0
    while True:
        previo = [-1] * n                       # arco por el que se llego
        previo[s] = -2
        cola = deque([s])
        while cola and previo[t] == -1:
            x = cola.popleft()
            for e in adj[x]:
                if cap[e] > 0 and previo[dest[e]] == -1:
                    previo[dest[e]] = e
                    cola.append(dest[e])
        if previo[t] == -1:                     # no hay camino aumentante
            return valor
        cuello, x = float("inf"), t             # sobrante minimo del camino
        while x != s:
            e = previo[x]
            cuello = min(cuello, cap[e])
            x = dest[e ^ 1]
        x = t
        while x != s:
            e = previo[x]
            cap[e] -= cuello
            cap[e ^ 1] += cuello
            x = dest[e ^ 1]
        valor += cuello


def corte_minimo_con_flujos(n, aristas):
    """lambda(G) con n - 1 flujos desde un vertice s de grado minimo."""
    grado = [0] * n
    for u, v in aristas:
        grado[u] += 1
        grado[v] += 1
    s = min(range(n), key=grado.__getitem__)
    return min(flujo_maximo(n, aristas, s, t) for t in range(n) if t != s)


def es_corte(n, aristas, corte):
    """Quitar `corte` deja el grafo desconectado (y `corte` no esta vacio)."""
    if not corte:
        return False
    quitar = {tuple(sorted(e)) for e in corte}
    adj = [[] for _ in range(n)]
    for u, v in aristas:
        if tuple(sorted((u, v))) not in quitar:
            adj[u].append(v)
            adj[v].append(u)
    visto, pila = {0}, [0]
    while pila:
        x = pila.pop()
        for y in adj[x]:
            if y not in visto:
                visto.add(y)
                pila.append(y)
    return len(visto) < n


def verificar_corte(entrada, corte):
    """Correcto = es un corte de G y su valor es lambda(G)."""
    n, aristas = entrada
    return es_corte(n, aristas, corte) and len(corte) == corte_minimo_con_flujos(n, aristas)


def corte_bruto(n, aristas):
    """Oraculo: los 2^(n-1) - 1 cortes (el vertice n-1 siempre del mismo lado)."""
    return min(sum(((S >> u) & 1) != ((S >> v) & 1) for u, v in aristas)
               for S in range(1, 2 ** (n - 1)))


# ----------------------------------------------------------------------------
# Grafos de prueba (los mismos del capitulo 15)
# ----------------------------------------------------------------------------

def dos_k4():
    return 8, ([(u, v) for u in range(4) for v in range(u + 1, 4)]
               + [(u, v) for u in range(4, 8) for v in range(u + 1, 8)] + [(0, 4), (3, 7)])


def ciclo_doble(n):                             # aristas dobles, salvo la 0 y la n/2
    ciclo = [(i, (i + 1) % n) for i in range(n)]
    return n, [e for i, e in enumerate(ciclo) for _ in range(1 if i in (0, n // 2) else 2)]


def dos_cliques(n):                             # dos cliques unidas por un puente
    h = n // 2
    return n, ([(u, v) for u in range(h) for v in range(u + 1, h)]
               + [(u, v) for u in range(h, n) for v in range(u + 1, n)] + [(0, h)])


# ----------------------------------------------------------------------------
# (b) Freivalds como Monte Carlo
# ----------------------------------------------------------------------------

def freivalds(entrada, rng, costo):
    """Una ronda: dice True ("AB = C") si A(Br) == Cr con r en {0,1}^n al azar.
    `costo[0]` cuenta multiplicaciones escalares (3 n^2 por ronda)."""
    A, B, C = entrada
    n = len(A)
    r = [rng.randrange(2) for _ in range(n)]
    mat_vec = lambda M, x: [sum(M[i][j] * x[j] for j in range(n)) for i in range(n)]
    costo[0] += 3 * n * n
    return mat_vec(A, mat_vec(B, r)) == mat_vec(C, r)


def verificar_producto(entrada, respuesta, costo):
    """El verificador determinista de la respuesta de Freivalds: hay que decidir
    si AB = C de verdad, es decir, multiplicar: n^3 multiplicaciones."""
    A, B, C = entrada
    n = len(A)
    costo[0] += n ** 3
    AB = [[sum(A[i][k] * B[k][j] for k in range(n)) for j in range(n)] for i in range(n)]
    return respuesta == (AB == C)


# ----------------------------------------------------------------------------
# (d) Ejercicio 7 del capitulo 8: Las Vegas -> Monte Carlo (Markov)
# ----------------------------------------------------------------------------

def buscar_uno_las_vegas(A, rng, limite, costo):
    """Las Vegas: sortea posiciones hasta ver un 1. Con k unos en n posiciones el
    tiempo esperado es T = n/k. Con `limite`, el algoritmo del ejercicio 7:
    corta a 2T pasos y dice None ("no se") si no termino."""
    for _ in range(limite):
        costo[0] += 1
        i = rng.randrange(len(A))
        if A[i] == 1:
            return i
    return None


# ----------------------------------------------------------------------------
# Pruebas
# ----------------------------------------------------------------------------

def prueba_verificador():
    rng = random.Random(1)
    for _ in range(300):
        n = rng.randrange(5, 9)
        E = [(v, rng.randrange(v)) for v in range(1, n)]            # un arbol: conexo
        E += [tuple(rng.sample(range(n), 2)) for _ in range(rng.randrange(10))]
        assert corte_minimo_con_flujos(n, E) == corte_bruto(n, E)
    print("verificador: 300 multigrafos, n - 1 flujos == fuerza bruta")


def prueba_karger_las_vegas():
    print("\n(c) Karger + verificador, 300 corridas del Las Vegas por grafo")
    print(f"{'grafo':>14} {'n':>3} {'m':>3} {'lambda':>6} {'cota 1/p':>9} "
          f"{'iter medias':>12} {'max':>4}")
    for nombre, (n, E) in [("dos K4", dos_k4()), ("ciclo doble", ciclo_doble(10)),
                           ("dos cliques", dos_cliques(12))]:
        lam = corte_bruto(n, E)
        rng = random.Random(2)
        iters = []
        for _ in range(300):
            corte, it = las_vegas(lambda g, r: karger(g[0], g[1], r),
                                  verificar_corte, (n, E), rng)
            assert len(corte) == lam            # siempre correcto
            iters.append(it)
        print(f"{nombre:>14} {n:>3} {len(E):>3} {lam:>6} {n * (n - 1) // 2:>9} "
              f"{sum(iters) / len(iters):>12.1f} {max(iters):>4}")


def prueba_freivalds():
    print("\n(b) Freivalds + verificador: multiplicaciones escalares")
    print(f"{'n':>4} {'una ronda':>10} {'verificador':>12} {'Las Vegas':>10} {'calcular AB':>12}")
    rng = random.Random(3)
    for n in (10, 20, 40):
        A = [[rng.randrange(-5, 6) for _ in range(n)] for _ in range(n)]
        B = [[rng.randrange(-5, 6) for _ in range(n)] for _ in range(n)]
        C = [[sum(A[i][k] * B[k][j] for k in range(n)) for j in range(n)] for i in range(n)]
        costo = [0]
        las_vegas(lambda x, r: freivalds(x, r, costo),
                  lambda x, o: verificar_producto(x, o, costo), (A, B, C), rng)
        print(f"{n:>4} {3 * n * n:>10} {n ** 3:>12} {costo[0]:>10} {n ** 3:>12}")


def prueba_ejercicio_7():
    print("\n(d) Las Vegas -> Monte Carlo (corte a 2T) -> Las Vegas con (a)")
    n, k = 100, 10
    A = [1] * k + [0] * (n - k)
    T = n / k                                   # tiempo esperado del Las Vegas
    rng = random.Random(4)
    R = 20000

    costo = [0]
    for _ in range(R):                          # el Las Vegas original, sin corte
        buscar_uno_las_vegas(A, rng, 10 ** 9, costo)
    original = costo[0] / R

    costo = [0]
    fallos = 0
    for _ in range(R):                          # el Monte Carlo cortado a 2T
        fallos += buscar_uno_las_vegas(A, rng, int(2 * T), costo) is None
    pasos_mc = costo[0] / R

    costo = [0]
    for _ in range(R):                          # (a) sobre el Monte Carlo
        las_vegas(lambda x, r: buscar_uno_las_vegas(x, r, int(2 * T), costo),
                  lambda x, o: (costo.__setitem__(0, costo[0] + 1), o is not None)[1],
                  A, rng)
    ida_y_vuelta = costo[0] / R

    print(f"T = n/k = {T:.0f}")
    print(f"Las Vegas original:           {original:6.2f} pasos esperados  (T = {T:.0f})")
    print(f"Monte Carlo cortado a 2T:     {pasos_mc:6.2f} pasos, falla {fallos / R:.3f} (Markov <= 0.5)")
    print(f"(a) sobre el Monte Carlo:     {ida_y_vuelta:6.2f} pasos esperados  (cota 4T + 2 = {4 * T + 2:.0f})")


def error_plantado():
    print("\nError plantado: la misma semilla en todas las corridas")
    n, E = dos_k4()
    semilla = next(s for s in range(200)
                   if len(karger(n, E, random.Random(s))) != 2)    # una que falla
    mala = lambda g, r: karger(g[0], g[1], random.Random(semilla))  # ignora r
    try:
        las_vegas(mala, verificar_corte, (n, E), random.Random(5), max_iter=200)
    except RuntimeError as e:
        print(f"semilla {semilla}: {e}")
    corte, it = las_vegas(lambda g, r: karger(g[0], g[1], r), verificar_corte,
                          (n, E), random.Random(5))
    print(f"con monedas nuevas: correcto (valor {len(corte)}) en {it} corridas")


if __name__ == "__main__":
    prueba_verificador()
    prueba_karger_las_vegas()
    prueba_freivalds()
    prueba_ejercicio_7()
    error_plantado()
