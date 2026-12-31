"""Ejercicio 8 (tema 2, clase 11): Dinic contra push-relabel FIFO con relabel global y gap.

- Dinic (capítulo 13, §8): BFS de niveles y flujo bloqueante con puntero de arista actual. Cuenta las
  fases y las aristas examinadas (cada arco que mira la BFS y cada arco que mira la DFS).
- Push-relabel FIFO (capítulo 14, §9) con arista actual, relabel global al empezar y cada V subidas
  (BFS hacia atrás desde t y, para lo que no llega, desde s con base V; solo sube alturas) y gap
  (si una altura h < V se vacía, todo w ≠ s con h < h(w) < V sube a V + 1), como en la §11.
  Cuenta empujes saturantes y no saturantes, subidas de altura (relabel) y relabels globales.
- Tres familias, cinco tamaños cada una: las escaleras bipartitas del capítulo 13, §12, el embudo del
  capítulo 14, §11 y redes en capas al azar. Los dos algoritmos deben dar el mismo valor.
  También cuenta las aristas examinadas (arista actual, subidas y BFS globales), para comparar con Dinic.
- Tiempos con time.perf_counter (la mediana de 3 corridas).
"""
import builtins
import math
import os
import random
import time
from collections import deque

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
# Paleta: azul = Dinic, naranja = push-relabel, rojo = cotas, gris = referencias; una marca por familia.
AZUL, NARANJA, ROJO, GRIS, VERDE = "#2f6fdd", "#e08a1e", "#d64545", "#9aa5b1", "#2e9e5b"


# ---------------------------------------------------------------- la red (arcos en arreglos paralelos)
class Red:
    def __init__(self, n):
        self.n = n
        self.ady = [[] for _ in range(n)]
        self.hacia, self.cap = [], []

    def arista(self, u, v, c):
        self.ady[u].append(len(self.hacia)); self.hacia.append(v); self.cap.append(c)
        self.ady[v].append(len(self.hacia)); self.hacia.append(u); self.cap.append(0)

    @property
    def E(self):
        return len(self.hacia) // 2


def construir(n, aristas):
    R = Red(n)
    for u, v, c in aristas:
        R.arista(u, v, c)
    return R


# ---------------------------------------------------------------- Dinic
def dinic(R, s, t):
    cap, hacia, ady, n = R.cap, R.hacia, R.ady, R.n
    cuenta = {"fases": 0, "examinadas": 0}
    total = 0
    while True:
        nivel = [-1] * n
        nivel[s] = 0
        cola = deque([s])
        while cola:
            u = cola.popleft()
            for k in ady[u]:
                cuenta["examinadas"] += 1
                v = hacia[k]
                if cap[k] > 0 and nivel[v] < 0:
                    nivel[v] = nivel[u] + 1
                    cola.append(v)
        if nivel[t] < 0:
            return total, cuenta
        cuenta["fases"] += 1
        it = [0] * n

        def empujar(u, x):
            if u == t:
                return x
            while it[u] < len(ady[u]):
                k = ady[u][it[u]]
                cuenta["examinadas"] += 1
                v = hacia[k]
                if cap[k] > 0 and nivel[v] == nivel[u] + 1:
                    y = empujar(v, min(x, cap[k]))
                    if y > 0:
                        cap[k] -= y
                        cap[k ^ 1] += y
                        return y
                it[u] += 1
            return 0
        while True:
            y = empujar(s, float("inf"))
            if y == 0:
                break
            total += y


# ---------------------------------------------------------------- push-relabel FIFO + global + gap
def push_relabel_fifo(R, s, t):
    cap, hacia, ady, n = R.cap, R.hacia, R.ady, R.n
    cuenta = {"saturante": 0, "no saturante": 0, "subidas": 0, "global": 0, "examinadas": 0}
    h = [0] * n
    e = [0] * n
    en_altura = [0] * (2 * n + 2)
    h[s] = n
    for v in range(n):
        en_altura[h[v]] += 1
    activa = [False] * n
    cola = deque()

    def mover(v, nueva):
        en_altura[h[v]] -= 1
        h[v] = nueva
        en_altura[nueva] += 1

    def activar(v):
        if v != s and v != t and not activa[v] and e[v] > 0:
            activa[v] = True
            cola.append(v)

    for k in ady[s]:
        c = cap[k]
        if c > 0:
            v = hacia[k]
            cap[k] -= c; cap[k ^ 1] += c
            e[v] += c; e[s] -= c
            cuenta["saturante"] += 1
            activar(v)

    def relabel_global():
        cuenta["global"] += 1
        nueva = [-1] * n
        for raiz, base in ((t, 0), (s, n)):
            if nueva[raiz] >= 0:
                continue
            nueva[raiz] = base
            q = deque([raiz])
            while q:
                v = q.popleft()
                for k in ady[v]:
                    cuenta["examinadas"] += 1
                    u = hacia[k]
                    # arco residual u -> v es el gemelo k ^ 1
                    if nueva[u] < 0 and cap[k ^ 1] > 0:
                        nueva[u] = nueva[v] + 1
                        q.append(u)
        for v in range(n):
            if v in (s, t):
                continue
            objetivo = nueva[v] if nueva[v] >= 0 else 2 * n - 1
            if objetivo > h[v]:
                mover(v, objetivo)

    relabel_global()
    actual = [0] * n
    desde_global = 0
    while cola:
        u = cola.popleft()
        activa[u] = False
        while e[u] > 0:
            if actual[u] == len(ady[u]):
                # subir: 1 + la menor altura de un vecino residual
                viejo = h[u]
                cuenta["examinadas"] += len(ady[u])
                mover(u, 1 + min(h[hacia[k]] for k in ady[u] if cap[k] > 0))
                actual[u] = 0
                cuenta["subidas"] += 1
                desde_global += 1
                if viejo < n and en_altura[viejo] == 0:          # gap
                    for w in range(n):
                        if w != s and viejo < h[w] < n:
                            mover(w, n + 1)
                            actual[w] = 0
                if desde_global >= n:
                    desde_global = 0
                    relabel_global()
                    actual = [0] * n
                continue
            k = ady[u][actual[u]]
            cuenta["examinadas"] += 1
            v = hacia[k]
            if cap[k] > 0 and h[u] == h[v] + 1:
                d = min(e[u], cap[k])
                cap[k] -= d; cap[k ^ 1] += d
                e[u] -= d; e[v] += d
                cuenta["saturante" if cap[k] == 0 else "no saturante"] += 1
                activar(v)
            else:
                actual[u] += 1
    return e[t], cuenta


# ---------------------------------------------------------------- las familias
def escalera(k):
    """Capítulo 13, §12: bloques m = 1..k; el bloque m tiene x_0..x_{m-1}, y_0..y_{m-1}, con x_i - y_{i-1}
    (primera en la lista) y x_i - y_i; la fuente mira x_0 de cada bloque al final."""
    xs_tot = sum(range(1, k + 1))
    s, t = 0, 2 * xs_tot + 1
    aristas_s, medio, aristas_t = [], [], []
    base = 0
    for m in range(1, k + 1):
        xs = [1 + base + i for i in range(m)]
        ys = [1 + xs_tot + base + i for i in range(m)]
        orden = xs[1:] + xs[:1]
        aristas_s += [(s, x, 1) for x in orden]
        for i in range(m):
            if i > 0:
                medio.append((xs[i], ys[i - 1], 1))
            medio.append((xs[i], ys[i], 1))
        aristas_t += [(y, t, 1) for y in ys]
        base += m
    return t + 1, aristas_s + medio + aristas_t, s, t


def embudo(n, rng):
    """Capítulo 14, §11: 4n arcos al azar de capacidad <= 100 que no entran a s ni salen de t,
    n // 4 arcos de s de capacidad 100 y 5 arcos hacia t de capacidad al azar <= 100."""
    s, t = 0, n - 1
    A = []
    while len(A) < 4 * n:
        u, v = rng.randrange(n), rng.randrange(n)
        if u != v and v != s and u != t:
            A.append((u, v, rng.randint(1, 100)))
    for v in rng.sample(range(1, n - 1), n // 4):
        A.append((s, v, 100))
    for u in rng.sample(range(1, n - 1), 5):
        A.append((u, t, rng.randint(1, 100)))
    return n, A, s, t


def capas(k, w, cmax, rng):
    """k capas de w vértices; s a la primera, la última a t, y cada par de capas vecinas con prob. 1/2."""
    s, t = 0, k * w + 1
    def vid(c, i):
        return 1 + c * w + i
    A = [(s, vid(0, i), rng.randint(1, cmax)) for i in range(w)]
    for c in range(k - 1):
        for i in range(w):
            for j in range(w):
                if rng.random() < 0.5:
                    A.append((vid(c, i), vid(c + 1, j), rng.randint(1, cmax)))
    A += [(vid(k - 1, i), t, rng.randint(1, cmax)) for i in range(w)]
    return t + 1, A, s, t


def medir(n, A, s, t, reps=3):
    res = {}
    for nombre, alg in (("dinic", dinic), ("pr", push_relabel_fifo)):
        tiempos = []
        for _ in range(reps):
            R = construir(n, A)
            t0 = time.perf_counter()
            valor, cuenta = alg(R, s, t)
            tiempos.append(time.perf_counter() - t0)
        res[nombre] = (valor, cuenta, sorted(tiempos)[len(tiempos) // 2])
    assert res["dinic"][0] == res["pr"][0], "los dos algoritmos deben dar el mismo valor"
    return res


def fig1(datos):
    fig, axs = plt.subplots(1, 3, figsize=(12, 3.9))
    for ax, (fam, filas) in zip(axs, datos.items()):
        V = [f["V"] for f in filas]
        ax.loglog(V, [f["dinic"][1]["examinadas"] for f in filas], "o-", color=AZUL, label="Dinic: aristas examinadas")
        ax.loglog(V, [f["pr"][1]["saturante"] + f["pr"][1]["no saturante"] + f["pr"][1]["subidas"] for f in filas],
                  "s-", color=NARANJA, label="PR: empujes + subidas")
        ax.loglog(V, [f["E"] * math.sqrt(f["V"]) for f in filas], "--", color=ROJO, label="E√V")
        ax.loglog(V, [f["V"] ** 3 for f in filas], ":", color=ROJO, label="V³")
        ax.loglog(V, [f["V"] ** 2 * f["E"] for f in filas], "-.", color=GRIS, label="V²E")
        ax.set_title(fam, fontsize=10); ax.set_xlabel("V")
        ax.grid(alpha=.3, which="both")
    axs[0].set_ylabel("operaciones")
    axs[0].legend(fontsize=7)
    fig.suptitle("Lo medido contra las cotas: todo queda órdenes de magnitud por debajo de V²E y V³", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_conteos_contra_cotas.png"), dpi=130)
    plt.close(fig)


def fig2(datos):
    fig, axs = plt.subplots(1, 2, figsize=(10.4, 3.9))
    marcas = {"escaleras": "o", "embudo": "s", "capas al azar": "^"}
    for fam, filas in datos.items():
        V = [f["V"] for f in filas]
        axs[0].plot(V, [f["dinic"][1]["fases"] for f in filas], marcas[fam] + "-", color=AZUL, label=f"{fam}")
        axs[1].loglog([f["dinic"][2] * 1e3 for f in filas], [f["pr"][2] * 1e3 for f in filas],
                      marcas[fam], color=NARANJA, label=fam, ms=7)
    Vs = [f["V"] for f in datos["escaleras"]]
    axs[0].plot(Vs, [2 * math.sqrt(v) + 1 for v in Vs], "--", color=ROJO, label="2√V + 1 (red unitaria)")
    axs[0].set_xscale("log"); axs[0].set_xlabel("V"); axs[0].set_ylabel("fases de Dinic")
    axs[0].set_title("Fases de Dinic", fontsize=10); axs[0].legend(fontsize=7); axs[0].grid(alpha=.3, which="both")
    lim = [min(min(f["dinic"][2], f["pr"][2]) for fl in datos.values() for f in fl) * 1e3 / 2,
           max(max(f["dinic"][2], f["pr"][2]) for fl in datos.values() for f in fl) * 1e3 * 2]
    axs[1].plot(lim, lim, color=GRIS, lw=1, label="igual tiempo")
    axs[1].set_xlabel("Dinic (ms)"); axs[1].set_ylabel("push-relabel FIFO (ms)")
    axs[1].set_title("Tiempos (mediana de 3 corridas)", fontsize=10)
    axs[1].legend(fontsize=7); axs[1].grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_fases_y_tiempos.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    rng = random.Random(0)
    familias = {
        "escaleras": [escalera(k) for k in (4, 8, 16, 32, 64)],
        "embudo": [embudo(n, rng) for n in (50, 100, 200, 400, 800)],
        "capas al azar": [capas(k, w, 100, rng) for k, w in ((3, 4), (4, 8), (6, 12), (8, 20), (10, 32))],
    }
    datos = {}
    for fam, redes in familias.items():
        print(f"== {fam}")
        datos[fam] = []
        for n, A, s, t in redes:
            r = medir(n, A, s, t)
            E = len(A)
            d, pr = r["dinic"], r["pr"]
            fila = {"V": n, "E": E, **r}
            datos[fam].append(fila)
            emp = pr[1]["saturante"] + pr[1]["no saturante"]
            print(f"V={n:5d} E={E:6d} flujo={d[0]:6d} | Dinic: fases {d[1]['fases']:3d} "
                  f"(2√V+1={2 * math.sqrt(n) + 1:6.1f}, V={n}), examinadas {d[1]['examinadas']:8d} "
                  f"= {d[1]['examinadas'] / (E * math.sqrt(n)):.3f}·E√V = {d[1]['examinadas'] / (n * n * E):.2e}·V²E, "
                  f"{d[2] * 1e3:8.1f} ms")
            print(f"{'':31s}| PR FIFO: empujes {emp:7d} (sat {pr[1]['saturante']}, no sat {pr[1]['no saturante']}), "
                  f"subidas {pr[1]['subidas']:6d}, globales {pr[1]['global']:3d}; "
                  f"(empujes+subidas) = {(emp + pr[1]['subidas']) / n ** 3:.2e}·V³ = "
                  f"{(emp + pr[1]['subidas']) / (E * math.sqrt(n)):.3f}·E√V; aristas examinadas {pr[1]['examinadas']}, "
                  f"{pr[2] * 1e3:8.1f} ms")
    for n, A, s, t in familias["capas al azar"]:
        R = construir(n, A)
        valor, _ = dinic(R, s, t)
        desde_s = sum(c for u, v, c in A if u == s)
        hacia_t = sum(c for u, v, c in A if v == t)
        print(f"capas V={n}: flujo {valor}, capacidad que sale de s {desde_s}, que entra a t {hacia_t}")
    # variación de los tiempos: la misma red, diez corridas
    n, A, s, t = familias["embudo"][2]
    ts = []
    for _ in range(10):
        R = construir(n, A)
        t0 = time.perf_counter()
        push_relabel_fifo(R, s, t)
        ts.append((time.perf_counter() - t0) * 1e3)
    cs = set()
    for _ in range(3):
        cs.add(tuple(sorted(push_relabel_fifo(construir(n, A), s, t)[1].items())))
    print(f"embudo V={n}, 10 corridas de PR: de {min(ts):.1f} a {max(ts):.1f} ms "
          f"(variación {100 * (max(ts) - min(ts)) / min(ts):.0f} %); conteos distintos entre corridas: {len(cs)}")
    fig1(datos)
    fig2(datos)
    guardar_salida()
