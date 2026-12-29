"""Ejercicio 9 (tema 2, clase 11): quickselect, la mediana de las medianas y un híbrido.

- quickselect como en el capítulo 8, §8: pivote uniforme, len(A) - 1 comparaciones por vuelta, menores,
  iguales (en bloque) y mayores. El particionado se hace con numpy para poder correr 10 000 veces con
  n = 10^5; el conteo de comparaciones es el del libro.
- La mediana de las medianas como en el capítulo 6, §9: grupos de 5 ordenados por inserción, una
  comparación "a < x" por elemento y otra "a == x" para los que no son menores.
- (a) 10 000 corridas sobre una misma permutación de n = 10^5 buscando la mediana; colas contra Markov.
- (b) El híbrido: quickselect hasta gastar 4n comparaciones, y después la mediana de las medianas sobre
  el pedazo que queda.
- (c) Los tres sobre entradas al azar, ordenadas y con todas las claves iguales; y la variante de
  quickselect con dos partes (< x y >= x) para ver qué hipótesis se usa con claves repetidas.
"""
import builtins
import os
import sys
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.setrecursionlimit(10_000)
_SALIDA = []


def print(*a, **k):
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


def guardar_salida():
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")


OUT = os.path.dirname(os.path.abspath(__file__))
# Paleta: azul = quickselect, verde = mediana de las medianas, naranja = híbrido, rojo = cotas, gris = referencias.
AZUL, VERDE, NARANJA, ROJO, GRIS = "#2f6fdd", "#2e9e5b", "#e08a1e", "#d64545", "#9aa5b1"


# ---------------------------------------------------------------- quickselect (capítulo 8, §8)
def quickselect(A, k, rng, presupuesto=None):
    """Devuelve (valor, comparaciones, A, k). Si presupuesto no es None y se alcanza antes de una vuelta,
    devuelve (None, comparaciones, el pedazo que queda, la posición buscada dentro de él)."""
    cuenta = 0
    while True:
        if presupuesto is not None and cuenta >= presupuesto:
            return None, cuenta, A, k
        m = len(A)
        x = A[rng.integers(m)]
        cuenta += m - 1
        menor = A < x
        nm = int(menor.sum())
        if k < nm:
            A = A[menor]
            continue
        ig = int((A == x).sum())
        if k < nm + ig:
            return x, cuenta, A, k
        k -= nm + ig
        A = A[A > x]


def quickselect_dos(A, k, rng):
    """Variante con dos partes: menores (< x) y el resto (>= x) menos una copia del pivote."""
    cuenta = 0
    while True:
        m = len(A)
        i = int(rng.integers(m))
        x = A[i]
        cuenta += m - 1
        menor = A < x
        nm = int(menor.sum())
        if k < nm:
            A = A[menor]
        elif k == nm:
            return x, cuenta
        else:
            resto = np.delete(A, i)
            A = resto[resto >= x]
            k -= nm + 1


# ---------------------------------------------------------------- mediana de las medianas (capítulo 6, §9)
def ordenar_grupo(G, cuenta):
    G = list(G)
    for i in range(1, len(G)):
        j = i
        while j > 0:
            cuenta[0] += 1
            if G[j - 1] > G[j]:
                G[j - 1], G[j] = G[j], G[j - 1]
                j -= 1
            else:
                break
    return G


def pivote(A, cuenta, g=5):
    medianas = []
    for i in range(0, len(A), g):
        G = ordenar_grupo(A[i:i + g], cuenta)
        medianas.append(G[(len(G) - 1) // 2])
    return seleccionar(medianas, (len(medianas) - 1) // 2, cuenta, g)


def seleccionar(A, k, cuenta, g=5):
    if len(A) <= g:
        return ordenar_grupo(A, cuenta)[k]
    x = pivote(A, cuenta, g)
    menores, iguales, mayores = [], [], []
    for a in A:
        cuenta[0] += 1
        if a < x:
            menores.append(a)
        else:
            cuenta[0] += 1
            (iguales if a == x else mayores).append(a)
    if k < len(menores):
        return seleccionar(menores, k, cuenta, g)
    if k < len(menores) + len(iguales):
        return x
    return seleccionar(mayores, k - len(menores) - len(iguales), cuenta, g)


def mediana_de_medianas(A, k):
    cuenta = [0]
    v = seleccionar(list(A.tolist()), k, cuenta)
    return v, cuenta[0]


# ---------------------------------------------------------------- (b) el híbrido
def hibrido(A, k, rng):
    n = len(A)
    v, c, resto, kk = quickselect(A, k, rng, presupuesto=4 * n)
    if v is not None:
        return v, c, False
    v2, c2 = mediana_de_medianas(resto, kk)
    return v2, c + c2, True


# ---------------------------------------------------------------- figuras
def fig1(r, n):
    media = r.mean()
    fig, axs = plt.subplots(1, 2, figsize=(10.4, 3.9))
    ax = axs[0]
    ax.hist(r, bins=60, color=AZUL, alpha=.8)
    ax.axvline(media, color=NARANJA, ls="--", label=f"media {media:.3f}")
    ax.axvline(4, color=ROJO, label="4 (capítulo 8, ej. 3)")
    ax.set_xlabel("comparaciones / n"); ax.set_ylabel("corridas")
    ax.set_title(f"10 000 corridas, n = {n}, k = mediana", fontsize=10)
    ax.legend(fontsize=8); ax.grid(alpha=.3)
    ax = axs[1]
    ts = np.linspace(1.0, 2.0, 41)
    medida = [(r > t * media).mean() for t in ts]
    ax.semilogy(ts, [1 / t for t in ts], color=ROJO, label="Markov: 1/t")
    pos = [(t, f) for t, f in zip(ts, medida) if f > 0]
    ax.semilogy([t for t, _ in pos], [f for _, f in pos], "o-", color=AZUL, ms=3,
                label="medido (los ceros no se dibujan)")
    ax.set_xlabel("t"); ax.set_ylabel("fracción de corridas con más de t · media")
    ax.set_title("La cola real cae mucho más rápido que Markov", fontsize=10)
    ax.legend(fontsize=8); ax.grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_distribucion_y_markov.png"), dpi=130)
    plt.close(fig)


def fig2(tabla):
    entradas = list(tabla)
    algs = ["quickselect", "mediana de medianas", "híbrido"]
    colores = [AZUL, VERDE, NARANJA]
    fig, axs = plt.subplots(1, 2, figsize=(10.4, 3.9))
    for j, (a, c) in enumerate(zip(algs, colores)):
        xs = [i + (j - 1) * 0.27 for i in range(len(entradas))]
        axs[0].bar(xs, [tabla[e][a][0] for e in entradas], 0.27, color=c, label=a)
        axs[0].errorbar(xs, [tabla[e][a][0] for e in entradas],
                        yerr=[[0] * len(entradas), [max(0.0, tabla[e][a][1] - tabla[e][a][0]) for e in entradas]],
                        fmt="none", ecolor="#333333", capsize=3, lw=1)
        axs[1].bar(xs, [tabla[e][a][2] for e in entradas], 0.27, color=c, label=a)
    for ax, y in zip(axs, ("comparaciones / n (barra: media; raya: máximo)", "tiempo medio (ms)")):
        ax.set_xticks(range(len(entradas))); ax.set_xticklabels(entradas, fontsize=9)
        ax.set_ylabel(y); ax.grid(alpha=.3, axis="y")
    axs[0].legend(fontsize=8)
    axs[0].set_title("Comparaciones", fontsize=10); axs[1].set_title("Tiempo (Python + numpy)", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_tres_entradas.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    rng = np.random.default_rng(0)
    n = 100_000
    k = (n - 1) // 2
    A = rng.permutation(n)
    # (a)
    t0 = time.perf_counter()
    comps = np.array([quickselect(A, k, rng)[1] for _ in range(10_000)])
    r = comps / n
    print(f"(a) 10 000 corridas de quickselect, n = {n}, k = {k}: media {r.mean():.4f} n, desvío {r.std():.4f} n, "
          f"mínimo {r.min():.3f} n, máximo {r.max():.3f} n ({time.perf_counter() - t0:.1f} s)")
    print(f"    corridas por encima de 4n: {(r > 4).sum()}; de 5n: {(r > 5).sum()}")
    for t in (1.1, 1.2, 1.3, 1.5, 2.0):
        f = (r > t * r.mean()).mean()
        print(f"    t = {t}: más de t·media en {f:.4f} de las corridas ({int(round(f * 10000))}); Markov permite {1 / t:.3f}")
    print(f"    el peor caso medido es {r.max() / r.mean():.3f} veces la media")
    # comprobación de la mediana de las medianas y del híbrido
    v, c = mediana_de_medianas(A, k)
    assert v == k
    print(f"    mediana de las medianas sobre la misma entrada: {c} comparaciones = {c / n:.3f} n")
    # (b) / (c)
    entradas = {
        "al azar": A,
        "ordenada": np.arange(n),
        "todas iguales": np.zeros(n, dtype=np.int64),
    }
    tabla = {}
    for nombre, X in entradas.items():
        esperado = np.sort(X)[k]
        tabla[nombre] = {}
        filas = {"quickselect": [], "híbrido": []}
        tiempos = {"quickselect": [], "híbrido": []}
        cambios = 0
        for _ in range(200):
            t0 = time.perf_counter()
            v, c, *_ = quickselect(X, k, rng)
            tiempos["quickselect"].append(time.perf_counter() - t0)
            assert v == esperado
            filas["quickselect"].append(c / n)
            t0 = time.perf_counter()
            v, c, cambio = hibrido(X, k, rng)
            tiempos["híbrido"].append(time.perf_counter() - t0)
            assert v == esperado
            filas["híbrido"].append(c / n)
            cambios += cambio
        t0 = time.perf_counter()
        v, c = mediana_de_medianas(X, k)
        tm = time.perf_counter() - t0
        assert v == esperado
        for a in ("quickselect", "híbrido"):
            tabla[nombre][a] = (np.mean(filas[a]), np.max(filas[a]), 1e3 * np.mean(tiempos[a]))
        tabla[nombre]["mediana de medianas"] = (c / n, c / n, 1e3 * tm)
        print(f"(c) {nombre:13s}: quickselect media {tabla[nombre]['quickselect'][0]:.3f} n, máx "
              f"{tabla[nombre]['quickselect'][1]:.3f} n, {tabla[nombre]['quickselect'][2]:.1f} ms | "
              f"mediana de medianas {c / n:.3f} n, {1e3 * tm:.1f} ms | híbrido media "
              f"{tabla[nombre]['híbrido'][0]:.3f} n, máx {tabla[nombre]['híbrido'][1]:.3f} n, "
              f"{tabla[nombre]['híbrido'][2]:.1f} ms, cambió a la mediana de medianas en {cambios} de 200")
    # el híbrido cuando sí cambia: forzado con un presupuesto chico, para ver que da bien y cuánto cuesta
    peor, cambios = 0, 0
    for _ in range(200):
        v, c, resto, kk = quickselect(A, k, rng, presupuesto=n)
        if v is None:
            cambios += 1
            v, c2 = mediana_de_medianas(resto, kk)
            c += c2
        assert v == k
        peor = max(peor, c / n)
    print(f"    híbrido con presupuesto n (para forzar el cambio): cambió en {cambios} de 200, máximo {peor:.3f} n")
    # claves repetidas: la variante de dos partes
    for m in (1000, 2000, 4000):
        Z = np.zeros(m, dtype=np.int64)
        _, c = quickselect_dos(Z, (m - 1) // 2, rng)
        _, c3, *_ = quickselect(Z, (m - 1) // 2, rng)
        print(f"    todas iguales, m = {m}: quickselect de dos partes {c} comparaciones = {c / m ** 2:.4f} m²; "
              f"el del libro (con iguales) {c3} = m - 1")
    Zb = np.zeros(4000, dtype=np.int64)
    # el híbrido sobre la variante de dos partes: cortar a las 4m y seguir con la mediana de medianas
    cuenta, A2, kk = 0, Zb, 1999
    while cuenta < 4 * len(Zb):
        mm = len(A2)
        i = int(rng.integers(mm))
        x = A2[i]
        cuenta += mm - 1
        nm = int((A2 < x).sum())
        if kk < nm:
            A2 = A2[A2 < x]
        elif kk == nm:
            break
        else:
            resto = np.delete(A2, i)
            A2 = resto[resto >= x]
            kk -= nm + 1
    else:
        _, c2 = mediana_de_medianas(A2, kk)
        cuenta += c2
    print(f"    híbrido con la variante de dos partes, m = 4000, todas iguales: {cuenta} comparaciones = "
          f"{cuenta / 4000:.2f} m")
    fig1(r, n)
    fig2(tabla)
    guardar_salida()
