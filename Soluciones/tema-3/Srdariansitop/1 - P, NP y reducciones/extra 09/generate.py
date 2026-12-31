"""Ejercicio 9 (tema 3, clase 1): si P = NP, los certificados se encuentran en tiempo polinomial.

- PREF = {(x, w) : hay un certificado c con |c| <= p(|x|), w prefijo de c y V(x, c) = sí}. Está en NP.
- Si P = NP, PREF tiene un decisor polinomial D. Aquí D se simula por fuerza bruta (la hipótesis no se puede
  ejecutar), y se cuentan sus llamadas: la búsqueda pide a lo sumo p(|x|) + 1.
- Dos lenguajes con certificados de n bits (p(|x|) = n): suma de subconjuntos (vector característico) y
  clique (vector característico de un conjunto con al menos k vértices adyacentes dos a dos).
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
# Paleta: verde = prefijo que D acepta, rojo = rechazado, naranja = el certificado hallado, gris = no visitado.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"


# ---------------------------------------------------------------- verificadores
def V_suma(x, c):
    a, T = x
    return len(c) == len(a) and sum(ai for ai, b in zip(a, c) if b == "1") == T


def V_clique(x, c):
    n, E, k = x
    if len(c) != n:
        return False
    S = [v for v in range(n) if c[v] == "1"]
    return len(S) >= k and all((u, v) in E for u, v in itertools.combinations(S, 2))


def p_suma(x):
    return len(x[0])


def p_clique(x):
    return x[0]


class Decisor:
    """D(x, w): ¿hay c de largo <= p(x) que extiende a w y que V acepta? Fuerza bruta: es la parte que la
    hipótesis P = NP volvería polinomial. Cuenta llamadas y certificados mirados."""

    def __init__(self, V, p):
        self.V, self.p, self.llamadas, self.mirados = V, p, 0, 0

    def __call__(self, x, w):
        self.llamadas += 1
        P = self.p(x)
        for largo in range(len(w), P + 1):
            for resto in itertools.product("01", repeat=largo - len(w)):
                self.mirados += 1
                if self.V(x, w + "".join(resto)):
                    return True
        return False


def busca(x, V, p, D, traza=None):
    if not D(x, ""):
        return None
    w = ""
    for _ in range(p(x) + 1):
        if V(x, w):
            return w
        if D(x, w + "0"):
            w = w + "0"
            if traza is not None:
                traza.append((w, True, w[:-1] + "1", None))
        else:
            w = w + "1"                            # D(x, w) = sí y V(x, w) = no: algún c extiende w1
            if traza is not None:
                traza.append((w, True, w[:-1] + "0", False))
    raise AssertionError("no puede pasar: D(x, w) = sí en todo el recorrido")


def fig1(x, traza, c):
    n = len(x[0])
    fig, ax = plt.subplots(figsize=(8.6, 3.9))
    # árbol de prefijos: nivel = largo, posición horizontal = valor binario del prefijo
    def xy(w):
        d = len(w)
        v = int(w, 2) if w else 0
        ancho = 2 ** d
        return ((v + 0.5) / ancho, -d)
    for d in range(n):
        for v in range(2 ** d):
            w = format(v, f"0{d}b") if d else ""
            for b in "01":
                (x0, y0), (x1, y1) = xy(w), xy(w + b)
                ax.plot([x0, x1], [y0, y1], color=GRIS, lw=0.5, zorder=1)
    camino = [""] + [t[0] for t in traza]
    for w0, w1 in zip(camino, camino[1:]):
        (x0, y0), (x1, y1) = xy(w0), xy(w1)
        ax.plot([x0, x1], [y0, y1], color=NARANJA, lw=2.6, zorder=2)
    for w in camino:
        ax.scatter(*xy(w), s=60, color=VERDE, zorder=3)
    for w, _, otro, res in traza:
        if res is False:
            ax.scatter(*xy(otro), s=60, color=ROJO, zorder=3)
    ax.scatter(*xy(c), s=160, color=NARANJA, ec="black", zorder=4)
    ax.annotate(f"c = {c}", xy(c), xytext=(0, -18), textcoords="offset points", ha="center", fontsize=9)
    a, T = x
    ax.set_title(f"a = {a}, T = {T}: el camino que sigue la búsqueda (verde: D acepta, rojo: D rechaza)",
                 fontsize=9)
    ax.set_ylim(-n - 0.7, 0.4); ax.axis("off")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_arbol_de_prefijos.png"), dpi=130)
    plt.close(fig)


def fig2(por_n):
    ns = sorted(por_n)
    fig, ax = plt.subplots(figsize=(7.6, 3.8))
    ax.plot(ns, [max(v[0] for v in por_n[n]) for n in ns], "o-", color=AZUL, label="llamadas a D, máximo")
    ax.plot(ns, [n + 1 for n in ns], "--", color=ROJO, label="cota p(|x|) + 1 = n + 1")
    ax.plot(ns, [max(v[1] for v in por_n[n]) for n in ns], "s-", color=GRIS,
            label="certificados mirados por el D de fuerza bruta")
    ax.set_yscale("log"); ax.set_xlabel("n (p(|x|) = n bits de certificado)"); ax.set_ylabel("cantidad")
    ax.set_title("La búsqueda hace pocas llamadas; lo caro es D, que P = NP volvería polinomial", fontsize=9)
    ax.legend(fontsize=8); ax.grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_llamadas.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    rng = random.Random(0)
    x = ([7, 3, 11, 5, 8, 2], 15)
    D = Decisor(V_suma, p_suma)
    traza = []
    c = busca(x, V_suma, p_suma, D, traza)
    print(f"ejemplo: a = {x[0]}, T = {x[1]}: certificado {c} (suma de "
          f"{[ai for ai, b in zip(x[0], c) if b == '1']}); {D.llamadas} llamadas a D")
    fig1(x, traza, c)
    por_n = {}
    mal = no_encontrado = exceso = falsos = total = 0
    for n in range(1, 11):
        for _ in range(60):
            if rng.random() < 0.5:
                a = [rng.randint(1, 20) for _ in range(n)]
                T = rng.randint(1, sum(a))
                x, V, p = (a, T), V_suma, p_suma
            else:
                E = {(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < 0.5}
                x, V, p = (n, E, rng.randint(1, n)), V_clique, p_clique
            D = Decisor(V, p)
            c = busca(x, V, p, D)
            existe = any(V(x, "".join(r)) for L in range(p(x) + 1) for r in itertools.product("01", repeat=L))
            total += 1
            if existe:
                mal += c is None or not V(x, c) or len(c) > p(x)
            else:
                falsos += c is not None
            exceso += D.llamadas > p(x) + 1
            por_n.setdefault(n, []).append((D.llamadas, D.mirados))
    print(f"{total} instancias (suma de subconjuntos y clique, n de 1 a 10): certificados malos o no hallados "
          f"{mal}, certificados para instancias 'no' {falsos}, corridas con más de p(|x|) + 1 llamadas {exceso}")
    for n in (5, 10):
        print(f"    n = {n}: llamadas a D máx {max(v[0] for v in por_n[n])}, certificados mirados por D máx "
              f"{max(v[1] for v in por_n[n])}")
    fig2(por_n)
    guardar_salida()
