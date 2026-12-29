"""Ejercicio 9 (tema 3, clase 4): una meta polinomial daría P = NP.

- La programación dinámica de suma de subconjuntos hace O(r·T) pasos: polinomial si T <= p(|φ|).
- La reducción de la §8 produce metas con n + k dígitos decimales: T crece exponencialmente con el tamaño de φ.
- Comprobación: la programación dinámica contra fuerza bruta, y los pasos que haría sobre la instancia de la §8.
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
# Paleta: azul = meta T de la §8, naranja = una meta polinomial de referencia, gris = referencias.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"


def dp(a, T):
    """Programación dinámica: alcanzable[s] para s = 0..T. Devuelve (respuesta, pasos)."""
    alc = [False] * (T + 1)
    alc[0] = True
    pasos = 0
    for x in a:
        if x > T:
            continue
        for s in range(T, x - 1, -1):
            pasos += 1
            if alc[s - x]:
                alc[s] = True
    return alc[T], pasos


def fuerza_bruta(a, T):
    return any(sum(S) == T for r in range(len(a) + 1) for S in itertools.combinations(a, r))


def a_suma(clausulas, n):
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
        for h in (1, 2):
            d = [0] * (n + k)
            d[n + j] = h
            nums.append(d)
    T = [1] * n + [4] * k
    val = lambda d: int("".join(map(str, d)))
    return [val(d) for d in nums], val(T)


def tam(clausulas):
    """Tamaño de φ: número de símbolos (3 literales y separadores por cláusula)."""
    return 4 * len(clausulas)


def fig1(filas):
    fig, ax = plt.subplots(figsize=(7.6, 3.8))
    xs = [f[0] for f in filas]
    ax.plot(xs, [f[1] for f in filas], "o-", color=AZUL, label="log10 T de la §8 (n + k dígitos)")
    ax.plot(xs, [3 * __import__("math").log10(x) for x in xs], "s--", color=NARANJA, label="log10 de |φ|³")
    ax.set_xlabel("|φ| (símbolos)"); ax.set_ylabel("log10 de la meta")
    ax.set_title("La meta de la §8 crece exponencialmente con |φ|; una polinomial, no", fontsize=10)
    ax.legend(fontsize=8); ax.grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_metas.png"), dpi=130)
    plt.close(fig)


def fig2(med):
    fig, ax = plt.subplots(figsize=(7.6, 3.8))
    ks = [m[0] for m in med]
    ax.semilogy(ks, [m[1] for m in med], "o-", color=AZUL, label="pasos de la programación dinámica sobre la §8")
    ax.semilogy(ks, [m[2] for m in med], "s--", color=GRIS, label="2^r subconjuntos de la fuerza bruta")
    ax.set_xticks(ks); ax.set_xlabel("k (cláusulas), con n = 3"); ax.set_ylabel("pasos")
    ax.set_title("Con metas exponenciales, O(r·T) no es polinomial", fontsize=10)
    ax.legend(fontsize=8); ax.grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_pasos.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    rng = random.Random(9)
    mal = 0
    for _ in range(500):
        a = [rng.randint(1, 30) for _ in range(rng.randint(0, 10))]
        T = rng.randint(0, 120)
        mal += dp(a, T)[0] != fuerza_bruta(a, T)
    print(f"programación dinámica contra fuerza bruta en 500 instancias al azar: {mal} diferencias")
    filas = []
    for k in range(1, 16):
        n = 3
        cls = [[v if rng.random() < .5 else -v for v in rng.sample(range(1, n + 1), 3)] for _ in range(k)]
        a, T = a_suma(cls, n)
        filas.append((tam(cls), len(str(T)) - 1 + __import__("math").log10(int(str(T)[0]))))
    print("meta de la §8 con n = 3: " + ", ".join(f"|φ| = {f[0]}: T ≈ 10^{f[1]:.1f}" for f in filas[::3]))
    med = []
    for k in range(1, 6):
        n = 3
        cls = [[v if rng.random() < .5 else -v for v in rng.sample(range(1, n + 1), 3)] for _ in range(k)]
        a, T = a_suma(cls, n)
        r, pasos = dp(a, T)
        med.append((k, pasos, 2 ** len(a)))
        print(f"n = 3, k = {k}: r = {len(a)} números, T = {T}, pasos de la programación dinámica = {pasos}, "
              f"2^r = {2 ** len(a)}; respuesta {r}")
    print("factor de crecimiento por cláusula: pasos " + ", ".join(f"{med[i + 1][1] / med[i][1]:.1f}" for i in range(len(med) - 1))
          + "; 2^r " + ", ".join(f"{med[i + 1][2] / med[i][2]:.0f}" for i in range(len(med) - 1)))
    fig1(filas)
    fig2(med)
    guardar_salida()
