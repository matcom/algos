"""Ejercicio 7 (tema 2, clase 2): FFT de base 3 (n = 3^k).

Implementa fft3 en dos versiones (la combinación directa y la que usa 1 + ω₃ + ω₃² = 0),
las compara con la dft del capítulo, comprueba el lema del tercio, y cuenta las
multiplicaciones por nivel y en total, contra la FFT de base 2.
"""
import cmath
import functools
import math
import os
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

print = functools.partial(print, flush=True)
OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: un color por resto módulo 3 (azul = 0, naranja = 1, verde = 2),
# gris = círculo y líneas de referencia, rojo = la FFT de base 2 para comparar.
C0, C1, C2, GRIS, ROJO = "#2f6fdd", "#e08a1e", "#2e9e5b", "#b8c0c8", "#d64545"
COLORES = [C0, C1, C2]


def raiz(n, k):
    return cmath.exp(2j * math.pi * k / n)


def dft(a, signo=1):
    n = len(a)
    return [sum(a[j] * raiz(n, signo * j * k) for j in range(n)) for k in range(n)]


# ----------------------------------------------------------------------------
# Contadores
# ----------------------------------------------------------------------------
class Cuenta:
    def __init__(self):
        self.giro = {}        # nivel (tamaño n) -> multiplicaciones por ω_n^k
        self.const = {}       # nivel -> multiplicaciones por constantes (ω₃, ω₃², 1/2, i√3/2)

    def suma(self, d, n, c=1):
        d[n] = d.get(n, 0) + c


W3 = raiz(3, 1)
MEDIO_SQRT3 = 1j * math.sqrt(3) / 2


def fft3(a, cuenta=None):
    """Combinación directa: seis multiplicaciones por cada k."""
    n = len(a)
    if n == 1:
        return a[:]
    Y0, Y1, Y2 = fft3(a[0::3], cuenta), fft3(a[1::3], cuenta), fft3(a[2::3], cuenta)
    y = [0] * n
    t = n // 3
    for k in range(t):
        t1 = raiz(n, k) * Y1[k]
        t2 = raiz(n, 2 * k) * Y2[k]
        y[k] = Y0[k] + t1 + t2
        y[k + t] = Y0[k] + W3 * t1 + W3 * W3 * t2
        y[k + 2 * t] = Y0[k] + W3 * W3 * t1 + W3 * t2
        if cuenta:
            cuenta.suma(cuenta.giro, n, 2)
            cuenta.suma(cuenta.const, n, 4)
    return y


def fft3_rapida(a, cuenta=None):
    """Con 1 + ω₃ + ω₃² = 0: s = t1 + t2, d = t1 - t2, dos multiplicaciones por constantes."""
    n = len(a)
    if n == 1:
        return a[:]
    Y0, Y1, Y2 = (fft3_rapida(a[0::3], cuenta), fft3_rapida(a[1::3], cuenta),
                  fft3_rapida(a[2::3], cuenta))
    y = [0] * n
    t = n // 3
    for k in range(t):
        t1 = raiz(n, k) * Y1[k]
        t2 = raiz(n, 2 * k) * Y2[k]
        s, d = t1 + t2, t1 - t2
        u, v = Y0[k] - 0.5 * s, MEDIO_SQRT3 * d
        y[k], y[k + t], y[k + 2 * t] = Y0[k] + s, u + v, u - v
        if cuenta:
            cuenta.suma(cuenta.giro, n, 2)
            cuenta.suma(cuenta.const, n, 2)
    return y


def fft2(a, cuenta=None):
    n = len(a)
    if n == 1:
        return a[:]
    P, I = fft2(a[0::2], cuenta), fft2(a[1::2], cuenta)
    y = [0] * n
    for k in range(n // 2):
        tt = raiz(n, k) * I[k]
        y[k], y[k + n // 2] = P[k] + tt, P[k] - tt
        if cuenta:
            cuenta.suma(cuenta.giro, n, 1)
    return y


def comprobar():
    rng = random.Random(7)
    for n in [1, 3, 9, 27, 81, 243, 729]:
        a = [complex(rng.uniform(-1, 1), rng.uniform(-1, 1)) for _ in range(n)]
        d = dft(a)
        e1 = max(abs(u - v) for u, v in zip(fft3(a), d))
        e2 = max(abs(u - v) for u, v in zip(fft3_rapida(a), d))
        assert e1 < 1e-9 and e2 < 1e-9
    print("fft3 == fft3_rapida == dft para n = 1, 3, ..., 729")

    # lema del tercio
    for n in [3, 9, 27, 81, 243]:
        for k in range(n):
            assert abs(raiz(n, k + n // 3) - raiz(n, k) * W3) < 1e-12 if k + n // 3 < 10 ** 9 else True
            assert abs(raiz(n, k) ** 3 - raiz(n // 3, k % (n // 3))) < 1e-9
        destinos = [round(((cmath.phase(raiz(n, k) ** 3) / (2 * math.pi)) * (n // 3))) % (n // 3)
                    for k in range(n)]
        assert all(destinos.count(j) == 3 for j in range(n // 3))
    print("lema del tercio: ω_n^(k+n/3) = ω₃·ω_n^k y los cubos caen tres veces en cada raíz n/3-ésima, "
          "n = 3 a 243")

    # ejemplo a mano: n = 3 y n = 9
    print("DFT de (1, 2, 3):", [complex(round(z.real, 6), round(z.imag, 6)) for z in fft3([1, 2, 3])])
    print("   -3/2 - (√3/2)i =", complex(-1.5, -math.sqrt(3) / 2))
    a9 = [1, 0, 0, 1, 0, 0, 1, 0, 0]
    print("DFT de 1 + x³ + x⁶ (n = 9):", [complex(round(z.real, 6), round(z.imag, 6)) for z in fft3(a9)])
    a9 = list(range(1, 10))
    Y0, Y1, Y2 = fft3(a9[0::3]), fft3(a9[1::3]), fft3(a9[2::3])
    print("n = 9, a = 1..9: subproblemas A0 =", a9[0::3], "A1 =", a9[1::3], "A2 =", a9[2::3])
    print("   Y0 =", [complex(round(z.real, 4), round(z.imag, 4)) for z in Y0])
    y = fft3(a9)
    print("   y_0, y_3, y_6 =", [complex(round(y[k].real, 4), round(y[k].imag, 4)) for k in (0, 3, 6)],
          "(con Y0_0 = 12, Y1_0 = 15, Y2_0 = 18: 45, 12 + 15ω₃ + 18ω₃², 12 + 15ω₃² + 18ω₃)")

    # conteos
    print("\nmultiplicaciones (n = 3^k): por nivel y totales")
    filas = []
    for k in range(1, 9):
        n = 3 ** k
        a = [rng.uniform(-1, 1) for _ in range(n)]
        c1, c2 = Cuenta(), Cuenta()
        fft3(a, c1)
        fft3_rapida(a, c2)
        niveles = sorted(c1.giro)
        assert all(c1.giro[m] == 2 * n // 3 and c1.const[m] == 4 * n // 3 for m in niveles)
        assert all(c2.giro[m] == 2 * n // 3 and c2.const[m] == 2 * n // 3 for m in niveles)
        tot1 = sum(c1.giro.values()) + sum(c1.const.values())
        tot2 = sum(c2.giro.values()) + sum(c2.const.values())
        giros = sum(c2.giro.values())
        assert tot1 == 2 * n * k and tot2 == 4 * n * k // 3 and giros == 2 * n * k // 3
        filas.append((n, k, tot1, tot2, giros))
        print(f"n = 3^{k} = {n}: {len(niveles)} niveles; por nivel: directa {2 * n // 3} giros + "
              f"{4 * n // 3} constantes = {2 * n}; rápida {2 * n // 3} + {2 * n // 3} = {4 * n // 3}; "
              f"totales {tot1} y {tot2}")
    print("todas: giros por nivel = 2n/3; directa 2n por nivel; rápida 4n/3 por nivel")
    # base 2
    base2 = []
    for e in range(1, 14):
        n = 2 ** e
        c = Cuenta()
        fft2([0.0] * n, c)
        tot = sum(c.giro.values())
        assert tot == n * e // 2
        base2.append((n, tot))
    print("base 2: (n/2)·log2 n multiplicaciones, n = 2 a 2^13")
    print(f"en unidades de n·log2 n: base 2 = 0.5; base 3 directa = 2/log2 3 = {2 / math.log2(3):.3f}; "
          f"base 3 rápida = (4/3)/log2 3 = {4 / 3 / math.log2(3):.3f}; solo giros = (2/3)/log2 3 = "
          f"{2 / 3 / math.log2(3):.3f}")
    return filas, base2


# ----------------------------------------------------------------------------
# Figuras
# ----------------------------------------------------------------------------
def fig1():
    """Las 9 raíces novenas y sus cubos: cada raíz cúbica recibe tres."""
    fig, axs = plt.subplots(1, 2, figsize=(11, 5.4))
    ts = [i / 200 * 2 * math.pi for i in range(201)]
    for ax in axs:
        ax.plot([math.cos(t) for t in ts], [math.sin(t) for t in ts], color=GRIS)
        ax.set_aspect("equal")
        ax.set_xlim(-1.5, 1.5)
        ax.set_ylim(-1.5, 1.5)
        ax.axis("off")
    for k in range(9):
        z = raiz(9, k)
        col = COLORES[k % 3]
        axs[0].scatter([z.real], [z.imag], s=110, color=col, zorder=3)
        axs[0].annotate(f"ω⁹^{k}".replace("ω⁹", "ω₉"), (z.real, z.imag), xytext=(1.22 * z.real, 1.22 * z.imag),
                        ha="center", va="center", fontsize=10, color=col)
    for j in range(3):
        z = raiz(3, j)
        axs[1].scatter([z.real], [z.imag], s=160, color=COLORES[j], zorder=3)
        ks = [k for k in range(9) if k % 3 == j]
        axs[1].annotate(f"ω₃^{j}\n" + ("cubos de" if j == 0 else "← cubos de") + f" ω₉^{ks[0]}, ω₉^{ks[1]}, ω₉^{ks[2]}", (z.real, z.imag),
                        xytext=(0.15, 0.35) if j == 0 else (1.3 * z.real, 1.3 * z.imag), ha="center",
                        va="center", fontsize=9, color=COLORES[j])
    axs[0].set_title("Las 9 raíces novenas, por color según k mod 3", fontsize=10)
    axs[1].set_title("Sus cubos: las 3 raíces cúbicas, tres veces cada una", fontsize=10)
    fig.suptitle("Lema del tercio: (ω₉^k)³ = ω₃^k, y k, k + 3, k + 6 van al mismo punto", fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_lema_del_tercio.png"), dpi=130)
    plt.close(fig)


def fig2():
    """La mariposa de base 3: Y0_k, Y1_k, Y2_k -> y_k, y_{k+n/3}, y_{k+2n/3}."""
    fig, ax = plt.subplots(figsize=(11, 5.6))
    ax.axis("off")
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 6)
    ent = [("Y⁽⁰⁾_k", 5), ("ω_n^k · Y⁽¹⁾_k = t₁", 3), ("ω_n^{2k} · Y⁽²⁾_k = t₂", 1)]
    sal = [("y_k = Y⁽⁰⁾_k + t₁ + t₂", 5), ("y_{k+n/3} = Y⁽⁰⁾_k + ω₃ t₁ + ω₃² t₂", 3),
           ("y_{k+2n/3} = Y⁽⁰⁾_k + ω₃² t₁ + ω₃ t₂", 1)]
    coef = [[1, 1, 1], [1, "ω₃", "ω₃²"], [1, "ω₃²", "ω₃"]]
    for i, (txt, yy) in enumerate(ent):
        ax.text(0.2, yy, txt, fontsize=10, va="center", color=COLORES[i],
                bbox=dict(boxstyle="round", fc="white", ec=COLORES[i]))
    for o, (txt, yy) in enumerate(sal):
        ax.text(7.2, yy, txt, fontsize=10, va="center",
                bbox=dict(boxstyle="round", fc="#f4f4f4", ec="#888"))
        for i, (_, yi) in enumerate(ent):
            ax.annotate("", xy=(7.1, yy), xytext=(2.7, yi),
                        arrowprops=dict(arrowstyle="->", color=COLORES[i], lw=1.2, alpha=0.8))
            c = coef[o][i]
            if c != 1:
                xm, ym = 2.7 + 0.62 * (7.1 - 2.7), yi + 0.62 * (yy - yi)
                ax.text(xm, ym, c, fontsize=9, color=COLORES[i], ha="center",
                        bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none"))
    ax.text(5.5, 0.15, "Con s = t₁ + t₂, d = t₁ − t₂:  y_k = Y⁽⁰⁾ + s,  y_{k+n/3} = Y⁽⁰⁾ − s/2 + (i√3/2) d,  "
            "y_{k+2n/3} = Y⁽⁰⁾ − s/2 − (i√3/2) d", ha="center", fontsize=9)
    ax.set_title("La combinación de base 3 para un k < n/3 (la «mariposa» de tres entradas)", fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_mariposa_de_tres.png"), dpi=130)
    plt.close(fig)


def fig3(filas, base2):
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.semilogx([n for n, _ in base2], [t / (n * math.log2(n)) for n, t in base2], "o-", color=ROJO,
                base=2, label="base 2: n/2 por nivel")
    ns = [f[0] for f in filas]
    ax.semilogx(ns, [f[2] / (f[0] * math.log2(f[0])) for f in filas], "s-", color=C1, base=2,
                label="base 3 directa: 2n por nivel")
    ax.semilogx(ns, [f[3] / (f[0] * math.log2(f[0])) for f in filas], "^-", color=C2, base=2,
                label="base 3 con 1 + ω₃ + ω₃² = 0: 4n/3 por nivel")
    ax.semilogx(ns, [f[4] / (f[0] * math.log2(f[0])) for f in filas], "d--", color=C0, base=2,
                label="base 3, solo los giros ω_n^k: 2n/3 por nivel")
    ax.set_ylim(0, 1.5)
    ax.set_xlabel("n")
    ax.set_ylabel("multiplicaciones / (n log₂ n)")
    ax.set_title("Multiplicaciones contadas, en unidades de n log₂ n (constantes: 0,5; 1,26; 0,84; 0,42)",
                 fontsize=10)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_multiplicaciones.png"), dpi=130)
    plt.close(fig)


def fig4():
    """GIF: los niveles del árbol de recursión para n = 27, con 2n/3 giros por nivel."""
    n = 27
    fig, ax = plt.subplots(figsize=(11, 4.6))

    def indices(nivel):
        grupos = [list(range(n))]
        for _ in range(nivel):
            grupos = [g[r::3] for g in grupos for r in range(3)]
        return grupos

    def frame(nivel):
        ax.clear()
        ax.axis("off")
        ax.set_xlim(-0.5, n + 2)
        ax.set_ylim(-0.5, 4.5)
        for lv in range(nivel + 1):
            grupos = indices(lv)
            x = 0
            for gi, g in enumerate(grupos):
                for idx in g:
                    col = COLORES[(idx // (3 ** (lv - 1))) % 3] if lv > 0 else "#888"
                    ax.add_patch(plt.Rectangle((x, 3.6 - lv), 0.9, 0.7, color=col, alpha=0.85))
                    ax.text(x + 0.45, 3.95 - lv, str(idx), ha="center", va="center", fontsize=6, color="white")
                    x += 1
                x += 0  # sin separación: las posiciones coinciden con el orden de las hojas
            tam = n // 3 ** lv
            if lv > 0:
                ax.text(n + 0.3, 3.95 - lv, f"{3 ** lv} subproblemas de {tam}", fontsize=8, va="center")
            else:
                ax.text(n + 0.3, 3.95, "n = 27", fontsize=8, va="center")
        giros = 2 * n // 3
        ax.set_title(f"Nivel {nivel}: partir por el resto módulo 3. Al combinar cada nivel: "
                     f"{3 ** max(nivel - 1, 0)} × ({n // 3 ** max(nivel - 1, 0)}/3) × 2 = {giros} giros"
                     if nivel else "n = 27 = 3³: tres niveles de combinación, 2n/3 = 18 giros cada uno",
                     fontsize=10)
        return []

    anim = FuncAnimation(fig, frame, frames=4)
    anim.save(os.path.join(OUT, "fig4_niveles.gif"), writer=PillowWriter(fps=0.7), dpi=80)
    plt.close(fig)


if __name__ == "__main__":
    filas, base2 = comprobar()
    fig1()
    fig2()
    fig3(filas, base2)
    fig4()
