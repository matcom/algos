"""Ejercicio 10 (tema 3, clase 5): una familia de mochilas donde mochila_bb visita al menos 2^n / poly(n) nodos.

- Familia: n objetos con p_i = v_i = 2 y W = 2t + 1, t = floor((n - 1) / 2). El óptimo es 2t, y la cota
  fraccionaria de todo nodo al que aún le alcanzan los objetos vale W = 2t + 1 > 2t: la poda no actúa.
- mochila_bb del capítulo (§2), copiada tal cual, con conteo de nodos.
- Fórmula exacta de los nodos (los nodos que se abren son los de j <= t tomados y s <= n - t - 1 descartados),
  la cota inferior C(n - 1, t) >= 2^(n - 1) / n, y la comparación con lo medido.
"""
import builtins
import math
import os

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
# Paleta: azul = nodos abiertos, rojo = podados, gris = cota 2^(n+1) - 1, verde = cota inferior demostrada.
AZUL, ROJO, GRIS, VERDE, NARANJA = "#2f6fdd", "#d64545", "#9aa5b1", "#2e9e5b", "#e08a1e"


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


def familia(n):
    t = (n - 1) // 2
    return [2] * n, [2] * n, 2 * t + 1, t


def nodos_formula(n):
    """Abiertos: i < n, j <= t, s = i - j <= n - t - 1 (cada uno cuenta C(i, j) caminos).
    Visitados = 1 (raíz) + hijos de los abiertos (no tomar siempre; tomar si j + 1 <= t)."""
    t = (n - 1) // 2
    abiertos = hijos = 0
    for i in range(n):
        for j in range(0, min(i, t) + 1):
            s = i - j
            if s <= n - t - 1:
                c = math.comb(i, j)
                abiertos += c
                hijos += c * (1 + (j + 1 <= t))
    return abiertos, 1 + hijos


def medir():
    filas = []
    print("n | t | W | óptimo | nodos medidos | fórmula | abiertos | C(n-1, t) | 2^(n-1)/n | nodos / 2^n | 2^(n+1)-1")
    for n in range(1, 23):
        p, v, W, t = familia(n)
        reg = []
        opt, nodos = mochila_bb(p, v, W, registro=reg if n <= 12 else None)
        ab, form = nodos_formula(n)
        lb = math.comb(n - 1, t)
        assert opt == 2 * t and nodos == form and lb >= 2 ** (n - 1) / n
        if n <= 12:
            assert sum(r["estado"] == "abre" for r in reg) == ab
        filas.append((n, nodos, lb))
        print("%2d | %d | %d | %d | %d | %d | %d | %d | %.1f | %.3f | %d" % (
            n, t, W, opt, nodos, form, ab, lb, 2 ** (n - 1) / n, nodos / 2 ** n, 2 ** (n + 1) - 1))
    return filas


def cota_en_nodos():
    """En la familia con n = 9, la cota de cada nodo abierto es W y la de cada podado es <= 2t."""
    n = 9
    p, v, W, t = familia(n)
    reg = []
    mochila_bb(p, v, W, registro=reg)
    ab = {r["cota"] for r in reg if r["estado"] == "abre"}
    po = {r["cota"] for r in reg if r["estado"] == "poda"}
    print("n = 9 (W = %d, óptimo %d): cotas de los nodos abiertos %s; cotas de los podados %s" % (
        W, 2 * t, sorted(ab), sorted(po)))


def fig1():
    """La rejilla (j tomados, s descartados) para n = 11: qué estados se abren y cuántos nodos hay en cada uno."""
    n = 11
    t = (n - 1) // 2
    fig, ax = plt.subplots(figsize=(7.5, 6.5))
    total = [0]
    abierto = lambda j, s: 0 <= j <= t and s >= 0 and j + s < n and s <= n - t - 1
    for j in range(0, t + 1):
        for s in range(0, n + 1 - j):
            i = j + s
            visto = abierto(j, s) or abierto(j, s - 1) or abierto(j - 1, s) or (j == 0 and s == 0)
            if abierto(j, s):
                col, lw, fc = AZUL, 2, "white"
            elif visto and i < n:
                col, lw, fc = ROJO, 1.6, "white"
            elif visto:
                col, lw, fc = GRIS, 1.6, "white"
            else:
                col, lw, fc = "#dddddd", 0.8, "#fafafa"
            if (j, s) == (t, n - t - 1):
                fc = "#d7f0df"
            if abierto(j, s) or (j, s) == (0, 0):
                cuantos = math.comb(i, j)
            else:                                   # solo los nodos cuyo padre se abrió
                cuantos = (math.comb(i - 1, j) if abierto(j, s - 1) else 0) + \
                          (math.comb(i - 1, j - 1) if abierto(j - 1, s) else 0)
            total[0] += cuantos
            ax.add_patch(plt.Rectangle((s, j), 1, 1, fc=fc, ec=col, lw=lw))
            ax.text(s + 0.5, j + 0.5, str(cuantos), ha="center", va="center", fontsize=8,
                    color=col if visto else "#bbbbbb")
    assert total[0] == nodos_formula(n)[1]
    print("fig1: n = 11, suma de los nodos visitados por estado =", total[0])
    ax.set_xlim(-0.3, n + 1.2)
    ax.set_ylim(-0.3, t + 1.6)
    ax.set_xlabel("s = objetos descartados")
    ax.set_ylabel("j = objetos tomados")
    ax.set_xticks([x + 0.5 for x in range(n + 1)])
    ax.set_xticklabels(range(n + 1))
    ax.set_yticks([y + 0.5 for y in range(t + 1)])
    ax.set_yticklabels(range(t + 1))
    ax.set_title("n = 11, W = %d: cada casilla es un estado (j, s), con los nodos visitados en él.\n"
                 "Azul: se abre (cota = W > óptimo); rojo: se visita y se poda; gris: hoja; claro: no se visita.\n"
                 "Verde: (t, n - t - 1), con C(n - 1, t) = %d nodos abiertos" % (2 * t + 1, math.comb(n - 1, t)),
                 fontsize=9.5)
    ax.set_aspect("equal")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_estados.png"), dpi=130)
    plt.close(fig)


def fig2(filas):
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.3))
    ns = [f[0] for f in filas]
    ax = axs[0]
    ax.semilogy(ns, [2 ** (n + 1) - 1 for n in ns], color=GRIS, ls="--", label="2^(n+1) - 1 (árbol completo)")
    ax.semilogy(ns, [f[1] for f in filas], "o-", color=AZUL, label="nodos medidos")
    ax.semilogy(ns, [f[2] for f in filas], "s-", color=NARANJA, label="C(n-1, t)")
    ax.semilogy(ns, [2 ** (n - 1) / n for n in ns], color=VERDE, label="2^(n-1) / n")
    ax.set_xlabel("n")
    ax.set_ylabel("nodos")
    ax.set_title("mochila_bb en la familia p = v = 2, W = 2t + 1", fontsize=10)
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3, which="both")
    ax = axs[1]
    ax.plot(ns, [f[1] / 2 ** n for f, n in zip(filas, ns)], "o-", color=AZUL, label="nodos / 2^n")
    ax.plot(ns, [f[1] * n ** 0.5 / 2 ** n for f, n in zip(filas, ns)], "s-", color=NARANJA, label="nodos · √n / 2^n")
    ax.set_xlabel("n")
    ax.set_title("nodos / 2^n baja despacio; nodos · √n / 2^n casi constante", fontsize=10)
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_nodos.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    filas = medir()
    cota_en_nodos()
    fig1()
    fig2(filas)
    guardar_salida()
