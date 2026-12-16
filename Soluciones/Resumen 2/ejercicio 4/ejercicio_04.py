"""Ejercicio 4 del resumen de la Parte II: intervalos, independencia, golosos y programación dinámica.

Un intervalo es una terna (s, f, w): el intervalo semiabierto [s, f) con s < f y peso w.
Una instancia es una lista de ternas; sus n elementos son los índices 0..n-1 (dos intervalos
iguales son dos elementos distintos).  Dos elementos DISTINTOS se solapan si sus intervalos
tienen algún punto en común, es decir (con s < f), si
        s_i < f_j   y   s_j < f_i .
Por eso [0, 2) y [2, 4) NO se solapan: el extremo derecho no pertenece al intervalo.

Un conjunto de elementos es independiente si no tiene dos que se solapen.
Se corre con `python ejercicio_04.py` y escribe el informe de todas las cuentas.
"""
from __future__ import annotations

import itertools
import random
from math import ceil, log2

# --------------------------------------------------------------------------- #
# El sistema de independencia (capítulo 10, §3) y su oráculo de fuerza bruta
# --------------------------------------------------------------------------- #
def solapan(a, b):
    """¿Se solapan los intervalos semiabiertos a = (s, f, ...) y b = (s', f', ...)?"""
    return a[0] < b[1] and b[0] < a[1]


def mascaras_de_solape(ints):
    """vecinos[i] = máscara de los elementos que se solapan con i (sin contar a i)."""
    n = len(ints)
    return [sum(1 << j for j in range(n) if j != i and solapan(ints[i], ints[j])) for i in range(n)]


def es_independiente(ints, S):
    """El oráculo del capítulo 10, exacto: ningún par de S se solapa."""
    S = list(S)
    return all(not solapan(ints[i], ints[j]) for i, j in itertools.combinations(S, 2))


def familia(ints):
    """Todos los conjuntos independientes, como frozensets (igual que `familia` del capítulo 10)."""
    n = len(ints)
    vecinos = mascaras_de_solape(ints)
    I = set()
    for m in range(1 << n):
        if all(not (vecinos[i] & m) for i in range(n) if m >> i & 1):
            I.add(frozenset(i for i in range(n) if m >> i & 1))
    return I


def es_sistema_de_independencia(I):
    """(I1) y (I2), tal cual el capítulo 10."""
    return frozenset() in I and all(A - {x} in I for A in I for x in A)


def es_matroide(I):
    """El comprobador del capítulo 10, §4: (I1), (I2) y (I3) sobre todos los pares."""
    if not es_sistema_de_independencia(I):
        return False
    return all(any(A | {e} in I for e in B - A) for A in I for B in I if len(A) < len(B))


def contraejemplo_i3(I):
    """Un par (A, B) con |A| < |B| donde ningún e de B \\ A se puede agregar a A, o None."""
    for A in sorted(I, key=lambda S: (len(S), sorted(S))):
        for B in sorted(I, key=lambda S: (len(S), sorted(S))):
            if len(A) < len(B) and not any(A | {e} in I for e in B - A):
                return A, B
    return None


def puente(ints):
    """Una terna (x, y, z) con x solapado con y y con z, pero y y z disjuntos, o None."""
    n = len(ints)
    for x in range(n):
        for y, z in itertools.combinations(range(n), 2):
            if x in (y, z):
                continue
            if solapan(ints[x], ints[y]) and solapan(ints[x], ints[z]) and not solapan(ints[y], ints[z]):
                return x, y, z
    return None


# --------------------------------------------------------------------------- #
# Los golosos
# --------------------------------------------------------------------------- #
def goloso_en_orden(ints, orden):
    """Recorre los elementos en `orden` y agrega cada uno si el conjunto sigue siendo independiente."""
    S = []
    for e in orden:
        if all(not solapan(ints[e], ints[x]) for x in S):
            S.append(e)
    return S


def orden_por_peso(ints, desempate=None):
    """De mayor a menor peso; los empates, por `desempate` (una lista de índices) o por índice."""
    pos = {e: k for k, e in enumerate(desempate if desempate is not None else range(len(ints)))}
    return sorted(range(len(ints)), key=lambda e: (-ints[e][2], pos[e]))


def goloso_por_peso(ints, desempate=None):
    return goloso_en_orden(ints, orden_por_peso(ints, desempate))


def orden_termina_primero(ints):
    return sorted(range(len(ints)), key=lambda e: (ints[e][1], ints[e][0], e))


def goloso_termina_primero(ints):
    return goloso_en_orden(ints, orden_termina_primero(ints))


def peso_total(ints, S):
    return sum(ints[e][2] for e in S)


def optimo_fuerza_bruta(ints):
    """(peso máximo, un conjunto que lo alcanza), probando los 2^n subconjuntos."""
    n = len(ints)
    vecinos = mascaras_de_solape(ints)
    mejor, arg = 0, 0
    for m in range(1 << n):
        if all(not (vecinos[i] & m) for i in range(n) if m >> i & 1):
            v = sum(ints[i][2] for i in range(n) if m >> i & 1)
            if v > mejor:
                mejor, arg = v, m
    return mejor, [i for i in range(n) if arg >> i & 1]


def pesos_teorema_2(n, A, B):
    """Los pesos de la demostración del Teorema 2 (capítulo 10, §6): a+2 en A, a+1 en B \\ A, 0 fuera."""
    a = len(A)
    return [a + 2 if e in A else a + 1 if e in B else 0 for e in range(n)]


def con_pesos(ints, pesos):
    return [(s, f, w) for (s, f, *_), w in zip(ints, pesos)]


# --------------------------------------------------------------------------- #
# La programación dinámica: estado = prefijo en orden de fin
# --------------------------------------------------------------------------- #
def ordenar_por_fin(ints):
    """Índices originales en orden (f, s, índice): la posición j de esta lista es el j del texto."""
    return sorted(range(len(ints)), key=lambda i: (ints[i][1], ints[i][0], i))


def bisect_derecha(a, x):
    """Cantidad de elementos de la lista ordenada `a` que son <= x."""
    lo, hi = 0, len(a)
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] <= x:
            lo = mid + 1
        else:
            hi = mid
    return lo


def tabla_dp(ints):
    """Devuelve (orden, p, opt): orden[j-1] es el elemento original en la posición j (1..n),
    p[j] = #{i : f_i <= s_j} y opt[j] = mejor peso con las primeras j posiciones."""
    n = len(ints)
    orden = ordenar_por_fin(ints)
    s = [ints[i][0] for i in orden]
    f = [ints[i][1] for i in orden]
    w = [ints[i][2] for i in orden]
    p = [0] * (n + 1)
    opt = [0] * (n + 1)
    for j in range(1, n + 1):
        p[j] = bisect_derecha(f, s[j - 1])
        opt[j] = max(opt[j - 1], w[j - 1] + opt[p[j]])
    return orden, p, opt


def reconstruir(orden, p, opt):
    """Baja desde j = n: si opt[j] = opt[j-1] se descarta j; si no, se toma j y se salta a p[j]."""
    j, elegidos = len(opt) - 1, []
    while j > 0:
        if opt[j] == opt[j - 1]:
            j -= 1
        else:
            elegidos.append(orden[j - 1])
            j = p[j]
    return sorted(elegidos)


def dp(ints):
    """(peso máximo, un conjunto independiente que lo alcanza)."""
    orden, p, opt = tabla_dp(ints)
    return opt[-1], reconstruir(orden, p, opt)


def dp_ultimo_elegido(ints):
    """Otro estado, correcto pero con más: mejor[k] = mejor peso de un independiente cuyo último
    intervalo (en orden de fin) es k.  Cuesta O(n^2).  Sirve de segundo oráculo para n grande."""
    orden = ordenar_por_fin(ints)
    n = len(orden)
    mejor = [0] * n
    for k in range(n):
        sk, _, wk = ints[orden[k]]
        previo = max([mejor[i] for i in range(k) if ints[orden[i]][1] <= sk], default=0)
        mejor[k] = wk + previo
    return max(mejor, default=0)


# --------------------------------------------------------------------------- #
# Variantes con error, para ver qué baterías las atrapan (como el capítulo 11, §5)
# --------------------------------------------------------------------------- #
def dp_con_error(ints, variante):
    """'borde': trata f_i == s_j como solape (usa < en vez de <=).
       'inicio': ordena por inicio y salta a la última posición anterior que termina antes.
       'sin_descartar': siempre toma el intervalo j (omite el max con opt[j-1])."""
    n = len(ints)
    if variante == "inicio":
        orden = sorted(range(n), key=lambda i: (ints[i][0], ints[i][1], i))
        s = [ints[i][0] for i in orden]
        f = [ints[i][1] for i in orden]
        w = [ints[i][2] for i in orden]
        opt = [0] * (n + 1)
        for j in range(1, n + 1):
            q = max([i + 1 for i in range(j - 1) if f[i] <= s[j - 1]], default=0)
            opt[j] = max(opt[j - 1], w[j - 1] + opt[q])
        return opt[-1]
    orden = ordenar_por_fin(ints)
    s = [ints[i][0] for i in orden]
    f = [ints[i][1] for i in orden]
    w = [ints[i][2] for i in orden]
    opt = [0] * (n + 1)
    for j in range(1, n + 1):
        if variante == "borde":
            p = sum(1 for x in f if x < s[j - 1])
            opt[j] = max(opt[j - 1], w[j - 1] + opt[p])
        elif variante == "sin_descartar":
            p = bisect_derecha(f, s[j - 1])
            opt[j] = w[j - 1] + opt[p]
        else:
            raise ValueError(variante)
    return max(opt)


# --------------------------------------------------------------------------- #
# Generadores de instancias
# --------------------------------------------------------------------------- #
def instancia_extremos_distintos(n, rng, maxw=9):
    """2n extremos todos distintos: nunca hay un f_i igual a un s_j."""
    puntos = rng.sample(range(10 * n + 10), 2 * n)
    ints = []
    for k in range(n):
        a, b = sorted((puntos[2 * k], puntos[2 * k + 1]))
        ints.append((a, b, rng.randint(1, maxw)))
    return ints


def instancia_rejilla(n, rng, T=8, maxw=9):
    """Extremos enteros en 0..T: abundan los empates y los intervalos que se tocan."""
    ints = []
    for _ in range(n):
        a = rng.randrange(T)
        b = rng.randrange(a + 1, T + 1)
        ints.append((a, b, rng.randint(1, maxw)))
    return ints


# --------------------------------------------------------------------------- #
# Cuenta de operaciones del algoritmo de la DP
# --------------------------------------------------------------------------- #
class _Contada:
    """Clave que cuenta las comparaciones que hace `sorted`."""
    comparaciones = 0
    __slots__ = ("k",)

    def __init__(self, k):
        self.k = k

    def __lt__(self, otra):
        _Contada.comparaciones += 1
        return self.k < otra.k


def dp_contado(ints):
    """Corre la DP contando: comparaciones del ordenamiento, pasos de las búsquedas binarias,
    pasos de la tabla.  Devuelve (peso, {cuentas})."""
    n = len(ints)
    _Contada.comparaciones = 0
    orden = sorted(range(n), key=lambda i: _Contada((ints[i][1], ints[i][0], i)))
    comparaciones = _Contada.comparaciones
    s = [ints[i][0] for i in orden]
    f = [ints[i][1] for i in orden]
    w = [ints[i][2] for i in orden]
    probes = 0
    opt = [0] * (n + 1)
    pasos = 0
    for j in range(1, n + 1):
        lo, hi = 0, n
        while lo < hi:
            mid = (lo + hi) // 2
            probes += 1
            if f[mid] <= s[j - 1]:
                lo = mid + 1
            else:
                hi = mid
        opt[j] = max(opt[j - 1], w[j - 1] + opt[lo])
        pasos += 1
    return opt[-1], {"comparaciones": comparaciones, "sondeos": probes, "pasos": pasos}


# --------------------------------------------------------------------------- #
# Mediciones reproducibles
# --------------------------------------------------------------------------- #
def tasas_de_fallo(semilla=7, por_n=4000, tamanos=range(3, 9)):
    """Para cada n, sobre `por_n` instancias de rejilla 0..2n con pesos 1..9, cuántas veces el goloso por peso,
    el que termina primero y ambos obtienen menos que el óptimo, y cuántas veces falla la DP (debe ser 0)."""
    rng = random.Random(semilla)
    filas = []
    for n in tamanos:
        fp = ff = fa = fd = 0
        for _ in range(por_n):
            ints = instancia_rejilla(n, rng, T=2 * n)
            opt = optimo_fuerza_bruta(ints)[0]
            gp = peso_total(ints, goloso_por_peso(ints))
            gf = peso_total(ints, goloso_termina_primero(ints))
            fp += gp < opt
            ff += gf < opt
            fa += gp < opt and gf < opt
            fd += dp(ints)[0] != opt
        filas.append((n, por_n, fp, ff, fa, fd))
    return filas


def baterias_de_error(semilla=11, por_bateria=300):
    """Cuántas de `por_bateria` instancias (n de 1 a 8) detecta cada variante con error, según el tipo de instancia."""
    rng = random.Random(semilla)
    salida = {}
    for nombre, gen in (("extremos distintos", lambda n: instancia_extremos_distintos(n, rng)),
                        ("rejilla 0..8", lambda n: instancia_rejilla(n, rng, T=8))):
        fallos = {"borde": 0, "inicio": 0, "sin_descartar": 0, "correcta": 0}
        for _ in range(por_bateria):
            ints = gen(rng.randint(1, 8))
            opt = optimo_fuerza_bruta(ints)[0]
            for v in ("borde", "inicio", "sin_descartar"):
                fallos[v] += dp_con_error(ints, v) != opt
            fallos["correcta"] += dp(ints)[0] != opt
        salida[nombre] = fallos
    return salida


# --------------------------------------------------------------------------- #
# Informe
# --------------------------------------------------------------------------- #
X, Y, Z = (2, 8), (0, 4), (5, 10)                   # x tiende un puente sobre el hueco entre y y z


def instancia_puente(w=(1, 1, 1)):
    """Elementos 0 = x, 1 = y, 2 = z."""
    return [(*X, w[0]), (*Y, w[1]), (*Z, w[2])]


def informe():
    print("== (a) La instancia mínima que no es matroide ==")
    ints = instancia_puente()
    I = familia(ints)
    print("x = [2,8), y = [0,4), z = [5,10)  (elementos 0, 1, 2)")
    print("independientes:", sorted(map(sorted, I), key=lambda S: (len(S), S)))
    print("sistema de independencia:", es_sistema_de_independencia(I), " matroide:", es_matroide(I))
    print("par que rompe (I3):", [sorted(S) for S in contraejemplo_i3(I)], " terna puente:", puente(ints))

    print("\n== (b) Cardinalidad (w = 1) en esa instancia: los 6 órdenes de desempate ==")
    for orden in itertools.permutations(range(3)):
        S = goloso_en_orden(ints, orden)
        print(f"orden {orden} -> {sorted(S)} (tamaño {len(S)})")
    print("termina primero:", goloso_termina_primero(ints), " óptimo:", optimo_fuerza_bruta(ints))

    print("\n== (c) Las dos instancias ==")
    A_, B_ = contraejemplo_i3(I)
    w = pesos_teorema_2(3, A_, B_)
    inst_a = con_pesos(ints, w)
    print("pesos del Teorema 2:", w, " por peso:", peso_total(inst_a, goloso_por_peso(inst_a)),
          " termina primero:", peso_total(inst_a, goloso_termina_primero(inst_a)),
          " óptimo:", optimo_fuerza_bruta(inst_a)[0], " dp:", dp(inst_a)[0])
    inst_b = [(0, 4, 1), (2, 6, 5)]
    print("instancia B", inst_b, " por peso:", peso_total(inst_b, goloso_por_peso(inst_b)),
          " termina primero:", peso_total(inst_b, goloso_termina_primero(inst_b)),
          " óptimo:", optimo_fuerza_bruta(inst_b)[0], " dp:", dp(inst_b)[0])

    print("\n== (d) Traza de la DP en una instancia con empates y bordes ==")
    ej = EJEMPLO_DP
    orden, p, opt = tabla_dp(ej)
    print(" j   s   f   w   p(j)  opt(j)")
    for j in range(1, len(ej) + 1):
        s_, f_, w_ = ej[orden[j - 1]]
        print(f"{j:>2} {s_:>3} {f_:>3} {w_:>3} {p[j]:>5} {opt[j]:>7}")
    print("opt =", opt[-1], " elegidos (posiciones originales):", reconstruir(orden, p, opt))
    print("por peso:", peso_total(ej, goloso_por_peso(ej)), " termina primero:", peso_total(ej, goloso_termina_primero(ej)),
          " óptimo:", optimo_fuerza_bruta(ej)[0])

    print("\n== (c) Tasas de fallo sobre instancias al azar (rejilla 0..2n, pesos 1..9, semilla 7) ==")
    print(f"{'n':>3} {'instancias':>10} {'por peso':>9} {'termina 1º':>11} {'ambas':>6} {'DP':>4}")
    for n, N, fp, ff, fa, fd in tasas_de_fallo():
        print(f"{n:>3} {N:>10} {fp:>9} {ff:>11} {fa:>6} {fd:>4}")

    print("\n== (d) Baterías contra las variantes con error (300 instancias, semilla 11) ==")
    for nombre, fallos in baterias_de_error().items():
        print(f"{nombre:>18}: {fallos}")

    print("\n== (d) Cuentas de operaciones (semilla 4) ==")
    rng = random.Random(4)
    print(f"{'n':>8} {'comparaciones':>14} {'sondeos':>10} {'pasos':>8} {'total/(n log2 n)':>17}")
    for k in range(8, 18, 3):
        n = 1 << k
        inst = instancia_extremos_distintos(n, rng)
        _, c = dp_contado(inst)
        total = c["comparaciones"] + c["sondeos"] + c["pasos"]
        print(f"{n:>8} {c['comparaciones']:>14} {c['sondeos']:>10} {c['pasos']:>8} {total / (n * log2(n)):>17.3f}")


# Instancia para la traza de la sección (d): 8 intervalos con empates en el fin, intervalos que se tocan,
# óptimo único (13) y las dos reglas golosas por debajo (6 y 9).  Se encontró con una búsqueda al azar
# (semilla 2024, extremos en 0..10) pidiendo exactamente eso; las pruebas lo vuelven a comprobar.
EJEMPLO_DP = [(8, 10, 5), (4, 10, 6), (2, 6, 5), (1, 8, 1), (2, 5, 1), (5, 8, 3), (7, 8, 3), (7, 9, 4)]

if __name__ == "__main__":
    informe()
