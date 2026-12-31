"""Ejercicio 8 (tema 2, clase 2): búsqueda de un patrón con comodines (el 0) con tres
convoluciones.

S_i = sum_j p_j t_{i+j} (p_j - t_{i+j})^2
    = sum_j p_j^3 t_{i+j} - 2 sum_j p_j^2 t_{i+j}^2 + sum_j p_j t_{i+j}^3,
y p aparece en la posición i si y solo si S_i = 0. Cada suma es una correlación, que es
una convolución con el patrón invertido. Las convoluciones se hacen con la NTT módulo
998244353 de la §11 (exacta mientras S_i < P) y se comparan con la fuerza bruta.
"""
import functools
import itertools
import os
import random
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

print = functools.partial(print, flush=True)
OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: verde = coincide (o comodín), rojo = no coincide, gris = comodín,
# azul = el método con convoluciones, naranja = la fuerza bruta.
VERDE, ROJO, GRIS, AZUL, NARANJA = "#2e9e5b", "#d64545", "#b8c0c8", "#2f6fdd", "#e08a1e"

P = 998244353
G = 3


# ----------------------------------------------------------------------------
# NTT iterativa (la fft_iter de la §9 con la aritmética de la §11)
# ----------------------------------------------------------------------------
def ntt(a, invertir=False):
    n = len(a)
    a = a[:]
    j = 0
    for i in range(1, n):                       # permutación por inversión de bits
        bit = n >> 1
        while j & bit:
            j ^= bit
            bit >>= 1
        j |= bit
        if i < j:
            a[i], a[j] = a[j], a[i]
    m = 2
    while m <= n:
        w = pow(G, (P - 1) // m, P)
        if invertir:
            w = pow(w, P - 2, P)
        h = m // 2
        ws = [1] * h
        for k in range(1, h):
            ws[k] = ws[k - 1] * w % P
        for s in range(0, n, m):
            for k in range(h):
                u, v = a[s + k], a[s + k + h] * ws[k] % P
                a[s + k], a[s + k + h] = (u + v) % P, (u - v) % P
        m *= 2
    if invertir:
        inv = pow(n, P - 2, P)
        a = [x * inv % P for x in a]
    return a


def convolucion(a, b):
    m = len(a) + len(b) - 1
    N = 1
    while N < m:
        N *= 2
    fa = ntt(a + [0] * (N - len(a)))
    fb = ntt(b + [0] * (N - len(b)))
    return ntt([x * y % P for x, y in zip(fa, fb)], invertir=True)[:m]


def correlacion(p, t):
    """r_i = sum_j p_j t_{i+j} para i = 0..|t|-|p|: convolución con p invertido."""
    m, n = len(p), len(t)
    c = convolucion(p[::-1], t)
    return [c[i + m - 1] for i in range(n - m + 1)]


# ----------------------------------------------------------------------------
# El algoritmo y la fuerza bruta
# ----------------------------------------------------------------------------
def sumas(t, p):
    """S_i con tres correlaciones (tres convoluciones)."""
    p1 = p
    p2 = [x * x % P for x in p]
    p3 = [x * x * x % P for x in p]
    t1 = t
    t2 = [x * x % P for x in t]
    t3 = [x * x * x % P for x in t]
    A = correlacion(p3, t1)
    B = correlacion(p2, t2)
    C = correlacion(p1, t3)
    return [(a - 2 * b + c) % P for a, b, c in zip(A, B, C)]


def buscar(t, p):
    if len(p) > len(t):
        return []
    return [i for i, s in enumerate(sumas(t, p)) if s == 0]


def bruta(t, p):
    return [i for i in range(len(t) - len(p) + 1)
            if all(x == 0 or y == 0 or x == y for x, y in zip(p, t[i:i + len(p)]))]


def S_exacta(t, p):
    return [sum(x * y * (x - y) ** 2 for x, y in zip(p, t[i:i + len(p)]))
            for i in range(len(t) - len(p) + 1)]


# ----------------------------------------------------------------------------
# Comprobaciones
# ----------------------------------------------------------------------------
T_EJ = [2, 1, 1, 0, 2, 1, 1, 0, 1]
P_EJ = [2, 0, 1]


def comprobar():
    # ejemplo
    print("t =", T_EJ, " p =", P_EJ)
    print("S_i exactas:", S_exacta(T_EJ, P_EJ), " con NTT:", sumas(T_EJ, P_EJ))
    print("posiciones:", buscar(T_EJ, P_EJ), " fuerza bruta:", bruta(T_EJ, P_EJ))
    for i in range(len(T_EJ) - len(P_EJ) + 1):
        terminos = [x * y * (x - y) ** 2 for x, y in zip(P_EJ, T_EJ[i:i + 3])]
        print(f"   i = {i}: ventana {T_EJ[i:i + 3]}, términos {terminos}, S = {sum(terminos)}")
    A = correlacion([x ** 3 for x in P_EJ], T_EJ)
    B = correlacion([x ** 2 for x in P_EJ], [x ** 2 for x in T_EJ])
    C = correlacion(P_EJ, [x ** 3 for x in T_EJ])
    print("   sum p³t =", A, "; sum p²t² =", B, "; sum pt³ =", C)

    # exhaustivo con valores {0, 1, 2}
    casos = coinc = 0
    for L in range(1, 7):
        for t in itertools.product(range(3), repeat=L):
            t = list(t)
            for m in range(1, min(L, 3) + 1):
                for p in itertools.product(range(3), repeat=m):
                    p = list(p)
                    r = buscar(t, p)
                    assert r == bruta(t, p), (t, p)
                    casos += 1
                    coinc += len(r)
    print(f"exhaustivo: textos de largo 1 a 6 y patrones de largo 1 a 3 con valores en {{0, 1, 2}}: "
          f"{casos} pares, {coinc} apariciones, todas iguales a la fuerza bruta")

    # al azar, valores grandes, contra la bruta y comprobando S_i < P
    rng = random.Random(8)
    n_az = 0
    for _ in range(300):
        n = rng.randint(1, 300)
        m = rng.randint(1, n)
        v = rng.choice([2, 3, 5, 20])
        pc = rng.random() * 0.5
        t = [0 if rng.random() < pc else rng.randint(1, v) for _ in range(n)]
        # patrón: un trozo del texto con algunos cambios, para que haya apariciones
        s = rng.randint(0, n - m)
        p = [0 if rng.random() < pc else x for x in t[s:s + m]]
        if rng.random() < 0.5:
            q = rng.randrange(m)
            p[q] = rng.randint(1, v)
        assert max(S_exacta(t, p)) < P
        assert buscar(t, p) == bruta(t, p)
        n_az += 1
    print(f"al azar: {n_az} pares (|t| hasta 300, valores hasta 20), iguales a la fuerza bruta; S_i < P en todos")

    # sin el cuadrado, falla
    p, t = [1, 2], [2, 1]
    sin_cuadrado = sum(x * y * (x - y) for x, y in zip(p, t))
    print(f"sin el cuadrado: p = {p}, t = {t}: sum p t (p - t) = {sin_cuadrado}, pero no coinciden")
    # sin los factores p t, los comodines cuentan
    p, t = [1, 0], [1, 5]
    print(f"sin p_j t_(i+j): p = {p}, t = {t}: sum (p - t)^2 = {sum((x - y) ** 2 for x, y in zip(p, t))}, "
          f"pero coinciden (el 0 es comodín)")
    # cota de S_i
    print("cota: con 0 < p_j, t_k <= v, cada término es p t (p-t)² < v²·v² = v⁴, así que S_i < |p|·v⁴")
    vmax = max(x * y * (x - y) ** 2 for x in range(1, 21) for y in range(1, 21))
    print(f"   con v = 20 el mayor término posible es {vmax} < 20⁴ = {20 ** 4}; con |p| <= 300, "
          f"S_i < {300 * 20 ** 4:,} < P = {P:,}")


def operaciones(n, m):
    """Multiplicaciones: fuerza bruta (n-m+1)·m (cada comparación en el peor caso);
    convoluciones: 3 correlaciones × 3 NTT de tamaño N × (N/2)·log2 N mariposas."""
    N = 1
    while N < n + m - 1:
        N *= 2
    return (n - m + 1) * m, 9 * (N // 2) * (N.bit_length() - 1)


def tiempos():
    """Peor caso para la fuerza bruta: todo 1, así que all() nunca corta antes."""
    filas = []
    for e in range(7, 14):
        n = 2 ** e
        m = n // 4
        t, p = [1] * n, [1] * m
        t0 = time.perf_counter()
        r1 = buscar(t, p)
        t1 = time.perf_counter()
        r2 = bruta(t, p)
        t2 = time.perf_counter()
        assert r1 == r2 == list(range(n - m + 1))
        ob, oc = operaciones(n, m)
        filas.append((n, t1 - t0, t2 - t1, ob, oc))
        print(f"|t| = {n}, |p| = {m} (todo 1): convoluciones {t1 - t0:.3f} s y {oc:,} mariposas; "
              f"fuerza bruta {t2 - t1:.3f} s y {ob:,} comparaciones")
    return filas


# ----------------------------------------------------------------------------
# Figuras
# ----------------------------------------------------------------------------
def celdas(ax, valores, y, x0=0, colores=None):
    for k, v in enumerate(valores):
        col = colores[k] if colores else ("#ffffff" if v else "#eeeeee")
        ax.add_patch(plt.Rectangle((x0 + k, y), 0.92, 0.8, fc=col, ec="#555"))
        ax.text(x0 + k + 0.46, y + 0.4, "*" if v == 0 else str(v), ha="center", va="center", fontsize=11)


def fig1():
    S = S_exacta(T_EJ, P_EJ)
    fig, axs = plt.subplots(2, 1, figsize=(9, 6), gridspec_kw={"height_ratios": [1, 1.2]})
    ax = axs[0]
    ax.axis("off")
    ax.set_xlim(-1.5, len(T_EJ) + 0.5)
    ax.set_ylim(-0.5, 2)
    ax.text(-1.4, 1.2, "t", fontsize=12)
    celdas(ax, T_EJ, 0.8)
    for i in range(len(T_EJ)):
        ax.text(i + 0.46, 1.75, str(i), ha="center", fontsize=8, color="#777")
    ax.text(-1.4, -0.2, "p", fontsize=12)
    celdas(ax, P_EJ, -0.4)
    ax.set_title("Texto y patrón (* = 0, el comodín)", fontsize=10)
    ax = axs[1]
    xs = list(range(len(S)))
    ax.bar(xs, S, color=[VERDE if s == 0 else ROJO for s in S])
    for x, s in zip(xs, S):
        ax.text(x, s + 0.3, "0 ✓" if s == 0 else str(s), ha="center", fontsize=10)
    ax.set_xticks(xs)
    ax.set_xlabel("posición i")
    ax.set_ylabel("S_i")
    ax.set_title("S_i = Σ p_j t_{i+j} (p_j − t_{i+j})²: vale 0 justo en las apariciones (i = 0, 3, 4)",
                 fontsize=10)
    ax.set_ylim(0, max(S) + 2)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_sumas_del_ejemplo.png"), dpi=130)
    plt.close(fig)


def fig2():
    """Las tres correlaciones del ejemplo y su combinación."""
    A = correlacion([x ** 3 for x in P_EJ], T_EJ)
    B = correlacion([x ** 2 for x in P_EJ], [x ** 2 for x in T_EJ])
    C = correlacion(P_EJ, [x ** 3 for x in T_EJ])
    S = [a - 2 * b + c for a, b, c in zip(A, B, C)]
    fig, ax = plt.subplots(figsize=(9, 4.8))
    xs = list(range(len(S)))
    w = 0.2
    ax.bar([x - 1.5 * w for x in xs], A, w, color="#7da7ea", label="Σ p³ t")
    ax.bar([x - 0.5 * w for x in xs], [-2 * b for b in B], w, color=NARANJA, label="−2 Σ p² t²")
    ax.bar([x + 0.5 * w for x in xs], C, w, color="#8bc7a3", label="Σ p t³")
    ax.bar([x + 1.5 * w for x in xs], S, w, color="black", label="S_i (suma)")
    ax.axhline(0, color="#555", lw=0.8)
    ax.set_xticks(xs)
    ax.set_xlabel("posición i")
    ax.set_title("Las tres correlaciones (convoluciones con p invertido) y su suma S_i", fontsize=10)
    ax.set_ylim(-40, 28)
    ax.legend(fontsize=8, ncol=4, loc="upper center")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_tres_convoluciones.png"), dpi=130)
    plt.close(fig)


def fig3(filas):
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.8))
    ns = [f[0] for f in filas]
    axs[0].loglog(ns, [f[4] for f in filas], "o-", color=AZUL, base=2, label="tres convoluciones: 9·(N/2)·log₂ N")
    axs[0].loglog(ns, [f[3] for f in filas], "s-", color=NARANJA, base=2, label="fuerza bruta: (|t|−|p|+1)·|p|")
    axs[0].set_xlabel("|t|  (con |p| = |t|/4)")
    axs[0].set_title("Operaciones contadas", fontsize=10)
    axs[0].legend(fontsize=8)
    axs[1].loglog(ns, [f[1] for f in filas], "o-", color=AZUL, base=2, label="tres convoluciones (NTT)")
    axs[1].loglog(ns, [f[2] for f in filas], "s-", color=NARANJA, base=2, label="fuerza bruta")
    axs[1].set_xlabel("|t|  (con |p| = |t|/4)")
    axs[1].set_ylabel("segundos")
    axs[1].set_title("Tiempo medido en Python puro, peor caso de la fuerza bruta (todo 1)", fontsize=10)
    axs[1].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_operaciones_y_tiempo.png"), dpi=130)
    plt.close(fig)


def fig4():
    """GIF: el patrón se desliza; cada celda verde (coincide o comodín) o roja."""
    S = S_exacta(T_EJ, P_EJ)
    fig, ax = plt.subplots(figsize=(9, 3))

    def frame(i):
        ax.clear()
        ax.axis("off")
        ax.set_xlim(-1.5, len(T_EJ) + 0.5)
        ax.set_ylim(-1.2, 2)
        cols = ["#ffffff"] * len(T_EJ)
        pcols = []
        for j, x in enumerate(P_EJ):
            y = T_EJ[i + j]
            ok = x == 0 or y == 0 or x == y
            cols[i + j] = "#cfe9d9" if ok else "#f3c5c5"
            pcols.append("#cfe9d9" if ok else "#f3c5c5")
        ax.text(-1.4, 1.1, "t", fontsize=12)
        celdas(ax, T_EJ, 0.8, colores=cols)
        ax.text(-1.4, -0.3, "p", fontsize=12)
        celdas(ax, P_EJ, -0.6, x0=i, colores=pcols)
        terminos = [x * y * (x - y) ** 2 for x, y in zip(P_EJ, T_EJ[i:i + 3])]
        ax.set_title(f"i = {i}: términos {terminos}, S_i = {S[i]}" +
                     ("  → aparece" if S[i] == 0 else "  → no aparece"), fontsize=11,
                     color=VERDE if S[i] == 0 else ROJO)
        return []

    anim = FuncAnimation(fig, frame, frames=len(S))
    anim.save(os.path.join(OUT, "fig4_deslizar.gif"), writer=PillowWriter(fps=1), dpi=80)
    plt.close(fig)


if __name__ == "__main__":
    comprobar()
    filas = tiempos()
    fig1()
    fig2()
    fig3(filas)
    fig4()
