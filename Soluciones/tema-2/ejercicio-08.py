"""
ejercicio-08: Dinic y push-relabel FIFO (relabel global + gap) sobre tres familias.

Se implementan los dos algoritmos con contadores:
    Dinic:         fases y aristas examinadas.
    Push-relabel:  empujes (saturantes y no saturantes) y subidas de altura.
Se corren sobre
    1. escaleras bipartitas (red unitaria, emparejamiento máximo),
    2. el embudo (s inyecta mucho más de lo que cabe hacia t),
    3. redes en capas al azar,
con al menos cinco tamaños por familia. Cada resultado se verifica con un
certificado (flujo factible + corte de igual capacidad), y los dos algoritmos
se comparan además contra la fuerza bruta en redes pequeñas.

Ejecución: python3 ejercicio-08.py
Documentación asociada: ejercicio-08.md
"""

import itertools
import math
import os
import random
import time
from collections import deque


# ---------------------------------------------------------------------------
# Red residual: la arista k y su inversa k ^ 1 forman un par
# ---------------------------------------------------------------------------

class Red:
    def __init__(self, n):
        self.n = n
        self.ady = [[] for _ in range(n)]      # aristas que salen de cada vértice
        self.dst, self.cap = [], []            # destino y capacidad residual

    def arista(self, u, v, c):
        for a, b, x in ((u, v, c), (v, u, 0)):
            self.ady[a].append(len(self.dst))
            self.dst.append(b)
            self.cap.append(x)


def red_de(n, aristas):
    R = Red(n)
    for u, v, c in aristas:
        R.arista(u, v, c)
    return R


# ---------------------------------------------------------------------------
# Dinic con contadores (fases y aristas examinadas)
# ---------------------------------------------------------------------------

def dinic(R, s, t):
    """
    Devuelve (valor, estadisticas). Una fase = una BFS de niveles + un flujo
    bloqueante con puntero de arista actual. 'examinadas' cuenta cada vez que
    se mira una arista, ya sea en la BFS o en la búsqueda del bloqueante.
    """
    n, dst, cap, ady = R.n, R.dst, R.cap, R.ady
    est = {"fases": 0, "examinadas": 0, "examinadas_bfs": 0, "aumentos": 0}
    total = 0
    while True:
        nivel = [-1] * n
        nivel[s] = 0
        cola = deque([s])
        while cola:
            u = cola.popleft()
            for k in ady[u]:
                est["examinadas"] += 1
                est["examinadas_bfs"] += 1
                if cap[k] > 0 and nivel[dst[k]] < 0:
                    nivel[dst[k]] = nivel[u] + 1
                    cola.append(dst[k])
        if nivel[t] < 0:
            return total, est
        est["fases"] += 1
        it = [0] * n                      # puntero de arista actual
        camino = []                       # aristas del camino actual desde s
        u = s
        while True:
            if u == t:                    # aumentar por el camino
                x = min(cap[k] for k in camino)
                for k in camino:
                    cap[k] -= x
                    cap[k ^ 1] += x
                total += x
                est["aumentos"] += 1
                camino, u = [], s         # los punteros se quedan donde estaban
                continue
            avanzo = False
            while it[u] < len(ady[u]):
                k = ady[u][it[u]]
                est["examinadas"] += 1
                if cap[k] > 0 and nivel[dst[k]] == nivel[u] + 1:
                    camino.append(k)
                    u = dst[k]
                    avanzo = True
                    break
                it[u] += 1                # k no sirve más en esta fase
            if avanzo:
                continue
            if u == s:                    # s sin aristas útiles: fin de la fase
                break
            k = camino.pop()              # callejón sin salida: retroceder
            u = dst[k ^ 1]
            it[u] += 1


# ---------------------------------------------------------------------------
# Push-relabel FIFO con relabel global y gap
# ---------------------------------------------------------------------------

def invariante(R, h):
    for u in range(R.n):
        for k in R.ady[u]:
            if R.cap[k] > 0:
                assert h[u] <= h[R.dst[k]] + 1, f"arista residual ({u}, {R.dst[k]})"


def fifo(R, s, t, gap=True, global_cada=1, vigilar=False):
    """
    Cola FIFO de activos, descarga con arista actual, relabel global cada
    'global_cada'·V reetiquetados (y al empezar) y gap. Devuelve (valor, stats).
    Con vigilar=True comprueba el invariante h(u) <= h(v) + 1 en cada paso.
    """
    n, dst, cap, ady = R.n, R.dst, R.cap, R.ady
    h, e, actual = [0] * n, [0] * n, [0] * n
    h[s] = n
    en_altura = [0] * (2 * n + 1)         # vértices distintos de s con altura k < n
    en_altura[0] = n - 1
    cola, en_cola = deque(), [False] * n
    est = {"saturante": 0, "no_saturante": 0, "reetiquetar": 0, "subidas_global": 0,
           "subidas_gap": 0, "altura_total": 0, "avances": 0, "globales": 0,
           "examinadas_global": 0, "examinadas_min": 0, "huecos": 0}

    def activar(v):
        if v != s and v != t and e[v] > 0 and not en_cola[v]:
            cola.append(v)
            en_cola[v] = True

    def subir(v, nueva, motivo):
        assert nueva > h[v]
        est["altura_total"] += nueva - h[v]
        est[motivo] += 1
        if h[v] < n:
            en_altura[h[v]] -= 1
        h[v] = nueva
        if nueva < n:
            en_altura[nueva] += 1
        actual[v] = 0                     # el puntero vuelve al principio

    def empujar(u, k, d, contar=True):
        v = dst[k]
        cap[k] -= d
        cap[k ^ 1] += d
        e[u] -= d
        e[v] += d
        if contar:
            est["saturante" if cap[k] == 0 else "no_saturante"] += 1
        activar(v)

    def relabel_global():                 # h(v) = distancia residual a t, o a s más n
        nueva = [None] * n
        for raiz, base in ((t, 0), (s, n)):
            nueva[raiz] = base
            q = deque([raiz])
            while q:
                v = q.popleft()
                for k in ady[v]:
                    est["examinadas_global"] += 1
                    u = dst[k]            # la arista residual es u -> v: k ^ 1
                    if cap[k ^ 1] > 0 and nueva[u] is None:
                        nueva[u] = nueva[v] + 1
                        q.append(u)
        for v in range(n):
            if v in (s, t):
                continue
            objetivo = nueva[v] if nueva[v] is not None else 2 * n - 1
            assert objetivo >= h[v]       # el relabel global nunca baja alturas
            if objetivo > h[v]:
                subir(v, objetivo, "subidas_global")
        est["globales"] += 1

    for k in ady[s]:                      # saturar todo lo que sale de s
        if cap[k] > 0:
            empujar(s, k, cap[k], contar=False)   # los empujes iniciales no se cuentan
    if global_cada:
        relabel_global()
    desde_global = 0
    while cola:
        u = cola.popleft()
        en_cola[u] = False
        while e[u] > 0:
            if vigilar:
                invariante(R, h)
            if actual[u] == len(ady[u]):                  # sin aristas admisibles
                viejo = h[u]
                nueva = 1 + min(h[dst[k]] for k in ady[u] if cap[k] > 0)
                est["examinadas_min"] += len(ady[u])      # recorrer la lista para el mínimo
                subir(u, nueva, "reetiquetar")
                desde_global += 1
                if gap and viejo < n and en_altura[viejo] == 0:    # el hueco
                    est["huecos"] += 1
                    for w in range(n):
                        if w != s and viejo < h[w] < n:
                            subir(w, n + 1, "subidas_gap")
                activar(u)                                # vuelve al final de la cola
                break
            k = ady[u][actual[u]]
            if cap[k] > 0 and h[u] == h[dst[k]] + 1:
                empujar(u, k, min(e[u], cap[k]))
            else:
                actual[u] += 1
                est["avances"] += 1
        if global_cada and desde_global >= global_cada * n:
            relabel_global()
            desde_global = 0
    if vigilar:
        invariante(R, h)
    est["subidas"] = est["reetiquetar"] + est["subidas_global"] + est["subidas_gap"]
    est["empujes"] = est["saturante"] + est["no_saturante"]
    # trabajo total: todo lo que cuesta tiempo (empujes, subidas, recorridos de listas,
    # búsquedas del relabel global y el barrido de V vértices por cada hueco del gap)
    est["trabajo"] = (est["empujes"] + est["subidas"] + est["avances"] + est["examinadas_min"]
                      + est["examinadas_global"] + est["huecos"] * n)
    return e[t], est


# ---------------------------------------------------------------------------
# Oráculos: certificado de optimalidad y fuerza bruta
# ---------------------------------------------------------------------------

def certificado(R, aristas, s, t, valor):
    """
    Comprueba que lo que quedó en R es un flujo factible de valor 'valor' y que
    existe un corte (S, T) con s en S y t en T cuya capacidad es 'valor'.
    Por la dualidad débil (|f| <= c(S, T)), eso prueba que el flujo es máximo.
    """
    n = R.n
    neto = [0] * n
    for i, (u, v, c) in enumerate(aristas):
        f = R.cap[2 * i + 1]                   # lo que tiene la inversa es el flujo
        assert 0 <= f <= c and R.cap[2 * i] == c - f
        neto[u] -= f
        neto[v] += f
    assert all(neto[v] == 0 for v in range(n) if v not in (s, t)), "no conserva"
    assert neto[t] == valor == -neto[s]
    llega = [False] * n                        # vértices que llegan a t en la residual
    llega[t] = True
    cola = deque([t])
    while cola:
        w = cola.popleft()
        for k in R.ady[w]:
            u = R.dst[k]
            if R.cap[k ^ 1] > 0 and not llega[u]:   # residual u -> w
                llega[u] = True
                cola.append(u)
    assert not llega[s], "hay camino de aumento"
    corte = sum(c for u, v, c in aristas if not llega[u] and llega[v])
    assert corte == valor, (corte, valor)
    return True


def corte_minimo_bruto(n, aristas, s, t):
    otros = [v for v in range(n) if v not in (s, t)]
    return min(sum(c for u, v, c in aristas if u in S and v not in S)
               for k in range(len(otros) + 1)
               for S in ({s, *X} for X in itertools.combinations(otros, k)))


# ---------------------------------------------------------------------------
# Las tres familias
# ---------------------------------------------------------------------------

def escalera_bipartita(k):
    """
    k escaleras de largos 1..k: x_i vecino de y_i y (i > 1) de y_{i-1}, que va
    primero en su lista; x_1 va último en la lista de s. Red unitaria con
    V = k^2 + k + 2 vértices y E = 2k^2 + k aristas, todas de capacidad 1.
    """
    aristas_xy, orden_s, base = [], [], 0
    for m in range(1, k + 1):
        xs = list(range(base, base + m))
        orden_s += xs[1:] + xs[:1]
        for i in range(m):
            if i > 0:
                aristas_xy.append((base + i, base + i - 1))
            aristas_xy.append((base + i, base + i))
        base += m
    L = R = base
    n = L + R + 2
    A = [(0, 1 + x, 1) for x in orden_s]
    A += [(1 + x, 1 + L + y, 1) for x, y in aristas_xy]
    A += [(1 + L + y, n - 1, 1) for y in range(R)]
    return n, A


def aleatoria(n, m, cmax, rng):
    return [(*rng.sample(range(n), 2), rng.randint(1, cmax)) for _ in range(m)]


def embudo(n, rng):
    """4n aristas al azar (capacidad hasta 100); s inyecta por n/4 aristas de 100
    y solo 5 aristas llegan a t."""
    A = [(u, v, c) for u, v, c in aleatoria(n, 4 * n, 100, rng) if v != 0 and u != n - 1]
    A += [(0, v, 100) for v in rng.sample(range(1, n - 1), n // 4)]
    A += [(u, n - 1, rng.randint(1, 100)) for u in rng.sample(range(1, n - 1), 5)]
    return n, A


def capas(k, w, cmax, rng):
    """s, k capas de w vértices con aristas solo de una capa a la siguiente
    (cada una con probabilidad 1/2), y t."""
    n, A = 2 + k * w, []
    capa = lambda i: range(1 + i * w, 1 + (i + 1) * w)
    A += [(0, v, rng.randint(1, cmax)) for v in capa(0)]
    A += [(u, v, rng.randint(1, cmax)) for i in range(k - 1)
          for u in capa(i) for v in capa(i + 1) if rng.random() < 0.5]
    A += [(u, n - 1, rng.randint(1, cmax)) for u in capa(k - 1)]
    return n, A


FAMILIAS = {
    "escaleras": [("k", k, escalera_bipartita(k)) for k in (4, 8, 12, 16, 24, 32)],
    "embudo": [("n", n, embudo(n, random.Random(4 + n))) for n in (50, 100, 200, 400, 800)],
    "capas": [("k=w", m, capas(m, m, 10, random.Random(77 + m))) for m in (4, 6, 8, 12, 16, 24)],
}


# ---------------------------------------------------------------------------
# Medición
# ---------------------------------------------------------------------------

def mejor_tiempo(f, repeticiones=3):
    mejor = math.inf
    for _ in range(repeticiones):
        t0 = time.perf_counter()
        f()
        mejor = min(mejor, time.perf_counter() - t0)
    return mejor * 1000


def pendiente(xs, ys):
    """Pendiente de la recta de mínimos cuadrados de log(y) contra log(x)."""
    lx, ly = [math.log(x) for x in xs], [math.log(y) for y in ys]
    mx, my = sum(lx) / len(lx), sum(ly) / len(ly)
    return sum((a - mx) * (b - my) for a, b in zip(lx, ly)) / sum((a - mx) ** 2 for a in lx)


def medir_familia(nombre, instancias):
    filas = []
    for etiqueta, param, (n, A) in instancias:
        s, t = 0, n - 1
        V, E = n, len(A)
        Rd = red_de(n, A)
        vd, ed = dinic(Rd, s, t)
        certificado(Rd, A, s, t, vd)
        Rf = red_de(n, A)
        vf, ef = fifo(Rf, s, t)
        certificado(Rf, A, s, t, vf)
        assert vd == vf
        td = mejor_tiempo(lambda: dinic(red_de(n, A), s, t))
        tf = mejor_tiempo(lambda: fifo(red_de(n, A), s, t))
        filas.append({"param": param, "V": V, "E": E, "valor": vd, "d": ed, "f": ef,
                      "t_dinic": td, "t_fifo": tf})
    return filas


def imprimir_dinic(nombre, filas):
    print(f"\n--- {nombre}: Dinic ---")
    print("    V      E  valor  fases  V-1  2√V+1 | examinadas |  E√V   examinadas/(E√V) |"
          "  V²E       examinadas/(V²E) |    ms  ns/examinada")
    for r in filas:
        V, E, d = r["V"], r["E"], r["d"]
        print(f"{V:>5} {E:>6} {r['valor']:>6} {d['fases']:>6} {V - 1:>4} {2 * math.sqrt(V) + 1:>6.1f} |"
              f" {d['examinadas']:>11} | {E * math.sqrt(V):>7.0f} {d['examinadas'] / (E * math.sqrt(V)):>16.3f} |"
              f" {V * V * E:>10.2e} {d['examinadas'] / (V * V * E):>13.2e} | {r['t_dinic']:>7.2f}"
              f" {r['t_dinic'] * 1e6 / d['examinadas']:>9.0f}")
    Vs = [r["V"] for r in filas]
    print(f"pendiente de examinadas contra V: {pendiente(Vs, [r['d']['examinadas'] for r in filas]):.2f}   "
          f"de fases contra V: {pendiente(Vs, [r['d']['fases'] for r in filas]):.2f}")


def imprimir_fifo(nombre, filas):
    print(f"\n--- {nombre}: push-relabel FIFO (relabel global + gap) ---")
    print("    V      E | saturantes  /2VE | no satur.  /4V³ | subidas (loc+glob+gap) | alt.total /2V² |"
          " avances /VE | trabajo total |    ms  ns/trabajo")
    for r in filas:
        V, E, f = r["V"], r["E"], r["f"]
        print(f"{V:>5} {E:>6} | {f['saturante']:>10} {f['saturante'] / (2 * V * E):>5.3f} |"
              f" {f['no_saturante']:>9} {f['no_saturante'] / (4 * V ** 3):>6.1e} |"
              f" {f['subidas']:>6} ({f['reetiquetar']:>4}+{f['subidas_global']:>4}+{f['subidas_gap']:>4}) |"
              f" {f['altura_total']:>8} {f['altura_total'] / (2 * V * V):>5.3f} |"
              f" {f['avances']:>7} {f['avances'] / (V * E):>5.3f} | {f['trabajo']:>12} |"
              f" {r['t_fifo']:>7.2f} {r['t_fifo'] * 1e6 / f['trabajo']:>9.0f}")
    Vs = [r["V"] for r in filas]
    pares = [r["f"]["empujes"] + r["f"]["subidas"] for r in filas]
    trabajo = [r["f"]["trabajo"] for r in filas]
    print(f"pendiente de (empujes + subidas) contra V: {pendiente(Vs, pares):.2f}   "
          f"de trabajo total contra V: {pendiente(Vs, trabajo):.2f}")


def main():
    # ------------------------------------------------------------------
    print("=== Oráculo: contra la fuerza bruta en redes pequeñas ===")
    rng = random.Random(1)
    for _ in range(500):
        n = rng.randint(2, 7)
        A = aleatoria(n, rng.randint(0, 14), rng.choice([1, 3, 10]), rng)
        oraculo = corte_minimo_bruto(n, A, 0, n - 1)
        Rd = red_de(n, A)
        vd, _ = dinic(Rd, 0, n - 1)
        certificado(Rd, A, 0, n - 1, vd)
        assert vd == oraculo
        for gap, glob in ((False, None), (True, None), (False, 1), (True, 1)):
            Rf = red_de(n, A)
            vf, _ = fifo(Rf, 0, n - 1, gap=gap, global_cada=glob, vigilar=True)
            certificado(Rf, A, 0, n - 1, vf)
            assert vf == oraculo, (A, gap, glob)
    print("500 redes al azar: Dinic y FIFO (con y sin heurísticas) coinciden con el corte mínimo;")
    print("el invariante h(u) <= h(v) + 1 se cumplió en cada paso de FIFO")

    # Las escaleras: el valor es el emparejamiento máximo = una escalera de largo m
    # tiene m x's y m y's, y se empareja completa; en total k(k+1)/2.
    for k in (2, 4, 8):
        n, A = escalera_bipartita(k)
        assert dinic(red_de(n, A), 0, n - 1)[0] == k * (k + 1) // 2
    print("escaleras: el emparejamiento máximo vale k(k+1)/2 (todas las escaleras se completan)")

    # ------------------------------------------------------------------
    resultados = {}
    for nombre, instancias in FAMILIAS.items():
        filas = medir_familia(nombre, instancias)
        resultados[nombre] = filas
        imprimir_dinic(nombre, filas)
        imprimir_fifo(nombre, filas)

    # ------------------------------------------------------------------
    print("\n=== Conteos contra segundos: la misma instancia, cinco veces ===")
    print("familia    |  V | conteos Dinic (5 corridas) | ms Dinic (min .. max) | ms FIFO (min .. max)")
    ruido = {}
    for nombre, instancias in FAMILIAS.items():
        _, _, (n, A) = instancias[-1]
        cuentas, td, tf = set(), [], []
        for _ in range(5):
            t0 = time.perf_counter()
            _, ed = dinic(red_de(n, A), 0, n - 1)
            td.append((time.perf_counter() - t0) * 1000)
            cuentas.add(ed["examinadas"])
            t0 = time.perf_counter()
            fifo(red_de(n, A), 0, n - 1)
            tf.append((time.perf_counter() - t0) * 1000)
        assert len(cuentas) == 1                      # los conteos no cambian nunca
        ruido[nombre] = (n, min(td), max(td), min(tf), max(tf))
        print(f"{nombre:<10} | {n:>4} | {list(cuentas)[0]:>10} (siempre igual)  |"
              f" {min(td):>7.1f} .. {max(td):>7.1f} ({max(td) / min(td):.2f}x) |"
              f" {min(tf):>7.1f} .. {max(tf):>7.1f} ({max(tf) / min(tf):.2f}x)")

    generar_figuras(resultados)


# ---------------------------------------------------------------------------
# Figuras (opcionales)
# ---------------------------------------------------------------------------

def generar_figuras(resultados):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("\n(matplotlib no disponible: se omiten las figuras)")
        return
    carpeta = os.path.dirname(os.path.abspath(__file__))
    colores = {"escaleras": "#2b6cb0", "embudo": "#dd6b20", "capas": "#2f855a"}

    # --- Figura 1: Dinic contra sus cotas ------------------------------------------
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2))
    f = resultados["escaleras"]
    Vs = [r["V"] for r in f]
    axs[0].loglog(Vs, [r["d"]["fases"] for r in f], "o-", color=colores["escaleras"],
                  label="fases medidas")
    axs[0].loglog(Vs, [2 * math.sqrt(v) + 1 for v in Vs], "--", color="gray", label="2√V + 1")
    axs[0].loglog(Vs, [v - 1 for v in Vs], ":", color="black", label="V − 1")
    axs[0].set_title("Dinic en las escaleras: fases")
    axs[0].set_xlabel("V")
    axs[0].legend()
    axs[0].grid(alpha=0.3, which="both")
    for nombre, filas in resultados.items():
        axs[1].loglog([r["V"] for r in filas],
                      [r["d"]["examinadas"] / (r["V"] ** 2 * r["E"]) for r in filas],
                      "o-", color=colores[nombre], label=f"{nombre}: examinadas / (V²E)")
    f = resultados["escaleras"]
    axs[1].loglog([r["V"] for r in f],
                  [r["d"]["examinadas"] / (r["E"] * math.sqrt(r["V"])) for r in f],
                  "s--", color=colores["escaleras"], label="escaleras: examinadas / (E√V)")
    axs[1].set_title("Dinic: aristas examinadas entre la cota")
    axs[1].set_xlabel("V")
    axs[1].legend(fontsize=8)
    axs[1].grid(alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(carpeta, "ejercicio-08-fig1.png"), dpi=140)
    plt.close(fig)

    # --- Figura 2: FIFO contra sus cotas ---------------------------------------------
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2))
    for nombre, filas in resultados.items():
        axs[0].loglog([r["V"] for r in filas], [r["f"]["no_saturante"] for r in filas],
                      "o-", color=colores[nombre], label=f"{nombre}: no saturantes")
    Vmax = [r["V"] for r in resultados["capas"]]
    axs[0].loglog(Vmax, [4 * v ** 3 for v in Vmax], "--", color="gray", label="4V³ (cota)")
    axs[0].set_title("FIFO: empujes no saturantes")
    axs[0].set_xlabel("V")
    axs[0].legend(fontsize=8)
    axs[0].grid(alpha=0.3, which="both")
    for nombre, filas in resultados.items():
        axs[1].loglog([r["V"] for r in filas], [r["f"]["altura_total"] for r in filas],
                      "o-", color=colores[nombre], label=f"{nombre}: altura total subida")
    axs[1].loglog(Vmax, [2 * v * v for v in Vmax], "--", color="gray", label="2V² (cota)")
    axs[1].set_title("FIFO: lo que suben las alturas en total")
    axs[1].set_xlabel("V")
    axs[1].legend(fontsize=8)
    axs[1].grid(alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(carpeta, "ejercicio-08-fig2.png"), dpi=140)
    plt.close(fig)

    # --- Figura 3: segundos contra conteos ----------------------------------------------
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2))
    for nombre, filas in resultados.items():
        axs[0].loglog([r["d"]["examinadas"] for r in filas], [r["t_dinic"] for r in filas],
                      "o-", color=colores[nombre], label=nombre)
        axs[1].loglog([r["f"]["trabajo"] for r in filas],
                      [r["t_fifo"] for r in filas], "o-", color=colores[nombre], label=nombre)
    axs[0].set_title("Dinic: ms contra aristas examinadas")
    axs[0].set_xlabel("aristas examinadas")
    axs[0].set_ylabel("ms")
    axs[1].set_title("FIFO: ms contra trabajo total")
    axs[1].set_xlabel("trabajo total (empujes, subidas, recorridos)")
    axs[1].set_ylabel("ms")
    for ax in axs:
        ax.legend()
        ax.grid(alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(carpeta, "ejercicio-08-fig3.png"), dpi=140)
    plt.close(fig)
    print("\nFiguras generadas: ejercicio-08-fig1.png, fig2.png, fig3.png")


if __name__ == "__main__":
    main()
