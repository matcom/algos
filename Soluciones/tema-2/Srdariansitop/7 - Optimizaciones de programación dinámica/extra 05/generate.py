"""Ejercicio 5 (tema 2, clase 7): Hirschberg sobre X = PARALELO, Y = PARABOLA.

Usa `fila_adelante`, `fila_atras`, `corte` y `hirschberg` del capítulo (§9 y §10),
instrumentados para guardar cada llamada, y `lcs_tabla` (§8) para comparar.
"""
import builtins
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

_SALIDA = []


def print(*a, **k):
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: azul = F (mitad de arriba), naranja = B (mitad de abajo), verde = corte elegido
# y letras de la subsecuencia, gris = zona descartada.
AZUL, NARANJA, VERDE, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d9dee4"

X, Y = "PARALELO", "PARABOLA"

# --- código del capítulo -----------------------------------------------------------
CELDAS = [0]


def fila_adelante(X, Y, i0, i1, j0, j1):
    """F[t] = LCS(X[i0:i1], Y[j0:j0+t]), guardando una sola fila."""
    prev = [0] * (j1 - j0 + 1)
    for i in range(i0, i1):
        cur = [0]
        for j in range(j0, j1):
            cur.append(prev[j - j0] + 1 if X[i] == Y[j] else max(prev[j - j0 + 1], cur[-1]))
        prev = cur
        CELDAS[0] += j1 - j0
    return prev


def fila_atras(X, Y, i0, i1, j0, j1):
    """B[t] = LCS(X[i0:i1], Y[j0+t:j1]), la misma DP de derecha a izquierda."""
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


LLAMADAS = []        # (profundidad, i0, i1, j0, j1, tipo, datos)


def hirschberg(X, Y, i0=0, i1=None, j0=0, j1=None, salida=None, prof=0):
    if i1 is None:
        i1, j1, salida = len(X), len(Y), []
    if i0 == i1 or j0 == j1:
        LLAMADAS.append((prof, i0, i1, j0, j1, "vacío", None))
    elif i1 - i0 == 1:
        CELDAS[0] += j1 - j0
        esta = any(X[i0] == Y[j] for j in range(j0, j1))
        LLAMADAS.append((prof, i0, i1, j0, j1, "una letra", (X[i0], esta)))
        if esta:
            salida.append(X[i0])
    else:
        h, k, Fh, Bh = corte(X, Y, i0, i1, j0, j1)
        LLAMADAS.append((prof, i0, i1, j0, j1, "corte", (h, k, Fh, Bh)))
        hirschberg(X, Y, i0, h, j0, k, salida, prof + 1)
        hirschberg(X, Y, h, i1, k, j1, salida, prof + 1)
    return "".join(salida)


def lcs_tabla(X, Y):
    n, m = len(X), len(Y)
    L = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            L[i][j] = (L[i - 1][j - 1] + 1 if X[i - 1] == Y[j - 1]
                       else max(L[i - 1][j], L[i][j - 1]))
    s, i, j = [], n, m
    while i and j:
        if X[i - 1] == Y[j - 1]:
            s.append(X[i - 1]); i -= 1; j -= 1
        elif L[i - 1][j] >= L[i][j - 1]:
            i -= 1
        else:
            j -= 1
    return "".join(reversed(s)), L


def es_subsecuencia(s, Z):
    it = iter(Z)
    return all(letra in it for letra in s)


# --- figuras -------------------------------------------------------------------------
def fig1(h, k, Fh, Bh):
    """Primer nivel: la rejilla, la fila h, F, B y F + B."""
    n, m = len(X), len(Y)
    fig, ax = plt.subplots(figsize=(8.4, 6.6))
    ax.set_xlim(-1.2, m + .6); ax.set_ylim(n + 4.2, -1.4)
    ax.axis("off")
    # rectángulos de la recursión
    ax.add_patch(plt.Rectangle((0, 0), k, h, fc=AZUL, alpha=.12, ec=AZUL, lw=1.5))
    ax.add_patch(plt.Rectangle((k, h), m - k, n - h, fc=NARANJA, alpha=.12, ec=NARANJA, lw=1.5))
    for j in range(m + 1):
        ax.plot([j, j], [0, n], color="#ccc", lw=.6)
    for i in range(n + 1):
        ax.plot([0, m], [i, i], color="#ccc", lw=.6)
    for j, ch in enumerate(Y):
        ax.text(j + .5, -.45, ch, ha="center", fontsize=12, weight="bold")
    for i, ch in enumerate(X):
        ax.text(-.45, i + .55, ch, ha="center", va="center", fontsize=12, weight="bold")
    ax.plot([0, m], [h, h], color="#333", lw=2.2)
    ax.text(m + .1, h, f"fila h = {h}", va="center", fontsize=9)
    ax.plot([k, k], [0, n], color=VERDE, lw=2, ls="--")
    for nombre, fila, y, col in (("F", Fh, n + .9, AZUL), ("B", Bh, n + 1.9, NARANJA),
                                 ("F+B", [a + b for a, b in zip(Fh, Bh)], n + 2.9, VERDE)):
        ax.text(-.6, y, nombre, ha="right", va="center", fontsize=10, color=col, weight="bold")
        for t, v in enumerate(fila):
            negrita = nombre == "F+B" and t == k
            ax.text(t, y, str(v), ha="center", va="center", fontsize=11,
                    color=col, weight="bold" if negrita else "normal",
                    bbox=dict(boxstyle="circle,pad=.25", fc="white", ec=VERDE) if negrita else None)
    ax.text(m / 2, n + 3.8, f"columnas t = 0 … {m};  máximo F+B = {Fh[k] + Bh[k]} "
            f"alcanzado primero en k = {k}", ha="center", fontsize=9.5)
    ax.set_title("Primer nivel de Hirschberg: X = PARALELO (filas), Y = PARABOLA (columnas)",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_primer_nivel.png"), dpi=130)
    plt.close(fig)


def dibujar_rejilla(ax, hasta):
    n, m = len(X), len(Y)
    ax.clear()
    ax.set_xlim(-1, m + .3); ax.set_ylim(n + .3, -1)
    ax.set_aspect("equal"); ax.axis("off")
    ax.add_patch(plt.Rectangle((0, 0), m, n, fc=GRIS, ec="none"))
    hojas = []
    for idx, (p, i0, i1, j0, j1, tipo, datos) in enumerate(LLAMADAS[:hasta + 1]):
        activo = idx == hasta
        if tipo == "corte":
            h, k = datos[0], datos[1]
            ax.add_patch(plt.Rectangle((j0, i0), j1 - j0, i1 - i0, fc="white", ec="#333",
                                       lw=2.4 if activo else 1))
        elif tipo == "una letra":
            hojas.append((i0, j0, j1, datos))
        if activo:
            ax.add_patch(plt.Rectangle((j0, i0), j1 - j0, i1 - i0, fc=AZUL, alpha=.18, ec=AZUL, lw=2.5))
    # dibuja los cortes encima
    for (p, i0, i1, j0, j1, tipo, datos) in LLAMADAS[:hasta + 1]:
        if tipo == "corte":
            h, k = datos[0], datos[1]
            ax.plot([j0, j1], [h, h], color="#555", lw=.9, ls=":")
            ax.plot(k, h, "o", color=VERDE, ms=6, zorder=5)
    for i0, j0, j1, (letra, esta) in hojas:
        col = VERDE if esta else "#999"
        ax.add_patch(plt.Rectangle((j0, i0), j1 - j0, 1, fc=col, alpha=.35, ec=col))
        if esta:
            j = next(j for j in range(j0, j1) if Y[j] == letra)
            ax.text(j + .5, i0 + .55, letra, ha="center", va="center", fontsize=11, weight="bold",
                    color="#145c33")
    for j, ch in enumerate(Y):
        ax.text(j + .5, -.45, ch, ha="center", fontsize=11, weight="bold")
    for i, ch in enumerate(X):
        ax.text(-.45, i + .55, ch, ha="center", va="center", fontsize=11, weight="bold")


def fig2():
    """El resultado final: todos los rectángulos y las letras encontradas."""
    fig, ax = plt.subplots(figsize=(6, 6.2))
    dibujar_rejilla(ax, len(LLAMADAS) - 1)
    ax.set_title(f"Toda la recursión: {sum(1 for l in LLAMADAS if l[5] == 'corte')} cortes, "
                 f"subsecuencia {RESULTADO}", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_recursion_completa.png"), dpi=130)
    plt.close(fig)


def fig3():
    fig, (ax, axt) = plt.subplots(1, 2, figsize=(10.5, 5.4), gridspec_kw=dict(width_ratios=[1, 1.05]))

    def cuadro(t):
        dibujar_rejilla(ax, t)
        axt.clear(); axt.axis("off")
        p, i0, i1, j0, j1, tipo, datos = LLAMADAS[t]
        lineas = [f"llamada {t + 1} de {len(LLAMADAS)} (profundidad {p})",
                  f"X[{i0}:{i1}] = {X[i0:i1] or '∅'}", f"Y[{j0}:{j1}] = {Y[j0:j1] or '∅'}", ""]
        if tipo == "corte":
            h, k, Fh, Bh = datos
            lineas += [f"h = {h}",
                       "F   = " + " ".join(map(str, Fh)),
                       "B   = " + " ".join(map(str, Bh)),
                       "F+B = " + " ".join(str(a + b) for a, b in zip(Fh, Bh)),
                       f"k = {k}  (máximo {Fh[k - j0] + Bh[k - j0]})",
                       f"recursión: X[{i0}:{h}]×Y[{j0}:{k}] y X[{h}:{i1}]×Y[{k}:{j1}]"]
        elif tipo == "una letra":
            letra, esta = datos
            lineas += [f"una letra: '{letra}'", "aparece en el pedazo de Y" if esta else "no aparece",
                       f"→ agrega '{letra}'" if esta else "→ nada"]
        else:
            lineas += ["un pedazo vacío → nada"]
        hasta = "".join(d[0] for (_, _, _, _, _, tp, d) in LLAMADAS[:t + 1] if tp == "una letra" and d[1])
        lineas += ["", f"salida hasta ahora: {hasta or '∅'}"]
        axt.text(0, .97, "\n".join(lineas), va="top", family="monospace", fontsize=9.5)
        return []

    anim = FuncAnimation(fig, cuadro, frames=len(LLAMADAS), interval=1300)
    anim.save(os.path.join(OUT, "fig3_traza_recursion.gif"), writer=PillowWriter(fps=.8))
    plt.close(fig)


def fig4(L, s_tabla):
    n, m = len(X), len(Y)
    fig, ax = plt.subplots(figsize=(6, 5.6))
    ax.set_xlim(-1.2, m + .6); ax.set_ylim(n + .6, -1.2); ax.axis("off"); ax.set_aspect("equal")
    for i in range(n + 1):
        for j in range(m + 1):
            ax.text(j, i, str(L[i][j]), ha="center", va="center", fontsize=9,
                    color=VERDE if (i == len(X) // 2) else "#333")
    for j, ch in enumerate(Y):
        ax.text(j + 1, -.8, ch, ha="center", fontsize=11, weight="bold")
    for i, ch in enumerate(X):
        ax.text(-.9, i + 1, ch, ha="center", va="center", fontsize=11, weight="bold")
    ax.set_title(f"Tabla completa L(i, j) de la §8 (en verde, la fila 4 = F):\nLCS = {L[n][m]}, "
                 f"el recorrido hacia atrás da {s_tabla}", fontsize=9.5)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig4_tabla_completa.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    CELDAS[0] = 0
    RESULTADO = hirschberg(X, Y)
    for p, i0, i1, j0, j1, tipo, datos in LLAMADAS:
        sangria = "  " * p
        cab = f"{sangria}X[{i0}:{i1}]={X[i0:i1] or '-'}  Y[{j0}:{j1}]={Y[j0:j1] or '-'}"
        if tipo == "corte":
            h, k, Fh, Bh = datos
            print(f"{cab}:  h={h}  F={Fh}  B={Bh}  F+B={[a + b for a, b in zip(Fh, Bh)]}  k={k}")
        elif tipo == "una letra":
            print(f"{cab}:  una letra {datos[0]!r} -> {'la agrega' if datos[1] else 'nada'}")
        else:
            print(f"{cab}:  vacío")
    s_tabla, L = lcs_tabla(X, Y)
    print("Hirschberg:", RESULTADO, " largo", len(RESULTADO),
          " subsecuencia de X:", es_subsecuencia(RESULTADO, X), " de Y:", es_subsecuencia(RESULTADO, Y))
    print("tabla completa (§8):", s_tabla, " L(n, m) =", L[len(X)][len(Y)])
    print("celdas calculadas:", CELDAS[0], " nm =", len(X) * len(Y), " 2nm =", 2 * len(X) * len(Y))
    # Todas las LCS de largo máximo, para el comentario.
    from functools import lru_cache

    @lru_cache(None)
    def todas(i, j):
        if i == 0 or j == 0:
            return {""}
        if X[i - 1] == Y[j - 1]:
            return {s + X[i - 1] for s in todas(i - 1, j - 1)}
        r = set()
        if L[i - 1][j] == L[i][j]:
            r |= todas(i - 1, j)
        if L[i][j - 1] == L[i][j]:
            r |= todas(i, j - 1)
        return r
    print("todas las subsecuencias comunes más largas:", sorted(todas(len(X), len(Y))))
    primera = LLAMADAS[0][6]
    fig1(*primera); fig2(); fig3(); fig4(L, s_tabla)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
