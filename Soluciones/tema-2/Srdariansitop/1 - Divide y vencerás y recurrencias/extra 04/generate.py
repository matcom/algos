"""Ejercicio 4 (tema 2, clase 1): T(n) = T(n/3) + T(2n/3) + n es Omega(n log n).

Modelo real: T(n) = T(n/3) + T(2n/3) + n para n >= 1 y T(n) = 0 para 0 <= n < 1
(cualquier base no negativa solo suma). Un nodo del árbol es una palabra en {1, 2}^i:
el hijo 1 tiene tamaño s/3 y el hijo 2, 2s/3. Un nodo de tamaño s es interno si s >= 1.
"""
import math
import os
from math import comb

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import Rectangle

OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: azul = nivel completo (todos sus nodos son internos), naranja = nivel
# incompleto (alguna rama ya se acabó), gris claro = hueco de las ramas terminadas,
# verde = cota inferior, rojo = cota superior.
AZUL, NARANJA, GRIS, VERDE, ROJO = "#2f6fdd", "#e08a1e", "#d5dde8", "#2e9e5b", "#d64545"


def tamano(n, a, b):
    """Tamaño de un nodo con a pasos 'tercio' y b pasos 'dos tercios'."""
    return n * 2 ** b / 3 ** (a + b)          # así n = 3^k da tamaños exactos


def T_exacto(n):
    """T(n) con base 0: suma de los tamaños de todos los nodos internos.

    Los nodos con a pasos de 1/3 y b de 2/3 son C(a+b, a) y todos tienen el mismo tamaño.
    """
    total = 0.0
    a = 0
    while tamano(n, a, 0) >= 1:
        b = 0
        while tamano(n, a, b) >= 1:
            total += comb(a + b, a) * tamano(n, a, b)
            b += 1
        a += 1
    return total


def T_recursivo(n):
    return 0.0 if n < 1 else T_recursivo(n / 3) + T_recursivo(2 * n / 3) + n


def trabajo_nivel(n, i):
    return sum(comb(i, a) * tamano(n, a, i - a) for a in range(i + 1) if tamano(n, a, i - a) >= 1)


def nivel_completo(n, i):
    """¿Los 2^i nodos del nivel i son internos? El más chico mide n/3^i."""
    return tamano(n, i, 0) >= 1


def comprobar():
    for n in [1, 1.5, 2.9, 3, 10, 81, 100, 1000, 12345.6]:
        assert abs(T_exacto(n) - T_recursivo(n)) <= 1e-6 * max(1, T_exacto(n)), n
    print("T_exacto (conteo por combinatoria) = T_recursivo en 9 valores de prueba")
    peor_inf, peor_sust = math.inf, math.inf
    n = 1.0
    while n <= 1e9:
        t = T_exacto(n)
        L3 = math.floor(math.log(n, 3) + 1e-12)
        assert t >= n * (L3 + 1) - 1e-6 * t, n                        # teorema 2
        assert t >= n * math.log(n, 3) + (2 * n / 3) * math.log(2, 3) * (n >= 3) - 1e-6 * t
        assert t <= n * (math.floor(math.log(n, 1.5)) + 1) + 1e-6 * t  # cota superior (base 0)
        peor_inf = min(peor_inf, t / (n * (L3 + 1)))
        if n >= 3:
            peor_sust = min(peor_sust, (t - n * math.log(n, 3)) / n)
        n *= 1.0137
    print(f"1 <= n <= 1e9 (~1500 valores): T(n) >= n(⌊log3 n⌋+1) "
          f"(mín. cociente {peor_inf:.4f}), T(n) >= n log3 n + (2n/3) log3 2, "
          f"T(n) <= n(⌊log_1.5 n⌋+1)")
    print(f"  mín. de (T(n) - n log3 n)/n para n >= 3: {peor_sust:.4f}  "
          f"(la sustitución garantiza {(2 / 3) * math.log(2, 3):.4f})")


# ----------------------------------------------------------------------------
def nodos_nivel(n, i):
    """Lista de (inicio, tamaño, interno) del nivel i, en orden, como franjas de ancho n.

    Cada nodo de tamaño s ocupa [x, x+s); sus hijos ocupan [x, x+s/3) y [x+s/3, x+s).
    Solo se generan hijos de nodos internos (tamaño >= 1).
    """
    nivel = [(0.0, float(n), n >= 1)]
    for _ in range(i):
        sig = []
        for x, s, interno in nivel:
            if interno:
                sig.append((x, s / 3, s / 3 >= 1))
                sig.append((x + s / 3, 2 * s / 3, 2 * s / 3 >= 1))
        nivel = sig
    return nivel


def dibujar_franjas(ax, n, hasta):
    prof = int(math.floor(math.log(n, 1.5))) + 1
    for i in range(min(hasta, prof) + 1):
        completo = nivel_completo(n, i)
        for x, s, interno in nodos_nivel(n, i):
            color = (AZUL if completo else NARANJA) if interno else "#f2f4f7"
            ax.add_patch(Rectangle((x, -i - 0.42), s, 0.84, fc=color, ec="white", lw=0.6))
        tr = trabajo_nivel(n, i)
        ax.text(n * 1.01, -i, f"nivel {i}: trabaja {tr:.0f}" + ("  = n" if completo else ""),
                va="center", fontsize=9, color=AZUL if completo else NARANJA)
    L3 = math.floor(math.log(n, 3) + 1e-12)
    ax.axhline(-L3 - 0.5, color=VERDE, lw=2, ls="--")
    ax.text(n * 1.01, -L3 - 0.5, f"↑ niveles 0..⌊log₃ n⌋ = {L3}: completos",
            va="center", fontsize=9.5, color=VERDE, fontweight="bold",
            bbox=dict(fc="white", ec="none", pad=1))
    ax.set_xlim(0, n * 1.3)
    ax.set_ylim(-prof - 0.8, 0.8)
    ax.set_yticks([-i for i in range(prof + 1)])
    ax.set_yticklabels([str(i) for i in range(prof + 1)])
    ax.set_ylabel("nivel")
    ax.set_xlabel("posición en [0, n): cada nodo es un tramo de largo igual a su tamaño")


def fig1():
    n = 81
    fig, ax = plt.subplots(figsize=(14, 7.5))
    dibujar_franjas(ax, n, 99)
    ax.set_title(f"T(n) = T(n/3) + T(2n/3) + n con n = {n}, en franjas: azul = nivel completo, "
                 f"naranja = ya faltan ramas, gris claro = hojas (tamaño < 1)\n"
                 f"último nodo interno de la rama siempre-1/3: nivel ⌊log₃ {n}⌋ = "
                 f"{math.floor(math.log(n, 3) + 1e-12)};  de la rama siempre-2/3: nivel "
                 f"⌊log_(3/2) {n}⌋ = {math.floor(math.log(n, 1.5))}", fontsize=12)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_arbol_en_franjas.png"), dpi=130)
    plt.close(fig)


def fig2():
    n = 3 ** 8
    prof = int(math.floor(math.log(n, 1.5))) + 1
    niveles = list(range(prof + 1))
    w = [trabajo_nivel(n, i) for i in niveles]
    cols = [AZUL if nivel_completo(n, i) else NARANJA for i in niveles]
    fig, ax = plt.subplots(figsize=(12, 4.8))
    ax.bar(niveles, w, color=cols)
    ax.axhline(n, color=GRIS, ls="--")
    ax.set_xlabel("nivel i")
    ax.set_ylabel("trabajo del nivel")
    ax.set_title(f"n = 3^8 = {n}: los niveles 0..8 trabajan exactamente n (azul); después el "
                 f"trabajo decae (naranja)\nsuma de los azules = 9n = {9 * n}  ≤  T(n) = "
                 f"{T_exacto(n):.0f}", fontsize=12)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_trabajo_por_nivel.png"), dpi=130)
    plt.close(fig)


def fig3():
    ns = [1.0]
    while ns[-1] < 1e9:
        ns.append(ns[-1] * 1.05)
    r = [T_exacto(n) / n for n in ns]
    fig, ax = plt.subplots(figsize=(12, 5.2))
    ax.plot(ns, [math.log(n, 1.5) + 1 for n in ns], color=ROJO, lw=2,
            label="log_{3/2} n + 1  (cota superior: niveles de la rama más larga)")
    ax.plot(ns, r, color=AZUL, lw=2.5, label="T(n)/n  (exacto, base 0)")
    ax.plot(ns, [math.floor(math.log(n, 3) + 1e-12) + 1 for n in ns], color=VERDE, lw=1.5,
            drawstyle="steps-post", label="⌊log₃ n⌋ + 1  (niveles completos: teorema 2)")
    ax.plot(ns, [math.log(n, 3) for n in ns], "--", color=VERDE, lw=1.5, label="log₃ n")
    ax.set_xscale("log")
    ax.set_xlabel("n")
    ax.set_ylabel("T(n) / n")
    ax.set_title("T(n)/n queda entre log₃ n y log_{3/2} n + 1: T(n) = Θ(n log n)", fontsize=12)
    ax.legend(loc="upper left")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_cotas.png"), dpi=130)
    plt.close(fig)


def fig4():
    n = 81
    prof = int(math.floor(math.log(n, 1.5))) + 1
    fig, ax = plt.subplots(figsize=(12, 6.5))

    def cuadro(t):
        ax.clear()
        hasta = min(t, prof)
        dibujar_franjas(ax, n, hasta)
        completos = sum(1 for i in range(hasta + 1) if nivel_completo(n, i))
        acum = sum(trabajo_nivel(n, i) for i in range(hasta + 1))
        ax.set_title(f"n = {n}, niveles 0..{hasta}: {completos} niveles completos aportan "
                     f"{completos}·n = {completos * n};  trabajo acumulado {acum:.0f}",
                     fontsize=11)

    anim = FuncAnimation(fig, cuadro, frames=prof + 4, interval=800)
    anim.save(os.path.join(OUT, "fig4_niveles_animados.gif"), writer=PillowWriter(fps=1.2), dpi=70)
    plt.close(fig)


if __name__ == "__main__":
    comprobar()
    n = 81
    print(f"n = 81: niveles completos 0..{math.floor(math.log(n, 3))}, rama 1/3 termina en el "
          f"nivel {math.floor(math.log(n, 3)) + 1}, rama 2/3 en el {math.floor(math.log(n, 1.5)) + 1}")
    print("  trabajo por nivel:", [round(trabajo_nivel(n, i), 2) for i in range(13)])
    print(f"  T(81) = {T_exacto(81):.3f},  81·5 = {81 * 5},  81·log3(81) = {81 * 4}")
    n = 3 ** 8
    print(f"n = 3^8 = {n}: T(n) = {T_exacto(n):.1f}, 9n = {9 * n}, "
          f"n·log_1.5 n = {n * math.log(n, 1.5):.1f}")
    fig1()
    fig2()
    fig3()
    fig4()
    print("figuras generadas en", OUT)
