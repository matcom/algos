"""ejercicio-09: 3-SAT → independiente, después independiente_max.

Uso:
    python3 ejercicio-09.py --solo-pruebas
    python3 ejercicio-09.py --rapido
    python3 ejercicio-09.py
"""

from __future__ import annotations

import argparse
import itertools
import os
import random
import sys

DIR_FIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figuras")


def alfa_raiz():
    a = 1.5
    for _ in range(80):
        a -= (a ** 4 - a ** 3 - 1) / (4 * a ** 3 - 3 * a ** 2)
    return a


ALFA = alfa_raiz()


def C_de(n):
    C = [1, 1, 1, 1]
    for k in range(4, n + 1):
        C.append(1 + C[k - 1] + C[k - 4])
    return C[n]


# ---------------------------------------------------------------------------
# 3-SAT → independiente
# ---------------------------------------------------------------------------

def a_independiente(phi):
    """Triángulo por cláusula, arista entre apariciones opuestas. k = m."""
    V = [(j, i) for j in range(len(phi)) for i in range(3)]
    E = [(u, v) for u, v in itertools.combinations(V, 2)
         if u[0] == v[0] or phi[u[0]][u[1]] == -phi[v[0]][v[1]]]
    return V, E, len(phi)


def aristas_indexadas(V, E):
    idx = {v: i for i, v in enumerate(V)}
    return [(idx[u], idx[v]) for u, v in E]


def cumple(phi, a):
    return all(any(a[abs(l)] == (l > 0) for l in c) for c in phi)


def satisfacible(phi, n):
    for bits in itertools.product([False, True], repeat=n):
        a = dict(enumerate(bits, 1))
        if cumple(phi, a):
            return a
    return None


def formula_al_azar(n, m, rng):
    return [[x * rng.choice((1, -1)) for x in rng.sample(range(1, n + 1), 3)]
            for _ in range(m)]


# ---------------------------------------------------------------------------
# independiente_max
# ---------------------------------------------------------------------------

def independiente_max(n, aristas):
    vec = [0] * n
    for a, b in aristas:
        vec[a] |= 1 << b
        vec[b] |= 1 << a
    llamadas = 0

    def caminos_y_ciclos(S, g):
        total, vistos = 0, 0
        for x in range(n):
            if S >> x & 1 and not vistos >> x & 1:
                comp, pila = 0, [x]
                vistos |= 1 << x
                while pila:
                    y = pila.pop()
                    comp |= 1 << y
                    r = vec[y] & S & ~vistos
                    while r:
                        z = (r & -r).bit_length() - 1
                        r &= r - 1
                        vistos |= 1 << z
                        pila.append(z)
                c = bin(comp).count("1")
                e = sum(g[y] for y in range(n) if comp >> y & 1) // 2
                total += c // 2 if e == c else (c + 1) // 2
        return total

    def rec(S):
        nonlocal llamadas
        llamadas += 1
        if not S:
            return 0
        g = {x: bin(vec[x] & S).count("1") for x in range(n) if S >> x & 1}
        v = max(g, key=lambda x: g[x])
        if g[v] <= 2:
            return caminos_y_ciclos(S, g)
        sin_v = rec(S & ~(1 << v))
        con_v = 1 + rec(S & ~(1 << v) & ~vec[v])
        return max(sin_v, con_v)

    return rec((1 << n) - 1), llamadas


def decide_sat_por_independiente(phi):
    V, E, k = a_independiente(phi)
    nG = len(V)
    alfa, llamadas = independiente_max(nG, aristas_indexadas(V, E))
    return alfa >= k, alfa, llamadas, nG, len(E)


# ---------------------------------------------------------------------------
# Medición
# ---------------------------------------------------------------------------

def medir(ns, densidades, grafos, semilla):
    rng = random.Random(semilla)
    filas = []
    for n in ns:
        for dens in densidades:
            m = dens * n
            for g in range(grafos):
                phi = formula_al_azar(n, m, rng)
                sat = satisfacible(phi, n) is not None
                dice, alfa, llamadas, nG, mG = decide_sat_por_independiente(phi)
                assert dice is sat
                filas.append(dict(
                    n=n, m=m, dens=dens, g=g, sat=sat,
                    llamadas=llamadas, N=nG, aristas=mG,
                    alfa_g=alfa, dos_n=1 << n,
                    cota=2 * (ALFA ** nG),
                    C=C_de(nG),
                ))
    return filas


# ---------------------------------------------------------------------------
# Figuras
# ---------------------------------------------------------------------------

def figuras(ruta, filas):
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, FancyBboxPatch, Polygon

    os.makedirs(ruta, exist_ok=True)

    # gadget of a tiny formula
    phi = [[1, 2, -3], [-1, 2, 3]]
    V, E, k = a_independiente(phi)
    fig, ax = plt.subplots(figsize=(8.6, 4.6))
    ax.set_xlim(-0.4, 8.2)
    ax.set_ylim(-0.5, 4.4)
    ax.axis("off")
    # two triangles
    t1 = [(1.2, 3.2), (0.3, 1.3), (2.1, 1.3)]
    t2 = [(5.8, 3.2), (4.9, 1.3), (6.7, 1.3)]
    labs1 = [r"$x_1$", r"$x_2$", r"$\neg x_3$"]
    labs2 = [r"$\neg x_1$", r"$x_2$", r"$x_3$"]
    ax.add_patch(Polygon(t1, closed=True, fill=False, edgecolor="#1d3557", linewidth=2))
    ax.add_patch(Polygon(t2, closed=True, fill=False, edgecolor="#1d3557", linewidth=2))
    for (x, y), lab in zip(t1, labs1):
        ax.add_patch(Circle((x, y), 0.38, facecolor="#edf2fb", edgecolor="#1d3557", linewidth=1.4))
        ax.text(x, y, lab, ha="center", va="center", fontsize=10)
    for (x, y), lab in zip(t2, labs2):
        ax.add_patch(Circle((x, y), 0.38, facecolor="#edf2fb", edgecolor="#1d3557", linewidth=1.4))
        ax.text(x, y, lab, ha="center", va="center", fontsize=10)
    ax.plot([t1[0][0], t2[0][0]], [t1[0][1], t2[0][1]], color="#9b2226",
            linewidth=2, linestyle="--")
    ax.text(3.5, 3.55, r"$x_1$ / $\neg x_1$", ha="center", color="#9b2226", fontsize=10)
    ax.text(1.2, 0.55, r"cláusula 1  (triángulo)", ha="center", fontsize=10, color="#334155")
    ax.text(5.8, 0.55, r"cláusula 2  (triángulo)", ha="center", fontsize=10, color="#334155")
    ax.text(3.5, 0.05, r"$N = 3m$ vértices, $k = m$; independiente de tamaño $m$ $\Leftrightarrow$ SAT",
            ha="center", fontsize=11)
    ax.set_title(r"reducción: un vértice por aparición, no por literal")
    fig.tight_layout()
    fig.savefig(os.path.join(ruta, "ejercicio-09-reduccion.png"), dpi=140)
    plt.close(fig)

    if filas:
        from collections import defaultdict
        acc = defaultdict(list)
        for f in filas:
            acc[(f["n"], f["dens"])].append(f)

        fig, ax = plt.subplots(figsize=(8.6, 4.8))
        ns = sorted({f["n"] for f in filas})
        ax.semilogy(ns, [1 << n for n in ns], "o--", color="#2a9d8f",
                    label=r"$2^n$  (fuerza bruta sobre la fórmula)")
        for dens, col, mark in ((2, "#3d5a80", "s"), (4, "#9b2226", "D")):
            xs, recs, cotas = [], [], []
            for n in ns:
                grupo = acc.get((n, dens), [])
                if not grupo:
                    continue
                xs.append(n)
                recs.append(sum(f["llamadas"] for f in grupo) / len(grupo))
                cotas.append(sum(f["cota"] for f in grupo) / len(grupo))
            if xs:
                ax.semilogy(xs, recs, mark + "-", color=col,
                            label=rf"llamadas a rec, $m={dens}n$")
                ax.semilogy(xs, cotas, mark + ":", color=col, alpha=0.55,
                            label=rf"$2\alpha^{{3m}}$, $m={dens}n$")
        ax.set_xlabel(r"$n$ variables")
        ax.set_xticks(ns)
        ax.set_ylabel("llamadas / casos (log)")
        ax.set_title(r"la cota $2\alpha^{3m}$ vive en el grafo; $2^n$ vive en la fórmula")
        ax.legend(frameon=False, fontsize=8)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        fig.tight_layout()
        fig.savefig(os.path.join(ruta, "ejercicio-09-llamadas.png"), dpi=140)
        plt.close(fig)

        fig, ax = plt.subplots(figsize=(8.0, 4.4))
        for dens, col in ((2, "#3d5a80"), (4, "#9b2226")):
            xs, Ns = [], []
            for n in ns:
                grupo = acc.get((n, dens), [])
                if grupo:
                    xs.append(n)
                    Ns.append(grupo[0]["N"])
            if xs:
                ax.plot(xs, Ns, "o-", color=col, label=rf"$N=3m=3\cdot{dens}n$")
        ax.plot(ns, ns, "k--", linewidth=1, label=r"$N=n$  (lo que pediría un $2^{o(n)}$)")
        ax.set_xlabel(r"$n$")
        ax.set_xticks(ns)
        ax.set_ylabel("vértices del grafo")
        ax.set_title(r"la reducción es lineal en $m$, no en $n$")
        ax.legend(frameon=False)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        fig.tight_layout()
        fig.savefig(os.path.join(ruta, "ejercicio-09-tamano.png"), dpi=140)
        plt.close(fig)

    # ETH cartoon
    fig, ax = plt.subplots(figsize=(9.2, 4.2))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.2)
    ax.axis("off")
    ax.set_title("por qué la misma reducción sirve para la ETH y no como algoritmo")
    ax.add_patch(FancyBboxPatch((0.3, 2.3), 2.6, 1.4, boxstyle="round,pad=0.04",
                                facecolor="#edf2fb", edgecolor="#3d5a80"))
    ax.text(1.6, 3.2, "3-SAT", ha="center", fontsize=12, fontweight="bold")
    ax.text(1.6, 2.65, r"$n$ variables", ha="center", fontsize=10)
    ax.add_patch(FancyBboxPatch((4.0, 2.3), 2.8, 1.4, boxstyle="round,pad=0.04",
                                facecolor="#f8d7da", edgecolor="#9b2226"))
    ax.text(5.4, 3.2, "independiente", ha="center", fontsize=12, fontweight="bold")
    ax.text(5.4, 2.65, r"$N=3m$  (m hasta $n^3$)", ha="center", fontsize=10)
    ax.annotate("", xy=(3.9, 3.0), xytext=(3.0, 3.0),
                arrowprops=dict(arrowstyle="->", color="#1d3557", lw=1.6))
    ax.text(3.45, 3.35, r"$3m$", ha="center", fontsize=9, color="#1d3557")
    ax.text(8.3, 3.15, r"$2^{o(N)}=2^{o(m)}$", ha="center", fontsize=11, color="#9b2226")
    ax.text(8.3, 2.55, r"no toca $2^{o(n)}$", ha="center", fontsize=10, color="#334155")

    ax.add_patch(FancyBboxPatch((0.3, 0.35), 2.6, 1.4, boxstyle="round,pad=0.04",
                                facecolor="#edf2fb", edgecolor="#3d5a80"))
    ax.text(1.6, 1.25, "3-SAT esparcido", ha="center", fontsize=11, fontweight="bold")
    ax.text(1.6, 0.7, r"$m=O(n)$", ha="center", fontsize=10)
    ax.add_patch(FancyBboxPatch((4.0, 0.35), 2.8, 1.4, boxstyle="round,pad=0.04",
                                facecolor="#d8f3dc", edgecolor="#2d6a4f"))
    ax.text(5.4, 1.25, "independiente", ha="center", fontsize=12, fontweight="bold")
    ax.text(5.4, 0.7, r"$N=O(n)$", ha="center", fontsize=10)
    ax.annotate("", xy=(3.9, 1.05), xytext=(3.0, 1.05),
                arrowprops=dict(arrowstyle="->", color="#1d3557", lw=1.6))
    ax.text(8.3, 1.25, r"$2^{o(N)}=2^{o(n)}$", ha="center", fontsize=11, color="#2d6a4f")
    ax.text(8.3, 0.7, " tumba la ETH", ha="center", fontsize=10, color="#334155")
    fig.tight_layout()
    fig.savefig(os.path.join(ruta, "ejercicio-09-eth.png"), dpi=140)
    plt.close(fig)

    print(f"figuras en {ruta}")


# ---------------------------------------------------------------------------
# Traza y pruebas
# ---------------------------------------------------------------------------

def traza(filas):
    print(f"α = {ALFA:.6f}  (raíz de x^4 = x^3 + 1)")
    print()
    phi = [[1, 2, -3], [-1, 2, 3]]
    dice, alfa, llam, N, mG = decide_sat_por_independiente(phi)
    print(f"φ de dos cláusulas: SAT={dice}, α(G)={alfa}, m=2, "
          f"N={N}, aristas={mG}, rec={llam}, 2^n={8}, 2α^{{N}}={2 * ALFA ** N:.1f}")
    print()
    print(f"  {'n':>2} {'m':>3} {'sat':>4} {'rec':>8} {'2^n':>6} "
          f"{'2α^{3m}':>12} {'C(N)':>8} {'N':>4}")
    for f in filas:
        print(f"  {f['n']:2d} {f['m']:3d} {int(f['sat']):4d} {f['llamadas']:8d} "
              f"{f['dos_n']:6d} {f['cota']:12.1f} {f['C']:8d} {f['N']:4d}")


def probar():
    rng = random.Random(9)
    # independiente_max vs bruta
    for _ in range(80):
        n = rng.randint(1, 10)
        E = [(a, b) for a in range(n) for b in range(a + 1, n) if rng.random() < 0.35]
        opt, llam = independiente_max(n, E)
        bruta = max((len(S) for t in range(n + 1)
                     for S in itertools.combinations(range(n), t)
                     if not any(a in S and b in S for a, b in E)), default=0)
        assert opt == bruta
        assert llam <= 2 * ALFA ** n + 1e-9
        assert llam <= C_de(n)

    # la reducción conserva SAT
    for _ in range(60):
        n = rng.randint(3, 5)
        m = rng.randint(1, 2 * n)
        phi = formula_al_azar(n, m, rng)
        sat = satisfacible(phi, n) is not None
        dice, alfa, llam, N, _mG = decide_sat_por_independiente(phi)
        assert dice is sat
        assert N == 3 * m
        assert llam <= C_de(N)
        if sat:
            assert alfa >= m
        else:
            assert alfa < m

    # α > 1.38
    assert 1.3802 < ALFA < 1.3803
    print(f"independiente_max = bruta; reducción conserva SAT; α={ALFA:.6f}")


def parse_args(argv):
    p = argparse.ArgumentParser(description="ejercicio-09: 3-SAT vía independiente_max")
    p.add_argument("--solo-pruebas", action="store_true")
    p.add_argument("--rapido", action="store_true")
    return p.parse_args(argv)


def main(argv=None):
    args = parse_args(argv if argv is not None else sys.argv[1:])
    probar()
    if args.solo_pruebas:
        return 0
    if args.rapido:
        ns, dens, grafos = [3, 4], (2, 4), 3
    else:
        ns, dens, grafos = [3, 4, 5, 6], (2, 4), 5
    print()
    filas = medir(ns, dens, grafos, semilla=9)
    print()
    traza(filas)
    print()
    figuras(DIR_FIG, filas)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
