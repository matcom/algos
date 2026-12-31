"""Ejercicio 5 (tema 3, clase 4): la reducción de la §8 es parsimoniosa.

- Holguras {1, 2}, meta 4: cuántos subconjuntos suman T contra cuántas asignaciones cumplen la fórmula.
- Holguras {1, 1}, meta 3: el conteo predicho es Σ_α 2^(cláusulas con exactamente 2 literales verdaderos).
- También se comprueba que con {1, 1} y meta 3 la reducción sigue siendo correcta (como decisión).
"""
import builtins
import itertools
import os
import random
from collections import Counter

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
# Paleta: azul = holguras {1, 2} y meta 4, naranja = holguras {1, 1} y meta 3, gris = diagonal.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"


def a_suma(clausulas, n, holguras=(1, 2), meta=4, base=10):
    k = len(clausulas)
    nums = []
    for i in range(1, n + 1):
        for signo in (1, -1):
            d = [0] * (n + k)
            d[i - 1] = 1
            for j, c in enumerate(clausulas):
                if signo * i in c:
                    d[n + j] = 1
            nums.append(d)
    for j in range(k):
        for h in holguras:
            d = [0] * (n + k)
            d[n + j] = h
            nums.append(d)
    T = [1] * n + [meta] * k
    val = lambda d: int("".join(map(str, d)), base)
    return [val(d) for d in nums], val(T)


def cuenta(vals, T):
    m = len(vals) // 2
    A, B = vals[:m], vals[m:]
    izq = Counter(sum(A[i] for i in range(len(A)) if mask >> i & 1) for mask in range(1 << len(A)))
    return sum(izq[T - sum(B[i] for i in range(len(B)) if mask >> i & 1)] for mask in range(1 << len(B)))


def modelos(n, cls):
    res = []
    for bits in itertools.product((False, True), repeat=n):
        if all(any(bits[abs(l) - 1] == (l > 0) for l in c) for c in cls):
            res.append(bits)
    return res


def fig1(p1, p2):
    fig, axs = plt.subplots(1, 2, figsize=(10, 4))
    for ax, pts, col, tit in ((axs[0], p1, AZUL, "holguras {1, 2}, meta 4"),
                              (axs[1], p2, NARANJA, "holguras {1, 1}, meta 3")):
        c = Counter(pts)
        for (x, y), w in c.items():
            ax.scatter([x], [y], s=15 + 6 * w, color=col, alpha=.7, edgecolor="black")
        m = max(max(p) for p in pts)
        ax.plot([0, m], [0, m], "--", color=GRIS)
        ax.set_xlabel("asignaciones que cumplen"); ax.set_ylabel("subconjuntos que suman T")
        ax.set_title(tit, fontsize=10); ax.grid(alpha=.3)
    fig.suptitle("Con {1, 2} y meta 4 todos los puntos están en la diagonal; con {1, 1} y meta 3, no", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_conteos.png"), dpi=130)
    plt.close(fig)


def fig2():
    fig, ax = plt.subplots(figsize=(7.6, 3.4))
    ts = [0, 1, 2, 3]
    w = .38
    ax.bar([t - w / 2 for t in ts], [0, 1, 1, 1], w, color=AZUL, label="{1, 2}, meta 4: completa 4 − t")
    ax.bar([t + w / 2 for t in ts], [0, 1, 2, 1], w, color=NARANJA, label="{1, 1}, meta 3: completa 3 − t")
    ax.set_xticks(ts); ax.set_xlabel("literales verdaderos t en la cláusula")
    ax.set_ylabel("formas de elegir las holguras")
    ax.set_yticks([0, 1, 2])
    ax.set_title("t = 2 con {1, 1}: falta 1, y hay dos holguras de 1 para ponerlo", fontsize=10)
    ax.legend(fontsize=8); ax.grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_holguras.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    # cuántas formas hay de completar cada t
    for hol, meta in (((1, 2), 4), ((1, 1), 3)):
        formas = {t: sum(1 for r in range(3) for S in itertools.combinations(hol, r) if t + sum(S) == meta)
                  for t in range(4)}
        print(f"holguras {hol}, meta {meta}: formas de completar según t = 0..3: {formas}")
    rng = random.Random(5)
    p1, p2 = [], []
    dif1 = dif2 = pred_mal = dec_mal = 0
    total = 0
    for _ in range(300):
        n = rng.randint(3, 6)
        k = rng.randint(1, 6)
        cls = [[v if rng.random() < .5 else -v for v in rng.sample(range(1, n + 1), 3)] for _ in range(k)]
        if rng.random() < .2:
            cls = [[s1 * 1, s2 * 2, s3 * 3] for s1 in (1, -1) for s2 in (1, -1) for s3 in (1, -1)]
            rng.shuffle(cls)
        ms = modelos(n, cls)
        c1 = cuenta(*a_suma(cls, n))
        c2 = cuenta(*a_suma(cls, n, (1, 1), 3))
        pred = sum(2 ** sum(1 for c in cls if sum(b[abs(l) - 1] == (l > 0) for l in c) == 2) for b in ms)
        p1.append((len(ms), c1)); p2.append((len(ms), c2))
        dif1 += c1 != len(ms)
        dif2 += c2 != len(ms)
        pred_mal += c2 != pred
        dec_mal += (c2 > 0) != (len(ms) > 0)
        total += 1
    insat = sum(1 for m, _ in p1 if m == 0)
    print(f"{total} fórmulas al azar ({insat} insatisfacibles):")
    print(f"    {{1, 2}}, meta 4: subconjuntos ≠ asignaciones en {dif1}")
    print(f"    {{1, 1}}, meta 3: subconjuntos ≠ asignaciones en {dif2}; ≠ Σ 2^(cláusulas con t = 2) en {pred_mal}; "
          f"la respuesta sí/no difiere de SAT en {dec_mal}")
    # ejemplo chico
    cls = [[1, 2, 3]]
    print(f"ejemplo (x1 ∨ x2 ∨ x3): asignaciones {len(modelos(3, cls))}; {{1, 2}}: {cuenta(*a_suma(cls, 3))} "
          f"subconjuntos; {{1, 1}}: {cuenta(*a_suma(cls, 3, (1, 1), 3))} subconjuntos")
    fig1(p1, p2)
    fig2()
    guardar_salida()
