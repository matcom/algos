"""
Ejercicio 2 del Resumen de la Parte III: una fórmula 3-CNF y tres reducciones.

    phi = (x1 ∨ x2 ∨ ¬x3) ∧ (¬x1 ∨ x2 ∨ x3)          n = 3 variables, m = 2 cláusulas

Este módulo reúne, sin cambiar su lógica, las funciones del libro:

    a_independiente ............................. cap. 18, §2   (3-SAT -> conjunto independiente)
    GADGET, INTERNOS, coloreos, a_coloracion,
    tres_colorear, con_nombres .................. cap. 18, §7-§8 (3-SAT -> 3-coloración)
    a_suma, cuenta_subconjuntos ................. cap. 19, §8-§9 (3-SAT -> suma de subconjuntos)

y, marcado «NUESTRO», todo lo que el ejercicio necesita y el libro no da: enumerar TODAS las
soluciones que corresponden a una asignación, en cada una de las tres instancias, y contarlas
con un método que no pasa por la reducción (fuerza bruta / vuelta atrás genérica).

Convención de literales (la del libro): x_i es el entero i y ¬x_i es -i.
"""
import itertools
from collections import Counter

# ----------------------------------------------------------------------------------------
# La entrada del ejercicio
# ----------------------------------------------------------------------------------------
PHI = [[1, 2, -3], [-1, 2, 3]]
N = 3                       # variables x1, x2, x3
M = len(PHI)                # cláusulas
A_STAR = {1: False, 2: True, 3: False}     # la asignación del enunciado: x1 = x3 = F, x2 = V


def nombre_literal(l):
    return f"x{l}" if l > 0 else f"¬x{-l}"


def literal_verdadero(l, a):
    return a[abs(l)] == (l > 0)


def cumple(phi, a):
    return all(any(literal_verdadero(l, a) for l in c) for c in phi)


def todas_las_asignaciones(n):
    for bits in itertools.product([False, True], repeat=n):
        yield {i + 1: b for i, b in enumerate(bits)}


def asignaciones_que_cumplen(phi, n):               # NUESTRO (el oráculo de 3-SAT)
    return [a for a in todas_las_asignaciones(n) if cumple(phi, a)]


def verdaderos_por_clausula(phi, a):                 # NUESTRO: t_j, el número que usan §2 y §4
    return [sum(literal_verdadero(l, a) for l in c) for c in phi]


# ========================================================================================
# 1) Cap. 18, §2: 3-SAT -> CONJUNTO-INDEPENDIENTE
# ========================================================================================
def a_independiente(phi):
    """3-SAT -> conjunto independiente. phi es una lista de cláusulas de tres enteros:
    x_i es i y ¬x_i es -i. El vértice (j, i) es la aparición i de la cláusula j."""
    V = [(j, i) for j in range(len(phi)) for i in range(3)]
    E = [(u, v) for u, v in itertools.combinations(V, 2)
         if u[0] == v[0] or phi[u[0]][u[1]] == -phi[v[0]][v[1]]]
    return V, E, len(phi)


def es_independiente(S, E):                          # NUESTRO
    S = set(S)
    return not any(u in S and v in S for u, v in E)


def max_independiente(V, E):                         # NUESTRO: oráculo genérico, ramificación simple
    """Tamaño del mayor independiente de (V, E). No sabe de triángulos ni de cláusulas."""
    ady = {v: set() for v in V}
    for u, v in E:
        ady[u].add(v)
        ady[v].add(u)

    def rec(vivos):
        if not vivos:
            return 0
        v = max(vivos, key=lambda x: len(ady[x] & vivos))
        if not ady[v] & vivos:                       # nadie vivo le molesta: entra seguro
            return 1 + rec(vivos - {v})
        return max(1 + rec(vivos - ady[v] - {v}), rec(vivos - {v}))

    return rec(frozenset(V))


def aristas_de_triangulo(E):                         # NUESTRO: para describir y dibujar
    return [e for e in E if e[0][0] == e[1][0]]


def aristas_de_conflicto(E):
    return [e for e in E if e[0][0] != e[1][0]]


def independientes_de_tamano(V, E, k):               # NUESTRO: fuerza bruta, el oráculo
    return [set(S) for S in itertools.combinations(V, k) if es_independiente(S, E)]


def independientes_que_corresponden(phi, a):         # NUESTRO: la dirección «sí -> sí» del teorema 1
    """Todos los conjuntos formados por UNA aparición de literal verdadero por cláusula."""
    opciones = [[(j, i) for i in range(3) if literal_verdadero(phi[j][i], a)]
                for j in range(len(phi))]
    return [set(S) for S in itertools.product(*opciones)]


def asignacion_leida_de_independiente(phi, S, n):    # NUESTRO: la dirección «sí -> sí» de vuelta
    """Lo que dice S: variables forzadas. Las no mencionadas quedan en None (valen cualquier cosa)."""
    forzado = {i: None for i in range(1, n + 1)}
    for (j, i) in S:
        l = phi[j][i]
        forzado[abs(l)] = (l > 0)
    return forzado


# ========================================================================================
# 2) Cap. 18, §7-§8: 3-SAT -> 3-COLORACIÓN
# ========================================================================================
T, F, B = "T", "F", "B"

GADGET = [("p1", "q1"), ("q1", "r1"), ("p1", "r1"), ("p1", "a"), ("q1", "b"),
          ("p2", "q2"), ("q2", "r2"), ("p2", "r2"), ("p2", "r1"), ("q2", "c"),
          ("r2", "F"), ("r2", "B")]
INTERNOS = ["p1", "q1", "r1", "p2", "q2", "r2"]


def coloreos(gadget, a, b, c):
    """Todos los coloreos de los 6 vértices internos, con los literales y la paleta fijos."""
    fijo = {"a": a, "b": b, "c": c, "T": T, "F": F, "B": B}
    salida = []
    for cols in itertools.product("TFB", repeat=6):
        col = {**fijo, **dict(zip(INTERNOS, cols))}
        if all(col[u] != col[v] for u, v in gadget):
            salida.append(col)
    return salida


def a_coloracion(phi, n, gadget=GADGET):
    """3-SAT -> 3-coloración. Vértices: "T", "F", "B", los literales como enteros, y los
    internos del gadget de la cláusula j como (j, nombre)."""
    E = [(T, F), (F, B), (T, B)]
    for x in range(1, n + 1):
        E += [(x, -x), (x, B), (-x, B)]
    for j, (a, b, c) in enumerate(phi):
        nombre = {"a": a, "b": b, "c": c, "T": T, "F": F, "B": B}
        E += [tuple(nombre.get(v, (j, v)) for v in e) for e in gadget]
    return E


def tres_colorear(E):
    """Un 3-coloreo del grafo de aristas E (dict vértice -> 0, 1, 2), o None."""
    ady = {}
    for u, v in E:
        ady.setdefault(u, set()).add(v)
        ady.setdefault(v, set()).add(u)

    def propaga(dom, pila):
        while pila:
            v = pila.pop()
            (k,) = dom[v]
            for w in ady[v]:
                if k in dom[w]:
                    dom[w] = dom[w] - {k}
                    if not dom[w]:
                        return False
                    if len(dom[w]) == 1:
                        pila.append(w)
        return True

    def componentes(abiertos):
        resto, comps = set(abiertos), []
        while resto:
            pila = [resto.pop()]
            comp = set(pila)
            while pila:
                for w in ady[pila.pop()] & resto:
                    resto.discard(w)
                    comp.add(w)
                    pila.append(w)
            comps.append(comp)
        return comps

    def rec(dom, zona):
        abiertos = [v for v in zona if len(dom[v]) > 1]
        if not abiertos:
            return dom
        comps = componentes(abiertos)
        if len(comps) > 1:                  # no comparten aristas: una a la vez
            for comp in comps:
                d = rec(dom, comp)
                if d is None:
                    return None
                dom = {**dom, **{v: d[v] for v in comp}}
            return dom
        v = max(abiertos, key=lambda v: (-len(dom[v]), len(ady[v])))
        for k in sorted(dom[v]):
            d = {**dom, v: {k}}
            if propaga(d, [v]) and (r := rec(d, zona)) is not None:
                return r
        return None

    r = rec({v: {0, 1, 2} for v in ady}, list(ady))
    return None if r is None else {v: min(s) for v, s in r.items()}


def con_nombres(col):
    """Renombra los colores como los vértices de la paleta, como en la demostración."""
    nombre = {col[T]: T, col[F]: F, col[B]: B}
    return {v: nombre[k] for v, k in col.items()}


# ---- NUESTRO ---------------------------------------------------------------------------
def es_coloreo(col, E):
    return all(col[u] != col[v] for u, v in E)


def contar_coloreos(E, fijos=None, orden=None):
    """NUESTRO. Cuenta TODOS los 3-coloreos propios de E (colores 'T','F','B') que extienden
    `fijos`, por vuelta atrás genérica: no sabe nada de gadgets ni de la reducción."""
    fijos = dict(fijos or {})
    ady = {}
    for u, v in E:
        ady.setdefault(u, set()).add(v)
        ady.setdefault(v, set()).add(u)
    if orden is None:                       # BFS desde los fijos, para podar pronto
        orden, visto = [], set()
        cola = list(fijos) or [next(iter(ady))]
        for s in cola:
            if s not in visto:
                visto.add(s); orden.append(s)
        i = 0
        while i < len(orden):
            for w in sorted(ady[orden[i]], key=str):
                if w not in visto:
                    visto.add(w); orden.append(w)
            i += 1
    col = {}

    def rec(i):
        if i == len(orden):
            return 1
        v = orden[i]
        opciones = [fijos[v]] if v in fijos else "TFB"
        total = 0
        for k in opciones:
            if all(col.get(w) != k for w in ady[v]):
                col[v] = k
                total += rec(i + 1)
                del col[v]
        return total

    return rec(0)


def literales_coloreados(phi, n, a):
    """Colores de los vértices literal para la asignación a, con la paleta ya nombrada."""
    return {**{i: (T if a[i] else F) for i in range(1, n + 1)},
            **{-i: (F if a[i] else T) for i in range(1, n + 1)}}


def coloreos_de_asignacion(phi, n, a):
    """NUESTRO. Todos los coloreos completos (paleta nombrada) cuya lectura es la asignación a:
    producto de los coloreos internos de cada gadget (con los literales y la paleta fijos)."""
    lit = literales_coloreados(phi, n, a)
    por_clausula = [coloreos(GADGET, *(lit[l] for l in c)) for c in phi]
    base = {T: T, F: F, B: B, **lit}
    salida = []
    for combo in itertools.product(*por_clausula):
        col = dict(base)
        for j, cj in enumerate(combo):
            col.update({(j, v): cj[v] for v in INTERNOS})
        salida.append(col)
    return salida


def asignacion_leida_de_coloreo(col, n):
    c = con_nombres(col)
    return {i: c[i] == T for i in range(1, n + 1)}


# ========================================================================================
# 3) Cap. 19, §8-§9: 3-SAT -> SUMA-DE-SUBCONJUNTOS
# ========================================================================================
def a_suma(clausulas, n, base=10, meta_clausula=4):
    """3-SAT -> suma de subconjuntos. Devuelve las filas (nombre, dígitos), los
    números y la meta. Columnas: x_1..x_n, después C_1..C_k."""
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
    valor = lambda digitos: sum(d * base ** e for e, d in enumerate(reversed(digitos)))
    return filas, [valor(d) for _, d in filas], valor(meta), meta


def cuenta_subconjuntos(numeros, T):
    def sumas(xs):
        c = Counter({0: 1})
        for a in xs:
            nuevo = Counter()
            for s, veces in c.items():
                nuevo[s] += veces
                nuevo[s + a] += veces
            c = nuevo
        return c
    mitad = len(numeros) // 2
    izq, der = sumas(numeros[:mitad]), sumas(numeros[mitad:])
    return sum(veces * der.get(T - s, 0) for s, veces in izq.items())


# ---- NUESTRO ---------------------------------------------------------------------------
def subconjuntos_que_suman(numeros, meta):
    """Fuerza bruta sobre los 2^len(numeros) subconjuntos: los índices de TODOS los que suman meta."""
    return [idx for r in range(len(numeros) + 1)
            for idx in itertools.combinations(range(len(numeros)), r)
            if sum(numeros[i] for i in idx) == meta]


def subconjunto_de_asignacion(phi, n, a):
    """El subconjunto que la demostración del teorema 5 construye para a: y_i o z_i según a, y las
    holguras que completan 4 - t_j (el bit 1 es g_j, el bit 2 es h_j). Devuelve los nombres."""
    elegidas = [f"y{i}" if a[i] else f"z{i}" for i in range(1, n + 1)]
    for j, t in enumerate(verdaderos_por_clausula(phi, a)):
        falta = 4 - t
        elegidas += [f"{'gh'[e]}{j + 1}" for e in range(2) if (falta >> e) & 1]
    return elegidas


def suma_por_columna(filas, nombres):
    ncol = len(filas[0][1])
    return [sum(d[c] for nm, d in filas if nm in nombres) for c in range(ncol)]


def asignacion_leida_de_subconjunto(filas, nombres, n):
    return {i: f"y{i}" in nombres for i in range(1, n + 1)}


if __name__ == "__main__":
    V, E, k = a_independiente(PHI)
    print("independiente:", len(V), "vértices,", len(E), "aristas, k =", k)
    Ec = a_coloracion(PHI, N)
    print("3-coloración:", len({v for e in Ec for v in e}), "vértices,", len(Ec), "aristas")
    filas, numeros, meta_valor, meta = a_suma(PHI, N)
    print("suma:", len(numeros), "números de", len(filas[0][1]), "dígitos, meta", meta_valor)
