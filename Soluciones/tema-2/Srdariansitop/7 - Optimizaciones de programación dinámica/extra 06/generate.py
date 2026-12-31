"""Ejercicio 6 (tema 2, clase 7): cuántas celdas calcula Hirschberg.

- Si n es potencia de 2, a lo sumo (2n - 1) m <= 2nm celdas.
- Con n = 5 y n = 9, la entrada sin letras comunes obliga a G(n) m = 11m y 20m celdas.
- Con n = 3 y n = 7, G(n) = 2n, así que ninguna entrada pasa de 2nm.

Cuenta las celdas con el código de la §10 (`CELDAS`) y lo compara con G del Lema 4,
también recorriendo todas las entradas pequeñas sobre un alfabeto de dos letras.
"""
import builtins
import itertools
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

_SALIDA = []


def print(*a, **k):
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: verde = n donde G(n) <= 2n, rojo = n donde G(n) > 2n, azul = mitad de arriba,
# naranja = mitad de abajo, gris = línea 2nm.
VERDE, ROJO, AZUL, NARANJA, GRIS = "#2e9e5b", "#d64545", "#2f6fdd", "#e08a1e", "#7b8794"

# --- código del capítulo (§9, §10) ---------------------------------------------------
CELDAS = [0]


def fila_adelante(X, Y, i0, i1, j0, j1):
    prev = [0] * (j1 - j0 + 1)
    for i in range(i0, i1):
        cur = [0]
        for j in range(j0, j1):
            cur.append(prev[j - j0] + 1 if X[i] == Y[j] else max(prev[j - j0 + 1], cur[-1]))
        prev = cur
        CELDAS[0] += j1 - j0
    return prev


def fila_atras(X, Y, i0, i1, j0, j1):
    prev = [0] * (j1 - j0 + 1)
    for i in range(i1 - 1, i0 - 1, -1):
        cur = [0] * (j1 - j0 + 1)
        for j in range(j1 - 1, j0 - 1, -1):
            t = j - j0
            cur[t] = prev[t + 1] + 1 if X[i] == Y[j] else max(prev[t], cur[t + 1])
        prev = cur
        CELDAS[0] += j1 - j0
    return prev


def corte(X, Y, i0, i1, j0, j1):
    h = (i0 + i1) // 2
    Fh = fila_adelante(X, Y, i0, h, j0, j1)
    Bh = fila_atras(X, Y, h, i1, j0, j1)
    t = max(range(j1 - j0 + 1), key=lambda t: Fh[t] + Bh[t])
    return h, j0 + t, Fh, Bh


RECT = []        # rectángulos (i0, i1, j0, j1, profundidad) de cada llamada con corte


def hirschberg(X, Y, i0=0, i1=None, j0=0, j1=None, salida=None, prof=0):
    if i1 is None:
        i1, j1, salida = len(X), len(Y), []
    if i0 == i1 or j0 == j1:
        pass
    elif i1 - i0 == 1:
        CELDAS[0] += j1 - j0
        RECT.append((i0, i1, j0, j1, prof))
        if any(X[i0] == Y[j] for j in range(j0, j1)):
            salida.append(X[i0])
    else:
        RECT.append((i0, i1, j0, j1, prof))
        h, k = corte(X, Y, i0, i1, j0, j1)[:2]
        hirschberg(X, Y, i0, h, j0, k, salida, prof + 1)
        hirschberg(X, Y, h, i1, k, j1, salida, prof + 1)
    return "".join(salida)


def celdas(X, Y):
    CELDAS[0] = 0
    RECT.clear()
    hirschberg(X, Y)
    return CELDAS[0]


def G(n):
    return 1 if n == 1 else n + G((n + 1) // 2)


# --- figuras -------------------------------------------------------------------------
def fig1(N):
    ns = list(range(1, N + 1))
    fig, ax = plt.subplots(figsize=(9, 3.8))
    cols = [VERDE if G(n) <= 2 * n else ROJO for n in ns]
    ax.bar(ns, [G(n) - 2 * n for n in ns], color=cols)
    ax.axhline(0, color=GRIS, lw=1)
    iguales = [n for n in ns if G(n) == 2 * n]
    ax.plot(iguales, [0] * len(iguales), "o", color=VERDE, ms=6, label="G(n) = 2n")
    ax.legend(fontsize=8, loc="upper left")
    for n in (3, 5, 7, 9):
        ax.annotate(f"n={n}\nG={G(n)}", (n, G(n) - 2 * n), xytext=(0, 10 if G(n) > 2 * n else -28),
                    textcoords="offset points", ha="center", fontsize=7.5)
    ax.set_xlabel("n (letras de X)")
    ax.set_ylabel("G(n) − 2n")
    ax.set_xticks(ns)
    ax.tick_params(axis="x", labelsize=6.5)
    ax.set_title("Exceso del Lema 4 sobre 2n: verde si G(n) ≤ 2n (ninguna entrada pasa de 2nm), "
                 "rojo si no", fontsize=9.5)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_exceso_G.png"), dpi=130)
    plt.close(fig)


def fig2():
    """La recursión con n = 5 y n = 4 sin letras comunes, m = 6."""
    fig, axs = plt.subplots(1, 2, figsize=(10, 4.6))
    for ax, n in zip(axs, (4, 5)):
        m = 6
        total = celdas("A" * n, "B" * m)
        rects = list(RECT)
        ax.set_xlim(-.3, m + .3); ax.set_ylim(n + .3, -.6); ax.set_aspect("equal"); ax.axis("off")
        ax.add_patch(plt.Rectangle((0, 0), m, n, fc="#f4f5f7", ec="#999"))
        for (i0, i1, j0, j1, p) in rects:
            if i1 - i0 == 1:
                ax.add_patch(plt.Rectangle((j0, i0), j1 - j0, 1, fc=NARANJA, alpha=.35, ec=NARANJA))
                ax.text(m + .15, i0 + .5, f"{j1 - j0}", va="center", fontsize=8, color=NARANJA)
                continue
            h = (i0 + i1) // 2
            ax.add_patch(plt.Rectangle((j0, i0), j1 - j0, i1 - i0, fill=False, ec="#333", lw=1.6))
            ax.plot([j0, j1], [h, h], color="#333", lw=.8, ls=":")
            ax.text(j0 - .1, i0 + .3, f"{(i1 - i0) * (j1 - j0)}", ha="right", fontsize=8, color=AZUL)
        ax.set_title(f"n = {n}, m = {m}: {total} celdas = {total // m}·m  "
                     f"({'≤' if total <= 2 * n * m else '>'} 2nm = {2 * n * m})", fontsize=9.5)
    fig.suptitle("Sin letras comunes, k = 0 en cada nivel: la mitad de abajo (⌈n/2⌉ letras) "
                 "se queda con todo Y", fontsize=10)
    fig.tight_layout(rect=[0, 0, 1, .92])
    fig.savefig(os.path.join(OUT, "fig2_recursion_sin_comunes.png"), dpi=130)
    plt.close(fig)


def fig3(maximos):
    ns = [r[0] for r in maximos]
    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    ax.plot(ns, [r[1] for r in maximos], "o", color=AZUL, ms=8, label="máximo exhaustivo de celdas/m")
    ax.plot(ns, [G(n) for n in ns], "_", color=NARANJA, ms=22, mew=2.5, label="G(n) (Lema 4)")
    ax.plot(ns, [2 * n for n in ns], "--", color=GRIS, label="2n")
    for n, v in ((r[0], r[1]) for r in maximos):
        ax.annotate(f"{v:g}", (n, v), xytext=(8, -4), textcoords="offset points", fontsize=8)
    ax.set_xlabel("n"); ax.set_ylabel("celdas / m")
    ax.legend(fontsize=8)
    ax.set_title("Todas las entradas con alfabeto {A, B}: el máximo es G(n)·m", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_maximo_exhaustivo.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    print("G(n) para n = 1..16:", [G(n) for n in range(1, 17)])
    print("G(2^p) = 2^(p+1) - 1:", all(G(2 ** p) == 2 ** (p + 1) - 1 for p in range(0, 20)))
    print("n <= 64 con G(n) <= 2n:", [n for n in range(1, 65) if G(n) <= 2 * n])

    # Las entradas sin letras comunes alcanzan G(n) m.
    for n in (3, 4, 5, 7, 8, 9):
        res = [celdas("A" * n, "B" * m) for m in (1, 2, 5, 10)]
        print(f"n={n}: 'A'*n contra 'B'*m, m = 1, 2, 5, 10 -> celdas {res}   "
              f"G(n) m = {[G(n) * m for m in (1, 2, 5, 10)]}   2nm = {[2 * n * m for m in (1, 2, 5, 10)]}")
    print("n=5, X = PERRO, Y = GATO:", celdas("PERRO", "GATO"), " 2nm =", 2 * 5 * 4)
    print("n=9, X = MANZANITA, Y = BOLSO:", celdas("MANZANITA", "BOLSO"), " 2nm =", 2 * 9 * 5)

    # Exhaustivo: todas las cadenas sobre {A, B}.
    maximos = []
    for n in range(1, 10):
        mmax = {1: 8, 2: 8, 3: 7, 4: 6, 5: 6, 6: 5, 7: 5, 8: 4, 9: 4}[n]
        mejor_razon, peor = 0, None
        total = 0
        for m in range(1, mmax + 1):
            for X in itertools.product("AB", repeat=n):
                for Y in itertools.product("AB", repeat=m):
                    cnt = celdas(X, Y)
                    assert cnt <= G(n) * m
                    total += 1
                    if cnt / m > mejor_razon:
                        mejor_razon, peor = cnt / m, ("".join(X), "".join(Y), cnt)
        maximos.append((n, mejor_razon))
        print(f"n={n}: {total} pares (m <= {mmax}); máximo celdas/m = {mejor_razon:g} "
              f"(G = {G(n)}, 2n = {2 * n}) con X={peor[0]}, Y={peor[1]}")

    fig1(40); fig2(); fig3(maximos)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
