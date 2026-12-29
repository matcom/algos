"""Ejercicio 6 (tema 3, clase 1): CICLO-HAMILTONIANO <=p CAMINO-HAMILTONIANO.

- La construcción: se elige el vértice 0, se agrega una copia 0' con los mismos vecinos que 0 (sin la arista
  0-0'), una hoja s colgada de 0 y una hoja t colgada de 0'. Si n < 3 se devuelve una instancia "no" fija
  (dos vértices sin aristas).
- Comprobación exhaustiva en todos los grafos con n <= 6 con fuerza bruta en los dos problemas, y contra la
  "reducción" ingenua f(G) = G, que falla en la dirección <=.
- De cada camino hamiltoniano del grafo construido se reconstruye el ciclo del original, como en la prueba.
"""
import builtins
import itertools
import math
import os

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
# Paleta: naranja = el ciclo o el camino, azul = vértices nuevos (0', s, t), gris = el resto, rojo = contraejemplo.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"

NO_FIJA = (2, [])


def f(n, aristas):
    """Devuelve (n + 3, aristas). Vértices nuevos: n = 0', n + 1 = s, n + 2 = t."""
    if n < 3:
        return NO_FIJA
    vp, s, t = n, n + 1, n + 2
    E = list(aristas)
    for u, v in aristas:
        if u == 0:
            E.append((v, vp))
        elif v == 0:
            E.append((u, vp))
    E.append((0, s))
    E.append((vp, t))
    return n + 3, E


def ady(n, aristas):
    M = [[False] * n for _ in range(n)]
    for u, v in aristas:
        M[u][v] = M[v][u] = True
    return M


def ciclos_ham(n, aristas):
    if n < 3:
        return []
    M = ady(n, aristas)
    res = []
    for resto in itertools.permutations(range(1, n)):
        if resto[0] > resto[-1]:
            continue                                  # cada ciclo una vez por sentido
        o = (0,) + resto
        if all(M[o[i]][o[(i + 1) % n]] for i in range(n)):
            res.append(o)
    return res


def caminos_ham(n, aristas):
    if n == 0:
        return []
    M = ady(n, aristas)
    res = []
    for o in itertools.permutations(range(n)):
        if n > 1 and o[0] > o[-1]:
            continue
        if all(M[o[i]][o[i + 1]] for i in range(n - 1)):
            res.append(o)
    return res


def hay_camino(n, aristas):
    """DP sobre subconjuntos: fin[mask] = vértices donde puede terminar un camino que visita mask."""
    if n == 0:
        return False
    nb = [0] * n
    for u, v in aristas:
        nb[u] |= 1 << v; nb[v] |= 1 << u
    fin = [0] * (1 << n)
    for v in range(n):
        fin[1 << v] = 1 << v
    for mask in range(1, 1 << n):
        e = fin[mask]
        if not e:
            continue
        for v in range(n):
            if e >> v & 1:
                libres = nb[v] & ~mask
                while libres:
                    w = libres & -libres
                    fin[mask | w] |= w
                    libres ^= w
    return fin[(1 << n) - 1] != 0


def hay_ciclo(n, aristas):
    """DP desde el vértice 0: caminos 0 -> v que visitan mask, y una arista v-0 que cierre."""
    if n < 3:
        return False
    nb = [0] * n
    for u, v in aristas:
        nb[u] |= 1 << v; nb[v] |= 1 << u
    fin = [0] * (1 << n)
    fin[1] = 1
    for mask in range(1, 1 << n, 2):
        e = fin[mask]
        if not e:
            continue
        for v in range(n):
            if e >> v & 1:
                libres = nb[v] & ~mask
                while libres:
                    w = libres & -libres
                    fin[mask | w] |= w
                    libres ^= w
    return (fin[(1 << n) - 1] & nb[0]) != 0


def caminos_dfs(n, aristas):
    """Todos los caminos hamiltonianos, por DFS, una vez por sentido (primer vértice < último)."""
    M = ady(n, aristas)
    res = []

    def ir(c, usados):
        if len(c) == n:
            if c[0] < c[-1]:
                res.append(tuple(c))
            return
        for w in range(n):
            if not usados >> w & 1 and M[c[-1]][w]:
                c.append(w); ir(c, usados | 1 << w); c.pop()
    for v in range(n):
        ir([v], 1 << v)
    return res


def ciclo_desde_camino(n, camino):
    """La dirección <= de la prueba: el camino es s, 0, ..., u, 0', t (o al revés); devuelve 0, ..., u."""
    vp, s = n, n + 1
    c = list(camino)
    if c[0] != s:
        c = c[::-1]
    assert c[0] == s and c[1] == 0 and c[-2] == vp and c[-1] == n + 2
    return tuple(c[1:-2])


def fig1():
    n = 5
    G = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 4), (1, 3)]
    N, H = f(n, G)
    ciclo = ciclos_ham(n, G)[0]
    camino = caminos_ham(N, H)[0]
    if camino[0] != n + 1:
        camino = camino[::-1]
    pos = {v: (math.cos(2 * math.pi * v / n + math.pi), math.sin(2 * math.pi * v / n + math.pi)) for v in range(n)}
    pos2 = dict(pos)
    pos2[n] = (-2.3, 0.0)                     # 0'
    pos2[n + 1] = (-1.0, -1.0)                # s, colgada de 0
    pos2[n + 2] = (-3.1, -0.8)                # t, colgada de 0'
    nombres = {v: str(v) for v in range(n)}
    nombres.update({n: "0'", n + 1: "s", n + 2: "t"})
    fig, axs = plt.subplots(1, 2, figsize=(10, 4.2), gridspec_kw={"width_ratios": [1, 1.45]})
    cic = {frozenset((ciclo[i], ciclo[(i + 1) % n])) for i in range(n)}
    cam = {frozenset((camino[i], camino[i + 1])) for i in range(N - 1)}
    for ax, nn, E, P, marcadas, titulo in (
            (axs[0], n, G, pos, cic, f"G: ciclo hamiltoniano {ciclo + (ciclo[0],)}"),
            (axs[1], N, H, pos2, cam, "f(G): camino s, " + ", ".join(nombres[v] for v in camino[1:]))):
        for u, v in E:
            m = frozenset((u, v)) in marcadas
            ax.plot([P[u][0], P[v][0]], [P[u][1], P[v][1]], color=NARANJA if m else GRIS, lw=2.6 if m else 1.2)
        for v in range(nn):
            nuevo = v >= n
            ax.scatter(*P[v], s=380, color=AZUL if nuevo else "white", ec=AZUL if nuevo else "black", zorder=3)
            ax.text(*P[v], nombres[v], ha="center", va="center", zorder=4, color="white" if nuevo else "black")
        ax.set_title(titulo, fontsize=9); ax.axis("equal"); ax.axis("off")
    axs[1].text(-1.0, -1.45, "0' copia los vecinos de 0 (1 y 4); s y t son hojas", ha="center", fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_construccion.png"), dpi=130)
    plt.close(fig)
    return ciclo, camino, nombres


def fig2(por_n, ingenua):
    ns = sorted(por_n)
    fig, ax = plt.subplots(figsize=(7.6, 3.8))
    w = 0.38
    ax.bar([x - w / 2 for x in ns], [por_n[x][1] for x in ns], w, color=GRIS, label="grafos con n vértices")
    ax.bar([x - w / 2 for x in ns], [por_n[x][0] for x in ns], w, color=NARANJA, label="… con ciclo hamiltoniano")
    ax.bar([x + w / 2 for x in ns], [max(ingenua[x], 0.5) if ingenua[x] else 0 for x in ns], w, color=ROJO,
           label="fallos de f(G) = G (camino sin ciclo)")
    for x in ns:
        ax.text(x - w / 2, por_n[x][1] * 1.1, f"f: {por_n[x][2]} fallos", ha="center", fontsize=7)
    ax.set_yscale("log"); ax.set_ylim(0.8, max(v[1] for v in por_n.values()) * 6)
    ax.set_xlabel("n"); ax.set_ylabel("grafos")
    ax.set_title("La construcción no falla nunca; la identidad falla en la dirección ⇐", fontsize=10)
    ax.legend(fontsize=8, loc="upper left"); ax.grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_comprobacion.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    ciclo, camino, nombres = fig1()
    print(f"ejemplo: ciclo {ciclo}; camino en f(G): {[nombres[v] for v in camino]}")
    por_n, ingenua = {}, {}
    total_fallos, total_rec, caminos_revisados = 0, 0, 0
    for n in range(0, 7):
        pares = list(itertools.combinations(range(n), 2))
        con_ciclo = fallos = ing = 0
        for mascara in range(1 << len(pares)):
            E = [pares[i] for i in range(len(pares)) if mascara >> i & 1]
            r = hay_ciclo(n, E)
            con_ciclo += r
            N, H = f(n, E)
            fallos += r != hay_camino(N, H)
            ing += (not r) and hay_camino(n, E)
            if 3 <= n <= 5:                     # convertir cada camino de f(G) en ciclo, como en la prueba
                cams = caminos_dfs(N, H)
                M = ady(n, E)
                for cam in cams:
                    o = ciclo_desde_camino(n, cam)
                    caminos_revisados += 1
                    ok = sorted(o) == list(range(n)) and all(M[o[i]][o[(i + 1) % n]] for i in range(n))
                    total_rec += not ok
        por_n[n] = (con_ciclo, 1 << len(pares), fallos)
        ingenua[n] = ing
        total_fallos += fallos
        print(f"n = {n}: {1 << len(pares)} grafos, {con_ciclo} con ciclo hamiltoniano; f cambia la respuesta en "
              f"{fallos}; f(G) = G falla en {ing}")
    print(f"total: {sum(v[1] for v in por_n.values())} grafos, {total_fallos} fallos de f")
    print(f"con n <= 5: {caminos_revisados} caminos hamiltonianos de f(G) convertidos en ciclo, "
          f"{total_rec} conversiones malas")
    # la DP contra la fuerza bruta por permutaciones
    dif = 0
    for n in range(0, 6):
        pares = list(itertools.combinations(range(n), 2))
        for mascara in range(1 << len(pares)):
            E = [pares[i] for i in range(len(pares)) if mascara >> i & 1]
            dif += (hay_ciclo(n, E) != bool(ciclos_ham(n, E))) + (hay_camino(n, E) != bool(caminos_ham(n, E)))
    print(f"DP de ciclos y caminos contra las permutaciones, n <= 5: {dif} diferencias")
    print(f"tamaño: f(G) tiene n + 3 vértices y m + deg(0) + 2 aristas")
    fig2(por_n, ingenua)
    guardar_salida()
