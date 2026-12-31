"""Ejercicio 5 (tema 2, clase 1): la selección sin cubeta de iguales.

Compara tres versiones de la selección con la mediana de las medianas (§9):
  - `seleccionar`: la del capítulo, con tres cubetas (menores, iguales, mayores);
  - `sin_iguales`: la variante del enunciado (menores < x, mayores > x, sin iguales);
  - `resto_sin_pivote`: una variante correcta sin cubeta, que manda los iguales a x
    (menos una copia) con los mayores; sirve para ver qué hace la cubeta con el costo.
Busca por fuerza bruta la entrada más corta en la que falla `sin_iguales`.
"""
import itertools
import os
import random
import functools
import sys
from collections import Counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import FancyBboxPatch

sys.setrecursionlimit(20000)
print = functools.partial(print, flush=True)
OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: azul = menores, gris = iguales al pivote, naranja = mayores, rojo = error,
# verde = respuesta correcta, violeta = elemento perdido.
AZUL, GRIS, NARANJA, ROJO, VERDE, VIOLETA = "#2f6fdd", "#7b8794", "#e08a1e", "#d64545", "#2e9e5b", "#8e44ad"


# ----------------------------------------------------------------------------
# Código del capítulo (§9)
# ----------------------------------------------------------------------------
def ordenar_grupo(G, cuenta):
    G = list(G)
    for i in range(1, len(G)):
        j = i
        while j > 0:
            cuenta[0] += 1
            if G[j] >= G[j - 1]:
                break
            G[j], G[j - 1] = G[j - 1], G[j]
            j -= 1
    return G


def pivote(A, cuenta, sel, g=5):
    medianas = []
    for i in range(0, len(A), g):
        G = ordenar_grupo(A[i:i + g], cuenta)
        medianas.append(G[(len(G) - 1) // 2])
    return sel(medianas, (len(medianas) - 1) // 2, cuenta, g)


def seleccionar(A, k, cuenta, g=5):
    if len(A) <= g:
        return ordenar_grupo(A, cuenta)[k]
    x = pivote(A, cuenta, seleccionar, g)
    menores, iguales, mayores = [], [], []
    for a in A:
        cuenta[0] += 1
        if a < x:
            menores.append(a)
        else:
            cuenta[0] += 1
            (iguales if a == x else mayores).append(a)
    if k < len(menores):
        return seleccionar(menores, k, cuenta, g)
    if k < len(menores) + len(iguales):
        return x
    return seleccionar(mayores, k - len(menores) - len(iguales), cuenta, g)


# ----------------------------------------------------------------------------
# La variante del enunciado: sin cubeta de iguales
# ----------------------------------------------------------------------------
def sin_iguales(A, k, cuenta, g=5, traza=None):
    if traza is not None:
        traza.append(("llamada", list(A), k))
    if len(A) <= g:
        r = ordenar_grupo(A, cuenta)
        if traza is not None:
            traza.append(("base", r, k))
        return r[k]                                   # IndexError si k >= len(A)
    x = pivote(A, cuenta, sin_iguales, g)
    menores, mayores = [], []
    for a in A:
        cuenta[0] += 1
        if a < x:
            menores.append(a)
        else:
            cuenta[0] += 1
            if a > x:
                mayores.append(a)
    if traza is not None:
        traza.append(("reparto", (list(menores), x, list(mayores), list(A)), k))
    if k == len(menores):
        return x
    if k < len(menores):
        return sin_iguales(menores, k, cuenta, g, traza)
    return sin_iguales(mayores, k - len(menores) - 1, cuenta, g, traza)


# ----------------------------------------------------------------------------
# Variante correcta sin cubeta: los iguales (menos una copia de x) van con los mayores
# ----------------------------------------------------------------------------
def resto_sin_pivote(A, k, cuenta, g=5):
    if len(A) <= g:
        return ordenar_grupo(A, cuenta)[k]
    x = pivote(A, cuenta, seleccionar, g)             # mismo pivote que el capítulo: solo
    menores, resto, quitado = [], [], False           # cambia el reparto
    for a in A:
        cuenta[0] += 1
        if a < x:
            menores.append(a)
        elif a == x and not quitado:
            quitado = True                            # solo esta copia sale del problema
        else:
            resto.append(a)
    if k == len(menores):
        return x
    if k < len(menores):
        return resto_sin_pivote(menores, k, cuenta, g)
    return resto_sin_pivote(resto, k - len(menores) - 1, cuenta, g)


def resultado(f, A, k):
    try:
        return "ok" if f(A, k, [0]) == sorted(A)[k] else "mal"
    except IndexError:
        return "se cae"


# ----------------------------------------------------------------------------
# Pruebas y búsqueda exhaustiva
# ----------------------------------------------------------------------------
def pruebas():
    rng = random.Random(5)
    for _ in range(3000):                             # como el capítulo, pero sin repetidos
        n = rng.randint(1, 150)
        A = rng.sample(range(10 ** 6), n)
        k = rng.randrange(n)
        assert sin_iguales(A, k, [0]) == sorted(A)[k]
    print("3000 instancias con elementos distintos: sin_iguales = sorted(A)[k]")
    rng = random.Random(5)
    fallos = 0
    for _ in range(3000):                             # las mismas pruebas del capítulo, con repetidos
        n = rng.randint(1, 150)
        A = [rng.randrange(rng.choice([3, 20, 10 ** 6])) for _ in range(n)]
        k = rng.randrange(n)
        fallos += resultado(sin_iguales, A, k) != "ok"
        assert resultado(resto_sin_pivote, A, k) == "ok"
        assert seleccionar(A, k, [0]) == sorted(A)[k]
    print(f"3000 instancias del capítulo (con repetidos): sin_iguales falla en {fallos}; "
          f"seleccionar y resto_sin_pivote, en 0")
    return fallos


def exhaustiva(nmax=6):
    """Todas las listas con valores en {0..n-1}, de largo n <= nmax, y todo k."""
    conteo, ejemplos = Counter(), []
    for n in range(1, nmax + 1):
        for A in itertools.product(range(n), repeat=n):
            A = list(A)
            for k in range(n):
                r = resultado(sin_iguales, A, k)
                conteo[(n, r)] += 1
                if r != "ok" and not ejemplos or (r != "ok" and n == len(ejemplos[0][0])):
                    ejemplos.append((A, k, r))
    return conteo, ejemplos


def costo_repetidos():
    filas = []
    for n in [100, 200, 400, 800, 1600]:
        A = [7] * n                                   # todos iguales
        c1, c2 = [0], [0]
        assert seleccionar(A, n // 2, c1) == 7
        assert resto_sin_pivote(A, n // 2, c2) == 7
        rng = random.Random(n)
        B = [rng.randrange(3) for _ in range(n)]      # solo 3 valores distintos
        d1, d2 = [0], [0]
        assert seleccionar(B, n // 2, d1) == sorted(B)[n // 2]
        assert resto_sin_pivote(B, n // 2, d2) == sorted(B)[n // 2]
        filas.append((n, c1[0], c2[0], d1[0], d2[0]))
    return filas


# ----------------------------------------------------------------------------
# Figuras
# ----------------------------------------------------------------------------
EJ_A, EJ_K = [0, 1, 1, 2, 3, 4], 2


def cajas(ax, valores, y, colores, titulo=None, x0=0.0, ancho=0.9):
    for i, (v, c) in enumerate(zip(valores, colores)):
        ax.add_patch(FancyBboxPatch((x0 + i, y), ancho, 0.8, boxstyle="round,pad=0.02",
                                    fc=c, ec="white", alpha=0.95))
        ax.text(x0 + i + ancho / 2, y + 0.4, str(v), ha="center", va="center", fontsize=14,
                color="white", fontweight="bold")
    if titulo:
        ax.text(x0 - 0.3, y + 0.4, titulo, ha="right", va="center", fontsize=11)


def fig1():
    A, k = EJ_A, EJ_K
    x = 1
    fig, ax = plt.subplots(figsize=(14, 7.5))
    ax.axis("off")
    ax.set_xlim(-6, 20)
    ax.set_ylim(-1.2, 9.3)
    s = sorted(A)
    cajas(ax, s, 7.6, [VERDE if i == k else "#9aa5b1" for i in range(len(s))], "A ordenado:")
    ax.text(k + 0.45, 8.55, f"k = {k}", ha="center", fontsize=11, color=VERDE)
    ax.text(7, 8.0, f"respuesta correcta: sorted(A)[{k}] = {s[k]}", fontsize=12, color=VERDE)
    ax.text(0, 6.7, f"A = {A},  grupos de 5: [0, 1, 1, 2, 3] y [4];  medianas [1, 4];  "
            f"pivote x = mediana de las medianas = {x}", fontsize=11)
    # versión del capítulo
    ax.text(-5.8, 5.4, "Con cubeta de iguales (§9)", fontsize=13, fontweight="bold", color=VERDE)
    cajas(ax, [0], 4.2, [AZUL], "menores", x0=0)
    cajas(ax, [1, 1], 4.2, [GRIS, GRIS], "iguales", x0=3.2)
    cajas(ax, [2, 3, 4], 4.2, [NARANJA] * 3, "mayores", x0=9.6)
    ax.text(13.4, 4.6, "|menores| = 1 ≤ k = 2 < 1 + 2 = 3\n→ devuelve x = 1  ✓", fontsize=12,
            color=VERDE, va="center")
    # variante
    ax.text(-5.8, 2.8, "Sin cubeta de iguales", fontsize=13, fontweight="bold", color=ROJO)
    cajas(ax, [0], 1.6, [AZUL], "menores", x0=0)
    cajas(ax, [1], 1.6, [GRIS], "x", x0=3.2)
    cajas(ax, [1], 1.6, [VIOLETA], "perdido", x0=6.4)
    cajas(ax, [2, 3, 4], 1.6, [NARANJA] * 3, "mayores", x0=9.6)
    ax.text(13.4, 2.0, "k = 2 ≠ |menores| = 1 y k > 1\n→ sigue en mayores con k − 1 − 1 = 0\n"
            "→ devuelve 2  ✗", fontsize=12, color=ROJO, va="center")
    ax.text(0, -0.6, "La copia violeta de x no está en ninguna cubeta: menores ∪ {x} ∪ mayores "
            "tiene 5 elementos, no 6,\ny el rango k ya no corresponde al mismo elemento en la "
            "cubeta donde se sigue.", fontsize=11.5, color=VIOLETA)
    ax.set_title("La entrada más corta en la que falla: A = [0, 1, 1, 2, 3, 4], k = 2",
                 fontsize=14)
    fig.savefig(os.path.join(OUT, "fig1_reparto_con_y_sin_cubeta.png"), dpi=130,
                bbox_inches="tight")
    plt.close(fig)


def fig2():
    """Traza animada de la variante sobre todos los k de la entrada mínima."""
    A = EJ_A
    cuadros = []
    for k in range(len(A)):
        tr = []
        try:
            r = sin_iguales(A, k, [0], traza=tr)
            fin = ("ok" if r == sorted(A)[k] else "mal", r)
        except IndexError:
            fin = ("se cae", None)
        for paso in tr:
            cuadros.append((k, paso, None))
        cuadros.append((k, None, fin))
    fig, ax = plt.subplots(figsize=(12, 4.6))

    def cuadro(t):
        ax.clear()
        ax.axis("off")
        ax.set_xlim(-4, 14)
        ax.set_ylim(-0.5, 4.2)
        k, paso, fin = cuadros[t]
        correcto = sorted(A)[k]
        ax.text(-3.8, 3.7, f"A = {A},  k = {k}  →  correcto: {correcto}", fontsize=13,
                fontweight="bold")
        if paso is not None:
            tipo, dato, kk = paso
            if tipo == "llamada":
                cajas(ax, dato, 1.8, ["#9aa5b1"] * len(dato), "llamada:")
                ax.text(len(dato) + 0.5, 2.2, f"buscar el {kk}-ésimo de {len(dato)} elementos",
                        fontsize=12, va="center")
            elif tipo == "base":
                cajas(ax, dato, 1.8, [VERDE if i == kk else "#9aa5b1" for i in range(len(dato))]
                      if kk < len(dato) else ["#9aa5b1"] * len(dato), "caso base:")
                msg = (f"ordena y toma la posición {kk}" if kk < len(dato) else
                       f"posición {kk} no existe en una lista de {len(dato)}  →  IndexError")
                ax.text(-3.8, 0.6, msg, fontsize=12, color=VERDE if kk < len(dato) else ROJO)
            else:
                men, x, may, orig = dato
                perd = len(orig) - len(men) - 1 - len(may)
                cajas(ax, men, 1.8, [AZUL] * len(men), "reparto:")
                cajas(ax, [x], 1.8, [GRIS], None, x0=len(men) + 0.4)
                cajas(ax, [x] * perd, 1.8, [VIOLETA] * perd, None, x0=len(men) + 1.6)
                cajas(ax, may, 1.8, [NARANJA] * len(may), None, x0=len(men) + 1.9 + perd)
                ax.text(-3.8, 0.6, f"x = {x}, |menores| = {len(men)}, {perd} copia(s) de x "
                        f"perdida(s) (violeta);  k = {kk}", fontsize=12)
        else:
            estado, r = fin
            col = VERDE if estado == "ok" else ROJO
            texto = {"ok": f"devuelve {r}  ✓", "mal": f"devuelve {r}  ✗ (debía ser {correcto})",
                     "se cae": "IndexError  ✗"}[estado]
            ax.text(5, 2.0, texto, fontsize=20, color=col, ha="center", fontweight="bold")

    anim = FuncAnimation(fig, cuadro, frames=len(cuadros), interval=1100)
    anim.save(os.path.join(OUT, "fig2_traza_variante.gif"), writer=PillowWriter(fps=0.9), dpi=70)
    plt.close(fig)


def fig3(conteo):
    ns = sorted({n for n, _ in conteo})
    total = {n: sum(v for (m, _), v in conteo.items() if m == n) for n in ns}
    mal = [conteo.get((n, "mal"), 0) / total[n] for n in ns]
    cae = [conteo.get((n, "se cae"), 0) / total[n] for n in ns]
    fig, ax = plt.subplots(figsize=(10, 4.8))
    ax.bar(ns, mal, color=ROJO, label="devuelve un valor equivocado")
    ax.bar(ns, cae, bottom=mal, color=VIOLETA, label="se cae (IndexError)")
    for n in ns:
        f = mal[ns.index(n)] + cae[ns.index(n)]
        ax.text(n, f + 0.01, f"{f:.1%}\nde {total[n]}", ha="center", fontsize=9)
    ax.set_xticks(ns)
    ax.set_xlabel("n (todas las listas con valores en {0, …, n−1}, todos los k)")
    ax.set_ylabel("fracción de pares (A, k) que fallan")
    ax.set_ylim(0, 0.5)
    ax.set_title("Búsqueda exhaustiva: hasta n = 5 nunca falla (el caso base ordena);\n"
                 "con n = 6 ya falla, y solo en listas con algún valor repetido")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_fallos_por_n.png"), dpi=130)
    plt.close(fig)


def fig4(filas):
    ns = [f[0] for f in filas]
    fig, axs = plt.subplots(1, 2, figsize=(14, 5))
    for ax, (i, j), tit in [(axs[0], (1, 2), "todos los elementos iguales"),
                            (axs[1], (3, 4), "valores al azar en {0, 1, 2}")]:
        ax.plot(ns, [f[i] / f[0] for f in filas], "o-", color=VERDE, lw=2,
                label="con cubeta de iguales (§9)")
        ax.plot(ns, [f[j] / f[0] for f in filas], "o-", color=ROJO, lw=2,
                label="sin cubeta: iguales con los mayores")
        ax.set_xscale("log", base=2)
        ax.set_yscale("log")
        ax.set_xlabel("n")
        ax.set_ylabel("comparaciones / n")
        ax.set_title(tit)
        ax.legend()
    fig.suptitle("La cubeta saca a todos los iguales de una vez: sin ella, con muchos repetidos,\n"
                 "cada nivel quita un solo elemento y el costo por elemento crece como n",
                 fontsize=12)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig4_costo_con_repetidos.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    pruebas()
    conteo, ejemplos = exhaustiva(6)
    for n in range(1, 7):
        tot = sum(v for (m, _), v in conteo.items() if m == n)
        print(f"n = {n}: {tot} pares (A, k); mal = {conteo.get((n, 'mal'), 0)}, "
              f"se cae = {conteo.get((n, 'se cae'), 0)}")
    print("primeros fallos encontrados (n mínimo):", ejemplos[:3])
    for k in range(6):
        print(f"  A = {EJ_A}, k = {k}: correcto {sorted(EJ_A)[k]}, variante: "
              f"{resultado(sin_iguales, EJ_A, k)}", end="")
        try:
            print(f" ({sin_iguales(EJ_A, k, [0])})")
        except IndexError:
            print()
    filas = costo_repetidos()
    print("costo (comparaciones): n, iguales con cubeta, iguales sin cubeta, "
          "3 valores con cubeta, 3 valores sin cubeta")
    for f in filas:
        print("  ", f)
    fig1()
    fig2()
    fig3(conteo)
    fig4(filas)
    print("figuras generadas en", OUT)
