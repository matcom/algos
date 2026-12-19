"""ejercicio-03: independiente como complemento del cubrimiento por emparejamiento.

El algoritmo calcula un vertex cover C metiendo los dos extremos de cada
arista descubierta y devuelve V − C. Es un independiente, corre en O(n + m),
y no tiene razón constante: en n/2 aristas disjuntas devuelve el vacío.

Uso:
    python3 ejercicio-03.py
    python3 ejercicio-03.py --solo-pruebas
"""

from __future__ import annotations

import argparse
import itertools
import os
import random
import sys

DIR_FIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figuras")


def cubrimiento_emparejamiento(aristas):
    C, M = set(), []
    for u, v in aristas:
        if u not in C and v not in C:
            C |= {u, v}
            M.append((u, v))
    return C, M


def independiente_emparejamiento(n, aristas):
    """V − C, con C el cubrimiento de los dos extremos."""
    C, M = cubrimiento_emparejamiento(aristas)
    I = set(range(n)) - C
    return I, C, M


def es_cubrimiento(C, aristas):
    return all(u in C or v in C for u, v in aristas)


def es_independiente(S, aristas):
    S = set(S)
    return all(u not in S or v not in S for u, v in aristas)


def cubrimiento_optimo(n, aristas):
    for k in range(n + 1):
        for S in itertools.combinations(range(n), k):
            if es_cubrimiento(set(S), aristas):
                return k, set(S)
    return n, set(range(n))


def independiente_optimo(n, aristas):
    tau, C = cubrimiento_optimo(n, aristas)
    return n - tau, set(range(n)) - C


# ---------------------------------------------------------------------------
# (b) familia: n/2 aristas disjuntas
# ---------------------------------------------------------------------------

def aristas_disjuntas(n):
    """n par: matching perfecto, sin más aristas."""
    assert n % 2 == 0
    return [(2 * i, 2 * i + 1) for i in range(n // 2)]


# ---------------------------------------------------------------------------
# Grafos de las figuras
# ---------------------------------------------------------------------------

def estrella(n):
    return [(0, i) for i in range(1, n)]


def ciclo(n):
    return [(i, (i + 1) % n) for i in range(n)]


# ---------------------------------------------------------------------------
# Figuras
# ---------------------------------------------------------------------------

def _coords_ciclo(n):
    import math
    return [(math.cos(math.pi / 2 - i * 2 * math.pi / n),
             math.sin(math.pi / 2 - i * 2 * math.pi / n)) for i in range(n)]


def _coords_matching(n):
    pares = n // 2
    pts = [None] * n
    for i in range(pares):
        x = (i - (pares - 1) / 2) * 1.35
        pts[2 * i] = (x, 0.45)
        pts[2 * i + 1] = (x, -0.45)
    return pts


def _coords_estrella(n):
    import math
    pts = [(0.0, 0.0)]
    for i in range(1, n):
        ang = math.pi / 2 - (i - 1) * 2 * math.pi / (n - 1)
        pts.append((1.35 * math.cos(ang), 1.35 * math.sin(ang)))
    return pts


def _dibujar(ax, n, aristas, pts, C, I, M, titulo):
    Mset = {frozenset(e) for e in M}
    for u, v in aristas:
        x = [pts[u][0], pts[v][0]]
        y = [pts[u][1], pts[v][1]]
        if frozenset((u, v)) in Mset:
            ax.plot(x, y, color="#9b2226", linewidth=3.0, zorder=2)
        else:
            ax.plot(x, y, color="#94a3b8", linewidth=1.5, zorder=1)
    for i, (x, y) in enumerate(pts):
        if i in C:
            color, edge, tc = "#3d5a80", "#1d3557", "white"
        elif i in I:
            color, edge, tc = "#e07a3d", "#9b2226", "white"
        else:
            color, edge, tc = "#f1f5f9", "#64748b", "#1d3557"
        ax.scatter([x], [y], s=420, c=color, edgecolors=edge, linewidths=1.5, zorder=3)
        ax.text(x, y, str(i), ha="center", va="center", color=tc, fontsize=11, zorder=4)
    ax.set_aspect("equal")
    ax.axis("off")
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    ax.set_xlim(min(xs) - 0.55, max(xs) + 0.55)
    ax.set_ylim(min(ys) - 0.55, max(ys) + 0.55)
    ax.set_title(titulo, fontsize=11)


def figuras(ruta):
    import matplotlib.pyplot as plt

    os.makedirs(ruta, exist_ok=True)

    n = 8
    E = aristas_disjuntas(n)
    I, C, M = independiente_emparejamiento(n, E)
    fig, ax = plt.subplots(figsize=(8.4, 3.4))
    _dibujar(ax, n, E, _coords_matching(n), C, I, M,
             r"familia mala: $n/2$ aristas disjuntas, $V-C=\emptyset$, $\alpha=n/2$")
    fig.tight_layout()
    fig.savefig(os.path.join(ruta, "ejercicio-03-familia.png"), dpi=140)
    plt.close(fig)

    n = 7
    E = estrella(n)
    I, C, M = independiente_emparejamiento(n, E)
    fig, ax = plt.subplots(figsize=(5.2, 5.2))
    _dibujar(ax, n, E, _coords_estrella(n), C, I, M,
             rf"estrella: $\tau=1\leq n/3$, $|V-C|={len(I)}$, $\alpha={n-1}$")
    fig.tight_layout()
    fig.savefig(os.path.join(ruta, "ejercicio-03-estrella.png"), dpi=140)
    plt.close(fig)

    n = 5
    E = ciclo(n)
    I, C, M = independiente_emparejamiento(n, E)
    fig, ax = plt.subplots(figsize=(4.6, 4.6))
    _dibujar(ax, n, E, _coords_ciclo(n), C, I, M,
             rf"$C_5$: cubrimiento $4$, independiente ${len(I)}$, $\alpha=2$")
    fig.tight_layout()
    fig.savefig(os.path.join(ruta, "ejercicio-03-c5.png"), dpi=140)
    plt.close(fig)

    # la desigualdad n - 2τ ≥ (n - τ)/2  ⇔  τ ≤ n/3
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    n = 12
    taus = list(range(0, n // 2 + 1))
    alg = [n - 2 * t for t in taus]
    mitad = [(n - t) / 2 for t in taus]
    ax.plot(taus, alg, color="#3d5a80", linewidth=2.0, label=r"$n - 2\tau$  (lo que da $V-C$)")
    ax.plot(taus, mitad, color="#e07a3d", linewidth=2.0, label=r"$(n-\tau)/2$  (la mitad de $\alpha$)")
    ax.axvline(n / 3, color="#9b2226", linestyle="--", linewidth=1.2,
               label=r"$\tau = n/3$")
    ax.fill_between(taus, alg, mitad, where=[a >= m for a, m in zip(alg, mitad)],
                    color="#3d5a80", alpha=0.12)
    ax.set_xlabel(r"cubrimiento mínimo $\tau$")
    ax.set_ylabel("vértices")
    ax.set_title(r"$n-2\tau \geq \alpha/2$ sii $\tau \leq n/3$  ($n=12$)")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(ruta, "ejercicio-03-desigualdad.png"), dpi=140)
    plt.close(fig)

    print(f"figuras en {ruta}")


# ---------------------------------------------------------------------------
# Traza
# ---------------------------------------------------------------------------

def traza():
    print("algoritmo: C = cubrimiento_emparejamiento; devolver V − C")
    print()

    n = 8
    E = aristas_disjuntas(n)
    I, C, M = independiente_emparejamiento(n, E)
    alfa, Iopt = independiente_optimo(n, E)
    print(f"(b) {n // 2} aristas disjuntas, n = {n}")
    print(f"    C = {sorted(C)}  V−C = {sorted(I)}  α = {alfa}  M = {M}")
    print(f"    razón {len(I)}/{alfa} = 0: no hay constante que cubra toda la familia")

    n = 7
    E = estrella(n)
    I, C, M = independiente_emparejamiento(n, E)
    tau, _ = cubrimiento_optimo(n, E)
    alfa, _ = independiente_optimo(n, E)
    print(f"(c) estrella n = {n}: τ = {tau} ≤ n/3 = {n / 3:.2f}")
    print(f"    |V−C| = {len(I)}, α = {alfa}, |V−C|/α = {len(I)}/{alfa} ≥ 1/2")

    n = 5
    E = ciclo(n)
    I, C, M = independiente_emparejamiento(n, E)
    tau, _ = cubrimiento_optimo(n, E)
    alfa, _ = independiente_optimo(n, E)
    print(f"    C5: τ = {tau} (no ≤ 5/3), |V−C| = {len(I)}, α = {alfa}")


def probar():
    # (a) siempre independiente, y C cubrimiento de tamaño 2|M|
    rng = random.Random(3)
    for _ in range(120):
        n = rng.randint(1, 8)
        E = [(a, b) for a in range(n) for b in range(a + 1, n) if rng.random() < 0.4]
        I, C, M = independiente_emparejamiento(n, E)
        assert es_cubrimiento(C, E)
        assert es_independiente(I, E)
        assert I == set(range(n)) - C
        assert len(C) == 2 * len(M)
        if E:
            tau, _ = cubrimiento_optimo(n, E)
            assert len(C) <= 2 * tau
            alfa, _ = independiente_optimo(n, E)
            assert alfa == n - tau
            if tau <= n / 3:
                assert len(I) * 2 >= alfa - 1e-9

    # (b) la familia
    for n in range(2, 17, 2):
        E = aristas_disjuntas(n)
        I, C, M = independiente_emparejamiento(n, E)
        assert I == set() and C == set(range(n)) and len(M) == n // 2
        alfa, _ = independiente_optimo(n, E)
        assert alfa == n // 2

    # (c) estrella: τ = 1
    I, C, M = independiente_emparejamiento(7, estrella(7))
    assert len(I) == 5 and len(C) == 2
    print("120 grafos: V−C independiente; familia vacía; estrella |V−C| ≥ α/2")


def parse_args(argv):
    p = argparse.ArgumentParser(description="ejercicio-03: independiente por complemento")
    p.add_argument("--solo-pruebas", action="store_true")
    return p.parse_args(argv)


def main(argv=None):
    args = parse_args(argv if argv is not None else sys.argv[1:])
    probar()
    if args.solo_pruebas:
        return 0
    print()
    traza()
    print()
    figuras(DIR_FIG)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
