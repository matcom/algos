"""Ejercicio 1 (tema 2, clase 5): el matroide gráfico es lineal sobre GF(2).

A cada arista uv se le asigna el vector e_u + e_v de {0,1}^n (suma módulo 2). Se
comprueba que un conjunto de aristas es un bosque si y solo si sus vectores son
linealmente independientes sobre GF(2): exhaustivamente en todos los subconjuntos de
aristas de K_n para n <= 5, y en multigrafos al azar con aristas paralelas y lazos.
"""
import builtins
import itertools
import os
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

_SALIDA = []


def print(*a, **k):                      # imprime y guarda en salida.txt
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: rojo = aristas de un ciclo / dependencia, azul = bosque, gris = resto del grafo,
# verde = independiente.
ROJO, AZUL, GRIS, VERDE = "#d64545", "#2f6fdd", "#c9d1da", "#2e9e5b"


def es_bosque(aristas):
    """El de la §2 del capítulo (union-find sin compresión)."""
    padre = {}

    def raiz(x):
        while padre.get(x, x) != x:
            x = padre[x]
        return x
    for u, v in aristas:
        a, b = raiz(u), raiz(v)
        if a == b:
            return False
        padre[a] = b
    return True


def vector(arista, n):
    """e_u + e_v en GF(2), como entero de n bits (un lazo da el vector 0)."""
    u, v = arista
    return (1 << u) ^ (1 << v)


def independientes_gf2(vectores):
    """Eliminación gaussiana sobre GF(2) con una base en forma escalonada por bit alto."""
    base = {}                          # bit más alto -> vector
    for x in vectores:
        while x:
            h = x.bit_length() - 1
            if h not in base:
                base[h] = x
                break
            x ^= base[h]
        else:
            return False               # se redujo a 0: es combinación de los anteriores
    return True


def subconjunto_que_suma_cero(vectores):
    """Un subconjunto no vacío con suma 0 (por fuerza bruta), o None."""
    for r in range(1, len(vectores) + 1):
        for C in itertools.combinations(range(len(vectores)), r):
            s = 0
            for i in C:
                s ^= vectores[i]
            if s == 0:
                return C
    return None


def exhaustivo(nmax=5):
    filas = []
    for n in range(1, nmax + 1):
        K = list(itertools.combinations(range(n), 2))
        total = bosques = 0
        for r in range(len(K) + 1):
            for S in itertools.combinations(K, r):
                b = es_bosque(S)
                assert b == independientes_gf2([vector(e, n) for e in S])
                total += 1
                bosques += b
        filas.append((n, len(K), total, bosques))
    return filas


def multigrafos(N=3000, semilla=0):
    """Con aristas paralelas y lazos; además, todo subconjunto que suma 0 tiene grados pares."""
    rng = random.Random(semilla)
    for _ in range(N):
        n = rng.randint(1, 6)
        S = [(rng.randrange(n), rng.randrange(n)) for _ in range(rng.randint(0, 7))]
        vs = [vector(e, n) for e in S]
        assert es_bosque(S) == independientes_gf2(vs)
        C = subconjunto_que_suma_cero(vs)
        assert (C is None) == es_bosque(S)
        if C is not None:
            grado = [0] * n
            for i in C:
                u, v = S[i]
                grado[u] += 1
                grado[v] += 1
            assert all(g % 2 == 0 for g in grado)
    return N


# Instancia del dibujo: un grafo de 6 vértices
POS = {0: (0, 0), 1: (2, 0), 2: (4, 0), 3: (0, 2), 4: (2, 2), 5: (4, 2)}
G = [(0, 1), (1, 2), (0, 3), (1, 4), (2, 5), (3, 4), (4, 5), (1, 5)]
CICLO = [(1, 2), (2, 5), (1, 5)]
BOSQUE = [(0, 1), (1, 2), (0, 3), (4, 5)]


def dibujar_grafo(ax, resaltadas, color, titulo):
    for e in G:
        (x1, y1), (x2, y2) = POS[e[0]], POS[e[1]]
        c, lw = (color, 4) if e in resaltadas else (GRIS, 1.5)
        ax.plot([x1, x2], [y1, y2], color=c, lw=lw, zorder=1)
    for v, (x, y) in POS.items():
        ax.add_patch(plt.Circle((x, y), .28, color="#333", zorder=2))
        ax.text(x, y, str(v), color="white", ha="center", va="center", zorder=3)
    ax.set_xlim(-.6, 4.6)
    ax.set_ylim(-.6, 2.8)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(titulo, fontsize=10)


def dibujar_matriz(ax, aristas, color, titulo):
    n = len(POS)
    ax.axis("off")
    ax.set_xlim(-1.2, len(aristas) + .3)
    ax.set_ylim(-1.6, n + .6)
    for j, e in enumerate(aristas):
        ax.text(j + .5, n + .25, f"{e[0]}{e[1]}", ha="center", fontsize=9, color=color,
                weight="bold")
        for v in range(n):
            bit = (vector(e, n) >> v) & 1
            ax.add_patch(plt.Rectangle((j + .05, n - 1 - v + .05), .9, .9,
                                       color=color if bit else "#f1f3f5", alpha=.85))
            ax.text(j + .5, n - 1 - v + .5, str(bit), ha="center", va="center",
                    color="white" if bit else "#666", fontsize=9)
    for v in range(n):
        ax.text(-.3, n - 1 - v + .5, f"v{v}", ha="right", va="center", fontsize=8)
        s = sum((vector(e, n) >> v) & 1 for e in aristas)
        ax.text(len(aristas) + .15, n - 1 - v + .5, f"{s} → {s % 2}", va="center",
                fontsize=8, color=ROJO if s % 2 else "#333")
    ax.set_title(titulo, fontsize=10)


def fig1():
    fig, axs = plt.subplots(2, 2, figsize=(11, 7.4),
                            gridspec_kw={"width_ratios": [1.3, 1]})
    dibujar_grafo(axs[0][0], CICLO, ROJO, "Un ciclo: 1–2–5–1")
    dibujar_matriz(axs[0][1], CICLO, ROJO, "Sus vectores: cada fila suma 2 ≡ 0\n"
                                          "→ dependientes")
    dibujar_grafo(axs[1][0], BOSQUE, AZUL, "Un bosque")
    dibujar_matriz(axs[1][1], BOSQUE, AZUL, "Sus vectores: independientes\n"
                                           "(las hojas dan filas con un solo 1)")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_ciclo_y_bosque.png"), dpi=130)
    plt.close(fig)


def fig2():
    fig, ax = plt.subplots(figsize=(12, 3.6))
    ax.axis("off")
    cajas = [
        (0.01, "S tiene un ciclo C", ROJO),
        (0.21, "cada vértice de C\ntoca 2 aristas de C\n" + r"$\Rightarrow \sum_{e \in C} v_e = 0$", ROJO),
        (0.41, "S dependiente\nsobre GF(2)", "#555"),
        (0.61, r"$\emptyset \neq T \subseteq S$, $\sum_{e \in T} v_e = 0$" + "\n⇒ grados pares en T", AZUL),
        (0.81, "grado mínimo ≥ 2\nen los vértices de T\n⇒ T tiene un ciclo", AZUL),
    ]
    for x, txt, c in cajas:
        ax.add_patch(FancyBboxPatch((x, .2), .17, .6, boxstyle="round,pad=0.01", fc=c,
                                    alpha=.13, ec=c, lw=2, transform=ax.transAxes))
        ax.text(x + .085, .5, txt, ha="center", va="center", fontsize=9.5,
                transform=ax.transAxes)
    for x0, x1, c, txt in ((.18, .21, ROJO, ""), (.38, .41, ROJO, ""),
                           (.58, .61, AZUL, ""), (.78, .81, AZUL, "")):
        ax.annotate("", xy=(x1, .5), xytext=(x0, .5), xycoords="axes fraction",
                    arrowprops=dict(arrowstyle="-|>", color=c, lw=1.8))
        ax.text((x0 + x1) / 2, .6, txt, ha="center", fontsize=9, color=c,
                transform=ax.transAxes)
    ax.set_title("Rojo: si S tiene un ciclo, es dependiente (luego un independiente es un bosque).\n"
                 "Azul: si S es dependiente, tiene un ciclo (luego un bosque es independiente).", fontsize=10)
    fig.savefig(os.path.join(OUT, "fig2_demostracion.png"), dpi=130, bbox_inches="tight")
    plt.close(fig)


def fig3(filas):
    fig, ax = plt.subplots(figsize=(7.5, 4))
    ns = [f[0] for f in filas]
    ax.bar([n - .2 for n in ns], [f[2] for f in filas], width=.4, color=GRIS,
           label="subconjuntos de aristas de K_n")
    ax.bar([n + .2 for n in ns], [f[3] for f in filas], width=.4, color=VERDE,
           label="bosques = independientes en GF(2)")
    for f in filas:
        ax.text(f[0] + .2, f[3] * 1.15, str(f[3]), ha="center", fontsize=8)
        ax.text(f[0] - .2, f[2] * 1.15, str(f[2]), ha="center", fontsize=8)
    ax.set_yscale("log")
    ax.set_xticks(ns)
    ax.set_xlabel("n")
    ax.set_title("Comprobación exhaustiva: las dos pruebas coinciden en todos los "
                 "subconjuntos", fontsize=10)
    ax.legend(fontsize=8, loc="upper left")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_comprobacion.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    n = len(POS)
    print("ciclo", CICLO, " vectores", [format(vector(e, n), f"0{n}b")[::-1] for e in CICLO],
          " suma", format(vector(CICLO[0], n) ^ vector(CICLO[1], n) ^ vector(CICLO[2], n),
                          f"0{n}b"), " independientes:", independientes_gf2(
              [vector(e, n) for e in CICLO]))
    print("bosque", BOSQUE, " independientes:",
          independientes_gf2([vector(e, n) for e in BOSQUE]))
    filas = exhaustivo()
    print("  n  aristas de K_n  subconjuntos  bosques (= independientes)")
    for f in filas:
        print(f"  {f[0]}  {f[1]:14} {f[2]:13} {f[3]:9}")
    print("multigrafos al azar con paralelas y lazos comprobados:", multigrafos())
    fig1(); fig2(); fig3(filas)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
