"""Ejercicio 5 (tema 2, clase 4): sucesiones donde LRU falla siempre y hace casi k veces
los fallos de Belady.

La sucesión cíclica 1, 2, ..., k+1, 1, 2, ... de largo m. Se mide con `simular`, `lru`
y `belady` del capítulo para k = 2, 4, 8 y varios m, y se compara con las fórmulas
LRU = m y Belady = k + floor((m - 1) / k). Para m chico se verifica Belady contra el
oráculo `fallos_optimos`.
"""
import builtins
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

_SALIDA = []


def print(*a, **k):                      # imprime y guarda en salida.txt
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: rojo = LRU / fallo, azul = Belady, verde = acierto, gris = caché,
# naranja = desalojado; un tono por k en la figura de cocientes.
ROJO, AZUL, VERDE, GRIS, NARANJA = "#d64545", "#2f6fdd", "#2e9e5b", "#c9d1da", "#e08a1e"
TONOS = {2: "#2f6fdd", 4: "#2e9e5b", 8: "#7d4cc2"}


# --- código del capítulo (§6 y §7) -------------------------------------------
def fallos_optimos(seq, k):
    estados = {frozenset(): 0}
    for x in seq:
        nuevos = {}
        for c, f in estados.items():
            if x in c:
                opciones = [(c, f)]
            elif len(c) < k:
                opciones = [(c | {x}, f + 1)]
            else:
                opciones = [((c - {y}) | {x}, f + 1) for y in c]
            for c2, f2 in opciones:
                nuevos[c2] = min(f2, nuevos.get(c2, f2))
        estados = nuevos
    return min(estados.values())


def proximo(seq, t, x):
    for s in range(t + 1, len(seq)):
        if seq[s] == x:
            return s
    return math.inf


def belady(seq, t, cache, ultimo, entrada):
    return max(sorted(cache), key=lambda y: proximo(seq, t, y))


def lru(seq, t, cache, ultimo, entrada):
    return min(cache, key=lambda y: ultimo[y])


def simular(seq, k, regla):
    cache, ultimo, entrada, historia = set(), {}, {}, []
    for t, x in enumerate(seq):
        if x not in cache:
            if len(cache) == k:
                cache.remove(regla(seq, t, cache, ultimo, entrada))
            cache.add(x)
            entrada[x] = t
        ultimo[x] = t
        historia.append(frozenset(cache))
    return historia


def fallos(seq, historia):
    antes = [frozenset()] + historia[:-1]
    return sum(x not in c for x, c in zip(seq, antes))


# --- la construcción -----------------------------------------------------------
def ciclo(k, m):
    return [t % (k + 1) + 1 for t in range(m)]


def belady_formula(k, m):
    return k + (m - 1) // k if m > k else m


def posiciones_de_fallo(seq, H):
    antes = [frozenset()] + H[:-1]
    return [t for t, (x, c) in enumerate(zip(seq, antes)) if x not in c]


def medir():
    filas = []
    for k in (2, 4, 8):
        for m in (100, 300, 1000, 3000):
            s = ciclo(k, m)
            fl = fallos(s, simular(s, k, lru))
            fb = fallos(s, simular(s, k, belady))
            assert fl == m and fb == belady_formula(k, m)
            filas.append((k, m, fl, fb, fl / fb))
    return filas


def verificar_formulas():
    """Todas las combinaciones chicas: LRU = m, Belady = fórmula = óptimo."""
    casos = 0
    for k in range(1, 6):
        for m in range(1, 40 if k <= 3 else 25):
            s = ciclo(k, m)
            assert fallos(s, simular(s, k, lru)) == m
            fb = fallos(s, simular(s, k, belady))
            assert fb == belady_formula(k, m)
            if m <= 18:
                assert fb == fallos_optimos(s, k)
            casos += 1
    return casos


# --- figuras --------------------------------------------------------------------
def rejilla(ax, seq, k, H, titulo):
    ax.set_xlim(-.6, len(seq) - .4)
    ax.set_ylim(-.9, k + 1.2)
    ax.axis("off")
    antes = [frozenset()] + H[:-1]
    for t, x in enumerate(seq):
        falla = x not in antes[t]
        ax.text(t, k + .6, str(x), ha="center", va="center", fontsize=11, weight="bold",
                color=ROJO if falla else VERDE)
        for fila, y in enumerate(sorted(H[t])):
            ax.add_patch(plt.Rectangle((t - .4, k - 1 - fila - .4), .8, .8,
                                       color=AZUL if y == x else GRIS,
                                       alpha=.9 if y == x else .6))
            ax.text(t, k - 1 - fila, str(y), ha="center", va="center", fontsize=9,
                    color="white" if y == x else "#222")
        fuera = antes[t] - H[t]
        if fuera:
            ax.text(t, -.6, f"−{next(iter(fuera))}", ha="center", fontsize=8, color=NARANJA,
                    weight="bold")
    ax.text(-.6, k + 1.15, titulo, fontsize=10, weight="bold")


def fig1():
    k, m = 3, 17
    s = ciclo(k, m)
    Hl, Hb = simular(s, k, lru), simular(s, k, belady)
    fig, axs = plt.subplots(2, 1, figsize=(12, 5.4))
    rejilla(axs[0], s, k, Hl, f"LRU, k = {k}: {fallos(s, Hl)} fallos en {m} pedidos "
                              "(desaloja siempre el próximo pedido)")
    rejilla(axs[1], s, k, Hb, f"Belady, k = {k}: {fallos(s, Hb)} fallos "
                              f"(= k + ⌊(m−1)/k⌋ = {belady_formula(k, m)}; uno cada k pedidos)")
    fig.suptitle("La sucesión cíclica 1, 2, 3, 4, 1, 2, ... con caché de 3: rojo = fallo, "
                 "verde = acierto, naranja = desalojado", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_traza_ciclo.png"), dpi=130)
    plt.close(fig)


def fig2():
    fig, ax = plt.subplots(figsize=(8.5, 5))
    ms = list(range(10, 3001, 10))
    for k, c in TONOS.items():
        ax.plot(ms, [m / belady_formula(k, m) for m in ms], color=c, lw=2,
                label=f"k = {k}: m / (k + ⌊(m−1)/k⌋)")
        ax.axhline(k, color=c, ls=":", lw=1.2)
    medidos = [(k, m, r) for k, m, _, _, r in medir()]
    for k, m, r in medidos:
        ax.plot(m, r, "o", color=TONOS[k], ms=7, mec="black")
    ax.set_xscale("log")
    ax.set_xlabel("largo m de la sucesión (escala logarítmica)")
    ax.set_ylabel("fallos de LRU / fallos de Belady")
    ax.set_title("El cociente se acerca a k (punteado). Puntos: medido con `simular`",
                 fontsize=10)
    ax.legend(loc="upper left", fontsize=9)
    ax.grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_cociente_vs_m.png"), dpi=130)
    plt.close(fig)


def fig3():
    """Por qué Belady falla una vez cada k pedidos: próximos pedidos en un fallo."""
    k, t = 4, 10
    s = ciclo(k, 30)
    x = s[t]
    cache = [y for y in range(1, k + 2) if y != x]
    fig, ax = plt.subplots(figsize=(10, 3.4))
    ax.set_xlim(t - 1.5, t + k + 1.5)
    ax.set_ylim(-1.6, 2)
    ax.axis("off")
    for u in range(t - 1, t + k + 2):
        ax.text(u, 1.4, str(s[u]), ha="center", fontsize=13, weight="bold",
                color=ROJO if u in (t, t + k) else "#333")
        ax.text(u, 1.0, f"pos. {u+1}", ha="center", fontsize=7, color="#666")
    for y in cache:
        p = proximo(s, t, y)
        ax.annotate("", xy=(p, .7), xytext=(t, .1 if y != cache[-1] else .1),
                    arrowprops=dict(arrowstyle="-|>", color=NARANJA if p == t + k else AZUL,
                                    connectionstyle="arc3,rad=-.25"))
    ax.text(t, -.35, f"fallo: llega {x};\ncaché = {{{', '.join(map(str, cache))}}}",
            ha="center", va="top", fontsize=9)
    ax.text(t + k, -.35, "próximo fallo:\nse pide el desalojado", ha="center", va="top",
            fontsize=9, color=NARANJA)
    ax.text((2 * t + k) / 2, -.35, f"{k - 1} aciertos", ha="center", va="top", fontsize=9,
            color=VERDE)
    ax.set_title(f"k = {k}: en un fallo, los {k} candidatos se piden en las {k} posiciones "
                 "siguientes, uno en cada una;\nBelady desaloja el de la última (naranja)",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_por_que_belady.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    print("casos chicos verificados (LRU = m, Belady = fórmula; = óptimo si m <= 18):",
          verificar_formulas())
    print("  k      m   LRU  Belady  cociente")
    for k, m, fl, fb, r in medir():
        print(f"  {k} {m:6} {fl:5} {fb:7}  {r:8.3f}")
    s = ciclo(3, 17)
    print("traza k = 3, m = 17: LRU", fallos(s, simular(s, 3, lru)),
          " Belady", fallos(s, simular(s, 3, belady)),
          " fallos de Belady en las posiciones",
          [p + 1 for p in posiciones_de_fallo(s, simular(s, 3, belady))])
    fig1(); fig2(); fig3()
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
