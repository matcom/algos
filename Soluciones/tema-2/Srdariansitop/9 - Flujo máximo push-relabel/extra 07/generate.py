"""Ejercicio 7 (tema 2, clase 9): el corte mínimo en la red residual, al terminar y antes.

- Al terminar el `generico` del capítulo: S = vértices alcanzables desde s en la residual, y
  también S' = vértices que no llegan a t; los dos son cortes de capacidad igual al flujo, y
  coinciden con el corte mínimo por fuerza bruta.
- Antes de terminar: busca en el `diario` el primer estado en que ningún activo llega a t,
  comprueba que ahí e(t) ya es el valor final y que S' es un corte mínimo, y mide qué parte
  de las operaciones sobra después de ese momento.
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

# Paleta: azul = lado S del corte, naranja = lado T, rojo = aristas del corte (saturadas),
# gris = otras aristas; verde = e(t), morado = momento en que ya se puede leer el corte.
AZUL, NARANJA, ROJO, GRIS, VERDE, MORADO = "#2f6fdd", "#e08a1e", "#d64545", "#9aa5b1", "#2e9e5b", "#8e44ad"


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


def alcanzables_desde(R, cap, s):
    vistos, cola = {s}, deque([s])
    while cola:
        u = cola.popleft()
        for k in R.ady[u]:
            if cap[k] > 0 and R.dst[k] not in vistos:
                vistos.add(R.dst[k]); cola.append(R.dst[k])
    return vistos


def llegan_a(R, cap, t):
    vistos, cola = {t}, deque([t])
    while cola:
        v = cola.popleft()
        for k in R.ady[v]:
            u = R.dst[k]
            if cap[k ^ 1] > 0 and u not in vistos:
                vistos.add(u); cola.append(u)
    return vistos


def capacidad(A, S):
    return sum(c for u, v, c in A if u in S and v not in S)


def analizar(n, A, oraculo=True):
    R = red_de(n, A)
    diario = []
    valor, _, _ = generico(R, 0, n - 1, diario=diario)
    s, t = 0, n - 1
    _, h, e, cap = diario[-1]
    S1 = alcanzables_desde(R, cap, s)
    S2 = set(range(n)) - llegan_a(R, cap, t)
    assert t not in S1 and s in S2
    assert capacidad(A, S1) == valor == capacidad(A, S2)
    if oraculo:
        assert valor == corte_minimo_bruto(n, A, s, t)
    # el primer estado en que ningún activo llega a t
    primero = None
    for i, (op, h, e, cap) in enumerate(diario):
        L = llegan_a(R, cap, t)
        activos = [v for v in range(n) if v not in (s, t) and e[v] > 0]
        if all(v not in L for v in activos):
            Sp = set(range(n)) - L
            assert s in Sp
            assert e[t] == valor == capacidad(A, Sp), "el corte temprano no es mínimo"
            # todos los vértices de T distintos de t tienen exceso 0
            assert all(e[v] == 0 for v in L if v != t)
            primero = (i, Sp, e[t])
            break
    return valor, len(diario) - 1, primero, diario, R


EJEMPLO = [(0, 1, 4), (0, 2, 2), (1, 3, 3), (1, 2, 1), (2, 3, 1), (2, 4, 1), (3, 4, 2)]
NOM = "sabct"
POS = {0: (0, 0), 1: (1.6, 1.1), 2: (1.6, -1.1), 3: (3.2, 1.1), 4: (4.8, 0)}


def fig1():
    valor, total, (i0, Sp, et), diario, R = analizar(5, EJEMPLO)
    op, h, e, cap = diario[i0]
    f = [cap[2 * j + 1] for j in range(len(EJEMPLO))]
    fig, ax = plt.subplots(figsize=(8, 4.6))
    for (u, v, c), x in zip(EJEMPLO, f):
        corte = u in Sp and v not in Sp
        ax.add_patch(FancyArrowPatch(POS[u], POS[v], arrowstyle="-|>", mutation_scale=15,
                                     color=ROJO if corte else GRIS, lw=3 if corte else 1.6,
                                     shrinkA=17, shrinkB=17, connectionstyle="arc3,rad=0.1", zorder=2))
        mx, my = (POS[u][0] + POS[v][0]) / 2, (POS[u][1] + POS[v][1]) / 2
        ax.text(mx, my + .15, f"{x}/{c}", fontsize=9, ha="center", bbox=dict(fc="white", ec="none", pad=.1), zorder=3)
    for v, p in POS.items():
        ax.add_patch(plt.Circle(p, .27, color=AZUL if v in Sp else NARANJA, zorder=5))
        ax.text(*p, NOM[v], color="white", ha="center", va="center", fontsize=12, weight="bold", zorder=6)
        lab = f"h={h[v]}" + (f", e={e[v]}" if v not in (0, 4) and e[v] > 0 else "")
        ax.text(p[0], p[1] - .48, lab, ha="center", fontsize=8.5)
    ax.text(4.8, .55, f"e(t) = {e[4]}", ha="center", color=VERDE, fontsize=10, weight="bold")
    ax.set_xlim(-.6, 5.4); ax.set_ylim(-1.9, 1.7); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(f"Ejemplo de la §2, paso {i0} de {total}: ningún activo llega a t.\n"
                 f"S = {{{', '.join(NOM[v] for v in sorted(Sp))}}} (azul), corte de capacidad {et} = flujo máximo",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_corte_temprano.png"), dpi=130)
    plt.close(fig)


def fig2(fracs):
    fig, axs = plt.subplots(1, 3, figsize=(12, 3.8), sharey=True)
    bordes = [i / 10 for i in range(11)]
    for ax, (fam, xs), col in zip(axs, fracs.items(), (AZUL, NARANJA, MORADO)):
        ax.hist(xs, bins=bordes, color=col, alpha=.8, edgecolor="white")
        ax.set_title(f"{fam} ({len(xs)} redes)", fontsize=10)
        ax.set_xlabel("operaciones después del corte / total"); ax.grid(alpha=.3, axis="y")
        ax.set_yscale("log")
    axs[0].set_ylabel("redes")
    fig.suptitle("Qué parte del genérico solo devuelve exceso a s", fontsize=10.5)
    fig.tight_layout(rect=(0, 0, 1, .94))
    fig.savefig(os.path.join(OUT, "fig2_trabajo_sobrante.png"), dpi=130)
    plt.close(fig)


def fig3(n, A):
    valor, total, (i0, Sp, et), diario, R = analizar(n, A, oraculo=False)
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot([e[n - 1] for _, _, e, _ in diario], color=VERDE, lw=2, label="e(t)")
    ax.plot([e[0] for _, _, e, _ in diario], color=GRIS, lw=1.5, label="devuelto a s")
    ax.axvline(i0, color=MORADO, ls="--", lw=1.8, label=f"paso {i0}: ningún activo llega a t")
    ax.axhline(valor, color=ROJO, ls=":", lw=1.2, label=f"flujo máximo = {valor}")
    ax.set_xlabel("operación del genérico"); ax.set_ylabel("unidades")
    ax.set_title(f"Embudo con V = {n}: el valor ya está en el paso {i0} de {total}", fontsize=10)
    ax.legend(fontsize=8); ax.grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_valor_antes_de_terminar.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    valor, total, (i0, Sp, et), diario, R = analizar(5, EJEMPLO)
    S1 = alcanzables_desde(R, diario[-1][3], 0)
    S2 = set(range(5)) - llegan_a(R, diario[-1][3], 4)
    print(f"Ejemplo de la §2: flujo {valor}, {total} operaciones")
    print(f"  al terminar: alcanzables desde s = {sorted(NOM[v] for v in S1)}, "
          f"no llegan a t = {sorted(NOM[v] for v in S2)}, capacidades {capacidad(EJEMPLO, S1)} y {capacidad(EJEMPLO, S2)}")
    print(f"  primer estado sin activos que lleguen a t: paso {i0}, S = {sorted(NOM[v] for v in Sp)}, "
          f"e(t) = {et}, sobran {total - i0} operaciones")
    r = random.Random(7)
    fracs = {"al azar": [], "en capas": [], "embudo": []}
    cuantas, paso0, paso0_pos = 0, 0, 0
    for _ in range(1500):
        n = r.randint(3, 8)
        A = aleatoria(n, r.randint(1, 16), r.choice([1, 2, 5, 10]), r)
        v, tot, pr, _, _ = analizar(n, A)
        if tot and pr[0] == 0:
            paso0 += 1
            paso0_pos += v > 0
        if tot:
            fracs["al azar"].append((tot - pr[0]) / tot)
        cuantas += 1
    print(f"al azar: en {paso0} redes el corte ya se lee en el paso 0 (en {paso0_pos} de ellas con flujo "
          "positivo, que llega por aristas s -> t)")
    for k in range(2, 6):
        for w in range(1, 4):
            for _ in range(4):
                n, A = capas(k, w, 20, r)
                v, tot, pr, _, _ = analizar(n, A, oraculo=n <= 12)
                fracs["en capas"].append((tot - pr[0]) / tot); cuantas += 1
    ej = None
    for n in (10, 15, 20, 25, 30):
        for _ in range(6):
            A = embudo(n, r)
            v, tot, pr, _, _ = analizar(n, A, oraculo=False)
            fracs["embudo"].append((tot - pr[0]) / tot); cuantas += 1
            if n == 20 and ej is None:
                ej = (n, A)
    print(f"{cuantas} redes: al terminar, los dos cortes (alcanzables desde s, y los que no llegan a t) tienen "
          "capacidad igual al flujo (y al corte mínimo por fuerza bruta cuando V <= 12); en el primer estado sin "
          "activos que lleguen a t, e(t) ya es el valor final y el corte leído ahí es mínimo")
    for f, xs in fracs.items():
        xs = sorted(xs)
        print(f"  {f:8}: {len(xs)} redes con operaciones; fracción que sobra: mediana {xs[len(xs) // 2]:.2f}, "
              f"máxima {xs[-1]:.2f}, media {sum(xs) / len(xs):.2f}; exactamente 0 en {xs.count(0)}, "
              f"exactamente 1 en {xs.count(1)}, al menos la mitad en {sum(1 for x in xs if x >= .5)}")
    fig1(); fig2(fracs); fig3(*ej)
    v, tot, pr, _, _ = analizar(*ej, oraculo=False)
    print(f"embudo V = {ej[0]}: flujo {v}, {tot} operaciones, corte legible en el paso {pr[0]} "
          f"(sobran {tot - pr[0]}, {100 * (tot - pr[0]) / tot:.0f} %)")
    guardar_salida()
