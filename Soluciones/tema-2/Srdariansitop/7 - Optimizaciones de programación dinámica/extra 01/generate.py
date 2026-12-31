"""Ejercicio 1 (tema 2, clase 7): tablas c(i, j) y K(i, j) del árbol binario de búsqueda
óptimo para f = (4, 2, 6, 3, 1), el árbol óptimo y las celdas donde Knuth prueba una
sola raíz.

Usa `abb_optimo` y `abb_knuth` del capítulo (§2 y §4) y confirma con la enumeración de
todos los árboles (`arboles`, `costo`).
"""
import builtins
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

_SALIDA = []


def print(*a, **k):                      # imprime y guarda en salida.txt
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: verde = Knuth prueba una sola raíz, naranja = franja con varias raíces,
# azul = celda que se está calculando, gris = celdas vacías / no usadas.
VERDE, NARANJA, AZUL, GRIS = "#2e9e5b", "#e08a1e", "#2f6fdd", "#d9dee4"

F = [4, 2, 6, 3, 1]


# --- código del capítulo -----------------------------------------------------------
def abb_optimo(f):
    """c[i][j]: costo mínimo con las claves i+1..j. K[i][j]: la mayor raíz óptima."""
    n = len(f)
    pre = [0]
    for x in f:
        pre.append(pre[-1] + x)
    c = [[0] * (n + 1) for _ in range(n + 1)]
    K = [[0] * (n + 1) for _ in range(n + 1)]
    evaluaciones = 0
    for d in range(1, n + 1):
        for i in range(n - d + 1):
            j = i + d
            mejor = None
            for k in range(i + 1, j + 1):
                evaluaciones += 1
                v = c[i][k - 1] + c[k][j]
                if mejor is None or v <= mejor:
                    mejor, K[i][j] = v, k
            c[i][j] = mejor + pre[j] - pre[i]
    return c, K, evaluaciones


def abb_knuth(f):
    n = len(f)
    pre = [0]
    for x in f:
        pre.append(pre[-1] + x)
    c = [[0] * (n + 1) for _ in range(n + 1)]
    K = [[0] * (n + 1) for _ in range(n + 1)]
    evaluaciones = 0
    for i in range(n):
        c[i][i + 1], K[i][i + 1] = f[i], i + 1
    for d in range(2, n + 1):
        for i in range(n - d + 1):
            j = i + d
            mejor = None
            for k in range(K[i][j - 1], K[i + 1][j] + 1):
                evaluaciones += 1
                v = c[i][k - 1] + c[k][j]
                if mejor is None or v <= mejor:
                    mejor, K[i][j] = v, k
            c[i][j] = mejor + pre[j] - pre[i]
    return c, K, evaluaciones


def arboles(i, j):
    if i == j:
        yield None
        return
    for k in range(i + 1, j + 1):
        for izq in arboles(i, k - 1):
            for der in arboles(k, j):
                yield (k, izq, der)


def costo(arbol, f, nivel=1):
    if arbol is None:
        return 0
    k, izq, der = arbol
    return f[k - 1] * nivel + costo(izq, f, nivel + 1) + costo(der, f, nivel + 1)


# --- traza a mano: todos los candidatos de cada celda ----------------------------------
def traza(f):
    n = len(f)
    pre = [0]
    for x in f:
        pre.append(pre[-1] + x)
    c = [[0] * (n + 1) for _ in range(n + 1)]
    K = [[0] * (n + 1) for _ in range(n + 1)]
    pasos = []
    for d in range(1, n + 1):
        for i in range(n - d + 1):
            j = i + d
            cands = [(k, c[i][k - 1] + c[k][j]) for k in range(i + 1, j + 1)]
            m = min(v for _, v in cands)
            K[i][j] = max(k for k, v in cands if v == m)
            c[i][j] = m + pre[j] - pre[i]
            franja = (K[i][j - 1], K[i + 1][j]) if d >= 2 else (i + 1, i + 1)
            pasos.append(dict(i=i, j=j, w=pre[j] - pre[i], cands=cands, c=c[i][j],
                              K=K[i][j], franja=franja))
    return c, K, pasos


def arbol_de(K, i, j):
    if i == j:
        return None
    k = K[i][j]
    return (k, arbol_de(K, i, k - 1), arbol_de(K, k, j))


# --- figuras -------------------------------------------------------------------------
def dibujar_tabla(ax, M, n, titulo, colores=None, texto_extra=None):
    ax.set_xlim(0.5, n + 0.5)
    ax.set_ylim(n - 0.5, -0.5)
    for i in range(n):
        for j in range(1, n + 1):
            if j <= i:
                continue
            col = (colores or {}).get((i, j), "white")
            ax.add_patch(plt.Rectangle((j - .5, i - .5), 1, 1, fc=col, ec="#555", lw=.8))
            if M is not None and M[i][j] is not None:
                ax.text(j, i, str(M[i][j]), ha="center", va="center", fontsize=11)
            if texto_extra and (i, j) in texto_extra:
                ax.text(j, i + .33, texto_extra[(i, j)], ha="center", va="center",
                        fontsize=6.5, color="#333")
    ax.set_xticks(range(1, n + 1))
    ax.set_xticklabels([f"j={j}" for j in range(1, n + 1)])
    ax.set_yticks(range(n))
    ax.set_yticklabels([f"i={i}" for i in range(n)])
    ax.xaxis.tick_top()
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_title(titulo, fontsize=10, pad=22)


def fig1(c, K, pasos):
    n = len(F)
    una = {(p["i"], p["j"]): VERDE for p in pasos
           if p["j"] - p["i"] >= 2 and p["franja"][0] == p["franja"][1]}
    varias = {(p["i"], p["j"]): NARANJA for p in pasos
              if p["j"] - p["i"] >= 2 and p["franja"][0] < p["franja"][1]}
    franjas = {(p["i"], p["j"]): f"[{p['franja'][0]}, {p['franja'][1]}]" for p in pasos
               if p["j"] - p["i"] >= 2}
    fig, axs = plt.subplots(1, 2, figsize=(10.5, 4.6))
    dibujar_tabla(axs[0], c, n, "c(i, j): costo mínimo con las claves i+1..j")
    dibujar_tabla(axs[1], K, n, "K(i, j): mayor raíz óptima (debajo, la franja de Knuth)",
                  colores={**una, **varias}, texto_extra=franjas)
    axs[1].add_patch(plt.Rectangle((0, 0), 0, 0, fc=VERDE, label="Knuth prueba 1 raíz"))
    axs[1].add_patch(plt.Rectangle((0, 0), 0, 0, fc=NARANJA, label="Knuth prueba 2 o más"))
    axs[1].legend(loc="lower left", fontsize=8, frameon=False, bbox_to_anchor=(0, -.08))
    fig.suptitle("f = (4, 2, 6, 3, 1)", fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_tablas_c_y_K.png"), dpi=130)
    plt.close(fig)


def posiciones(arbol, prof=0, pos=None):
    if pos is None:
        pos = {}
    if arbol is None:
        return pos
    k, izq, der = arbol
    pos[k] = (k, -prof)                    # x = clave (orden simétrico), y = -profundidad
    posiciones(izq, prof + 1, pos)
    posiciones(der, prof + 1, pos)
    return pos


def fig2(arbol, total):
    pos = posiciones(arbol)
    fig, ax = plt.subplots(figsize=(6, 3.6))

    def aristas(a):
        if a is None:
            return
        k, izq, der = a
        for h in (izq, der):
            if h is not None:
                ax.plot(*zip(pos[k], pos[h[0]]), color="#555", lw=1.5, zorder=1)
                aristas(h)
    aristas(arbol)
    for k, (x, y) in pos.items():
        ax.add_patch(plt.Circle((x, y), .28, color=AZUL, zorder=2))
        ax.text(x, y, str(k), color="white", ha="center", va="center", fontsize=12, zorder=3)
        ax.text(x, y - .45, f"f={F[k - 1]}·{1 - y}", ha="center", fontsize=8, color="#333")
    ax.set_xlim(.3, len(F) + .7)
    ax.set_ylim(min(y for _, y in pos.values()) - .8, .5)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(f"Árbol óptimo: costo {total} (f·(profundidad+1) en cada clave)", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_arbol_optimo.png"), dpi=130)
    plt.close(fig)


def fig3(pasos):
    """GIF: una celda por fotograma, con sus candidatos y la franja de Knuth."""
    n = len(F)
    fig, (ax, axt) = plt.subplots(1, 2, figsize=(10, 4.4),
                                  gridspec_kw=dict(width_ratios=[1.1, 1]))

    def cuadro(t):
        ax.clear(); axt.clear(); axt.axis("off")
        Kparc = [[None] * (n + 1) for _ in range(n)]
        for p in pasos[:t + 1]:
            Kparc[p["i"]][p["j"]] = p["K"]
        p = pasos[t]
        cols = {(p["i"], p["j"]): AZUL}
        if p["j"] - p["i"] >= 2:
            cols[(p["i"], p["j"] - 1)] = GRIS
            cols[(p["i"] + 1, p["j"])] = GRIS
        dibujar_tabla(ax, Kparc, n, "K(i, j) hasta ahora", colores=cols)
        lineas = [f"celda [{p['i']}, {p['j']}]   w = {p['w']}"]
        a, b = p["franja"]
        for k, v in p["cands"]:
            marca = "  ← franja" if a <= k <= b and p["j"] - p["i"] >= 2 else ""
            lineas.append(f"  k={k}: c({p['i']},{k - 1}) + c({k},{p['j']}) = {v}{marca}")
        lineas.append(f"c = {min(v for _, v in p['cands'])} + {p['w']} = {p['c']},  K = {p['K']}")
        if p["j"] - p["i"] >= 2:
            lineas.append(f"Knuth prueba k ∈ [{a}, {b}]: {b - a + 1} raíz(ces)")
        axt.text(0, .95, "\n".join(lineas), va="top", family="monospace", fontsize=9.5)
        return []

    anim = FuncAnimation(fig, cuadro, frames=len(pasos), interval=1100)
    anim.save(os.path.join(OUT, "fig3_traza_tabla.gif"), writer=PillowWriter(fps=1))
    plt.close(fig)


if __name__ == "__main__":
    n = len(F)
    c, K, pasos = traza(F)
    for p in pasos:
        cands = ", ".join(f"k={k}:{v}" for k, v in p["cands"])
        extra = f"  franja Knuth {list(p['franja'])}" if p["j"] - p["i"] >= 2 else ""
        print(f"[{p['i']},{p['j']}] w={p['w']:2d}  {cands}  ->  c={p['c']}  K={p['K']}{extra}")
    print("tabla c:")
    for i in range(n):
        print(f"  i={i}:", " ".join(f"{c[i][j]:3d}" if j > i else "  ." for j in range(1, n + 1)))
    print("tabla K:")
    for i in range(n):
        print(f"  i={i}:", " ".join(f"{K[i][j]:3d}" if j > i else "  ." for j in range(1, n + 1)))
    una = [(p["i"], p["j"]) for p in pasos if p["j"] - p["i"] >= 2 and p["franja"][0] == p["franja"][1]]
    print("celdas con d>=2 donde Knuth prueba una sola raíz:", una)
    c3, K3, e3 = abb_optimo(F)
    c2, K2, e2 = abb_knuth(F)
    assert c3 == c and K3 == K and c2[0][n] == c[0][n] and K2 == K
    total_enum = min(costo(a, F) for a in arboles(0, n))
    print("costo óptimo:", c[0][n], " enumeración de", sum(1 for _ in arboles(0, n)),
          "árboles:", total_enum)
    arbol = arbol_de(K, 0, n)
    print("árbol óptimo (raíz, izq, der):", arbol, " costo por definición:", costo(arbol, F))
    optimos = [a for a in arboles(0, n) if costo(a, F) == total_enum]
    print("árboles óptimos:", len(optimos), optimos)
    print("evaluaciones: cúbica", e3, " Knuth", e2)
    fig1(c, K, pasos); fig2(arbol, c[0][n]); fig3(pasos)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
