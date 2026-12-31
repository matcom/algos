"""Ejercicio 10 (tema 2, clase 8): aristas examinadas por Edmonds-Karp y por dinic.

"Examinar una arista" = una iteración de un bucle que mira una posición de ady[u]:
en la BFS (camino_bfs, niveles) y en empujar. Es la operación que cuentan los Lemas.

- Edmonds-Karp = ford_fulkerson del capítulo (BFS), con contador.
- dinic del capítulo, con contador.
- Redes densas al azar (red_al_azar del capítulo, p = 0.6) y redes en capas
  (red_en_capas del capítulo: k capas de w vértices), varias semillas por punto.
- Imprime aristas examinadas, aumentos, fases y el cociente EK / Dinic, y lo compara con
  el cociente de las cotas, V E^2 / (V^2 E) = E / V.
"""
import builtins
import math
import os
import random
import sys
from collections import deque

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

sys.setrecursionlimit(100000)
_SALIDA = []


def print(*a, **k):
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: azul = Edmonds-Karp, verde = Dinic, naranja = cociente medido,
# morado = cociente de las cotas (E / V), gris = guías.
AZUL, VERDE, NARANJA, MORADO, GRIS = "#2f6fdd", "#2e9e5b", "#e08a1e", "#8e44ad", "#9aa5b1"
INF = float("inf")


# --- código del capítulo, con contadores --------------------------------------------
def red(n, aristas):
    ady = [[] for _ in range(n)]
    hacia, cap = [], []
    for u, v, c in aristas:
        ady[u].append(len(hacia)); hacia.append(v); cap.append(c)
        ady[v].append(len(hacia)); hacia.append(u); cap.append(0)
    return ady, hacia, cap


def camino_bfs(ady, hacia, cap, s, t, cnt):
    previa = {s: None}
    cola = deque([s])
    while cola:
        u = cola.popleft()
        for e in ady[u]:
            cnt[0] += 1
            if cap[e] > 0 and hacia[e] not in previa:
                previa[hacia[e]] = e
                cola.append(hacia[e])
    if t not in previa:
        return None
    camino, v = [], t
    while v != s:
        camino.append(previa[v])
        v = hacia[previa[v] ^ 1]
    return camino[::-1]


def edmonds_karp(n, aristas, s, t, registro=None):
    ady, hacia, cap = red(n, aristas)
    cnt, total, aumentos = [0], 0, 0
    while (camino := camino_bfs(ady, hacia, cap, s, t, cnt)) is not None:
        x = min(cap[e] for e in camino)
        if registro is not None:
            registro.append((tuple(camino), x))
        for e in camino:
            cap[e] -= x
            cap[e ^ 1] += x
        total += x
        aumentos += 1
    return total, cnt[0], aumentos


def niveles(ady, hacia, cap, s, cnt):
    nivel = [-1] * len(ady)
    nivel[s] = 0
    cola = deque([s])
    while cola:
        u = cola.popleft()
        for e in ady[u]:
            cnt[0] += 1
            if cap[e] > 0 and nivel[hacia[e]] < 0:
                nivel[hacia[e]] = nivel[u] + 1
                cola.append(hacia[e])
    return nivel


def empujar(u, x, t, ady, hacia, cap, nivel, it, cnt, pila=None):
    if u == t:
        return x
    while it[u] < len(ady[u]):
        e = ady[u][it[u]]
        cnt[1] += 1
        v = hacia[e]
        if cap[e] > 0 and nivel[v] == nivel[u] + 1:
            y = empujar(v, min(x, cap[e]), t, ady, hacia, cap, nivel, it, cnt, pila)
            if y > 0:
                if pila is not None:
                    pila.append(e)
                cap[e] -= y
                cap[e ^ 1] += y
                return y
        it[u] += 1
    return 0


def dinic(n, aristas, s, t, registro=None):
    ady, hacia, cap = red(n, aristas)
    cnt, total, fases, aumentos = [0, 0], 0, 0, 0
    while True:
        nivel = niveles(ady, hacia, cap, s, cnt)
        if nivel[t] < 0:
            return total, cnt[0] + cnt[1], fases, aumentos, cnt
        it = [0] * n
        pila = []
        while (y := empujar(s, INF, t, ady, hacia, cap, nivel, it, cnt, pila)) > 0:
            if registro is not None:
                registro.append((tuple(pila[::-1]), y))
            pila = []
            total += y
            aumentos += 1
        fases += 1


def red_al_azar(rng, n, p, cmax):
    return [(u, v, rng.randint(1, cmax)) for u in range(n) for v in range(n)
            if u != v and v != 0 and u != n - 1 and rng.random() < p]


def red_en_capas(rng, k, w, cmax):
    n = k * w + 2
    A = [(0, 1 + j, rng.randint(1, cmax)) for j in range(w)]
    for c in range(k - 1):
        for i in range(w):
            for j in range(w):
                if rng.random() < 0.5:
                    u, v = 1 + c * w + i, 1 + (c + 1) * w + j
                    A.append((u, v, rng.randint(1, cmax)))
    A += [(1 + (k - 1) * w + j, n - 1, rng.randint(1, cmax)) for j in range(w)]
    return n, A


def medir(n, A, reps_info=None):
    v1, ek, aum = edmonds_karp(n, A, 0, n - 1)
    v2, dn, fases, aum_d, cnt = dinic(n, A, 0, n - 1)
    assert v1 == v2
    E = len(A)
    return dict(V=n, E=E, ek=ek, dn=dn, aum=aum, fases=fases, aum_d=aum_d, bfs_d=cnt[0], dfs_d=cnt[1])


def promedio(lista):
    claves = lista[0].keys()
    return {c: sum(x[c] for x in lista) / len(lista) for c in claves}


SEMILLAS = 5
CMAX = 100


def serie_capas_k(w, ks):
    res = []
    for k in ks:
        rng = random.Random(1000 * k + w)
        res.append((k, promedio([medir(*red_en_capas(rng, k, w, CMAX)) for _ in range(SEMILLAS)])))
    return res


def serie_capas_w(k, ws):
    res = []
    for w in ws:
        rng = random.Random(1000 * k + w + 7)
        res.append((w, promedio([medir(*red_en_capas(rng, k, w, CMAX)) for _ in range(SEMILLAS)])))
    return res


def serie_densas(ns):
    res = []
    for n in ns:
        rng = random.Random(n)
        res.append((n, promedio([medir(n, red_al_azar(rng, n, .6, CMAX)) for _ in range(SEMILLAS)])))
    return res


def imprimir(nombre, serie, var):
    print(f"\n{nombre}")
    print(f"  {var:>3} {'V':>5} {'E':>6} {'EK exam.':>10} {'aum EK':>7} {'Dinic exam.':>11} {'fases':>5} "
          f"{'aum D':>6} {'EK/Dinic':>8} {'E/V':>6} {'A/(P+1)':>7}")
    for x, m in serie:
        print(f"  {x:>3} {m['V']:>5.0f} {m['E']:>6.0f} {m['ek']:>10.0f} {m['aum']:>7.1f} {m['dn']:>11.0f} "
              f"{m['fases']:>5.1f} {m['aum_d']:>6.1f} {m['ek'] / m['dn']:>8.2f} {m['E'] / m['V']:>6.2f} "
              f"{m['aum'] / (m['fases'] + 1):>7.2f}")


# --- figuras -------------------------------------------------------------------------
def panel(ax, serie, var, titulo):
    xs = [x for x, _ in serie]
    ax.plot(xs, [m["ek"] / m["dn"] for _, m in serie], "o-", color=NARANJA, lw=2, label="EK / Dinic medido")
    ax.plot(xs, [m["E"] / m["V"] for _, m in serie], "s--", color=MORADO, label="cociente de cotas E / V")
    ax.plot(xs, [m["aum"] / m["fases"] for _, m in serie], "^:", color=GRIS,
            label="aumentos de EK / fases de Dinic")
    ax.set_xlabel(var); ax.set_ylabel("cociente")
    ax.set_title(titulo, fontsize=10)
    ax.legend(fontsize=8); ax.grid(alpha=.3)


def fig1(sk, sw, sd):
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.3))
    panel(axs[0], sk, "k (capas)", f"Redes en capas, w = {W_FIJO}: el cociente según k")
    panel(axs[1], sw, "w (ancho de capa)", f"Redes en capas, k = {K_FIJO}: el cociente según w")
    panel(axs[2], sd, "V", "Redes densas al azar (p = 0.6)")
    fig.suptitle("Aristas examinadas: Edmonds-Karp dividido por Dinic", fontsize=11)
    fig.tight_layout(rect=[0, 0, 1, .93])
    fig.savefig(os.path.join(OUT, "fig1_cocientes.png"), dpi=130)
    plt.close(fig)


def fig2(sk, sw, sd):
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.3))
    for ax, serie, var, tit in ((axs[0], sk, "k", f"capas, w = {W_FIJO}"), (axs[1], sw, "w", f"capas, k = {K_FIJO}"),
                                (axs[2], sd, "V", "densas")):
        xs = [x for x, _ in serie]
        ax.semilogy(xs, [m["ek"] for _, m in serie], "o-", color=AZUL, label="EK, medido")
        ax.semilogy(xs, [m["dn"] for _, m in serie], "o-", color=VERDE, label="Dinic, medido")
        ax.semilogy(xs, [m["V"] * m["E"] ** 2 for _, m in serie], "--", color=AZUL, alpha=.6, label="V E² (cota EK)")
        ax.semilogy(xs, [m["V"] ** 2 * m["E"] for _, m in serie], "--", color=VERDE, alpha=.6, label="V² E (cota Dinic)")
        ax.set_xlabel(var); ax.set_ylabel("aristas examinadas")
        ax.set_title(tit, fontsize=10); ax.legend(fontsize=7.5); ax.grid(alpha=.3, which="both")
    fig.suptitle("Lo medido contra las cotas: varios órdenes de magnitud por debajo", fontsize=11)
    fig.tight_layout(rect=[0, 0, 1, .93])
    fig.savefig(os.path.join(OUT, "fig2_medido_vs_cotas.png"), dpi=130)
    plt.close(fig)


def fig3(sk, sw, sd):
    """Por qué: aumentos de EK y fases de Dinic contra sus cotas VE y V - 1."""
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2))
    for serie, mk, lab in ((sk, "o", "capas, según k"), (sw, "s", "capas, según w"), (sd, "^", "densas")):
        axs[0].scatter([m["V"] * m["E"] for _, m in serie], [m["aum"] for _, m in serie], marker=mk, label=lab)
        axs[1].scatter([m["V"] - 1 for _, m in serie], [m["fases"] for _, m in serie], marker=mk, label=lab)
    axs[0].set_xscale("log"); axs[0].set_yscale("log")
    lim = [10, max(m["V"] * m["E"] for s in (sk, sw, sd) for _, m in s)]
    axs[0].plot(lim, lim, color=GRIS, ls="--", label="aumentos = VE")
    axs[0].set_xlabel("V · E"); axs[0].set_ylabel("aumentos de Edmonds-Karp")
    axs[0].set_title("Aumentos de EK contra su cota VE", fontsize=10)
    axs[0].legend(fontsize=8); axs[0].grid(alpha=.3, which="both")
    m1 = max(m["V"] for s in (sk, sw, sd) for _, m in s)
    axs[1].plot([0, m1], [0, m1], color=GRIS, ls="--", label="fases = V − 1")
    axs[1].set_xlabel("V − 1"); axs[1].set_ylabel("fases de Dinic")
    axs[1].set_title("Fases de Dinic contra su cota V − 1", fontsize=10)
    axs[1].set_xscale("log"); axs[1].set_yscale("log")
    axs[1].legend(fontsize=8); axs[1].grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_aumentos_y_fases.png"), dpi=130)
    plt.close(fig)


W_FIJO, K_FIJO = 8, 8


def mismos_aumentos(veces=3000):
    """Edmonds-Karp y dinic (con el mismo orden de ady) aumentan por los mismos caminos,
    en el mismo orden y con las mismas cantidades."""
    rng = random.Random(10)
    for i in range(veces):
        if i % 2:
            n = rng.randint(4, 12)
            A = red_al_azar(rng, n, rng.choice([.3, .5, .8]), rng.choice([1, 2, 3, 100]))
        else:
            n, A = red_en_capas(rng, rng.randint(2, 8), rng.randint(2, 6), rng.choice([1, 3, 100]))
        r1, r2 = [], []
        edmonds_karp(n, A, 0, n - 1, r1)
        dinic(n, A, 0, n - 1, r2)
        assert r1 == r2, (n, A)
    return veces


if __name__ == "__main__":
    print(f"Edmonds-Karp y dinic hacen exactamente los mismos aumentos (caminos y cantidades) en "
          f"{mismos_aumentos()} redes al azar y en capas")
    sk = serie_capas_k(W_FIJO, [2, 4, 8, 16, 32, 64])
    sw = serie_capas_w(K_FIJO, [2, 4, 8, 16, 24, 32])
    sd = serie_densas([10, 20, 40, 60, 80, 100])
    print(f"Promedios de {SEMILLAS} redes por punto, capacidades 1..{CMAX}. Los dos algoritmos dan el mismo "
          f"valor en todas.")
    imprimir(f"Redes en capas con w = {W_FIJO}, variando k", sk, "k")
    imprimir(f"Redes en capas con k = {K_FIJO}, variando w", sw, "w")
    imprimir("Redes densas al azar (p = 0.6), variando V", sd, "V")
    # cuánto del trabajo de Dinic es BFS y cuánto empujar
    for nombre, serie in (("capas k", sk), ("capas w", sw), ("densas", sd)):
        x, m = serie[-1]
        print(f"{nombre}, último punto: Dinic BFS {m['bfs_d']:.0f} + empujar {m['dfs_d']:.0f}; "
              f"EK por aumento {m['ek'] / m['aum']:.0f} = {m['ek'] / m['aum'] / (2 * m['E']):.2f} * 2E")
    fig1(sk, sw, sd); fig2(sk, sw, sd); fig3(sk, sw, sd)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
