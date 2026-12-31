"""Ejercicio 9 (tema 2, clase 9): una familia que dispara los empujes no saturantes.

- El "carrusel" C(L, K): una cadena x1 -> ... -> xL -> t de capacidad K^2 y K alimentadores
  y_j, cada uno con capacidad K desde s y K aristas paralelas y_j -> x1 de capacidad 1.
- Con la regla del `generico` del capítulo (activo de menor número; la cadena va numerada
  antes que los alimentadores), cada unidad baja la cadena entera: L(K^2 - 1) no
  saturantes, que con L = K es Theta(V E).
- `generico_con_regla` repite el bucle del genérico con otras reglas de elección (y cuenta lo
  que sube el potencial de la §8 por cada causa); con la regla 'menor número' coincide
  operación por operación con el `generico` del capítulo.
- Compara con la cota 4V^2(V + E) de la §8 y con otras familias y reglas.
"""
import builtins
import itertools
import math
import os
import random
import sys
import time
from collections import deque

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch
from PIL import Image

sys.setrecursionlimit(10_000)
_SALIDA = []


def print(*a, **k):
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


def guardar_salida():
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: naranja = carrusel con la regla del capítulo, azules = otras reglas, rojo = cota
# 4V^2(V + E), gris = referencia V E; en el desglose del potencial: gris oscuro = subida por
# reetiquetados, verde = subida por saturantes que activan, verde claro = no saturantes.
NARANJA, ROJO, GRIS, OSCURO, VERDE, VERDE_CLARO = "#e08a1e", "#d64545", "#9aa5b1", "#555555", "#2e9e5b", "#a7d7b8"
AZULES = {"mayor número": "#1f3f8f", "mayor altura": "#4a78c2", "FIFO": "#7fb3e6", "menor altura": "#9b59b6"}


# --- código del capítulo 14 (copiado sin cambios) ------------------------------------
class Red:
    """Red residual. La arista k llega a dst[k] con capacidad residual cap[k].
    Se guardan en pares: la inversa de k es k ^ 1, con capacidad residual 0 al
    principio."""

    def __init__(self, n):
        self.n = n
        self.ady = [[] for _ in range(n)]   # aristas que salen de cada vértice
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


def invariante(R, h):
    for u in range(R.n):
        for k in R.ady[u]:
            if R.cap[k] > 0:
                assert h[u] <= h[R.dst[k]] + 1, f"arista residual ({u}, {R.dst[k]})"


def generico(R, s, t, h_s=None, vigilar=False, diario=None):
    n, dst, cap = R.n, R.dst, R.cap
    h, e = [0] * n, [0] * n
    h[s] = n if h_s is None else h_s
    for k in R.ady[s]:                       # saturar todo lo que sale de s
        e[dst[k]] += cap[k]
        cap[k ^ 1] += cap[k]
        cap[k] = 0
    cuenta = {"reetiquetar": 0, "saturante": 0, "no saturante": 0}
    op = "inicio"
    while True:
        if vigilar:
            invariante(R, h)
        if diario is not None:
            diario.append((op, h[:], e[:], cap[:]))
        activos = [v for v in range(n) if v not in (s, t) and e[v] > 0]
        if not activos:
            return e[t], h, cuenta
        u = activos[0]
        for k in R.ady[u]:
            v = dst[k]
            if cap[k] > 0 and h[u] == h[v] + 1:          # admisible: empujar
                d = min(e[u], cap[k])
                cap[k] -= d; cap[k ^ 1] += d
                e[u] -= d; e[v] += d
                op = "saturante" if cap[k] == 0 else "no saturante"
                break
        else:                                            # ninguna: reetiquetar
            h[u] = 1 + min(h[dst[k]] for k in R.ady[u] if cap[k] > 0)
            op = "reetiquetar"
        cuenta[op] += 1


def corte_minimo_bruto(n, aristas, s, t):
    otros = [v for v in range(n) if v not in (s, t)]
    return min(sum(c for u, v, c in aristas if u in S and v not in S)
               for k in range(len(otros) + 1)
               for S in ({s, *X} for X in itertools.combinations(otros, k)))


def aleatoria(n, m, cmax, rng):
    return [(*rng.sample(range(n), 2), rng.randint(1, cmax)) for _ in range(m)]


def distancia(n, aristas, s, t):
    """La distancia de s a t en la red original, por BFS (n si no hay camino)."""
    vecinos = [[] for _ in range(n)]
    for u, v, c in aristas:
        vecinos[u].append(v)
    d = {s: 0}
    cola = deque([s])
    while cola:
        u = cola.popleft()
        for v in vecinos[u]:
            if v not in d:
                d[v] = d[u] + 1
                cola.append(v)
    return d.get(t, n)


def capas(k, w, cmax, rng):
    """s, k capas de w vértices con aristas solo de una capa a la siguiente, t."""
    n, A = 2 + k * w, []
    capa = lambda i: range(1 + i * w, 1 + (i + 1) * w)
    A += [(0, v, rng.randint(1, cmax)) for v in capa(0)]
    A += [(u, v, rng.randint(1, cmax)) for i in range(k - 1)
          for u in capa(i) for v in capa(i + 1) if rng.random() < 0.5]
    A += [(u, n - 1, rng.randint(1, cmax)) for u in capa(k - 1)]
    return n, A


def mayor_etiqueta(R, s, t, gap=False, global_cada=None):
    n, dst, cap, ady = R.n, R.dst, R.cap, R.ady
    h, e, actual = [0] * n, [0] * n, [0] * n
    h[s] = n
    cubeta = [[] for _ in range(2 * n)]      # cubeta[k]: activos con altura k
    en_altura = [0] * (2 * n)                # vértices distintos de s con altura k
    cuenta = {"reetiquetar": 0, "saturante": 0, "no saturante": 0, "global": 0}

    def empujar(u, k, d):
        v = dst[k]
        cap[k] -= d; cap[k ^ 1] += d
        if e[v] == 0 and v != s and v != t:
            cubeta[h[v]].append(v)
        e[u] -= d; e[v] += d

    def mover(v, nueva):                     # cambia la altura y lleva la cuenta
        if h[v] < n: en_altura[h[v]] -= 1
        h[v] = nueva
        if nueva < n: en_altura[nueva] += 1
        actual[v] = 0
        if e[v] > 0 and v != t:
            cubeta[nueva].append(v)

    def relabel_global():            # h(v) = distancia residual a t, o a s más n
        nueva = [None] * n
        for raiz, base in ((t, 0), (s, n)):
            nueva[raiz] = base
            cola = deque([raiz])
            while cola:
                v = cola.popleft()
                for k in ady[v]:
                    u = dst[k]               # la arista residual es u -> v: k ^ 1
                    if cap[k ^ 1] > 0 and nueva[u] is None:
                        nueva[u] = nueva[v] + 1
                        cola.append(u)
        for v in range(n):                   # el que no llega a nadie: 2n - 1
            if v not in (s, t) and (nueva[v] or 2 * n - 1) > h[v]:
                mover(v, nueva[v] or 2 * n - 1)
        cuenta["global"] += 1

    en_altura[0] = n - 1
    for k in ady[s]:
        empujar(s, k, cap[k])
    if global_cada:
        relabel_global()
    alto, desde_global = 2 * n - 1, 0
    while alto >= 0:
        if not cubeta[alto]:
            alto -= 1
            continue
        u = cubeta[alto].pop()
        if h[u] != alto or e[u] == 0:        # entrada vieja: ya se movió
            continue
        while e[u] > 0:
            if actual[u] == len(ady[u]):
                viejo = h[u]
                mover(u, 1 + min(h[dst[k]] for k in ady[u] if cap[k] > 0))
                cuenta["reetiquetar"] += 1
                desde_global += 1
                if gap and viejo < n and en_altura[viejo] == 0:   # el hueco
                    for w in range(n):
                        if w != s and viejo < h[w] < n:
                            mover(w, n + 1)
                alto = max(alto, h[u])
                break
            k = ady[u][actual[u]]
            if cap[k] > 0 and h[u] == h[dst[k]] + 1:
                empujar(u, k, min(e[u], cap[k]))
                cuenta["saturante" if cap[k] == 0 else "no saturante"] += 1
            else:
                actual[u] += 1
        if global_cada and desde_global >= global_cada * n:
            relabel_global()
            desde_global, alto = 0, 2 * n - 1
    return e[t], cuenta


def dinic(R, s, t):                          # el del capítulo 13, sobre esta Red
    n, dst, cap, ady = R.n, R.dst, R.cap, R.ady
    total = 0
    while True:
        nivel = [-1] * n
        nivel[s] = 0
        cola = deque([s])
        while cola:
            u = cola.popleft()
            for k in ady[u]:
                if cap[k] > 0 and nivel[dst[k]] < 0:
                    nivel[dst[k]] = nivel[u] + 1
                    cola.append(dst[k])
        if nivel[t] < 0:
            return total
        actual = [0] * n

        def bloquear(u, f):
            if u == t:
                return f
            while actual[u] < len(ady[u]):
                k = ady[u][actual[u]]
                v = dst[k]
                if cap[k] > 0 and nivel[v] == nivel[u] + 1:
                    d = bloquear(v, min(f, cap[k]))
                    if d:
                        cap[k] -= d; cap[k ^ 1] += d
                        return d
                actual[u] += 1
            return 0

        while (f := bloquear(s, math.inf)):
            total += f


def embudo(n, r):
    A = [(u, v, c) for u, v, c in aleatoria(n, 4 * n, 100, r)
         if v != 0 and u != n - 1]       # nada entra a s ni sale de t
    A += [(0, v, 100) for v in r.sample(range(1, n - 1), n // 4)]
    A += [(u, n - 1, r.randint(1, 100)) for u in r.sample(range(1, n - 1), 5)]
    return A


def carrusel(L, K):
    """s = 0, cadena x1..xL = 1..L, alimentadores y1..yK = L+1..L+K, t = L+K+1."""
    n = L + K + 2
    t = n - 1
    A = [(i, i + 1, K * K) for i in range(1, L)] + [(L, t, K * K)]
    A += [(0, L + j, K) for j in range(1, K + 1)]
    A += [(L + j, 1, 1) for j in range(1, K + 1) for _ in range(K)]
    return n, A


def generico_con_regla(n, A, regla="menor número"):
    """El bucle del genérico (§2) con otra regla de elección. Devuelve el valor, las cuentas y
    lo que sube el potencial Phi = suma de alturas de activos por reetiquetados y por empujes
    saturantes que activan a alguien."""
    R = red_de(n, A)
    s, t = 0, n - 1
    dst, cap = R.dst, R.cap
    h, e = [0] * n, [0] * n
    h[s] = n
    llegada, reloj = {}, [0]

    def activar(v):
        if v not in (s, t) and e[v] > 0 and v not in llegada:
            reloj[0] += 1
            llegada[v] = reloj[0]

    for k in R.ady[s]:
        d = cap[k]
        cap[k] -= d; cap[k ^ 1] += d
        e[dst[k]] += d
        activar(dst[k])
    cu = {"reetiquetar": 0, "saturante": 0, "no saturante": 0}
    sube_r = sube_s = 0
    elegir = {
        "menor número": lambda act: min(act),
        "mayor número": lambda act: max(act),
        "menor altura": lambda act: min(act, key=lambda v: (h[v], v)),
        "mayor altura": lambda act: max(act, key=lambda v: (h[v], -v)),
        "FIFO": lambda act: min(act, key=lambda v: llegada[v]),
    }[regla]
    while llegada:
        u = elegir(list(llegada))
        for k in R.ady[u]:
            v = dst[k]
            if cap[k] > 0 and h[u] == h[v] + 1:
                d = min(e[u], cap[k])
                cap[k] -= d; cap[k ^ 1] += d
                nuevo = v not in (s, t) and e[v] == 0
                e[u] -= d; e[v] += d
                if e[u] == 0:
                    del llegada[u]
                if nuevo:
                    activar(v)
                if cap[k] == 0:
                    cu["saturante"] += 1
                    if nuevo:
                        sube_s += h[v]
                else:
                    cu["no saturante"] += 1
                break
        else:
            viejo = h[u]
            h[u] = 1 + min(h[dst[k]] for k in R.ady[u] if cap[k] > 0)
            cu["reetiquetar"] += 1
            sube_r += h[u] - viejo
    return e[t], cu, sube_r, sube_s


REGLAS = ["menor número", "mayor número", "menor altura", "mayor altura", "FIFO"]


def cota(n, E):
    return 4 * n * n * (n + E)


def fig1():
    """El carrusel con L = K = 4, a las alturas finales del genérico."""
    L = K = 4
    n, A = carrusel(L, K)
    R = red_de(n, A)
    _, h, _ = generico(R, 0, n - 1)
    t = n - 1
    pos = {0: (0, h[0])}
    for j in range(1, K + 1):
        pos[L + j] = (1.3 + .55 * (j - 1), h[L + j])
    for i in range(1, L + 1):
        pos[i] = (4.2 + .9 * (i - 1), h[i])
    pos[t] = (4.2 + .9 * L, 0)
    fig, ax = plt.subplots(figsize=(10, 4.8))
    for j in range(1, K + 1):
        ax.add_patch(FancyArrowPatch(pos[0], pos[L + j], arrowstyle="-|>", mutation_scale=11, color=GRIS,
                                     lw=1.2, shrinkA=13, shrinkB=13))
        for q in range(K):
            ax.add_patch(FancyArrowPatch(pos[L + j], pos[1], arrowstyle="-|>", mutation_scale=9, color=VERDE,
                                         lw=.9, shrinkA=13, shrinkB=13,
                                         connectionstyle=f"arc3,rad={-.12 + .08 * q}"))
    for i in range(1, L + 1):
        ax.add_patch(FancyArrowPatch(pos[i], pos[i + 1] if i < L else pos[t], arrowstyle="-|>", mutation_scale=13,
                                     color=NARANJA, lw=2.4, shrinkA=13, shrinkB=13))
    nombres = {0: "s", t: "t", **{i: f"x{i}" for i in range(1, L + 1)}, **{L + j: f"y{j}" for j in range(1, K + 1)}}
    for v, (x, y) in pos.items():
        ax.scatter([x], [y], s=480, c="#444444", zorder=5, edgecolors="white", linewidths=2)
        ax.text(x, y, nombres[v], color="white", ha="center", va="center", fontsize=8.5, weight="bold", zorder=6)
    ax.text(2.1, 7.0, f"K = {K} alimentadores:\ncapacidad K desde s,\nK aristas paralelas de\ncapacidad 1 hacia x1 (verdes)",
            fontsize=8.5, ha="center")
    ax.text(6.4, 4.5, f"cadena de L = {L} aristas de\ncapacidad K² = {K * K} hasta t (naranja)", fontsize=8.5, ha="center")
    ax.set_xlim(-.5, 8.6); ax.set_ylim(-.8, max(h) + 1.2); ax.set_xticks([])
    ax.set_ylabel("altura al terminar"); ax.grid(alpha=.25, axis="y")
    ax.set_title(f"El carrusel C(L, K) con L = K = {L}: cada unidad que entra a x1 baja los {L} escalones",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_carrusel.png"), dpi=130)
    plt.close(fig)


def fig2(filas):
    fig, ax = plt.subplots(figsize=(8, 4.8))
    Vs = [f["V"] for f in filas]
    ax.plot(Vs, [cota(f["V"], f["E"]) for f in filas], "s--", color=ROJO, label="cota 4V²(V + E) de la §8")
    ax.plot(Vs, [f["V"] * f["E"] for f in filas], ":", color=GRIS, label="V · E")
    for regla in REGLAS:
        col = NARANJA if regla == "menor número" else AZULES[regla]
        if all(f["nosat"][regla] == 0 for f in filas):     # no se puede dibujar en escala log
            ax.plot([], [], " ", label=f"carrusel L = K, regla {regla}: 0 no saturantes en todos")
            continue
        ax.plot(Vs, [f["nosat"][regla] for f in filas], "o-", color=col,
                lw=2.4 if regla == "menor número" else 1.3,
                label=f"carrusel L = K, regla {regla}" + (" (la del capítulo)" if regla == "menor número" else ""))
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel("V"); ax.set_ylabel("empujes no saturantes")
    ax.set_title("El carrusel con la regla del capítulo crece como V · E", fontsize=10)
    ax.legend(fontsize=7.5); ax.grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_no_saturantes.png"), dpi=130)
    plt.close(fig)


def fig3(filas):
    fig, ax = plt.subplots(figsize=(8, 4.4))
    x = range(len(filas))
    ancho = .27
    ax.bar([i - ancho for i in x], [f["sube_r"] for f in filas], width=ancho, color=OSCURO,
           label="Φ sube por reetiquetados")
    ax.bar(list(x), [f["sube_s"] for f in filas], width=ancho, color=VERDE,
           label="Φ sube por saturantes que activan")
    ax.bar([i + ancho for i in x], [f["nosat"]["menor número"] for f in filas], width=ancho, color=VERDE_CLARO,
           label="no saturantes")
    ax.set_xticks(list(x)); ax.set_xticklabels([f"K = {f['K']}" for f in filas])
    ax.set_yscale("log"); ax.set_ylabel("cantidad")
    ax.set_title("Qué parte del potencial pagan los no saturantes del carrusel (L = K)", fontsize=10)
    ax.legend(fontsize=8); ax.grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_potencial.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    # 1. la regla 'menor número' de generico_con_regla es la del capítulo
    r = random.Random(9)
    for _ in range(500):
        n = r.randint(2, 8)
        A = aleatoria(n, r.randint(0, 16), r.choice([1, 3, 10]), r)
        v1, _, c1 = generico(red_de(n, A), 0, n - 1)
        v2, c2, _, _ = generico_con_regla(n, A, "menor número")
        assert v1 == v2 and c1 == c2
        o = corte_minimo_bruto(n, A, 0, n - 1)
        for regla in REGLAS:
            assert generico_con_regla(n, A, regla)[0] == o
    print("generico_con_regla: con 'menor número' cuenta lo mismo que el generico del capítulo en 500 redes; "
          "con las cinco reglas el flujo coincide con el oráculo")
    # 2. fórmula exacta en el carrusel
    for L in range(1, 13):
        for K in range(1, 13):
            n, A = carrusel(L, K)
            v, _, c = generico(red_de(n, A), 0, n - 1)
            assert v == K * K and c["no saturante"] == L * (K * K - 1), (L, K, c)
    print("carrusel C(L, K), 1 <= L, K <= 12: el generico del capítulo da flujo K^2 y exactamente "
          "L (K^2 - 1) empujes no saturantes")
    # 3. L = K creciente
    filas = []
    print("   K     V      E   no sat.  no sat./(V E)  no sat./cota   reetiq.  saturantes  sube_r  sube_s")
    for K in (4, 8, 16, 24, 32, 48):
        n, A = carrusel(K, K)
        fila = {"K": K, "V": n, "E": len(A), "nosat": {}}
        for regla in REGLAS:
            v, cu, sr, ss = generico_con_regla(n, A, regla)
            assert v == K * K
            fila["nosat"][regla] = cu["no saturante"]
            if regla == "menor número":
                fila.update(cu=cu, sube_r=sr, sube_s=ss)
        filas.append(fila)
        c = fila["cu"]
        print(f"{K:4} {n:5} {len(A):6} {c['no saturante']:9} {c['no saturante'] / (n * len(A)):13.3f} "
              f"{c['no saturante'] / cota(n, len(A)):13.5f} {c['reetiquetar']:9} {c['saturante']:11} "
              f"{fila['sube_r']:7} {fila['sube_s']:7}")
    print("otras reglas en el carrusel L = K (no saturantes):")
    for f in filas:
        print(f"  K = {f['K']:2}: " + ", ".join(f"{rg}: {f['nosat'][rg]}" for rg in REGLAS))
    # 4. cuánto paga cada saturante que activa a x1
    f = filas[-1]
    print(f"K = {f['K']}: lo que suben los saturantes que activan, por saturante: "
          f"{f['sube_s'] / f['cu']['saturante']:.1f} (L = {f['K']}, 2V - 1 = {2 * f['V'] - 1}); "
          f"saturantes / (2VE) = {f['cu']['saturante'] / (2 * f['V'] * f['E']):.4f}; "
          f"reetiquetados / (2V^2) = {f['cu']['reetiquetar'] / (2 * f['V'] ** 2):.3f}")
    fig1(); fig2(filas); fig3(filas)
    guardar_salida()
