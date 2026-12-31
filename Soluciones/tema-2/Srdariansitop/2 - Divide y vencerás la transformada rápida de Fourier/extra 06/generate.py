"""Ejercicio 6 (tema 2, clase 2): entradas en base 10^6 con las que con_floats (§10)
redondea mal con N < 2^14.

Las entradas son dos factores de N/2 coeficientes, todos iguales a 10^6 - 1 (el mayor
dígito de la base). Se comparan con las del experimento de la §10 (coeficientes al
azar en [0, 10^6), semilla 10·e + 6), con el mismo con_floats (fft_iter de la §9) y
el mismo exacto (sustitución de Kronecker), para N = 2^4 a 2^14.
"""
import cmath
import functools
import math
import os
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

print = functools.partial(print, flush=True)
OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: naranja = entradas con todo 10^6 - 1, azul = entradas al azar de la §10,
# rojo = corrida con algún coeficiente mal redondeado, gris = referencias (1/2, 2^53).
NARANJA, AZUL, ROJO, GRIS = "#e08a1e", "#2f6fdd", "#d64545", "#7b8794"

M = 10 ** 6 - 1


# ----------------------------------------------------------------------------
# Código del capítulo (§4, §9, §10)
# ----------------------------------------------------------------------------
def raiz(n, k):
    return cmath.exp(2j * math.pi * k / n)


def invertir_bits(n):
    b = n.bit_length() - 1
    return [int(format(p, f"0{b}b")[::-1], 2) if b else 0 for p in range(n)]


def fft_iter(a, signo=1):
    n = len(a)
    a = [a[r] for r in invertir_bits(n)]
    m = 2
    while m <= n:
        w = [raiz(m, signo * k) for k in range(m // 2)]
        for s in range(0, n, m):
            for k in range(m // 2):
                i, j = s + k, s + k + m // 2
                t = w[k] * a[j]
                a[i], a[j] = a[i] + t, a[i] - t
        m *= 2
    return a


def exacto(a, b):
    s = (max(max(a), max(b)) ** 2 * min(len(a), len(b))).bit_length() + 1
    A = B = 0
    for x in reversed(a):
        A = (A << s) | x
    for x in reversed(b):
        B = (B << s) | x
    C, mascara = A * B, (1 << s) - 1
    return [(C >> (s * i)) & mascara for i in range(len(a) + len(b) - 1)]


def con_floats(a, b):
    m = len(a) + len(b) - 1
    N = 1
    while N < m:
        N *= 2
    fa, fb = fft_iter(a + [0] * (N - len(a))), fft_iter(b + [0] * (N - len(b)))
    return [(z / N).real for z in fft_iter([u * v for u, v in zip(fa, fb)], -1)[:m]]


def ingenua(a, b):
    c = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            c[i + j] += x * y
    return c


# ----------------------------------------------------------------------------
# Experimento
# ----------------------------------------------------------------------------
def entradas_azar(e):
    N = 2 ** e
    random.seed(10 * e + 6)
    a = [random.randrange(10 ** 6) for _ in range(N // 2)]
    b = [random.randrange(10 ** 6) for _ in range(N // 2)]
    return a, b


def medir(a, b):
    aprox, bueno = con_floats(a, b), exacto(a, b)
    err = max(abs(x - y) for x, y in zip(aprox, bueno))
    malos = [l for l, (x, y) in enumerate(zip(aprox, bueno)) if round(x) != y]
    return dict(err=err, malos=malos, max=max(bueno), C1=sum(bueno), aprox=aprox, bueno=bueno)


def experimento():
    # exacto contra ingenua, y la forma cerrada de los coeficientes de las entradas máximas
    a = [random.Random(1).randrange(10 ** 6) for _ in range(40)]
    b = [random.Random(2).randrange(10 ** 6) for _ in range(60)]
    assert exacto(a, b) == ingenua(a, b)
    for h in (1, 2, 5, 16, 64):
        c = exacto([M] * h, [M] * h)
        assert c == [(min(l, 2 * h - 2 - l) + 1) * M * M for l in range(2 * h - 1)]
    print("exacto == ingenua; con h coeficientes iguales a M, c_l = (min(l, 2h-2-l) + 1)·M²")

    filas = []
    for e in range(4, 15):
        N = 2 ** e
        rmax = medir([M] * (N // 2), [M] * (N // 2))
        rand = medir(*entradas_azar(e))
        filas.append((e, rmax, rand))
        print(f"N = 2^{e:>2}: todo M -> error {rmax['err']:.3g}, mal redondeados {len(rmax['malos']):>5}, "
              f"mayor c {rmax['max']:.3g}, C(1) {rmax['C1']:.3g}, error/mayor {rmax['err'] / rmax['max']:.2g} | "
              f"azar -> error {rand['err']:.3g}, mal redondeados {len(rand['malos']):>5}, "
              f"mayor c {rand['max']:.3g}, C(1) {rand['C1']:.3g}, error/mayor {rand['err'] / rand['max']:.2g}")
    primero_max = next(e for e, r, _ in filas if r["malos"])
    primero_azar = next(e for e, _, r in filas if r["malos"])
    primero_azar_par = next(e for e, _, r in filas if r["malos"] and e % 2 == 0)
    print(f"primer N con error de redondeo: todo M -> 2^{primero_max}; azar -> 2^{primero_azar}; "
          f"azar solo con e par (como la figura de la §10, range(4, 15, 2)) -> 2^{primero_azar_par}")
    e, r, _ = next(f for f in filas if f[0] == primero_max)
    print(f"con N = 2^{e}, los coeficientes mal redondeados:")
    for l in r["malos"]:
        print(f"   l = {l}: exacto {r['bueno'][l]}, float {r['aprox'][l]!r}, round {round(r['aprox'][l])}")
    print(f"cota del mayor coeficiente con N = 2^10 (cualquier entrada, factores de 512): "
          f"512·M² = {512 * M * M:.3g}")
    # muestreo a N = 2^10: mezclas de M con valores al azar
    rng = random.Random(10)
    peor = 0.0
    for _ in range(200):
        p = rng.random()
        a = [M if rng.random() < p else rng.randrange(10 ** 6) for _ in range(512)]
        b = [M if rng.random() < p else rng.randrange(10 ** 6) for _ in range(512)]
        r10 = medir(a, b)
        assert not r10["malos"]
        peor = max(peor, r10["err"])
    print(f"N = 2^10, 200 mezclas al azar de M con dígitos al azar: ninguna redondea mal; "
          f"error máximo {peor:.3g}")
    return filas, primero_max


# ----------------------------------------------------------------------------
# Figuras
# ----------------------------------------------------------------------------
def fig1(filas):
    fig, ax = plt.subplots(figsize=(9, 5))
    Ns = [2 ** e for e, _, _ in filas]
    for idx, col, nombre in ((1, NARANJA, "todos los coeficientes = 10⁶ − 1"),
                             (2, AZUL, "al azar en [0, 10⁶) (semillas de la §10)")):
        errs = [f[idx]["err"] for f in filas]
        ax.loglog(Ns, errs, "-", color=col, label=nombre, base=2)
        for n, f in zip(Ns, filas):
            r = f[idx]
            ax.scatter([n], [r["err"]], s=55, color=ROJO if r["malos"] else col, zorder=3,
                       edgecolors=col, linewidths=1.5)
    ax.axhline(0.5, color=GRIS, ls="--")
    ax.text(2 ** 4, 0.6, "1/2", color=GRIS)
    ax.set_xlabel("N")
    ax.set_ylabel("error máximo antes de redondear")
    ax.set_title("con_floats en base 10⁶: puntos rojos = algún coeficiente mal redondeado.\n"
                 "Las entradas máximas fallan desde N = 2¹¹; las de la §10, desde 2¹³ (la figura solo mide e par)",
                 fontsize=10)
    ax.legend(loc="upper left", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_error_contra_N.png"), dpi=130)
    plt.close(fig)


def fig2(filas, e):
    fila = next(f for f in filas if f[0] == e)
    rmax, rand = fila[1], fila[2]
    fig, axs = plt.subplots(2, 1, figsize=(10, 7), sharex=True)
    axs[0].plot(rmax["bueno"], color=NARANJA, label="todos = 10⁶ − 1: c_l = (min(l, N−2−l) + 1)·M²")
    axs[0].plot(rand["bueno"], color=AZUL, lw=0.6, label="al azar")
    axs[0].axhline((2 ** e // 2) * M * M, color=GRIS, ls=":")
    axs[0].set_ylabel("c_l")
    axs[0].legend(fontsize=8)
    axs[0].set_title(f"N = 2^{e}: los coeficientes del producto y el error de cada uno", fontsize=10)
    em = [abs(x - y) for x, y in zip(rmax["aprox"], rmax["bueno"])]
    er = [abs(x - y) for x, y in zip(rand["aprox"], rand["bueno"])]
    axs[1].plot(er, ".", color=AZUL, ms=2, label="al azar")
    axs[1].plot(em, ".", color=NARANJA, ms=2, label="todos = 10⁶ − 1")
    for l in rmax["malos"]:
        axs[1].scatter([l], [em[l]], s=60, facecolors="none", edgecolors=ROJO, lw=1.5, zorder=3)
    axs[1].axhline(0.5, color=GRIS, ls="--")
    axs[1].set_ylabel("|float − exacto|")
    axs[1].set_xlabel("l")
    axs[1].legend(fontsize=8, loc="upper right")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_coeficientes_y_error.png"), dpi=130)
    plt.close(fig)


def fig3(filas):
    fig, ax = plt.subplots(figsize=(9, 5))
    Ns = [2 ** e for e, _, _ in filas]
    ax.loglog(Ns, [f[1]["max"] for f in filas], "o-", color=NARANJA, base=2, label="mayor c_l, todos = 10⁶ − 1")
    ax.loglog(Ns, [f[2]["max"] for f in filas], "s-", color=AZUL, base=2, label="mayor c_l, al azar")
    ax.loglog(Ns, [f[1]["err"] / 5e-16 for f in filas], ":", color=NARANJA, base=2,
              label="error / 5·10⁻¹⁶, todos = 10⁶ − 1")
    ax.loglog(Ns, [f[2]["err"] / 5e-16 for f in filas], ":", color=AZUL, base=2,
              label="error / 5·10⁻¹⁶, al azar")
    ax.axhline(1e15, color=GRIS, ls="--")
    ax.text(2 ** 4, 1.2e15, "10¹⁵ ≈ 1/2 ÷ 5·10⁻¹⁶", color=GRIS, fontsize=9)
    ax.set_xlabel("N")
    ax.set_title("El mayor coeficiente con todo 10⁶ − 1 es ~4 veces el del azar: la misma curva, corrida dos duplicaciones",
                 fontsize=10)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_corrimiento.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    filas, e = experimento()
    fig1(filas)
    fig2(filas, e)
    fig3(filas)
