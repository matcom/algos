"""ejercicio-04: dominante mínimo como set cover, y por qué la razón 2 no pasa.

Un conjunto dominante cubre vértices, no aristas: todo vértice está en D o
tiene un vecino en D. Se escribe como set cover con las vecindades cerradas
(el costo de cada solución se conserva) y el goloso da razón H_n. La reducción
a k-center con distancias 1 y 2 conserva el sí/no con un hueco en el radio;
no conserva la razón sobre |D|.

Uso:
    python3 ejercicio-04.py
    python3 ejercicio-04.py --solo-pruebas
"""

from __future__ import annotations

import argparse
import itertools
import math
import os
import random
import sys
from fractions import Fraction

DIR_FIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figuras")


def H(d):
    return sum(Fraction(1, i) for i in range(1, d + 1))


# ---------------------------------------------------------------------------
# Dominante y set cover
# ---------------------------------------------------------------------------

def adyacencia(n, aristas):
    N = [set() for _ in range(n)]
    for u, v in aristas:
        N[u].add(v)
        N[v].add(u)
    return N


def vecindades_cerradas(n, aristas):
    """S_v = {v} ∪ N(v). El universo es V."""
    N = adyacencia(n, aristas)
    return [({i} | N[i]) for i in range(n)]


def a_set_cover(n, aristas):
    """Caso de set cover que conserva el costo: costo(S_v) = 1 = costo de v."""
    U = set(range(n))
    conjuntos = vecindades_cerradas(n, aristas)
    costo = [1] * n
    return U, conjuntos, costo


def es_dominante(D, n, aristas):
    D = set(D)
    N = adyacencia(n, aristas)
    return all(v in D or (N[v] & D) for v in range(n))


def set_cover_goloso(U, conjuntos, costo):
    """Goloso por costo por elemento nuevo. Anota el precio de cada elemento."""
    falta, elegidos, precio = set(U), [], {}
    while falta:
        j = min(
            (j for j in range(len(conjuntos)) if conjuntos[j] & falta),
            key=lambda j: Fraction(costo[j], len(conjuntos[j] & falta)),
        )
        nuevos = conjuntos[j] & falta
        for e in nuevos:
            precio[e] = Fraction(costo[j], len(nuevos))
        falta -= nuevos
        elegidos.append(j)
    return elegidos, precio


def dominante_goloso(n, aristas):
    """Aproximación de razón H_n: goloso de set cover sobre las vecindades."""
    U, conjuntos, costo = a_set_cover(n, aristas)
    elegidos, precio = set_cover_goloso(U, conjuntos, costo)
    return set(elegidos), precio


def dominante_optimo(n, aristas):
    for k in range(n + 1):
        for S in itertools.combinations(range(n), k):
            if es_dominante(S, n, aristas):
                return k, set(S)
    return n, set(range(n))


# ---------------------------------------------------------------------------
# Reducción desde vertex cover (NP-completitud)
# ---------------------------------------------------------------------------

def cubrimiento_optimo(n, aristas):
    def cubre(C):
        return all(u in C or v in C for u, v in aristas)

    for k in range(n + 1):
        for S in itertools.combinations(range(n), k):
            if cubre(set(S)):
                return k, set(S)
    return n, set(range(n))


def vc_a_dominante(n, aristas):
    """Un vértice nuevo por arista, unido a los dos extremos.

    Los aislados de G tienen que entrar en todo dominante: k' = k + aislados.
    """
    incidentes = set()
    extra = []
    for i, (u, v) in enumerate(aristas):
        x = n + i
        extra.append((u, x))
        extra.append((v, x))
        incidentes.add(u)
        incidentes.add(v)
    n2 = n + len(aristas)
    E2 = list(aristas) + extra
    aislados = n - len(incidentes)
    return n2, E2, aislados


# ---------------------------------------------------------------------------
# k-center con distancias 1 y 2
# ---------------------------------------------------------------------------

def distancias_12(n, aristas):
    E = {frozenset(e) for e in aristas}
    d = [[0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            w = 1 if frozenset((i, j)) in E else 2
            d[i][j] = d[j][i] = w
    return d


def mas_lejano(d, k, primero=0):
    C = [primero]
    n = len(d)
    while len(C) < k:
        C.append(max(range(n), key=lambda j: min(d[j][c] for c in C)))
    return C


def radio(d, C):
    n = len(d)
    return max(min(d[p][c] for c in C) for p in range(n))


def radio_optimo(d, k):
    n = len(d)
    return min(radio(d, S) for S in itertools.combinations(range(n), k))


# ---------------------------------------------------------------------------
# Grafos de las figuras
# ---------------------------------------------------------------------------

def tenedor():
    """0 en el centro, dos brazos de largo 2. γ = 2; el goloso puede pagar 3."""
    return 5, [(0, 1), (0, 2), (1, 3), (2, 4)]


def camino(n):
    return [(i, i + 1) for i in range(n - 1)]


def estrella(n):
    return [(0, i) for i in range(1, n)]


# ---------------------------------------------------------------------------
# Figuras
# ---------------------------------------------------------------------------

def _coords_tenedor():
    return {
        0: (0.0, 0.0),
        1: (-1.1, 0.85),
        2: (1.1, 0.85),
        3: (-1.7, 1.85),
        4: (1.7, 1.85),
    }


def _coords_camino(n):
    return {i: (i * 1.4, 0.0) for i in range(n)}


def _dibujar_grafo(ax, n, aristas, pts, D=None, extra=None, titulo=""):
    D = set() if D is None else set(D)
    extra = extra or {}
    for u, v in aristas:
        ax.plot(
            [pts[u][0], pts[v][0]],
            [pts[u][1], pts[v][1]],
            color=extra.get("arista", "#94a3b8"),
            linewidth=2.0,
            zorder=1,
        )
    for i in range(n):
        x, y = pts[i]
        if i in D:
            color, edge, tc = "#3d5a80", "#1d3557", "white"
        elif i in extra.get("fuera", ()):
            color, edge, tc = "#e07a3d", "#9b2226", "white"
        else:
            color, edge, tc = "#f1f5f9", "#64748b", "#1d3557"
        ax.scatter([x], [y], s=480, c=color, edgecolors=edge, linewidths=1.6, zorder=3)
        ax.text(x, y, str(i), ha="center", va="center", color=tc, fontsize=12, zorder=4)
    ax.set_aspect("equal")
    ax.axis("off")
    xs = [pts[i][0] for i in range(n)]
    ys = [pts[i][1] for i in range(n)]
    ax.set_xlim(min(xs) - 0.7, max(xs) + 0.7)
    ax.set_ylim(min(ys) - 0.7, max(ys) + 0.7)
    ax.set_title(titulo, fontsize=11)


def figuras(ruta):
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch

    os.makedirs(ruta, exist_ok=True)

    # (a) tenedor: vecindades y goloso vs óptimo
    n, E = tenedor()
    S = vecindades_cerradas(n, E)
    Dgol, precio = dominante_goloso(n, E)
    gamma, Dopt = dominante_optimo(n, E)
    pts = _coords_tenedor()

    fig, axes = plt.subplots(1, 2, figsize=(9.2, 4.4))
    _dibujar_grafo(
        axes[0], n, E, pts, Dopt,
        titulo=rf"óptimo: $D={{{','.join(str(v) for v in sorted(Dopt))}}}$, $\gamma={gamma}$",
    )
    _dibujar_grafo(
        axes[1], n, E, pts, Dgol,
        extra={"fuera": set(range(n)) - Dgol},
        titulo=rf"goloso: $D={{{','.join(str(v) for v in sorted(Dgol))}}}$, $|D|={len(Dgol)}$",
    )
    fig.suptitle("cada $S_v$ es la vecindad cerrada; el costo de $S_v$ es 1", fontsize=12)
    fig.tight_layout()
    fig.savefig(os.path.join(ruta, "ejercicio-04-tenedor.png"), dpi=140)
    plt.close(fig)

    # tabla de vecindades y precios
    fig, ax = plt.subplots(figsize=(8.4, 3.8))
    ax.axis("off")
    filas = []
    for v in range(n):
        cubre = ",".join(str(x) for x in sorted(S[v]))
        marca = "sí" if v in Dgol else ""
        filas.append([str(v), f"{{{cubre}}}", str(len(S[v])), marca])
    tabla = ax.table(
        cellText=filas,
        colLabels=[r"$v$", r"$S_v = N[v]$", r"$|S_v|$", "el goloso lo toma"],
        loc="center",
        cellLoc="center",
    )
    tabla.auto_set_font_size(False)
    tabla.set_fontsize(11)
    tabla.scale(1.15, 1.7)
    for (r, c), cell in tabla.get_celld().items():
        cell.set_edgecolor("#cbd5e1")
        if r == 0:
            cell.set_facecolor("#3d5a80")
            cell.set_text_props(color="white", weight="bold")
        elif filas[r - 1][3] == "sí":
            cell.set_facecolor("#dbe4ee")
        else:
            cell.set_facecolor("#f8fafc")
    precios_txt = ", ".join(f"{e}: {p}" for e, p in sorted(precio.items()))
    ax.set_title(
        f"precios del goloso: {precios_txt}\n"
        rf"paga {len(Dgol)}, óptimo {gamma}, $H_5 = {H(5)}$  "
        rf"y ${len(Dgol)} \leq H_5 \cdot {gamma}$",
        fontsize=11,
        pad=12,
    )
    fig.tight_layout()
    fig.savefig(os.path.join(ruta, "ejercicio-04-vecindades.png"), dpi=140)
    plt.close(fig)

    # (a) H_n y el cobro a un conjunto del óptimo
    fig, ax = plt.subplots(figsize=(7.4, 4.2))
    ns = list(range(1, 17))
    ax.plot(ns, [float(H(t)) for t in ns], color="#3d5a80", linewidth=2.2, label=r"$H_n$")
    ax.plot(
        ns,
        [1 + math.log(t) for t in ns],
        color="#e07a3d",
        linewidth=1.6,
        linestyle="--",
        label=r"$1 + \ln n$",
    )
    ax.axhline(1, color="#94a3b8", linewidth=1.0)
    ax.set_xlabel(r"$n = |U| = |V|$")
    ax.set_ylabel("razón")
    ax.set_title(r"la razón $H_n$ crece; no es una constante")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(ruta, "ejercicio-04-armonico.png"), dpi=140)
    plt.close(fig)

    # cobro H_|S| sobre un conjunto: idea del lema
    fig, ax = plt.subplots(figsize=(7.6, 3.8))
    d = 6
    xs = list(range(1, d + 1))
    ys = [1 / (d - i + 1) for i in xs]
    ax.bar(xs, ys, color="#3d5a80", width=0.7)
    ax.plot(
        [0.5, d + 0.5],
        [float(H(d)), float(H(d))],
        color="#e07a3d",
        linewidth=1.6,
        linestyle="--",
        label=rf"$H_{d} = {H(d)}$",
    )
    for i, y in zip(xs, ys):
        ax.text(i, y + 0.04, rf"$1/{d - i + 1}$", ha="center", fontsize=10)
    ax.set_ylim(0, 1.25)
    ax.set_xticks(xs)
    ax.set_xticklabels([rf"$e_{i}$" for i in xs])
    ax.set_ylabel("precio acotado")
    ax.set_title(r"lema: $\sum_{e\in S}\mathrm{precio}(e) \leq c\cdot H_{|S|}$  ($c=1$, $|S|=6$)")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(ruta, "ejercicio-04-cobro.png"), dpi=140)
    plt.close(fig)

    # (b) P3: k-center con distancias 1 y 2
    n = 3
    E = camino(3)
    d = distancias_12(n, E)
    C_alg = mas_lejano(d, 1, primero=0)
    r_alg = radio(d, C_alg)
    C_opt = [1]
    r_opt = radio(d, C_opt)
    pts = _coords_camino(3)

    fig, axes = plt.subplots(1, 2, figsize=(9.4, 3.6))
    _dibujar_grafo(
        axes[0], n, E, pts, set(C_opt),
        titulo=rf"óptimo k-center: centro 1, radio {r_opt}"
        "\n"
        r"es dominante, $\gamma=1$",
    )
    axes[0].annotate(
        "1", xy=(0.7, 0.12), fontsize=10, color="#64748b",
    )
    axes[0].annotate(
        "1", xy=(2.05, 0.12), fontsize=10, color="#64748b",
    )
    axes[0].annotate(
        "2", xy=(1.35, -0.42), fontsize=10, color="#9b2226",
    )
    axes[0].plot([pts[0][0], pts[2][0]], [-0.28, -0.28], color="#9b2226", linewidth=1.2, linestyle=":")
    _dibujar_grafo(
        axes[1], n, E, pts, set(C_alg),
        extra={"fuera": {2}},
        titulo=rf"más lejano desde 0: radio {r_alg}"
        "\n"
        r"$\{0\}$ no es dominante",
    )
    fig.suptitle(r"$P_3$: la razón 2 mide el radio, no $|D|$", fontsize=12)
    fig.tight_layout()
    fig.savefig(os.path.join(ruta, "ejercicio-04-kcenter.png"), dpi=140)
    plt.close(fig)

    # (b) las dos medidas
    fig, ax = plt.subplots(figsize=(8.6, 3.4))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4)
    ax.axis("off")
    cajas = [
        (0.4, 1.3, 4.2, 2.2, "#3d5a80", "dominante mínimo",
         "minimiza $|D|$\n$k$ es el presupuesto\nrazón $= |A|/\\gamma$"),
        (5.4, 1.3, 4.2, 2.2, "#9b2226", "k-center",
         "minimiza el radio $r(C)$\n$k$ es el número exacto\nrazón $= r(A)/r^*$"),
    ]
    for x, y, w, h, col, titulo, cuerpo in cajas:
        caja = FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.05,rounding_size=0.15",
            facecolor="#f8fafc", edgecolor=col, linewidth=2.0,
        )
        ax.add_patch(caja)
        ax.text(x + w / 2, y + h - 0.45, titulo, ha="center", va="center",
                fontsize=13, color=col, fontweight="bold")
        ax.text(x + w / 2, y + 0.85, cuerpo, ha="center", va="center",
                fontsize=11, color="#334155")
    ax.annotate(
        "", xy=(5.35, 2.4), xytext=(4.65, 2.4),
        arrowprops=dict(arrowstyle="->", color="#94a3b8", lw=1.6),
    )
    ax.text(5.0, 2.85, "misma $k$,\notra medida", ha="center", fontsize=9, color="#64748b")
    ax.set_title("la reducción copia el grafo y cambia qué se minimiza", fontsize=12)
    fig.tight_layout()
    fig.savefig(os.path.join(ruta, "ejercicio-04-medidas.png"), dpi=140)
    plt.close(fig)

    print(f"figuras en {ruta}")


# ---------------------------------------------------------------------------
# Traza y pruebas
# ---------------------------------------------------------------------------

def traza():
    print("algoritmo: set cover con S_v = N[v], goloso por 1/|nuevos|")
    print()

    n, E = tenedor()
    U, conjuntos, costo = a_set_cover(n, E)
    D, precio = dominante_goloso(n, E)
    gamma, Dopt = dominante_optimo(n, E)
    print("(a) tenedor, n = 5")
    for v in range(n):
        print(f"    S_{v} = {sorted(conjuntos[v])}")
    print(f"    goloso D = {sorted(D)}  |D| = {len(D)}")
    print(f"    óptimo  D = {sorted(Dopt)}  γ = {gamma}")
    print(f"    precios { {e: str(p) for e, p in sorted(precio.items())} }")
    print(f"    H_5 = {H(5)}  y {len(D)} ≤ {H(5)}·{gamma} = {H(5) * gamma}")

    print()
    n = 3
    E = camino(3)
    d = distancias_12(n, E)
    C = mas_lejano(d, 1, primero=0)
    print("(b) P3, k = 1, distancias 1 y 2")
    print(f"    más lejano desde 0: C = {C}, radio = {radio(d, C)}")
    print(f"    óptimo de k-center: centro 1, radio = {radio(d, [1])}")
    print(f"    {C} es dominante: {es_dominante(C, n, E)}")
    print("    la razón 2 compara radios (2/1); no dice nada de |D|/γ = 1/1")
    print("    y el conjunto que devuelve ni siquiera es factible")


def probar():
    rng = random.Random(4)
    for _ in range(80):
        n = rng.randint(1, 7)
        E = [(a, b) for a in range(n) for b in range(a + 1, n) if rng.random() < 0.35]
        D, precio = dominante_goloso(n, E)
        assert es_dominante(D, n, E)
        assert sum(precio.values()) == len(D)
        gamma, _ = dominante_optimo(n, E)
        assert len(D) <= H(n) * gamma + Fraction(1, 10 ** 9)
        # el costo se conserva: cada solución de un lado es solución del otro
        U, conjuntos, costo = a_set_cover(n, E)
        for S in itertools.chain.from_iterable(
            itertools.combinations(range(n), k) for k in range(n + 1)
        ):
            S = set(S)
            cubre = set().union(*(conjuntos[v] for v in S)) >= U if S else (n == 0)
            assert cubre == es_dominante(S, n, E)

    n, E = tenedor()
    D, _ = dominante_goloso(n, E)
    gamma, _ = dominante_optimo(n, E)
    assert gamma == 2 and len(D) == 3

    n, E = 3, camino(3)
    d = distancias_12(n, E)
    C = mas_lejano(d, 1, primero=0)
    assert radio(d, C) == 2 and radio(d, [1]) == 1
    assert not es_dominante(C, n, E) and es_dominante([1], n, E)
    assert radio(d, C) <= 2 * radio_optimo(d, 1) + 1e-12

    D, _ = dominante_goloso(7, estrella(7))
    assert D == {0}

    # la reducción desde vertex cover conserva el sí/no
    for _ in range(40):
        n = rng.randint(1, 5)
        E = [(a, b) for a in range(n) for b in range(a + 1, n) if rng.random() < 0.5]
        tau, _ = cubrimiento_optimo(n, E)
        n2, E2, aislados = vc_a_dominante(n, E)
        gamma, _ = dominante_optimo(n2, E2)
        assert gamma == tau + aislados

    print("80 grafos: goloso dominante y ≤ H_n·γ; tenedor 3 vs 2; P3 radio 2; VC se conserva")


def parse_args(argv):
    p = argparse.ArgumentParser(description="ejercicio-04: dominante por set cover")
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
