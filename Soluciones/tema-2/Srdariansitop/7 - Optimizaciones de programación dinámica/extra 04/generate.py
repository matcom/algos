"""Ejercicio 4 (tema 2, clase 7): mezclar montones de piedras con la DP sobre intervalos.

c(i, j) = costo mínimo de mezclar en uno los montones i+1..j (fronteras 0..n),
c(i, i+1) = 0,  c(i, j) = w(i, j) + min_{i<k<j} (c(i, k) + c(k, j)).

- Implementa la DP cúbica y la de Knuth, y las compara con la fuerza bruta (todos los
  órdenes de mezcla) y entre sí.
- Mide las evaluaciones para n = 10..160.
- Comprueba lo que cambia en los Lemas 1 y 2: la desigualdad del cuadrilátero para
  a <= b < c <= d (y, con c(b, b) = 0, también con b = c, que es la superaditividad), y la
  monotonía del corte para j - i >= 3.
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

# Paleta: rojo = DP cúbica, azul = Knuth, gris = cotas, verde = desigualdad que vale,
# naranja = montones / desigualdad que falla.
ROJO, AZUL, GRIS, VERDE, NARANJA = "#d64545", "#2f6fdd", "#7b8794", "#2e9e5b", "#e08a1e"


def prefijos(a):
    p = [0]
    for x in a:
        p.append(p[-1] + x)
    return p


def piedras_cubica(a):
    """c[i][j]: costo mínimo de mezclar los montones i+1..j. K[i][j]: el mayor corte óptimo."""
    n, pre = len(a), prefijos(a)
    c = [[0] * (n + 1) for _ in range(n + 1)]
    K = [[0] * (n + 1) for _ in range(n + 1)]
    evaluaciones = 0
    for d in range(2, n + 1):
        for i in range(n - d + 1):
            j = i + d
            mejor = None
            for k in range(i + 1, j):                  # el corte k es compartido
                evaluaciones += 1
                v = c[i][k] + c[k][j]
                if mejor is None or v <= mejor:
                    mejor, K[i][j] = v, k
            c[i][j] = mejor + pre[j] - pre[i]
    return c, K, evaluaciones


def piedras_knuth(a):
    n, pre = len(a), prefijos(a)
    c = [[0] * (n + 1) for _ in range(n + 1)]
    K = [[0] * (n + 1) for _ in range(n + 1)]
    evaluaciones = 0
    for i in range(n - 1):                             # largo 2: un solo corte, aparte
        c[i][i + 2], K[i][i + 2] = a[i] + a[i + 1], i + 1
    for d in range(3, n + 1):
        for i in range(n - d + 1):
            j = i + d
            mejor = None
            for k in range(K[i][j - 1], K[i + 1][j] + 1):      # la franja
                evaluaciones += 1
                v = c[i][k] + c[k][j]
                if mejor is None or v <= mejor:
                    mejor, K[i][j] = v, k
            c[i][j] = mejor + pre[j] - pre[i]
    return c, K, evaluaciones


def fuerza_bruta(a):
    """Prueba todos los órdenes: en cada paso mezcla dos montones vecinos cualesquiera."""
    def rec(montones):
        if len(montones) == 1:
            return 0
        return min(montones[t] + montones[t + 1]
                   + rec(montones[:t] + [montones[t] + montones[t + 1]] + montones[t + 2:])
                   for t in range(len(montones) - 1))
    return rec(list(a))


def monotona(K, n):
    return all(K[i][j - 1] <= K[i][j] <= K[i + 1][j]
               for i in range(n) for j in range(i + 3, n + 1))


def cuadrilatero(c, n, estricta):
    """estricta=True: a <= b < cc <= d. False: solo b = cc (con c(b, b) = 0)."""
    for a, b, cc, d in itertools.combinations_with_replacement(range(n + 1), 4):
        if a == b or cc == d:
            continue
        if (b < cc) != estricta:
            continue
        izq = (c[a][cc] if a < cc else 0) + (c[b][d] if b < d else 0)
        der = c[a][d] + (c[b][cc] if b < cc else 0)
        if izq > der:
            return False, (a, b, cc, d, izq, der)
    return True, None


cubica_formula = lambda n: (n - 1) * n * (n + 1) // 6
cota_knuth = lambda n: (n - 2) * (3 * n - 5) // 2 if n >= 2 else 0


# --- figuras -------------------------------------------------------------------------
def arbol_mezcla(K, i, j):
    if j - i == 1:
        return (i, j)
    k = K[i][j]
    return (i, j, arbol_mezcla(K, i, k), arbol_mezcla(K, k, j))


def fig1(a, c, K):
    n, pre = len(a), prefijos(a)
    fig, ax = plt.subplots(figsize=(8, 4.2))
    niveles = {}

    def prof(t, p=0):
        niveles[(t[0], t[1])] = p
        if len(t) == 4:
            prof(t[2], p + 1); prof(t[3], p + 1)
    arbol = arbol_mezcla(K, 0, n)
    prof(arbol)
    hmax = max(niveles.values())

    def dib(t):
        i, j = t[0], t[1]
        y = hmax - niveles[(i, j)]
        ax.add_patch(plt.Rectangle((i + .05, y - .3), j - i - .1, .6,
                                   fc=NARANJA if j - i == 1 else AZUL, alpha=.85 if j - i == 1 else .25,
                                   ec="#333"))
        etiqueta = str(pre[j] - pre[i])
        ax.text((i + j) / 2, y, etiqueta, ha="center", va="center", fontsize=10)
        if len(t) == 4:
            for h in (t[2], t[3]):
                yh = hmax - niveles[(h[0], h[1])]
                ax.plot([(i + j) / 2, (h[0] + h[1]) / 2], [y - .3, yh + .3], color="#555", lw=1)
                dib(h)
    dib(arbol)
    ax.set_xlim(-.2, n + .2); ax.set_ylim(-.6, hmax + .6)
    ax.set_yticks([]); ax.set_xticks(range(n + 1))
    ax.set_xlabel("fronteras 0..n (el montón t ocupa [t−1, t])")
    ax.set_title(f"montones {tuple(a)}: mezcla óptima de costo {c[0][n]} "
                 "(cada caja azul es una mezcla y cuesta su suma)", fontsize=9.5)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_ejemplo_mezcla.png"), dpi=130)
    plt.close(fig)


def fig2(med):
    ns = [m[0] for m in med]
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.2))
    ax = axs[0]
    ax.plot(ns, [m[1] for m in med], "o-", color=ROJO, label="cúbica")
    ax.plot(ns, [m[2] for m in med], "o-", color=AZUL, label="Knuth")
    ax.plot(ns, [cota_knuth(n) for n in ns], "--", color=GRIS, label="cota (n−2)(3n−5)/2")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel("número de montones n"); ax.set_ylabel("evaluaciones")
    ax.legend(fontsize=8)
    ax.set_title("Evaluaciones contadas (escala logarítmica)", fontsize=10)
    ax = axs[1]
    ax.plot(ns, [m[2] / n ** 2 for m, n in zip(med, ns)], "o-", color=AZUL, label="Knuth / n²")
    ax.plot(ns, [m[2] / cota_knuth(n) for m, n in zip(med, ns)], "s-", color=GRIS,
            label="Knuth / cota")
    ax.set_xscale("log"); ax.set_ylim(0, 1.6)
    ax.set_xlabel("número de montones n")
    ax.legend(fontsize=8)
    ax.set_title("Knuth es Θ(n²) y queda bajo la cota", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_evaluaciones.png"), dpi=130)
    plt.close(fig)


def fig3(a, K):
    n = len(a)
    fig, ax = plt.subplots(figsize=(6.4, 5))
    ax.set_xlim(1.5, n + .5); ax.set_ylim(n - 1.5, -.5)
    for i in range(n - 1):
        for j in range(i + 2, n + 1):
            d = j - i
            col = "#f1f3f5" if d == 2 else plt.cm.Blues(.15 + .6 * (K[i][j] - 1) / max(1, n - 2))
            ax.add_patch(plt.Rectangle((j - .5, i - .5), 1, 1, fc=col, ec="#555", lw=.8))
            ax.text(j, i - .05, str(K[i][j]), ha="center", va="center", fontsize=10)
            if d >= 3:
                ax.text(j, i + .3, f"[{K[i][j - 1]},{K[i + 1][j]}]", ha="center",
                        va="center", fontsize=6, color="#333")
    ax.set_xticks(range(2, n + 1)); ax.set_xticklabels([f"j={j}" for j in range(2, n + 1)], fontsize=7)
    ax.set_yticks(range(n - 1)); ax.set_yticklabels([f"i={i}" for i in range(n - 1)], fontsize=7)
    ax.xaxis.tick_top(); ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_title("Mayor corte óptimo K(i, j) y la franja de Knuth (largo ≥ 3).\n"
                 "Las celdas grises (largo 2) tienen un solo corte, i+1", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_tabla_cortes.png"), dpi=130)
    plt.close(fig)


def fig4(conteos):
    etiquetas = ["cuadrilátero\na ≤ b < c ≤ d", "cuadrilátero\ncon b = c", "K monótona\n(j − i ≥ 3)",
                 "Knuth = cúbica", "cúbica =\nfuerza bruta"]
    vals = [conteos["estricta"], conteos["b=c"], conteos["mono"], conteos["knuth"], conteos["bruta"]]
    totales = [conteos["tot"], conteos["tot"], conteos["tot"], conteos["tot"], conteos["tot_bruta"]]
    fig, ax = plt.subplots(figsize=(8.5, 3.8))
    x = range(len(etiquetas))
    cols = [VERDE if v == t else NARANJA for v, t in zip(vals, totales)]
    ax.bar(x, [v / t for v, t in zip(vals, totales)], color=cols)
    for xx, v, t in zip(x, vals, totales):
        ax.text(xx, v / t + .02, f"{v} de {t}", ha="center", fontsize=9)
    ax.set_xticks(list(x)); ax.set_xticklabels(etiquetas, fontsize=8.5)
    ax.set_ylim(0, 1.15); ax.set_ylabel("fracción de instancias en que vale")
    ax.set_title("Comprobaciones en instancias al azar", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig4_comprobaciones.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    # Ejemplo pequeño hecho a mano.
    ej = [3, 1, 4, 2]
    c, K, e3 = piedras_cubica(ej)
    n = len(ej)
    print("ejemplo", ej)
    for d in range(2, n + 1):
        for i in range(n - d + 1):
            j = i + d
            cands = ", ".join(f"k={k}: {c[i][k]}+{c[k][j]}={c[i][k] + c[k][j]}" for k in range(i + 1, j))
            print(f"  c({i},{j}) = w {prefijos(ej)[j] - prefijos(ej)[i]} + min[{cands}] = {c[i][j]}   K = {K[i][j]}")
    print("  costo", c[0][n], " fuerza bruta", fuerza_bruta(ej), " Knuth", piedras_knuth(ej)[0][0][n])

    # Comparación con la fuerza bruta y entre las dos DP.
    random.seed(5)
    tot_bruta = ok_bruta = 0
    for m in range(1, 9):
        for _ in range(40):
            a = [random.randint(1, 9) for _ in range(m)]
            tot_bruta += 1
            ok_bruta += piedras_cubica(a)[0][0][m] == fuerza_bruta(a)
    print(f"cúbica = fuerza bruta en {ok_bruta} de {tot_bruta} instancias (n = 1..8)")

    random.seed(6)
    casos = [[random.randint(0, 4) for _ in range(random.randint(3, 12))] for _ in range(3000)]
    cont = dict(tot=len(casos), tot_bruta=tot_bruta, bruta=ok_bruta,
                knuth=0, mono=0, estricta=0)
    cont["b=c"] = 0
    ejemplo_falla = None
    for a in casos:
        m = len(a)
        c3, K3, _ = piedras_cubica(a)
        c2, K2, _ = piedras_knuth(a)
        cont["knuth"] += c2[0][m] == c3[0][m]
        cont["mono"] += monotona(K3, m)
        cont["estricta"] += cuadrilatero(c3, m, True)[0]
        ok, cual = cuadrilatero(c3, m, False)
        cont["b=c"] += ok
        if not ok and ejemplo_falla is None:
            ejemplo_falla = (a, cual)
    print(f"3000 instancias al azar (montones 0..4, n = 3..12): Knuth = cúbica en {cont['knuth']}, "
          f"K monótona en {cont['mono']}, cuadrilátero con b < c en {cont['estricta']}, "
          f"cuadrilátero con b = c en {cont['b=c']}")

    # Mediciones.
    random.seed(4)
    med = []
    for n in (10, 14, 20, 28, 40, 56, 80, 113, 160):
        a = [random.randint(1, 100) for _ in range(n)]
        c3, _, e3 = piedras_cubica(a)
        c2, _, e2 = piedras_knuth(a)
        assert c3[0][n] == c2[0][n] and e3 == cubica_formula(n)
        med.append((n, e3, e2))
        print(f"n={n:3d}  cúbica {e3:6d}  Knuth {e2:5d}  cota {cota_knuth(n):5d}  "
              f"Knuth/n² {e2 / n ** 2:.2f}")
    pend3 = math.log(med[-1][1] / med[0][1]) / math.log(med[-1][0] / med[0][0])
    pend2 = math.log(med[-1][2] / med[0][2]) / math.log(med[-1][0] / med[0][0])
    print(f"pendientes entre n=10 y n=160: cúbica {pend3:.2f}, Knuth {pend2:.2f}")

    fig1([3, 1, 4, 1, 5, 9, 2, 6], *piedras_cubica([3, 1, 4, 1, 5, 9, 2, 6])[:2])
    print("figura 1: montones (3,1,4,1,5,9,2,6), costo", piedras_cubica([3, 1, 4, 1, 5, 9, 2, 6])[0][0][8])
    fig2(med)
    random.seed(8)
    a10 = [random.randint(1, 20) for _ in range(10)]
    print("figura 3: montones", a10)
    fig3(a10, piedras_cubica(a10)[1])
    fig4(cont)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
