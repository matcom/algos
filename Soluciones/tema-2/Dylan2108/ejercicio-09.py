"""Selección de la mediana inferior (capítulos 6 y 8)."""

from itertools import product
from pathlib import Path
from random import Random
from statistics import mean, median
from time import perf_counter

from matplotlib.figure import Figure

MODOS = ("quickselect", "medianas", "híbrido")
azar = Random(9)


def ordenar(grupo):
    g = list(grupo)
    costo = 0
    for i in range(1, len(g)):
        while i > 0:
            costo += 1
            if g[i - 1] <= g[i]:
                break
            g[i - 1], g[i] = g[i], g[i - 1]
            i -= 1
    return g, costo


def seleccionar(a, k, modo, elegir=azar.randrange, traza=None):
    """Devuelve la clave de rango k y el número de comparaciones entre claves."""
    if modo not in MODOS or not 0 <= k < len(a):
        raise ValueError("Modo o rango inválido")
    limite = 4 * len(a)
    costo = 0
    while len(a) > 1:
        m = len(a)
        if modo == "híbrido" and costo == limite:
            modo = "medianas"
        if modo == "medianas":
            if m <= 5:
                g, c = ordenar(a)
                return g[k], costo + c
            medianas = []
            for i in range(0, m, 5):
                g, c = ordenar(a[i:i + 5])
                costo += c
                medianas.append(g[(len(g) - 1) // 2])
            p, c = seleccionar(medianas, (len(medianas) - 1) // 2, modo)
            costo += c + m
            elementos = a
        else:
            i = elegir(m)
            p = a[i]
            gasto = min(m - 1, limite - costo) if modo == "híbrido" else m - 1
            costo += gasto
            if traza is not None:
                traza.append(gasto)
            # Se omite la propia posición del pivote.
            elementos = a[:i] + a[i + 1:]
            if gasto < m - 1:
                elementos = elementos[:gasto]

        menores, mayores = [], []
        for x in elementos:
            if x < p:
                menores.append(x)
            elif x > p:
                mayores.append(x)
        if modo == "híbrido" and gasto < m - 1:
            continue  # Partición incompleta: se conservan a y k.
        if k < len(menores):
            a = menores
        elif k >= m - len(mayores):
            k -= m - len(mayores)
            a = mayores
        else:
            return p, costo
    return a[0], costo


def pruebas():
    for n in range(1, 8):
        for a in product(range(3), repeat=n):
            for k in range(n):
                for modo in MODOS:
                    assert seleccionar(a, k, modo)[0] == sorted(a)[k]

    a = list(range(100))
    traza = []
    valor, costo = seleccionar(a, 99, "híbrido", lambda m: 0, traza)
    assert valor == 99
    assert traza == [99, 98, 97, 96, 10]
    assert costo == 400 + seleccionar(a[4:], 95, "medianas")[1]
    for modo in ("quickselect", "híbrido"):
        assert seleccionar([8] * 100, 49, modo) == (8, 99)


def distribucion(a, k):
    n = len(a)
    elegir = Random(90).randrange
    costos = []
    for _ in range(10_000):
        valor, c = seleccionar(a, k, "quickselect", elegir)
        assert valor == k
        costos.append(c / n)
    media = mean(costos)
    print(f"Media C/n: {media:.6f}")
    for t in (1.25, 1.5, 1.75, 2, 2.5):
        casos = sum(x > t * media for x in costos)
        print(t, casos, casos / len(costos), f"{1/t:.4f}")

    fig = Figure(figsize=(8, 4), layout="constrained")
    ax = fig.subplots()
    ax.hist(costos, bins=60, color="#246480", edgecolor="white", linewidth=0.4)
    ax.axvline(media, color="#bc4523", label=f"Media: {media:.3f}")
    ax.set(xlabel="Comparaciones / n", ylabel="Corridas",
           title="Quickselect: 10 000 búsquedas de la mediana inferior (n = 100 000)")
    ax.legend()
    fig.savefig(Path(__file__).with_name("ejercicio-09-distribucion.png"), dpi=150)


def medir(a, k):
    n = len(a)
    for nombre, entrada in (("azar", a), ("orden", sorted(a)), ("iguales", [k] * n)):
        for modo in MODOS:
            costos, tiempos = [], []
            for semilla in range(20):
                elegir = Random(semilla).randrange
                inicio = perf_counter()
                valor, c = seleccionar(entrada, k, modo, elegir)
                tiempos.append(1000 * (perf_counter() - inicio))
                assert valor == k
                costos.append(c / n)
            print(nombre, modo, f"{mean(costos):.5f}", f"{median(tiempos):.2f} ms")


if __name__ == "__main__":
    pruebas()
    entrada = list(range(100_000))
    Random(91).shuffle(entrada)
    k = (len(entrada) - 1) // 2
    medir(entrada, k)
    distribucion(entrada, k)
