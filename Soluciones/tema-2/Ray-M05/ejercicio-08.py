"""Ejercicio 8: Dinic y push-relabel FIFO (relabel global y gap) sobre tres familias.

Uso:  python ejercicio-08.py
Imprime, por familia, las tablas de conteos y tiempos que usa ejercicio-08.md.
"""

import math
import random
import time
from collections import deque


# Red residual: la arista e y su inversa e ^ 1 son vecinas en las listas

class Red:
    def __init__(self, n):
        self.n = n
        self.ady = [[] for _ in range(n)]
        self.dst = []
        self.cap = []

    def arista(self, u, v, c):
        self.ady[u].append(len(self.dst)); self.dst.append(v); self.cap.append(c)
        self.ady[v].append(len(self.dst)); self.dst.append(u); self.cap.append(0)

    @property
    def E(self):
        return len(self.dst) // 2

    def copia(self):
        R = Red(self.n)
        R.ady = [list(l) for l in self.ady]
        R.dst = list(self.dst)
        R.cap = list(self.cap)
        return R


# Dinic (cap. 13, §8): BFS de niveles + DFS con arista actual, iterativo

def dinic(R, s, t):
    """Devuelve (flujo, fases, aristas examinadas)."""
    n, ady, dst, cap = R.n, R.ady, R.dst, R.cap
    flujo = fases = examinadas = 0
    while True:
        nivel = [-1] * n
        nivel[s] = 0
        cola = deque([s])
        while cola:
            u = cola.popleft()
            for e in ady[u]:
                examinadas += 1
                v = dst[e]
                if cap[e] > 0 and nivel[v] < 0:
                    nivel[v] = nivel[u] + 1
                    cola.append(v)
        if nivel[t] < 0:
            return flujo, fases, examinadas
        fases += 1
        it = [0] * n
        camino = []
        u = s
        while True:
            if u == t:
                x = min(cap[e] for e in camino)
                for e in camino:
                    cap[e] -= x
                    cap[e ^ 1] += x
                examinadas += len(camino)
                flujo += x
                k = next(i for i, e in enumerate(camino) if cap[e] == 0)
                u = dst[camino[k] ^ 1]
                del camino[k:]
                continue
            avanza = False
            while it[u] < len(ady[u]):
                e = ady[u][it[u]]
                examinadas += 1
                v = dst[e]
                if cap[e] > 0 and nivel[v] == nivel[u] + 1:
                    camino.append(e)
                    u = v
                    avanza = True
                    break
                it[u] += 1
            if avanza:
                continue
            if u == s:
                break
            e = camino.pop()          
            u = dst[e ^ 1]
            it[u] += 1


# Push-relabel FIFO con relabel global y gap (cap. 14, §9 y §11)

def push_relabel(R, s, t):
    """Devuelve (flujo, contadores)."""
    n, ady, dst, cap = R.n, R.ady, R.dst, R.cap
    h = [0] * n
    exc = [0] * n
    cur = [0] * n
    cuenta = [0] * (2 * n + 1)
    c = dict(saturantes=0, no_saturantes=0, subidas=0, globales=0, gaps=0)

    def global_relabel():
        """Alturas exactas: distancia a t, o n + distancia a s, por BFS hacia atrás.
        Nunca baja una altura."""
        c["globales"] += 1
        nueva = [None] * n
        for raiz, base in ((t, 0), (s, n)):
            nueva[raiz] = base
            cola = deque([raiz])
            while cola:
                v = cola.popleft()
                for e in ady[v]:
                    u = dst[e]
                    if nueva[u] is None and cap[e ^ 1] > 0:
                        nueva[u] = nueva[v] + 1
                        cola.append(u)
        for v in range(n):
            if v in (s, t):
                continue
            d = 2 * n - 1 if nueva[v] is None else nueva[v]
            if d > h[v]:
                h[v] = d
            cur[v] = 0
        for k in range(len(cuenta)):
            cuenta[k] = 0
        for v in range(n):
            cuenta[h[v]] += 1

    h[s] = n
    for e in ady[s]:
        x = cap[e]
        if x > 0:
            cap[e] = 0
            cap[e ^ 1] += x
            exc[dst[e]] += x
            exc[s] -= x
    for v in range(n):
        cuenta[h[v]] += 1
    global_relabel()
    cola = deque(v for v in range(n) if v not in (s, t) and exc[v] > 0)
    desde_global = 0

    while cola:
        u = cola.popleft()
        while exc[u] > 0:
            if cur[u] == len(ady[u]):
                # subida de altura (relabel local) y gap
                viejo = h[u]
                h[u] = 1 + min(h[dst[e]] for e in ady[u] if cap[e] > 0)
                cur[u] = 0
                c["subidas"] += 1
                cuenta[viejo] -= 1
                cuenta[h[u]] += 1
                if cuenta[viejo] == 0 and viejo < n:
                    c["gaps"] += 1
                    for v in range(n):
                        if v != s and viejo < h[v] < n:
                            cuenta[h[v]] -= 1
                            h[v] = n + 1
                            cuenta[n + 1] += 1
                            cur[v] = 0
                desde_global += 1
                if desde_global >= n:
                    desde_global = 0
                    global_relabel()
                continue
            e = ady[u][cur[u]]
            v = dst[e]
            if cap[e] > 0 and h[u] == h[v] + 1:
                x = min(exc[u], cap[e])
                cap[e] -= x
                cap[e ^ 1] += x
                exc[u] -= x
                antes = exc[v]
                exc[v] += x
                c["saturantes" if cap[e] == 0 else "no_saturantes"] += 1
                if v not in (s, t) and antes == 0:
                    cola.append(v)
            else:
                cur[u] += 1
    return exc[t], c


# Las tres familias

def escalera(k):
    """Red de emparejamiento de la unión de k caminos en zigzag, P_1, ..., P_k.
    P_i tiene i vértices a cada lado, a_j–b_j y a_j–b_{j+1}, y cada a_j mira
    primero b_{j+1}: la primera fase deja libres a_i y b_1, y P_i se completa
    con un camino de aumento de largo 2i + 1. Todos los largos son distintos.
    Todas las capacidades son 1."""
    lados = k * (k + 1) // 2
    R = Red(2 * lados + 2)
    s, t = 0, 2 * lados + 1
    base = 0
    for i in range(1, k + 1):
        for j in range(i):
            R.arista(s, 1 + base + j, 1)
        for j in range(i):
            a = 1 + base + j
            if j + 1 < i:
                R.arista(a, 1 + lados + base + j + 1, 1)
            R.arista(a, 1 + lados + base + j, 1)
        for j in range(i):
            R.arista(1 + lados + base + j, t, 1)
        base += i
    return R, s, t, lados


def embudo(n):
    """n fuentes de capacidad 3 que desembocan, de a n/r, en solo r = ⌈√n⌉
    aristas de capacidad 1 hacia t."""
    r = math.ceil(math.sqrt(n))
    R = Red(n + r + 2)
    s, t = 0, n + r + 1
    for i in range(n):
        R.arista(s, 1 + i, 3)
        R.arista(1 + i, 1 + n + i % r, 3)
    for j in range(r):
        R.arista(1 + n + j, t, 1)
    return R, s, t, r


def capas(k, w, rng, cmax=5):
    """s, k capas de ancho w con aristas al azar entre capas consecutivas
    (probabilidad min(1/2, 6/w)), capacidades al azar en 1..cmax, y t."""
    p = min(0.5, 6 / w)
    R = Red(k * w + 2)
    s, t = 0, k * w + 1
    for j in range(w):
        R.arista(s, 1 + j, rng.randint(1, cmax))
        R.arista(1 + (k - 1) * w + j, t, rng.randint(1, cmax))
    for c in range(k - 1):
        for a in range(w):
            for b in range(w):
                if rng.random() < p:
                    R.arista(1 + c * w + a, 1 + (c + 1) * w + b, rng.randint(1, cmax))
    return R, s, t


# Medición

def medir(R, s, t, esperado=None):
    A, B = R.copia(), R.copia()
    t0 = time.perf_counter()
    f1, fases, examinadas = dinic(A, s, t)
    t1 = time.perf_counter()
    f2, c = push_relabel(B, s, t)
    t2 = time.perf_counter()
    assert f1 == f2 and (esperado is None or f1 == esperado), (f1, f2, esperado)
    return dict(V=R.n, E=R.E, flujo=f1, fases=fases, examinadas=examinadas,
                t_dinic=t1 - t0, t_pr=t2 - t1, **c)


def tablas(nombre, filas, cota_dinic, texto_cota):
    print(f"\n### {nombre}\n")
    print(f"Dinic (cota que se aplica: {texto_cota})\n")
    print("| V | E | fases | √V | aristas examinadas | examinadas / E | cota | examinadas / cota | tiempo (s) |")
    print("|--:|--:|--:|--:|--:|--:|--:|--:|--:|")
    for r in filas:
        cota = cota_dinic(r["V"], r["E"])
        print(f"| {r['V']} | {r['E']} | {r['fases']} | {math.sqrt(r['V']):.1f} | "
              f"{r['examinadas']:,} | {r['examinadas'] / r['E']:.2f} | {cota:.2e} | {r['examinadas'] / cota:.1e} | {r['t_dinic']:.3f} |")
    print("\nPush-relabel FIFO (cota que se aplica: O(V³))\n")
    print("| V | E | empujes sat. | empujes no sat. | subidas | globales | gaps | operaciones | operaciones / V | V³ | operaciones / V³ | tiempo (s) |")
    print("|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|")
    for r in filas:
        ops = r["saturantes"] + r["no_saturantes"] + r["subidas"]
        print(f"| {r['V']} | {r['E']} | {r['saturantes']:,} | {r['no_saturantes']:,} | {r['subidas']:,} | "
              f"{r['globales']} | {r['gaps']} | {ops:,} | {ops / r['V']:.2f} | {r['V'] ** 3:.2e} | {ops / r['V'] ** 3:.1e} | {r['t_pr']:.3f} |")


def main():
    rng = random.Random(2026)

    filas = []
    for k in (10, 20, 40, 80, 160):
        R, s, t, lados = escalera(k)
        filas.append(medir(R, s, t, esperado=lados))
    tablas("Escaleras bipartitas (red unitaria)", filas,
           lambda V, E: E * math.sqrt(V), "O(E√V)")

    filas = []
    for n in (200, 400, 800, 1600, 3200):
        R, s, t, r = embudo(n)
        filas.append(medir(R, s, t, esperado=r))
    tablas("Embudo (capacidades 3 y 1, no unitaria)", filas,
           lambda V, E: V * V * E, "O(V²E)")

    filas = []
    for w in (20, 40, 80, 160, 320):
        R, s, t = capas(5, w, rng)
        filas.append(medir(R, s, t))
    tablas("Redes en capas al azar", filas,
           lambda V, E: V * V * E, "O(V²E)")


if __name__ == "__main__":
    main()
