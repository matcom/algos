"""Experimentos del ejercicio 9.  Uso: python ejercicio_09_experimentos.py

Escribe el informe por pantalla y guarda en ejercicio-09-datos.npz lo que necesitan las figuras.
Todo tiene semilla fija: dos corridas dan exactamente el mismo informe (salvo los tiempos).
"""
from __future__ import annotations

import math
import random
import time
from pathlib import Path

import numpy as np

import ejercicio_09 as E

AQUI = Path(__file__).resolve().parent
N = 10 ** 5
R_A = 10_000                                             # corridas del apartado (a)
datos = {}


def wilson(exitos, total, z=1.96):
    """Intervalo de Wilson al 95 % para una proporción (sirve también cuando hay 0 éxitos)."""
    p = exitos / total
    den = 1 + z * z / total
    centro = (p + z * z / (2 * total)) / den
    mitad = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / den
    return max(0.0, centro - mitad), min(1.0, centro + mitad)


def titulo(texto):
    print(f"\n== {texto} ==")


# --------------------------------------------------------------------------- #
# (a) La distribución de las comparaciones de quickselect
# --------------------------------------------------------------------------- #
def parte_a():
    titulo(f"(a) quickselect, n = {N:,}, k = {E.mediana_idx(N):,} (la mediana), {R_A:,} corridas sobre la MISMA entrada")
    A = E.entrada("azar", N)
    k = E.mediana_idx(N)
    r = random.Random(9)
    C = np.array([E.quickselect(A, k, E.al_azar(r))[1] for _ in range(R_A)]) / N
    datos["a_C"] = C
    media, sd = C.mean(), C.std(ddof=1)
    exacto = E.esperado_cerrado(N, k) / N
    ee = sd / math.sqrt(R_A)
    print(f"media medida        {media:.4f} n   (error estándar {ee:.4f})")
    print(f"media exacta        {exacto:.4f} n   (fórmula verificada contra la recurrencia); z = {(media - exacto) / ee:+.2f}")
    print(f"desviación estándar {sd:.4f} n")
    print(f"mínimo / máximo     {C.min():.3f} n / {C.max():.3f} n")
    print("cuantiles 50 / 90 / 99 / 99.9 %: " + " / ".join(f"{q:.3f}" for q in np.quantile(C, [.5, .9, .99, .999])))
    datos["a_media"], datos["a_exacto"] = media, exacto

    print(f"\n{'t':>5} {'corridas >= t·media':>20} {'fracción':>9} {'IC 95 % (Wilson)':>19} {'Markov 1/t':>11} {'medido/Markov':>14}")
    filas = []
    for t in (1.1, 1.2, 1.5, 2, 3):
        c = int(np.sum(C >= t * media))
        lo, hi = wilson(c, R_A)
        print(f"{t:>5} {c:>20,} {c / R_A:>9.4f} {f'[{lo:.4f}, {hi:.4f}]':>19} {1 / t:>11.4f} {c / R_A * t:>14.3f}")
        filas.append((t, c / R_A))
    datos["a_markov"] = np.array(filas)
    c4 = int(np.sum(C >= 4))
    lo, hi = wilson(c4, R_A)
    print(f"\nPr[C >= 4n] = {c4 / R_A:.4f}  [{lo:.4f}, {hi:.4f}]   (4n = {4 / media:.3f} veces la media; Markov: {media / 4:.3f})")
    print(f"corridas con C >= 8n (la cota del libro, sobre la ESPERANZA): {int(np.sum(C >= 8))} de {R_A:,}")
    # Markov vale exactamente para la distribución empírica: ninguna fila puede pasarlo
    assert all(f <= 1 / t + 1e-12 for t, f in filas)


# --------------------------------------------------------------------------- #
# (c) Los dos originales y el híbrido, con tres tipos de entrada
# --------------------------------------------------------------------------- #
def medir(tipo, n, corridas, k=None, semilla=3):
    """Quickselect e híbrido sobre la misma entrada.  En la corrida i los dos usan las MISMAS monedas
    (`Random(semilla·10^6 + i)`), así que el híbrido hace exactamente las mismas elecciones de pivote
    hasta que cambia de algoritmo, y la diferencia entre ambos es la del cambio y nada más."""
    A = E.entrada(tipo, n)
    k = E.mediana_idx(n) if k is None else k
    qs, hy, camb, t_qs, t_hy = [], [], [], [], []
    for i in range(corridas):
        t0 = time.perf_counter()
        v, c = E.quickselect(A, k, E.al_azar(random.Random(semilla * 10 ** 6 + i)))
        t_qs.append(time.perf_counter() - t0)
        t0 = time.perf_counter()
        v2, a, b = E.hibrido(A, k, E.al_azar(random.Random(semilla * 10 ** 6 + i)))
        t_hy.append(time.perf_counter() - t0)
        assert v == v2
        qs.append(c)
        hy.append(a + b)
        camb.append(b > 0)
    qs, hy = np.array(qs) / n, np.array(hy) / n
    return (qs, hy, float(np.mean(camb)), float(np.mean(t_qs)) * 1e3, float(np.mean(t_hy)) * 1e3)


def parte_c():
    titulo(f"(c) n = {N:,}, k = la mediana; quickselect y híbrido: 1 000 corridas; mediana de medianas: determinista")
    tipos = ("azar", "ordenada", "iguales")
    k = E.mediana_idx(N)
    filas = {}
    print(f"{'entrada':>9} | {'quickselect':>26} | {'mediana de medianas':>19} | {'híbrido':>26} | {'cambia':>7} | ms por corrida (media)")
    print(f"{'':>9} | {'media':>7} {'mín':>8} {'máx':>8}   | {'comp / n':>19} | {'media':>7} {'mín':>8} {'máx':>8}   | {'':>7} | {'QS':>5} {'MM':>6} {'híb':>6}")
    for tipo in tipos:
        qs, hy, camb, tq, th = medir(tipo, N, 1000)
        if tipo == "azar":                                       # el MM puede variar entre permutaciones
            cs, ts = [], []
            for s in range(20):
                A = E.entrada("azar", N, semilla=100 + s)
                t0 = time.perf_counter()
                v, c = E.seleccionar_mm(A, k)
                ts.append(time.perf_counter() - t0)
                cs.append(c / N)
            mm, tm = float(np.mean(cs)), float(np.mean(ts)) * 1e3
            rango_mm = (min(cs), max(cs))
            mm_txt = f"{mm:>7.3f}"
        else:
            A = E.entrada(tipo, N)
            t0 = time.perf_counter()
            v, c = E.seleccionar_mm(A, k)
            tm = (time.perf_counter() - t0) * 1e3
            mm = c / N
            mm_txt = f"{mm:>7.3f}"
        filas[tipo] = (qs.mean(), qs.min(), qs.max(), mm, hy.mean(), hy.min(), hy.max(), camb)
        print(f"{tipo:>9} | {qs.mean():>7.3f} {qs.min():>8.3f} {qs.max():>8.3f}   | {mm_txt:>19} | "
              f"{hy.mean():>7.3f} {hy.min():>8.3f} {hy.max():>8.3f}   | {camb:>7.3f} | {tq:>5.1f} {tm:>6.1f} {th:>6.1f}   extra pareado {(hy - qs).mean():+.3f}")
    datos["c_tipos"] = np.array([filas[t] for t in tipos])
    print(f"(mediana de medianas con entrada al azar: promedio de 20 permutaciones distintas, "
          f"cuyo rango es {rango_mm[0]:.3f} a {rango_mm[1]:.3f})")

    titulo("(c) el híbrido según k (entrada al azar, n = 100 000, 1 000 corridas por k)")
    ks = [0, N // 10, N // 4, k, N - 1]
    print(f"{'k':>7} {'quickselect':>12} {'híbrido':>9} {'extra pareado':>14} {'cambia':>8}")
    ks_filas = []
    for kk in ks:
        qs, hy, camb, _, _ = medir("azar", N, 1000, k=kk, semilla=4)
        print(f"{kk:>7} {qs.mean():>12.3f} {hy.mean():>9.3f} {(hy - qs).mean():>+14.3f} {camb:>8.3f}")
        ks_filas.append((kk, qs.mean(), hy.mean(), camb))
    datos["c_k"] = np.array(ks_filas)


def escala():
    titulo("(c) escala: la mediana de una entrada al azar, comparaciones por elemento")
    print(f"{'n':>9} {'corridas':>9} {'quickselect':>12} {'mediana de medianas':>20} {'híbrido':>9} {'extra pareado':>14} {'cambia':>8}")
    filas = []
    for n, corridas in ((10 ** 3, 2000), (10 ** 4, 2000), (10 ** 5, 1000), (10 ** 6, 300)):
        qs, hy, camb, _, _ = medir("azar", n, corridas)
        v, c = E.seleccionar_mm(E.entrada("azar", n), E.mediana_idx(n))
        print(f"{n:>9,} {corridas:>9,} {qs.mean():>12.3f} {c / n:>20.3f} {hy.mean():>9.3f} {(hy - qs).mean():>+14.3f} {camb:>8.3f}")
        filas.append((n, qs.mean(), c / n, hy.mean(), camb))
    datos["escala"] = np.array(filas)


# --------------------------------------------------------------------------- #
# (b) El peor caso medido: un adversario que elige todos los pivotes
# --------------------------------------------------------------------------- #
def peor_caso():
    titulo("(b) peor caso medido: el pivote lo elige un adversario (la mediana)")
    U = E.cota_peor_mm(10 ** 6)
    print("quickselect puro contra el adversario \"siempre el mínimo\"  (cuenta exacta (k+1)(n-1) - k(k+1)/2):")
    print(f"{'n':>8} {'comparaciones':>15} {'por elemento':>13} {'fórmula':>15}")
    qs_adv = []
    for n in (10 ** 3, 3 * 10 ** 3, 10 ** 4, 3 * 10 ** 4):
        A = E.entrada("azar", n)
        k = E.mediana_idx(n)
        v, c = E.quickselect(A, k, E.adversario_minimo)
        f = (k + 1) * (n - 1) - k * (k + 1) // 2
        assert c == f
        print(f"{n:>8,} {c:>15,} {c / n:>13.1f} {f:>15,}")
        qs_adv.append((n, c / n))
    datos["peor_qs"] = np.array(qs_adv)

    print("\nhíbrido contra los cuatro adversarios y tres entradas (comparaciones por elemento; peor de las 12 combinaciones):")
    print(f"{'n':>9} {'quickselect':>12} {'+ mediana de medianas':>22} {'total':>7} {'cota demostrada 5 + U(n)/n':>28}")
    hy_adv = []
    for n in (10 ** 3, 10 ** 4, 10 ** 5, 10 ** 6):
        k = E.mediana_idx(n)
        peor = (0, 0, 0)
        for tipo in ("azar", "ordenada", "iguales"):
            A = E.entrada(tipo, n)
            for nombre, elegir in (("mínimo", lambda: E.adversario_minimo), ("máximo", lambda: E.adversario_maximo),
                                   ("alterno", E.adversario_alterno), ("primero", lambda: E.adversario_primero)):
                v, a, b = E.hibrido(A, k, elegir())
                assert a < 5 * n and a + b <= 5 * n + U[n]
                if a + b > sum(peor[1:]):
                    peor = (tipo + "/" + nombre, a, b)
        _, a, b = peor
        print(f"{n:>9,} {a / n:>12.2f} {b / n:>22.2f} {(a + b) / n:>7.2f} {5 + U[n] / n:>28.2f}")
        hy_adv.append((n, a / n, b / n, 5 + U[n] / n))
    datos["peor_hy"] = np.array(hy_adv)
    m_max = max(range(1, 10 ** 6 + 1), key=lambda m: U[m] / m)
    print(f"(la cota demostrada es 5n + U(n); el mayor U(m)/m para m <= 10^6 es {U[m_max] / m_max:.4f}, en m = {m_max}; "
          f"lo que se demuestra es U(m) <= 80 m, o sea un total de {5 + 80} n)")


# --------------------------------------------------------------------------- #
# (c) La hipótesis "claves distintas": el reparto en dos partes
# --------------------------------------------------------------------------- #
def dos_partes():
    titulo("(c) todas las claves iguales con el reparto en dos partes (el error plantado del capítulo 8, §6)")
    print(f"{'algoritmo':>38} {'n':>9} {'comparaciones':>15} {'por elemento':>13}")
    n = 2000
    A, k = E.entrada("iguales", n), E.mediana_idx(n)
    v, c_ok = E.quickselect(A, k, E.al_azar(random.Random(1)))
    v, c_2 = E.quickselect_dos(A, k, E.al_azar(random.Random(1)))
    assert c_2 == (k + 1) * (n - 1) - k * (k + 1) // 2
    print(f"{'quickselect, tres partes (libro)':>38} {n:>9,} {c_ok:>15,} {c_ok / n:>13.2f}")
    print(f"{'quickselect, dos partes':>38} {n:>9,} {c_2:>15,} {c_2 / n:>13.1f}")
    n = N
    A, k = E.entrada("iguales", n), E.mediana_idx(n)
    v, a, b = E.hibrido_dos(A, k, E.al_azar(random.Random(1)))
    print(f"{'híbrido sobre dos partes':>38} {n:>9,} {a + b:>15,} {(a + b) / n:>13.2f}   ({a / n:.2f} n + {b / n:.2f} n)")
    datos["dos"] = np.array([[2000, c_ok / 2000], [2000, c_2 / 2000], [N, (a + b) / N]])


if __name__ == "__main__":
    t = time.time()
    parte_a()
    parte_c()
    escala()
    peor_caso()
    dos_partes()
    np.savez(AQUI / "ejercicio-09-datos.npz", **datos)
    print(f"\n(tiempo total {time.time() - t:.0f} s)")
