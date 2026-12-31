"""Ejercicio 10 (tema 3, clase 4): la composición 3-SAT -> ciclo hamiltoniano dirigido -> no dirigido -> TSP.

- Implementa las tres reducciones del capítulo y mide su tamaño contra la fórmula exacta.
- Comprueba cada eslabón en instancias chicas y la composición entera con n = 3, k = 1.
- Mide Held-Karp en esta máquina y estima la memoria que necesitaría para la instancia de n = 3, k = 1.
"""
import builtins
import ctypes
import itertools
import math
import os
import random
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

_SALIDA = []


def print(*a, **k):
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


def guardar_salida():
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")


OUT = os.path.dirname(os.path.abspath(__file__))
# Paleta: azul = medido, naranja = extrapolado, rojo = memoria de la máquina, gris = referencias.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"


# ---------- las tres reducciones ----------

def a_hamiltoniano(clausulas, n):
    """3-SAT -> ciclo hamiltoniano dirigido (§3). Devuelve (vértices, arcos)."""
    k = len(clausulas)
    b = 3 * k + 3
    v = lambda i, p: ("v", i, p)
    arcos = []
    for i in range(1, n + 1):
        for p in range(1, b):
            arcos += [(v(i, p), v(i, p + 1)), (v(i, p + 1), v(i, p))]
    extremos = lambda i: [v(i, 1), v(i, b)]
    arcos += [("s", e) for e in extremos(1)]
    for i in range(1, n):
        arcos += [(e, f) for e in extremos(i) for f in extremos(i + 1)]
    arcos += [(e, "t") for e in extremos(n)] + [("t", "s")]
    for j, c in enumerate(clausulas, 1):
        for l in c:
            i, p = abs(l), 3 * j
            if l > 0:
                arcos += [(v(i, p), ("c", j)), (("c", j), v(i, p + 1))]
            else:
                arcos += [(v(i, p + 1), ("c", j)), (("c", j), v(i, p))]
    vertices = list(dict.fromkeys(["s", "t"] + [v(i, p) for i in range(1, n + 1) for p in range(1, b + 1)]
                                  + [("c", j) for j in range(1, k + 1)]))
    return vertices, arcos


def triplica(nv, arcos):
    """Dirigido -> no dirigido (§6): v -> 3v, 3v+1, 3v+2; arco u->v -> arista (3u+2, 3v)."""
    E = []
    for v in range(nv):
        E += [(3 * v, 3 * v + 1), (3 * v + 1, 3 * v + 2)]
    for u, v in arcos:
        E.append((3 * u + 2, 3 * v))
    return 3 * nv, E


def a_tsp(N, E):
    """Ciclo hamiltoniano -> TSP (§7): distancia 1 en las aristas, 2 en el resto; presupuesto N."""
    aristas = {frozenset(e) for e in E}
    D = [[0 if i == j else (1 if frozenset((i, j)) in aristas else 2) for j in range(N)] for i in range(N)]
    return D, N


def componer(clausulas, n):
    V, A = a_hamiltoniano(clausulas, n)
    idx = {x: i for i, x in enumerate(V)}
    Ai = [(idx[u], idx[w]) for u, w in A]
    N, E = triplica(len(V), Ai)
    D, B = a_tsp(N, E)
    return V, A, N, E, D, B


# ---------- decisores ----------

def held_karp(D):
    """Costo del tour más corto (capítulo 11). Tabla C[(mask, v)]. Devuelve (costo, entradas de la tabla)."""
    N = len(D)
    if N == 1:
        return 0, 0
    C = {(1 << v, v): D[0][v] for v in range(1, N)}
    for tam in range(2, N):
        for S in itertools.combinations(range(1, N), tam):
            mask = sum(1 << v for v in S)
            for v in S:
                prev = mask ^ (1 << v)
                C[(mask, v)] = min(C[(prev, u)] + D[u][v] for u in S if u != v)
    full = (1 << N) - 2
    return min(C[(full, v)] + D[v][0] for v in range(1, N)), len(C)


def ciclo_ham(N, ady):
    """Backtracking con poda: ¿hay ciclo hamiltoniano dirigido? ady: lista de sucesores."""
    if N < 2:
        return False
    camino, visto = [0], {0}

    def conexos(u):
        pila, vis = [u], {u}
        while pila:
            x = pila.pop()
            for y in ady[x]:
                if y not in visto and y not in vis:
                    vis.add(y); pila.append(y)
        return len(vis) - 1 == N - len(visto)

    def ir(u):
        if len(camino) == N:
            return 0 in ady[u]
        if not conexos(u):
            return False
        for w in ady[u]:
            if w not in visto:
                visto.add(w); camino.append(w)
                if ir(w):
                    return True
                visto.discard(w); camino.pop()
        return False
    return ir(0)


def satisfacible(n, cls):
    return any(all(any(b[abs(l) - 1] == (l > 0) for l in c) for c in cls)
               for b in itertools.product((False, True), repeat=n))


def tour_por_backtracking(N, E):
    """¿Hay ciclo hamiltoniano no dirigido? Backtracking con poda: cada vértice sin visitar necesita dos vecinos
    disponibles, y un vecino del extremo al que le quedan justo dos queda forzado."""
    if N < 3:
        return False
    ady = [set() for _ in range(N)]
    for u, v in E:
        if u != v:
            ady[u].add(v); ady[v].add(u)
    visto = [False] * N
    visto[0] = True
    cuenta = [1]

    def disp(x, u):
        return sum(1 for y in ady[x] if not visto[y] or y == u or y == 0)

    def ir(u):
        if cuenta[0] == N:
            return 0 in ady[u]
        libres = [w for w in ady[u] if not visto[w]]
        forzados = []
        for x in range(N):
            if not visto[x]:
                d = disp(x, u)
                if d < 2:
                    return False
                if d == 2 and x in ady[u] and 1 < cuenta[0] < N - 1:
                    forzados.append(x)
        if len(forzados) > 1:
            return False
        for w in (forzados or libres):
            visto[w] = True; cuenta[0] += 1
            if ir(w):
                return True
            visto[w] = False; cuenta[0] -= 1
        return False
    return ir(0)


def memoria_maquina():
    class M(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                    ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("sullAvailExtendedVirtual", ctypes.c_ulonglong)]
    m = M(); m.dwLength = ctypes.sizeof(M)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.ullTotalPhys


def fig1(tabla):
    fig, ax = plt.subplots(figsize=(7.6, 3.8))
    for n, col in ((3, GRIS), (5, AZUL), (7, NARANJA)):
        ks = [k for (nn, k, *_r) in tabla if nn == n]
        ax.plot(ks, [c for (nn, k, c, *_r) in tabla if nn == n], "o-", color=col, label=f"n = {n}")
    ax.set_xlabel("k (cláusulas)"); ax.set_ylabel("ciudades")
    ax.set_title("Ciudades de la instancia de TSP: 3·(n(3k + 3) + k + 2)", fontsize=10)
    ax.legend(fontsize=8); ax.grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_ciudades.png"), dpi=130)
    plt.close(fig)


def fig2(medidos, N_obj, mem):
    fig, ax = plt.subplots(figsize=(7.6, 3.8))
    Ns = list(range(4, N_obj + 1))
    ent = [(N - 1) * 2 ** (N - 2) * 8 for N in Ns]
    ax.semilogy(Ns, ent, "-", color=NARANJA, label="bytes de la tabla: 8·(N − 1)·2^(N − 2)")
    ax.semilogy([m[0] for m in medidos], [m[2] for m in medidos], "o", color=AZUL,
                label="entradas medidas de la tabla × 8 bytes")
    ax.axhline(mem, color=ROJO, ls="--", label=f"memoria de esta máquina ({mem / 2 ** 30:.1f} GiB)")
    ax.scatter([N_obj], [(N_obj - 1) * 2 ** (N_obj - 2) * 8], s=80, color=NARANJA, edgecolor="black", zorder=3)
    ax.annotate(f"N = {N_obj} (n = 3, k = 1)", (N_obj, (N_obj - 1) * 2 ** (N_obj - 2) * 8), textcoords="offset points",
                xytext=(-130, -4), fontsize=8)
    ax.set_xlabel("N (ciudades)"); ax.set_ylabel("bytes")
    ax.set_title("Held-Karp: la tabla se sale de la memoria mucho antes de 63 ciudades", fontsize=10)
    ax.legend(fontsize=8, loc="upper left"); ax.grid(alpha=.3, which="major")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_memoria.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    rng = random.Random(10)
    # tamaños
    tabla = []
    bien = True
    for n in range(3, 8):
        for k in range(1, 7):
            cls = [[v if rng.random() < .5 else -v for v in rng.sample(range(1, n + 1), 3)] for _ in range(k)]
            V, A, N, E, D, B = componer(cls, n)
            Vd, Ad = n * (3 * k + 3) + k + 2, 6 * n * k + 8 * n + 6 * k + 1
            ok = (len(V), len(A), N, len(E)) == (Vd, Ad, 3 * Vd, 2 * Vd + Ad)
            bien &= ok
            tabla.append((n, k, N, N * (N - 1) // 2, len(E)))
    print(f"tamaños medidos contra la fórmula (n = 3..7, k = 1..6): coinciden en todos = {bien}")
    for n, k in ((3, 1), (3, 2), (5, 5), (10, 40)):
        Vd = n * (3 * k + 3) + k + 2
        Ad = 6 * n * k + 8 * n + 6 * k + 1
        N = 3 * Vd
        print(f"n = {n}, k = {k}: dirigido {Vd} vértices y {Ad} arcos; no dirigido {N} vértices y {2 * Vd + Ad} "
              f"aristas; TSP {N} ciudades y {N * (N - 1) // 2} distancias ({2 * Vd + Ad} de valor 1)")
    # eslabón 1: 3-SAT -> dirigido
    mal1 = cnt1 = 0
    for _ in range(60):
        n = rng.randint(1, 3); k = rng.randint(1, 3)
        cls = [[v if rng.random() < .5 else -v for v in rng.sample(range(1, n + 1), min(3, n))] for _ in range(k)]
        if rng.random() < .3:
            cls = [[1], [-1]] if n == 1 else [[1, 2], [1, -2], [-1, 2], [-1, -2]]
        V, A = a_hamiltoniano(cls, n)
        idx = {x: i for i, x in enumerate(V)}
        suc = [[] for _ in V]
        for u, w in A:
            suc[idx[u]].append(idx[w])
        mal1 += ciclo_ham(len(V), suc) != satisfacible(n, cls); cnt1 += 1
    # eslabón 2: dirigido -> no dirigido
    mal2 = cnt2 = 0
    for _ in range(150):
        nv = rng.randint(2, 7)
        arcos = [(u, v) for u in range(nv) for v in range(nv) if u != v and rng.random() < .3]
        suc = [[v for (a, v) in arcos if a == u] for u in range(nv)]
        N, E = triplica(nv, arcos)
        mal2 += ciclo_ham(nv, suc) != tour_por_backtracking(N, E); cnt2 += 1
    # eslabón 3: no dirigido -> TSP
    mal3 = cnt3 = 0
    for _ in range(150):
        N = rng.randint(3, 9)
        E = [(u, v) for u, v in itertools.combinations(range(N), 2) if rng.random() < .4]
        D, B = a_tsp(N, E)
        mal3 += (held_karp(D)[0] <= B) != tour_por_backtracking(N, E); cnt3 += 1
    print(f"eslabón 3-SAT -> dirigido: {cnt1} fórmulas, {mal1} diferencias; dirigido -> no dirigido: {cnt2} grafos, "
          f"{mal2} diferencias; no dirigido -> TSP (Held-Karp): {cnt3} grafos, {mal3} diferencias")
    # composición entera con n = 3, k = 1: tour de costo 63 por backtracking (no por Held-Karp)
    mal4 = cnt4 = 0
    for cls in ([[1, 2, 3]], [[-1, 2, -3]], [[1, -2, 3]]):
        V, A, N, E, D, B = componer(cls, 3)
        mal4 += tour_por_backtracking(N, E) != satisfacible(3, cls); cnt4 += 1
    for cls in ([[1, 2], [1, -2], [-1, 2], [-1, -2]],):
        V, A, N, E, D, B = componer(cls, 2)
        mal4 += tour_por_backtracking(N, E) != satisfacible(2, cls); cnt4 += 1
    print(f"composición entera (tres fórmulas con n = 3, k = 1 y una insatisfacible con n = 2, k = 4), "
          f"decidida con backtracking sobre el grafo de las aristas de costo 1: {mal4} diferencias en {cnt4}")
    # Held-Karp medido
    medidos = []
    for N in range(8, 16):
        D = [[0 if i == j else rng.randint(1, 2) for j in range(N)] for i in range(N)]
        t0 = time.perf_counter()
        _, entradas = held_karp(D)
        dt = time.perf_counter() - t0
        assert entradas == (N - 1) * 2 ** (N - 2)
        medidos.append((N, dt, 8 * entradas))
    print("Held-Karp en esta máquina: " + ", ".join(f"N = {N}: {dt:.2f} s" for N, dt, _ in medidos)
          + "; la tabla tiene (N − 1)·2^(N − 2) entradas en todos")
    N_obj = 63
    ent = (N_obj - 1) * 2 ** (N_obj - 2)
    mem = memoria_maquina()
    print(f"N = {N_obj}: la tabla tiene {N_obj - 1}·2^{N_obj - 2} ≈ {ent:.2e} entradas; con 8 bytes cada una, "
          f"{ent * 8:.2e} bytes ≈ {ent * 8 / 1e21:.1f} zettabytes; aunque fuera 1 bit por entrada, {ent / 8:.2e} bytes")
    print(f"memoria de esta máquina: {mem / 2 ** 30:.1f} GiB = {mem:.2e} bytes; la tabla es {ent * 8 / mem:.1e} veces más")
    Nmax = max(N for N in range(2, 64) if 8 * (N - 1) * 2 ** (N - 2) <= mem)
    print(f"mayor N cuya tabla de 8 bytes por entrada cabe en esta memoria: {Nmax}")
    pasos = N_obj ** 2 * 2 ** N_obj
    print(f"tiempo: unas N²·2^N ≈ {pasos:.1e} operaciones; a 1e9 por segundo, {pasos / 1e9 / 3.156e7:.1e} años")
    fig1(tabla)
    fig2(medidos, N_obj, mem)
    guardar_salida()
