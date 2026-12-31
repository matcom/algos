"""Ejercicio 4 (tema 2, clase 2): NTT de tamaño 2^23 (y no 2^24) módulo 998244353,
y una raíz de orden exactamente 8.

Comprueba que P es primo, factoriza P - 1, construye ω de orden 2^23 y ω de orden 8
a partir de g = 3 (la raíz primitiva que da `raiz_primitiva` de la §11), comprueba
sus órdenes exactos y corre la NTT de la §11 con la raíz de orden 8.
"""
import functools
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

print = functools.partial(print, flush=True)
OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: azul = potencias de ω, rojo = -1, verde = 1, gris = círculo de referencia.
AZUL, ROJO, VERDE, GRIS, NARANJA = "#2f6fdd", "#d64545", "#2e9e5b", "#c9d0d6", "#e08a1e"

P = 998244353


# ----------------------------------------------------------------------------
# Código del capítulo (§11)
# ----------------------------------------------------------------------------
def factores_primos(n):
    f, q = [], 2
    while q * q <= n:
        if n % q == 0:
            f.append(q)
            while n % q == 0:
                n //= q
        q += 1
    return f + [n] if n > 1 else f


def raiz_primitiva(p):
    g = 2
    while any(pow(g, (p - 1) // q, p) == 1 for q in factores_primos(p - 1)):
        g += 1
    return g


def ntt(a, w, p):
    n = len(a)
    if n == 1:
        return a[:]
    pares, impares = ntt(a[0::2], w * w % p, p), ntt(a[1::2], w * w % p, p)
    y, x = [0] * n, 1
    for k in range(n // 2):
        t = x * impares[k] % p
        y[k], y[k + n // 2] = (pares[k] + t) % p, (pares[k] - t) % p
        x = x * w % p
    return y


def ingenua(a, b):
    c = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            c[i + j] += x * y
    return c


# ----------------------------------------------------------------------------
# Utilidades
# ----------------------------------------------------------------------------
def es_primo(n):
    if n < 2:
        return False
    q = 2
    while q * q <= n:
        if n % q == 0:
            return False
        q += 1
    return True


def orden(w, p, cota):
    """El orden de w en Z_p*, sabiendo que divide a `cota` (búsqueda por divisores)."""
    divisores = sorted(d for d in range(1, cota + 1) if cota % d == 0)
    return next(d for d in divisores if pow(w, d, p) == 1)


def v2(n):
    k = 0
    while n % 2 == 0:
        n //= 2
        k += 1
    return k


def comprobar():
    print(f"P = {P}; ¿primo? {es_primo(P)} (división hasta sqrt(P) = {math.isqrt(P)})")
    print(f"P - 1 = {P - 1} = 119 · 2^23: {P - 1 == 119 * 2 ** 23}; 119 = {factores_primos(119)} "
          f"(7 · 17, impar)")
    print(f"primos que dividen a P - 1: {factores_primos(P - 1)}; la mayor potencia de 2 que divide "
          f"a P - 1 es 2^{v2(P - 1)}")
    print(f"(P - 1) mod 2^23 = {(P - 1) % 2 ** 23};  (P - 1) mod 2^24 = {(P - 1) % 2 ** 24}")
    g = raiz_primitiva(P)
    print(f"raíz primitiva de la §11: g = {g}")
    # ω de orden 2^23, sin usar el teorema de la raíz primitiva: basta ω^(2^22) = -1
    w23 = pow(g, 119, P)
    print(f"ω_(2^23) = g^119 = {w23};  ω^(2^22) = {pow(w23, 2 ** 22, P)} (= P - 1 = -1);  "
          f"ω^(2^23) = {pow(w23, 2 ** 23, P)}")
    # Fermat
    print(f"Fermat: 3^(P-1) mod P = {pow(3, P - 1, P)}")
    # inverso de 2^23
    inv = pow(2 ** 23, P - 2, P)
    print(f"2^23 es invertible: 2^23 · {inv} mod P = {2 ** 23 * inv % P}")

    # raíz de orden 8
    w8 = pow(g, (P - 1) // 8, P)
    pot = [pow(w8, k, P) for k in range(9)]
    print(f"ω_8 = g^((P-1)/8) = 3^{(P - 1) // 8} mod P = {w8}")
    print("potencias ω_8^k, k = 0..8:", pot)
    print(f"ω^2 = {pot[2]}, ω^4 = {pot[4]} (= P - 1 = -1), ω^8 = {pot[8]}")
    assert pot[8] == 1 and pot[4] == P - 1 and len(set(pot[:8])) == 8
    print(f"orden exacto (búsqueda entre los divisores de 8): {orden(w8, P, 8)}")
    print(f"también ω_8 = (ω_(2^23))^(2^20): {pow(w23, 2 ** 20, P) == w8}")
    # las cuatro raíces de orden exactamente 8
    exactas = [pot[k] for k in range(8) if math.gcd(k, 8) == 1]
    print(f"raíces de orden exactamente 8 (ω^k con k impar): {exactas}; órdenes "
          f"{[orden(x, P, 8) for x in exactas]}")
    print(f"ω^2 = {pot[2]} hace de i: (ω^2)^2 = {pow(pot[2], 2, P)} = -1")
    # NTT de tamaño 8 con esta raíz, contra la ingenua
    a = [1, 2, 3, 4, 0, 0, 0, 0]
    b = [5, 6, 7, 0, 0, 0, 0, 0]
    fa, fb = ntt(a, w8, P), ntt(b, w8, P)
    c = ntt([u * v % P for u, v in zip(fa, fb)], pow(w8, P - 2, P), P)
    c = [x * pow(8, P - 2, P) % P for x in c]
    print(f"NTT de tamaño 8 con ω_8: (1+2x+3x²+4x³)(5+6x+7x²) = {c[:6]}; ingenua = {ingenua([1, 2, 3, 4], [5, 6, 7])}")
    assert c[:6] == ingenua([1, 2, 3, 4], [5, 6, 7])
    # el assert de multiplicar_ntt de la §11
    for e in (22, 23, 24, 25):
        N = 2 ** e
        print(f"N = 2^{e}: (P - 1) % N == 0 es {(P - 1) % N == 0}")
    return w8, pot, w23


# ----------------------------------------------------------------------------
# Figuras
# ----------------------------------------------------------------------------
def fig1(w8, pot):
    """Las 8 potencias de ω_8 dispuestas como las raíces octavas del capítulo."""
    fig, ax = plt.subplots(figsize=(8, 8))
    ts = [i / 200 * 2 * math.pi for i in range(201)]
    ax.plot([math.cos(t) for t in ts], [math.sin(t) for t in ts], color=GRIS)
    for k in range(8):
        ang = 2 * math.pi * k / 8
        x, y = math.cos(ang), math.sin(ang)
        col = VERDE if k == 0 else (ROJO if k == 4 else (NARANJA if k % 2 == 0 else AZUL))
        ax.scatter([x], [y], s=120, color=col, zorder=3)
        ax.annotate(f"ω^{k} = {pot[k]}", (x, y), xytext=(1.18 * x + 0.25 * x * abs(x), 1.18 * y), ha="center",
                    va="center", fontsize=10)
    ax.set_xlim(-1.8, 1.8)
    ax.set_ylim(-1.6, 1.6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(f"Las potencias de ω₈ = {w8} en Z_998244353, puestas como las raíces octavas:\n"
                 "verde = 1, rojo = −1 = ω⁴, naranja = ω² y ω⁶ (orden 4), azul = orden exactamente 8",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_potencias_de_w8.png"), dpi=130)
    plt.close(fig)


def fig2(w23):
    """La cadena de cuadrados desde ω de orden 2^23 hasta 1."""
    fig, ax = plt.subplots(figsize=(12, 4.6))
    x = w23
    vals = []
    for e in range(24):
        vals.append((23 - e, x))
        x = x * x % P
    vals.append((None, x))
    for i, (e, v) in enumerate(vals):
        col = VERDE if v == 1 else (ROJO if v == P - 1 else AZUL)
        ax.bar(i, 23 - i + 0.3 if e is not None else 0.3, color=col)
        if i in (0, 1, 2, 20, 21, 22, 23, 24):
            ax.text(i, (23 - i if e is not None else 0) + 0.8, str(v), rotation=90, fontsize=8, ha="center")
    ax.set_xticks(range(25))
    ax.set_xticklabels([f"ω^(2^{i})" if i < 24 else "" for i in range(25)], rotation=90, fontsize=7)
    ax.set_ylabel("log₂ del orden")
    ax.set_ylim(0, 30)
    ax.set_title("Elevar al cuadrado divide el orden entre 2 (lema de la §11): de ω de orden 2²³ a −1 "
                 "(rojo) en 22 cuadrados, y a 1 (verde) en 23", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_cadena_de_cuadrados.png"), dpi=130)
    plt.close(fig)


def fig3(pot):
    """GIF: multiplicar por ω_8 es avanzar un octavo de vuelta, hasta volver a 1."""
    fig, ax = plt.subplots(figsize=(6.5, 6.5))
    ts = [i / 200 * 2 * math.pi for i in range(201)]

    def frame(t):
        ax.clear()
        ax.plot([math.cos(s) for s in ts], [math.sin(s) for s in ts], color=GRIS)
        for k in range(8):
            ang = 2 * math.pi * k / 8
            col = AZUL if k <= t else "#eeeeee"
            ax.scatter([math.cos(ang)], [math.sin(ang)], s=90, color=col, zorder=3)
            if k <= t:
                ax.annotate(str(pot[k]), (math.cos(ang), math.sin(ang)),
                            xytext=(1.25 * math.cos(ang), 1.25 * math.sin(ang)), ha="center", fontsize=9)
        k = t % 8
        ang = 2 * math.pi * k / 8
        ax.scatter([math.cos(ang)], [math.sin(ang)], s=220, facecolors="none", edgecolors=ROJO, lw=2, zorder=4)
        ax.set_xlim(-1.7, 1.7)
        ax.set_ylim(-1.7, 1.7)
        ax.set_aspect("equal")
        ax.axis("off")
        msg = f"ω^{t} = {pot[t]}"
        if t == 4:
            msg += " = −1"
        if t == 8:
            msg += ": vuelve a 1 recién en el paso 8"
        ax.set_title(msg, fontsize=11)
        return []

    anim = FuncAnimation(fig, frame, frames=9)
    anim.save(os.path.join(OUT, "fig3_vuelta_completa.gif"), writer=PillowWriter(fps=1), dpi=80)
    plt.close(fig)


if __name__ == "__main__":
    w8, pot, w23 = comprobar()
    fig1(w8, pot)
    fig2(w23)
    fig3(pot)
