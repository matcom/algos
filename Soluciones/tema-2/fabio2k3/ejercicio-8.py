#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Benchmark reproducible de Dinic y Push-Relabel FIFO (global relabel + gap).

Uso: python benchmark_flujo_maximo.py
Salida: resultados_flujo_maximo.csv y resumen en consola.

Los contadores de Dinic cuentan cada inspección de una arista residual tanto en
BFS como en DFS del flujo bloqueante. Push-Relabel cuenta operaciones de push,
reetiquetados locales, llamadas a relabel global, gaps y aumentos positivos de
altura (incluyendo cambios por global relabel y gap).
"""

from collections import deque
import csv
import random
import statistics
import time



# ----------------------------- Generadores -----------------------------

def add_edge(edges, u, v, cap):
    edges.append((u, v, int(cap)))


def staircase(k):
    """Escaleras bipartitas de la conferencia 13, §12.

    Se agregan escaleras de longitudes 1, 2, ..., k. La fuente conecta a cada
    x en el orden xs[1:] + xs[:1] de cada bloque (x_1 al final), y los vecinos
    de cada x se insertan primero como y_(i-1), luego y_i, para i > 0.
    Todas las capacidades son 1.
    """
    m = k * (k + 1) // 2
    s, t = 0, 2 * m + 1
    X = [1 + i for i in range(m)]
    Y = [1 + m + i for i in range(m)]
    edges = []

    # Orden de las aristas desde s, respetando la construcción de la conferencia.
    source_order = []
    base = 0
    xy = []
    for length in range(1, k + 1):
        xs = list(range(base, base + length))
        source_order.extend(xs[1:] + xs[:1])
        for i in range(length):
            if i > 0:
                xy.append((base + i, base + i - 1))
            xy.append((base + i, base + i))
        base += length

    for x in source_order:
        add_edge(edges, s, X[x], 1)
    for x, y in xy:
        add_edge(edges, X[x], Y[y], 1)
    for y in range(m):
        add_edge(edges, Y[y], t, 1)
    return 2 * m + 2, edges, s, t, f"k={k}"



def funnel(n, rng):
    """Embudo según el capítulo 14, §11.

    Se genera un grafo dirigido aleatorio con 4n aristas de capacidad 1..100,
    sin aristas que entren en s ni salgan de t; luego se añaden n//4 aristas
    de gran capacidad desde s y cinco aristas hacia t. El sumidero queda limitado
    por pocas aristas, como en la familia de la conferencia.
    """
    s, t = 0, n - 1
    edges = [(*rng.sample(range(n), 2), rng.randint(1, 100))
             for _ in range(4 * n)]
    edges = [(u, v, c) for u, v, c in edges if v != s and u != t]
    for v in rng.sample(range(1, n - 1), n // 4):
        add_edge(edges, s, v, 100)
    for u in rng.sample(range(1, n - 1), 5):
        add_edge(edges, u, t, rng.randint(1, 100))
    return n, edges, s, t, f"V={n}, random base 4V, source arcs V//4, sink arcs 5"


def layered(layers, width=6, probability=0.35, seed=0):
    """Red aleatoria en capas: s, capas intermedias y t.

    Se permiten aristas entre capas consecutivas; capacidades enteras aleatorias
    de 1 a 5. La semilla por instancia se fija para reproducibilidad.
    """
    rng = random.Random(seed)
    s = 0
    n = layers * width
    nodes = [[1 + layer * width + j for j in range(width)] for layer in range(layers)]
    t = n + 1
    edges = []
    for v in nodes[0]:
        add_edge(edges, s, v, rng.randint(1, 5))
    for layer in range(layers - 1):
        for u in nodes[layer]:
            for v in nodes[layer + 1]:
                if rng.random() < probability:
                    add_edge(edges, u, v, rng.randint(1, 5))
    for v in nodes[-1]:
        add_edge(edges, v, t, rng.randint(1, 5))
    return n + 2, edges, s, t, f"layers={layers}, width={width}, p={probability}, seed={seed}"


# ------------------------------ Dinic -------------------------------

class Dinic:
    def __init__(self, n, edges):
        self.n = n
        self.adj = [[] for _ in range(n)]
        self.to, self.cap = [], []
        for u, v, c in edges:
            self._add(u, v, c)
        self.examined = 0
        self.phases = 0


    def _add(self, u, v, c):
        self.adj[u].append(len(self.to))
        self.to.append(v); self.cap.append(c)
        self.adj[v].append(len(self.to))
        self.to.append(u); self.cap.append(0)

    def bfs(self, s, t):
        level = [-1] * self.n
        level[s] = 0
        q = deque([s])
        while q:
            u = q.popleft()
            for e in self.adj[u]:
                self.examined += 1
                v = self.to[e]
                if self.cap[e] > 0 and level[v] < 0:
                    level[v] = level[u] + 1
                    q.append(v)
        return level

    def dfs(self, u, t, pushed, level, ptr):
        if pushed == 0 or u == t:
            return pushed
        while ptr[u] < len(self.adj[u]):
            e = self.adj[u][ptr[u]]
            self.examined += 1
            v = self.to[e]
            if self.cap[e] > 0 and level[v] == level[u] + 1:
                tr = self.dfs(v, t, min(pushed, self.cap[e]), level, ptr)
                if tr:
                    self.cap[e] -= tr
                    self.cap[e ^ 1] += tr
                    return tr
            ptr[u] += 1
        return 0

    def run(self, s, t):
        flow = 0
        while True:
            level = self.bfs(s, t)
            if level[t] < 0:
                break
            self.phases += 1
            ptr = [0] * self.n
            while True:
                pushed = self.dfs(s, t, 10**30, level, ptr)
                if not pushed:
                    break
                flow += pushed
        return flow

    def residual_reachable(self, source):
        seen = [False] * self.n
        seen[source] = True
        q = deque([source])
        while q:
            u = q.popleft()
            for e in self.adj[u]:
                v = self.to[e]
                if self.cap[e] > 0 and not seen[v]:
                    seen[v] = True
                    q.append(v)
        return seen


# ---------------- Push-Relabel FIFO: global relabel + gap ----------------

class PushRelabelFIFO:
    def __init__(self, n, edges):
        self.n = n
        self.adj = [[] for _ in range(n)]
        self.to, self.cap = [], []
        for u, v, c in edges:
            self._add(u, v, c)
        self.stats = {
            "pushes": 0,
            "initial_source_pushes": 0,
            "local_relabels": 0,
            "global_relabels": 0,
            "gap_events": 0,
            "gap_vertices_raised": 0,
            "height_increase_total": 0,
        }

    def _add(self, u, v, c):
        self.adj[u].append(len(self.to)); self.to.append(v); self.cap.append(c)
        self.adj[v].append(len(self.to)); self.to.append(u); self.cap.append(0)

    def run(self, s, t):
        n, to, cap, adj = self.n, self.to, self.cap, self.adj
        h = [0] * n
        excess = [0] * n
        current = [0] * n
        h[s] = n
        height_count = [0] * (2 * n + 2)
        # Los conteos de altura incluyen todos los vertices salvo la fuente.
        height_count[0] = n - 1
        queue = deque()
        in_queue = [False] * n

        def enqueue(v):
            if v not in (s, t) and excess[v] > 0 and not in_queue[v]:
                queue.append(v); in_queue[v] = True

        def change_height(v, new_h):
            old = h[v]
            if v != s:
                height_count[old] -= 1
                height_count[new_h] += 1
            h[v] = new_h
            self.stats["height_increase_total"] += max(0, new_h - old)
            current[v] = 0

        def push(u, e, delta):
            v = to[e]
            cap[e] -= delta; cap[e ^ 1] += delta
            excess[u] -= delta; excess[v] += delta
            self.stats["pushes"] += 1
            enqueue(v)

        def global_relabel():
            # Distancias residuales hacia t: BFS hacia atras desde t.
            new_h = [None] * n
            new_h[t] = 0
            q = deque([t])
            while q:
                v = q.popleft()
                for e in adj[v]:
                    u = to[e]  # buscamos u -> v residual usando la gemela e^1
                    if cap[e ^ 1] > 0 and new_h[u] is None:
                        new_h[u] = new_h[v] + 1
                        q.append(u)
            # Los no alcanzables a t se etiquetan desde s, usando residual hacia s.
            new_h[s] = n
            q = deque([s])
            seen_s = {s}
            dist_s = {s: 0}
            while q:
                v = q.popleft()
                for e in adj[v]:
                    u = to[e]
                    if cap[e ^ 1] > 0 and u not in seen_s:
                        seen_s.add(u); dist_s[u] = dist_s[v] + 1
                        q.append(u)
            for v in range(n):
                if v in (s, t):
                    continue
                if new_h[v] is None:
                    new_h[v] = n + dist_s.get(v, n-1)
            # Cambios y conteos. Se reinicia la cola de activos de forma segura.
            for v in range(n):
                if v not in (s, t):
                    # El relabel global del capítulo no disminuye alturas.
                    assert new_h[v] >= h[v], (v, h[v], new_h[v])
                    change_height(v, new_h[v])
            queue.clear(); in_queue[:] = [False] * n
            for v in range(n):
                enqueue(v)
            self.stats["global_relabels"] += 1

        # Preflujo inicial: saturar todas las aristas que salen de s.
        for e in adj[s]:
            v = to[e]
            delta = cap[e]
            if delta <= 0:
                continue
            cap[e] -= delta; cap[e ^ 1] += delta
            excess[s] -= delta; excess[v] += delta
            self.stats["initial_source_pushes"] += 1
            enqueue(v)

        # Relabel global inicial.
        global_relabel()
        relabel_since_global = 0

        while queue:
            u = queue.popleft(); in_queue[u] = False
            if excess[u] <= 0:
                continue
            while excess[u] > 0:
                if current[u] >= len(adj[u]):
                    old_h = h[u]
                    min_h = min(h[to[e]] for e in adj[u] if cap[e] > 0)
                    new_h = min_h + 1
                    change_height(u, new_h)
                    height_count[new_h] += 0  # claridad: change_height actualiza el conteo
                    self.stats["local_relabels"] += 1
                    relabel_since_global += 1
                    # Gap: si desaparece una altura menor que n, subir los vértices
                    # entre esa altura y n a n+1.
                    if old_h < n and height_count[old_h] == 0:
                        raised = 0
                        for v in range(n):
                            if v not in (s, t) and old_h < h[v] < n:
                                change_height(v, n + 1)
                                raised += 1
                        if raised:
                            self.stats["gap_events"] += 1
                            self.stats["gap_vertices_raised"] += raised
                    continue
                e = adj[u][current[u]]
                v = to[e]
                if cap[e] > 0 and h[u] == h[v] + 1:
                    delta = min(excess[u], cap[e])
                    was_active = excess[v] > 0
                    push(u, e, delta)
                    # Se contabiliza un push aunque v ya estuviera activo; la cola no duplica.
                else:
                    current[u] += 1
            if relabel_since_global >= n:
                global_relabel()
                relabel_since_global = 0

        return excess[t]

    def residual_reachable(self, source):
        seen = [False] * self.n
        seen[source] = True
        q = deque([source])
        while q:
            u = q.popleft()
            for e in self.adj[u]:
                v = self.to[e]
                if self.cap[e] > 0 and not seen[v]:
                    seen[v] = True
                    q.append(v)
        return seen


# ----------------------- Validacion y medicion -----------------------


def timed_run(algorithm_factory, n, edges, s, t, repeats=3):
    times = []
    last_flow = None
    last_stats = None
    for _ in range(repeats):
        alg = algorithm_factory(n, edges)
        start = time.perf_counter()
        flow = alg.run(s, t)
        elapsed = (time.perf_counter() - start) * 1000.0
        # Certificado max-flow/min-cut: el corte residual de s debe tener
        # capacidad igual al flujo calculado. Se verifica fuera del cronometro.
        reachable = alg.residual_reachable(s)
        cut_capacity = sum(c for u, v, c in edges if reachable[u] and not reachable[v])
        if cut_capacity != flow:
            raise AssertionError(f"Certificado min-cut invalido: flujo={flow}, corte={cut_capacity}")
        times.append(elapsed)
        last_flow = flow
        if isinstance(alg, Dinic):
            last_stats = {"dinic_phases": alg.phases, "dinic_examined_edges": alg.examined}
        else:
            last_stats = dict(alg.stats)
    return statistics.median(times), last_flow, last_stats


def run_benchmark():
    # Tamaños moderados, para que se ejecuten rápidamente en un portátil.
    instances = []
    for k in (3, 5, 7, 9, 11):
        instances.append(("escalera", *staircase(k)))
    rng_funnel = random.Random(4)  # misma semilla que la familia del capítulo 14, §11
    for n in (50, 100, 150, 200, 300):
        instances.append(("embudo", *funnel(n, rng_funnel)))
    for layers, seed in zip((3, 4, 5, 6, 7), (101, 202, 303, 404, 505)):
        instances.append(("aleatoria_capas", *layered(layers, width=6, probability=0.35, seed=seed)))

    rows = []
    repeats = 3
    for family, n, edges, s, t, description in instances:
        d_ms, d_flow, d_stats = timed_run(Dinic, n, edges, s, t, repeats)
        p_ms, p_flow, p_stats = timed_run(PushRelabelFIFO, n, edges, s, t, repeats)
        if d_flow != p_flow:
            raise AssertionError(f"Flujos no coinciden ({family}, {description}): Dinic={d_flow}, PR={p_flow}")
        row = {
            "family": family, "description": description, "V": n, "E_original": len(edges),
            "max_flow": d_flow, "dinic_phases": d_stats["dinic_phases"],
            "dinic_edges_examined": d_stats["dinic_examined_edges"],
            "pr_pushes_during_discharge": p_stats["pushes"],
            "pr_initial_source_pushes": p_stats["initial_source_pushes"],
            "pr_pushes_total": p_stats["pushes"] + p_stats["initial_source_pushes"],
            "pr_local_relabels": p_stats["local_relabels"],
            "pr_global_relabels": p_stats["global_relabels"], "pr_gap_events": p_stats["gap_events"],
            "pr_gap_vertices_raised": p_stats["gap_vertices_raised"],
            "pr_height_increase_total": p_stats["height_increase_total"],
            "dinic_ms_median": round(d_ms, 6), "pr_ms_median": round(p_ms, 6),
            "pr_relabels_total_including_global": p_stats["local_relabels"] + p_stats["global_relabels"],
        }
        rows.append(row)
        print("\n", family, description)
        print(f"V={n}, E={len(edges)}, flujo_maximo={d_flow}")
        print(f"Dinic: fases={row['dinic_phases']}, aristas examinadas={row['dinic_edges_examined']}, mediana={d_ms:.6f} ms")
        print(f"Push-Relabel: pushes (descarga)={row['pr_pushes_during_discharge']}, pushes iniciales={row['pr_initial_source_pushes']}, relabel locales={row['pr_local_relabels']}, "
              f"globales={row['pr_global_relabels']}, gaps={row['pr_gap_events']}, "
              f"vertices gap={row['pr_gap_vertices_raised']}, incremento alturas={row['pr_height_increase_total']}, "
              f"mediana={p_ms:.6f} ms")

    filename = "resultados_flujo_maximo.csv"
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader(); writer.writerows(rows)
    print(f"\nCSV guardado en: {filename}")
    print("\nTodos los valores de flujo coinciden entre Dinic y Push-Relabel.")



if __name__ == "__main__":
    run_benchmark()
