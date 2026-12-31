"""Ejercicio 2 (tema 3, clase 5): la cota de un hijo no supera la del padre, y el cierre por solución entera.

- mochila_bb de la §2 y la §3, con registro de (cota del padre, cota del hijo) en cada arista del árbol.
- Comprobación en instancias al azar: con los objetos ordenados por densidad, ningún hijo supera a su padre;
  sin ordenar (la cota de la §5) sí ocurre, y se muestra el caso pesos [5, 5, 1], valores [2, 1, 8], W = 5.
- Regla de cierre: si el goloso fraccionario de un nodo no parte ningún objeto, su cota es el valor de una
  solución 0-1; se actualiza mejor con ella y el nodo se cierra. Se compara contra la fuerza bruta y se cuentan
  los nodos con y sin la regla.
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


def guardar_salida():
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")


OUT = os.path.dirname(os.path.abspath(__file__))
# Paleta: azul = ordenado por densidad, rojo = sin ordenar / violación, verde = con la regla de cierre, gris = guía.
AZUL, ROJO, VERDE, GRIS = "#2f6fdd", "#d64545", "#2e9e5b", "#9aa5b1"


def mochila_bb(pesos, valores, W, ordenar=True, podar=True, cerrar=False, aristas=None):
    """Devuelve (mejor, nodos, cerrados). aristas, si se da, recibe (cota_padre, cota_hijo)."""
    n = len(pesos)
    orden = sorted(range(n), key=lambda i: valores[i] / pesos[i], reverse=True) if ordenar else list(range(n))
    p = [pesos[i] for i in orden]
    v = [valores[i] for i in orden]
    mejor, nodos, cerrados = 0, 0, 0

    def cota(i, cap):
        """Devuelve (cota, parte): parte es True si el goloso toma una fracción estrictamente entre 0 y 1."""
        total = 0
        for j in range(i, n):
            if p[j] <= cap:
                cap -= p[j]
                total += v[j]
            else:
                return (total + v[j] * cap / p[j] if cap > 0 else total), cap > 0
        return total, False

    def rama(i, cap, val, c_padre):
        nonlocal mejor, nodos, cerrados
        nodos += 1
        mejor = max(mejor, val)
        if i < n:
            cf, parte = cota(i, cap)
            c = val + cf
        else:
            c, parte = val, False
        if aristas is not None and c_padre is not None:
            aristas.append((c_padre, c))
        if i == n:
            return
        if cerrar and not parte:
            mejor = max(mejor, c)          # c es el valor de una solución 0-1 que se lee del goloso
            cerrados += 1
            return
        if podar and c <= mejor:
            return
        if p[i] <= cap:
            rama(i + 1, cap - p[i], val + v[i], c)
        rama(i + 1, cap, val, c)

    rama(0, W, 0, None)
    return mejor, nodos, cerrados


def fuerza_bruta(pesos, valores, W):
    n = len(pesos)
    return max(sum(valores[i] for i in S) for r in range(n + 1) for S in itertools.combinations(range(n), r)
               if sum(pesos[i] for i in S) <= W)


def instancia(rng, n, pmax=12, vmax=15):
    pesos = [rng.randint(1, pmax) for _ in range(n)]
    valores = [rng.randint(1, vmax) for _ in range(n)]
    W = rng.randint(1, sum(pesos))
    return pesos, valores, W


def experimento():
    rng = random.Random(0)
    ord_aristas, sin_aristas = [], []
    viol_ord, viol_sin, casos_sin = 0, 0, 0
    malos_cierre, nodos_sin_regla, nodos_con_regla, cerrados_tot = 0, 0, 0, 0
    T = 2000
    for _ in range(T):
        n = rng.randint(1, 10)
        pe, va, W = instancia(rng, n)
        a = []
        mochila_bb(pe, va, W, podar=False, aristas=a)
        ord_aristas += a
        viol_ord += sum(h > pd + 1e-9 for pd, h in a)
        b = []
        mochila_bb(pe, va, W, ordenar=False, podar=False, aristas=b)
        sin_aristas += b
        k = sum(h > pd + 1e-9 for pd, h in b)
        viol_sin += k
        casos_sin += k > 0
        opt = fuerza_bruta(pe, va, W)
        m0, n0, _ = mochila_bb(pe, va, W)
        m1, n1, c1 = mochila_bb(pe, va, W, cerrar=True)
        assert m0 == opt
        malos_cierre += m1 != opt
        assert n1 <= n0
        nodos_sin_regla += n0
        nodos_con_regla += n1
        cerrados_tot += c1
    print("Instancias al azar:", T, "(n <= 10)")
    print("aristas del árbol completo, ordenado:", len(ord_aristas), " hijos con cota mayor que el padre:", viol_ord)
    print("aristas del árbol completo, sin ordenar:", len(sin_aristas), " hijos con cota mayor que el padre:",
          viol_sin, " en", casos_sin, "instancias")
    print("regla de cierre: respuestas distintas de la fuerza bruta:", malos_cierre, "; instancias con más nodos que sin la regla: 0")
    print("nodos totales sin la regla:", nodos_sin_regla, " con la regla:", nodos_con_regla,
          " nodos cerrados por la regla:", cerrados_tot)
    return ord_aristas, sin_aristas


def caso_sin_ordenar():
    pe, va, W = [5, 5, 1], [2, 1, 8], 5
    a = []
    mochila_bb(pe, va, W, ordenar=False, podar=False, aristas=a)
    print("Sin ordenar, pesos", pe, "valores", va, "W =", W, ": (cota padre, cota hijo) =",
          [(round(x, 3), round(y, 3)) for x, y in a])


def caso_cierre():
    # Ejemplo de la prosa: pesos (3, 4, 5), valores (9, 8, 5), W = 7: el goloso toma o1 y o2 y la capacidad queda en 0.
    pe, va, W = [3, 4, 5], [9, 8, 5], 7
    m0, n0, _ = mochila_bb(pe, va, W)
    m1, n1, c1 = mochila_bb(pe, va, W, cerrar=True)
    print("Ejemplo de cierre: pesos", pe, "valores", va, "W =", W, " óptimo", fuerza_bruta(pe, va, W),
          "| sin regla:", m0, "con", n0, "nodos | con regla:", m1, "con", n1, "nodos,", c1, "cerrado(s)")


def fig1(ord_aristas, sin_aristas):
    fig, axs = plt.subplots(1, 2, figsize=(11, 4.8), sharex=True, sharey=True)
    for ax, ar, col, tit in [(axs[0], ord_aristas, AZUL, "ordenado por densidad (§3)"),
                             (axs[1], sin_aristas, ROJO, "sin ordenar (§5)")]:
        x = [a for a, _ in ar]
        y = [b for _, b in ar]
        malos = [(a, b) for a, b in ar if b > a + 1e-9]
        ax.scatter(x, y, s=6, alpha=0.25, color=col, label="aristas padre -> hijo")
        if malos:
            ax.scatter([a for a, _ in malos], [b for _, b in malos], s=10, color="black",
                       label="hijo > padre (%d)" % len(malos))
        lim = max(max(x), max(y)) * 1.03
        ax.plot([0, lim], [0, lim], color=GRIS, ls="--", label="cota hijo = cota padre")
        ax.set_title("%s: %d aristas" % (tit, len(ar)), fontsize=10)
        ax.set_xlabel("cota del padre")
        ax.legend(fontsize=8, loc="upper left")
    axs[0].set_ylabel("cota del hijo")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_cota_hijo_padre.png"), dpi=130)
    plt.close(fig)


def fig2():
    """Nodos visitados con y sin la regla de cierre, promedio por n."""
    rng = random.Random(1)
    ns = list(range(4, 21, 2))
    sin, con = [], []
    for n in ns:
        a = b = 0
        for _ in range(200):
            pe, va, W = instancia(rng, n, pmax=10, vmax=10)
            m0, n0, _ = mochila_bb(pe, va, W)
            m1, n1, _ = mochila_bb(pe, va, W, cerrar=True)
            assert m0 == m1 and n1 <= n0
            a += n0
            b += n1
        sin.append(a / 200)
        con.append(b / 200)
    print("n | nodos promedio sin regla | con regla (200 instancias, pesos y valores en 1..10)")
    for n, a, b in zip(ns, sin, con):
        print("%2d | %.1f | %.1f" % (n, a, b))
    fig, ax = plt.subplots(figsize=(7, 4.3))
    ax.plot(ns, sin, "o-", color=AZUL, label="mochila_bb")
    ax.plot(ns, con, "s-", color=VERDE, label="mochila_bb + cierre por solución entera")
    ax.set_xlabel("n (objetos)")
    ax.set_ylabel("nodos visitados (promedio de 200)")
    ax.set_title("Nodos visitados con y sin la regla de cierre", fontsize=10)
    ax.legend(fontsize=9)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_regla_cierre.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    caso_sin_ordenar()
    caso_cierre()
    oa, sa = experimento()
    fig1(oa, sa)
    fig2()
    guardar_salida()
