"""ejercicio-09: quickselect, mediana de medianas, e híbrido.

Implementa los tres algoritmos de selección del ejercicio 9, cuenta
comparaciones, y corre las mediciones de (a) y (c).

Uso:
    python3 ejercicio-09.py            # experimento completo
    python3 ejercicio-09.py --rapido   # n y corridas más chicos, para depurar
"""

from __future__ import annotations

import argparse
import os
import random
import statistics
import sys
import time

# ---------------------------------------------------------------------------
# Utilidades de conteo
# ---------------------------------------------------------------------------

# Cada ronda de quickselect compara el pivote contra los otros m - 1 elementos.
# La mediana de las medianas, al repartir, compara cada elemento una o dos veces
# (primero <, después ==).


def _ordenar_grupo(G, cuenta):
    """Inserción sobre un grupo chico, contando comparaciones."""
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


# ---------------------------------------------------------------------------
# Mediana de las medianas (grupos de 5)
# ---------------------------------------------------------------------------

def pivote_mom(A, cuenta, g=5):
    """Mediana de las medianas de los grupos de g."""
    medianas = []
    for i in range(0, len(A), g):
        G = _ordenar_grupo(A[i : i + g], cuenta)
        medianas.append(G[(len(G) - 1) // 2])
    return mediana_de_medianas(medianas, (len(medianas) - 1) // 2, cuenta, g)


def mediana_de_medianas(A, k, cuenta, g=5):
    """El k-ésimo menor de A. k = 0 es el mínimo."""
    if len(A) <= g:
        return _ordenar_grupo(A, cuenta)[k]
    x = pivote_mom(A, cuenta, g)
    menores, iguales, mayores = [], [], []
    for a in A:
        cuenta[0] += 1
        if a < x:
            menores.append(a)
        else:
            cuenta[0] += 1
            (iguales if a == x else mayores).append(a)
    if k < len(menores):
        return mediana_de_medianas(menores, k, cuenta, g)
    if k < len(menores) + len(iguales):
        return x
    return mediana_de_medianas(
        mayores, k - len(menores) - len(iguales), cuenta, g
    )


# ---------------------------------------------------------------------------
# Quickselect (pivote al azar, tres cubetas)
# ---------------------------------------------------------------------------

def quickselect(A, k, cuenta):
    """El k-ésimo menor, con pivote uniforme. Siempre responde bien."""
    A = list(A)
    while True:
        x = random.choice(A)
        cuenta[0] += len(A) - 1
        menores = [a for a in A if a < x]
        iguales = sum(1 for a in A if a == x)
        if k < len(menores):
            A = menores
        elif k < len(menores) + iguales:
            return x
        else:
            k -= len(menores) + iguales
            A = [a for a in A if a > x]


def quickselect_inplace(A, k, cuenta):
    """Misma cuenta que quickselect, sin listas nuevas. A se reordena."""
    lo, hi = 0, len(A) - 1
    while True:
        if lo == hi:
            return A[lo]
        p = lo + int(random.random() * (hi - lo + 1))
        A[lo], A[p] = A[p], A[lo]
        x = A[lo]
        cuenta[0] += hi - lo
        lt, i, gt = lo, lo + 1, hi
        while i <= gt:
            ai = A[i]
            if ai < x:
                A[lt], A[i] = ai, A[lt]
                lt += 1
                i += 1
            elif ai > x:
                A[i], A[gt] = A[gt], ai
                gt -= 1
            else:
                i += 1
        if k < lt:
            hi = lt - 1
        elif k > gt:
            lo = gt + 1
        else:
            return x


# ---------------------------------------------------------------------------
# Híbrido: quickselect hasta 4n comparaciones, después mediana de medianas
# ---------------------------------------------------------------------------

def hibrido(A, k, cuenta, n0=None):
    """Quickselect; si ya gastó 4 n0 comparaciones, sigue con MoM.

    n0 es el tamaño de la entrada original. El tope 4 n0 se mide desde el
    comienzo de esta llamada, no sobre el pedazo que queda.
    """
    A = list(A)
    if n0 is None:
        n0 = len(A)
    tope = 4 * n0
    while True:
        if cuenta[0] >= tope:
            return mediana_de_medianas(A, k, cuenta)
        if len(A) <= 5:
            return _ordenar_grupo(A, cuenta)[k]
        x = random.choice(A)
        cuenta[0] += len(A) - 1
        menores, iguales, mayores = [], [], []
        for a in A:
            if a < x:
                menores.append(a)
            elif a == x:
                iguales.append(a)
            else:
                mayores.append(a)
        if k < len(menores):
            A = menores
        elif k < len(menores) + len(iguales):
            return x
        else:
            k -= len(menores) + len(iguales)
            A = mayores


def hibrido_inplace(A, k, cuenta, n0=None):
    """Híbrido in-place: misma regla de corte, misma cuenta."""
    if n0 is None:
        n0 = len(A)
    tope = 4 * n0
    lo, hi = 0, len(A) - 1
    while True:
        m = hi - lo + 1
        if cuenta[0] >= tope:
            return mediana_de_medianas(A[lo : hi + 1], k - lo, cuenta)
        if m <= 5:
            return _ordenar_grupo(A[lo : hi + 1], cuenta)[k - lo]
        p = lo + int(random.random() * m)
        A[lo], A[p] = A[p], A[lo]
        x = A[lo]
        cuenta[0] += m - 1
        lt, i, gt = lo, lo + 1, hi
        while i <= gt:
            ai = A[i]
            if ai < x:
                A[lt], A[i] = ai, A[lt]
                lt += 1
                i += 1
            elif ai > x:
                A[i], A[gt] = A[gt], ai
                gt -= 1
            else:
                i += 1
        if k < lt:
            hi = lt - 1
        elif k > gt:
            lo = gt + 1
        else:
            return x


# ---------------------------------------------------------------------------
# Pruebas contra sorted
# ---------------------------------------------------------------------------

def probar_oraculo(semilla=0):
    random.seed(semilla)
    for _ in range(400):
        n = random.randint(1, 80)
        universo = random.choice([3, 20, 10**6])
        A = [random.randrange(universo) for _ in range(n)]
        k = random.randrange(n)
        esperado = sorted(A)[k]
        for f in (quickselect, quickselect_inplace, mediana_de_medianas, hibrido, hibrido_inplace):
            B = list(A)
            cuenta = [0]
            assert f(B, k, cuenta) == esperado, f.__name__
    # todos iguales
    for n in (1, 2, 5, 17, 64):
        A = [7] * n
        k = n // 2
        for f in (quickselect, mediana_de_medianas, hibrido):
            assert f(list(A), k, [0]) == 7
    # ordenada
    A = list(range(50))
    assert quickselect(list(A), 24, [0]) == 24
    assert mediana_de_medianas(list(A), 24, [0]) == 24
    assert hibrido(list(A), 24, [0]) == 24
    print("oráculo: 400 instancias al azar, iguales y ordenada: ok")


# ---------------------------------------------------------------------------
# (a) 10 000 corridas sobre la misma entrada
# ---------------------------------------------------------------------------

def experimento_a(n=10**5, corridas=10_000, semilla=1, carpeta="figuras"):
    random.seed(semilla)
    A0 = random.sample(range(10 * n), n)
    k = (n - 1) // 2
    esperado = sorted(A0)[k]
    ratios = []
    t0 = time.perf_counter()
    for i in range(corridas):
        cuenta = [0]
        B = list(A0)
        got = quickselect_inplace(B, k, cuenta)
        if got != esperado:
            raise AssertionError(f"corrida {i}: {got} != {esperado}")
        ratios.append(cuenta[0] / n)
        if (i + 1) % 1000 == 0:
            print(f"  (a) {i + 1}/{corridas} corridas", flush=True)
    elapsed = time.perf_counter() - t0
    media = statistics.mean(ratios)
    print(f"n = {n}   corridas = {corridas}   {elapsed:.1f} s")
    print(f"media C/n = {media:.4f}   min = {min(ratios):.4f}   max = {max(ratios):.4f}")
    print(f"desv. est. = {statistics.pstdev(ratios):.4f}")

    ts = [1.1, 1.2, 1.5, 2.0, 3.0]
    filas_markov = []
    print(f"{'t':>6} {'medido':>10} {'Markov 1/t':>12}")
    for t in ts:
        frac = sum(r >= t * media for r in ratios) / len(ratios)
        filas_markov.append((t, frac, 1 / t))
        print(f"{t:>6.1f} {frac:>10.6f} {1 / t:>12.4f}")
    print(f"la peor corrida: {max(ratios) / media:.3f} veces la media")

    os.makedirs(carpeta, exist_ok=True)
    ruta = os.path.join(carpeta, "ejercicio-09-histograma.png")
    dibujar_histograma(ratios, media, ruta, n, corridas)
    return {
        "n": n,
        "corridas": corridas,
        "media": media,
        "min": min(ratios),
        "max": max(ratios),
        "desv": statistics.pstdev(ratios),
        "markov": filas_markov,
        "peor_sobre_media": max(ratios) / media,
        "segundos": elapsed,
        "histograma": ruta,
        "ratios": ratios,
    }


def dibujar_histograma(ratios, media, ruta, n, corridas):
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(8.2, 4.6))
    ax.hist(ratios, bins=60, color="#3d5a80", edgecolor="white", linewidth=0.4)
    ax.axvline(media, color="#e07a3d", linewidth=1.6, label=f"media = {media:.3f}")
    ax.axvline(4.0, color="#9b2226", linewidth=1.2, linestyle="--", label="tope 4 del híbrido")
    ax.set_xlabel("comparaciones / n")
    ax.set_ylabel("corridas")
    ax.set_title(
        f"Quickselect, mediana de n = {n:,} distintos, {corridas:,} corridas"
        .replace(",", " ")
    )
    ax.legend(frameon=False)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    fig.savefig(ruta, dpi=140)
    plt.close(fig)
    print(f"histograma en {ruta}")


# ---------------------------------------------------------------------------
# (c) tres algoritmos, tres familias de entradas
# ---------------------------------------------------------------------------

def _entrada(tipo, n, semilla):
    rng = random.Random(semilla)
    if tipo == "azar":
        return rng.sample(range(10 * n), n)
    if tipo == "ordenada":
        return list(range(n))
    if tipo == "iguales":
        return [7] * n
    raise ValueError(tipo)


ALGOS_C = {
    "quickselect": lambda A, k, c: quickselect_inplace(A, k, c),
    "mediana de medianas": lambda A, k, c: mediana_de_medianas(A, k, c),
    "híbrido": lambda A, k, c: hibrido_inplace(A, k, c),
}


def experimento_c(n=10**5, repeticiones=None, semilla=2):
    """Mide comparaciones / n. MoM es determinista: una corrida basta.

    repeticiones: dict nombre -> cuántas veces repetir (el azar está en el
    algoritmo, no en la entrada, salvo 'azar' que fija una entrada).
    """
    if repeticiones is None:
        repeticiones = {
            "quickselect": 40,
            "mediana de medianas": 1,
            "híbrido": 40,
        }
    k = (n - 1) // 2
    filas = []
    print(f"{'entrada':>10} {'algoritmo':>22} {'C/n':>8} {'min':>8} {'max':>8} {'rep':>5}")
    for tipo in ("azar", "ordenada", "iguales"):
        A0 = _entrada(tipo, n, semilla + {"azar": 0, "ordenada": 1, "iguales": 2}[tipo])
        esperado = sorted(A0)[k]
        for nombre, f in ALGOS_C.items():
            reps = repeticiones[nombre]
            valores = []
            for _ in range(reps):
                cuenta = [0]
                B = list(A0)
                got = f(B, k, cuenta)
                if got != esperado:
                    raise AssertionError(f"{nombre} {tipo}: {got} != {esperado}")
                valores.append(cuenta[0] / n)
            media = statistics.mean(valores)
            filas.append((tipo, nombre, media, min(valores), max(valores), reps))
            print(
                f"{tipo:>10} {nombre:>22} {media:>8.3f} {min(valores):>8.3f} "
                f"{max(valores):>8.3f} {reps:>5}"
            )
    return filas


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

def parse_args(argv):
    p = argparse.ArgumentParser(description="ejercicio-09: seleccionar la mediana")
    p.add_argument("--rapido", action="store_true", help="n y corridas chicos")
    p.add_argument("--n", type=int, default=None)
    p.add_argument("--corridas", type=int, default=None)
    p.add_argument("--solo-pruebas", action="store_true")
    return p.parse_args(argv)


def main(argv=None):
    args = parse_args(argv if argv is not None else sys.argv[1:])
    probar_oraculo()
    if args.solo_pruebas:
        return 0
    if args.rapido:
        n = args.n or 2000
        corridas = args.corridas or 500
        reps_c = {"quickselect": 20, "mediana de medianas": 1, "híbrido": 20}
    else:
        n = args.n or 10**5
        corridas = args.corridas or 10_000
        reps_c = {"quickselect": 40, "mediana de medianas": 1, "híbrido": 40}
    print("\n=== (a) distribución de quickselect ===")
    experimento_a(n=n, corridas=corridas)
    print("\n=== (c) tres algoritmos, tres entradas ===")
    experimento_c(n=n, repeticiones=reps_c)
    return 0


if __name__ == "__main__":
    sys.setrecursionlimit(20_000)
    raise SystemExit(main())
