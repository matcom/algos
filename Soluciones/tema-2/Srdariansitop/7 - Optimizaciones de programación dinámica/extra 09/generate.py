"""Ejercicio 9 (tema 2, clase 7): una w que cumple la desigualdad del cuadrilátero (también
con b = c) pero no es monótona por inclusión, y para la que la mayor raíz óptima no es
monótona.

- Verifica la w elegida: cuadrilátero, no monotonía, tablas c y K, violación de la
  desigualdad de Knuth, y que el algoritmo de la §4 da un costo equivocado.
- Lista las cuaternas donde c deja de cumplir el cuadrilátero y reproduce el paso del
  Lema 1 que falla.
- Experimento: w al azar con el cuadrilátero, separadas por si son monótonas o no.
"""
import builtins
import itertools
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

# Paleta: rojo = violación, verde = celda/condición que se cumple, azul = raíz, gris = neutro.
ROJO, VERDE, AZUL, GRIS = "#d64545", "#2e9e5b", "#2f6fdd", "#9aa5b1"

N = 3
PARES = [(i, j) for i in range(N + 1) for j in range(i + 1, N + 1)]
W_EJ = {(0, 1): -1, (0, 2): 0, (0, 3): 0, (1, 2): 0, (1, 3): -2, (2, 3): -2}


def matriz(wd, n):
    w = [[0] * (n + 1) for _ in range(n + 1)]
    for (i, j), v in wd.items():
        w[i][j] = v
    return w


def cuadrilatero(g, n):
    """Lista de cuaternas a <= b <= c <= d que violan g(a,c)+g(b,d) <= g(a,d)+g(b,c)."""
    return [(a, b, c, d) for a, b, c, d in itertools.combinations_with_replacement(range(n + 1), 4)
            if g[a][c] + g[b][d] > g[a][d] + g[b][c]]


def monotona_inclusion(w, n):
    return [(a, b, c, d) for a, b, c, d in itertools.combinations_with_replacement(range(n + 1), 4)
            if b < c and (a, d) != (b, c) and w[b][c] > w[a][d]]


def dp(w, n):
    """La DP del capítulo con w general: c, la mayor raíz K y las raíces óptimas O."""
    c = [[0] * (n + 1) for _ in range(n + 1)]
    K = [[0] * (n + 1) for _ in range(n + 1)]
    O = {}
    for d in range(1, n + 1):
        for i in range(n - d + 1):
            j = i + d
            vals = {k: c[i][k - 1] + c[k][j] for k in range(i + 1, j + 1)}
            m = min(vals.values())
            O[(i, j)] = [k for k in sorted(vals) if vals[k] == m]
            K[i][j] = O[(i, j)][-1]
            c[i][j] = m + w[i][j]
    return c, K, O


def knuth(w, n):
    c = [[0] * (n + 1) for _ in range(n + 1)]
    K = [[0] * (n + 1) for _ in range(n + 1)]
    for i in range(n):
        c[i][i + 1], K[i][i + 1] = w[i][i + 1], i + 1
    for d in range(2, n + 1):
        for i in range(n - d + 1):
            j = i + d
            mejor = None
            for k in range(K[i][j - 1], K[i + 1][j] + 1):
                v = c[i][k - 1] + c[k][j]
                if mejor is None or v <= mejor:
                    mejor, K[i][j] = v, k
            c[i][j] = mejor + w[i][j]
    return c, K


def violaciones_K(K, n):
    return [(i, j) for i in range(n) for j in range(i + 2, n + 1)
            if not (K[i][j - 1] <= K[i][j] <= K[i + 1][j])]


# --- figuras -------------------------------------------------------------------------
def tabla(ax, M, n, titulo, rojas=(), verdes=(), diag=True):
    ax.set_xlim(-.5 if diag else .5, n + .5); ax.set_ylim(n - .5 + (1 if diag else 0), -.5)
    for i in range(n + (1 if diag else 0)):
        for j in range(n + 1):
            if j < i or (not diag and j == i):
                continue
            col = ROJO if (i, j) in rojas else VERDE if (i, j) in verdes else "white"
            ax.add_patch(plt.Rectangle((j - .5, i - .5), 1, 1, fc=col, alpha=.3 if col != "white" else 1,
                                       ec="#555", lw=.8))
            ax.text(j, i, str(M[i][j]), ha="center", va="center", fontsize=12)
    lo = 0 if diag else 1
    ax.set_xticks(range(lo, n + 1)); ax.set_xticklabels([f"j={j}" for j in range(lo, n + 1)], fontsize=8)
    filas = n + 1 if diag else n
    ax.set_yticks(range(filas)); ax.set_yticklabels([f"i={i}" for i in range(filas)], fontsize=8)
    ax.xaxis.tick_top(); ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_title(titulo, fontsize=9.5, pad=18)


def fig1(w, c, K):
    fig, axs = plt.subplots(1, 3, figsize=(12, 4))
    tabla(axs[0], w, N, "w(i, j)  (no monótona: w(1,2) = 0 > w(1,3) = −2)",
          rojas={(1, 2), (1, 3)})
    tabla(axs[1], c, N, "c(i, j)  (falla c(1,2) + c(2,3) ≤ c(1,3))", rojas={(1, 2), (2, 3), (1, 3)})
    tabla(axs[2], K, N, "K(i, j)  (K(0,2) = 2 > K(0,3) = 1)", rojas={(0, 2), (0, 3)}, diag=False)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_tablas.png"), dpi=130)
    plt.close(fig)


def dibujar_arbol(ax, arbol, titulo, costo_txt):
    pos = {}

    def p(a, prof):
        if a is None:
            return
        k, iz, de = a
        pos[k] = (k, -prof)
        p(iz, prof + 1); p(de, prof + 1)
    p(arbol, 0)

    def ar(a):
        if a is None:
            return
        k, iz, de = a
        for h in (iz, de):
            if h is not None:
                ax.plot(*zip(pos[k], pos[h[0]]), color="#555", lw=1.5)
                ar(h)
    ar(arbol)
    for k, (x, y) in pos.items():
        ax.add_patch(plt.Circle((x, y), .25, color=AZUL, zorder=3))
        ax.text(x, y, str(k), color="white", ha="center", va="center", zorder=4, fontsize=12)
    ax.set_xlim(.3, 3.7); ax.set_ylim(-2.6, .6); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(titulo + "\n" + costo_txt, fontsize=9)


def arbol_de(K, i, j):
    if i == j:
        return None
    k = K[i][j]
    return (k, arbol_de(K, i, k - 1), arbol_de(K, k, j))


def fig2(K, c):
    fig, axs = plt.subplots(1, 2, figsize=(8, 3.6))
    dibujar_arbol(axs[0], arbol_de(K, 0, 2), "claves 1, 2: raíz K(0,2) = 2", f"c(0,2) = {c[0][2]}")
    dibujar_arbol(axs[1], arbol_de(K, 0, 3), "claves 1, 2, 3: raíz K(0,3) = 1", f"c(0,3) = {c[0][3]}")
    fig.suptitle("Al agregar la clave 3 por la derecha, la raíz óptima se mueve a la izquierda", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_arboles.png"), dpi=130)
    plt.close(fig)


def fig3():
    """La cadena del Lema 1, caso b = c, con (a, b, d) = (1, 2, 3)."""
    fig, ax = plt.subplots(figsize=(10, 4.2))
    ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, 4.2)
    pasos = [
        ("Caso b = c, (a, b, d) = (1, 2, 3): hay que ver c(1,2) + c(2,3) ≤ c(1,3)", "#333"),
        ("z = K(1,3) = 2 ≤ b = 2: se propone z como raíz de [1, 2]", "#333"),
        ("c(1,2) + c(2,3) ≤ w(1,2) + c(1,1) + c(2,2) + c(2,3) = 0 + 0 + 0 + (−2) = −2     ✓", VERDE),
        ("inducción sobre (z, b, b, d) = (2, 2, 2, 3): c(2,2) + c(2,3) ≤ c(2,3)     ✓ (trivial)", VERDE),
        ("monotonía: w(a,b) ≤ w(a,d), es decir, w(1,2) = 0 ≤ w(1,3) = −2     ✗  ← se rompe aquí", ROJO),
        ("sin ella no se llega a c_z(1,3) = w(1,3) + c(1,1) + c(2,3) = −4 = c(1,3); de hecho −2 > −4", ROJO),
    ]
    for t, (txt, col) in enumerate(pasos):
        ax.text(.2, 3.9 - .65 * t, txt, fontsize=10, color=col, va="top")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_paso_que_falla.png"), dpi=130)
    plt.close(fig)


def fig4(res):
    etiquetas = ["w monótona\npor inclusión", "w no monótona"]
    tot = [res["mono_tot"], res["nomono_tot"]]
    malas = [res["mono_malas"], res["nomono_malas"]]
    fig, ax = plt.subplots(figsize=(6.5, 3.8))
    ax.bar([0, 1], [m / t for m, t in zip(malas, tot)], color=[VERDE, ROJO])
    for x, m, t in zip([0, 1], malas, tot):
        ax.text(x, m / t + .01, f"{m} de {t}", ha="center", fontsize=9)
    ax.set_xticks([0, 1]); ax.set_xticklabels(etiquetas)
    ax.set_ylabel("fracción con K no monótona")
    ax.set_ylim(0, max(.05, max(m / t for m, t in zip(malas, tot)) * 1.3))
    ax.set_title("w al azar que cumplen el cuadrilátero (también con b = c), 3 a 5 claves", fontsize=9.5)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig4_experimento.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    w = matriz(W_EJ, N)
    print("w:", {p: w[p[0]][p[1]] for p in PARES}, " w(i,i) = 0")
    print("violaciones del cuadrilátero de w (todas las a<=b<=c<=d, también b = c):", cuadrilatero(w, N))
    print("violaciones de la monotonía por inclusión w(b,c) <= w(a,d):", monotona_inclusion(w, N))
    c, K, O = dp(w, N)
    for (i, j) in PARES:
        cands = {k: c[i][k - 1] + c[k][j] for k in range(i + 1, j + 1)}
        print(f"  c({i},{j}) = w {w[i][j]} + min {cands} = {c[i][j]}   raíces óptimas {O[(i, j)]}  K = {K[i][j]}")
    print("celdas donde falla K(i,j-1) <= K(i,j) <= K(i+1,j):", violaciones_K(K, N))
    print("todas las celdas con mínimo único:", all(len(O[p]) == 1 for p in PARES))
    print("cuaternas donde c viola el cuadrilátero:", cuadrilatero(c, N))
    ck, Kk = knuth(w, N)
    print("algoritmo de Knuth: c(0,3) =", ck[0][3], " (verdadero:", c[0][3], "); franja de [0,3] =",
          [Kk[0][2], Kk[1][3]])

    # Experimento.
    rng = random.Random(9)
    res = dict(mono_tot=0, mono_malas=0, nomono_tot=0, nomono_malas=0)
    intentos = 0
    while res["mono_tot"] + res["nomono_tot"] < 4000:
        intentos += 1
        n = rng.randint(3, 5)
        wd = {(i, j): rng.randint(-4, 4) for i in range(n + 1) for j in range(i + 1, n + 1)}
        ww = matriz(wd, n)
        if cuadrilatero(ww, n):
            continue
        Kx = dp(ww, n)[1]
        mala = bool(violaciones_K(Kx, n))
        if monotona_inclusion(ww, n):
            res["nomono_tot"] += 1; res["nomono_malas"] += mala
        else:
            res["mono_tot"] += 1; res["mono_malas"] += mala
    print(f"experimento ({intentos} w al azar, 4000 cumplen el cuadrilátero): "
          f"monótonas {res['mono_tot']} con K no monótona en {res['mono_malas']}; "
          f"no monótonas {res['nomono_tot']} con K no monótona en {res['nomono_malas']}")

    fig1(w, c, K); fig2(K, c); fig3(); fig4(res)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
