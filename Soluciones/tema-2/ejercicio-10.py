"""ejercicio-10: tareas unitarias en m máquinas.

Un conjunto de tareas se puede atender a tiempo si y solo si N_t <= m t
para todo t, y esos conjuntos son los independientes de un matroide.
El goloso maximiza el peso (minimiza la penalización). Dos oráculos:
el conteo, y Hopcroft-Karp (Dinic sobre la red bipartita de turnos).

Uso:
    python3 ejercicio-10.py
    python3 ejercicio-10.py --solo-pruebas
"""

from __future__ import annotations

import argparse
import itertools
import random
import sys
import time
from collections import deque

INF = 10**9


# ---------------------------------------------------------------------------
# Oráculo 1: N_t(S) <= m t para todo t
# ---------------------------------------------------------------------------

def cabe_conteo(S, d, m):
    """True sii N_t(S) <= m t para todo t. O(n)."""
    n = len(d)
    cuenta = [0] * (n + 1)
    for i in S:
        di = d[i] if d[i] <= n else n
        cuenta[di] += 1
    acumulado = 0
    for t in range(1, n + 1):
        acumulado += cuenta[t]
        if acumulado > m * t:
            return False
    return True


# ---------------------------------------------------------------------------
# Red de (a): tareas — turnos (máquina, instante)
# ---------------------------------------------------------------------------

def red_turnos(S, d, m):
    """Red unitaria del emparejamiento: s, tareas, turnos (k, τ), t.

    Capacidades 1. Hay arista tarea i → (k, τ) si τ <= d_i.
    Devuelve (n_vertices, aristas, s, t, n_tareas).
    """
    tareas = list(S)
    ns = len(tareas)
    n = len(d)
    T = n
    n_slots = m * T
    s = 0
    t = 1 + ns + n_slots
    n_vert = t + 1
    aristas = []
    for a, i in enumerate(tareas):
        u = 1 + a
        aristas.append((s, u, 1))
        di = d[i] if d[i] <= n else n
        for tau in range(1, di + 1):
            for k in range(m):
                slot = 1 + ns + (tau - 1) * m + k
                aristas.append((u, slot, 1))
    for slot in range(1 + ns, 1 + ns + n_slots):
        aristas.append((slot, t, 1))
    return n_vert, aristas, s, t, ns


# ---------------------------------------------------------------------------
# Dinic = Hopcroft-Karp sobre esa red
# ---------------------------------------------------------------------------

def _red(n, aristas):
    ady = [[] for _ in range(n)]
    hacia, cap = [], []
    for u, v, c in aristas:
        ady[u].append(len(hacia))
        hacia.append(v)
        cap.append(c)
        ady[v].append(len(hacia))
        hacia.append(u)
        cap.append(0)
    return ady, hacia, cap


def _niveles(ady, hacia, cap, s):
    nivel = [-1] * len(ady)
    nivel[s] = 0
    cola = deque([s])
    while cola:
        u = cola.popleft()
        for e in ady[u]:
            if cap[e] > 0 and nivel[hacia[e]] < 0:
                nivel[hacia[e]] = nivel[u] + 1
                cola.append(hacia[e])
    return nivel


def _empujar(u, x, t, ady, hacia, cap, nivel, it):
    if u == t:
        return x
    while it[u] < len(ady[u]):
        e = ady[u][it[u]]
        v = hacia[e]
        if cap[e] > 0 and nivel[v] == nivel[u] + 1:
            y = _empujar(v, min(x, cap[e]), t, ady, hacia, cap, nivel, it)
            if y > 0:
                cap[e] -= y
                cap[e ^ 1] += y
                return y
        it[u] += 1
    return 0


def dinic(n, aristas, s, t):
    ady, hacia, cap = _red(n, aristas)
    total = 0
    while True:
        nivel = _niveles(ady, hacia, cap, s)
        if nivel[t] < 0:
            return total
        it = [0] * n
        while True:
            y = _empujar(s, INF, t, ady, hacia, cap, nivel, it)
            if y == 0:
                break
            total += y


def cabe_flujo(S, d, m):
    """True sii hay un emparejamiento que cubre S. Hopcroft-Karp / Dinic."""
    if not S:
        return True
    n_vert, aristas, s, t, ns = red_turnos(S, d, m)
    return dinic(n_vert, aristas, s, t) == ns


# ---------------------------------------------------------------------------
# Goloso sobre el matroide
# ---------------------------------------------------------------------------

def goloso(E, w, independiente):
    S = []
    for e in sorted(E, key=lambda e: -w[e]):
        if independiente(S + [e]):
            S.append(e)
    return S


def tareas(d, w, m, oraculo="conteo"):
    """Tareas a tiempo (por peso decreciente) y las rechazadas."""
    E = list(range(len(d)))
    ww = dict(enumerate(w))
    if oraculo == "conteo":
        ind = lambda S, dd=d, mm=m: cabe_conteo(S, dd, mm)
    elif oraculo == "flujo":
        ind = lambda S, dd=d, mm=m: cabe_flujo(S, dd, mm)
    else:
        raise ValueError(oraculo)
    A = goloso(E, ww, ind)
    return A, [i for i in E if i not in A]


def horario(S, d, m):
    """Asigna a cada tarea de S un (máquina, instante), por plazo creciente.

    La p-ésima en ese orden (p desde 0) va al instante 1 + p // m, máquina p % m.
    """
    orden = sorted(S, key=lambda i: d[i])
    asignacion = {}
    for p, i in enumerate(orden):
        tau = 1 + p // m
        k = p % m
        asignacion[i] = (k, tau)
    return asignacion


def penalizacion(rechazadas, w):
    return sum(w[i] for i in rechazadas)


# ---------------------------------------------------------------------------
# Oráculo de fuerza bruta, para instancias chicas
# ---------------------------------------------------------------------------

def optimo_peso(d, w, m):
    """Mayor peso de un conjunto factible, enumerando subconjuntos."""
    n = len(d)
    mejor = 0
    for r in range(n + 1):
        for C in itertools.combinations(range(n), r):
            if cabe_conteo(C, d, m):
                mejor = max(mejor, sum(w[i] for i in C))
    return mejor


# ---------------------------------------------------------------------------
# Pruebas
# ---------------------------------------------------------------------------

def probar_oraculos(semilla=0):
    rng = random.Random(semilla)
    # los dos oráculos coinciden
    for _ in range(80):
        n = rng.randint(1, 7)
        m = rng.randint(1, 3)
        d = [rng.randint(1, n) for _ in range(n)]
        S = [i for i in range(n) if rng.random() < 0.6]
        a, b = cabe_conteo(S, d, m), cabe_flujo(S, d, m)
        assert a == b, (S, d, m, a, b)
    print("80 conjuntos: conteo y flujo coinciden")

    # el goloso coincide con la fuerza bruta
    malas = 0
    for _ in range(200):
        n = rng.randint(1, 7)
        m = rng.randint(1, 3)
        d = [rng.randint(1, n) for _ in range(n)]
        w = [rng.randint(1, 50) for _ in range(n)]
        A, rech = tareas(d, w, m, "conteo")
        A2, rech2 = tareas(d, w, m, "flujo")
        assert set(A) == set(A2)
        pago = penalizacion(rech, w)
        pago_opt = sum(w) - optimo_peso(d, w, m)
        malas += pago != pago_opt
        asg = horario(A, d, m)
        for i, (k, tau) in asg.items():
            assert 1 <= tau <= d[i]
            assert 0 <= k < m
        # un turno, una tarea
        assert len(asg) == len(set(asg.values()))
    print(f"200 instancias, goloso distinto del óptimo: {malas}")
    assert malas == 0


def traza_ejemplo():
    # Seis tareas, dos máquinas. Con una máquina se rechazan la 4 y la 6
    # (penalización 60). Con dos entran todas.
    d = [4, 2, 2, 1, 3, 2]
    w = [90, 70, 50, 40, 30, 20]
    print("ejemplo d =", d, " w =", w)
    for m in (1, 2):
        A, rech = tareas(d, w, m, "conteo")
        print(f"  m = {m}: a tiempo {[i + 1 for i in sorted(A)]}  "
              f"rechazadas {[i + 1 for i in rech]}  "
              f"penalización {penalizacion(rech, w)}")
        asg = horario(A, d, m)
        for i in sorted(A, key=lambda x: asg[x][1]):
            k, tau = asg[i]
            print(f"    tarea {i + 1} -> máquina {k + 1}, instante {tau}  "
                  f"(plazo {d[i]})")


def comparar_oraculos(n=80, m=2, semilla=3):
    rng = random.Random(semilla)
    d = [rng.randint(1, n) for _ in range(n)]
    w = [rng.randint(1, 100) for _ in range(n)]
    t0 = time.perf_counter()
    A1, r1 = tareas(d, w, m, "conteo")
    t_conteo = time.perf_counter() - t0
    t0 = time.perf_counter()
    A2, r2 = tareas(d, w, m, "flujo")
    t_flujo = time.perf_counter() - t0
    assert set(A1) == set(A2)
    print(f"n = {n}, m = {m}: conteo {t_conteo:.4f} s   "
          f"Hopcroft-Karp {t_flujo:.4f} s   "
          f"razón {t_flujo / max(t_conteo, 1e-9):.1f}")
    print(f"  a tiempo {len(A1)}, penalización {penalizacion(r1, w)}")
    return t_conteo, t_flujo


def parse_args(argv):
    p = argparse.ArgumentParser(description="ejercicio-10: tareas en m máquinas")
    p.add_argument("--solo-pruebas", action="store_true")
    p.add_argument("--n", type=int, default=80)
    p.add_argument("--m", type=int, default=2)
    return p.parse_args(argv)


def main(argv=None):
    args = parse_args(argv if argv is not None else sys.argv[1:])
    probar_oraculos()
    if args.solo_pruebas:
        return 0
    print()
    traza_ejemplo()
    print()
    print("tiempos de los dos oráculos sobre la misma instancia al azar")
    comparar_oraculos(n=args.n, m=args.m)
    return 0


if __name__ == "__main__":
    sys.setrecursionlimit(20_000)
    raise SystemExit(main())
