"""Ejercicio 10 (tema 2, clase 1): Toom-3, cinco productos de un tercio.

Implementa Toom-3 con los puntos 0, 1, -1, 2 e infinito, contando multiplicaciones
de un dígito como la §2 (las hojas usan la `escolar` del capítulo), y lo compara con
el `karatsuba` de la §3. Comprueba la interpolación, mide el exponente y construye
el contraejemplo de por qué no alcanzan 4 productos.
"""
import functools
import math
import os
import random
import sys
from fractions import Fraction

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import FancyBboxPatch

sys.setrecursionlimit(10000)
sys.set_int_max_str_digits(0)
print = functools.partial(print, flush=True)
OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: gris = escolar, azul = Karatsuba, verde = Toom-3, rojo = contraejemplo,
# naranja = puntos de evaluación.
GRIS, AZUL, VERDE, ROJO, NARANJA = "#7b8794", "#2f6fdd", "#2e9e5b", "#d64545", "#e08a1e"


# ----------------------------------------------------------------------------
# Código del capítulo (§2, §3)
# ----------------------------------------------------------------------------
def a_digitos(x):
    return [int(c) for c in reversed(str(x))]


def a_entero(d):
    return int("".join(map(str, reversed(d))))


def recortar(r):
    while len(r) > 1 and r[-1] == 0:
        r.pop()
    return r


def sumar(x, y):
    r, acarreo = [], 0
    for i in range(max(len(x), len(y))):
        s = (x[i] if i < len(x) else 0) + (y[i] if i < len(y) else 0) + acarreo
        r.append(s % 10)
        acarreo = s // 10
    return r + [acarreo] if acarreo else r


def restar(x, y):
    r, prestado = [], 0
    for i in range(len(x)):
        s = x[i] - (y[i] if i < len(y) else 0) - prestado
        prestado = 1 if s < 0 else 0
        r.append(s + 10 * prestado)
    return recortar(r)


def desplazar(x, k):
    return [0] * k + x


def escolar(x, y, cuenta):
    r = [0] * (len(x) + len(y))
    for i, xi in enumerate(x):
        acarreo = 0
        for j, yj in enumerate(y):
            cuenta[0] += 1
            s = r[i + j] + xi * yj + acarreo
            r[i + j], acarreo = s % 10, s // 10
        r[i + len(y)] += acarreo
    return recortar(r)


def partir(x, y):
    n = max(len(x), len(y))
    x, y = x + [0] * (n - len(x)), y + [0] * (n - len(y))
    m = n // 2
    return n, m, x[m:], x[:m], y[m:], y[:m]


def karatsuba(x, y, cuenta, umbral=1):
    n = max(len(x), len(y))
    if n <= umbral:
        return escolar(x, y, cuenta)
    n, m, a, b, c, d = partir(x, y)
    ac = karatsuba(a, c, cuenta, umbral)
    bd = karatsuba(b, d, cuenta, umbral)
    s = karatsuba(sumar(a, b), sumar(c, d), cuenta, umbral)
    medio = restar(restar(s, ac), bd)
    return recortar(sumar(sumar(desplazar(ac, 2 * m), desplazar(medio, m)), bd))


# ----------------------------------------------------------------------------
# Toom-3
# ----------------------------------------------------------------------------
def digitos(v):
    return len(str(abs(v)))


def toom3(x, y, cuenta, umbral=2, traza=None):
    """x * y para enteros (con signo). Las hojas (<= umbral dígitos) usan la escolar."""
    signo = -1 if (x < 0) != (y < 0) else 1
    x, y = abs(x), abs(y)
    n = max(digitos(x), digitos(y))
    if n <= umbral:
        return signo * a_entero(escolar(a_digitos(x), a_digitos(y), cuenta))
    m = -(-n // 3)                              # ceil(n / 3): x = x2·B² + x1·B + x0, B = 10^m
    B = 10 ** m
    x0, x1, x2 = x % B, (x // B) % B, x // (B * B)
    y0, y1, y2 = y % B, (y // B) % B, y // (B * B)
    # evaluar p(t) = x2 t² + x1 t + x0 y q(t) en t = 0, 1, -1, 2, infinito
    px = {0: x0, 1: x0 + x1 + x2, -1: x0 - x1 + x2, 2: x0 + 2 * x1 + 4 * x2, "inf": x2}
    py = {0: y0, 1: y0 + y1 + y2, -1: y0 - y1 + y2, 2: y0 + 2 * y1 + 4 * y2, "inf": y2}
    v = {t: toom3(px[t], py[t], cuenta, umbral) for t in (0, 1, -1, 2, "inf")}   # 5 productos
    # interpolar r(t) = r4 t⁴ + r3 t³ + r2 t² + r1 t + r0
    r0, r4 = v[0], v["inf"]
    r2 = (v[1] + v[-1]) // 2 - r0 - r4
    d = (v[1] - v[-1]) // 2                       # r1 + r3
    w = v[2] - r0 - 4 * r2 - 16 * r4              # 2 r1 + 8 r3
    r3 = (w // 2 - d) // 3
    r1 = d - r3
    assert (v[1] + v[-1]) % 2 == 0 and (v[1] - v[-1]) % 2 == 0 and w % 2 == 0 and (w // 2 - d) % 3 == 0
    if traza is not None:
        traza.update(dict(n=n, m=m, x=(x0, x1, x2), y=(y0, y1, y2), px=px, py=py, v=v,
                          r=(r0, r1, r2, r3, r4)))
    return signo * (r4 * B ** 4 + r3 * B ** 3 + r2 * B ** 2 + r1 * B + r0)


def tamanos_hijos(n):
    """El mayor número de dígitos de los 5 subproblemas, en el peor caso (todo nueves)."""
    x = 10 ** n - 1
    m = -(-n // 3)
    B = 10 ** m
    x0, x1, x2 = x % B, (x // B) % B, x // (B * B)
    return max(digitos(x0 + 2 * x1 + 4 * x2), digitos(x0 + x1 + x2), digitos(x0), digitos(x2)), m


# ----------------------------------------------------------------------------
# Comprobaciones
# ----------------------------------------------------------------------------
def comprobar():
    rng = random.Random(10)
    for _ in range(3000):
        p = rng.randrange(10 ** rng.randint(1, 60))
        q = rng.randrange(10 ** rng.randint(1, 60))
        if rng.random() < 0.2:
            p = -p
        assert toom3(p, q, [0]) == p * q
    for p, q in [(0, 0), (0, 123), (999999, 999999), (10 ** 20, 10 ** 19), (10 ** 30 - 1, 10 ** 30 - 1)]:
        assert toom3(p, q, [0]) == p * q
    print("3000 pares al azar (con signo) y 5 casos borde: toom3 igual al * de Python")
    # los subproblemas: a lo sumo ceil(n/3) + 1 dígitos
    for n in range(3, 400):
        h, m = tamanos_hijos(n)
        assert h <= m + 1 and m + 1 < n
    print("para 3 <= n < 400: los hijos tienen a lo sumo ceil(n/3) + 1 < n dígitos")
    print(f"n = 2: ceil(2/3) + 1 = {-(-2 // 3) + 1} = n, por eso las hojas son de hasta 2 dígitos")
    # interpolación: la matriz de los puntos 0, 1, -1, 2, inf es invertible
    M = [[Fraction(t) ** e for e in range(5)] for t in (0, 1, -1, 2)] + [[0, 0, 0, 0, 1]]
    print(f"det de la matriz de evaluación (0, 1, -1, 2, inf) = {det(M)}")


def det(M):
    M = [list(map(Fraction, f)) for f in M]
    n, d = len(M), Fraction(1)
    for c in range(n):
        p = next(r for r in range(c, n) if M[r][c] != 0)
        if p != c:
            M[c], M[p] = M[p], M[c]
            d = -d
        d *= M[c][c]
        for r in range(c + 1, n):
            f = M[r][c] / M[c][c]
            M[r] = [a - f * b for a, b in zip(M[r], M[c])]
    return d


def ejemplo():
    x, y = 123456, 654321
    tr = {}
    c = [0]
    r = toom3(x, y, c, umbral=2, traza=tr)
    print(f"ejemplo: {x} × {y} = {r} (Python: {x * y}); m = {tr['m']}")
    print(f"  x0, x1, x2 = {tr['x']};  y0, y1, y2 = {tr['y']}")
    for t in (0, 1, -1, 2, "inf"):
        print(f"  t = {t!s:>3}: p = {tr['px'][t]:>4}, q = {tr['py'][t]:>4}, p·q = {tr['v'][t]}")
    print(f"  r0..r4 = {tr['r']}")
    print(f"  multiplicaciones de un dígito: {c[0]}  (escolar: 36)")


def conteos():
    print(f"{'n':>6} {'escolar':>9} {'Karatsuba':>10} {'Toom-3':>9} "
          f"{'Toom/n^log3(5)':>15} {'Kar/n^log2(3)':>14}")
    filas = []
    rng = random.Random(6)
    for n in [9, 27, 81, 243, 729, 2187, 32, 128, 512, 2048]:
        x = rng.randrange(10 ** (n - 1), 10 ** n)
        y = rng.randrange(10 ** (n - 1), 10 ** n)
        ck, ct = [0], [0]
        assert a_entero(karatsuba(a_digitos(x), a_digitos(y), ck)) == x * y
        assert toom3(x, y, ct) == x * y
        filas.append((n, ck[0], ct[0]))
    filas.sort()
    for n, k, t in filas:
        print(f"{n:>6} {n * n:>9} {k:>10} {t:>9} {t / n ** math.log(5, 3):>15.2f} "
              f"{k / n ** math.log2(3):>14.2f}")
    print(f"exponentes: log3 5 = {math.log(5, 3):.4f}, log2 3 = {math.log2(3):.4f}, "
          f"log3 4 = {math.log(4, 3):.4f}")
    gana = [n for n, k, t in filas if t < k]
    print(f"Toom-3 hace menos multiplicaciones que Karatsuba en n = {gana}")
    for k in range(2, 7):
        print(f"  Toom-{k}: {2 * k - 1} productos de 1/{k}, exponente log_{k}({2 * k - 1}) = "
              f"{math.log(2 * k - 1, k):.4f}")
    return filas


def contraejemplo():
    """Con 4 puntos distintos, p·q y 0 tienen los mismos valores."""
    rs = [0, 1, -1, 2]
    def p(t): return (t - rs[0]) * (t - rs[1])
    def q(t): return (t - rs[2]) * (t - rs[3])
    vals = [p(t) * q(t) for t in rs]
    print(f"puntos {rs}: p(t) = (t-0)(t-1), q(t) = (t+1)(t-2); p·q en los puntos = {vals}, "
          f"pero p·q no es 0 (en t = 3 vale {p(3) * q(3)})")
    # con infinito y tres puntos finitos 0, 1, -1
    def p2(t): return t * (t - 1)
    def q2(t): return t + 1
    print(f"puntos 0, 1, -1, inf: p = t(t-1), q = t+1 (coef. de t² = 0): valores "
          f"{[p2(t) * q2(t) for t in (0, 1, -1)]} y en inf 0·0 = 0, pero p·q(2) = {p2(2) * q2(2)}")
    # rango: los 5 coeficientes de p·q como formas bilineales (vectores de 9 monomios x_i·y_j)
    coef = [[1 if i + j == e else 0 for i in range(3) for j in range(3)] for e in range(5)]
    print(f"rango de los 5 coeficientes como vectores de 9 monomios x_i·y_j: {rango(coef)}")
    ev = [[Fraction(t) ** (i + j) for i in range(3) for j in range(3)] for t in (0, 1, -1, 2)]
    print(f"rango de las 4 formas p(t)q(t), t = 0, 1, -1, 2: {rango(ev)}; "
          f"con los 5 coeficientes juntos: {rango(ev + coef)}")
    ev5 = ev + [[1 if (i, j) == (2, 2) else 0 for i in range(3) for j in range(3)]]
    print(f"agregando t = inf: rango de las 5 evaluaciones = {rango(ev5)}, "
          f"con los coeficientes juntos = {rango(ev5 + coef)}")


def rango(filas):
    M = [list(map(Fraction, f)) for f in filas]
    r = 0
    for c in range(len(M[0])):
        p = next((k for k in range(r, len(M)) if M[k][c] != 0), None)
        if p is None:
            continue
        M[r], M[p] = M[p], M[r]
        for k in range(len(M)):
            if k != r and M[k][c] != 0:
                f = M[k][c] / M[r][c]
                M[k] = [a - f * b for a, b in zip(M[k], M[r])]
        r += 1
    return r


# ----------------------------------------------------------------------------
# Figuras
# ----------------------------------------------------------------------------
def fig1():
    """Esquema: evaluar, 5 productos, interpolar."""
    fig, ax = plt.subplots(figsize=(12, 5.2))
    ax.axis("off")
    ax.set_xlim(0, 12)
    ax.set_ylim(-0.5, 5.2)

    def caja(x, y, w, h, txt, col):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05", fc=col, ec="none", alpha=.9))
        ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center", color="white", fontsize=10)

    caja(0.2, 3.6, 2.6, 1.0, "x = x₂·B² + x₁·B + x₀\np(t) = x₂t² + x₁t + x₀", AZUL)
    caja(0.2, 0.6, 2.6, 1.0, "y = y₂·B² + y₁·B + y₀\nq(t) = y₂t² + y₁t + y₀", AZUL)
    pts = ["0", "1", "−1", "2", "∞"]
    for k, t in enumerate(pts):
        yy = 4.4 - k * 0.95
        caja(4.0, yy - 0.35, 2.4, 0.7, f"p({t})·q({t})", VERDE)
        ax.annotate("", xy=(4.0, yy), xytext=(2.85, 4.1), arrowprops=dict(arrowstyle="->", color="#999"))
        ax.annotate("", xy=(4.0, yy), xytext=(2.85, 1.1), arrowprops=dict(arrowstyle="->", color="#999"))
        ax.annotate("", xy=(7.6, 2.6), xytext=(6.45, yy), arrowprops=dict(arrowstyle="->", color="#999"))
    caja(7.6, 2.0, 2.6, 1.2, "interpolar:\nr = p·q, grado 4,\n5 coeficientes", NARANJA)
    caja(10.5, 2.1, 1.35, 1.0, "x·y = r(B)", GRIS)
    ax.annotate("", xy=(10.5, 2.6), xytext=(10.25, 2.6), arrowprops=dict(arrowstyle="->", color="#999"))
    ax.text(5.2, 5.0, "5 productos de ⌈n/3⌉ (+1) dígitos", ha="center", fontsize=10, color=VERDE)
    ax.text(6, -0.35, "Evaluar y recomponer cuesta O(n): sumas, restas, divisiones exactas por 2 y por 3, "
                    "y desplazamientos.  T(n) = 5T(n/3) + O(n)", ha="center", fontsize=10)
    ax.set_title("Toom-3: evaluar en 5 puntos, multiplicar 5 veces, interpolar", fontsize=12)
    fig.savefig(os.path.join(OUT, "fig1_esquema_toom3.png"), dpi=130, bbox_inches="tight")
    plt.close(fig)


def fig2(filas):
    fig, axs = plt.subplots(1, 2, figsize=(13, 4.8))
    ns = [n for n, _, _ in filas]
    axs[0].loglog(ns, [n * n for n in ns], "o-", color=GRIS, label="escolar, n²")
    axs[0].loglog(ns, [k for _, k, _ in filas], "o-", color=AZUL, label="Karatsuba (§3)")
    axs[0].loglog(ns, [t for _, _, t in filas], "o-", color=VERDE, label="Toom-3")
    axs[0].set_xlabel("dígitos por factor")
    axs[0].set_ylabel("multiplicaciones de un dígito")
    axs[0].set_title("Multiplicaciones de un dígito")
    axs[0].legend()
    axs[1].semilogx(ns, [t / n ** math.log(5, 3) for n, _, t in filas], "o-", color=VERDE,
                    label="Toom-3 / n^log₃5")
    axs[1].semilogx(ns, [k / n ** math.log2(3) for n, k, _ in filas], "o-", color=AZUL,
                    label="Karatsuba / n^log₂3")
    axs[1].set_ylim(0, None)
    axs[1].set_xlabel("dígitos por factor")
    axs[1].set_ylabel("razón")
    axs[1].set_title("Divididas por su n^exponente: se aplanan")
    axs[1].legend()
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_conteo_de_multiplicaciones.png"), dpi=130)
    plt.close(fig)


def fig3():
    """GIF: con 4 puntos, la familia r + λ(t-0)(t-1)(t+1)(t-2) pasa por los mismos valores."""
    rs = [0, 1, -1, 2]
    xs = [i / 50 for i in range(-75, 151)]

    def r(t):                                  # un producto cualquiera de dos grados 2
        return (2 * t * t + t + 3) * (t * t - 2 * t + 1)

    def w(t):
        return t * (t - 1) * (t + 1) * (t - 2)

    lambdas = [0, 0.5, 1, 1.5, 2, 1, 0, -1, -2, -1]
    fig, ax = plt.subplots(figsize=(9, 5))

    def frame(i):
        ax.clear()
        lam = lambdas[i]
        ax.plot(xs, [r(t) for t in xs], color=AZUL, lw=2, label="r(t) = p(t)·q(t)")
        ax.plot(xs, [r(t) + lam * w(t) for t in xs], color=ROJO, lw=2, ls="--",
                label=f"r(t) + λ·t(t−1)(t+1)(t−2), λ = {lam}")
        ax.scatter(rs, [r(t) for t in rs], s=70, color=NARANJA, zorder=5, label="los 4 valores conocidos")
        ax.set_ylim(-10, 60)
        ax.set_xlim(-1.5, 3)
        ax.axhline(0, color="#ccc", lw=0.8)
        ax.set_xlabel("t")
        ax.set_title("Con 4 puntos, todos los polinomios de grado 4 de la familia\n"
                     "toman los mismos 4 valores: los 4 productos no determinan r", fontsize=10)
        ax.legend(loc="upper left", fontsize=8)
        return []

    anim = FuncAnimation(fig, frame, frames=len(lambdas))
    anim.save(os.path.join(OUT, "fig3_cuatro_puntos_no_alcanzan.gif"), writer=PillowWriter(fps=1.2), dpi=80)
    plt.close(fig)


def fig4():
    ks = list(range(2, 9))
    fig, ax = plt.subplots(figsize=(9, 4.6))
    ax.plot(ks, [math.log(2 * k - 1, k) for k in ks], "o-", color=VERDE,
            label="Toom-k: 2k−1 productos, exponente log_k(2k−1)")
    ax.plot(ks, [math.log(2 * k - 2, k) for k in ks], "s--", color=ROJO,
            label="2k−2 productos (imposible al evaluar e interpolar)")
    ax.axhline(2, color=GRIS, ls=":")
    ax.text(2, 2.01, "escolar", color=GRIS, fontsize=9)
    for k in (2, 3):
        ax.annotate(f"{'Karatsuba' if k == 2 else 'Toom-3'}: {math.log(2 * k - 1, k):.3f}",
                    (k, math.log(2 * k - 1, k)), xytext=(k + 0.2, math.log(2 * k - 1, k) + 0.08),
                    fontsize=9, color=VERDE)
    ax.annotate(f"4 productos: log₃4 = {math.log(4, 3):.3f}", (3, math.log(4, 3)),
                xytext=(3.2, math.log(4, 3) - 0.12), fontsize=9, color=ROJO)
    ax.set_xlabel("k (partes por número)")
    ax.set_ylabel("exponente")
    ax.set_ylim(0.9, 2.1)
    ax.set_title("Partir en k y evaluar en 2k−1 puntos: el exponente baja hacia 1")
    ax.legend(fontsize=9, loc="upper right")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig4_exponentes.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    comprobar()
    ejemplo()
    filas = conteos()
    contraejemplo()
    fig1()
    fig2(filas)
    fig3()
    fig4()
