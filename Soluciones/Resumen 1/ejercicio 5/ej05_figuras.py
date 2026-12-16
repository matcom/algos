"""
Genera las figuras del ejercicio 5 (PNG, en esta misma carpeta).

    python3 ej05_figuras.py
"""

import math
import os
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap
from matplotlib.patches import Circle, FancyArrowPatch, Rectangle

from ej05_floyd import (
    construir, derefs_sin_ciclo, estructuras, floyd, floyd_por_valor, floyd_sin_chequeo, k_estrella,
    nodo_del_encuentro, recorrido,
)

AQUI = os.path.dirname(os.path.abspath(__file__))
AZUL, NARANJA, VERDE, GRIS, ROJO = "#1f6f8b", "#d1661a", "#3a8f5c", "#6b7280", "#b3243c"

plt.rcParams.update({
    "font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.alpha": 0.25, "figure.dpi": 130,
})


def guardar(fig, nombre):
    ruta = os.path.join(AQUI, nombre)
    fig.savefig(ruta, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("escrita", ruta)


# ---------------------------------------------------------------------------
# Figura 1: la lista en forma de ρ con la tortuga y la liebre, vuelta a vuelta
# ---------------------------------------------------------------------------
def posiciones_rho(mu, lam, R=1.3):
    """Coordenadas de los nodos: cola en línea recta hacia la izquierda; ciclo en círculo, en sentido horario."""
    pos = {}
    for i in range(mu):
        pos[i] = (-(mu - i), 0.0)
    cx = R
    for j in range(lam):
        ang = math.pi - 2 * math.pi * j / lam
        pos[mu + j] = (cx + R * math.cos(ang), R * math.sin(ang))
    return pos


def dibujar_rho(ax, mu, lam, k):
    pos = posiciones_rho(mu, lam)
    n = mu + lam
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_xlim(-mu - 0.8, 2 * 1.3 + 1.0)
    ax.set_ylim(-2.0, 2.0)
    for i in range(n):
        j = i + 1 if i < n - 1 else mu
        x0, y0 = pos[i]
        x1, y1 = pos[j]
        ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=9, lw=1.1, color=GRIS,
                                     shrinkA=9, shrinkB=9, connectionstyle="arc3,rad=0.0"))
    wt, wh = recorrido(mu, lam, k), recorrido(mu, lam, 2 * k)
    for i in range(n):
        x, y = pos[i]
        juntos = i == wt == wh
        ax.add_patch(Circle((x, y), 0.22, facecolor="#dff0e6" if juntos else "white",
                            edgecolor=VERDE if juntos else GRIS, lw=1.8 if juntos else 1))
        ax.text(x, y, f"{i}", ha="center", va="center", fontsize=8)
    xt, yt = pos[wt]
    xh, yh = pos[wh]
    ax.add_patch(Circle((xt, yt), 0.33, facecolor="none", edgecolor=AZUL, lw=2.4))
    ax.add_patch(Rectangle((xh - 0.28, yh - 0.28), 0.56, 0.56, facecolor="none", edgecolor=NARANJA, lw=2.0))
    ax.text(xt, yt - 0.72, "T", ha="center", va="center", fontsize=10.5, color=AZUL, fontweight="bold",
            bbox=dict(facecolor="white", edgecolor="none", pad=0.6))
    ax.text(xh, yh + 0.62, "H", ha="center", va="center", fontsize=10.5, color=NARANJA, fontweight="bold",
            bbox=dict(facecolor="white", edgecolor="none", pad=0.6))
    titulo = f"k = {k}:  T en el nodo {wt},  H en el nodo {wh}"
    if wt == wh and k >= 1:
        titulo = f"k = {k}:  ¡T y H en el nodo {wt}!"
    ax.set_title(titulo, fontsize=9.5, color=VERDE if (wt == wh and k >= 1) else "black")


def figura_rho(mu=3, lam=5):
    ks = k_estrella(mu, lam)
    fig, axs = plt.subplots(2, 3, figsize=(12.5, 5.6))
    for ax, k in zip(axs.ravel(), range(0, 6)):
        dibujar_rho(ax, mu, lam, k)
    fig.suptitle(f"μ = {mu} nodos de cola, λ = {lam} de ciclo: se encuentran en la vuelta k* = λ·⌈μ/λ⌉ = {ks}, "
                 f"en el nodo {nodo_del_encuentro(mu, lam)} (T = tortuga, H = liebre)", y=1.0)
    guardar(fig, "ej05_fig1_rho.png")


# ---------------------------------------------------------------------------
# Figura 2: k* en función de μ
# ---------------------------------------------------------------------------
def figura_encuentro():
    fig, axs = plt.subplots(1, 2, figsize=(12.5, 4.8))
    mus = list(range(0, 31))
    for lam, color in [(4, AZUL), (7, NARANJA)]:
        medido = []
        for mu in mus:
            cab, _ = construir(mu, lam)
            medido.append(floyd(cab)["iteraciones"])
        axs[0].step(mus, [k_estrella(mu, lam) for mu in mus], where="mid", color=color, lw=2.5, alpha=0.55,
                    label=f"λ = {lam}:  k* = λ·⌈μ/λ⌉")
        axs[0].plot(mus, medido, "o", color=color, ms=4.5, label=f"λ = {lam}: medido")
        axs[0].plot(mus, [mu + lam for mu in mus], ":", color=color, lw=1.2)
    axs[0].set_xlabel("μ (nodos de la cola)")
    axs[0].set_ylabel("vuelta del encuentro")
    axs[0].set_title("El encuentro: el menor múltiplo de λ que es ≥ μ\n(punteada: n = μ + λ, la cota)")
    axs[0].legend(frameon=False, fontsize=8.5, loc="upper left")

    N = 30
    m = np.zeros((N, N + 1))
    for lam in range(1, N + 1):
        for mu in range(0, N + 1):
            cab, _ = construir(mu, lam)
            m[lam - 1, mu] = floyd(cab)["iteraciones"] / (mu + lam)
    im = axs[1].imshow(m, origin="lower", aspect="auto", cmap="viridis", extent=[-0.5, N + 0.5, 0.5, N + 0.5],
                       vmin=0, vmax=1)
    axs[1].set_xlabel("μ (nodos de la cola)")
    axs[1].set_ylabel("λ (nodos del ciclo)")
    axs[1].set_title("k* / n con n = μ + λ: es 1 exactamente solo si μ = 0 (lista circular);\ncon cola larga y ciclo corto se acerca a 1 sin llegar (k* ≥ μ)", fontsize=9.5)
    axs[1].grid(False)
    fig.colorbar(im, ax=axs[1], label="k* / n")
    guardar(fig, "ej05_fig2_encuentro.png")


# ---------------------------------------------------------------------------
# Figura 3: el costo
# ---------------------------------------------------------------------------
def figura_costo():
    fig, axs = plt.subplots(1, 2, figsize=(12.5, 4.8))
    ns = list(range(1, 61))
    sin, circ, tail = [], [], []
    for n in ns:
        cab, _ = construir(n, 0)
        sin.append(floyd(cab)["derefs"])
        cab, _ = construir(0, n)
        circ.append(floyd(cab)["derefs"])
        peores = []
        for mu in range(1, n):
            c, _ = construir(mu, n - mu)
            peores.append(floyd(c)["derefs"])
        tail.append(max(peores) if peores else np.nan)
    axs[0].plot(ns, circ, "s", color=ROJO, ms=4, label="lista circular (peor caso): 3n")
    axs[0].plot(ns, tail, "^", color=NARANJA, ms=4, label="peor caso con cola (μ ≥ 1)")
    axs[0].plot(ns, sin, "o", color=AZUL, ms=4, label="sin ciclo: 3⌊n/2⌋ + (n mod 2)")
    axs[0].plot(ns, ns, "--", color=VERDE, lw=2, label="cota mínima (sin ciclo): n desreferencias")
    axs[0].set_xlabel("n (nodos)")
    axs[0].set_ylabel("desreferencias de  .sig")
    axs[0].set_title("Costo exacto medido de Floyd")
    axs[0].legend(frameon=False, fontsize=9, loc="upper left")

    tamanos = [2 ** j for j in range(6, 15)]
    memoria_floyd = [2 * 8] * len(tamanos)          # dos punteros
    axs[1].loglog(tamanos, [8 * n for n in tamanos], "o-", color=ROJO, lw=2, label="conjunto de visitados: Θ(n)")
    axs[1].loglog(tamanos, memoria_floyd, "s-", color=VERDE, lw=2, label="Floyd: 2 punteros, O(1)")
    axs[1].set_xlabel("n (nodos)")
    axs[1].set_ylabel("memoria extra (bytes, modelo: 8 por puntero)")
    axs[1].set_title("Memoria: constante frente a lineal")
    axs[1].legend(frameon=False, fontsize=9, loc="upper left")
    guardar(fig, "ej05_fig3_costo.png")


# ---------------------------------------------------------------------------
# Figura 4: qué ven las pruebas
# ---------------------------------------------------------------------------
def figura_errores():
    rng = random.Random(22)
    ks = [1, 2, 3, 5, 10, 30, 100, 1000, 10 ** 6, None]
    etiquetas = ["1", "2", "3", "5", "10", "30", "100", "10³", "10⁶", "todos\ndistintos"]
    tasas = []
    for k in ks:
        malos = 0
        for _ in range(2000):
            valores = list(range(20)) if k is None else [rng.randrange(k) for _ in range(20)]
            cab, _ = construir(20, 0, valores)
            malos += floyd_por_valor(cab)
        tasas.append(100 * malos / 2000)
    print("tasas por valor (k, %):", [(k, round(t, 1)) for k, t in zip(ks, tasas)])
    fig, axs = plt.subplots(1, 2, figsize=(13.5, 4.9), gridspec_kw={"width_ratios": [1.15, 1]})
    print("tasas:", [(k, t) for k, t in zip(ks, tasas)])
    axs[0].plot(range(len(ks)), tasas, "o-", color=ROJO, lw=2.2)
    axs[0].set_xticks(range(len(ks)))
    axs[0].set_xticklabels(etiquetas)
    axs[0].set_xlabel("cantidad de valores distintos que usa el generador de pruebas")
    axs[0].set_ylabel("% de listas SIN ciclo (20 nodos) en que dice «hay ciclo»")
    axs[0].set_title("Error 1: comparar valores en vez de nodos.\nUna batería con valores todos distintos no lo ve nunca")
    axs[0].set_ylim(-3, 105)

    ns = list(range(0, 21))
    filas = [("sin ciclo", lambda n: construir(n, 0)[0]),
             ("con ciclo\n(circular, n nodos)", lambda n: construir(0, n)[0] if n > 0 else None)]
    M = np.zeros((len(filas), len(ns)))
    for i, (_, mk) in enumerate(filas):
        for j, n in enumerate(ns):
            cab = mk(n)
            try:
                floyd_sin_chequeo(cab)
                M[i, j] = 0
            except AttributeError:
                M[i, j] = 1
    axs[1].imshow(M, cmap=ListedColormap(["#dff0e6", ROJO]), vmin=0, vmax=1, aspect="auto")
    axs[1].set_xticks(range(len(ns)))
    axs[1].set_xticklabels(ns)
    axs[1].set_yticks(range(len(filas)))
    axs[1].set_yticklabels([f[0] for f in filas])
    for i in range(len(filas)):
        for j in range(len(ns)):
            axs[1].text(j, i, "✗" if M[i, j] else "✓", ha="center", va="center", fontsize=9,
                        color="white" if M[i, j] else "black")
    axs[1].set_xlabel("n (nodos)")
    axs[1].set_title("Error 2: sin mirar el siguiente de la liebre.\nSe rompe exactamente con las listas sin ciclo de largo impar")
    axs[1].grid(False)
    guardar(fig, "ej05_fig4_errores.png")


if __name__ == "__main__":
    figura_rho()
    figura_encuentro()
    figura_costo()
    figura_errores()
