"""
Ejercicio 5 del Tema 1: detección de ciclos con dos punteros (algoritmo de Floyd).

Este módulo tiene:

1. `Nodo`: un nodo de lista enlazada cuyo puntero `sig` cuenta cada desreferencia (el costo
   del modelo: seguir un puntero cuesta 1). Cada nodo recuerda su `indice` de construcción, que
   se usa SOLO para las pruebas (el algoritmo no lo mira).
2. `construir(mu, lam)`: la lista en forma de "ρ": una cola de `mu` nodos seguida de un ciclo de
   `lam` nodos (lam = 0: lista sin ciclo).
3. `floyd`: el algoritmo (tortuga a velocidad 1, liebre a velocidad 2), con un gancho para vigilar
   el invariante en cada vuelta.
4. Las fórmulas que se demuestran en el .md: iteración del encuentro k* = λ·⌈μ/λ⌉, nodo del
   encuentro, desreferencias exactas, potenciales.
5. Variantes incorrectas (comparar por valor en vez de por identidad; olvidar el chequeo del
   siguiente de la liebre) y la generalización a velocidades (a, b).
"""

# ---------------------------------------------------------------------------
# La lista enlazada, con costo medido
# ---------------------------------------------------------------------------
class Nodo:
    """Nodo de lista enlazada. Cada lectura de `.sig` suma 1 a `Nodo.derefs`."""

    derefs = 0
    __slots__ = ("valor", "_sig", "indice")

    def __init__(self, valor, indice=None):
        self.valor, self._sig, self.indice = valor, None, indice

    @property
    def sig(self):
        Nodo.derefs += 1
        return self._sig

    @sig.setter
    def sig(self, otro):
        self._sig = otro


def construir(mu, lam, valores=None):
    """
    Lista con `mu` nodos de cola y un ciclo de `lam` nodos. Los nodos se numeran 0..mu+lam-1
    en el orden del recorrido; el último nodo del ciclo apunta al nodo `mu` (la entrada).
    Con lam = 0 es una lista sin ciclo de `mu` nodos. `valores`: lista de valores (por omisión,
    el índice, o sea todos distintos). Devuelve (cabeza, lista de nodos).
    """
    n = mu + lam
    valores = list(range(n)) if valores is None else valores
    nodos = [Nodo(valores[i], i) for i in range(n)]
    for i in range(n - 1):
        nodos[i].sig = nodos[i + 1]
    if lam > 0:
        nodos[n - 1].sig = nodos[mu]
    return (nodos[0] if nodos else None), nodos


def recorrido(mu, lam, i):
    """
    w_i: índice del nodo en la posición i del recorrido desde la cabeza, o None si el recorrido
    ya terminó (lista sin ciclo). Es la función de la sección 1 del .md.
    """
    if lam == 0:
        return i if i < mu else None
    return i if i < mu else mu + (i - mu) % lam


# ---------------------------------------------------------------------------
# El algoritmo
# ---------------------------------------------------------------------------
def floyd(cabeza, gancho=None):
    """
    Detección de ciclo con tortuga (1 paso por vuelta) y liebre (2 pasos por vuelta).
    Devuelve un diccionario: ciclo (bool), iteraciones (vueltas completadas), derefs
    (desreferencias de `.sig` que hizo), nodo (el nodo del encuentro, o None).

    INVARIANTE (con w_0 = cabeza, w_{i+1} = sig(w_i) el recorrido), al empezar la vuelta k+1:
        t = w_k   y   h = w_{2k}   y   para todo j en [1, k]:  w_j != w_{2j}
    POTENCIAL:  sin ciclo, n - 2k (baja 2 por vuelta); con ciclo, k* - k (baja 1 por vuelta).
    """
    Nodo.derefs = 0
    t = h = cabeza
    k = 0
    if gancho:
        gancho(k, t, h)
    while True:
        if h is None:                    # la liebre se salió de la lista
            return {"ciclo": False, "iteraciones": k, "derefs": Nodo.derefs, "nodo": None}
        h1 = h.sig                       # desreferencia 1
        if h1 is None:                   # ... o está en el último nodo
            return {"ciclo": False, "iteraciones": k, "derefs": Nodo.derefs, "nodo": None}
        h = h1.sig                       # desreferencia 2: la liebre avanza 2
        t = t.sig                        # desreferencia 3: la tortuga avanza 1
        k += 1
        if gancho:
            gancho(k, t, h)
        if t is h:                       # identidad de nodos, NO igualdad de valores
            return {"ciclo": True, "iteraciones": k, "derefs": Nodo.derefs, "nodo": t}


def gancho_invariante(mu, lam):
    """
    Gancho para `floyd` que comprueba el INVARIANTE en cada vuelta de una lista construida con
    construir(mu, lam):

        t = w_k,   h = w_{2k},   y no hubo encuentro en las vueltas anteriores (w_j != w_{2j}, 1 <= j < k)

    Si hay encuentro (t es h) tiene que ser exactamente cuando w_k = w_{2k}, y después de él no
    puede haber más vueltas.
    """
    estado = {"termino": False}

    def gancho(k, t, h):
        assert not estado["termino"], "el algoritmo siguió después del encuentro"
        wk, w2k = recorrido(mu, lam, k), recorrido(mu, lam, 2 * k)
        assert (t is None and wk is None) or (t is not None and t.indice == wk), \
            f"vuelta {k}: t = {None if t is None else t.indice}, w_k = {wk}"
        assert (h is None and w2k is None) or (h is not None and h.indice == w2k), \
            f"vuelta {k}: h = {None if h is None else h.indice}, w_2k = {w2k}"
        encuentro_real = k >= 1 and w2k is not None and wk == w2k
        assert (t is h) == (encuentro_real or k == 0), f"vuelta {k}: t is h = {t is h}, pero w_k = w_2k es {encuentro_real}"
        if k >= 1 and t is h:
            estado["termino"] = True

    return gancho


def tiene_ciclo_visitados(cabeza):
    """El oráculo: recuerda los nodos visitados (por identidad). Tiempo O(n) y memoria O(n)."""
    visto = set()
    p = cabeza
    while p is not None:
        if id(p) in visto:
            return True
        visto.add(id(p))
        p = p._sig                       # `_sig` para no contar desreferencias
    return False


# ---------------------------------------------------------------------------
# Fórmulas
# ---------------------------------------------------------------------------
def k_estrella(mu, lam):
    """Vuelta del encuentro con ciclo: el menor k >= 1 con k >= mu y lam | k, o sea lam·max(1, ⌈mu/lam⌉)."""
    return lam * max(1, (mu + lam - 1) // lam)


def nodo_del_encuentro(mu, lam):
    """Índice (de construcción) del nodo donde se encuentran: mu + ((-mu) mod lam)."""
    return mu + (-mu) % lam


def derefs_con_ciclo(mu, lam):
    return 3 * k_estrella(mu, lam)


def iteraciones_sin_ciclo(n):
    return n // 2


def derefs_sin_ciclo(n):
    """3 por cada vuelta completa, más 1 si la liebre queda en el último nodo (n impar)."""
    return 3 * (n // 2) + (n % 2)


def potencial_con_ciclo(mu, lam, k):
    return k_estrella(mu, lam) - k


def potencial_sin_ciclo(n, k):
    return n - 2 * k


def estructuras(max_nodos):
    """Todos los (mu, lam) con mu + lam <= max_nodos. lam = 0 son las listas sin ciclo."""
    for n in range(0, max_nodos + 1):
        for lam in range(0, n + 1):
            yield n - lam, lam


# ---------------------------------------------------------------------------
# Variantes incorrectas
# ---------------------------------------------------------------------------
def floyd_por_valor(cabeza):
    """
    ERROR 1: compara los VALORES de los nodos en vez de los nodos. Da falsos positivos en una
    lista sin ciclo si hay valores repetidos.
    """
    t = h = cabeza
    while h is not None and h.sig is not None:
        t = t.sig
        h = h.sig.sig
        if h is not None and t.valor == h.valor:
            return True
    return False


def floyd_sin_chequeo(cabeza):
    """
    ERROR 2: olvida mirar si el siguiente de la liebre existe. Se rompe (AttributeError) en las
    listas sin ciclo de largo IMPAR: la liebre queda en el último nodo y pide `.sig.sig`.
    """
    t = h = cabeza
    while h is not None:
        h = h.sig.sig
        t = t.sig
        if t is h:
            return True
    return False


def floyd_velocidades(cabeza, a=1, b=2):
    """
    Generalización: tortuga a velocidad a, liebre a velocidad b (1 <= a < b). Devuelve
    (hay ciclo, vueltas completadas). Con (1, 2) es el algoritmo de Floyd.
    """
    t = h = cabeza
    k = 0
    while True:
        for _ in range(b):
            if h is None:
                return False, k
            h = h.sig
        for _ in range(a):
            t = t.sig
        k += 1
        if h is None:
            return False, k
        if t is h:
            return True, k


def k_estrella_velocidades(mu, lam, a, b):
    """Menor k >= 1 con a·k >= mu y lam | (b - a)·k (se encuentran en el ciclo)."""
    k = 1
    while not (a * k >= mu and ((b - a) * k) % lam == 0):
        k += 1
    return k


if __name__ == "__main__":
    print(f"{'mu':>3} {'lam':>4} {'n':>3} {'k*':>3} {'nodo':>5} {'derefs':>7}   (comprobado contra la simulación)")
    for mu, lam in [(0, 1), (0, 5), (1, 4), (3, 5), (5, 3), (8, 4), (7, 7), (2, 9)]:
        cab, _ = construir(mu, lam)
        r = floyd(cab)
        assert r["ciclo"] and r["iteraciones"] == k_estrella(mu, lam)
        assert r["nodo"].indice == nodo_del_encuentro(mu, lam) and r["derefs"] == derefs_con_ciclo(mu, lam)
        print(f"{mu:>3} {lam:>4} {mu + lam:>3} {r['iteraciones']:>3} {r['nodo'].indice:>5} {r['derefs']:>7}")
    print()
    print(f"{'n':>3} {'vueltas':>8} {'derefs':>7}   lista sin ciclo")
    for n in range(0, 9):
        cab, _ = construir(n, 0)
        r = floyd(cab)
        assert (r["iteraciones"], r["derefs"]) == (iteraciones_sin_ciclo(n), derefs_sin_ciclo(n))
        print(f"{n:>3} {r['iteraciones']:>8} {r['derefs']:>7}")
