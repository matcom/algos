"""Ejercicio 10 (tema 3, clase 1): el O(nT) de la suma de subconjuntos es pseudopolinomial.

- La tabla: S[i][t] = ¿algún subconjunto de a_1..a_i suma t?, con (n + 1)(T + 1) casillas.
- Con n fijo y números de L bits, el tamaño en binario crece como n·L y las casillas como n·2^L.
- En unario el tamaño es la suma de los valores, y las casillas son a lo sumo (tamaño)^2.
- Comprobación de la tabla contra la fuerza bruta.
"""
import builtins
import itertools
import os
import random
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

_SALIDA = []


def print(*a, **k):
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


def guardar_salida():
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")


OUT = os.path.dirname(os.path.abspath(__file__))
# Paleta: azul = binario, naranja = unario, verde = casillas verdaderas de la tabla, gris = referencias.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"


def tabla(a, T):
    S = [[False] * (T + 1) for _ in range(len(a) + 1)]
    S[0][0] = True
    for i, ai in enumerate(a, 1):
        for t in range(T + 1):
            S[i][t] = S[i - 1][t] or (t >= ai and S[i - 1][t - ai])
    return S


def suma_bits(a, T):
    """Con una máscara de bits de Python: la misma tabla, fila por fila, para medir instancias grandes."""
    fila = 1
    lim = (1 << (T + 1)) - 1
    for ai in a:
        fila = (fila | (fila << ai)) & lim
    return fila >> T & 1 == 1


def bits(v):
    return max(1, int(v).bit_length())


def fig1(filas):
    fig, axs = plt.subplots(1, 2, figsize=(10.6, 3.9))
    xb = [f["binario"] for f in filas]
    xu = [f["unario"] for f in filas]
    cas = [f["casillas"] for f in filas]
    axs[0].semilogy(xb, cas, "o-", color=AZUL, label="casillas (n+1)(T+1)")
    axs[0].semilogy(xb, [x ** 2 for x in xb], "--", color=GRIS, label="(tamaño)²")
    axs[0].semilogy(xb, [x ** 3 for x in xb], ":", color=GRIS, label="(tamaño)³")
    axs[0].set_xlabel("tamaño de la entrada en binario (bits)"); axs[0].set_ylabel("casillas")
    axs[0].set_title("En binario: exponencial en el tamaño", fontsize=10)
    axs[1].loglog(xu, cas, "s-", color=NARANJA, label="casillas (n+1)(T+1)")
    axs[1].loglog(xu, [x ** 2 for x in xu], "--", color=GRIS, label="(tamaño)²")
    axs[1].set_xlabel("tamaño de la entrada en unario (símbolos)")
    axs[1].set_title("En unario: a lo sumo el cuadrado del tamaño", fontsize=10)
    for ax in axs:
        ax.legend(fontsize=8); ax.grid(alpha=.3, which="both")
    fig.suptitle("n = 20 números de L bits, L = 2..22, T = la mitad de la suma", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_binario_y_unario.png"), dpi=130)
    plt.close(fig)


def fig2(a, T, S):
    M = np.array(S, dtype=float)
    fig, ax = plt.subplots(figsize=(8.4, 2.9))
    ax.imshow(M, cmap=plt.matplotlib.colors.ListedColormap(["#f2f2f2", VERDE]), aspect="auto")
    ax.set_yticks(range(len(a) + 1)); ax.set_yticklabels(["∅"] + [f"+{x}" for x in a])
    ax.set_xticks(range(T + 1)); ax.set_xticklabels(range(T + 1), fontsize=7)
    ax.set_xlabel("t"); ax.set_ylabel("números usados")
    ax.set_title(f"a = {a}, T = {T}: S[i][t] verde si algún subconjunto de los primeros i suma t; "
                 f"S[n][T] = {S[-1][T]}", fontsize=9)
    ax.set_xticks(np.arange(-0.5, T + 1, 1), minor=True); ax.set_yticks(np.arange(-0.5, len(a) + 1, 1), minor=True)
    ax.grid(which="minor", color="white", lw=1.5); ax.tick_params(which="minor", length=0)
    ax.add_patch(plt.Rectangle((T - 0.5, len(a) - 0.5), 1, 1, fill=False, ec=ROJO, lw=3, zorder=5, clip_on=False))
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_tabla.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    rng = random.Random(0)
    a, T = [3, 5, 7, 4], 15
    S = tabla(a, T)
    print(f"ejemplo: a = {a}, T = {T}: S[n][T] = {S[-1][T]}; casillas {(len(a) + 1) * (T + 1)}")
    fig2(a, T, S)
    dif = 0
    for _ in range(2000):
        n = rng.randint(0, 10)
        aa = [rng.randint(1, 25) for _ in range(n)]
        TT = rng.randint(0, sum(aa) + 3)
        r = tabla(aa, TT)[-1][TT]
        b = any(sum(x for x, s in zip(aa, m) if s) == TT for m in itertools.product((0, 1), repeat=n))
        dif += (r != b) + (suma_bits(aa, TT) != b)
    print(f"tabla y máscara contra la fuerza bruta en 2000 instancias: {dif} diferencias")
    filas = []
    n = 20
    for L in range(2, 23, 2):
        aa = [rng.randrange(2 ** (L - 1), 2 ** L) for _ in range(n)]
        TT = sum(aa) // 2
        binario = sum(bits(x) for x in aa) + bits(TT)
        unario = sum(aa) + TT + n + 1                       # cada número en unario, con separadores
        casillas = (n + 1) * (TT + 1)
        t0 = time.perf_counter()
        suma_bits(aa, TT)
        dt = time.perf_counter() - t0
        filas.append(dict(L=L, binario=binario, unario=unario, casillas=casillas, t=dt))
        print(f"L = {L:2d}: tamaño binario {binario:4d} bits, unario {unario:9d} símbolos, casillas {casillas:12d}, "
              f"casillas / unario = {casillas / unario:.2f}, tiempo (máscara) {dt * 1e3:.2f} ms")
    r = [filas[i + 1]["casillas"] / filas[i]["casillas"] for i in range(len(filas) - 1)]
    print(f"cada 2 bits más por número (40 bits más de entrada), las casillas se multiplican por "
          f"{min(r):.2f} a {max(r):.2f}")
    fig1(filas)
    guardar_salida()
