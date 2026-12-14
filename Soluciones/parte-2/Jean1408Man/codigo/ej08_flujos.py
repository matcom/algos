"""Ejercicio 8 (Parte II): Dinic contra push-relabel FIFO con relabel global y gap.

* dinic(R, s, t): el Dinic del capítulo 13, que cuenta fases y aristas examinadas.
* fifo(R, s, t): push-relabel FIFO con cola, arista actual, relabel global cada V
  reetiquetados y gap. Cuenta empujes, subidas de altura y aristas examinadas.
* Familias: escaleras bipartitas, embudo y redes en capas al azar, construidas como
  en los capítulos 13 y 14.
* edmonds_karp: el oráculo para las pruebas.

Uso:  python3 ej08_flujos.py            (pruebas y tablas)
"""
import math
import random
import statistics
import sys
import time
from collections import deque

sys.setrecursionlimit(100_000)


class Red:
    """Red residual: la arista k llega a dst[k] con capacidad residual cap[k]; su
    inversa es k ^ 1."""

    def __init__(self, n):
        self.n = n
        self.ady = [[] for _ in range(n)]
        self.dst, self.cap = [], []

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


# ---------------------------------------------------------------- algoritmos

def dinic(R, s, t):
    """Dinic con puntero de arista actual. Devuelve (valor, cuenta)."""
    n, dst, cap, ady = R.n, R.dst, R.cap, R.ady
    cuenta = {"fases": 0, "aristas BFS": 0, "aristas DFS": 0, "aumentos": 0}
    total = 0
    while True:
        nivel = [-1] * n
        nivel[s] = 0
        cola = deque([s])
        while cola:
            u = cola.popleft()
            for k in ady[u]:
                cuenta["aristas BFS"] += 1
                if cap[k] > 0 and nivel[dst[k]] < 0:
                    nivel[dst[k]] = nivel[u] + 1
                    cola.append(dst[k])
        if nivel[t] < 0:
            return total, cuenta
        cuenta["fases"] += 1
        actual = [0] * n

        def bloquear(u, f):
            if u == t:
                return f
            while actual[u] < len(ady[u]):
                k = ady[u][actual[u]]
                cuenta["aristas DFS"] += 1
                v = dst[k]
                if cap[k] > 0 and nivel[v] == nivel[u] + 1:
                    d = bloquear(v, min(f, cap[k]))
                    if d:
                        cap[k] -= d
                        cap[k ^ 1] += d
                        return d
                actual[u] += 1
            return 0

        while (f := bloquear(s, math.inf)):
            total += f
            cuenta["aumentos"] += 1


def fifo(R, s, t, gap=True, global_cada=1, vigilar=False):
    """Push-relabel FIFO. global_cada = c: relabel global cada c*V reetiquetados
    (None: nunca; 0: al empezar cada pasada sobre la cola, la versión cara).
    Devuelve (valor, cuenta)."""
    n, dst, cap, ady = R.n, R.dst, R.cap, R.ady
    h, e, actual = [0] * n, [0] * n, [0] * n
    h[s] = n
    en_altura = [0] * (2 * n + 1)           # vértices distintos de s a cada altura < n
    en_altura[0] = n - 1
    cola, en_cola = deque(), [False] * n
    cuenta = {"saturantes": 0, "no saturantes": 0, "reetiquetados": 0,
              "subida total": 0, "subidas": 0, "aristas": 0, "barrido gap": 0,
              "globales": 0, "gaps": 0}

    def activar(v):
        if not en_cola[v] and v != s and v != t and e[v] > 0:
            en_cola[v] = True
            cola.append(v)

    def mover(v, nueva):
        cuenta["subida total"] += nueva - h[v]
        cuenta["subidas"] += nueva > h[v]
        if h[v] < n:
            en_altura[h[v]] -= 1
        h[v] = nueva
        if nueva < n:
            en_altura[nueva] += 1
        actual[v] = 0

    def relabel_global():
        nueva = [None] * n
        for raiz, base in ((t, 0), (s, n)):
            nueva[raiz] = base
            q = deque([raiz])
            while q:
                v = q.popleft()
                for k in ady[v]:
                    cuenta["aristas"] += 1
                    u = dst[k]
                    if cap[k ^ 1] > 0 and nueva[u] is None:
                        nueva[u] = nueva[v] + 1
                        q.append(u)
        for v in range(n):
            if v not in (s, t):
                x = nueva[v] if nueva[v] is not None else 2 * n - 1
                if x > h[v]:
                    mover(v, x)
        cuenta["globales"] += 1

    def comprobar():
        for u in range(n):
            for k in ady[u]:
                if cap[k] > 0:
                    assert h[u] <= h[dst[k]] + 1, "invariante de alturas"

    for k in ady[s]:
        d = cap[k]
        cap[k] -= d
        cap[k ^ 1] += d
        e[dst[k]] += d
        e[s] -= d
        activar(dst[k])
    if global_cada is not None:
        relabel_global()
    desde_global = 0
    fin_de_pasada = len(cola)               # cuántos quedan en la pasada actual
    while cola:
        if fin_de_pasada == 0:              # empieza una pasada nueva
            fin_de_pasada = len(cola)
            if global_cada == 0:
                relabel_global()
        fin_de_pasada -= 1
        u = cola.popleft()
        en_cola[u] = False
        while e[u] > 0:                     # descarga de u
            if actual[u] == len(ady[u]):
                viejo = h[u]
                mover(u, 1 + min(h[dst[k]] for k in ady[u] if cap[k] > 0))
                cuenta["aristas"] += len(ady[u])
                cuenta["reetiquetados"] += 1
                desde_global += 1
                if gap and viejo < n and en_altura[viejo] == 0:
                    cuenta["gaps"] += 1
                    cuenta["barrido gap"] += n
                    for w in range(n):
                        if w != s and viejo < h[w] < n:
                            mover(w, n + 1)
                break                       # vuelve al final de la cola
            k = ady[u][actual[u]]
            cuenta["aristas"] += 1
            v = dst[k]
            if cap[k] > 0 and h[u] == h[v] + 1:
                d = min(e[u], cap[k])
                cap[k] -= d
                cap[k ^ 1] += d
                e[u] -= d
                e[v] += d
                cuenta["saturantes" if cap[k] == 0 else "no saturantes"] += 1
                activar(v)
            else:
                actual[u] += 1
        activar(u)
        if global_cada and desde_global >= global_cada * n:
            relabel_global()
            desde_global = 0
        if vigilar:
            comprobar()
    return e[t], cuenta


def edmonds_karp(n, aristas, s, t):
    R = red_de(n, aristas)
    total = 0
    while True:
        previa = [-1] * n
        previa[s] = -2
        q = deque([s])
        while q and previa[t] == -1:
            u = q.popleft()
            for k in R.ady[u]:
                if R.cap[k] > 0 and previa[R.dst[k]] == -1:
                    previa[R.dst[k]] = k
                    q.append(R.dst[k])
        if previa[t] == -1:
            return total
        camino, v = [], t
        while v != s:
            camino.append(previa[v])
            v = R.dst[previa[v] ^ 1]
        x = min(R.cap[k] for k in camino)
        for k in camino:
            R.cap[k] -= x
            R.cap[k ^ 1] += x
        total += x


# ---------------------------------------------------------------- familias

def red_bipartita(L, Rn, aristas_xy, orden_s=None):
    n = L + Rn + 2
    A = [(0, 1 + x, 1) for x in (orden_s or range(L))]
    A += [(1 + x, 1 + L + y, 1) for x, y in aristas_xy]
    A += [(1 + L + y, n - 1, 1) for y in range(Rn)]
    return n, A


def escalera(k):
    """Las k escaleras del capítulo 13, §12: la escalera m necesita su propia fase."""
    aristas_xy, orden_s, base = [], [], 0
    for m in range(1, k + 1):
        xs = list(range(base, base + m))
        orden_s += xs[1:] + xs[:1]
        for i in range(m):
            if i > 0:
                aristas_xy.append((base + i, base + i - 1))
            aristas_xy.append((base + i, base + i))
        base += m
    return red_bipartita(base, base, aristas_xy, orden_s)


def aleatoria(n, m, cmax, rng):
    return [(*rng.sample(range(n), 2), rng.randint(1, cmax)) for _ in range(m)]


def embudo(n, rng):
    """Capítulo 14, §11: s inyecta mucho más de lo que cabe hacia t."""
    A = [(u, v, c) for u, v, c in aleatoria(n, 4 * n, 100, rng)
         if v != 0 and u != n - 1]
    A += [(0, v, 100) for v in rng.sample(range(1, n - 1), n // 4)]
    A += [(u, n - 1, rng.randint(1, 100)) for u in rng.sample(range(1, n - 1), 5)]
    return n, A


def en_capas(k, w, cmax, rng, extremos_anchos=False):
    """Capítulo 13, §8: k capas de w vértices, aristas solo a la capa siguiente. Con
    extremos_anchos, las aristas de s y hacia t valen cmax * w y el corte mínimo queda
    adentro de la red."""
    n = k * w + 2
    A = [(0, 1 + j, rng.randint(1, cmax)) for j in range(w)]
    for c in range(k - 1):
        for i in range(w):
            for j in range(w):
                if rng.random() < 0.5:
                    A.append((1 + c * w + i, 1 + (c + 1) * w + j, rng.randint(1, cmax)))
    A += [(1 + (k - 1) * w + j, n - 1, rng.randint(1, cmax)) for j in range(w)]
    if extremos_anchos:
        A = [(u, v, cmax * w if u == 0 or v == n - 1 else c) for u, v, c in A]
    return n, A


# ---------------------------------------------------------------- pruebas

def probar(rng):
    casos = 0
    for _ in range(400):
        tipo = rng.randrange(4)
        if tipo == 0:
            n = rng.randint(2, 8)
            A = aleatoria(n, rng.randint(0, 16), rng.choice([1, 3, 10]), rng)
        elif tipo == 1:
            n, A = embudo(rng.randint(8, 20), rng)
        elif tipo == 2:
            n, A = en_capas(rng.randint(2, 4), rng.randint(2, 4), rng.choice([3, 10]), rng,
                            rng.random() < 0.5)
        else:
            n, A = escalera(rng.randint(1, 4))
        oraculo = edmonds_karp(n, A, 0, n - 1)
        assert dinic(red_de(n, A), 0, n - 1)[0] == oraculo
        for g, c in ((False, None), (True, None), (False, 1), (True, 1), (True, 0)):
            assert fifo(red_de(n, A), 0, n - 1, g, c, vigilar=True)[0] == oraculo, (A, g, c)
        casos += 1
    for k in range(1, 12):                  # Dinic hace exactamente k fases
        n, A = escalera(k)
        assert dinic(red_de(n, A), 0, n - 1)[1]["fases"] == k
    return casos


# ---------------------------------------------------------------- medición

def mejor_de(f, n, A, veces=3):
    tiempos, cuenta, valor = [], None, None
    for _ in range(veces):
        R = red_de(n, A)
        t0 = time.perf_counter()
        valor, cuenta = f(R, 0, n - 1)
        tiempos.append(time.perf_counter() - t0)
    return valor, cuenta, min(tiempos) * 1000, tiempos


FAMILIAS = {
    "escaleras": [(k, lambda k=k, r=None: escalera(k)) for k in (8, 16, 24, 32, 48, 64)],
    "embudo": [(n, lambda n=n, r=None: embudo(n, r)) for n in (100, 200, 400, 800, 1600)],
    "capas": [(w, lambda w=w, r=None: en_capas(w, w, 100, r, True))
              for w in (8, 12, 16, 20, 24, 30)],
}


def medir():
    filas = []
    for fam, tamanos in FAMILIAS.items():
        for p, hacer in tamanos:
            r = random.Random(1000 + p)
            n, A = hacer(r=r)
            E = len(A)
            vd, cd, td, _ = mejor_de(dinic, n, A)
            vf, cf, tf, _ = mejor_de(lambda R, s, t: fifo(R, s, t), n, A)
            assert vd == vf
            filas.append(dict(familia=fam, p=p, V=n, E=E, flujo=vd, dinic=cd, fifo=cf,
                              ms_dinic=td, ms_fifo=tf))
    return filas


def ruido(n, A, veces=7):
    """Variación de los tiempos de corrida en corrida, con conteos fijos."""
    _, c1, _, ts = mejor_de(dinic, n, A, veces)
    _, c2, _, ts2 = mejor_de(lambda R, s, t: fifo(R, s, t), n, A, veces)
    return ts, ts2


def fmt(x):
    return f"{x:,.0f}".replace(",", " ") if x >= 1000 else (f"{x:.2f}".replace(".", ",")
                                                            if x < 10 else f"{x:.0f}")


def dec(x, d=3):
    return f"{x:.{d}f}".replace(".", ",")


if __name__ == "__main__":
    rng = random.Random(8)
    casos = probar(rng)
    print(f"pruebas: {casos} redes; Dinic y FIFO (con y sin cada heurística, invariante "
          f"vigilado) coinciden con Edmonds-Karp; escaleras: k fases exactas\n")

    filas = medir()
    for fam in FAMILIAS:
        print(f"== {fam}")
        print(f"{'V':>5} {'E':>6} {'fases':>5} {'aristas D':>9} {'/(E√V)':>6} {'/(V²E)':>8} "
              f"{'empujes':>7} {'no sat':>6} {'reetiq':>6} {'subidas':>7} {'trabajo F':>9} "
              f"{'/E':>5} {'/V³':>8} {'ms D':>6} {'ms F':>6}")
        fs = [x for x in filas if x["familia"] == fam]
        for f in fs:
            V, E, d, q = f["V"], f["E"], f["dinic"], f["fifo"]
            ad = d["aristas BFS"] + d["aristas DFS"]
            emp = q["saturantes"] + q["no saturantes"]
            tf = emp + q["reetiquetados"] + q["aristas"] + q["barrido gap"]
            f.update(ad=ad, emp=emp, trabajo=tf)
            print(f"{V:>5} {E:>6} {d['fases']:>5} {ad:>9} {ad / (E * math.sqrt(V)):>6.2f} "
                  f"{ad / (V * V * E):>8.1e} {emp:>7} {q['no saturantes']:>6} "
                  f"{q['reetiquetados']:>6} {q['subidas']:>7} {tf:>9} {tf / E:>5.1f} "
                  f"{tf / V ** 3:>8.1e} {f['ms_dinic']:>6.1f} {f['ms_fifo']:>6.1f}")
        a, b = fs[0], fs[-1]
        lv = math.log(b["V"] / a["V"])
        pend = lambda x, y: math.log(y / x) / lv
        print(f"  exponentes en V (primer a último tamaño): E ~ V^{pend(a['E'], b['E']):.2f}, "
              f"Dinic ~ V^{pend(a['ad'], b['ad']):.2f}, FIFO ~ V^{pend(a['trabajo'], b['trabajo']):.2f}, "
              f"fases ~ V^{pend(a['dinic']['fases'], b['dinic']['fases']):.2f}; "
              f"ms D ~ V^{pend(a['ms_dinic'], b['ms_dinic']):.2f}, ms F ~ V^{pend(a['ms_fifo'], b['ms_fifo']):.2f}")
        print()

    n, A = en_capas(30, 30, 100, random.Random(1030))
    v, c = dinic(red_de(n, A), 0, n - 1)
    print(f"capas como en el capítulo 13 (extremos con capacidad al azar), w = k = 30: "
          f"flujo {v}, {c['fases']} fase; el corte mínimo es el de s\n")

    # Las heurísticas, y el relabel global mal dosificado (en cada pasada)
    def trabajo(q):
        return (q["saturantes"] + q["no saturantes"] + q["reetiquetados"] + q["aristas"]
                + q["barrido gap"])

    print("FIFO en el embudo: sin heurísticas, relabel global cada V reetiquetados (con gap),")
    print("y relabel global al empezar cada pasada (con gap):")
    print(f"{'V':>5} {'sin: reetiq':>11} {'sin: trabajo':>12} {'cada V: glob':>12} "
          f"{'cada V: trabajo':>15} {'pasada: glob':>12} {'pasada: trabajo':>15}")
    caro = []
    for n0 in (100, 200, 400, 800, 1600):
        n, A = embudo(n0, random.Random(1000 + n0))
        _, c = fifo(red_de(n, A), 0, n - 1, False, None)
        _, a = fifo(red_de(n, A), 0, n - 1, True, 1)
        _, b = fifo(red_de(n, A), 0, n - 1, True, 0)
        caro.append(dict(V=n, sin=trabajo(c), cada=trabajo(a), pasada=trabajo(b)))
        print(f"{n:>5} {c['reetiquetados']:>11} {trabajo(c):>12} {a['globales']:>12} "
              f"{trabajo(a):>15} {b['globales']:>12} {trabajo(b):>15}")
    print()

    print("nanosegundos por unidad contada, en el tamaño mayor de cada familia:")
    for fam in FAMILIAS:
        f = [x for x in filas if x["familia"] == fam][-1]
        print(f"  {fam}: Dinic {f['ms_dinic'] * 1e6 / f['ad']:.0f} ns por arista examinada, "
              f"FIFO {f['ms_fifo'] * 1e6 / f['trabajo']:.0f} ns por unidad de trabajo")
    print()

    n, A = embudo(800, random.Random(1800))
    td, tf = ruido(n, A)
    print("ruido: 7 corridas de la misma red embudo con V = 800 (los conteos no cambian)")
    for nombre, ts in (("Dinic", td), ("FIFO", tf)):
        ms = [x * 1000 for x in ts]
        print(f"  {nombre}: min {min(ms):.1f} ms, max {max(ms):.1f} ms, "
              f"desviación/media {statistics.pstdev(ms) / statistics.mean(ms):.1%}")
