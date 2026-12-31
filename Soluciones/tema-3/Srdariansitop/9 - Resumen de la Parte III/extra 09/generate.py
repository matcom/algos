"""Ejercicio 9 (tema 3, clase 9): decidir 3-SAT con a_independiente (cap. 18, §2) + independiente_max (cap. 20, §10).

- phi es satisfacible si y solo si alfa(G_phi) >= m (teorema 1 del capítulo 18).
- Fórmulas al azar con n de 3 a 6 y m = 2n, 4n; se cuentan las llamadas a rec y se comparan con 2^n y con
  la cota 2 alfa^(3m) del teorema 7 del capítulo 20 (alfa raíz de x^4 = x^3 + 1). La respuesta se comprueba
  contra la fuerza bruta sobre la fórmula.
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


def guardar_salida():
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")


OUT = os.path.dirname(os.path.abspath(__file__))
# Paleta: azul = m = 2n, naranja = m = 4n, gris = 2^n (fuerza bruta), negro punteado = cota 2 alfa^(3m).
AZUL, NARANJA, GRIS = "#2f6fdd", "#e08a1e", "#9aa5b1"


def a_independiente(phi):  # capítulo 18, §2
    V = [(j, i) for j in range(len(phi)) for i in range(3)]
    E = [(u, v) for u, v in itertools.combinations(V, 2) if u[0] == v[0] or phi[u[0]][u[1]] == -phi[v[0]][v[1]]]
    return V, E, len(phi)


def independiente_max(n, aristas):  # capítulo 20, §10
    vec = [0] * n
    for a, b in aristas:
        vec[a] |= 1 << b
        vec[b] |= 1 << a
    llamadas = 0

    def caminos_y_ciclos(S, g):
        total, vistos = 0, 0
        for x in range(n):
            if S >> x & 1 and not vistos >> x & 1:
                comp, pila = 0, [x]
                vistos |= 1 << x
                while pila:
                    y = pila.pop()
                    comp |= 1 << y
                    r = vec[y] & S & ~vistos
                    while r:
                        z = (r & -r).bit_length() - 1
                        r &= r - 1
                        vistos |= 1 << z
                        pila.append(z)
                c = bin(comp).count("1")
                e = sum(g[y] for y in range(n) if comp >> y & 1) // 2
                total += c // 2 if e == c else (c + 1) // 2
        return total

    def rec(S):
        nonlocal llamadas
        llamadas += 1
        if not S:
            return 0
        g = {x: bin(vec[x] & S).count("1") for x in range(n) if S >> x & 1}
        v = max(g, key=lambda x: g[x])
        if g[v] <= 2:
            return caminos_y_ciclos(S, g)
        sin_v = rec(S & ~(1 << v))
        con_v = 1 + rec(S & ~(1 << v) & ~vec[v])
        return max(sin_v, con_v)

    return rec((1 << n) - 1), llamadas


def cumple(phi, a):  # capítulo 18, §3
    return all(any(a[abs(l)] == (l > 0) for l in c) for c in phi)


def satisfacible(phi, n):
    for bits in itertools.product([False, True], repeat=n):
        if cumple(phi, dict(enumerate(bits, 1))):
            return True
    return False


def formula_al_azar(rng, n, m):
    return [[x * rng.choice((1, -1)) for x in rng.sample(range(1, n + 1), 3)] for _ in range(m)]


if __name__ == "__main__":
    alfa = 1.5
    for _ in range(60):
        alfa -= (alfa ** 4 - alfa ** 3 - 1) / (4 * alfa ** 3 - 3 * alfa ** 2)
    print("alfa = %.6f" % alfa)
    rng = random.Random(9)
    filas = []
    malos = 0
    for factor in [2, 4]:
        for n in range(3, 7):
            m = factor * n
            llam, sats, aristas = [], 0, []
            for _ in range(8):
                phi = formula_al_azar(rng, n, m)
                V, E, k = a_independiente(phi)
                idx = {v: i for i, v in enumerate(V)}
                a_max, c = independiente_max(len(V), [(idx[u], idx[v]) for u, v in E])
                resp = a_max >= k
                malos += resp != satisfacible(phi, n)
                sats += resp
                llam.append(c)
                aristas.append(len(E))
            N = 3 * m
            media = sum(llam) / len(llam)
            filas.append((factor, n, m, N, media, max(llam), 2 ** n, 2 * alfa ** N))
            print("m = %dn, n = %d, m = %2d: grafo de N = 3m = %2d vértices y %.0f aristas de media; llamadas a rec: "
                  "media %.0f, máx. %d; 2^n = %d; cota 2 alfa^(3m) = %.3g; satisfacibles %d/8" % (
                      factor, n, m, N, sum(aristas) / 8, media, max(llam), 2 ** n, 2 * alfa ** N, sats))
    print("respuestas distintas de la fuerza bruta: %d" % malos)
    for factor in [2, 4]:
        rs = [f[4] / f[6] for f in filas if f[0] == factor]
        print("m = %dn: llamadas medias / 2^n entre %.1f y %.1f; base de la cota en n: alfa^(3c) = %.2f" % (
            factor, min(rs), max(rs), alfa ** (3 * factor)))
    print("alfa^3 = %.4f" % alfa ** 3)

    fig, ax = plt.subplots(figsize=(7, 4.4))
    for factor, color in [(2, AZUL), (4, NARANJA)]:
        fs = [f for f in filas if f[0] == factor]
        ns = [f[1] for f in fs]
        ax.semilogy(ns, [f[4] for f in fs], "o-", color=color, label="llamadas a rec, m = %dn (media)" % factor)
        ax.semilogy(ns, [f[7] for f in fs], ":", color=color, label="cota 2α^(3m), m = %dn" % factor)
    ns = list(range(3, 7))
    ax.semilogy(ns, [2 ** n for n in ns], "s-", color=GRIS, label="2^n (fuerza bruta sobre la fórmula)")
    ax.set_xlabel("variables n")
    ax.set_ylabel("operaciones")
    ax.set_title("3-SAT por conjunto independiente: más llamadas que 2^n", fontsize=10)
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_llamadas.png"), dpi=130)
    plt.close(fig)
    guardar_salida()
