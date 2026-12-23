"""Imprime en Markdown las tablas de ejercicio-09.md a partir de datos_09.json:  python3 tablas_09.py"""
import json, math, os, statistics as st
from ejercicio_09 import ALFA, cota_teorema7, tabla_C

AQUI = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(AQUI, "datos_09.json")))
PEDIDAS = (3, 4, 5, 6)


def miles(x, d=0):
    s = f"{x:,.{d}f}".replace(",", "\u202f").replace(".", ",")
    return s


def cient(x):
    e = int(math.floor(math.log10(x))); m = x / 10 ** e
    sup = str(e).translate(str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    return f"{m:.2f}".replace(".", ",") + f"·10{sup}"


def tabla_instancia():
    print("| $n$ | $m$ | $N=3m$ | aristas (media) | grado medio | fórmulas sí |")
    print("|:-:|:-:|:-:|:-:|:-:|:-:|")
    for c in (2, 4):
        for n in PEDIDAS:
            d = D[f"n{n}_c{c}"]; N = 3 * d["m"]; E = st.mean(d["E"])
            print(f"| {n} | {d['m']} ($={c}n$) | {N} | {miles(E, 1)} | {miles(2 * E / N, 2)} | {sum(d['sat'])} de {d['T']} |")


def tabla_llamadas():
    print("| $n$ | $m$ | llamadas: media | mediana | mín – máx | $2^n$ | media $/\\,2^n$ | prueba la fuerza bruta (media) |")
    print("|:-:|:-:|--:|--:|:-:|--:|--:|--:|")
    for c in (2, 4):
        for n in PEDIDAS:
            d = D[f"n{n}_c{c}"]; L = d["llamadas"]
            print(f"| {n} | {d['m']} | {miles(st.mean(L), 1)} | {miles(st.median(L))} | {miles(min(L))} – {miles(max(L))} | "
                  f"{2 ** n} | ×{miles(st.mean(L) / 2 ** n, 1)} | {miles(st.mean(d['intentos']), 1)} |")


def tabla_cota():
    print("| $n$ | $m$ | $N=3m$ | $C(N)$ | $2\\alpha^{N}$ | media medida | cota $/$ media | máx medido $/\\,C(N)$ |")
    print("|:-:|:-:|:-:|--:|--:|--:|--:|--:|")
    for c in (2, 4):
        for n in PEDIDAS:
            d = D[f"n{n}_c{c}"]; N = 3 * d["m"]; C = tabla_C(N)[N]; L = d["llamadas"]
            print(f"| {n} | {d['m']} | {N} | {miles(C)} | {cient(cota_teorema7(N))} | {miles(st.mean(L), 1)} | "
                  f"{miles(cota_teorema7(N) / st.mean(L))} | {cient(max(L) / C)} |")


def tabla_tiempos():
    print("| $n$ | $m$ | composición (media) | fuerza bruta (media) | veces más lenta |")
    print("|:-:|:-:|--:|--:|--:|")
    for c in (2, 4):
        for n in PEDIDAS:
            d = D[f"n{n}_c{c}"]; a = st.mean(d["t_comp"]); b = st.mean(d["t_bf"])
            fa = f"{a * 1e3:.2f} ms" if a < 1 else f"{a:.2f} s"
            print(f"| {n} | {d['m']} | {fa.replace('.', ',')} | {miles(b * 1e6, 1)} µs | ×{miles(a / b)} |")


def ajustes():
    for c in (2, 4):
        xs = list(PEDIDAS); ys = [math.log(st.mean(D[f"n{n}_c{c}"]["llamadas"])) for n in xs]
        Ns = [3 * c * n for n in xs]
        def pend(x, y):
            mx, my = st.mean(x), st.mean(y)
            return sum((a - mx) * (b - my) for a, b in zip(x, y)) / sum((a - mx) ** 2 for a in x)
        pn, pN = math.exp(pend(xs, ys)), math.exp(pend(Ns, ys))
        means = [st.mean(D[f"n{n}_c{c}"]["llamadas"]) for n in (3, 4, 5, 6, 7)]
        rat = [means[i + 1] / means[i] for i in range(4)]
        ys7 = ys + [math.log(means[4])]; xs7 = xs + [7]; Ns7 = Ns + [3 * c * 7]
        print(f"c={c}: por variable {pn:.3f}  por vértice {pN:.4f}  (n=3..7: {math.exp(pend(xs7, ys7)):.3f}, {math.exp(pend(Ns7, ys7)):.4f})  "
              f"cocientes consecutivos {[round(r, 2) for r in rat]}  media n=7: {means[4]:.1f}  media/2^7={means[4] / 128:.1f}")
        print(f"   pn^(1/(3c)) = {pn ** (1 / (3 * c)):.4f}   (base por vértice equivalente)")


def n7():
    for c in (2, 4):
        d = D[f"n7_c{c}"]; L = d["llamadas"]
        print(f"n=7 c={c}: T={d['T']} media={st.mean(L):.1f} mín={min(L)} máx={max(L)} sat={sum(d['sat'])}")


for t in (tabla_instancia, tabla_llamadas, tabla_cota, tabla_tiempos, ajustes, n7):
    print(f"\n### {t.__name__}\n"); t()
