import math
import random
import statistics
import time
from collections import deque


class DinicRed:
    def __init__(self, n):
        self.n = n
        self.adj = [[] for _ in range(n)]
        self.dst = []
        self.cap = []

    def add_edge(self, u, v, c):
        self.adj[u].append(len(self.dst))
        self.dst.append(v)
        self.cap.append(c)
        self.adj[v].append(len(self.dst))
        self.dst.append(u)
        self.cap.append(0)


def dinic(n, edges, s, t):
    R = DinicRed(n)
    for u, v, c in edges:
        R.add_edge(u, v, c)

    flow = 0
    phases = 0
    examined = 0

    while True:
        level = [-1] * n
        level[s] = 0
        q = deque([s])
        while q:
            u = q.popleft()
            for k in R.adj[u]:
                examined += 1
                v = R.dst[k]
                if R.cap[k] > 0 and level[v] < 0:
                    level[v] = level[u] + 1
                    q.append(v)
        if level[t] < 0:
            break
        phases += 1

        current = [0] * n

        def block(u, amount):
            nonlocal flow, examined
            if u == t:
                return amount
            while current[u] < len(R.adj[u]):
                k = R.adj[u][current[u]]
                examined += 1
                v = R.dst[k]
                if R.cap[k] > 0 and level[v] == level[u] + 1:
                    pushed = block(v, min(amount, R.cap[k]))
                    if pushed:
                        R.cap[k] -= pushed
                        R.cap[k ^ 1] += pushed
                        return pushed
                current[u] += 1
            return 0

        while True:
            pushed = block(s, math.inf)
            if pushed == 0:
                break
            flow += pushed

    return {
        "flow": flow,
        "phases": phases,
        "examined": examined,
    }


class PushRelabelRed:
    def __init__(self, n):
        self.n = n
        self.adj = [[] for _ in range(n)]
        self.dst = []
        self.cap = []

    def add_edge(self, u, v, c):
        self.adj[u].append(len(self.dst))
        self.dst.append(v)
        self.cap.append(c)
        self.adj[v].append(len(self.dst))
        self.dst.append(u)
        self.cap.append(0)


def push_relabel_fifo(n, edges, s, t, global_every=None, gap=False):
    R = PushRelabelRed(n)
    for u, v, c in edges:
        R.add_edge(u, v, c)

    h = [0] * n
    excess = [0] * n
    current = [0] * n
    h[s] = n
    queued = [False] * n
    queue = deque()
    pushes = 0
    height_rises = 0
    local_relabels = 0
    globals = 0
    gaps = 0
    since_global = 0

    def enqueue(u):
        if u != s and u != t and excess[u] > 0 and not queued[u]:
            queue.append(u)
            queued[u] = True

    def push(u, k, amount):
        nonlocal pushes
        v = R.dst[k]
        R.cap[k] -= amount
        R.cap[k ^ 1] += amount
        excess[u] -= amount
        excess[v] += amount
        pushes += 1
        if v != s and v != t:
            enqueue(v)

    for k in R.adj[s]:
        amount = R.cap[k]

        if amount:
            v = R.dst[k]

            R.cap[k] -= amount
            R.cap[k ^ 1] += amount

            excess[v] += amount

            pushes += 1
            enqueue(v)

    def relabel_global():
        nonlocal height_rises, globals
        new_height = [None] * n
        new_height[t] = 0
        q = deque([t])
        while q:
            v = q.popleft()
            for k in R.adj[v]:
                u = R.dst[k]
                if R.cap[k ^ 1] > 0 and new_height[u] is None:
                    new_height[u] = new_height[v] + 1
                    q.append(u)
        new_height[s] = n
        q = deque([s])
        while q:
            v = q.popleft()
            for k in R.adj[v]:
                u = R.dst[k]
                if R.cap[k ^ 1] > 0 and new_height[u] is None:
                    new_height[u] = new_height[v] + 1
                    q.append(u)
        for u in range(n):
            if u in (s, t):
                continue
            candidate = new_height[u] if new_height[u] is not None else 2 * n - 1
            if candidate > h[u]:
                h[u] = candidate
                current[u] = 0
                height_rises += 1
                if excess[u] > 0:
                    enqueue(u)
        globals += 1

    if global_every is not None:
        relabel_global()

    while queue:
        u = queue.popleft()
        queued[u] = False
        if excess[u] == 0:
            continue

        while excess[u] > 0:
            if current[u] == len(R.adj[u]):
                residual = [h[R.dst[k]] for k in R.adj[u] if R.cap[k] > 0]
                if not residual:
                    break
                old = h[u]
                h[u] = 1 + min(residual)
                if h[u] > old:
                    height_rises += 1
                    local_relabels += 1
                    since_global += 1
                    current[u] = 0

                    height_count = [0] * (2 * n)
                    for v in range(n):
                        if v != s:
                            height_count[h[v]] += 1
                    gap_height = None
                    for k in range(old, n):
                        if height_count[k] == 0:
                            gap_height = k
                            break
                    if gap and gap_height is not None:
                        for v in range(n):
                            if v not in (s, t) and gap_height < h[v] < n:
                                h[v] = n + 1
                                current[v] = 0
                                height_rises += 1
                                gaps += 1
                                if excess[v] > 0:
                                    enqueue(v)
                    if global_every is not None and since_global >= global_every:
                        relabel_global()
                        since_global = 0
                break

            k = R.adj[u][current[u]]
            v = R.dst[k]
            if R.cap[k] > 0 and h[u] == h[v] + 1:
                amount = min(excess[u], R.cap[k])
                push(u, k, amount)
            else:
                current[u] += 1

        if excess[u] > 0:
            enqueue(u)

    return {
        "flow": excess[t],
        "pushes": pushes,
        "height_rises": height_rises,
        "local_relabels": local_relabels,
        "globals": globals,
        "gap_moves": gaps,
    }


def bipartite_red(k):
    left = 0
    right = 0
    edges_xy = []
    source_order = []
    for m in range(1, k + 1):
        xs = list(range(left, left + m))
        source_order += xs[1:] + xs[:1]
        for i in range(m):
            if i > 0:
                edges_xy.append((left + i, right + i - 1))
            edges_xy.append((left + i, right + i))
        left += m
        right += m
    n = left + right + 2
    s = 0
    t = n - 1
    edges = [(s, 1 + x, 1) for x in source_order]
    edges += [(1 + x, 1 + left + y, 1) for x, y in edges_xy]
    edges += [(1 + left + y, t, 1) for y in range(right)]
    return n, edges, s, t


def funnel(n, rng):
    edges = []
    # Random backbone; source and sink bottlenecks dominate.
    for u in range(n):
        if u == n - 1:
            continue
        for v in range(u + 1, n):
            if u != 0 and v != n - 1 and rng.random() < 0.02:
                edges.append((u, v, rng.randint(1, 100)))
    source_targets = rng.sample(range(1, n - 1), max(1, n // 4))
    for v in source_targets:
        edges.append((0, v, 100))
    sink_targets = rng.sample(range(1, n - 1), 5)
    for u in sink_targets:
        edges.append((u, n - 1, rng.randint(1, 100)))
    # Remove accidental antiparallel and ensure a dense enough envelope.
    return n, edges, 0, n - 1


def random_layered(width, seed):
    rng = random.Random(seed)
    layer_count = 5
    n = 2 + layer_count * width
    s = 0
    t = n - 1
    edges = []
    for i in range(width):
        edges.append((s, 1 + i, rng.randint(5, 20)))
    for layer in range(layer_count - 1):
        left = 1 + layer * width
        right = 1 + (layer + 1) * width
        for u in range(left, left + width):
            for v in range(right, right + width):
                if rng.random() < 0.28:
                    edges.append((u, v, rng.randint(1, 15)))
    last = 1 + (layer_count - 1) * width
    for u in range(last, last + width):
        edges.append((u, t, rng.randint(5, 20)))
    return n, edges, s, t


def run_benchmark(factory, repetitions=10, warmups=1):
    """
    Ejecuta ambos algoritmos sobre una misma instancia.

    - Genera la red una sola vez.
    - Realiza ejecuciones de calentamiento no contabilizadas.
    - Mide cada algoritmo 'repetitions' veces.
    - Alterna el orden de ejecución para reducir sesgos.
    - Comprueba que los flujos y contadores sean deterministas.
    - Devuelve los contadores y la mediana de los tiempos.
    """

    if repetitions < 1:
        raise ValueError("repetitions debe ser al menos 1")
    if warmups < 0:
        raise ValueError("warmups no puede ser negativo")

    # Generar una única instancia para todas las ejecuciones.
    n, edges, s, t = factory(0)

    def execute_dinic():
        start = time.perf_counter_ns()
        result = dinic(n, edges, s, t)
        elapsed = (time.perf_counter_ns() - start) / 1e9
        return result, elapsed

    def execute_fifo():
        start = time.perf_counter_ns()
        result = push_relabel_fifo(
            n,
            edges,
            s,
            t,
            global_every=n,
            gap=True
        )
        elapsed = (time.perf_counter_ns() - start) / 1e9
        return result, elapsed

    def check_flows(dinic_result, fifo_result):
        if dinic_result["flow"] != fifo_result["flow"]:
            raise AssertionError(
                f"Los algoritmos discrepan: "
                f"Dinic={dinic_result['flow']}, "
                f"FIFO={fifo_result['flow']}"
            )

    # --------------------------------------------------
    # 1. Calentamiento: no se contabiliza ningún tiempo.
    # --------------------------------------------------

    for _ in range(warmups):
        d_result, _ = execute_dinic()
        p_result, _ = execute_fifo()
        check_flows(d_result, p_result)

    # --------------------------------------------------
    # 2. Ejecuciones medidas.
    # --------------------------------------------------

    dinic_results = []
    fifo_results = []

    for repetition in range(repetitions):

        if repetition % 2 == 0:
            # Rondas pares: Dinic primero.
            d_result, d_time = execute_dinic()
            p_result, p_time = execute_fifo()
        else:
            # Rondas impares: FIFO primero.
            p_result, p_time = execute_fifo()
            d_result, d_time = execute_dinic()

        check_flows(d_result, p_result)

        d_result["seconds"] = d_time
        p_result["seconds"] = p_time

        dinic_results.append(d_result)
        fifo_results.append(p_result)

    # --------------------------------------------------
    # 3. Comprobar que los contadores sean deterministas.
    # --------------------------------------------------

    def check_counters(results, fields, algorithm):
        reference = tuple(results[0][field] for field in fields)

        for i, result in enumerate(results[1:], start=2):
            current = tuple(result[field] for field in fields)

            if current != reference:
                raise AssertionError(
                    f"Contadores inconsistentes en {algorithm}, "
                    f"ejecución {i}: {current} != {reference}"
                )

    check_counters(
        dinic_results,
        ("flow", "phases", "examined"),
        "Dinic"
    )

    check_counters(
        fifo_results,
        (
            "flow",
            "pushes",
            "height_rises",
            "local_relabels",
            "globals",
            "gap_moves"
        ),
        "Push-relabel FIFO"
    )

    # --------------------------------------------------
    # 4. Construir resultados resumen.
    # --------------------------------------------------

    dinic_summary = dict(dinic_results[0])
    dinic_summary["seconds"] = statistics.median(
        result["seconds"] for result in dinic_results
    )

    fifo_summary = dict(fifo_results[0])
    fifo_summary["seconds"] = statistics.median(
        result["seconds"] for result in fifo_results
    )

    # Metadatos de la medición.
    for summary in (dinic_summary, fifo_summary):
        summary["n"] = n
        summary["e"] = len(edges)
        summary["runs"] = repetitions
        summary["warmups"] = warmups

    return dinic_summary, fifo_summary


def print_family(name, cases, bound_kind):
    print(name)
    print("V  E  algoritmo        fases  aristas/ops  altura-subidas  ms  flujo")
    for n, factory in cases:
        dinic_result, pr_result = run_benchmark(
        factory,
        repetitions=10,
        warmups=1
    )
        print(
            f"{n:2} {dinic_result['e']:4} Dinic"
            f"          {dinic_result['phases']:5}"
            f" {dinic_result['examined']:12}"
            f" {'-':>14} {dinic_result['seconds'] * 1000:8.2f}"
            f" {dinic_result['flow']:5}"
        )
        print(
            f"{n:2} {pr_result['e']:4} FIFO+G/G"
            f"       {'-':>5} {pr_result['pushes']:12}"
            f" {pr_result['height_rises']:>14}"
            f" {pr_result['seconds'] * 1000:8.2f} {pr_result['flow']:5}"
        )


if __name__ == "__main__":
    staircase_cases = []
    for k in (2, 4, 8, 12, 16, 24):
        n, edges, s, t = bipartite_red(k)
        staircase_cases.append((n, lambda seed, n=n, edges=edges, s=s, t=t:
                               (n, edges, s, t)))

    funnel_cases = []
    for n in (50, 100, 200, 300, 500):
        funnel_cases.append((n, lambda seed, n=n:
                             funnel(n, random.Random(1000 + seed * 1000 + n))))

    layered_cases = []
    for width in (5, 8, 12, 16, 20):
        n = 2 + 5 * width
        layered_cases.append((n, lambda seed, width=width:
                              random_layered(width, 2000 + seed * 100 + width)))

    print_family("ESCALERAS BIPARTITAS", staircase_cases, "unitaria")
    print_family("EMBUDO", funnel_cases, "general")
    print_family("REDES ALEATORIAS EN CAPAS", layered_cases, "general")
