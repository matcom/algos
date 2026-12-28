"""Ejercicio 2: una fórmula, tres instancias.

phi = (x1 v x2 v ~x3) ^ (~x1 v x2 v x3), con x_i = i y ~x_i = -i.
Construye el grafo de conjunto independiente, el de 3-coloración y la tabla de suma
de subconjuntos, y para la asignación x1 = x3 = falso, x2 = verdadero enumera todas las
soluciones de cada instancia.

Uso:  python3 ej02_tres_instancias.py
"""
import itertools

PHI = [[1, 2, -3], [-1, 2, 3]]
N = 3
ASIGNACION = {1: False, 2: True, 3: False}


def verdadero(l, a):
    return a[abs(l)] == (l > 0)


def satisface(phi, a):
    return all(any(verdadero(l, a) for l in c) for c in phi)


def asignaciones(n):
    for bits in itertools.product([False, True], repeat=n):
        yield {i + 1: b for i, b in enumerate(bits)}


# ---------- conjunto independiente (capítulo 18, §2) ----------
def a_independiente(phi):
    V = [(j, i) for j in range(len(phi)) for i in range(3)]
    E = [(u, v) for u, v in itertools.combinations(V, 2)
         if u[0] == v[0] or phi[u[0]][u[1]] == -phi[v[0]][v[1]]]
    return V, E, len(phi)


def independientes(V, E, k):
    ar = {frozenset(e) for e in E}
    return [S for S in itertools.combinations(V, k)
            if all(frozenset(p) not in ar for p in itertools.combinations(S, 2))]


# ---------- 3-coloración (capítulo 18, §8) ----------
T, F, B = "T", "F", "B"
GADGET = [("p1", "q1"), ("q1", "r1"), ("p1", "r1"), ("p1", "a"), ("q1", "b"),
          ("p2", "q2"), ("q2", "r2"), ("p2", "r2"), ("p2", "r1"), ("q2", "c"),
          ("r2", "F"), ("r2", "B")]
INTERNOS = ["p1", "q1", "r1", "p2", "q2", "r2"]


def a_coloracion(phi, n):
    E = [(T, F), (F, B), (T, B)]
    for x in range(1, n + 1):
        E += [(x, -x), (x, B), (-x, B)]
    for j, (a, b, c) in enumerate(phi):
        nombre = {"a": a, "b": b, "c": c, "T": T, "F": F, "B": B}
        E += [tuple(nombre.get(v, (j, v)) for v in e) for e in GADGET]
    vertices = [T, F, B] + [s * x for x in range(1, n + 1) for s in (1, -1)] + \
               [(j, v) for j in range(len(phi)) for v in INTERNOS]
    return vertices, E


def coloreos_clausula(ca, cb, cc):
    fijo = {"a": ca, "b": cb, "c": cc, "T": T, "F": F, "B": B}
    salida = []
    for cols in itertools.product("TFB", repeat=6):
        col = {**fijo, **dict(zip(INTERNOS, cols))}
        if all(col[u] != col[v] for u, v in GADGET):
            salida.append(dict(zip(INTERNOS, cols)))
    return salida


def contar_coloreos(vertices, E, fijos):
    """Backtracking: cuántos 3-coloreos extienden `fijos` (dict vértice -> color)."""
    vecinos = {v: set() for v in vertices}
    for u, v in E:
        vecinos[u].add(v)
        vecinos[v].add(u)
    libres = [v for v in vertices if v not in fijos]
    col = dict(fijos)
    assert all(col[u] != col[v] for u, v in E if u in col and v in col)

    def rec(i):
        if i == len(libres):
            return 1
        v, total = libres[i], 0
        for c in "TFB":
            if all(col.get(w) != c for w in vecinos[v]):
                col[v] = c
                total += rec(i + 1)
                del col[v]
        return total

    return rec(0)


# ---------- suma de subconjuntos (capítulo 19, §8) ----------
def a_suma(phi, n, base=10, meta_clausula=4):
    k = len(phi)
    filas = []
    for i in range(1, n + 1):
        for nombre, l in ((f"y{i}", i), (f"z{i}", -i)):
            filas.append((nombre, [int(c == i - 1) for c in range(n)] +
                                  [int(l in cl) for cl in phi]))
    for j in range(k):
        for nombre, h in ((f"g{j + 1}", 1), (f"h{j + 1}", 2)):
            filas.append((nombre, [0] * n + [h * (c == j) for c in range(k)]))
    meta = [1] * n + [meta_clausula] * k
    valor = lambda d: sum(x * base ** e for e, x in enumerate(reversed(d)))
    return filas, [valor(d) for _, d in filas], valor(meta), meta


def subconjuntos_con_suma(numeros, T_):
    m = len(numeros)
    return [S for r in range(m + 1) for S in itertools.combinations(range(m), r)
            if sum(numeros[i] for i in S) == T_]


if __name__ == "__main__":
    a = ASIGNACION
    assert satisface(PHI, a)
    print("asignación x1 = F, x2 = V, x3 = F; literales verdaderos por cláusula:",
          [sum(verdadero(l, a) for l in c) for c in PHI])
    cumplen = [x for x in asignaciones(N) if satisface(PHI, x)]
    print(f"asignaciones que cumplen phi: {len(cumplen)} de {2 ** N}\n")

    # ---- independiente ----
    V, E, k = a_independiente(PHI)
    print(f"[independiente] {len(V)} vértices, {len(E)} aristas "
          f"({3 * len(PHI)} de triángulos, {len(E) - 3 * len(PHI)} de conflicto), k = {k}")
    print("  aristas de conflicto:", [(u, v) for u, v in E if u[0] != v[0]])
    todos = independientes(V, E, k)
    de_a = [S for S in todos if all(verdadero(PHI[j][i], a) for j, i in S)]
    print(f"  independientes de tamaño {k}: {len(todos)}; los que leen la asignación dada: {len(de_a)}")
    for S in de_a:
        print("   ", [(j + 1, PHI[j][i]) for j, i in S])
    # cada independiente de tamaño k define una asignación parcial: contar por asignación
    por_asig = {}
    for S in todos:
        lits = {PHI[j][i] for j, i in S}
        for x in asignaciones(N):
            if all(verdadero(l, x) for l in lits):
                por_asig[tuple(x.values())] = por_asig.get(tuple(x.values()), 0) + 1
    assert set(por_asig) == {tuple(x.values()) for x in cumplen}
    print("  independientes compatibles con cada asignación que cumple:", por_asig)

    # ---- 3-coloración ----
    VC, EC = a_coloracion(PHI, N)
    print(f"\n[3-coloración] {len(VC)} vértices, {len(EC)} aristas "
          f"(fórmula del libro: {3 + 2 * N + 6 * len(PHI)} y {3 + 3 * N + 12 * len(PHI)})")
    assert (len(VC), len(EC)) == (3 + 2 * N + 6 * len(PHI), 3 + 3 * N + 12 * len(PHI))
    fijos = {T: "T", F: "F", B: "B"}
    for x in range(1, N + 1):
        fijos[x] = "T" if a[x] else "F"
        fijos[-x] = "F" if a[x] else "T"
    print("  colores de los literales:", {v: c for v, c in fijos.items() if v not in (T, F, B)})
    cada = []
    for j, (ca, cb, cc) in enumerate(PHI):
        cs = coloreos_clausula(fijos[ca], fijos[cb], fijos[cc])
        cada.append(cs)
        print(f"  cláusula {j + 1}: literales ({fijos[ca]}, {fijos[cb]}, {fijos[cc]}) -> "
              f"{len(cs)} coloreos de los 6 vértices internos")
    producto = len(cada[0]) * len(cada[1])
    total = contar_coloreos(VC, EC, fijos)
    print(f"  coloreos que extienden la asignación (paleta fija): {total} = "
          f"{len(cada[0])} x {len(cada[1])}")
    assert total == producto
    print("  un coloreo:", {str(v): c for v, c in {**fijos, **{(0, s): c for s, c in cada[0][0].items()},
                                                    **{(1, s): c for s, c in cada[1][0].items()}}.items()
                          if isinstance(v, tuple)})
    print("  con la paleta sin fijar, multiplicar por 3! =", 6 * total)
    inc = {0: 0}
    # satisfacibilidad: 3-coloreable con paleta fija <=> phi satisfacible
    for x in asignaciones(N):
        fx = {T: "T", F: "F", B: "B"}
        for i in range(1, N + 1):
            fx[i] = "T" if x[i] else "F"
            fx[-i] = "F" if x[i] else "T"
        hay = contar_coloreos(VC, EC, fx) > 0
        assert hay == satisface(PHI, x)

    # ---- suma ----
    filas, numeros, Tm, meta = a_suma(PHI, N)
    print(f"\n[suma] {len(numeros)} números de {N + len(PHI)} dígitos, meta {Tm} (dígitos {meta})")
    for (nombre, d), v in zip(filas, numeros):
        print(f"  {nombre}: {''.join(map(str, d))} = {v}")
    sols = subconjuntos_con_suma(numeros, Tm)
    print(f"  subconjuntos que suman T: {len(sols)} (asignaciones que cumplen: {len(cumplen)})")
    assert len(sols) == len(cumplen)
    elegidas = [f"y{i}" if a[i] else f"z{i}" for i in range(1, N + 1)]
    columnas = [sum(d[N + j] for nombre, d in filas if nombre in elegidas) for j in range(len(PHI))]
    elegidas += [f"{'gh'[e]}{j + 1}" for j, t in enumerate(columnas) for e in range(2) if (4 - t) >> e & 1]
    nombres = [n for n, _ in filas]
    idx = sorted(nombres.index(s) for s in elegidas)
    print(f"  columnas de cláusula con la asignación: {columnas}; elegidas: {elegidas}")
    assert tuple(idx) in set(sols)
    asoc = [S for S in sols if all(nombres[i] in elegidas[:N] for i in S if nombres[i][0] in 'yz')]
    print(f"  suma de las elegidas: {sum(numeros[i] for i in idx)}; subconjuntos que leen esta asignación: "
          f"{len(asoc)}")
    assert len(asoc) == 1
