"""Ejercicio 7 (tema 3, clase 5): mochila_bb que decide en el orden de entrada con la cota bien calculada.

- mochila_bb: la del capítulo (§2), copiada tal cual (decide en orden de densidad).
- mochila_bb_entrada: decide los objetos en el orden de entrada, y la cota de un nodo es la mochila fraccionaria
  sobre los objetos que faltan, ordenados por densidad (se ordena cada sufijo una vez, al principio).
- Comprobación contra la DP del capítulo, en las instancias de la §2 (Random(1), n <= 10).
- Medición en las instancias de la §4: Random(2), n en [10, 15, 20, 25, 30], 20 instancias por n, pesos y
  valores en 1..100, W = sum(p) // 2. Se reproduce la columna "nodos con cota" del capítulo.
- Explicación: valor de la primera hoja frente al óptimo, y proporción de hijos "no tomar" con la misma cota
  que su padre.
"""
import builtins
import os
import random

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
# Paleta: azul = orden de densidad (capítulo), rojo = orden de entrada, gris = guías.
AZUL, ROJO, GRIS = "#2f6fdd", "#d64545", "#9aa5b1"


def mochila_bb(pesos, valores, W, ordenar=True, podar=True, registro=None):
    """La del capítulo, §2."""
    n = len(pesos)
    orden = list(range(n))
    if ordenar:
        orden.sort(key=lambda i: valores[i] / pesos[i], reverse=True)
    p = [pesos[i] for i in orden]
    v = [valores[i] for i in orden]
    mejor, nodos = 0, 0

    def cota(i, cap):
        total = 0
        for j in range(i, n):
            if p[j] <= cap:
                cap -= p[j]
                total += v[j]
            else:
                return total + v[j] * cap / p[j]
        return total

    def rama(i, cap, val, padre, etiqueta):
        nonlocal mejor, nodos
        nodos += 1
        yo = nodos
        mejor = max(mejor, val)
        c = val + cota(i, cap) if i < n else val
        estado = "hoja" if i == n else "abre"
        if i < n and podar and c <= mejor:
            estado = "poda"
        if registro is not None:
            registro.append(dict(id=yo, padre=padre, etiqueta=etiqueta, val=val, cota=c, estado=estado, i=i))
        if estado != "abre":
            return
        if p[i] <= cap:
            rama(i + 1, cap - p[i], val + v[i], yo, "+")
        rama(i + 1, cap, val, yo, "-")

    rama(0, W, 0, None, "raíz")
    return mejor, nodos


def mochila_bb_entrada(pesos, valores, W, podar=True, registro=None):
    """Decide en el orden de entrada; la cota ordena por densidad los objetos que faltan."""
    n = len(pesos)
    p, v = list(pesos), list(valores)
    sufijo = [sorted(range(i, n), key=lambda j: v[j] / p[j], reverse=True) for i in range(n + 1)]
    mejor, nodos = 0, 0

    def cota(i, cap):
        total = 0
        for j in sufijo[i]:
            if p[j] <= cap:
                cap -= p[j]
                total += v[j]
            else:
                return total + v[j] * cap / p[j]
        return total

    def rama(i, cap, val, padre, etiqueta):
        nonlocal mejor, nodos
        nodos += 1
        yo = nodos
        mejor = max(mejor, val)
        c = val + cota(i, cap) if i < n else val
        estado = "hoja" if i == n else "abre"
        if i < n and podar and c <= mejor:
            estado = "poda"
        if registro is not None:
            registro.append(dict(id=yo, padre=padre, etiqueta=etiqueta, val=val, cota=c, estado=estado, i=i))
        if estado != "abre":
            return
        if p[i] <= cap:
            rama(i + 1, cap - p[i], val + v[i], yo, "+")
        rama(i + 1, cap, val, yo, "-")

    rama(0, W, 0, None, "raíz")
    return mejor, nodos


def mochila_dp(pesos, valores, W):
    mejor = [0] * (W + 1)
    for p, v in zip(pesos, valores):
        for c in range(W, p - 1, -1):
            mejor[c] = max(mejor[c], mejor[c - p] + v)
    return mejor[W]


def instancia(rng, n, maxw=20):
    p = [rng.randint(1, maxw) for _ in range(n)]
    v = [rng.randint(1, maxw) for _ in range(n)]
    return p, v, sum(p) // 2


def comprobar():
    rng = random.Random(1)
    malos = 0
    for _ in range(2000):
        p, v, W = instancia(rng, rng.randint(1, 10))
        malos += mochila_bb_entrada(p, v, W)[0] != mochila_dp(p, v, W)
    print("2000 instancias de la §2 (Random(1), n <= 10): mochila_bb_entrada distinta de la DP:", malos)


def analisis(reg, opt):
    """(mejor al primer retroceso / óptimo, fracción de hijos '-' con la misma cota que el padre)."""
    por_id = {r["id"]: r for r in reg}
    k = next(t for t, r in enumerate(reg) if r["estado"] != "abre")
    primero = max(r["val"] for r in reg[:k + 1])
    menos = [r for r in reg if r["etiqueta"] == "-"]
    iguales = sum(abs(r["cota"] - por_id[r["padre"]]["cota"]) < 1e-9 for r in menos)
    return primero / opt, iguales / max(1, len(menos))


def medir():
    rng = random.Random(2)
    filas = []
    print("n | peor capítulo | peor entrada | media capítulo | media entrada | mejor al 1er retroceso/ópt (cap, ent) |"
          " hijos '-' con cota igual a la del padre (cap, ent)")
    for n in [10, 15, 20, 25, 30]:
        nc, ne = [], []
        h_c, h_e, ig_c, ig_e = [], [], [], []
        for _ in range(20):
            p, v, W = instancia(rng, n, 100)
            rc, re = [], []
            mc, a = mochila_bb(p, v, W, registro=rc)
            me, b = mochila_bb_entrada(p, v, W, registro=re)
            assert mc == me
            nc.append(a)
            ne.append(b)
            x, y = analisis(rc, mc)
            h_c.append(x); ig_c.append(y)
            x, y = analisis(re, me)
            h_e.append(x); ig_e.append(y)
        filas.append((n, nc, ne))
        print("%d | %d | %d | %.1f | %.1f | %.3f, %.3f | %.2f, %.2f" % (
            n, max(nc), max(ne), np.mean(nc), np.mean(ne), np.mean(h_c), np.mean(h_e), np.mean(ig_c), np.mean(ig_e)))
    return filas


def ejemplo_6():
    p6, v6 = [5, 11, 10, 4, 7, 11], [9, 12, 11, 3, 11, 2]
    W6 = sum(p6) // 2
    print("Instancia de la figura del capítulo (W = %d): capítulo %s, entrada %s (valor, nodos)" % (
        W6, mochila_bb(p6, v6, W6), mochila_bb_entrada(p6, v6, W6)))


def fig1(filas):
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.4))
    ns = [f[0] for f in filas]
    axs[0].semilogy(ns, [max(f[1]) for f in filas], "o-", color=AZUL, label="orden de densidad (capítulo), peor")
    axs[0].semilogy(ns, [max(f[2]) for f in filas], "s-", color=ROJO, label="orden de entrada, peor")
    axs[0].semilogy(ns, [np.mean(f[1]) for f in filas], "o--", color=AZUL, alpha=0.6, label="orden de densidad, media")
    axs[0].semilogy(ns, [np.mean(f[2]) for f in filas], "s--", color=ROJO, alpha=0.6, label="orden de entrada, media")
    axs[0].semilogy(ns, [2 ** (n + 1) - 1 for n in ns], color=GRIS, ls=":", label="2^(n+1) - 1")
    axs[0].set_xlabel("n")
    axs[0].set_ylabel("nodos visitados")
    axs[0].set_title("Instancias de la §4 (20 por n)", fontsize=10)
    axs[0].legend(fontsize=8)
    axs[0].grid(alpha=0.3, which="both")
    for k, (n, nc, ne) in enumerate(filas):
        axs[1].scatter(nc, ne, s=18, label="n = %d" % n, alpha=0.8)
    lim = max(max(f[2]) for f in filas) * 1.5
    axs[1].plot([1, lim], [1, lim], color=GRIS, ls="--", lw=1)
    axs[1].set_xscale("log")
    axs[1].set_yscale("log")
    axs[1].set_xlabel("nodos, orden de densidad")
    axs[1].set_ylabel("nodos, orden de entrada")
    axs[1].set_title("Instancia por instancia (la diagonal es empate)", fontsize=10)
    axs[1].legend(fontsize=8)
    axs[1].grid(alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_nodos.png"), dpi=130)
    plt.close(fig)


def fig2():
    """Cota a lo largo del primer descenso en una instancia de n = 20: con densidad la cota casi no baja y la
    primera solución ya es casi óptima; en orden de entrada queda lejos."""
    rng = random.Random(2)
    for _ in range(20 * 2):
        p, v, W = instancia(rng, 20, 100)
    rc, re = [], []
    opt, _ = mochila_bb(p, v, W, registro=rc)
    mochila_bb_entrada(p, v, W, registro=re)
    fig, ax = plt.subplots(figsize=(7.5, 4.3))
    for reg, col, nom in [(rc, AZUL, "orden de densidad"), (re, ROJO, "orden de entrada")]:
        camino = []
        for r in reg:
            camino.append(r)
            if r["estado"] != "abre":
                break
        ax.plot([r["i"] for r in camino], [r["cota"] for r in camino], "o-", color=col, label="cota, " + nom)
        ax.plot([r["i"] for r in camino], [r["val"] for r in camino], "s--", color=col, alpha=0.6,
                label="ganado, " + nom)
    ax.axhline(opt, color="black", lw=1, label="óptimo = %d" % opt)
    ax.set_xlabel("profundidad en el primer descenso")
    ax.set_ylabel("valor")
    ax.set_title("Primer descenso, hasta el primer retroceso (n = 20, generada como en la §4)", fontsize=10)
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_primer_descenso.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    comprobar()
    ejemplo_6()
    filas = medir()
    fig1(filas)
    fig2()
    guardar_salida()
