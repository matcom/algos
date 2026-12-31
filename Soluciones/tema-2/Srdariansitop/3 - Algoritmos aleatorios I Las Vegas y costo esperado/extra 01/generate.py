"""Ejercicio 1 (tema 2, clase 3): quicksort aleatorio con n = 3, enumerado a mano.

Enumera todas las maneras en que quicksort aleatorio (el código de la §2 del capítulo,
con el pivote elegido por random.choice) puede elegir sus pivotes sobre tres elementos
distintos, con su probabilidad exacta y su número de comparaciones. Calcula la
esperanza exacta con fracciones y la compara con 2(n+1)H_n - 4n (§5). Repite la
enumeración para n hasta 7 y simula el código del capítulo para n = 3.
"""
import builtins
import math
import os
import random
from fractions import Fraction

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

# Paleta: azul = pivote elegido, gris = elemento que espera, verde = elemento ya en su
# lugar, naranja = fórmula de la §5, rojo = cota 2 n ln n.
AZUL, GRIS, VERDE, NARANJA, ROJO = "#2f6fdd", "#9aa5b1", "#2e9e5b", "#e08a1e", "#d64545"


# ----------------------------------------------------------------------------
# El código del capítulo (§2), con el pivote al azar
# ----------------------------------------------------------------------------
def quicksort(A, pivote, cuenta):
    if len(A) <= 1:
        return list(A)
    x = pivote(A)
    cuenta[0] += len(A) - 1
    menores = [a for a in A if a < x]
    iguales = [a for a in A if a == x]
    mayores = [a for a in A if a > x]
    return (quicksort(menores, pivote, cuenta) + iguales
            + quicksort(mayores, pivote, cuenta))


# ----------------------------------------------------------------------------
# Enumeración exacta de todas las maneras de elegir los pivotes
# ----------------------------------------------------------------------------
def maneras(A):
    """Lista de (probabilidad, comparaciones, pivotes en el orden en que se eligen).

    Sigue el código: si len(A) <= 1 no se elige pivote; si no, cada elemento es el
    pivote con probabilidad 1/len(A), y después se ordena primero el lado de los
    menores y luego el de los mayores, cada uno con monedas nuevas.
    """
    if len(A) <= 1:
        return [(Fraction(1), 0, [])]
    res = []
    for x in A:
        izq = maneras([a for a in A if a < x])
        der = maneras([a for a in A if a > x])
        for pi, ci, si in izq:
            for pd, cd, sd in der:
                res.append((Fraction(1, len(A)) * pi * pd, len(A) - 1 + ci + cd,
                            [x] + si + sd))
    return res


def armonico(n):
    return sum(Fraction(1, k) for k in range(1, n + 1))


def formula(n):
    return 2 * (n + 1) * armonico(n) - 4 * n


def esperanza_recurrencia(n):
    """E(n) = n - 1 + (2/n) sum_{k<n} E(k), con E(0) = E(1) = 0."""
    E = [Fraction(0)] * (n + 1)
    for m in range(2, n + 1):
        E[m] = m - 1 + Fraction(2, m) * sum(E[:m])
    return E[n]


def comprobar():
    Z = ["z1", "z2", "z3"]
    lista = maneras([1, 2, 3])
    print("Las maneras de elegir los pivotes con n = 3:")
    for p, c, s in lista:
        print(f"  pivotes {', '.join(Z[x - 1] for x in s):<10}  prob {str(p):>4}  "
              f"comparaciones {c}")
    assert sum(p for p, _, _ in lista) == 1
    E3 = sum(p * c for p, c, _ in lista)
    print(f"número de maneras: {len(lista)}")
    print(f"Pr[C = 2] = {sum(p for p, c, _ in lista if c == 2)}, "
          f"Pr[C = 3] = {sum(p for p, c, _ in lista if c == 3)}")
    print(f"E[C] exacto = {E3} = {float(E3):.4f}")
    print(f"2(n+1)H_n - 4n con n = 3: 8 * {armonico(3)} - 12 = {formula(3)}")
    assert E3 == formula(3)

    # Por pares (lema de la §4): Pr[z_i y z_j se comparan] = 2/(j-i+1)
    for i, j in [(1, 2), (2, 3), (1, 3)]:
        pr = sum(p for p, _, s in lista if s[[k for k, x in enumerate(s)
                                              if i <= x <= j][0]] in (i, j))
        print(f"  Pr[z{i} y z{j} se comparan] = {pr}  (2/(j-i+1) = {Fraction(2, j - i + 1)})")

    print("\nn, maneras, E[C] por enumeración, fórmula de la §5, 2 n ln n")
    tabla = []
    for n in range(1, 8):
        lista_n = maneras(list(range(1, n + 1)))
        En = sum(p * c for p, c, _ in lista_n)
        assert En == formula(n) == esperanza_recurrencia(n)
        cota = 2 * n * math.log(n) if n > 1 else 0.0
        tabla.append((n, len(lista_n), En, cota))
        print(f"  {n}  {len(lista_n):>5}  {str(En):>10} = {float(En):7.4f}  "
              f"{str(formula(n)):>10}  {cota:7.3f}")

    # El código del capítulo, simulado: la media tiene que caer sobre 8/3
    rng = random.Random(0)
    corridas = []
    for _ in range(100_000):
        cuenta = [0]
        A = [3, 1, 2]
        assert quicksort(A, rng.choice, cuenta) == [1, 2, 3]
        corridas.append(cuenta[0])
    media = sum(corridas) / len(corridas)
    frac3 = corridas.count(3) / len(corridas)
    print(f"\nsimulación del código de la §2 (100 000 corridas sobre [3, 1, 2]): "
          f"media {media:.4f}, fracción con 3 comparaciones {frac3:.4f}")
    return lista, tabla, media, frac3


# ----------------------------------------------------------------------------
# Figuras
# ----------------------------------------------------------------------------
def nodo(ax, x, y, texto, fc="white", ec=GRIS, fs=10, w=1.5, h=0.55):
    ax.add_patch(plt.Rectangle((x - w / 2, y - h / 2), w, h, fc=fc, ec=ec, lw=1.5,
                               zorder=3))
    ax.text(x, y, texto, ha="center", va="center", fontsize=fs, zorder=4)


def fig1(lista):
    """Árbol de las elecciones de pivote con n = 3."""
    fig, ax = plt.subplots(figsize=(11, 5.6))
    ax.set_xlim(-0.8, 10.8)
    ax.set_ylim(-0.9, 4.6)
    ax.axis("off")
    nodo(ax, 5, 4, "{z1, z2, z3}\n2 comparaciones", w=2.3, h=0.8)
    hijos = {1: 1.5, 2: 5, 3: 8.5}
    textos = {1: "pivote z1\nresta {z2, z3}\n+1 comparación",
              2: "pivote z2\nresta {z1} y {z3}\n+0 comparaciones",
              3: "pivote z3\nresta {z1, z2}\n+1 comparación"}
    for x, cx in hijos.items():
        ax.annotate("", xy=(cx, 2.85), xytext=(5, 3.6),
                    arrowprops=dict(arrowstyle="-|>", color=AZUL, lw=1.6))
        ax.text((cx + 5) / 2 + (0.25 if cx > 5 else -0.25 if cx < 5 else 0.18), 3.3,
                "1/3", color=AZUL, fontsize=10, ha="center")
        nodo(ax, cx, 2.4, textos[x], w=2.4, h=0.95, fc="#eef3fb", ec=AZUL, fs=9)
    # hojas
    hojas = [(0.4, 1, [1, 2]), (2.6, 1, [1, 3]), (5, 2, [2]), (7.4, 3, [3, 1]),
             (9.6, 3, [3, 2])]
    for hx, padre, seq in hojas:
        p, c = next((p, c) for p, c, s in lista if s == seq)
        if padre != 2:
            ax.annotate("", xy=(hx, 0.75), xytext=(hijos[padre], 1.9),
                        arrowprops=dict(arrowstyle="-|>", color=AZUL, lw=1.4))
            ax.text((hx + hijos[padre]) / 2 + (-0.3 if hx < hijos[padre] else 0.3), 1.35,
                    "1/2", color=AZUL, fontsize=9, ha="center")
        else:
            ax.plot([5, 5], [1.9, 0.75], color=GRIS, lw=1.4, ls="--")
            ax.text(5.35, 1.35, "nada que elegir", color=GRIS, fontsize=8)
        etiqueta = "pivotes " + ", ".join(f"z{x}" for x in seq)
        nodo(ax, hx, 0.35, f"{etiqueta}\nprob {p}   C = {c}", w=2.0, h=0.75,
             fc="#eaf6ee", ec=VERDE, fs=9)
    E = sum(p * c for p, c, _ in lista)
    ax.text(5, -0.65, f"E[C] = 4 · (1/6) · 3 + (1/3) · 2 = {E}", ha="center",
            fontsize=12, weight="bold")
    ax.set_title("Las cinco maneras de elegir los pivotes con n = 3", fontsize=13)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_arbol_de_pivotes.png"), dpi=130)
    plt.close(fig)


def fig2(media, frac3):
    """Distribución exacta de C con n = 3 contra la simulación del código."""
    fig, ax = plt.subplots(figsize=(7, 4.2))
    xs = [2, 3]
    exacta = [1 / 3, 2 / 3]
    sim = [1 - frac3, frac3]
    ax.bar([x - 0.18 for x in xs], exacta, width=0.34, color=AZUL, label="exacta (enumeración)")
    ax.bar([x + 0.18 for x in xs], sim, width=0.34, color=GRIS,
           label="simulación, 100 000 corridas")
    for x, e, s in zip(xs, exacta, sim):
        ax.text(x - 0.18, e + 0.015, f"{Fraction(e).limit_denominator(10)}", ha="center")
        ax.text(x + 0.18, s + 0.015, f"{s:.4f}", ha="center", fontsize=9)
    ax.axvline(8 / 3, color=NARANJA, lw=2, label="E[C] = 8/3")
    ax.axvline(media, color="black", lw=1, ls=":", label=f"media simulada {media:.4f}")
    ax.set_xticks(xs)
    ax.set_xlabel("comparaciones C")
    ax.set_ylabel("probabilidad")
    ax.set_ylim(0, 0.8)
    ax.set_title("Distribución de C con n = 3")
    ax.legend(fontsize=8, loc="upper left")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_distribucion.png"), dpi=130)
    plt.close(fig)


def fig3(tabla):
    """E[C] por enumeración contra la fórmula y la cota, n = 1..7."""
    fig, ax = plt.subplots(figsize=(7.5, 4.4))
    ns = [t[0] for t in tabla]
    ax.plot(ns, [2 * n * math.log(n) if n > 1 else 0 for n in ns], "-", color=ROJO,
            label="2 n ln n (cota de la §5)")
    ax.plot(ns, [float(formula(n)) for n in ns], "-", color=NARANJA, lw=2,
            label="2(n+1)Hₙ − 4n")
    ax.plot(ns, [float(t[2]) for t in tabla], "o", color=AZUL, ms=8,
            label="enumeración exacta")
    ax.plot(ns, [n * (n - 1) / 2 for n in ns], "--", color=GRIS, label="n(n−1)/2 (peor caso)")
    for n, k, E, _ in tabla:
        ax.annotate(f"{E}\n({k} maneras)", (n, float(E)), textcoords="offset points",
                    xytext=(0, -30 if n > 1 else 8), ha="center", fontsize=7)
    ax.set_xlabel("n")
    ax.set_ylabel("comparaciones esperadas")
    ax.set_ylim(-3, 23)
    ax.set_title("La enumeración coincide con la fórmula de la §5")
    ax.legend(fontsize=8, loc="upper left")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_enumeracion_vs_formula.png"), dpi=130)
    plt.close(fig)


def fig4(lista):
    """Animación: cada una de las cinco maneras, partición por partición."""
    pasos = []                       # (manera, estado de las cajas, texto)
    for idx, (p, c, seq) in enumerate(lista):
        grupos = [[1, 2, 3]]
        fijos = set()
        cuenta = 0
        pasos.append((idx, [list(g) for g in grupos], set(fijos), None,
                      f"manera {idx + 1} de 5 (prob {p}): inicio"))
        piv = iter(seq)
        while any(len(g) > 1 for g in grupos):
            g = next(g for g in grupos if len(g) > 1)
            x = next(piv)
            cuenta += len(g) - 1
            i = grupos.index(g)
            pasos.append((idx, [list(h) for h in grupos], set(fijos), x,
                          f"manera {idx + 1}: pivote z{x} contra {len(g) - 1} "
                          f"→ C = {cuenta}"))
            fijos.add(x)
            partes = [[a for a in g if a < x], [x], [a for a in g if a > x]]
            grupos = grupos[:i] + [h for h in partes if h] + grupos[i + 1:]
            fijos.update(h[0] for h in grupos if len(h) == 1)
        for g in grupos:
            fijos.update(g)
        pasos.append((idx, [list(h) for h in grupos], set(fijos), None,
                      f"manera {idx + 1}: ordenado con C = {cuenta} (prob {p})"))
        pasos.append(pasos[-1])

    fig, ax = plt.subplots(figsize=(7, 3))

    def dibujar(t):
        ax.clear()
        ax.set_xlim(0, 4)
        ax.set_ylim(0, 2)
        ax.axis("off")
        idx, grupos, fijos, x, texto = pasos[t]
        for z in [1, 2, 3]:
            col = AZUL if z == x else (VERDE if z in fijos else GRIS)
            ax.add_patch(plt.Rectangle((z - 0.35, 0.8), 0.7, 0.6, fc=col, ec="black",
                                       alpha=0.85))
            ax.text(z, 1.1, f"z{z}", ha="center", va="center", color="white",
                    fontsize=13, weight="bold")
        for g in grupos:
            ax.add_patch(plt.Rectangle((min(g) - 0.45, 0.7), max(g) - min(g) + 0.9, 0.8,
                                       fc="none", ec="black", lw=1, ls="--"))
        ax.text(2, 0.35, texto, ha="center", fontsize=10)
        ax.text(2, 1.8, "azul = pivote, verde = en su lugar, caja = subarreglo",
                ha="center", fontsize=8, color="#444")

    anim = FuncAnimation(fig, dibujar, frames=len(pasos), interval=1100)
    anim.save(os.path.join(OUT, "fig4_traza_maneras.gif"), writer=PillowWriter(fps=1))
    plt.close(fig)


if __name__ == "__main__":
    lista, tabla, media, frac3 = comprobar()
    fig1(lista)
    fig2(media, frac3)
    fig3(tabla)
    fig4(lista)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(_SALIDA) + "\n")
