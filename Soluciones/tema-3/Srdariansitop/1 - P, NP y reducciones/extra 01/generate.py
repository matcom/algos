"""Ejercicio 1 (tema 3, clase 1): certificados y verificadores para clique, ciclo hamiltoniano y suma
de subconjuntos.

- Los grafos van como en el capítulo 16: vértices range(n) y aristas (u, v) con u < v. El tamaño de la
  entrada se mide con la matriz de adyacencia (n^2 bits) más k en binario.
- Cada verificador se comprueba contra la fuerza bruta: en instancias chicas al azar, la instancia es
  "sí" si y solo si algún certificado de la forma propuesta hace aceptar al verificador, y el verificador
  rechaza certificados mal formados.
- Se cuentan los bits del certificado y los pasos del verificador contra el tamaño de la entrada.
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
# Paleta: azul = clique, naranja = ciclo hamiltoniano, verde = suma de subconjuntos, gris = referencias.
AZUL, NARANJA, VERDE, GRIS, ROJO = "#2f6fdd", "#e08a1e", "#2e9e5b", "#9aa5b1", "#d64545"


def bits(x):
    return max(1, int(x).bit_length())


def grafo_al_azar(n, p, rng):
    return [(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < p]


def matriz(n, aristas):
    M = [[False] * n for _ in range(n)]
    for u, v in aristas:
        M[u][v] = M[v][u] = True
    return M


# ---------------------------------------------------------------- clique
def verifica_clique(n, aristas, k, S, pasos):
    """S: lista de vértices. Acepta si son |S| >= k vértices distintos de 0..n-1, adyacentes dos a dos."""
    M = matriz(n, aristas)
    pasos[0] += n * n
    if len(S) < k or len(S) > n:
        return False
    visto = [False] * n
    for v in S:
        pasos[0] += 1
        if not (0 <= v < n) or visto[v]:
            return False
        visto[v] = True
    for i in range(len(S)):
        for j in range(i + 1, len(S)):
            pasos[0] += 1
            if not M[S[i]][S[j]]:
                return False
    return True


def clique_bruta(n, aristas, k):
    M = matriz(n, aristas)
    if k <= 0:
        return True
    return any(all(M[a][b] for a, b in itertools.combinations(S, 2))
               for S in itertools.combinations(range(n), k))


# ---------------------------------------------------------------- ciclo hamiltoniano
def verifica_ciclo(n, aristas, orden, pasos):
    """orden: los n vértices en el orden del ciclo. Pide n >= 3, una permutación, y aristas entre
    vecinos consecutivos y entre el último y el primero."""
    M = matriz(n, aristas)
    pasos[0] += n * n
    if n < 3 or len(orden) != n:
        return False
    visto = [False] * n
    for v in orden:
        pasos[0] += 1
        if not (0 <= v < n) or visto[v]:
            return False
        visto[v] = True
    for i in range(n):
        pasos[0] += 1
        if not M[orden[i]][orden[(i + 1) % n]]:
            return False
    return True


def ciclo_bruta(n, aristas):
    if n < 3:
        return False
    M = matriz(n, aristas)
    for resto in itertools.permutations(range(1, n)):
        orden = (0,) + resto
        if all(M[orden[i]][orden[(i + 1) % n]] for i in range(n)):
            return True
    return False


# ---------------------------------------------------------------- suma de subconjuntos
def verifica_suma(a, T, x, pasos):
    """x: vector de n bits. Suma los a_i elegidos; cuenta los pasos de bit de cada suma."""
    if len(x) != len(a) or any(b not in (0, 1) for b in x):
        return False
    s = 0
    for ai, b in zip(a, x):
        if b:
            pasos[0] += max(bits(s), bits(ai)) + 1
            s += ai
    pasos[0] += max(bits(s), bits(T))
    return s == T


def suma_bruta(a, T):
    return any(sum(ai for ai, b in zip(a, x) if b) == T for x in itertools.product((0, 1), repeat=len(a)))


# ---------------------------------------------------------------- figuras
def fig1(medidas):
    fig, axs = plt.subplots(1, 2, figsize=(10.4, 3.9))
    for nombre, c, mk in (("clique", AZUL, "o"), ("ciclo hamiltoniano", NARANJA, "s"), ("suma de subconjuntos", VERDE, "^")):
        xs = [m[0] for m in medidas[nombre]]
        axs[0].loglog(xs, [m[1] for m in medidas[nombre]], mk, color=c, label=nombre, alpha=.6, ms=4)
        axs[1].loglog(xs, [m[2] for m in medidas[nombre]], mk, color=c, label=nombre, alpha=.6, ms=4)
    todos = [m[0] for v in medidas.values() for m in v]
    xs = [min(todos), max(todos)]
    axs[0].loglog(xs, xs, "--", color=GRIS, label="|x|")
    axs[1].loglog(xs, xs, "--", color=GRIS, label="|x|")
    axs[1].loglog(xs, [x * x for x in xs], ":", color=ROJO, label="|x|²")
    axs[0].set_xlabel("tamaño de la entrada |x| (bits)"); axs[0].set_ylabel("bits del certificado")
    axs[1].set_xlabel("tamaño de la entrada |x| (bits)"); axs[1].set_ylabel("pasos del verificador")
    axs[0].set_title("Certificados: nunca más largos que la entrada", fontsize=10)
    axs[1].set_title("Verificadores: cota |x|², medido del orden de |x|", fontsize=10)
    for ax in axs:
        ax.legend(fontsize=7); ax.grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_tamanos.png"), dpi=130)
    plt.close(fig)


def fig2():
    fig, axs = plt.subplots(1, 3, figsize=(11, 3.6))
    # clique: K4 dentro de un grafo de 6 vértices
    n = 6
    ar = [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3), (3, 4), (4, 5), (2, 5)]
    pos = {v: (math.cos(2 * math.pi * v / n), math.sin(2 * math.pi * v / n)) for v in range(n)}
    S = [0, 1, 2, 3]
    for u, v in ar:
        c = AZUL if u in S and v in S else GRIS
        axs[0].plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]], color=c, lw=2.5 if c == AZUL else 1.2)
    for v in range(n):
        axs[0].scatter(*pos[v], s=350, color=AZUL if v in S else "white", ec=AZUL, zorder=3)
        axs[0].text(*pos[v], str(v), ha="center", va="center", color="white" if v in S else "black", zorder=4)
    axs[0].set_title("clique, k = 4\ncertificado: S = (0, 1, 2, 3)", fontsize=9)
    # ciclo
    n = 6
    ar = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (0, 5), (0, 3), (1, 4)]
    orden = [0, 3, 2, 1, 4, 5]
    ciclo = {tuple(sorted((orden[i], orden[(i + 1) % n]))) for i in range(n)}
    pos = {v: (math.cos(2 * math.pi * v / n), math.sin(2 * math.pi * v / n)) for v in range(n)}
    for u, v in ar:
        c = NARANJA if (u, v) in ciclo else GRIS
        axs[1].plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]], color=c, lw=2.5 if c == NARANJA else 1.2)
    for v in range(n):
        axs[1].scatter(*pos[v], s=350, color=NARANJA, zorder=3)
        axs[1].text(*pos[v], str(v), ha="center", va="center", color="white", zorder=4)
    axs[1].set_title(f"ciclo hamiltoniano\ncertificado: {tuple(orden)}", fontsize=9)
    # suma
    a, T = [3, 34, 4, 12, 5, 2], 9
    x = [0, 0, 1, 0, 1, 0]
    axs[2].bar(range(len(a)), a, color=[VERDE if b else GRIS for b in x])
    for i, (ai, b) in enumerate(zip(a, x)):
        axs[2].text(i, ai + 0.8, str(ai), ha="center", fontsize=9)
    axs[2].set_xticks(range(len(a))); axs[2].set_xticklabels([f"x{i + 1}={b}" for i, b in enumerate(x)], fontsize=8)
    axs[2].set_title(f"suma de subconjuntos, T = {T}\ncertificado: x = {''.join(map(str, x))} (4 + 5 = 9)", fontsize=9)
    for ax in axs[:2]:
        ax.axis("equal"); ax.axis("off")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_tres_certificados.png"), dpi=130)
    plt.close(fig)
    return a, T, x


if __name__ == "__main__":
    rng = random.Random(0)
    # ejemplos de la figura
    a, T, x = fig2()
    p = [0]
    print(f"ejemplo clique (K4 en un grafo de 6): acepta {verifica_clique(6, [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3), (3, 4), (4, 5), (2, 5)], 4, [0, 1, 2, 3], p)}")
    p = [0]
    print(f"ejemplo ciclo: acepta {verifica_ciclo(6, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (0, 5), (0, 3), (1, 4)], [0, 3, 2, 1, 4, 5], p)}")
    p = [0]
    print(f"ejemplo suma a = {a}, T = {T}, x = {x}: acepta {verifica_suma(a, T, x, p)}")
    # contra fuerza bruta
    dif = {"clique": 0, "ciclo": 0, "suma": 0}
    tot = {"clique": 0, "ciclo": 0, "suma": 0}
    malformados = 0
    for _ in range(1500):
        n = rng.randint(1, 7)
        ar = grafo_al_azar(n, rng.choice([0.3, 0.5, 0.8]), rng)
        k = rng.randint(0, n + 1)
        alguno = any(verifica_clique(n, ar, k, list(S), [0]) for r in range(k, n + 1)
                     for S in itertools.combinations(range(n), r)) if k <= n else False
        dif["clique"] += alguno != clique_bruta(n, ar, k) if k <= n else 0
        tot["clique"] += 1
        alguno = any(verifica_ciclo(n, ar, list(o), [0]) for o in itertools.permutations(range(n)))
        dif["ciclo"] += alguno != ciclo_bruta(n, ar)
        tot["ciclo"] += 1
        # certificados mal formados: repetidos o fuera de rango
        malformados += verifica_clique(n, ar, 1, [0, 0], [0]) or verifica_ciclo(n, ar, [0] * n, [0]) \
            or verifica_clique(n, ar, 1, [n], [0])
    for _ in range(1500):
        nn = rng.randint(1, 10)
        a = [rng.randint(1, 30) for _ in range(nn)]
        T = rng.randint(1, sum(a) + 3)
        alguno = any(verifica_suma(a, T, list(x), [0]) for x in itertools.product((0, 1), repeat=nn))
        dif["suma"] += alguno != suma_bruta(a, T)
        tot["suma"] += 1
        malformados += verifica_suma(a, T, [2] * nn, [0]) or verifica_suma(a, T, [1] * (nn + 1), [0])
    print(f"verificador contra fuerza bruta: diferencias {dif} en {tot} instancias; "
          f"certificados mal formados aceptados: {malformados}")
    # tamaños
    medidas = {"clique": [], "ciclo hamiltoniano": [], "suma de subconjuntos": []}
    for n in (5, 10, 20, 40, 80, 160):
        for _ in range(5):
            ar = grafo_al_azar(n, 0.5, rng)
            k = n // 2
            tam = n * n + bits(k)
            S = list(range(k))
            pc = [0]
            verifica_clique(n, ar, k, S, pc)
            medidas["clique"].append((tam, k * bits(n - 1), pc[0]))
            orden = list(range(n))
            rng.shuffle(orden)
            pc = [0]
            verifica_ciclo(n, ar, orden, pc)
            medidas["ciclo hamiltoniano"].append((n * n, n * bits(n - 1), pc[0]))
            # el peor caso de pasos del verificador de ciclo: un certificado que sí es ciclo
            ar2 = sorted(set(ar) | {tuple(sorted((orden[i], orden[(i + 1) % n]))) for i in range(n)})
            pc = [0]
            assert verifica_ciclo(n, ar2, orden, pc)
            medidas["ciclo hamiltoniano"].append((n * n, n * bits(n - 1), pc[0]))
    for nn in (5, 10, 20, 40, 80, 160):
        for L in (8, 32, 128):
            a = [rng.randrange(1, 2 ** L) for _ in range(nn)]
            x = [rng.randint(0, 1) for _ in range(nn)]
            T = sum(ai for ai, b in zip(a, x) if b) or 1
            tam = sum(bits(ai) for ai in a) + bits(T)
            pc = [0]
            verifica_suma(a, T, x, pc)
            medidas["suma de subconjuntos"].append((tam, nn, pc[0]))
    for nombre, ms in medidas.items():
        peor_cert = max(m[1] / m[0] for m in ms)
        peor_t = max(m[2] / m[0] for m in ms)
        print(f"{nombre}: máximo bits del certificado / |x| = {peor_cert:.3f}; máximo pasos / |x| = {peor_t:.3f} "
              f"(en {len(ms)} instancias, |x| hasta {max(m[0] for m in ms)} bits)")
    fig1(medidas)
    guardar_salida()
