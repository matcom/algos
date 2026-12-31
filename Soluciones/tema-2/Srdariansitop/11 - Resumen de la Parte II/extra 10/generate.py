"""Ejercicio 10 (tema 2, clase 11): tareas unitarias con plazos y penalizaciones en m máquinas.

- (a) La red bipartita tareas -> turnos (máquina, instante), con la tarea i unida a los turnos de
  instante <= d_i. S es factible si y solo si hay un emparejamiento que cubre S.
- (b) El conteo N_t(S) <= m t para todo t, contra el emparejamiento (Hopcroft-Karp) y contra la fuerza
  bruta (todas las asignaciones) en instancias chicas.
- (c) (I3) por fuerza bruta en instancias chicas.
- (d) El goloso del capítulo 10 con tres oráculos: el conteo O(n) por consulta, el conteo con un árbol de
  segmentos O(log n) por consulta, y Hopcroft-Karp sobre la red de (a). Contra la fuerza bruta de la
  penalización mínima, y con tiempos y aristas examinadas.
"""
import builtins
import itertools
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
# Paleta: azul = aceptada / a tiempo, rojo = rechazada / exceso, verde = turnos, naranja = Hopcroft-Karp, gris = referencias.
AZUL, ROJO, VERDE, NARANJA, GRIS = "#2f6fdd", "#d64545", "#2e9e5b", "#e08a1e", "#9aa5b1"


# ---------------------------------------------------------------- (b) el conteo
def cabe_conteo(S, d, m, n):
    """N_t(S) <= m t para t = 0..n, con los plazos truncados a n."""
    cuenta = [0] * (n + 1)
    for i in S:
        if d[i] <= 0:
            return False
        cuenta[min(d[i], n)] += 1
    acumulado = 0
    for t in range(1, n + 1):
        acumulado += cuenta[t]
        if acumulado > m * t:
            return False
    return True


# ---------------------------------------------------------------- (a) la red y Hopcroft-Karp
def hopcroft_karp(S, d, m, n, contador=None):
    """Emparejamiento máximo entre las tareas de S y los turnos (j, tau), tau <= min(d_i, n)."""
    S = list(S)
    T = max([min(d[i], n) for i in S] + [0])
    turnos = m * T                                  # turno (j, tau) -> índice (tau - 1) * m + j
    ady = [list(range(0, m * min(max(d[i], 0), n))) for i in S]
    par_t = [-1] * len(S)
    par_r = [-1] * turnos
    INF = float("inf")

    def bfs():
        dist = [INF] * len(S)
        q = deque()
        for i in range(len(S)):
            if par_t[i] < 0:
                dist[i] = 0
                q.append(i)
        hallado = False
        while q:
            i = q.popleft()
            for r in ady[i]:
                if contador is not None:
                    contador[0] += 1
                j = par_r[r]
                if j < 0:
                    hallado = True
                elif dist[j] == INF:
                    dist[j] = dist[i] + 1
                    q.append(j)
        return hallado, dist

    def dfs(i, dist, it):
        while it[i] < len(ady[i]):
            r = ady[i][it[i]]
            it[i] += 1
            if contador is not None:
                contador[0] += 1
            j = par_r[r]
            if j < 0 or (dist[j] == dist[i] + 1 and dfs(j, dist, it)):
                par_t[i], par_r[r] = r, i
                return True
        dist[i] = INF
        return False

    tam = 0
    while True:
        hallado, dist = bfs()
        if not hallado:
            break
        it = [0] * len(S)
        for i in range(len(S)):
            if par_t[i] < 0 and dfs(i, dist, it):
                tam += 1
    return tam, par_t


def cabe_hk(S, d, m, n, contador=None):
    return hopcroft_karp(S, d, m, n, contador)[0] == len(S)


def cabe_bruta(S, d, m):
    """Prueba todas las maneras de poner las tareas en turnos (instante, máquina) distintos."""
    S = list(S)
    if not S:
        return True
    T = max(max(d[i] for i in S), 0)
    turnos = [(tau, j) for tau in range(1, T + 1) for j in range(m)]
    for asign in itertools.permutations(turnos, len(S)):
        if all(asign[k][0] <= d[i] for k, i in enumerate(S)):
            return True
    return False


# ---------------------------------------------------------------- árbol de segmentos: holgura m t - N_t
class Holgura:
    """Mantiene h(t) = m t - N_t(A) para t = 1..n. Agregar una tarea de plazo d resta 1 en [d, n]."""

    def __init__(self, m, n):
        self.n = n
        self.mn = [0] * (4 * n)
        self.lz = [0] * (4 * n)
        self._armar(1, 1, n, m)

    def _armar(self, v, a, b, m):
        if a == b:
            self.mn[v] = m * a
            return
        c = (a + b) // 2
        self._armar(2 * v, a, c, m)
        self._armar(2 * v + 1, c + 1, b, m)
        self.mn[v] = min(self.mn[2 * v], self.mn[2 * v + 1])

    def _sumar(self, v, a, b, l, r, x):
        if r < a or b < l:
            return
        if l <= a and b <= r:
            self.mn[v] += x
            self.lz[v] += x
            return
        c = (a + b) // 2
        self._sumar(2 * v, a, c, l, r, x)
        self._sumar(2 * v + 1, c + 1, b, l, r, x)
        self.mn[v] = min(self.mn[2 * v], self.mn[2 * v + 1]) + self.lz[v]

    def _minimo(self, v, a, b, l, r):
        if r < a or b < l:
            return float("inf")
        if l <= a and b <= r:
            return self.mn[v]
        c = (a + b) // 2
        return min(self._minimo(2 * v, a, c, l, r), self._minimo(2 * v + 1, c + 1, b, l, r)) + self.lz[v]

    def cabe_con(self, dx):
        return dx >= 1 and self._minimo(1, 1, self.n, min(dx, self.n), self.n) >= 1

    def agregar(self, dx):
        self._sumar(1, 1, self.n, min(dx, self.n), self.n, -1)


# ---------------------------------------------------------------- (d) el goloso
def goloso(d, w, m, oraculo, contador=None):
    n = len(d)
    orden = sorted(range(n), key=lambda i: -w[i])
    A, rechazadas = [], []
    if oraculo == "arbol":
        H = Holgura(m, n)
    for i in orden:
        if oraculo == "conteo":
            ok = cabe_conteo(A + [i], d, m, n)
        elif oraculo == "hk":
            ok = cabe_hk(A + [i], d, m, n, contador)
        else:
            ok = H.cabe_con(d[i])
            if ok:
                H.agregar(d[i])
        (A if ok else rechazadas).append(i)
    return A, rechazadas


def penalizacion_minima(d, w, m):
    n = len(d)
    mejor = sum(w)
    for r in range(n + 1):
        for S in itertools.combinations(range(n), r):
            if cabe_conteo(S, d, m, n):
                mejor = min(mejor, sum(w) - sum(w[i] for i in S))
    return mejor


def horario(A, d, m):
    """Asigna las tareas aceptadas en orden de plazo, m por instante."""
    turno = {}
    for k, i in enumerate(sorted(A, key=lambda i: d[i])):
        turno[i] = (k // m + 1, k % m + 1)
    return turno


# ---------------------------------------------------------------- figuras
def fig1(nombres, d, w, m, A, rech):
    n = len(d)
    T = max(d)
    tam, par = hopcroft_karp(list(range(n)), d, m, n)
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.6), gridspec_kw={"width_ratios": [1.3, 1]})
    ax = axs[0]
    yt = {i: n - 1 - k for k, i in enumerate(range(n))}
    turnos = [(tau, j) for tau in range(1, T + 1) for j in range(1, m + 1)]
    yr = {t: (n - 1) * (1 - k / (len(turnos) - 1)) for k, t in enumerate(turnos)}
    for i in range(n):
        for tau in range(1, d[i] + 1):
            for j in range(1, m + 1):
                ax.plot([0, 1], [yt[i], yr[(tau, j)]], color=GRIS, lw=0.6, alpha=.6, zorder=1)
    hor = horario(A, d, m)
    for i, (tau, j) in hor.items():
        ax.plot([0, 1], [yt[i], yr[(tau, j)]], color=AZUL, lw=2.6, zorder=2)
    for i in range(n):
        c = AZUL if i in A else ROJO
        ax.scatter([0], [yt[i]], s=420, color=c, zorder=3)
        ax.text(0, yt[i], nombres[i], ha="center", va="center", color="white", weight="bold", zorder=4)
        ax.text(-0.08, yt[i], f"d={d[i]}, w={w[i]}", ha="right", va="center", fontsize=8)
    for (tau, j), y in yr.items():
        ax.scatter([1], [y], s=420, color=VERDE, zorder=3, marker="s")
        ax.text(1.08, y, f"máquina {j}, instante {tau}", ha="left", va="center", fontsize=8)
    ax.set_xlim(-0.6, 1.7); ax.axis("off")
    ax.set_title(f"(a) Tareas y turnos (m = {m}); azul: el horario de las aceptadas, rojo: rechazadas", fontsize=9)
    ax = axs[1]
    ts = list(range(0, T + 1))
    N = [sum(1 for i in A if d[i] <= t) for t in ts]
    Ntodas = [sum(1 for i in range(n) if d[i] <= t) for t in ts]
    ax.plot(ts, [m * t for t in ts], "^-", color=VERDE, lw=2, label="m·t (turnos hasta t)")
    ax.plot(ts, N, "o-", color=AZUL, label="N_t de las aceptadas")
    ax.plot(ts, Ntodas, "s--", color=ROJO, label="N_t de todas")
    ax.set_xlabel("t"); ax.set_ylabel("tareas con plazo ≤ t"); ax.set_xticks(ts)
    ax.set_title("(b) Factible ⇔ N_t(S) ≤ m·t para todo t", fontsize=9)
    ax.legend(fontsize=8); ax.grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_turnos_y_conteo.png"), dpi=130)
    plt.close(fig)


def fig2(ns, tiempos, examinadas):
    fig, axs = plt.subplots(1, 2, figsize=(10.4, 3.9))
    for nombre, c, mk in (("conteo", AZUL, "o"), ("arbol", VERDE, "^"), ("hk", NARANJA, "s")):
        etiqueta = {"conteo": "conteo, O(n) por consulta", "arbol": "conteo con árbol de segmentos, O(log n)",
                    "hk": "Hopcroft-Karp sobre la red de (a)"}[nombre]
        xs = [n for n, t in zip(ns, tiempos[nombre]) if t is not None]
        ys = [t for t in tiempos[nombre] if t is not None]
        axs[0].loglog(xs, ys, mk + "-", color=c, label=etiqueta)
    axs[0].set_xlabel("n"); axs[0].set_ylabel("tiempo total del goloso (s)")
    axs[0].set_title("Los tres oráculos (m = 3)", fontsize=10)
    axs[0].legend(fontsize=7); axs[0].grid(alpha=.3, which="both")
    xs = [n for n, e in zip(ns, examinadas) if e is not None]
    ys = [e for e in examinadas if e is not None]
    axs[1].loglog(xs, ys, "s-", color=NARANJA, label="Hopcroft-Karp: aristas examinadas")
    axs[1].loglog(xs, [3 * n ** 3 for n in xs], "--", color=ROJO, label="m n³")
    axs[1].loglog(xs, [n ** 2 for n in xs], ":", color=AZUL, label="n² (el conteo)")
    axs[1].set_xlabel("n"); axs[1].set_title("Trabajo de Hopcroft-Karp en todo el goloso", fontsize=10)
    axs[1].legend(fontsize=7); axs[1].grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_oraculos.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    rng = random.Random(0)
    # ejemplo
    nombres = list("abcdefgh")
    d = [1, 1, 2, 1, 2, 3, 2, 3]
    w = [70, 60, 50, 40, 30, 25, 20, 10]
    m = 2
    print(f"ejemplo, m = {m}: " + ", ".join(f"{x}(d={a}, w={b})" for x, a, b in zip(nombres, d, w)))
    A = []
    for i in sorted(range(8), key=lambda i: -w[i]):
        ok = cabe_conteo(A + [i], d, m, 8)
        Ns = [sum(1 for j in A + [i] if d[j] <= t) for t in range(1, 4)]
        print(f"    {nombres[i]} (d={d[i]}, w={w[i]}): N_1..N_3 = {Ns} contra m·t = {[m * t for t in range(1, 4)]} "
              f"-> {'se acepta' if ok else 'se rechaza'}")
        if ok:
            A.append(i)
    rech = [i for i in range(8) if i not in A]
    hor = horario(A, d, m)
    print(f"    aceptadas {[nombres[i] for i in A]}, rechazadas {[nombres[i] for i in rech]}, "
          f"penalización {sum(w[i] for i in rech)} (fuerza bruta {penalizacion_minima(d, w, m)})")
    print("    horario: " + "; ".join(f"{nombres[i]} -> máquina {j}, instante {tau}"
                                     for i, (tau, j) in sorted(hor.items(), key=lambda x: x[1])))
    tam, _ = hopcroft_karp(A, d, m, 8)
    print(f"    Hopcroft-Karp sobre las aceptadas: emparejamiento de tamaño {tam} = |A| = {len(A)}; "
          f"con todas: {hopcroft_karp(list(range(8)), d, m, 8)[0]}")
    fig1(nombres, d, w, m, A, rech)
    # (b) conteo contra emparejamiento y contra fuerza bruta
    dif_hk = dif_b = 0
    for _ in range(3000):
        n = rng.randint(0, 7)
        mm = rng.randint(1, 3)
        dd = [rng.randint(0, 5) for _ in range(n)]
        S = [i for i in range(n) if rng.random() < 0.7]
        c = cabe_conteo(S, dd, mm, n)
        dif_hk += c != cabe_hk(S, dd, mm, n)
        if len(S) <= 5:
            dif_b += c != cabe_bruta(S, dd, mm)
    print(f"(b) conteo contra Hopcroft-Karp: {dif_hk} diferencias en 3000 conjuntos (hasta 7 tareas, m de 1 a 3, "
          f"plazos 0..5); contra la fuerza bruta (hasta 5 tareas): {dif_b}")
    # (c) (I3) exhaustivo
    fallas, inst = 0, 0
    for _ in range(400):
        n = rng.randint(1, 6)
        mm = rng.randint(1, 3)
        dd = [rng.randint(1, 4) for _ in range(n)]
        F = [frozenset(S) for r in range(n + 1) for S in itertools.combinations(range(n), r)
             if cabe_conteo(S, dd, mm, n)]
        Fs = set(F)
        inst += 1
        fallas += any(len(X) < len(Y) and not any(X | {e} in Fs for e in Y - X) for X in F for Y in F)
    print(f"(c) (I3) comprobado en {inst} instancias al azar (hasta 6 tareas, m de 1 a 3): {fallas} fallas")
    # (d) el goloso contra la fuerza bruta, con los tres oráculos
    malos = {"conteo": 0, "arbol": 0, "hk": 0}
    for _ in range(500):
        n = rng.randint(1, 9)
        mm = rng.randint(1, 3)
        dd = [rng.randint(1, n) for _ in range(n)]
        ww = [rng.randint(1, 50) for _ in range(n)]
        opt = penalizacion_minima(dd, ww, mm)
        for o in malos:
            A, R = goloso(dd, ww, mm, o)
            malos[o] += sum(ww[i] for i in R) != opt
    print(f"(d) goloso contra la penalización mínima por fuerza bruta, 500 instancias (hasta 9 tareas): "
          f"diferencias {malos}")
    # tiempos
    ns = [50, 100, 200, 400, 800, 1600, 3200]
    tiempos = {"conteo": [], "arbol": [], "hk": []}
    examinadas = []
    m = 3
    for n in ns:
        dd = [rng.randint(1, max(1, n // m)) for _ in range(n)]
        ww = [rng.randint(1, 1000) for _ in range(n)]
        res = {}
        for o in ("conteo", "arbol", "hk"):
            if o == "hk" and n > 200 or o == "conteo" and n > 1600:
                tiempos[o].append(None)
                continue
            cont = [0]
            t0 = time.perf_counter()
            A, R = goloso(dd, ww, m, o, cont if o == "hk" else None)
            tiempos[o].append(time.perf_counter() - t0)
            res[o] = sorted(A)
            if o == "hk":
                examinadas.append(cont[0])
        if "hk" not in res:
            examinadas.append(None)
        assert all(v == res["arbol"] for v in res.values())
        print(f"    n = {n:5d}, m = {m}: " + "; ".join(
            f"{o} {t:.4f} s" for o, t in ((o, tiempos[o][-1]) for o in tiempos) if t is not None)
              + (f"; Hopcroft-Karp examinó {examinadas[-1]} aristas" if examinadas[-1] is not None else ""))
    fig2(ns, tiempos, examinadas)
    guardar_salida()
