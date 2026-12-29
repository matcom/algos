"""Ejercicio 3 (tema 3, clase 1): la transitividad de <=p.

- Compone f = Teorema 4 (CONJUNTO-INDEPENDIENTE -> CLIQUE, (G, k) -> (Ḡ, k)) con g = la reducción del
  ejercicio 2 (CLIQUE -> VERTEX-COVER, (G, k) -> (Ḡ, n - k)), y comprueba en todos los grafos con n <= 5
  y todo k que g(f(x)) es exactamente la reducción del Teorema 6, (G, n - k), y que conserva la respuesta.
- Cuenta los pasos con la matriz de adyacencia: el costo de g se paga sobre |f(x)|, no sobre |x|.
- El paso que se salta: la salida de una máquina de tiempo p(|x|) mide a lo sumo p(|x|). Con la duplicación
  d(x) = xx (tiempo lineal), componer una cantidad fija de veces es polinomial, y componer |x| veces no.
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
# Paleta: azul = f, naranja = g, verde = la composición, rojo = cotas, gris = referencias.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"


def complemento(n, aristas, pasos):
    M = [[False] * n for _ in range(n)]
    for u, v in aristas:
        M[u][v] = M[v][u] = True
        pasos[0] += 1
    salida = []
    for u in range(n):
        for v in range(u + 1, n):
            pasos[0] += 1
            if not M[u][v]:
                salida.append((u, v))
    return salida


def f_indep_a_clique(n, aristas, k, pasos):          # Teorema 4
    return n, complemento(n, aristas, pasos), k


NO_FIJA = (2, [(0, 1)], 0)


def g_clique_a_cover(n, aristas, k, pasos):          # ejercicio 2
    if k > n:
        return NO_FIJA
    return n, complemento(n, aristas, pasos), n - k


def teorema6(n, aristas, k):
    if k > n:
        return NO_FIJA
    return n, sorted(tuple(sorted(e)) for e in aristas), n - k


def independiente(n, aristas, k):
    if k <= 0:
        return True
    E = {frozenset(e) for e in aristas}
    return k <= n and any(all(frozenset(p) not in E for p in itertools.combinations(S, 2))
                          for S in itertools.combinations(range(n), k))


def cover(n, aristas, k):
    if k < 0:
        return False
    return any(all(u in C or v in C for u, v in aristas)
               for r in range(min(k, n) + 1) for C in map(set, itertools.combinations(range(n), r)))


def tam(n, M, k):
    """Bits de la instancia con la matriz de adyacencia: n^2 bits más k en binario."""
    return n * n + max(1, abs(k).bit_length())


def complemento_matriz(n, M, pasos):
    """Lee cada casilla y escribe la del complemento: un paso por lectura y uno por escritura."""
    C = [[False] * n for _ in range(n)]
    for u in range(n):
        for v in range(n):
            pasos[0] += 2
            C[u][v] = (u != v) and not M[u][v]
    return C


def f_matriz(n, M, k, pasos):
    return n, complemento_matriz(n, M, pasos), k


def g_matriz(n, M, k, pasos):
    if k > n:
        pasos[0] += 4
        return 2, [[False, True], [True, False]], 0
    return n, complemento_matriz(n, M, pasos), n - k


def fig1(datos):
    fig, ax = plt.subplots(figsize=(7.6, 4))
    xs = [d[0] for d in datos]
    ax.loglog(xs, [d[1] for d in datos], "o", color=AZUL, mfc="none", mew=1.5, label="pasos de f sobre x (coinciden con los de g)", ms=10)
    ax.loglog(xs, [d[2] for d in datos], "s", color=NARANJA, label="pasos de g sobre f(x)", ms=4)
    ax.loglog(xs, [d[3] for d in datos], "^", color=GRIS, label="|f(x)| (bits)", ms=4)
    ax.set_xlabel("|x| (bits)"); ax.set_ylabel("pasos o bits")
    ax.set_title("g se paga sobre |f(x)|, que es a lo sumo el tiempo de f", fontsize=10)
    ax.legend(fontsize=8); ax.grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_costo_de_la_composicion.png"), dpi=130)
    plt.close(fig)


def fig2(n0, js, largos):
    fig, ax = plt.subplots(figsize=(7.6, 3.8))
    ax.semilogy(js, largos, "o-", color=VERDE, label=f"|d^(j)(x)| con |x| = {n0}")
    ax.semilogy(js, [n0 * (j + 1) ** 2 for j in js], "--", color=ROJO, label="un polinomio cualquiera: |x|·(j+1)²")
    ax.axvline(3, color=GRIS, ls=":")
    ax.text(3.1, largos[0] * 3, "j fijo: 2^j es una constante", fontsize=8)
    ax.set_xlabel("j = número de reducciones compuestas"); ax.set_ylabel("largo de la salida")
    ax.set_title("Componer d(x) = xx: polinomial para j fijo, exponencial si j crece con |x|", fontsize=10)
    ax.legend(fontsize=8); ax.grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_cadenas_largas.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    rng = random.Random(0)
    iguales, fallos, total = 0, 0, 0
    for n in range(0, 6):
        pares = list(itertools.combinations(range(n), 2))
        for mascara in range(1 << len(pares)):
            E = [pares[i] for i in range(len(pares)) if mascara >> i & 1]
            for k in range(-1, n + 3):
                p = [0]
                y = f_indep_a_clique(n, E, k, p)
                z = g_clique_a_cover(*y, p)
                total += 1
                iguales += (z[0], sorted(z[1]), z[2]) == teorema6(n, E, k)
                fallos += independiente(n, E, k) != cover(*z)
    print(f"g(f(G, k)) contra el Teorema 6 en todos los grafos con n <= 5 y k de -1 a n+2: "
          f"{iguales} de {total} iguales; respuesta cambiada en {fallos}")
    datos = []
    for n in (4, 8, 16, 32, 64, 128, 256):
        for p_arista in (0.1, 0.5, 0.9):
            M = [[False] * n for _ in range(n)]
            for u in range(n):
                for v in range(u + 1, n):
                    if rng.random() < p_arista:
                        M[u][v] = M[v][u] = True
            k = n // 3
            pf = [0]
            y = f_matriz(n, M, k, pf)
            pg = [0]
            g_matriz(*y, pg)
            datos.append((tam(n, M, k), pf[0], pg[0], tam(*y), n))
    print(f"con la matriz de adyacencia: |f(x)| / pasos de f, máximo {max(d[3] / d[1] for d in datos):.3f}; "
          f"pasos de g / |f(x)|, máximo {max(d[2] / d[3] for d in datos):.3f}; "
          f"pasos de g∘f / |x|, máximo {max((d[1] + d[2]) / d[0] for d in datos):.3f}")
    for d in datos[-1:]:
        print(f"    n = {d[4]}: |x| = {d[0]} bits, pasos de f {d[1]}, |f(x)| = {d[3]} bits, pasos de g {d[2]}")
    # cadenas largas: d(x) = xx
    n0 = 8
    js = list(range(0, 21))
    largos = [n0 * 2 ** j for j in js]
    print(f"duplicar: |d^(j)(x)| = |x|·2^j; con |x| = {n0}: j = 3 da {largos[3]}, j = |x| = {n0} da {largos[n0]}, "
          f"j = 20 da {largos[20]}")
    fig1(datos)
    fig2(n0, js, largos)
    guardar_salida()
