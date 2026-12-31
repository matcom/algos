"""Ejercicio 10 (tema 2, clase 2): los coeficientes de (x - r1)...(x - rn) con el árbol
de productos, en O(n log^2 n).

producto(r) = producto(mitad izquierda) · producto(mitad derecha), multiplicando con la
NTT de la §11 (aritmética exacta en Z_P, P = 998244353). Se compara con el producto
secuencial (multiplicar por (x - r_i) uno a uno), se cuentan las mariposas y se
comprueba la fórmula cerrada B(n) = (3/2) n log2 n (log2 n + 3) para n potencia de 2.
"""
import functools
import math
import os
import random
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

print = functools.partial(print, flush=True)
OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: azul = árbol de productos, naranja = método secuencial, verde = un nivel del
# árbol (costo de combinar), gris = referencias.
AZUL, NARANJA, VERDE, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#7b8794"

P = 998244353
G = 3


class Contador:
    def __init__(self):
        self.mariposas = 0
        self.por_tamano = {}


def ntt(a, invertir=False, cont=None):
    n = len(a)
    a = a[:]
    j = 0
    for i in range(1, n):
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
        if cont:
            cont.mariposas += n // 2
        m *= 2
    if invertir:
        inv = pow(n, P - 2, P)
        a = [x * inv % P for x in a]
    return a


def multiplicar(a, b, cont=None):
    m = len(a) + len(b) - 1
    N = 1
    while N < m:
        N *= 2
    fa = ntt(a + [0] * (N - len(a)), cont=cont)
    fb = ntt(b + [0] * (N - len(b)), cont=cont)
    return ntt([x * y % P for x, y in zip(fa, fb)], True, cont)[:m]


def producto(r, cont=None):
    """Coeficientes (constante primero) de prod (x - r_i), módulo P."""
    if len(r) == 1:
        return [(-r[0]) % P, 1]
    mitad = len(r) // 2
    izq, der = producto(r[:mitad], cont), producto(r[mitad:], cont)
    antes = cont.mariposas if cont else 0
    c = multiplicar(izq, der, cont)
    if cont:
        cont.por_tamano[len(r)] = cont.por_tamano.get(len(r), 0) + cont.mariposas - antes
    return c


def secuencial(r):
    c = [1]
    ops = 0
    for x in r:
        nuevo = [0] * (len(c) + 1)
        for i, v in enumerate(c):
            nuevo[i + 1] = (nuevo[i + 1] + v) % P
            nuevo[i] = (nuevo[i] - x * v) % P
            ops += 1
        c = nuevo
    return c, ops


def simetrico(c):
    return [x - P if x > P // 2 else x for x in c]


def B(n):
    k = n.bit_length() - 1
    return 3 * n * k * (k + 3) // 2


def comprobar():
    # ejemplo
    r = [1, 2, 3, 4]
    print("r = (1, 2, 3, 4):")
    print("   (x-1)(x-2) =", simetrico(producto([1, 2])), " (x-3)(x-4) =", simetrico(producto([3, 4])))
    print("   producto =", simetrico(producto(r)), " (constante primero)")
    r8 = list(range(1, 9))
    print("r = 1..8: hijos", simetrico(producto(r8[:4])), simetrico(producto(r8[4:])))
    print("   raíz", simetrico(producto(r8)))
    # contra el secuencial, n cualquiera
    rng = random.Random(10)
    for n in list(range(1, 70)) + [100, 257, 500]:
        rr = [rng.randrange(P) for _ in range(n)]
        assert producto(rr) == secuencial(rr)[0]
    print("árbol de productos == secuencial (en Z_P) para n = 1 a 69, 100, 257, 500")
    # con enteros pequeños, la versión simétrica son los enteros de verdad
    for n in range(1, 13):
        rr = [rng.randint(-5, 5) for _ in range(n)]
        exacto = [1]
        for x in rr:
            exacto = [(exacto[i - 1] if i >= 1 else 0) - x * (exacto[i] if i < len(exacto) else 0)
                      for i in range(len(exacto) + 1)]
        assert simetrico(producto(rr)) == exacto
    print("con raíces enteras en [-5, 5] y n <= 12, los coeficientes coinciden con los enteros exactos")

    # conteo de mariposas
    print("\nmariposas del árbol (n potencia de 2) contra B(n) = (3/2) n k (k + 3), k = log2 n:")
    filas = []
    for k in range(1, 15):
        n = 2 ** k
        c = Contador()
        producto([rng.randrange(P) for _ in range(n)], c)
        assert c.mariposas == B(n)
        # por nivel: nodos de tamaño m = n/2^j, 2^j de ellos, cada uno 3 m (log2 m + 1)
        for j in range(k):
            m = n >> j
            assert c.por_tamano[m] == (2 ** j) * 3 * m * (m.bit_length())
        filas.append((n, c.mariposas))
        if k in (1, 2, 3, 10, 14):
            print(f"   n = 2^{k}: {c.mariposas:,} = B(n); B/(n log2 n) = {c.mariposas / (n * k):.2f}; "
                  f"B/(n log2² n) = {c.mariposas / (n * k * k):.3f}")
    n = 1024
    print(f"por nivel con n = 1024 (nivel j, nodos de tamaño n/2^j): "
          f"{[3 * n * ((n >> j).bit_length()) for j in range(10)]}")
    print("   = 3n(log2 n - j + 1): baja de a 3n por nivel, no a la mitad")

    # tiempos contra el secuencial
    print("\ntiempos (Python puro):")
    tiempos = []
    for k in range(6, 14):
        n = 2 ** k
        rr = [rng.randrange(P) for _ in range(n)]
        t0 = time.perf_counter()
        a = producto(rr)
        t1 = time.perf_counter()
        b, ops = secuencial(rr)
        t2 = time.perf_counter()
        assert a == b
        tiempos.append((n, t1 - t0, t2 - t1, B(n), ops))
        print(f"   n = {n}: árbol {t1 - t0:.3f} s ({B(n):,} mariposas), secuencial {t2 - t1:.3f} s "
              f"({ops:,} pasos = n(n+1)/2)")
    return filas, tiempos


# ----------------------------------------------------------------------------
# Figuras
# ----------------------------------------------------------------------------
def poly_txt(c):
    c = simetrico(c)
    partes = []
    for e in range(len(c) - 1, -1, -1):
        v = c[e]
        if v == 0:
            continue
        sgn = "−" if v < 0 else "+"
        av = abs(v)
        mono = "" if e == 0 else ("x" if e == 1 else f"x^{e}")
        coef = str(av) if (av != 1 or e == 0) else ""
        partes.append((sgn, coef + mono))
    s = "".join(f" {sg} {t}" for sg, t in partes).strip()
    return s[2:] if s.startswith("+ ") else s.replace("− ", "−", 1) if s.startswith("−") else s


def dibujar_arbol(ax, r, hasta_nivel=None):
    n = len(r)
    k = n.bit_length() - 1
    ax.axis("off")
    ax.set_xlim(-0.5, n - 0.5)
    ax.set_ylim(-0.7, k + 0.7)
    for nivel in range(k + 1):              # nivel 0 = hojas
        if hasta_nivel is not None and nivel > hasta_nivel:
            continue
        tam = 2 ** nivel
        for b in range(n // tam):
            sub = r[b * tam:(b + 1) * tam]
            c = producto(sub)
            x = b * tam + (tam - 1) / 2
            txt = poly_txt(c) if nivel < k else "x⁸ − 36x⁷ + 546x⁶ − … + 40320"
            fs = 8 if nivel < 2 else 7
            ax.text(x, nivel, txt, ha="center", va="center", fontsize=fs,
                    bbox=dict(boxstyle="round", fc="#eef3fd" if nivel else "#f4f4f4", ec=AZUL))
            if nivel > 0:
                for h in (0, 1):
                    xh = b * tam + h * tam // 2 + (tam // 2 - 1) / 2
                    ax.plot([x, xh], [nivel - 0.18, nivel - 1 + 0.18], color=GRIS, lw=0.8)


def fig1():
    r = list(range(1, 9))
    fig, ax = plt.subplots(figsize=(13, 5.2))
    dibujar_arbol(ax, r)
    ax.set_title("Árbol de productos para r = 1, …, 8: cada nodo es el producto de sus dos hijos "
                 "(multiplicados con la FFT o la NTT)", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_arbol_de_productos.png"), dpi=130)
    plt.close(fig)


def fig2():
    n = 1024
    k = 10
    fig, ax = plt.subplots(figsize=(9, 4.8))
    js = list(range(k))
    arbol = [3 * n * ((n >> j).bit_length()) for j in js]
    merge = [n for _ in js]
    ax.bar([j - 0.2 for j in js], arbol, 0.4, color=VERDE, label="árbol de productos: 3n(log₂ n − j + 1) mariposas")
    ax.bar([j + 0.2 for j in js], [3 * m for m in merge], 0.4, color=GRIS,
           label="si combinar costara Θ(n) por nivel (como mezclar): 3n")
    ax.set_xticks(js)
    ax.set_xlabel("nivel j del árbol (0 = raíz, nodos de tamaño n/2^j)")
    ax.set_ylabel("mariposas en el nivel")
    ax.set_title("n = 1024: el costo por nivel baja en 3n por nivel (aritmética), no a la mitad (geométrica)",
                 fontsize=10)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_costo_por_nivel.png"), dpi=130)
    plt.close(fig)


def fig3(filas, tiempos):
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.8))
    ns = [f[0] for f in filas]
    axs[0].semilogx(ns, [f[1] / (n * math.log2(n)) for n, f in zip(ns, filas)], "o-", color=AZUL, base=2,
                    label="B(n) / (n log₂ n): crece sin cota")
    axs[0].semilogx(ns, [f[1] / (n * math.log2(n) ** 2) for n, f in zip(ns, filas)], "s-", color=VERDE, base=2,
                    label="B(n) / (n log₂² n): tiende a 3/2")
    axs[0].axhline(1.5, color=GRIS, ls="--")
    axs[0].set_xlabel("n")
    axs[0].set_title("Mariposas contadas, normalizadas", fontsize=10)
    axs[0].legend(fontsize=8)
    tn = [t[0] for t in tiempos]
    axs[1].loglog(tn, [t[1] for t in tiempos], "o-", color=AZUL, base=2, label="árbol de productos")
    axs[1].loglog(tn, [t[2] for t in tiempos], "s-", color=NARANJA, base=2, label="secuencial, Θ(n²)")
    axs[1].set_xlabel("n")
    axs[1].set_ylabel("segundos")
    axs[1].set_title("Tiempo medido (Python puro)", fontsize=10)
    axs[1].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_conteo_y_tiempo.png"), dpi=130)
    plt.close(fig)


def fig4():
    r = list(range(1, 9))
    fig, ax = plt.subplots(figsize=(13, 5.2))

    def frame(nv):
        ax.clear()
        dibujar_arbol(ax, r, nv)
        ax.set_title(["Hojas: los factores x − r_i", "Nivel 1: productos de 2 factores",
                      "Nivel 2: productos de 4 factores", "Raíz: el producto de los 8"][nv], fontsize=11)
        return []

    anim = FuncAnimation(fig, frame, frames=4)
    anim.save(os.path.join(OUT, "fig4_construccion.gif"), writer=PillowWriter(fps=0.7), dpi=70)
    plt.close(fig)


if __name__ == "__main__":
    filas, tiempos = comprobar()
    fig1()
    fig2()
    fig3(filas, tiempos)
    fig4()
