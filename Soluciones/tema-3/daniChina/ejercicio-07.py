"""ejercicio-07: números en unario. Quién cae en P y quién no.

Uso:
    python3 ejercicio-07.py
    python3 ejercicio-07.py --solo-pruebas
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


# ---------------------------------------------------------------------------
# Tamaños
# ---------------------------------------------------------------------------

def bits_de(x):
    return max(1, int(x).bit_length()) if x >= 0 else 1


def tamano_binario(numeros, extra=0):
    return extra + sum(bits_de(a) for a in numeros)


def tamano_unario(numeros, extra=0):
    return extra + sum(max(1, int(a)) for a in numeros)


# ---------------------------------------------------------------------------
# Suma, partición, mochila
# ---------------------------------------------------------------------------

def suma_subconjuntos(numeros, T):
    """True si algún subconjunto suma T. Tabla O(nT)."""
    if T < 0:
        return False
    alcanza = [False] * (T + 1)
    alcanza[0] = True
    for a in numeros:
        for s in range(T, a - 1, -1):
            if alcanza[s - a]:
                alcanza[s] = True
        if alcanza[T]:
            return True
    return alcanza[T]


def particion(numeros):
    total = sum(numeros)
    if total % 2:
        return False
    return suma_subconjuntos(numeros, total // 2)


def mochila_capacidad(p, v, W):
    """Tabla por capacidad: O(nW). Devuelve (valor, objetos)."""
    n = len(p)
    dp = [[0] * (W + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        pi, vi = p[i - 1], v[i - 1]
        for c in range(W + 1):
            dp[i][c] = dp[i - 1][c]
            if pi <= c:
                dp[i][c] = max(dp[i][c], dp[i - 1][c - pi] + vi)
    S, c = [], W
    for i in range(n, 0, -1):
        if dp[i][c] != dp[i - 1][c]:
            S.append(i - 1)
            c -= p[i - 1]
    return dp[n][W], S[::-1]


def mochila_valores(p, v, W):
    """Mochila exacta por valores: O(n * sum(v))."""
    V = sum(v)
    INF = 10 ** 18
    peso = [0] + [INF] * V
    mejoro = []
    for i in range(len(p)):
        fila = bytearray(V + 1)
        for x in range(V, v[i] - 1, -1):
            if peso[x - v[i]] + p[i] < peso[x]:
                peso[x] = peso[x - v[i]] + p[i]
                fila[x] = 1
        mejoro.append(fila)
    mejor = max((x for x in range(V + 1) if peso[x] <= W), default=0)
    S, x = [], mejor
    for i in reversed(range(len(p))):
        if mejoro[i][x]:
            S.append(i)
            x -= v[i]
    return mejor, S[::-1]


def fptas_mochila(p, v, W, eps):
    """FPTAS: eps es Fraction. O(n^3 / eps)."""
    caben = [i for i in range(len(p)) if p[i] <= W]
    if not caben:
        return 0, []
    n, vmax = len(caben), max(v[i] for i in caben)
    vr = [(v[i] * n * eps.denominator) // (eps.numerator * vmax) for i in caben]
    _, S = mochila_valores([p[i] for i in caben], vr, W)
    S = [caben[j] for j in S]
    return sum(v[i] for i in S), S


def fuerza_bruta_mochila(p, v, W):
    n, mejor = len(p), 0
    for mask in range(1 << n):
        S = [i for i in range(n) if mask >> i & 1]
        if sum(p[i] for i in S) <= W:
            mejor = max(mejor, sum(v[i] for i in S))
    return mejor


# ---------------------------------------------------------------------------
# 3-SAT → suma (la construcción de las notas)
# ---------------------------------------------------------------------------

def a_suma(clausulas, n, base=10, meta_clausula=4):
    k = len(clausulas)
    filas = []
    for i in range(1, n + 1):
        for nombre, lit in ((f"y{i}", i), (f"z{i}", -i)):
            filas.append((nombre, [int(c == i - 1) for c in range(n)] +
                          [int(lit in cl) for cl in clausulas]))
    for j in range(k):
        for nombre, h in ((f"g{j + 1}", 1), (f"h{j + 1}", 2)):
            filas.append((nombre, [0] * n + [h * (c == j) for c in range(k)]))
    meta = [1] * n + [meta_clausula] * k
    valor = lambda digitos: sum(d * base ** e for e, d in enumerate(reversed(digitos)))
    return filas, [valor(d) for _, d in filas], valor(meta), meta


def tres_particion(numeros, B):
    """Fuerza bruta: grupos de tres que suman B. n pequeño."""
    n = len(numeros)
    if n % 3 or sum(numeros) != (n // 3) * B:
        return False
    idxs = list(range(n))

    def rec(quedan):
        if not quedan:
            return True
        a = quedan[0]
        for b, c in itertools.combinations(quedan[1:], 2):
            if numeros[a] + numeros[b] + numeros[c] == B:
                resto = [x for x in quedan if x not in (a, b, c)]
                if rec(resto):
                    return True
        return False

    return rec(idxs)


def makespan_desde_3particion(numeros, B):
    """Copia: 3q tareas t_i = a_i, m = q máquinas, ¿makespan ≤ B?"""
    q = len(numeros) // 3
    return list(numeros), q, B


def makespan_optimo(tareas, m):
    """Fuerza bruta: asignar n tareas a m máquinas. n chico."""
    n = len(tareas)
    mejor = sum(tareas)
    for asign in itertools.product(range(m), repeat=n):
        cargas = [0] * m
        for i, maq in enumerate(asign):
            cargas[maq] += tareas[i]
        mejor = min(mejor, max(cargas))
    return mejor


def tsp_optimo_12(n, aristas):
    """TSP con d=1 en aristas, d=2 fuera. n chico."""
    E = {frozenset(e) for e in aristas}

    def d(u, v):
        return 1 if frozenset((u, v)) in E else 2

    mejor = 2 * n
    for p in itertools.permutations(range(1, n)):
        ciclo = (0,) + p
        c = sum(d(ciclo[i], ciclo[(i + 1) % n]) for i in range(n))
        mejor = min(mejor, c)
    return mejor


# ---------------------------------------------------------------------------
# Figuras
# ---------------------------------------------------------------------------

def figuras(ruta):
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch, Rectangle

    os.makedirs(ruta, exist_ok=True)

    ks = list(range(4, 13))
    T = [2 ** k for k in ks]
    n = 8
    binario = [n * (k + 1) + (k + 1) for k in ks]
    unario = [n * t + t for t in T]
    tabla = [n * t for t in T]

    fig, ax = plt.subplots(figsize=(8.4, 4.6))
    ax.semilogy(ks, binario, "o-", color="#3d5a80", label=r"$|I|_{\mathrm{bin}} \sim n\log T$")
    ax.semilogy(ks, unario, "s-", color="#2a9d8f", label=r"$|I|_{\mathrm{una}} \sim nT$")
    ax.semilogy(ks, tabla, "D--", color="#9b2226", label=r"tiempo de la tabla $O(nT)$")
    ax.set_xlabel(r"$k$  (la meta es $T = 2^k$, $n = 8$ números)")
    ax.set_ylabel("símbolos / pasos (log)")
    ax.set_title("la tabla es exponencial en los bits, polinomial en el unario")
    ax.legend(frameon=False)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(ruta, "ejercicio-07-tamanos.png"), dpi=140)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9.4, 3.6))
    ax.axis("off")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.2)
    filas = [
        ("suma / partición / mochila", "P", "#d8f3dc",
         r"tabla $O(nT)$ o $O(nW)$; $T,W \leq |I|$"),
        ("3-PARTICIÓN", "NP-completo", "#f8d7da",
         "difícil ya con números chicos"),
        ("makespan, $m$ libre", "NP-duro", "#f8d7da",
         "copia 3-PARTICIÓN; no agranda números"),
        ("TSP distancias 1 y 2", "NP-completo", "#f8d7da",
         "el grafo pesa, no los números"),
    ]
    ax.text(5, 3.85, "en unario: tres caen en P, tres siguen difíciles",
            ha="center", fontsize=12)
    for i, (nombre, ver, color, nota) in enumerate(filas):
        y = 2.7 - 0.7 * i
        ax.add_patch(FancyBboxPatch((0.25, y), 9.5, 0.62,
                                    boxstyle="round,pad=0.02,rounding_size=0.08",
                                    facecolor=color, edgecolor="#334155", linewidth=0.8))
        ax.text(0.45, y + 0.32, nombre, va="center", fontsize=11, color="#1d3557")
        ax.text(5.15, y + 0.32, ver, va="center", fontsize=11, color="#1d3557",
                fontweight="bold")
        ax.text(7.05, y + 0.32, nota, va="center", fontsize=9, color="#334155")
    fig.tight_layout()
    fig.savefig(os.path.join(ruta, "ejercicio-07-mapa.png"), dpi=140)
    plt.close(fig)

    # 3-SAT → suma: dígitos vs unario
    phi = [[1, 2, -3], [-1, 2, 3]]
    filas, numeros, T, meta = a_suma(phi, 3)
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.3))
    ax = axes[0]
    ax.set_xlim(-0.5, 5.5)
    ax.set_ylim(-0.8, 11.5)
    ax.axis("off")
    ax.set_title(r"salida en binario / decimal: $O((n+k)^2)$ dígitos", fontsize=10)
    nombres = [f[0] for f in filas] + ["T"]
    vals = numeros + [T]
    for i, (nm, a) in enumerate(zip(nombres, vals)):
        ax.text(-0.3, 10.4 - i, nm, fontsize=8, color="#334155", va="center")
        ax.text(1.3, 10.4 - i, f"{a:05d}", fontsize=8, family="monospace", va="center",
                color="#1d3557")
    ax.text(2.7, 5, "cinco dígitos\ncada uno", fontsize=9, color="#3d5a80")
    ax = axes[1]
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.set_title(rf"la misma $T = {T}$ en unario: {T} palitos", fontsize=10)
    ax.add_patch(Rectangle((0.08, 0.18), 0.84, 0.62, facecolor="#f8d7da",
                           edgecolor="#9b2226", linewidth=1.2))
    ax.text(0.5, 0.55, rf"$|{T}|_{{\mathrm{{una}}}} = {T}$", ha="center", fontsize=14,
            color="#9b2226")
    ax.text(0.5, 0.32, "exponencial en $n+k$\n(la fórmula cabe en $O(nk)$)",
            ha="center", fontsize=9, color="#334155")
    fig.suptitle(r"3-SAT $\to$ suma: polinomial en decimal, no en unario", fontsize=12)
    fig.tight_layout()
    fig.savefig(os.path.join(ruta, "ejercicio-07-reduccion.png"), dpi=140)
    plt.close(fig)

    # makespan copia
    fig, ax = plt.subplots(figsize=(8.6, 4.2))
    ax.set_xlim(-0.4, 8.2)
    ax.set_ylim(-0.6, 4.4)
    ax.axis("off")
    ax.set_title(r"3-PARTICIÓN $\to$ makespan: copia $t_i = a_i$, $m = q$; no agranda")
    nums = [6, 6, 7, 7, 7, 7]
    cols = ["#3d5a80", "#2a9d8f", "#e9c46a", "#f4a261", "#e76f51", "#9b2226"]
    x = 0.2
    for a, c in zip(nums, cols):
        ax.add_patch(Rectangle((x, 2.4), 0.7, a / 20 * 1.6, facecolor=c,
                               edgecolor="#1d3557", linewidth=0.8))
        ax.text(x + 0.35, 2.15, str(a), ha="center", fontsize=10)
        x += 0.9
    ax.text(2.8, 3.95, r"entrada: $a_i$, $B=20$", ha="center", fontsize=10)
    ax.add_patch(Rectangle((0.3, 0.15), 3.3, 1.6, facecolor="#edf2fb",
                           edgecolor="#3d5a80", linewidth=1.1))
    ax.add_patch(Rectangle((4.4, 0.15), 3.3, 1.6, facecolor="#edf2fb",
                           edgecolor="#3d5a80", linewidth=1.1))
    ax.add_patch(Rectangle((0.5, 0.3), 0.9, 6 / 20 * 1.3, facecolor=cols[0],
                           edgecolor="#1d3557"))
    ax.add_patch(Rectangle((1.5, 0.3), 0.9, 7 / 20 * 1.3, facecolor=cols[2],
                           edgecolor="#1d3557"))
    ax.add_patch(Rectangle((2.5, 0.3), 0.9, 7 / 20 * 1.3, facecolor=cols[3],
                           edgecolor="#1d3557"))
    ax.add_patch(Rectangle((4.6, 0.3), 0.9, 6 / 20 * 1.3, facecolor=cols[1],
                           edgecolor="#1d3557"))
    ax.add_patch(Rectangle((5.6, 0.3), 0.9, 7 / 20 * 1.3, facecolor=cols[4],
                           edgecolor="#1d3557"))
    ax.add_patch(Rectangle((6.6, 0.3), 0.9, 7 / 20 * 1.3, facecolor=cols[5],
                           edgecolor="#1d3557"))
    ax.text(1.95, -0.35, r"máquina 1: $6+7+7=20$", ha="center", fontsize=9)
    ax.text(6.05, -0.35, r"máquina 2: $6+7+7=20$", ha="center", fontsize=9)
    ax.text(6.9, 3.5, r"$m=2$, makespan $\leq 20$", fontsize=10, color="#1d3557")
    fig.tight_layout()
    fig.savefig(os.path.join(ruta, "ejercicio-07-makespan.png"), dpi=140)
    plt.close(fig)

    # FPTAS vs exacto en unario
    fig, ax = plt.subplots(figsize=(8.4, 4.4))
    n_obj = 10
    vmaxs = [10, 20, 40, 80, 160, 320]
    exacto = [n_obj * n_obj * vm for vm in vmaxs]
    fptas = [n_obj ** 3 / 0.5] * len(vmaxs)
    unario_I = [n_obj * vm for vm in vmaxs]
    ax.plot(vmaxs, unario_I, "o-", color="#2a9d8f", label=r"$|I|_{\mathrm{una}} \sim n v_{\max}$")
    ax.plot(vmaxs, exacto, "s-", color="#3d5a80", label=r"tabla exacta $O(n^2 v_{\max})$")
    ax.plot(vmaxs, fptas, "D--", color="#9b2226",
            label=r"FPTAS $O(n^3/\varepsilon)$, $\varepsilon=1/2$")
    ax.set_xlabel(r"$v_{\max}$")
    ax.set_ylabel("pasos (orden de magnitud)")
    ax.set_title("en unario la tabla exacta ya es polinomial; el FPTAS sobra para estar en P")
    ax.legend(frameon=False, fontsize=9)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(ruta, "ejercicio-07-fptas.png"), dpi=140)
    plt.close(fig)

    # TSP 1-2: el tamaño es el grafo
    fig, ax = plt.subplots(figsize=(7.6, 4.0))
    ax.set_xlim(-0.3, 3.3)
    ax.set_ylim(-0.4, 2.2)
    ax.axis("off")
    ax.set_title("TSP con distancias 1 y 2: unario no achica el grafo")
    pts = [(0.4, 1.4), (1.6, 1.7), (2.6, 1.1), (1.8, 0.2), (0.5, 0.35)]
    E = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (1, 3)]
    for i, j in itertools.combinations(range(5), 2):
        x = [pts[i][0], pts[j][0]]
        y = [pts[i][1], pts[j][1]]
        if (i, j) in E or (j, i) in E:
            ax.plot(x, y, color="#3d5a80", linewidth=2.4, zorder=2)
        else:
            ax.plot(x, y, color="#e07a5f", linewidth=1.2, linestyle="--", zorder=1)
    for i, (x, y) in enumerate(pts):
        ax.scatter([x], [y], s=420, c="#f8fafc", edgecolors="#1d3557",
                   linewidths=1.5, zorder=3)
        ax.text(x, y, str(i), ha="center", va="center", fontsize=11, zorder=4)
    ax.text(0.15, -0.15, r"sólido $d=1$; punteado $d=2$  (un palito o dos: el $n$ no cambia)",
            fontsize=9, color="#334155")
    fig.tight_layout()
    fig.savefig(os.path.join(ruta, "ejercicio-07-tsp.png"), dpi=140)
    plt.close(fig)

    print(f"figuras en {ruta}")


# ---------------------------------------------------------------------------
# Traza y pruebas
# ---------------------------------------------------------------------------

def traza():
    print("tamaños: n=8 números iguales a T=2^k")
    print(f"  {'k':>3} {'T':>6} {'bin':>6} {'una':>8} {'O(nT)':>8}")
    for k in range(6, 13):
        T = 2 ** k
        nums = [T] * 8
        print(f"  {k:3d} {T:6d} {tamano_binario(nums, bits_de(T)):6d} "
              f"{tamano_unario(nums, T):8d} {8 * T:8d}")

    print()
    print("suma / partición / mochila: la tabla decide")
    nums = [3, 5, 7, 9, 11]
    print(f"  {nums} T=16 → {suma_subconjuntos(nums, 16)}")
    print(f"  partición {nums} (suma {sum(nums)}) → {particion(nums)}")
    p, v, W = [2, 3, 4, 5], [3, 4, 5, 8], 9
    val, S = mochila_capacidad(p, v, W)
    print(f"  mochila p={p} v={v} W={W} → valor {val}, objetos {S}")

    print()
    phi, nvar = [[1, 2, -3], [-1, 2, 3]], 3
    filas, numeros, T, meta = a_suma(phi, nvar)
    print("3-SAT → suma, n=3 k=2")
    print(f"  T = {T}, dígitos de T = {len(str(T))}, unario de T = {T}")
    print(f"  suma de los números en unario = {sum(numeros) + T}")
    print(f"  ¿la tabla O(mT) cabe en poly(n+k)?  mT ~ {len(numeros) * T}")

    print()
    a, B = [6, 6, 7, 7, 7, 7], 20
    t, m, bound = makespan_desde_3particion(a, B)
    print(f"3-PARTICIÓN {a} B={B} → {tres_particion(a, B)}")
    print(f"  makespan: {m} máquinas, tareas {t}, ¿OPT ≤ {bound}? "
          f"OPT = {makespan_optimo(t, m)}")
    print(f"  |I| unario entrada {tamano_unario(a, B)}, "
          f"salida {tamano_unario(t, m + bound)}")

    print()
    print("TSP 1-2: C5 con las aristas del ciclo")
    opt = tsp_optimo_12(5, [(i, (i + 1) % 5) for i in range(5)])
    print(f"  OPT = {opt}  (ciclo de 1s: 5; sin ciclo hamiltoniano sería ≥ 6)")

    print()
    print("FPTAS vs exacto, n=6")
    rng = random.Random(7)
    p = [rng.randint(1, 12) for _ in range(6)]
    v = [rng.randint(5, 40) for _ in range(6)]
    W = sum(p) // 2
    exacto, _ = mochila_valores(p, v, W)
    aprox, _ = fptas_mochila(p, v, W, Fraction(1, 2))
    print(f"  OPT = {exacto}, FPTAS(1/2) = {aprox}, "
          f"cota (1-ε)OPT = {exacto / 2:.1f}")
    print(f"  |I| unario ~ {tamano_unario(p + v + [W])}, "
          f"tabla O(n sum v) = {6 * sum(v)}")


def probar():
    rng = random.Random(7)
    for _ in range(80):
        n = rng.randint(1, 8)
        nums = [rng.randint(1, 20) for _ in range(n)]
        T = rng.randint(0, sum(nums))
        bruta = any(
            sum(nums[i] for i in range(n) if mask >> i & 1) == T
            for mask in range(1 << n)
        )
        assert suma_subconjuntos(nums, T) is bruta
        assert particion(nums) is (
            sum(nums) % 2 == 0 and suma_subconjuntos(nums, sum(nums) // 2)
        )

    for _ in range(40):
        n = rng.randint(1, 7)
        p = [rng.randint(1, 12) for _ in range(n)]
        v = [rng.randint(1, 15) for _ in range(n)]
        W = rng.randint(1, sum(p))
        opt = fuerza_bruta_mochila(p, v, W)
        val_c, S_c = mochila_capacidad(p, v, W)
        val_v, S_v = mochila_valores(p, v, W)
        assert val_c == opt == val_v
        assert sum(p[i] for i in S_c) <= W and sum(v[i] for i in S_c) == opt
        assert sum(p[i] for i in S_v) <= W and sum(v[i] for i in S_v) == opt
        for eps in (Fraction(1, 2), Fraction(1, 4)):
            val, S = fptas_mochila(p, v, W, eps)
            assert sum(p[i] for i in S) <= W
            if opt:
                assert val >= (1 - eps) * opt - 1e-9

    phi, nvar = [[1, 2, -3], [-1, 2, 3]], 3
    filas, numeros, T, _meta = a_suma(phi, nvar)
    assert T == 11144
    assert tamano_unario(numeros, T) > 10 ** 4
    assert tamano_binario(numeros, bits_de(T)) < 200
    # las tres verdaderas + h1, h2
    elegidas = {"y1", "y2", "y3", "h1", "h2"}
    s = sum(a for (nm, _), a in zip(filas, numeros) if nm in elegidas)
    assert s == T
    assert suma_subconjuntos(numeros, T)

    a, B = [6, 6, 7, 7, 7, 7], 20
    assert tres_particion(a, B)
    t, m, bound = makespan_desde_3particion(a, B)
    assert makespan_optimo(t, m) == bound
    assert tamano_unario(t, m + bound) <= 2 * tamano_unario(a, B) + 10

    # C5: hay ciclo, OPT = 5
    assert tsp_optimo_12(5, [(i, (i + 1) % 5) for i in range(5)]) == 5
    # sin aristas: todo es 2, OPT = 10
    assert tsp_optimo_12(4, []) == 8

    # unario vs binario: T grande
    T = 2 ** 12
    assert tamano_unario([T], T) == 2 * T
    assert tamano_binario([T], bits_de(T)) == 2 * bits_de(T)
    assert tamano_unario([T], T) > 50 * tamano_binario([T], bits_de(T))

    print("tablas exactas; 3-SAT→suma T=11144; 3-PARTICIÓN→makespan 20; "
          "TSP C5 = 5; unario >> binario")


def parse_args(argv):
    p = argparse.ArgumentParser(description="ejercicio-07: números en unario")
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
