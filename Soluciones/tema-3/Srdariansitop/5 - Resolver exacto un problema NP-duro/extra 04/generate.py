"""Ejercicio 4 (tema 3, clase 5): vectores de ramificación (a, b) y la base beta, raíz de x^-a + x^-b = 1.

- beta por bisección para (1, 5), (3, 4) y, como referencia, (1, 1), (1, 4) (teorema 7 del capítulo) y (2, 2).
- Comprobación algebraica: x^5 - x^4 - 1 = (x^2 - x + 1)(x^3 - x - 1), y x^-3 + x^-4 = 1 equivale a x^4 = x + 1.
- La recurrencia con igualdad, C(n) = 1 + C(n - a) + C(n - b) con C(n) = 1 para n < b, frente a la cota de la
  demostración, K beta^n - 1 con K = 2; y el cociente C(n + 1) / C(n), que tiende a beta.
"""
import builtins
import os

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
# Paleta: un color por vector; gris = guías (la recta 1 y la cota).
COLORES = {(1, 1): "#9aa5b1", (1, 4): "#2e9e5b", (1, 5): "#2f6fdd", (3, 4): "#d64545", (2, 2): "#e08a1e"}
GRIS = "#9aa5b1"
VECTORES = [(1, 1), (2, 2), (1, 4), (1, 5), (3, 4)]


def beta(a, b, tol=1e-13):
    """Única raíz > 1 de x^-a + x^-b = 1, por bisección en [1, 2]: f es decreciente, f(1) = 2, f(2) <= 1."""
    f = lambda x: x ** -a + x ** -b - 1
    lo, hi = 1.0, 2.0
    assert f(lo) > 0 >= f(hi)
    while hi - lo > tol:
        mid = (lo + hi) / 2
        if f(mid) > 0:
            lo = mid
        else:
            hi = mid
    return hi


def recurrencia(a, b, N):
    C = [1] * b
    for n in range(b, N + 1):
        C.append(1 + C[n - a] + C[n - b])
    return C


def informe():
    for v in VECTORES:
        print("vector %s: beta = %.6f" % (v, beta(*v)))
    # factorización de x^5 - x^4 - 1
    p = np.polymul([1, -1, 1], [1, 0, -1, -1])
    print("(x^2 - x + 1)(x^3 - x - 1) =", list(p.astype(int)), " (coeficientes de x^5 a x^0)")
    b15, b34 = beta(1, 5), beta(3, 4)
    print("comprobaciones: beta(1,5)^3 - beta(1,5) - 1 = %.2e ; beta(3,4)^4 - beta(3,4) - 1 = %.2e" % (
        b15 ** 3 - b15 - 1, b34 ** 4 - b34 - 1))
    print("raíces de x^2 - x + 1:", np.roots([1, -1, 1]), "(no reales)")
    N = 120
    for v in [(1, 5), (3, 4), (1, 4)]:
        C = recurrencia(*v, N)
        be = beta(*v)
        peor = max(C[n] / (2 * be ** n - 1) for n in range(N + 1))
        print("vector %s: C(%d) = %d, 2·beta^%d - 1 = %.4g, max C(n)/(2 beta^n - 1) = %.4f, C(%d)/C(%d) = %.6f" % (
            v, N, C[N], N, 2 * be ** N - 1, peor, N, N - 1, C[N] / C[N - 1]))
        assert all(C[n] <= 2 * be ** n - 1 + 1e-6 * be ** n for n in range(N + 1))


def fig1():
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    xs = np.linspace(1.0, 2.0, 400)
    for v in VECTORES:
        a, b = v
        ax.plot(xs, xs ** -a + xs ** -b, color=COLORES[v], lw=2, label="(%d, %d): β = %.4f" % (a, b, beta(a, b)))
        be = beta(a, b)
        ax.plot([be], [1], "o", color=COLORES[v], ms=7)
    ax.axhline(1, color=GRIS, ls="--", lw=1)
    ax.set_xlabel("x")
    ax.set_ylabel("x^(-a) + x^(-b)")
    ax.set_ylim(0, 2.05)
    ax.set_title("La base β es donde la curva cruza 1 (la curva es decreciente)", fontsize=10)
    ax.legend(fontsize=9)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_raices.png"), dpi=130)
    plt.close(fig)


def fig2():
    N = 80
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.4))
    for v in [(1, 4), (1, 5), (3, 4)]:
        C = recurrencia(*v, N)
        be = beta(*v)
        ns = np.arange(N + 1)
        axs[0].semilogy(ns, C, color=COLORES[v], lw=2, label="C(n), vector %s" % (v,))
        axs[0].semilogy(ns, 2 * be ** ns - 1, color=COLORES[v], lw=1, ls="--")
        axs[1].plot(ns[1:], [C[n] / C[n - 1] for n in range(1, N + 1)], color=COLORES[v], lw=1.5,
                    label="C(n)/C(n-1), %s" % (v,))
        axs[1].axhline(be, color=COLORES[v], ls=":", lw=1)
    axs[0].set_title("C(n) = 1 + C(n-a) + C(n-b) (continua) y 2β^n - 1 (discontinua)", fontsize=10)
    axs[0].set_xlabel("n")
    axs[0].legend(fontsize=8)
    axs[0].grid(alpha=0.3, which="both")
    axs[1].set_title("El cociente tiende a β (punteada)", fontsize=10)
    axs[1].set_xlabel("n")
    axs[1].set_ylim(0.9, 2.1)
    axs[1].legend(fontsize=8)
    axs[1].grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_recurrencia.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    informe()
    fig1()
    fig2()
    guardar_salida()
