"""Ejercicio 6 (tema 2, clase 11): tareas con duraciones y plazos.

- (a) El oráculo: ordenar por plazo (el plazo más cercano del capítulo 9) y ver si todas llegan a
  tiempo. Se compara con probar todos los órdenes.
- (b) La instancia de tres tareas donde falla (I3), comprobada recorriendo todos los subconjuntos.
- (c) Los pesos del Teorema 2 del capítulo 10 y el goloso por peso sobre ellos.
- (d) Con duraciones iguales: comprobación exhaustiva de (I3) en instancias al azar, y la equivalencia
  con tareas unitarias de plazos floor(d / t).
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
# Paleta: azul = a tiempo, rojo = tarde, naranja = goloso, verde = óptimo, gris = referencias.
AZUL, ROJO, NARANJA, VERDE, GRIS = "#2f6fdd", "#d64545", "#e08a1e", "#2e9e5b", "#9aa5b1"


def factible(S, t, d):
    """Oráculo de (a): plazo más cercano y comprobar que cada tarea termina a tiempo."""
    fin = 0
    for i in sorted(S, key=lambda i: d[i]):
        fin += t[i]
        if fin > d[i]:
            return False
    return True


def factible_bruta(S, t, d):
    for orden in itertools.permutations(S):
        fin, ok = 0, True
        for i in orden:
            fin += t[i]
            ok &= fin <= d[i]
        if ok:
            return True
    return False


def familia(n, t, d):
    return [frozenset(S) for r in range(n + 1) for S in itertools.combinations(range(n), r) if factible(S, t, d)]


def falla_I3(F):
    """Devuelve un par (A, B) con |A| < |B| que no se puede extender, o None."""
    Fs = set(F)
    for A in F:
        for B in F:
            if len(A) < len(B) and not any(A | {e} in Fs for e in B - A):
                return A, B
    return None


def goloso(n, w, t, d):
    S = []
    for e in sorted(range(n), key=lambda i: -w[i]):
        if factible(S + [e], t, d):
            S.append(e)
    return S


def gantt(ax, S, t, d, nombres, titulo):
    fin = 0
    por_plazo = {}
    for i in S:
        por_plazo.setdefault(d[i], []).append(nombres[i])
    for x, ns in por_plazo.items():
        ax.text(x, 0.5, "d(" + ")=d(".join(sorted(ns)) + ")", ha="center", fontsize=7, color="#333333")
    for k, i in enumerate(sorted(S, key=lambda i: d[i])):
        ini, fin = fin, fin + t[i]
        ok = fin <= d[i]
        ax.barh(0, t[i], left=ini, height=0.5, color=AZUL if ok else ROJO, ec="white")
        ax.text(ini + t[i] / 2, 0, nombres[i], ha="center", va="center", color="white", weight="bold")
        ax.plot([d[i], d[i]], [0.3, 0.45], color=AZUL if ok else ROJO, lw=2)
    ax.set_xlim(0, 3.6); ax.set_ylim(-0.5, 0.75); ax.set_yticks([])
    ax.set_xticks(range(4)); ax.grid(alpha=.3, axis="x")
    ax.set_title(titulo, fontsize=9)


def fig1(t, d, nombres, w, g, opt):
    fig, axs = plt.subplots(2, 2, figsize=(9.2, 4.6))
    gantt(axs[0][0], [1, 2], t, d, nombres, "B = {b, c}: factible")
    gantt(axs[0][1], [0], t, d, nombres, "A = {a}: factible")
    gantt(axs[1][0], [0, 1], t, d, nombres, "A ∪ {b}: b llega tarde (rojo)")
    gantt(axs[1][1], [0, 2], t, d, nombres, "A ∪ {c}: c llega tarde (rojo)")
    texto = (f"a: t=2, d=2 · b: t=1, d=1 · c: t=1, d=2.   Pesos del Teorema 2: w = ({', '.join(map(str, w))}): "
             f"el goloso toma {{{', '.join(nombres[i] for i in g)}}} (peso {sum(w[i] for i in g)}), "
             f"el óptimo {{{', '.join(nombres[i] for i in opt)}}} (peso {sum(w[i] for i in opt)})")
    fig.suptitle("(b) |A| < |B| y ninguna tarea de B cabe con A: (I3) falla\n" + texto, fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_tres_tareas.png"), dpi=130)
    plt.close(fig)


def fig2(resultados):
    fig, ax = plt.subplots(figsize=(7.6, 3.6))
    nombres = list(resultados)
    vals = [resultados[k][0] / resultados[k][1] for k in nombres]
    ax.bar(range(len(nombres)), vals, color=[VERDE if v == 0 else ROJO for v in vals])
    for i, k in enumerate(nombres):
        ax.text(i, vals[i] + 0.02 * max(vals), f"{resultados[k][0]} de {resultados[k][1]}", ha="center", fontsize=8)
    ax.set_ylim(0, 1.15 * max(vals))
    ax.set_xticks(range(len(nombres))); ax.set_xticklabels(nombres, fontsize=8)
    ax.set_ylabel("fracción que no es matroide")
    ax.set_title("(d) Con duraciones iguales, los conjuntos factibles son siempre un matroide", fontsize=10)
    ax.grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_duraciones_iguales.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    rng = random.Random(0)
    # (a) el oráculo contra todos los órdenes
    dif, total = 0, 0
    for _ in range(3000):
        n = rng.randint(0, 6)
        t = [rng.randint(1, 4) for _ in range(n)]
        d = [rng.randint(1, 12) for _ in range(n)]
        S = list(range(n))
        total += 1
        dif += factible(S, t, d) != factible_bruta(S, t, d)
    print(f"(a) oráculo por plazo más cercano contra todos los órdenes: {dif} diferencias en {total} conjuntos al azar")
    # (b)
    nombres = ["a", "b", "c"]
    t, d = [2, 1, 1], [2, 1, 2]
    F = familia(3, t, d)
    print(f"(b) t = {t}, d = {d}: factibles {[sorted(nombres[i] for i in S) for S in F]}")
    A, B = falla_I3(F)
    print(f"    (I3) falla con A = {sorted(nombres[i] for i in A)}, B = {sorted(nombres[i] for i in B)}")
    # ¿hace falta tres tareas? con dos, (I3) nunca falla
    malos2 = 0
    for t2 in itertools.product(range(1, 5), repeat=2):
        for d2 in itertools.product(range(1, 9), repeat=2):
            malos2 += falla_I3(familia(2, list(t2), list(d2))) is not None
    print(f"    con dos tareas (t en 1..4, d en 1..8) (I3) falla en {malos2} instancias")
    # (c) pesos del Teorema 2
    w = [len(A) + 2 if i in A else (len(A) + 1 if i in B else 0) for i in range(3)]
    g = goloso(3, w, t, d)
    opt = max(F, key=lambda S: sum(w[i] for i in S))
    print(f"(c) pesos w = {w}: el goloso toma {[nombres[i] for i in g]}, peso {sum(w[i] for i in g)}; "
          f"óptimo {sorted(nombres[i] for i in opt)}, peso {sum(w[i] for i in opt)}")
    fig1(t, d, nombres, w, g, sorted(opt))
    # (d)
    resultados = {}
    for etiqueta, iguales in (("duraciones al azar", False), ("duraciones iguales", True)):
        malos, tot = 0, 0
        for _ in range(1500):
            n = rng.randint(2, 6)
            if iguales:
                tt = [rng.randint(1, 4)] * n
            else:
                tt = [rng.randint(1, 4) for _ in range(n)]
            dd = [rng.randint(1, 14) for _ in range(n)]
            tot += 1
            malos += falla_I3(familia(n, tt, dd)) is not None
        resultados[etiqueta] = (malos, tot)
        print(f"(d) {etiqueta}: (I3) falla en {malos} de {tot} instancias al azar (2 a 6 tareas)")
    # la equivalencia con tareas unitarias de plazo floor(d / t)
    dif = 0
    for _ in range(3000):
        n = rng.randint(0, 7)
        tt = rng.randint(1, 4)
        dd = [rng.randint(0, 20) for _ in range(n)]
        S = [i for i in range(n) if rng.random() < 0.6]
        unit = all(sum(1 for i in S if dd[i] // tt <= k) <= k for k in range(0, 21))     # Lema 3 del capítulo 10
        dif += factible(S, [tt] * n, dd) != unit
    print(f"    factible con t igual <=> N_k(S) <= k para los plazos floor(d/t): {dif} diferencias en 3000")
    fig2(resultados)
    guardar_salida()
