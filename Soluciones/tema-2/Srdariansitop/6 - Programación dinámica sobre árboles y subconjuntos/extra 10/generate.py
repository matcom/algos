"""Ejercicio 10 (tema 2, clase 6): medir `held_karp` de §9 hasta que pase de un minuto,
su memoria máxima, una extrapolación a una versión compilada, y una versión por capas.

Cada medición corre en un proceso aparte (`python generate.py medir <version> <n>`),
así la memoria máxima del proceso (PeakWorkingSetSize de Windows, leída con ctypes) es
la de esa sola corrida. Se resta la de un proceso que no hace nada.
"""
import builtins
import ctypes
import itertools
import math
import os
import random
import subprocess
import sys
import time

_SALIDA = []


def print(*a, **k):                      # imprime y guarda en salida.txt
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: naranja = tabla completa (código de §9), azul = por capas, gris = predicción,
# rojo = límites (un minuto, la memoria de la máquina).
NARANJA, AZUL, GRIS, ROJO = "#e08a1e", "#2f6fdd", "#7b8794", "#d64545"


# --- código del capítulo -----------------------------------------------------------
def gira_fuerza_bruta(d):
    n = len(d)
    return min(sum(d[a][b] for a, b in zip((0,) + orden, orden + (0,)))
               for orden in itertools.permutations(range(1, n)))


def held_karp(d):
    n, INF = len(d), math.inf
    todas = (1 << (n - 1)) - 1
    g = [[INF] * n for _ in range(todas + 1)]
    estados = transiciones = 0
    for j in range(1, n):
        g[1 << (j - 1)][j] = d[0][j]
    for S in range(1, todas + 1):
        for j in range(1, n):
            bit = 1 << (j - 1)
            if not S & bit:
                continue
            estados += 1
            resto = S ^ bit
            if resto == 0:
                continue
            mejor = INF
            for i in range(1, n):
                if resto >> (i - 1) & 1:
                    transiciones += 1
                    mejor = min(mejor, g[resto][i] + d[i][j])
            g[S][j] = mejor
    costo = min(g[todas][j] + d[j][0] for j in range(1, n))
    return costo, estados, transiciones


def distancias(n, rng):
    return [[0 if i == j else rng.randint(1, 50) for j in range(n)] for i in range(n)]


# --- la versión por capas --------------------------------------------------------------
def held_karp_capas(d):
    """Solo dos capas: un diccionario {máscara: lista de n valores} para los conjuntos de
    tamaño k − 1 y otro para los de tamaño k. Misma recurrencia, mismo orden de candidatos."""
    n, INF = len(d), math.inf
    ciudades = range(1, n)
    anterior = {}
    for j in ciudades:
        fila = [INF] * n
        fila[j] = d[0][j]
        anterior[1 << (j - 1)] = fila
    transiciones = 0
    for k in range(2, n):
        actual = {}
        for elegido in itertools.combinations(ciudades, k):
            S = 0
            for c in elegido:
                S |= 1 << (c - 1)
            fila = [INF] * n
            for j in elegido:
                resto = S ^ (1 << (j - 1))
                g_resto = anterior[resto]
                mejor = INF
                for i in elegido:
                    if i != j:
                        transiciones += 1
                        mejor = min(mejor, g_resto[i] + d[i][j])
                fila[j] = mejor
            actual[S] = fila
        anterior = actual                  # la capa k − 1 se libera aquí
    (todas, fila), = anterior.items()
    return min(fila[j] + d[j][0] for j in ciudades), transiciones


# --- memoria del proceso (Windows) ----------------------------------------------------
class _Contadores(ctypes.Structure):
    _fields_ = [("cb", ctypes.c_ulong), ("PageFaultCount", ctypes.c_ulong),
                ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
                ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
                ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t)]


def pico_de_memoria():
    c = _Contadores()
    c.cb = ctypes.sizeof(c)
    k32 = ctypes.windll.kernel32
    k32.GetCurrentProcess.restype = ctypes.c_void_p
    k32.K32GetProcessMemoryInfo.argtypes = [ctypes.c_void_p, ctypes.POINTER(_Contadores),
                                            ctypes.c_ulong]
    k32.K32GetProcessMemoryInfo.restype = ctypes.c_int
    assert k32.K32GetProcessMemoryInfo(k32.GetCurrentProcess(), ctypes.byref(c), c.cb)
    return c.PeakWorkingSetSize


class _EstadoMemoria(ctypes.Structure):
    _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]


def memoria_de_la_maquina():
    m = _EstadoMemoria()
    m.dwLength = ctypes.sizeof(m)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.ullTotalPhys


def medir_en_este_proceso(version, n):
    rng = random.Random(n)
    d = distancias(n, rng)
    t0 = time.perf_counter()
    if version == "tabla":
        costo, _, trans = held_karp(d)
    elif version == "capas":
        costo, trans = held_karp_capas(d)
    else:                                  # "nada": la línea base del proceso
        costo, trans = 0, 0
    t = time.perf_counter() - t0
    builtins.print(f"{t} {pico_de_memoria()} {costo} {trans}")


def medir(version, n):
    r = subprocess.run([sys.executable, os.path.abspath(__file__), "medir", version, str(n)],
                       capture_output=True, text=True, check=True)
    t, pico, costo, trans = r.stdout.split()
    return float(t), int(pico), int(costo), int(trans)


def transiciones(n):
    return (n - 1) * (n - 2) * 2 ** (n - 3)


# --- figuras -------------------------------------------------------------------------
def figuras(tabla, capas, base, nmax, c, ram):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    ns = [n for n, *_ in tabla]
    ax.semilogy(ns, [t for _, t, *_ in tabla], "o-", color=NARANJA, label="tabla completa (§9)")
    ax.semilogy([n for n, *_ in capas], [t for _, t, *_ in capas], "s-", color=AZUL,
                label="por capas")
    ax.axhline(60, color=ROJO, ls="--")
    ax.text(ns[0], 70, "un minuto", color=ROJO, fontsize=8)
    ax.set_xlabel("n")
    ax.set_ylabel("segundos (escala log)")
    ax.set_xticks(ns)
    ax.legend(fontsize=8, loc="lower right")
    ax.set_title(f"held_karp en esta máquina: n = {nmax} es el mayor por debajo de un minuto",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_tiempos.png"), dpi=130)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    MB = 2 ** 20
    ax.semilogy(ns, [(p - base) / MB for _, _, p, *_ in tabla], "o-", color=NARANJA,
                label="tabla completa, medida")
    ax.semilogy([n for n, *_ in capas], [(p - base) / MB for _, _, p, *_ in capas], "s-",
                color=AZUL, label="por capas, medida")
    ax.semilogy(ns, [8 * 2 ** (n - 1) * n / MB for n in ns], "--", color=GRIS,
                label="predicción 2ⁿ⁻¹·n números × 8 bytes")
    ax.set_xlabel("n")
    ax.set_ylabel("MiB por encima del proceso vacío")
    ax.set_xticks(ns)
    ax.legend(fontsize=8)
    ax.set_title("Memoria máxima del proceso", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_memoria.png"), dpi=130)
    plt.close(fig)

    fig, ax1 = plt.subplots(figsize=(7.5, 3.8))
    nn = list(range(18, 32))
    ax1.semilogy(nn, [transiciones(n) * c / 100 for n in nn], "o-", color=NARANJA,
                 label="tiempo (s), compilado ×100")
    ax1.semilogy(nn, [8 * 2 ** (n - 1) * n / 2 ** 30 for n in nn], "s-", color=AZUL,
                 label="memoria de la tabla (GiB), 8 bytes por número")
    ax1.axhline(60, color=NARANJA, ls=":")
    ax1.text(nn[0], 75, "60 s", color=NARANJA, fontsize=8)
    ax1.axhline(ram / 2 ** 30, color=AZUL, ls=":")
    ax1.text(nn[0], ram / 2 ** 30 * 1.25, f"RAM {ram / 2**30:.1f} GiB", color=AZUL, fontsize=8)
    ax1.set_xlabel("n")
    ax1.set_xticks(nn)
    ax1.legend(fontsize=8, loc="upper left")
    ax1.set_title("Extrapolación a una versión compilada cien veces más rápida", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_compilado.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "medir":
        medir_en_este_proceso(sys.argv[2], int(sys.argv[3]))
        sys.exit()

    rng = random.Random(1)
    for n in range(2, 9):                  # la versión por capas da lo mismo
        d = distancias(n, rng)
        assert held_karp(d)[0] == held_karp_capas(d)[0] == gira_fuerza_bruta(d)
        assert held_karp(d)[2] == held_karp_capas(d)[1]
    print("held_karp_capas coincide con held_karp y la fuerza bruta para n = 2..8")

    base = medir("nada", 0)[1]
    print(f"proceso vacío: {base / 2**20:.1f} MiB")
    tabla = []
    for n in range(12, 30):
        t, pico, costo, trans = medir("tabla", n)
        assert trans == transiciones(n)
        tabla.append((n, t, pico, costo, trans))
        print(f"tabla  n = {n}: {t:7.2f} s  pico {(pico - base) / 2**20:8.1f} MiB  "
              f"predicción {8 * 2**(n-1) * n / 2**20:7.1f} MiB  "
              f"({t / trans * 1e6:.3f} µs por transición)")
        if t > 60:
            break
    nmax = max(n for n, t, *_ in tabla if t <= 60)
    n_, t_, pico_, *_ = next(f for f in tabla if f[0] == nmax)
    numeros = 2 ** (nmax - 1) * nmax
    print(f"mayor n bajo un minuto: {nmax} ({t_:.1f} s)")
    print(f"  memoria medida {(pico_ - base) / 2**20:.0f} MiB; la tabla tiene {numeros} "
          f"números, {8 * numeros / 2**20:.0f} MiB a 8 bytes; "
          f"medida / predicción = {(pico_ - base) / (8 * numeros):.1f}; "
          f"{(pico_ - base) / numeros:.0f} bytes por número")

    c = t_ / transiciones(nmax)            # segundos por transición en Python
    ram = memoria_de_la_maquina()
    print(f"segundos por transición en n = {nmax}: {c * 1e9:.0f} ns; compilado ×100: "
          f"{c * 1e9 / 100:.1f} ns")
    print(f"memoria de la máquina: {ram / 2**30:.1f} GiB")
    n_tiempo = next(n for n in range(nmax, 60) if transiciones(n) * c / 100 > 60)
    n_mem = next(n for n in range(nmax, 60) if 8 * 2 ** (n - 1) * n > ram)
    for n in range(nmax + 4, max(n_tiempo, n_mem) + 1):
        print(f"  compilado, n = {n}: {transiciones(n) * c / 100:8.1f} s, tabla "
              f"{8 * 2**(n-1) * n / 2**30:6.2f} GiB")
    print(f"primer n que pasa de un minuto: {n_tiempo}; primer n cuya tabla no cabe en la "
          f"RAM: {n_mem}")

    capas = []
    for n in range(12, nmax + 1):
        t, pico, costo, trans = medir("capas", n)
        tt = next(f for f in tabla if f[0] == n)
        assert costo == tt[3] and trans == tt[4]
        capas.append((n, t, pico, costo, trans))
        print(f"capas  n = {n}: {t:7.2f} s  pico {(pico - base) / 2**20:8.1f} MiB  "
              f"(tabla: {tt[1]:.2f} s, {(tt[2] - base) / 2**20:.1f} MiB)")
    nc, tc, pc, *_ = capas[-1]
    print(f"en n = {nmax}: por capas {tc:.1f} s y {(pc - base) / 2**20:.0f} MiB, contra "
          f"{t_:.1f} s y {(pico_ - base) / 2**20:.0f} MiB; memoria / {(pico_ - base) / (pc - base):.1f}")
    filas_capas = max(math.comb(nmax - 1, k - 1) + math.comb(nmax - 1, k)
                      for k in range(1, nmax))
    print(f"filas de n números a la vez en n = {nmax}: tabla {2 ** (nmax - 1)}, por capas "
          f"{filas_capas} (las dos capas centrales); razón {2 ** (nmax - 1) / filas_capas:.1f}")
    figuras(tabla, capas, base, nmax, c, ram)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
