"""Ejercicio 9 (tema 3, clase 8): calidad medida de fptas_mochila, búsqueda local del peor caso y la cota fina.

- Medición: eps en {1/2, 1/4, 1/8}, n de 6 a 12, 100 instancias por celda, valores al azar (1..1000) y casi
  iguales (1000..1030); pesos 1..30 y W = suma/2. Razón media, peor razón, fracción de veces que da el óptimo.
- Búsqueda local con reinicios sobre 6 objetos (pesos, valores y W) para minimizar la razón con eps = 1/2.
- Cota fina (lema A de la solución): razón >= q/(q + n - 1) con q = piso(n/eps), n contado tras el filtro.
  Se comprueba en instancias al azar y se construye la familia que se acerca a 12/17 para n = 6, eps = 1/2.
"""
import builtins
import os
import random
from fractions import Fraction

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
# Paleta: azul = valores al azar, naranja = valores casi iguales, rojo = búsqueda local, gris = cotas.
AZUL, NARANJA, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#d64545", "#9aa5b1"


def mochila_valores(p, v, W):
    V = sum(v)
    INF = float("inf")
    peso = [0] + [INF] * V
    mejoro = []
    for i in range(len(p)):
        fila = bytearray(V + 1)
        for x in range(V, v[i] - 1, -1):
            if peso[x - v[i]] + p[i] < peso[x]:
                peso[x] = peso[x - v[i]] + p[i]
                fila[x] = 1
        mejoro.append(fila)
    mejor = max(x for x in range(V + 1) if peso[x] <= W)
    S, x = [], mejor
    for i in reversed(range(len(p))):
        if mejoro[i][x]:
            S.append(i)
            x -= v[i]
    return mejor, S[::-1]


def fptas_mochila(p, v, W, eps):
    caben = [i for i in range(len(p)) if p[i] <= W]
    if not caben:
        return 0, []
    n, vmax = len(caben), max(v[i] for i in caben)
    vr = [(v[i] * n * eps.denominator) // (eps.numerator * vmax) for i in caben]
    _, S = mochila_valores([p[i] for i in caben], vr, W)
    S = [caben[j] for j in S]
    return sum(v[i] for i in S), S


def fuerza_bruta(p, v, W):
    n, mejor = len(p), 0
    for mask in range(1 << n):
        pp = vv = 0
        for i in range(n):
            if mask >> i & 1:
                pp += p[i]
                vv += v[i]
        if pp <= W and vv > mejor:
            mejor = vv
    return mejor


def razon(p, v, W, eps):
    opt = fuerza_bruta(p, v, W)
    if opt == 0:
        return Fraction(1)
    return Fraction(fptas_mochila(p, v, W, eps)[0], opt)


def cota_fina(n, eps):
    q = (n * eps.denominator) // eps.numerator
    return Fraction(q, q + n - 1)


def medir():
    rng = random.Random(9)
    tabla = {}
    for clase in ["azar", "casi iguales"]:
        for eps in [Fraction(1, 2), Fraction(1, 4), Fraction(1, 8)]:
            for n in range(6, 13):
                rs = []
                for _ in range(100):
                    p = [rng.randint(1, 30) for _ in range(n)]
                    v = ([rng.randint(1, 1000) for _ in range(n)] if clase == "azar"
                         else [rng.randint(1000, 1030) for _ in range(n)])
                    W = sum(p) // 2
                    rs.append(razon(p, v, W, eps))
                tabla[clase, eps, n] = (sum(map(float, rs)) / len(rs), float(min(rs)),
                                        sum(r == 1 for r in rs) / len(rs))
            fila = [tabla[clase, eps, n] for n in range(6, 13)]
            print("%-12s eps = %-3s: media %.4f, peor %.4f, óptimo exacto en %.0f %% (n de 6 a 12, 700 instancias);"
                  " peor por n: %s" % (clase, eps, sum(f[0] for f in fila) / 7, min(f[1] for f in fila),
                                       100 * sum(f[2] for f in fila) / 7, " ".join("%.3f" % f[1] for f in fila)))
    return tabla


def busqueda_local(semilla, iters=2500):
    rng = random.Random(semilla)
    eps = Fraction(1, 2)
    p = [rng.randint(1, 50) for _ in range(6)]
    v = [rng.randint(1, 10000) for _ in range(6)]
    W = rng.randint(max(p), sum(p))
    actual = razon(p, v, W, eps)
    historia = [float(actual)]
    for _ in range(iters):
        q, w, X = p[:], v[:], W
        mov = rng.random()
        i = rng.randrange(6)
        if mov < 0.35:
            w[i] = max(1, w[i] + rng.randint(-300, 300))
        elif mov < 0.5:
            w[i] = rng.randint(1, 10000)
        elif mov < 0.6:
            w[i] = w[rng.randrange(6)] + rng.randint(-5, 5)      # copiar un valor (empates de redondeo)
            w[i] = max(1, w[i])
        elif mov < 0.8:
            q[i] = max(1, min(50, q[i] + rng.randint(-5, 5)))
        elif mov < 0.9:
            q[i] = q[rng.randrange(6)]
        else:
            X = max(1, X + rng.randint(-10, 10))
        r = razon(q, w, X, eps)
        if r <= actual:
            p, v, W, actual = q, w, X, r
        historia.append(float(actual))
    return actual, p, v, W, historia


if __name__ == "__main__":
    tabla = medir()

    # cota fina en instancias al azar
    rng = random.Random(99)
    viol = 0
    for _ in range(3000):
        n = rng.randint(1, 9)
        eps = Fraction(1, rng.choice([1, 2, 3, 4, 8]))
        p = [rng.randint(1, 30) for _ in range(n)]
        v = [rng.randint(1, 1000) for _ in range(n)]
        W = rng.randint(1, sum(p))
        caben = sum(x <= W for x in p)
        if caben:
            viol += razon(p, v, W, eps) < cota_fina(caben, eps)
    print("cota fina q/(q+n-1), q = piso(n/eps): 3000 instancias al azar, violaciones %d" % viol)
    print("n = 6, eps = 1/2: cota fina %s = %.4f; cota del teorema 1: %s" % (
        cota_fina(6, Fraction(1, 2)), float(cota_fina(6, Fraction(1, 2))), Fraction(1, 2)))

    # búsqueda local
    resultados = []
    for s in range(24):
        r, p, v, W, hist = busqueda_local(s)
        resultados.append((r, p, v, W, hist))
    resultados.sort(key=lambda x: x[0])
    r, p, v, W, _ = resultados[0]
    opt = fuerza_bruta(p, v, W)
    val, S = fptas_mochila(p, v, W, Fraction(1, 2))
    vmax = max(v[i] for i in range(6) if p[i] <= W)
    caben = sum(x <= W for x in p)
    mu = Fraction(1, 2) * vmax / caben
    print("búsqueda local (24 reinicios x 2500 pasos): mejor razón %s = %.4f; mediana de los reinicios %.4f" % (
        r, float(r), float(resultados[12][0])))
    print("  entrada: pesos %s, valores %s, W = %d (caben %d); mu = %.2f" % (p, v, W, caben, float(mu)))
    print("  redondeados %s; FPTAS %s valor %d; óptimo %d" % (
        [(x * caben * 2) // vmax if q <= W else None for x, q in zip(v, p)], [i + 1 for i in S], val, opt))

    # familia que se acerca a 12/17
    for escala in [1, 10, 100, 10 ** 4]:
        m = 100 * escala                       # mu
        p = [5, 1, 1, 1, 1, 1]
        v = [12 * m, 3 * m - 1, 3 * m - 1, 3 * m - 1, 4 * m - 1, 4 * m - 1]
        val, S = fptas_mochila(p, v, 5, Fraction(1, 2))
        opt = fuerza_bruta(p, v, 5)
        print("familia mu = %d: valores %s, W = 5: FPTAS %s = %d, óptimo %d, razón %.5f (12/17 = %.5f)" % (
            m, v, [i + 1 for i in S], val, opt, val / opt, 12 / 17))

    fig, axs = plt.subplots(1, 2, figsize=(12, 4.3))
    ax = axs[0]
    for eps, ls in [(Fraction(1, 2), "-"), (Fraction(1, 4), "--"), (Fraction(1, 8), ":")]:
        for clase, color in [("azar", AZUL), ("casi iguales", NARANJA)]:
            ax.plot(range(6, 13), [tabla[clase, eps, n][1] for n in range(6, 13)], ls, color=color, marker="o",
                    ms=3, label="%s, ε = %s" % (clase, eps))
    ax.set_xlabel("n")
    ax.set_ylabel("peor razón en 100 instancias")
    ax.set_title("Medición: el peor caso aleatorio está lejos de 1 − ε", fontsize=10)
    ax.legend(fontsize=7.5, ncol=2)
    ax.grid(alpha=0.3)
    ax = axs[1]
    for r, _, _, _, hist in resultados[:8]:
        ax.plot(hist, color=ROJO, alpha=0.45, lw=1)
    ax.axhline(float(cota_fina(6, Fraction(1, 2))), color="#222", ls="--", label="cota fina 12/17 ≈ 0,706")
    ax.axhline(0.5, color=GRIS, ls=":", label="1 − ε = 1/2")
    ax.set_xlabel("paso de la búsqueda local")
    ax.set_ylabel("razón de la mejor entrada")
    ax.set_ylim(0.45, 1.02)
    ax.set_title("Búsqueda local, 6 objetos, ε = 1/2 (8 mejores reinicios)", fontsize=10)
    ax.legend(fontsize=8.5)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_medicion_y_busqueda.png"), dpi=130)
    plt.close(fig)
    guardar_salida()
