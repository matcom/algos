"""Ejercicio 4 (tema 2, clase 4): traza de Belady y LRU con caché de 3.

Sucesión 1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5. Usa `proximo`, `belady`, `lru`,
`simular`, `fallos` y `fallos_optimos` de las §6 y §7 del capítulo, registra qué se
desaloja en cada pedido y el próximo pedido de cada candidato, y señala el primer
pedido donde las dos reglas desalojan elementos distintos.
"""
import builtins
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

_SALIDA = []


def print(*a, **k):                      # imprime y guarda en salida.txt
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: rojo = fallo, verde = acierto, naranja = elemento desalojado,
# azul = elemento pedido, gris = resto de la caché.
ROJO, VERDE, NARANJA, AZUL, GRIS = "#d64545", "#2e9e5b", "#e08a1e", "#2f6fdd", "#c9d1da"

SEQ = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
K = 3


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


def simular(seq, k, regla, registro=None):
    """La del capítulo, con un registro opcional de los desalojos."""
    cache, ultimo, entrada, historia = set(), {}, {}, []
    for t, x in enumerate(seq):
        fuera = None
        if x not in cache:
            if len(cache) == k:
                fuera = regla(seq, t, cache, ultimo, entrada)
                cache.remove(fuera)
            cache.add(x)
            entrada[x] = t
        if registro is not None:
            registro.append((x not in (historia[-1] if historia else ()), fuera,
                             dict(ultimo)))
        ultimo[x] = t
        historia.append(frozenset(cache))
    return historia


def fallos(seq, historia):
    antes = [frozenset()] + historia[:-1]
    return sum(x not in c for x, c in zip(seq, antes))


def pos(p):
    return "nunca" if p == math.inf else str(p + 1)


def traza(nombre, regla):
    reg = []
    H = simular(SEQ, K, regla, reg)
    print(f"{nombre}:")
    print("  pedido  x  fallo  desaloja  caché después   (detalle)")
    antes = frozenset()
    for t, (x, (falla, fuera, ultimo)) in enumerate(zip(SEQ, reg)):
        det = ""
        if fuera is not None:
            if regla is belady:
                det = "próximo pedido: " + ", ".join(f"{y}→{pos(proximo(SEQ, t, y))}"
                                                      for y in sorted(antes))
            else:
                det = "último uso: " + ", ".join(f"{y}→{ultimo[y] + 1}" for y in sorted(antes))
        print(f"  {t+1:6} {x:2}  {'sí' if falla else 'no':5}  {str(fuera or '-'):8}  "
              f"{str(sorted(H[t])):14}  {det}")
        antes = H[t]
    print(f"  total de fallos: {fallos(SEQ, H)}")
    return H, reg


def tabla(ax, H, reg, titulo, marca=None, hasta=None):
    ax.clear()
    ax.set_xlim(-.6, len(SEQ) - .4)
    ax.set_ylim(-1.2, K + 1.3)
    ax.axis("off")
    antes = frozenset()
    for t, x in enumerate(SEQ):
        if hasta is not None and t >= hasta:
            ax.text(t, K + .7, str(x), ha="center", va="center", fontsize=12, color="#bbb")
            continue
        falla, fuera, _ = reg[t]
        ax.text(t, K + .7, str(x), ha="center", va="center", fontsize=12, weight="bold",
                color=ROJO if falla else VERDE)
        for fila, y in enumerate(sorted(H[t])):
            c = AZUL if y == x else GRIS
            ax.add_patch(plt.Rectangle((t - .4, K - 1 - fila - .4), .8, .8, color=c,
                                       alpha=.9 if y == x else .6))
            ax.text(t, K - 1 - fila, str(y), ha="center", va="center", fontsize=11,
                    color="white" if y == x else "#222")
        if fuera is not None:
            ax.text(t, -.85, f"−{fuera}", ha="center", va="center", fontsize=10,
                    color=NARANJA, weight="bold")
        antes = H[t]
    if marca is not None:
        ax.add_patch(plt.Rectangle((marca - .5, -1.15), 1, K + 2.3, fill=False,
                                   ec=NARANJA, lw=2.5, ls="--"))
    ax.text(-.6, K + 1.25, titulo, fontsize=11, weight="bold", va="center")


H_B, R_B = None, None


def fig1(H_b, R_b, H_l, R_l, primero):
    fig, axs = plt.subplots(2, 1, figsize=(11, 6.2))
    tabla(axs[0], H_b, R_b, f"Belady: {fallos(SEQ, H_b)} fallos", primero)
    tabla(axs[1], H_l, R_l, f"LRU: {fallos(SEQ, H_l)} fallos", primero)
    fig.suptitle("Caché de 3. Arriba de cada columna el pedido (rojo = fallo, verde = "
                 "acierto);\nla columna es la caché después del pedido; abajo, en naranja, "
                 "lo desalojado", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_traza_belady_lru.png"), dpi=130)
    plt.close(fig)


def fig2(H_b, R_b, H_l, R_l):
    fig, axs = plt.subplots(2, 1, figsize=(11, 6.2))

    def cuadro(m):
        for ax, H, R, nombre in ((axs[0], H_b, R_b, "Belady"), (axs[1], H_l, R_l, "LRU")):
            tabla(ax, H, R, f"{nombre}: {fallos(SEQ[:m], H[:m]) if m else 0} fallos "
                            f"hasta el pedido {m}", hasta=m)
        fig.tight_layout()

    anim = FuncAnimation(fig, cuadro, frames=list(range(len(SEQ) + 1)) + [len(SEQ)] * 2,
                         interval=900)
    anim.save(os.path.join(OUT, "fig2_traza_paso_a_paso.gif"), writer=PillowWriter(fps=1))
    plt.close(fig)


def fig3(H_b, H_l):
    fig, ax = plt.subplots(figsize=(8, 3.8))
    acum = lambda H: [fallos(SEQ[:m], H[:m]) for m in range(1, len(SEQ) + 1)]
    xs = range(1, len(SEQ) + 1)
    ax.plot(xs, acum(H_b), "o-", color=AZUL, lw=2.5, label="Belady")
    ax.plot(xs, acum(H_l), "s-", color=ROJO, lw=2.5, label="LRU")
    ax.set_xticks(list(xs))
    ax.set_xticklabels([f"{t}\n({x})" for t, x in zip(xs, SEQ)], fontsize=8)
    ax.set_xlabel("pedido (elemento pedido)")
    ax.set_ylabel("fallos acumulados")
    ax.grid(alpha=.3)
    ax.legend()
    ax.set_title(f"Óptimo (oráculo de la §6): {fallos_optimos(SEQ, K)} fallos", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_fallos_acumulados.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    H_b, R_b = traza("Belady", belady)
    H_l, R_l = traza("LRU", lru)
    print("óptimo (oráculo de la §6):", fallos_optimos(SEQ, K))
    primero = next(t for t in range(len(SEQ)) if R_b[t][1] != R_l[t][1])
    print(f"primer pedido con desalojos distintos: {primero + 1} (pide {SEQ[primero]}): "
          f"Belady desaloja {R_b[primero][1]}, LRU desaloja {R_l[primero][1]}")
    # Desempate de Belady: probar el otro desempate (el mayor de los empatados)
    def belady_otro(seq, t, cache, u, e):
        return max(sorted(cache, reverse=True), key=lambda y: proximo(seq, t, y))
    print("Belady con el desempate contrario:", fallos(SEQ, simular(SEQ, K, belady_otro)),
          "fallos")
    fig1(H_b, R_b, H_l, R_l, primero); fig2(H_b, R_b, H_l, R_l); fig3(H_b, H_l)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
