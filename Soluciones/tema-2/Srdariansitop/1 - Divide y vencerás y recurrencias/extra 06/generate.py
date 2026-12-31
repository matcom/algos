"""Ejercicio 6 (tema 2, clase 1): la mediana de las medianas con grupos de 7.

Usa el código de la §9 (`ordenar_grupo`, `pivote`, `seleccionar`) con g = 7 y g = 5,
y la función `cota` de la §10. Comprueba:
  - el conteo: al menos 4(ceil(ceil(n/7)/2) - 2) >= 2n/7 - 8 elementos son >= x;
  - la cubeta donde se sigue tiene a lo sumo 5n/7 + 8 elementos (al azar y construida);
  - la sustitución: T(n) <= 14 a n con el umbral 126;
  - por nivel del árbol: cuántos elementos hay (la razón) y cuánto trabaja cada uno.
"""
import functools
import math
import os
import random
import sys
from functools import lru_cache

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

sys.setrecursionlimit(20000)
print = functools.partial(print, flush=True)
OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: azul = >= x (seguro), naranja = <= x (seguro), gris = sin garantía,
# rojo = el pivote x, verde = grupos de 7, violeta = grupos de 5.
AZUL, NARANJA, GRIS, ROJO, VERDE, VIOLETA = "#2f6fdd", "#e08a1e", "#b8c0c8", "#d64545", "#2e9e5b", "#8e44ad"


# ----------------------------------------------------------------------------
# Código del capítulo (§9), con un contador por nivel para las figuras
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


def pivote(A, cuenta, g=5, niveles=None, prof=0):
    medianas = []
    for i in range(0, len(A), g):
        G = ordenar_grupo(A[i:i + g], cuenta)
        medianas.append(G[(len(G) - 1) // 2])
    return seleccionar(medianas, (len(medianas) - 1) // 2, cuenta, g, niveles, prof)


def seleccionar(A, k, cuenta, g=5, niveles=None, prof=0):
    """niveles[prof] = [elementos, comparaciones propias de las llamadas de ese nivel]."""
    antes = cuenta[0]
    if len(A) <= g:
        r = ordenar_grupo(A, cuenta)[k]
        if niveles is not None:
            niveles.setdefault(prof, [0, 0])
            niveles[prof][0] += len(A)
            niveles[prof][1] += cuenta[0] - antes
        return r
    # trabajo propio: ordenar los grupos y repartir (sin contar las dos recursiones)
    propio = [0]
    medianas = []
    for i in range(0, len(A), g):
        G = ordenar_grupo(A[i:i + g], propio)
        medianas.append(G[(len(G) - 1) // 2])
    x = seleccionar(medianas, (len(medianas) - 1) // 2, cuenta, g, niveles, prof + 1)
    menores, iguales, mayores = [], [], []
    for a in A:
        propio[0] += 1
        if a < x:
            menores.append(a)
        else:
            propio[0] += 1
            (iguales if a == x else mayores).append(a)
    cuenta[0] += propio[0]
    if niveles is not None:
        niveles.setdefault(prof, [0, 0])
        niveles[prof][0] += len(A)
        niveles[prof][1] += propio[0]
    if k < len(menores):
        return seleccionar(menores, k, cuenta, g, niveles, prof + 1)
    if k < len(menores) + len(iguales):
        return x
    return seleccionar(mayores, k - len(menores) - len(iguales), cuenta, g, niveles, prof + 1)


@lru_cache(None)
def cota(n, g, a=1):
    """La recurrencia de la §10 con grupos de g y trabajo a por elemento."""
    if n < 140:
        return a * n
    medianas = -(-n // g)
    lado = n - (g + 1) // 2 * (-(-medianas // 2) - 2)
    return cota(medianas, g, a) + cota(lado, g, a) + a * n


def reparto(A, g):
    x = pivote(A, [0], g)
    return x, sum(a < x for a in A), sum(a > x for a in A)


def construida(g, grupos):
    A, chico, grande = [], 0, 10 ** 6
    for t in range(grupos):
        chicos = g if t < (grupos - 1) // 2 else (g - 1) // 2
        A += list(range(chico, chico + chicos))
        A += list(range(grande, grande + g - chicos))
        chico, grande = chico + chicos, grande + g - chicos
    return A


def descartados_garantizados(n, g):
    """El conteo de la §9 con grupos de g."""
    return (g + 1) // 2 * (math.ceil(math.ceil(n / g) / 2) - 2)


# ----------------------------------------------------------------------------
# Comprobaciones
# ----------------------------------------------------------------------------
def comprobar():
    # 1. el conteo cerrado: 4(ceil(ceil(n/7)/2) - 2) >= 2n/7 - 8 para todo n
    assert all(descartados_garantizados(n, 7) >= 2 * n / 7 - 8 for n in range(1, 200_000))
    print("conteo: 4(ceil(ceil(n/7)/2) - 2) >= 2n/7 - 8 para todo n < 200 000")

    # 2. correcto con g = 7 (oráculo: sorted), como la §9
    rng = random.Random(5)
    for _ in range(3000):
        n = rng.randint(1, 150)
        A = [rng.randrange(rng.choice([3, 20, 10 ** 6])) for _ in range(n)]
        k = rng.randrange(n)
        assert seleccionar(A, k, [0], g=7) == sorted(A)[k]
    print("g = 7, 3000 instancias con repetidos: igual que sorted(A)[k]")

    # 3. el reparto real nunca pasa de 5n/7 + 8, y el conteo garantizado se cumple
    rng = random.Random(8)
    peor = 0.0
    for _ in range(3000):
        n = rng.randint(8, 2000)
        A = rng.sample(range(10 * n), n)
        x, men, may = reparto(A, 7)
        assert max(men, may) <= 5 * n / 7 + 8
        assert n - men >= descartados_garantizados(n, 7)
        if n >= 200:
            peor = max(peor, max(men, may) / n)
    print(f"3000 repartos al azar con g = 7: ninguno pasa de 5n/7 + 8; peor con n >= 200: {peor:.3f} n")
    A = construida(7, 201)
    _, men, _ = reparto(A, 7)
    print(f"construida con g = 7, n = {len(A)}: menores = {men} = {men / len(A):.3f} n"
          f"  (5n/7 + 8 = {5 * len(A) / 7 + 8:.1f})")

    # 4. sustitución: con umbral 126, n/7 - 9 >= n/14, y T(n) <= 14 n con a = 1
    assert all(n / 7 - 9 >= n / 14 for n in range(126, 100_000))
    assert not (125 / 7 - 9 >= 125 / 14)
    assert all(cota(n, 7) <= 14 * n for n in range(1, 30_000))
    print("T(n) <= 14 n para todo n < 30 000 (g = 7, a = 1)")
    print(f"{'n':>12} {'g=5':>7} {'g=7':>7}   (T(n)/n con a = 1)")
    for n in [10 ** 3, 10 ** 4, 10 ** 5, 10 ** 6, 10 ** 7]:
        print(f"{n:>12,} {cota(n, 5) / n:>7.2f} {cota(n, 7) / n:>7.2f}")

    # 5. trabajo por elemento en el peor caso: ordenar un grupo de g por inserción
    for g in (5, 7):
        c = [0]
        ordenar_grupo(list(range(g, 0, -1)), c)      # al revés: el peor caso
        assert c[0] == g * (g - 1) // 2
    a5, a7 = 10 / 5 + 2, 21 / 7 + 2
    print(f"peor trabajo por elemento y nivel: g=5 -> {a5:.0f}, g=7 -> {a7:.0f}")
    print(f"árbol: g=5 -> {a5:.0f}·10 = {a5 * 10:.0f} n ; g=7 -> {a7:.0f}·7 = {a7 * 7:.0f} n")
    print(f"sustitución: g=5 -> 20·{a5:.0f} = {20 * a5:.0f} n ; g=7 -> 14·{a7:.0f} = {14 * a7:.0f} n")
    print(f"{'n':>12} {'g=5,a=4':>8} {'g=7,a=5':>8}   (T(n)/n con el peor trabajo por elemento)")
    for n in [10 ** 3, 10 ** 5, 10 ** 7]:
        print(f"{n:>12,} {cota(n, 5, 4) / n:>8.2f} {cota(n, 7, 5) / n:>8.2f}")

    # 6. medido: comparaciones por elemento
    print(f"{'n':>6} {'g=5 azar':>9} {'g=7 azar':>9} {'g=5 ord':>8} {'g=7 ord':>8}")
    medidas = {}
    for n in [1000, 4000, 16000, 64000]:
        fila = []
        for tipo in ("azar", "ordenada"):
            for g in (5, 7):
                A = random.Random(n).sample(range(10 * n), n) if tipo == "azar" else list(range(n))
                c = [0]
                assert seleccionar(A, n // 2, c, g) == sorted(A)[n // 2]
                medidas[(g, tipo, n)] = c[0] / n
        print(f"{n:>6} {medidas[(5, 'azar', n)]:>9.2f} {medidas[(7, 'azar', n)]:>9.2f} "
              f"{medidas[(5, 'ordenada', n)]:>8.2f} {medidas[(7, 'ordenada', n)]:>8.2f}")
    return medidas


def por_nivel(g, n=50_000):
    A = random.Random(1).sample(range(10 * n), n)
    niv = {}
    seleccionar(A, n // 2, [0], g, niv)
    return [niv[i] for i in sorted(niv)]


# ----------------------------------------------------------------------------
# Figuras
# ----------------------------------------------------------------------------
def fig1():
    """El conteo de la §9 con grupos de 7, sobre 61 elementos al azar."""
    rng = random.Random(4)
    A = rng.sample(range(100), 61)
    g = 7
    grupos = [sorted(A[i:i + g]) for i in range(0, len(A), g)]
    x = pivote(A, [0], g)
    completos = [G for G in grupos if len(G) == g]
    ultimo = [G for G in grupos if len(G) < g]
    completos.sort(key=lambda G: G[3])
    cols = completos + ultimo
    fig, ax = plt.subplots(figsize=(11, 6.4))
    jx = [G[(len(G) - 1) // 2] for G in cols].index(x)
    for c, G in enumerate(cols):
        med = G[(len(G) - 1) // 2]
        for r, v in enumerate(G):
            if v == x:
                col = ROJO
            elif len(G) == g and med >= x and r >= 3 and c != jx:
                col = AZUL
            elif len(G) == g and med <= x and r <= 3 and c != jx:
                col = NARANJA
            else:
                col = GRIS
            ax.add_patch(plt.Rectangle((c - 0.4, r - 0.4), 0.8, 0.8, color=col, ec="white"))
            ax.text(c, r, str(v), ha="center", va="center", fontsize=10,
                    color="white" if col != GRIS else "#333")
        if len(G) < g:
            ax.text(c, -0.95, "incompleto", ha="center", fontsize=8, color="#555")
    ax.text(jx, -0.95, "grupo de x", ha="center", fontsize=8, color=ROJO)
    ax.axhline(3, color="#444", lw=0.8, ls=":")
    ax.text(-0.5, 3, "medianas", fontsize=8, ha="right", va="center", color="#444")
    ax.set_xlim(-1.6, len(cols) - 0.2)
    ax.set_ylim(-1.3, 7)
    ax.set_aspect("equal")
    ax.axis("off")
    men, may = sum(a < x for a in A), sum(a > x for a in A)
    azules = sum(1 for c, G in enumerate(cols) if len(G) == g and c != jx and G[3] >= x) * 4
    ax.set_title(f"Grupos de 7 ordenados de abajo hacia arriba, en orden de su mediana; x = {x}\n"
                 f"azul: ≥ x sin mirar nada más ({azules} elementos, 4 por grupo); naranja: ≤ x. "
                 f"De verdad: {men} menores y {may} mayores", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_conteo_grupos_de_7.png"), dpi=130)
    plt.close(fig)


def fig2():
    """Elementos y trabajo por elemento en cada nivel del árbol, g = 5 y g = 7."""
    n = 50_000
    datos = {g: por_nivel(g, n) for g in (5, 7)}
    fig, axs = plt.subplots(1, 2, figsize=(13, 4.8))
    for g, col in ((5, VIOLETA), (7, VERDE)):
        el = [e for e, _ in datos[g]]
        r = 9 / 10 if g == 5 else 6 / 7
        axs[0].semilogy(range(len(el)), [e / n for e in el], "o-", color=col, label=f"g = {g}, medido")
        axs[0].semilogy(range(len(el)), [r ** i for i in range(len(el))], "--", color=col, alpha=.6,
                        label=f"cota ({'9/10' if g == 5 else '6/7'})^i")
        per = [c / e for e, c in datos[g]]
        axs[1].plot(range(len(per)), per, "o-", color=col, label=f"g = {g}")
        axs[1].axhline((g - 1) / 2 + 2, color=col, ls=":", alpha=.8)
        axs[1].text(len(per) - 1, (g - 1) / 2 + 2 + 0.08, f"peor caso {(g - 1) // 2 + 2}",
                    color=col, ha="right", fontsize=9)
    axs[0].set_xlabel("nivel i del árbol")
    axs[0].set_ylabel("elementos del nivel / n")
    axs[0].set_title("Cuánto decrece el árbol (n = 50 000, mediana)")
    axs[0].legend(fontsize=8)
    axs[1].set_xlabel("nivel i del árbol")
    axs[1].set_ylabel("comparaciones propias / elemento")
    axs[1].set_title("Trabajo por elemento de cada nivel")
    axs[1].set_ylim(0, 6)
    axs[1].legend(fontsize=8, loc="lower left")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_niveles_del_arbol.png"), dpi=130)
    plt.close(fig)
    for g in (5, 7):
        el = [e for e, _ in datos[g]]
        print(f"g = {g}: niveles {len(el)}, elementos/n de los niveles 0-4: "
              + " ".join(f"{e / n:.3f}" for e in el[:5])
              + f"; suma de todos los niveles / n = {sum(el) / n:.2f}")
        tot = sum(c for _, c in datos[g])
        print(f"        comparaciones/elemento en el nivel 0: {datos[g][0][1] / n:.2f}; total {tot / n:.2f} n")


def fig3(medidas):
    """La recurrencia evaluada y las comparaciones medidas."""
    ns = [10 ** k for k in range(3, 8)]
    fig, axs = plt.subplots(1, 2, figsize=(13, 4.8))
    for g, a, col in ((5, 4, VIOLETA), (7, 5, VERDE)):
        axs[0].semilogx(ns, [cota(n, g, a) / n for n in ns], "o-", color=col,
                        label=f"g = {g}, a = {a}")
        axs[0].axhline(20 * a if g == 5 else 14 * a, color=col, ls=":")
        axs[0].axhline(10 * a if g == 5 else 7 * a, color=col, ls="--", alpha=.6)
    axs[0].text(1.1e3, 80.8, "sustitución g=5: 80", color=VIOLETA, fontsize=8)
    axs[0].text(1.1e3, 70.8, "sustitución g=7: 70", color=VERDE, fontsize=8)
    axs[0].text(1.1e3, 40.8, "árbol g=5: 40", color=VIOLETA, fontsize=8)
    axs[0].text(1.1e3, 35.8 - 3.5, "árbol g=7: 35", color=VERDE, fontsize=8)
    axs[0].set_ylim(0, 90)
    axs[0].set_xlabel("n")
    axs[0].set_ylabel("T(n) / n")
    axs[0].set_title("La recurrencia de la §10 con el peor trabajo por elemento")
    axs[0].legend(fontsize=8, loc="center right")
    ms = sorted({n for (_, _, n) in medidas})
    for g, col in ((5, VIOLETA), (7, VERDE)):
        axs[1].semilogx(ms, [medidas[(g, "azar", n)] for n in ms], "o-", color=col, label=f"g = {g}, al azar")
        axs[1].semilogx(ms, [medidas[(g, "ordenada", n)] for n in ms], "s--", color=col, label=f"g = {g}, ordenada")
    axs[1].set_ylim(0, 14)
    axs[1].set_xlabel("n")
    axs[1].set_ylabel("comparaciones / n")
    axs[1].set_title("Medido con el código de la §9 (mediana)")
    axs[1].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_lineal_con_7.png"), dpi=130)
    plt.close(fig)


def fig4():
    """GIF: la entrada construida con grupos de 7, un grupo por fotograma."""
    g, grupos = 7, 9
    A = construida(g, grupos)
    x, men, may = reparto(A, g)
    cols = [sorted(A[i:i + g]) for i in range(0, len(A), g)]
    cols.sort(key=lambda G: G[3])
    fig, ax = plt.subplots(figsize=(9, 5.6))

    def frame(t):
        ax.clear()
        ax.set_xlim(-0.8, grupos - 0.2)
        ax.set_ylim(-1.6, 7.3)
        ax.set_aspect("equal")
        ax.axis("off")
        vistos = 0
        for c, G in enumerate(cols[:t + 1]):
            for r, v in enumerate(G):
                chico = v < 10 ** 6
                col = ROJO if v == x else (NARANJA if chico else AZUL)
                ax.add_patch(plt.Rectangle((c - 0.4, r - 0.4), 0.8, 0.8, color=col, ec="white"))
                ax.text(c, r, "c" if chico else "G", ha="center", va="center", color="white", fontsize=9)
                vistos += chico and v != x
        ax.set_title(f"Entrada construida, {grupos} grupos de 7: 4 grupos de 7 chicos (c) "
                     f"y 5 con 3 chicos y 4 grandes (G)\n"
                     f"chicos vistos (menores que x): {vistos}  ·  al final {men} de {len(A)} = "
                     f"{men / len(A):.3f} n; la cota 5n/7 + 8 = {5 * len(A) / 7 + 8:.1f}", fontsize=9)
        return []

    anim = FuncAnimation(fig, frame, frames=grupos, blit=False)
    anim.save(os.path.join(OUT, "fig4_peor_reparto.gif"), writer=PillowWriter(fps=1.2), dpi=80)
    plt.close(fig)
    print(f"fig4: construida con {grupos} grupos: x = {x}, menores = {men} de {len(A)}")


if __name__ == "__main__":
    medidas = comprobar()
    fig1()
    fig2()
    fig3(medidas)
    fig4()
