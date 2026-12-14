"""Ejercicio 9 (Parte II): quickselect, Markov y un híbrido con la mediana de las medianas.

* quickselect(A, k, cuenta, rng): el de las notas, con tres cubetas (menores, iguales,
  mayores) y una comparación por elemento en cada vuelta (len(A) - 1).
* quickselect_np(A, k, rng): lo mismo con numpy, para las 10 000 corridas con n = 10^5.
  Con el mismo generador elige los mismos pivotes y cuenta lo mismo (se comprueba).
* seleccionar(A, k, cuenta): la mediana de las medianas, con su conteo de comparaciones.
* hibrido(A, k, rng): quickselect mientras lleve menos de 4n comparaciones; después,
  la mediana de las medianas sobre el pedazo que queda.
* quickselect_dos: la partición en dos ("mayores o iguales" a un lado). Es el error
  plantado: con todas las claves iguales es cuadrática.

Uso:  python3 ej09_quickselect.py
"""
import json
import math
import os
import random
import time

import numpy as np


# ---------------------------------------------------------------- quickselect de las notas

def al_azar(A, rng):
    return A[rng.randrange(len(A))]


def ronda_tres(A, k, x):
    """Una vuelta con tres cubetas. Devuelve (A, k) para seguir, o None si x es la respuesta."""
    menores = [a for a in A if a < x]
    iguales = sum(1 for a in A if a == x)
    if k < len(menores):
        return menores, k
    if k < len(menores) + iguales:
        return None
    return [a for a in A if a > x], k - len(menores) - iguales


def ronda_dos(A, k, x):
    """La variante en dos partes: el pivote sale y los iguales van con los mayores."""
    i = A.index(x)
    resto = A[:i] + A[i + 1:]
    menores = [a for a in resto if a < x]
    if k < len(menores):
        return menores, k
    if k == len(menores):
        return None
    return [a for a in resto if a >= x], k - len(menores) - 1


def quickselect(A, k, cuenta, rng, ronda=ronda_tres, elegir=al_azar):
    while True:
        x = elegir(A, rng) if elegir is al_azar else elegir(A, k)
        cuenta[0] += len(A) - 1
        r = ronda(A, k, x)
        if r is None:
            return x
        A, k = r


def quickselect_np(A, k, rng):
    """A es un arreglo de numpy. Devuelve (respuesta, comparaciones)."""
    c = 0
    while True:
        x = A[rng.randrange(len(A))]
        c += len(A) - 1
        menores = A[A < x]
        iguales = int(np.count_nonzero(A == x))
        if k < len(menores):
            A = menores
        elif k < len(menores) + iguales:
            return x, c
        else:
            k -= len(menores) + iguales
            A = A[A > x]


# ---------------------------------------------------------------- mediana de las medianas

def ordenar_grupo(G, cuenta):
    G = list(G)
    for i in range(1, len(G)):
        j = i
        while j > 0:
            cuenta[0] += 1
            if G[j] >= G[j - 1]:
                break
            G[j], G[j - 1] = G[j - 1], G[j]
            j -= 1
    return G


def pivote_mm(A, cuenta, g=5):
    medianas = []
    for i in range(0, len(A), g):
        G = ordenar_grupo(A[i:i + g], cuenta)
        medianas.append(G[(len(G) - 1) // 2])
    return seleccionar(medianas, (len(medianas) - 1) // 2, cuenta, g)


def seleccionar(A, k, cuenta, g=5):
    """El k-ésimo menor de A, con la mediana de las medianas como pivote."""
    if len(A) <= g:
        return ordenar_grupo(A, cuenta)[k]
    x = pivote_mm(A, cuenta, g)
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


# ---------------------------------------------------------------- el híbrido

def hibrido(A, k, rng, presupuesto=4, ronda=ronda_tres, elegir=al_azar, info=None):
    """Quickselect mientras haya gastado menos de presupuesto * n comparaciones; luego,
    la mediana de las medianas sobre lo que queda. Devuelve (respuesta, comparaciones).
    En info (un dict) deja cuánto gastó cada parte y el tamaño del pedazo al cambiar."""
    n = len(A)
    q = [0]
    while True:
        if q[0] >= presupuesto * n:
            m = [0]
            x = seleccionar(A, k, m)
            if info is not None:
                info.update(rapida=q[0], mm=m[0], pedazo=len(A))
            return x, q[0] + m[0]
        x = elegir(A, rng) if elegir is al_azar else elegir(A, k)
        q[0] += len(A) - 1
        r = ronda(A, k, x)
        if r is None:
            if info is not None:
                info.update(rapida=q[0], mm=0, pedazo=0)
            return x, q[0]
        A, k = r


def hibrido_np(A, k, rng, presupuesto=4, info=None):
    """El híbrido con la parte rápida en numpy (mismos pivotes, mismo conteo)."""
    n = len(A)
    q = 0
    while True:
        if q >= presupuesto * n:
            m = [0]
            x = seleccionar([int(v) for v in A], k, m)
            if info is not None:
                info.update(rapida=q, mm=m[0], pedazo=len(A))
            return x, q + m[0]
        x = A[rng.randrange(len(A))]
        q += len(A) - 1
        menores = A[A < x]
        iguales = int(np.count_nonzero(A == x))
        if k < len(menores):
            A = menores
        elif k < len(menores) + iguales:
            if info is not None:
                info.update(rapida=q, mm=0, pedazo=0)
            return int(x), q
        else:
            k -= len(menores) + iguales
            A = A[A > x]


def adversario(A, k):
    """El peor pivote para la vuelta: el extremo más lejos de la posición buscada."""
    return max(A) if k < len(A) / 2 else min(A)


# ---------------------------------------------------------------- pruebas

def probar():
    rng = random.Random(9)
    for _ in range(3000):
        n = rng.randint(1, 120)
        A = [rng.randrange(rng.choice([2, 10, 10 ** 6])) for _ in range(n)]
        k = rng.randrange(n)
        esperado = sorted(A)[k]
        assert quickselect(A, k, [0], rng) == esperado
        assert quickselect(A, k, [0], rng, ronda_dos) == esperado
        assert seleccionar(A, k, [0]) == esperado
        for p in (0, 1, 4):                       # presupuesto 0: todo con mediana de medianas
            for ronda in (ronda_tres, ronda_dos):
                info = {}
                x, c = hibrido(A, k, rng, p, ronda, info=info)
                assert x == esperado
                assert info["rapida"] < p * n + n  # la parte rápida no pasa de (p + 1) n
        x, c = hibrido(A, k, rng, 4, ronda_tres, adversario)
        assert x == esperado

    # numpy cuenta lo mismo que la versión de referencia, con los mismos pivotes
    for semilla in range(500):
        r0 = random.Random(semilla)
        n = r0.randint(1, 400)
        A = r0.sample(range(10 ** 6), n)
        k = r0.randrange(n)
        c = [0]
        x1 = quickselect(A, k, c, random.Random(semilla))
        x2, c2 = quickselect_np(np.array(A), k, random.Random(semilla))
        assert x1 == x2 and c[0] == c2
        for p in (0, 1, 2):
            assert hibrido(A, k, random.Random(semilla), p) == \
                hibrido_np(np.array(A), k, random.Random(semilla), p)

    # con todas las claves iguales la versión de dos partes cuesta exactamente
    # sum_{j=0}^{k} (n - 1 - j), cualquiera sea el pivote; la de tres partes, n - 1
    for n in (1, 2, 7, 50, 300):
        for k in (0, n // 2, n - 1):
            c2, c3 = [0], [0]
            quickselect([5] * n, k, c2, rng, ronda_dos)
            quickselect([5] * n, k, c3, rng)
            assert c2[0] == costo_dos_iguales(n, k) and c3[0] == n - 1


def costo_dos_iguales(n, k):
    return sum(n - 1 - j for j in range(k + 1))


# ---------------------------------------------------------------- experimentos

N = 10 ** 5


def corridas_a(veces=10_000, semilla=1):
    """(a): 'veces' corridas sobre una misma entrada de N elementos distintos."""
    entrada = np.array(random.Random(semilla).sample(range(10 ** 7), N))
    k = (N - 1) // 2
    respuesta = int(np.sort(entrada)[k])
    rng = random.Random(semilla + 1)
    cs = []
    for _ in range(veces):
        x, c = quickselect_np(entrada, k, rng)
        assert x == respuesta
        cs.append(c / N)
    return cs


def entradas(n, semilla=3):
    return {"al azar": random.Random(semilla).sample(range(10 * n), n),
            "ordenada": list(range(n)),
            "todas iguales": [7] * n}


def medir_c(n=N, reps=30):
    """(c): comparaciones / n de los tres algoritmos en las tres entradas."""
    k = (n - 1) // 2
    filas = {}
    for nombre, A in entradas(n).items():
        esperado = sorted(A)[k]
        rng = random.Random(4)
        qs, hb, cambios, t_qs, t_hb = [], [], 0, 0.0, 0.0
        for _ in range(reps):
            c = [0]
            t = time.perf_counter()
            assert quickselect(A, k, c, rng) == esperado
            t_qs += time.perf_counter() - t
            qs.append(c[0] / n)
            info = {}
            t = time.perf_counter()
            x, ch = hibrido(A, k, rng, info=info)
            t_hb += time.perf_counter() - t
            assert x == esperado
            hb.append(ch / n)
            cambios += info["mm"] > 0
        c = [0]
        t = time.perf_counter()
        assert seleccionar(A, k, c) == esperado
        t_mm = time.perf_counter() - t
        filas[nombre] = dict(qs=sum(qs) / reps, qs_max=max(qs), mm=c[0] / n,
                             hb=sum(hb) / reps, hb_max=max(hb), cambios=cambios,
                             t_qs=t_qs / reps, t_mm=t_mm, t_hb=t_hb / reps)
    return filas


def medir_adversario(tamanos=(250, 500, 1000, 2000, 4000, 8000)):
    """Pivotes elegidos por un adversario: quickselect cuadrático, híbrido lineal."""
    filas = []
    for n in tamanos:
        A = random.Random(n).sample(range(10 * n), n)
        k = (n - 1) // 2
        c = [0]
        assert quickselect(A, k, c, None, elegir=adversario) == sorted(A)[k]
        info = {}
        x, ch = hibrido(A, k, None, elegir=adversario, info=info)
        assert x == sorted(A)[k]
        filas.append((n, c[0] / n, ch / n, info["rapida"] / n, info["mm"] / n, info["pedazo"]))
    return filas


def medir_cambio(veces=10_000, semilla=1, presupuesto=4):
    """Con qué frecuencia el híbrido cambia de algoritmo con n = N, y qué pedazo le queda.
    Misma entrada que en (a)."""
    entrada = np.array(random.Random(semilla).sample(range(10 ** 7), N))
    k = (N - 1) // 2
    rng = random.Random(semilla + 2)
    cambios, pedazos, extra, totales = 0, [], [], []
    for _ in range(veces):
        info = {}
        x, c = hibrido_np(entrada, k, rng, presupuesto, info=info)
        totales.append(c / N)
        if info["mm"]:
            cambios += 1
            pedazos.append(info["pedazo"] / N)
            extra.append(info["mm"] / N)
    return cambios / veces, pedazos, extra, totales


def fmt(x, d=2):
    return f"{x:.{d}f}".replace(".", ",")


if __name__ == "__main__":
    datos = {}
    probar()
    print("pruebas: todas pasan (3000 instancias con repetidos contra sorted, numpy = "
          "referencia en 500 casos, costo exacto con claves iguales)\n")

    t = time.perf_counter()
    cs = corridas_a()
    media = sum(cs) / len(cs)
    datos["a"] = cs
    dev = math.sqrt(sum((c - media) ** 2 for c in cs) / len(cs))
    print(f"(a) 10 000 corridas, n = 10^5, mediana ({time.perf_counter() - t:.0f} s)")
    print(f"    comparaciones / n: media {fmt(media, 3)}, desviación {fmt(dev, 3)}, "
          f"mínimo {fmt(min(cs))}, máximo {fmt(max(cs))} = {fmt(max(cs) / media)} veces la media")
    print(f"{'t':>8} {'fracción con C >= t·media':>27} {'Markov 1/t':>11}")
    for tt in (1.1, 1.2, 1.3, 1.5, 2, 3):
        frac = sum(c >= tt * media for c in cs) / len(cs)
        print(f"{fmt(tt, 1):>8} {fmt(frac, 4):>27} {fmt(1 / tt, 3):>11}")
    print(f"    fracción con C >= 4n: {fmt(sum(c >= 4 for c in cs) / len(cs), 4)}\n")

    frac, pedazos, extra, totales = medir_cambio()
    datos["hibrido"] = totales
    print(f"(b) híbrido, 10 000 corridas con n = 10^5: cambia a la mediana de las medianas en "
          f"{fmt(100 * frac, 1)} %")
    if pedazos:
        print(f"    pedazo que queda al cambiar: media {fmt(sum(pedazos) / len(pedazos), 4)} n, "
              f"máximo {fmt(max(pedazos), 4)} n")
        print(f"    lo que gasta la mediana de las medianas ahí: media "
              f"{fmt(sum(extra) / len(extra), 4)} n, máximo {fmt(max(extra), 4)} n")
    print(f"    comparaciones / n del híbrido: media {fmt(sum(totales) / len(totales), 3)}, "
          f"máximo {fmt(max(totales))}")
    for p in (5, 6):
        f2, _, _, t2 = medir_cambio(2000, presupuesto=p)
        print(f"    con presupuesto {p}n (2000 corridas): cambia en {fmt(100 * f2, 1)} %, "
              f"comparaciones / n: media {fmt(sum(t2) / len(t2), 3)}, máximo {fmt(max(t2))}")
    print()

    print("    con pivotes de adversario (siempre el extremo más lejano):")
    print(f"{'n':>8} {'quickselect / n':>16} {'híbrido / n':>12} {'rápida / n':>11} "
          f"{'mediana de medianas / n':>24} {'pedazo':>7}")
    datos["adversario"] = medir_adversario()
    for n, q, h, r, m, p in datos["adversario"]:
        print(f"{n:>8} {fmt(q, 1):>16} {fmt(h):>12} {fmt(r):>11} {fmt(m):>24} {p:>7}")
    print()

    filas = medir_c()
    datos["c"] = filas
    print("(c) comparaciones / n con n = 10^5 (quickselect e híbrido: media de 30 corridas)")
    print(f"{'entrada':>14} {'quickselect':>12} {'mediana de medianas':>20} {'híbrido':>8} "
          f"{'cambios':>8}")
    for nombre, f in filas.items():
        print(f"{nombre:>14} {fmt(f['qs']):>12} {fmt(f['mm']):>20} {fmt(f['hb']):>8} "
              f"{f['cambios']:>5}/30")
    print("    segundos por corrida:")
    for nombre, f in filas.items():
        print(f"{nombre:>14} {fmt(f['t_qs'], 3):>12} {fmt(f['t_mm'], 3):>20} {fmt(f['t_hb'], 3):>8}")
    print()

    print("La variante en dos partes (iguales con los mayores), todas las claves iguales:")
    print(f"{'n':>8} {'quickselect dos / n':>20} {'híbrido dos / n':>16}")
    for n in (1000, 2000, 10 ** 5):
        k = (n - 1) // 2
        if n <= 2000:
            c = [0]
            quickselect([7] * n, k, c, random.Random(1), ronda_dos)
            assert c[0] == costo_dos_iguales(n, k)
        x, ch = hibrido([7] * n, k, random.Random(1), ronda=ronda_dos)
        print(f"{n:>8} {fmt(costo_dos_iguales(n, k) / n, 1):>20} {fmt(ch / n):>16}")

    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "figuras",
                           "ej09_datos.json"), "w") as f:
        json.dump(datos, f)
    print("\n(datos para las figuras en figuras/ej09_datos.json)")
