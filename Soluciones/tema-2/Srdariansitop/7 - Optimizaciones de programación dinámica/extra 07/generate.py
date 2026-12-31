"""Ejercicio 7 (tema 2, clase 7): partir un arreglo en t bloques contiguos minimizando la
suma de los cuadrados de las sumas de los bloques.

D_1(i) = P_i^2,  D_s(i) = min_{s-1 <= j < i} (D_{s-1}(j) + (P_i - P_j)^2)  para i >= s.

- DP cuadrática por capas, fuerza bruta (todas las particiones) y la optimización por
  divide y vencerás sobre el corte (§11).
- Comprueba la desigualdad del cuadrilátero de C(j, i) = (P_i - P_j)^2, la monotonía del
  corte óptimo y que con números negativos las dos pueden fallar.
- Cuenta las evaluaciones y las compara con la cota 2n(floor(log2 n) + 1) por capa.
"""
import builtins
import itertools
import math
import os
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

_SALIDA = []


def print(*a, **k):
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: rojo = cuadrática, azul = divide y vencerás, gris = cotas, verde = corte óptimo,
# naranja = rango de candidatos de una llamada.
ROJO, AZUL, GRIS, VERDE, NARANJA = "#d64545", "#2f6fdd", "#7b8794", "#2e9e5b", "#e08a1e"
INF = math.inf


def prefijos(a):
    p = [0]
    for x in a:
        p.append(p[-1] + x)
    return p


def costo(P, j, i):
    return (P[i] - P[j]) ** 2


def dp_cuadratica(a, t):
    """Devuelve D[s][i], opt[s][i] (el mayor corte óptimo) y las evaluaciones."""
    n, P = len(a), prefijos(a)
    D = [[INF] * (n + 1) for _ in range(t + 1)]
    opt = [[None] * (n + 1) for _ in range(t + 1)]
    evals = 0
    for i in range(1, n + 1):
        D[1][i], opt[1][i] = costo(P, 0, i), 0
    for s in range(2, t + 1):
        for i in range(s, n + 1):
            for j in range(s - 1, i):
                evals += 1
                v = D[s - 1][j] + costo(P, j, i)
                if v <= D[s][i]:
                    D[s][i], opt[s][i] = v, j
    return D, opt, evals


def dp_dyv(a, t, traza=None):
    """Divide y vencerás sobre el corte, capa por capa."""
    n, P = len(a), prefijos(a)
    D = [[INF] * (n + 1) for _ in range(t + 1)]
    opt = [[None] * (n + 1) for _ in range(t + 1)]
    evals = [0]
    for i in range(1, n + 1):
        D[1][i], opt[1][i] = costo(P, 0, i), 0

    def resolver(s, lo, hi, olo, ohi, prof):
        if lo > hi:
            return
        mid = (lo + hi) // 2
        mejor, arg = INF, None
        for j in range(olo, min(mid - 1, ohi) + 1):
            evals[0] += 1
            v = D[s - 1][j] + costo(P, j, mid)
            if v <= mejor:                      # <= se queda con el mayor corte
                mejor, arg = v, j
        D[s][mid], opt[s][mid] = mejor, arg
        if traza is not None:
            traza.append((s, prof, lo, hi, mid, olo, min(mid - 1, ohi), arg))
        resolver(s, lo, mid - 1, olo, arg, prof + 1)
        resolver(s, mid + 1, hi, arg, ohi, prof + 1)

    for s in range(2, t + 1):
        resolver(s, s, n, s - 1, n - 1, 0)
    return D, opt, evals[0]


def fuerza_bruta(a, t):
    n = len(a)
    mejor = INF
    for cortes in itertools.combinations(range(1, n), t - 1):
        bordes = (0,) + cortes + (n,)
        mejor = min(mejor, sum(sum(a[bordes[q]:bordes[q + 1]]) ** 2 for q in range(t)))
    return mejor


def cuadrilatero(P):
    n = len(P) - 1
    for A, B, C, Dd in itertools.combinations_with_replacement(range(n + 1), 4):
        if costo(P, A, C) + costo(P, B, Dd) > costo(P, A, Dd) + costo(P, B, C):
            return False
    return True


def corte_monotono(opt, t, n):
    return all(opt[s][i] <= opt[s][i + 1] for s in range(2, t + 1) for i in range(s, n))


def cota_capa(n):
    return 2 * n * (int(math.log2(n)) + 1)


# --- figuras -------------------------------------------------------------------------
def fig1(a, t):
    """El arreglo de ejemplo y su partición óptima en t bloques."""
    D, opt, _ = dp_cuadratica(a, t)
    n = len(a)
    bordes, i = [n], n
    for s in range(t, 1, -1):
        i = opt[s][i]
        bordes.append(i)
    bordes.append(0)
    bordes = bordes[::-1]
    fig, ax = plt.subplots(figsize=(9, 2.6))
    cols = [AZUL, NARANJA, VERDE, ROJO, GRIS]
    for q in range(t):
        x0, x1 = bordes[q], bordes[q + 1]
        ax.add_patch(plt.Rectangle((x0, 0), x1 - x0, 1, fc=cols[q % 5], alpha=.25, ec="#333", lw=1.5))
        sm = sum(a[x0:x1])
        ax.text((x0 + x1) / 2, 1.25, f"suma {sm} → {sm * sm}", ha="center", fontsize=9)
    for p, x in enumerate(a):
        ax.text(p + .5, .5, str(x), ha="center", va="center", fontsize=12)
    ax.set_xlim(-.2, n + .2); ax.set_ylim(-.2, 1.6); ax.axis("off")
    ax.set_title(f"a = {tuple(a)}, t = {t}: partición óptima de costo {D[t][n]} "
                 f"(fronteras {bordes})", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_particion_optima.png"), dpi=130)
    plt.close(fig)
    return bordes


def fig2(a, t):
    """La recursión de divide y vencerás en una capa: rango de i y rango de candidatos."""
    traza = []
    dp_dyv(a, t, traza)
    capa = [x for x in traza if x[0] == t]
    n = len(a)
    fig, ax = plt.subplots(figsize=(9, 4.8))
    prof_max = max(x[1] for x in capa)
    for (s, p, lo, hi, mid, olo, ohi, arg) in capa:
        y = p
        ax.plot([olo, ohi], [y + .12, y + .12], color=NARANJA, lw=5, alpha=.6, solid_capstyle="butt")
        ax.plot([lo, hi], [y - .12, y - .12], color=AZUL, lw=2)
        ax.plot(mid, y - .12, "o", color=AZUL, ms=5)
        ax.plot(arg, y + .12, "D", color=VERDE, ms=6)
    ax.plot([], [], color=AZUL, lw=2, label="rango de i de la llamada (punto: el i del medio)")
    ax.plot([], [], color=NARANJA, lw=5, alpha=.6, label="candidatos j recorridos")
    ax.plot([], [], "D", color=VERDE, label="corte óptimo del medio")
    ax.set_ylim(prof_max + .8, -.8)
    ax.set_yticks(range(prof_max + 1)); ax.set_yticklabels([f"nivel {p}" for p in range(prof_max + 1)])
    ax.set_xlabel("índice (fronteras 0..n)")
    ax.legend(fontsize=8, loc="upper center", bbox_to_anchor=(.5, -.18), ncol=3, frameon=False)
    tot = [sum(min(x[6], n) - x[5] + 1 for x in capa if x[1] == p and x[6] >= x[5]) for p in range(prof_max + 1)]
    ax.set_title(f"Divide y vencerás en la capa s = {t}, n = {n}: candidatos por nivel {tot}", fontsize=9.5)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_recursion_dyv.png"), dpi=130)
    plt.close(fig)
    return tot


def fig3(med):
    ns = [m[0] for m in med]
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2))
    ax = axs[0]
    ax.plot(ns, [m[1] for m in med], "o-", color=ROJO, label="cuadrática")
    ax.plot(ns, [m[2] for m in med], "o-", color=AZUL, label="divide y vencerás")
    ax.plot(ns, [m[3] for m in med], "--", color=GRIS, label="cota (t−1)·2n(⌊log₂n⌋+1)")
    ax.set_xscale("log", base=2); ax.set_yscale("log")
    ax.set_xlabel("n"); ax.set_ylabel("evaluaciones")
    ax.legend(fontsize=8)
    ax.set_title(f"Evaluaciones con t = {med[0][4]} bloques", fontsize=10)
    ax = axs[1]
    ax.plot(ns, [m[2] / ((m[4] - 1) * n * math.log2(n)) for m, n in zip(med, ns)], "o-", color=AZUL,
            label="dyv / ((t−1) n log₂ n)")
    ax.set_xscale("log", base=2); ax.set_ylim(0, 2.2)
    ax.axhline(2, color=GRIS, ls="--", lw=.8)
    ax.set_xlabel("n")
    ax.legend(fontsize=8)
    ax.set_title("La razón queda acotada: Θ(n log n) por capa", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_evaluaciones.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    # Ejemplo a mano.
    a = [2, 3, 1, 4, 2]
    n, P = len(a), prefijos(a)
    D, opt, _ = dp_cuadratica(a, 3)
    print("a =", a, " P =", P)
    for s in (1, 2, 3):
        print(f"  D_{s} =", [D[s][i] if D[s][i] < INF else "-" for i in range(n + 1)],
              "  opt =", [opt[s][i] for i in range(n + 1)])
    for s in (2, 3):
        for i in range(s, n + 1):
            cands = ", ".join(f"j={j}: {D[s - 1][j]}+{costo(P, j, i)}={D[s - 1][j] + costo(P, j, i)}"
                              for j in range(s - 1, i))
            print(f"  D_{s}({i}) = min[{cands}] = {D[s][i]}  opt {opt[s][i]}")
    print("  fuerza bruta t=3:", fuerza_bruta(a, 3), " t=2:", fuerza_bruta(a, 2))

    # Correctitud.
    random.seed(7)
    ok_b = ok_q = tot = 0
    for _ in range(600):
        m = random.randint(1, 10)
        t = random.randint(1, m)
        arr = [random.randint(0, 6) for _ in range(m)]
        Dq, oq, _ = dp_cuadratica(arr, t)
        Dd, od, _ = dp_dyv(arr, t)
        tot += 1
        ok_b += Dq[t][m] == fuerza_bruta(arr, t)
        ok_q += Dd[t][m] == Dq[t][m] and all(Dd[s][i] == Dq[s][i] for s in range(1, t + 1)
                                             for i in range(s, m + 1))
    print(f"cuadrática = fuerza bruta en {ok_b} de {tot};  dyv = cuadrática (todas las celdas) en {ok_q} de {tot}")

    random.seed(8)
    qi = mono = 0
    for _ in range(1000):
        m = random.randint(2, 12)
        arr = [random.randint(0, 5) for _ in range(m)]
        qi += cuadrilatero(prefijos(arr))
        t = random.randint(2, m)
        mono += corte_monotono(dp_cuadratica(arr, t)[1], t, m)
    print(f"no negativos: cuadrilátero en {qi} de 1000, corte monótono en {mono} de 1000")

    # Con negativos.
    random.seed(9)
    qi_neg = mono_neg = 0
    ejemplo = None
    for _ in range(1000):
        m = random.randint(3, 8)
        arr = [random.randint(-5, 5) for _ in range(m)]
        qi_neg += cuadrilatero(prefijos(arr))
        o = dp_cuadratica(arr, 2)[1]
        bien = corte_monotono(o, 2, m)
        mono_neg += bien
        if not bien and (ejemplo is None or len(arr) < len(ejemplo)):
            ejemplo = arr
    print(f"con negativos: cuadrilátero en {qi_neg} de 1000, corte monótono (t=2) en {mono_neg} de 1000")
    o = dp_cuadratica(ejemplo, 2)
    print("  ejemplo:", ejemplo, " opt_2 =", [o[1][2][i] for i in range(2, len(ejemplo) + 1)])
    Pn = prefijos(ejemplo)
    print("  P =", Pn, " C(1,3)+C(2,4) =", costo(Pn, 1, 3) + costo(Pn, 2, 4),
          " C(1,4)+C(2,3) =", costo(Pn, 1, 4) + costo(Pn, 2, 3))

    # Mediciones.
    random.seed(10)
    t = 8
    med = []
    for n in (64, 128, 256, 512, 1024, 2048, 4096):
        arr = [random.randint(0, 100) for _ in range(n)]
        Dd, _, ed = dp_dyv(arr, t)
        eq = sum((n - s + 1) * (n - s + 2) // 2 for s in range(2, t + 1))
        if n <= 256:
            Dq, _, eq2 = dp_cuadratica(arr, t)
            assert eq2 == eq and Dq[t][n] == Dd[t][n]
        cota = (t - 1) * cota_capa(n)
        med.append((n, eq, ed, cota, t))
        print(f"n={n:5d}  t={t}  cuadrática {eq:9d}  dyv {ed:7d}  cota {cota:7d}  "
              f"dyv/((t-1) n log2 n) {ed / ((t - 1) * n * math.log2(n)):.3f}")

    bordes = fig1([4, 1, 7, 2, 2, 8, 3, 1, 5, 6], 4)
    print("figura 1: fronteras", bordes)
    random.seed(11)
    tot_niv = fig2([random.randint(0, 9) for _ in range(32)], 3)
    print("figura 2: candidatos por nivel", tot_niv, " (cota por nivel n + llamadas)")
    fig3(med)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
