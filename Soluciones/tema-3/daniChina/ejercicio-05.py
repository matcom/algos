"""ejercicio-05: qué refutaría cada resultado hipotético.


Uso:
    python3 ejercicio-05.py
    python3 ejercicio-05.py --solo-pruebas
"""

from __future__ import annotations

import argparse
import itertools
import math
import os
import random
import sys

DIR_FIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figuras")

# P ≠ NP, ETH (s_3 > 0), SETH (s_∞ = 1). Vacío = ninguna de las tres.
VEREDICTOS = {
    "a": set(),
    "b": {"ETH"},
    "c": set(),
    "d": {"SETH"},
    "e": {"P≠NP"},
    "f": {"P≠NP"},
    "g": set(),
    "h": {"P≠NP"},
    "i": set(),
    "j": {"P≠NP"},
}

SQRT2 = math.sqrt(2)


# ---------------------------------------------------------------------------
# Vertex cover con parámetro k: O(2^k (n + m))
# ---------------------------------------------------------------------------

def cover_k(aristas, k, cuenta=None):
    if cuenta is not None:
        cuenta[0] += 1
    if not aristas:
        return True
    if k == 0:
        return False
    u, v = aristas[0]
    for x in (u, v):
        resto = [(a, b) for a, b in aristas if a != x and b != x]
        if cover_k(resto, k - 1, cuenta):
            return True
    return False


def cubrimiento_emparejamiento(aristas):
    C, M = set(), []
    for u, v in aristas:
        if u not in C and v not in C:
            C |= {u, v}
            M.append((u, v))
    return C, M


# ---------------------------------------------------------------------------
# Independiente: ramificar en un vértice de grado ≥ 3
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


def a_independiente(phi):
    """3-SAT → independiente: 3m vértices, k = m."""
    V = [(j, i) for j in range(len(phi)) for i in range(3)]
    E = [
        (u, v) for u, v in itertools.combinations(V, 2)
        if u[0] == v[0] or phi[u[0]][u[1]] == -phi[v[0]][v[1]]
    ]
    return V, E, len(phi)


# ---------------------------------------------------------------------------
# Suma de subconjuntos: O(n T)
# ---------------------------------------------------------------------------

def suma_subconjuntos(nums, T):
    ok = [False] * (T + 1)
    ok[0] = True
    for x in nums:
        if x > T:
            continue
        for s in range(T, x - 1, -1):
            if ok[s - x]:
                ok[s] = True
        if ok[T]:
            return True
    return ok[T]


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


# ---------------------------------------------------------------------------
# Hueco del TSP: d = 1 en aristas, c = (α-1)n + 2 en el resto
# ---------------------------------------------------------------------------

def entrada_tsp(n, aristas, alfa):
    caro = (alfa - 1) * n + 2
    E = {frozenset(e) for e in aristas}
    return [
        [0 if i == j else 1 if frozenset((i, j)) in E else caro for j in range(n)]
        for i in range(n)
    ]


def costo_ciclo(d, perm):
    n = len(perm)
    return sum(d[perm[i]][perm[(i + 1) % n]] for i in range(n))


def tsp_optimo(d):
    n = len(d)
    return min(costo_ciclo(d, (0,) + p) for p in itertools.permutations(range(1, n)))


def tsp_cota_no(n, alfa):
    """(n-1) + c, con c = (α-1)n + 2. Queda α n + 1."""
    return (n - 1) + ((alfa - 1) * n + 2)


# ---------------------------------------------------------------------------
# Figuras
# ---------------------------------------------------------------------------

def figuras(ruta):
    import matplotlib.pyplot as plt

    os.makedirs(ruta, exist_ok=True)

    # 1. Qué hipótesis forbids qué tiempos
    fig, ax = plt.subplots(figsize=(8.4, 4.6))
    ns = list(range(4, 41))
    ax.plot(ns, [t ** 6 for t in ns], color="#94a3b8", linewidth=2.0, label=r"$n^6$  (polinomial)")
    ax.plot(ns, [1.3 ** t for t in ns], color="#3d5a80", linewidth=2.0, label=r"$1{,}3^n$  (sigue exponencial)")
    ax.plot(ns, [2 ** (t ** 0.5) for t in ns], color="#e07a3d", linewidth=2.2, label=r"$2^{\sqrt{n}}$  (es $2^{o(n)}$)")
    ax.plot(ns, [1.99 ** t for t in ns], color="#9b2226", linewidth=1.6, linestyle="--",
            label=r"$1{,}99^n = 2^{0{,}994\, n}$")
    ax.set_yscale("log")
    ax.set_xlabel(r"$n$")
    ax.set_ylabel("tiempo (escala log)")
    ax.set_title(r"P $\neq$ NP prohíbe $n^{O(1)}$; ETH prohíbe $2^{o(n)}$; SETH, $2^{\delta n}$ con $\delta<1$")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=False, fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(ruta, "ejercicio-05-tiempos.png"), dpi=140)
    plt.close(fig)

    # 2. s_k y la SETH
    fig, ax = plt.subplots(figsize=(7.6, 4.2))
    ks = list(range(3, 12))
    # dibujo esquemático: s_k creciente hacia 1, sin valores reales
    sk = [0.38 + (1 - 0.38) * (1 - math.exp(-0.35 * (k - 3))) for k in ks]
    ax.plot(ks, sk, color="#3d5a80", linewidth=2.2, marker="o", label=r"$s_k$ (esquema)")
    ax.axhline(1.0, color="#94a3b8", linewidth=1.0)
    ax.axhline(math.log2(1.99), color="#9b2226", linestyle="--", linewidth=1.6,
               label=rf"$\log_2 1{{,}}99 \approx {math.log2(1.99):.3f}$")
    ax.axhline(math.log2(1.3), color="#e07a3d", linestyle=":", linewidth=1.6,
               label=rf"$\log_2 1{{,}}3 \approx {math.log2(1.3):.3f}$  (inciso c)")
    ax.set_ylim(0, 1.15)
    ax.set_xlabel(r"$k$")
    ax.set_ylabel(r"$s_k$")
    ax.set_title(r"SETH: $s_k \to 1$. (d) pone $s_k \leq \log_2 1{,}99 < 1$ para todo $k$")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=False, fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(ruta, "ejercicio-05-seth.png"), dpi=140)
    plt.close(fig)

    # 3. Razones de vertex cover
    fig, ax = plt.subplots(figsize=(8.4, 2.8))
    ax.set_xlim(1.2, 2.15)
    ax.set_ylim(0, 1.4)
    ax.set_yticks([])
    marcas = [
        (1.4, "#e07a3d", "1,4  (j)", 1.12),
        (SQRT2, "#9b2226", r"$\sqrt{2}$", 0.92),
        (1.5, "#3d5a80", "1,5  (i)", 1.12),
        (2.0, "#1d3557", "2", 1.12),
    ]
    ax.plot([1.22, 2.12], [0.7, 0.7], color="#cbd5e1", linewidth=6, solid_capstyle="round")
    ax.axvspan(1.22, SQRT2, color="#9b2226", alpha=0.12)
    ax.axvspan(SQRT2, 2.0, color="#3d5a80", alpha=0.10)
    for x, col, lab, hy in marcas:
        ax.plot([x], [0.7], "o", color=col, markersize=10, zorder=3)
        ax.text(x, hy, lab, ha="center", fontsize=10, color=col)
    ax.text(1.28, 0.22, r"NP-duro $(\sqrt{2}-\varepsilon)$", fontsize=9, color="#9b2226")
    ax.text(1.70, 0.25, r"entre $\sqrt{2}$ y 2 no se sabe", fontsize=9, color="#3d5a80")
    ax.set_xlabel("razón de vertex cover")
    ax.set_title("(i) 1,5 no toca nada; (j) 1,4 está por debajo de $\\sqrt{2}$")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(ruta, "ejercicio-05-vc.png"), dpi=140)
    plt.close(fig)

    # 4. Hueco de k-center: P3
    fig, axes = plt.subplots(1, 2, figsize=(8.8, 3.4))
    pts = [(0, 0), (1.5, 0), (3.0, 0)]
    for ax, centros, titulo, naranja in (
        (axes[0], {1}, r"hay dominante de tamaño 1: $r^*=1$", set()),
        (axes[1], {0}, r"sin dominante de tamaño 1: $r^*=2$", {2}),
    ):
        ax.plot([0, 3], [0, 0], color="#94a3b8", linewidth=2)
        ax.plot([0, 3], [-0.35, -0.35], color="#9b2226", linewidth=1.2, linestyle=":")
        ax.text(1.5, -0.55, "2", ha="center", color="#9b2226", fontsize=10)
        ax.text(0.75, 0.18, "1", ha="center", color="#64748b", fontsize=10)
        ax.text(2.25, 0.18, "1", ha="center", color="#64748b", fontsize=10)
        for i, (x, y) in enumerate(pts):
            if i in centros:
                c, e, tc = "#3d5a80", "#1d3557", "white"
            elif i in naranja:
                c, e, tc = "#e07a3d", "#9b2226", "white"
            else:
                c, e, tc = "#f1f5f9", "#64748b", "#1d3557"
            ax.scatter([x], [y], s=480, c=c, edgecolors=e, linewidths=1.6, zorder=3)
            ax.text(x, y, str(i), ha="center", va="center", color=tc, fontsize=12, zorder=4)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_xlim(-0.5, 3.5)
        ax.set_ylim(-0.85, 0.7)
        ax.set_title(titulo, fontsize=11)
    fig.suptitle(r"(f) $1{,}9 < 2$: una $(2-\varepsilon)$-aproximación decide el dominante", fontsize=12)
    fig.tight_layout()
    fig.savefig(os.path.join(ruta, "ejercicio-05-kcenter.png"), dpi=140)
    plt.close(fig)

    # 5. Hueco del TSP, también con α = n
    fig, ax = plt.subplots(figsize=(7.8, 4.2))
    ns = list(range(4, 13))
    ax.plot(ns, [t for t in ns], color="#3d5a80", linewidth=2.2, label=r"sí: OPT $= n$")
    ax.plot(ns, [2 * t for t in ns], color="#94a3b8", linewidth=1.4, linestyle="--",
            label=r"$2n$  (techo de una 2-aprox en las sí)")
    ax.plot(ns, [tsp_cota_no(t, 2) for t in ns], color="#9b2226", linewidth=2.0,
            label=r"no, $\alpha=2$: $\geq 2n+1$")
    ax.plot(ns, [t * t for t in ns], color="#e07a3d", linewidth=1.6, linestyle=":",
            label=r"sí, $\alpha=n$: techo $n\cdot n = n^2$")
    ax.plot(ns, [tsp_cota_no(t, t) for t in ns], color="#c45c1a", linewidth=2.0,
            label=r"no, $\alpha=n$: $\geq n^2+1$")
    ax.set_xlabel(r"$n$ ciudades")
    ax.set_ylabel("costo")
    ax.set_title(r"(h) el hueco también funciona con $\alpha(n)=n$: $n^2$ contra $n^2+1$")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(ruta, "ejercicio-05-tsp.png"), dpi=140)
    plt.close(fig)

    # 6. Suma: T = n^5 es polinomial
    fig, ax = plt.subplots(figsize=(7.6, 4.2))
    ns = list(range(2, 12))
    ax.plot(ns, [t * (t ** 5) for t in ns], color="#3d5a80", linewidth=2.2,
            label=r"$nT$ con $T=n^5$  ($n^6$, polinomial)")
    ax.plot(ns, [t * (2 ** t) for t in ns], color="#9b2226", linewidth=2.0,
            label=r"$nT$ con $T=2^n$  (exponencial en bits)")
    ax.set_yscale("log")
    ax.set_xlabel(r"$n$")
    ax.set_ylabel("celdas de la tabla")
    ax.set_title(r"(g) $T \leq n^5$ convierte $O(nT)$ en polinomial; no toca P $\neq$ NP")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(ruta, "ejercicio-05-suma.png"), dpi=140)
    plt.close(fig)

    # 7. Tabla de veredictos
    fig, ax = plt.subplots(figsize=(9.2, 5.4))
    ax.axis("off")
    filas = [
        ["(a)", r"$1{,}1^k(n+m)$ vertex cover", "—"],
        ["(b)", r"$2^{\sqrt{N}}$ independiente", "ETH"],
        ["(c)", r"$1{,}3^n$  3-SAT", "—"],
        ["(d)", r"todo $k$-SAT en $1{,}99^n$", "SETH"],
        ["(e)", "FPTAS makespan, $m$ libre", "P ≠ NP"],
        ["(f)", r"$1{,}9$-aprox k-center", "P ≠ NP"],
        ["(g)", r"suma con $T\leq n^5$", "—"],
        ["(h)", r"TSP razón $n$", "P ≠ NP"],
        ["(i)", r"$1{,}5$-aprox vertex cover", "—"],
        ["(j)", r"$1{,}4$-aprox vertex cover", "P ≠ NP"],
    ]
    tabla = ax.table(
        cellText=filas,
        colLabels=["", "resultado hipotético", "refuta"],
        loc="center",
        cellLoc="center",
        colWidths=[0.1, 0.58, 0.22],
    )
    tabla.auto_set_font_size(False)
    tabla.set_fontsize(10)
    tabla.scale(1.15, 1.55)
    colores = {
        "ETH": "#dbe4ee",
        "SETH": "#fde8d0",
        "P ≠ NP": "#f6d5d0",
        "—": "#f8fafc",
    }
    for (r, c), cell in tabla.get_celld().items():
        cell.set_edgecolor("#cbd5e1")
        if r == 0:
            cell.set_facecolor("#3d5a80")
            cell.set_text_props(color="white", weight="bold")
        elif c == 2:
            cell.set_facecolor(colores[filas[r - 1][2]])
        else:
            cell.set_facecolor("#f8fafc")
    ax.set_title("ejercicio-05: cada hipotético, la hipótesis que cae", fontsize=13, pad=16)
    fig.tight_layout()
    fig.savefig(os.path.join(ruta, "ejercicio-05-tabla.png"), dpi=140)
    plt.close(fig)

    print(f"figuras en {ruta}")


# ---------------------------------------------------------------------------
# Traza y pruebas
# ---------------------------------------------------------------------------

def traza():
    print("veredictos: P ≠ NP  |  ETH (s_3 > 0)  |  SETH (s_∞ = 1)")
    print()
    etiquetas = {
        "a": "vertex cover 1,1^k (n+m)",
        "b": "independiente 2^{√N}",
        "c": "3-SAT 1,3^n",
        "d": "todo k-SAT 1,99^n",
        "e": "FPTAS makespan, m libre",
        "f": "k-center 1,9-aprox",
        "g": "suma T ≤ n^5",
        "h": "TSP razón n",
        "i": "vertex cover 1,5-aprox",
        "j": "vertex cover 1,4-aprox",
    }
    for clave in "abcdefghij":
        v = VEREDICTOS[clave]
        txt = ", ".join(sorted(v)) if v else "ninguna"
        print(f"  ({clave}) {etiquetas[clave]:<32} → {txt}")

    print()
    print("cuentas que sostienen la tabla")
    print(f"  log2(1,1) = {math.log2(1.1):.4f}  →  1,1^k = 2^{{Θ(k)}}, no 2^{{o(k)}}")
    print(f"  √N / N → 0:  2^{{√N}} es 2^{{o(N)}}")
    print(f"  log2(1,3) = {math.log2(1.3):.4f} > 0  →  no anula s_3")
    print(f"  log2(1,99) = {math.log2(1.99):.4f} < 1  →  s_∞ ≤ ese número")
    print(f"  1,9 < 2,  √2 = {SQRT2:.4f},  1,4 < √2 < 1,5")
    n = 8
    print(f"  TSP n={n}, α=n: techo en las sí {n*n}, piso en las no {tsp_cota_no(n, n)}")
    nums, T = [3, 5, 7, 9, 11], 16
    print(f"  suma {nums} T={T}: {suma_subconjuntos(nums, T)}  (tabla O(nT))")


def probar():
    rng = random.Random(5)
    for _ in range(200):
        n = rng.randint(1, 7)
        E = [(a, b) for a in range(n) for b in range(a + 1, n) if rng.random() < 0.4]
        for k in range(4):
            c = [0]
            bruta = any(
                all(a in S or b in S for a, b in E)
                for t in range(min(k, n) + 1)
                for S in map(set, itertools.combinations(range(n), t))
            )
            assert cover_k(E, k, c) == bruta
            assert c[0] <= 2 ** (k + 1) - 1

    for _ in range(40):
        n = rng.randint(1, 8)
        E = [(a, b) for a in range(n) for b in range(a + 1, n) if rng.random() < 0.35]
        alfa, _ = independiente_max(n, E)
        bruta = max(
            (len(S) for t in range(n + 1)
             for S in itertools.combinations(range(n), t)
             if not any(a in S and b in S for a, b in E)),
            default=0,
        )
        assert alfa == bruta

    phi = [[1, 2, -3], [-1, 2, 3]]
    V, E, k = a_independiente(phi)
    assert len(V) == 3 * 2 and k == 2

    assert suma_subconjuntos([3, 5, 7, 9, 11], 16) is True
    assert suma_subconjuntos([3, 5, 7], 2) is False
    n = 6
    nums = list(range(1, n + 1))
    T = n ** 5
    # 21 ≤ n^5; la tabla cabe y es correcta
    assert T >= sum(nums)
    assert suma_subconjuntos(nums, sum(nums)) is True

    d = distancias_12(3, [(0, 1), (1, 2)])
    assert radio(d, [1]) == 1 and radio(d, [0]) == 2

    cubo = [(u, u ^ b) for u in range(8) for b in (1, 2, 4) if u < u ^ b]
    d2 = entrada_tsp(8, cubo, 2)
    assert tsp_optimo(d2) == 8
    assert tsp_cota_no(8, 2) == 17
    assert tsp_cota_no(8, 8) == 8 * 8 + 1
    assert 8 * 8 < tsp_cota_no(8, 8)

    C, M = cubrimiento_emparejamiento([(0, 1), (1, 2), (2, 3), (3, 0), (0, 2)])
    assert len(C) == 2 * len(M)

    assert 1.4 < SQRT2 < 1.5
    assert 1.9 < 2
    assert math.log2(1.99) < 1
    assert math.log2(1.3) > 0
    # 1,1^k no es 2^{o(k)}: el exponente es Θ(k)
    assert math.log2(1.1) > 0

    assert VEREDICTOS["a"] == set()
    assert VEREDICTOS["b"] == {"ETH"}
    assert VEREDICTOS["d"] == {"SETH"}
    assert VEREDICTOS["e"] == {"P≠NP"}
    assert VEREDICTOS["g"] == set()
    assert VEREDICTOS["h"] == {"P≠NP"}
    assert VEREDICTOS["i"] == set()
    assert VEREDICTOS["j"] == {"P≠NP"}

    print("cover_k, independiente, suma, k-center, TSP y las diez cuentas: ok")


def parse_args(argv):
    p = argparse.ArgumentParser(description="ejercicio-05: hipotéticos contra P≠NP, ETH, SETH")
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
