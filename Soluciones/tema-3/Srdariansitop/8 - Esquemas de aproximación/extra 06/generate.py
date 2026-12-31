"""Ejercicio 6 (tema 3, clase 8): FPTAS para el makespan con m fijo.

- tabla_cargas(t, m): conjunto de vectores de cargas alcanzables, tarea por tarea. Las máquinas son iguales, así
  que cada vector se guarda ordenado (no cambia el makespan). Devuelve el mejor makespan, una asignación y el
  número máximo de estados de una capa.
- fptas_carga(t, m, eps): mu = eps T / (m n), t'_j = piso(t_j / mu) (aritmética entera), tabla exacta sobre t',
  makespan real de la asignación que sale.
- Comprueba: tabla exacta == carga_optima del capítulo; FPTAS <= (1 + eps) OPT; estados <= (T'+1)^(m-1) y
  T' <= mn/eps; estados contra 1/eps y contra n con m = 2, 3.
"""
import builtins
import math
import os
import random
import time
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
# Paleta: azul = m = 2, naranja = m = 3, gris = rectas de referencia.
AZUL, NARANJA, GRIS = "#2f6fdd", "#e08a1e", "#9aa5b1"


def carga_optima(t, m):
    """Del capítulo, §10: makespan mínimo por ramificación con poda."""
    orden = sorted(range(len(t)), key=lambda j: -t[j])
    mejor, mejor_asign = sum(t) + 1, None
    asign = [0] * len(t)

    def poner(k, carga):
        nonlocal mejor, mejor_asign
        if max(carga) >= mejor:
            return
        if k == len(orden):
            mejor, mejor_asign = max(carga), asign[:]
            return
        j = orden[k]
        for i in range(m):
            if carga[i] not in carga[:i]:
                carga[i] += t[j]
                asign[j] = i
                poner(k + 1, carga)
                carga[i] -= t[j]

    poner(0, [0] * m)
    return mejor, mejor_asign


def tabla_cargas(t, m):
    """Vectores de cargas alcanzables (ordenados). Devuelve (makespan, asignación, máx. estados por capa)."""
    capa = {tuple([0] * m): None}
    capas = [capa]
    max_estados = 1
    for x in t:
        nueva = {}
        for est in capa:
            for i in range(m):
                if i and est[i] == est[i - 1]:
                    continue                      # misma carga: mismo resultado
                nv = list(est)
                nv[i] += x
                nv = tuple(sorted(nv))
                if nv not in nueva:
                    nueva[nv] = (est, i)
        capa = nueva
        capas.append(capa)
        max_estados = max(max_estados, len(capa))
    final = min(capa, key=max)
    # reconstrucción: hacia atrás se obtiene, por capa, (estado anterior, posición en el vector ordenado);
    # hacia adelante se elige una máquina real con esa carga
    pasos = []
    est = final
    for j in range(len(t), 0, -1):
        prev, i = capas[j][est]
        pasos.append((prev, i))
        est = prev
    pasos.reverse()
    cargas = [0] * m
    asign = []
    for j, (prev, i) in enumerate(pasos):
        objetivo = prev[i]
        maq = next(k for k in range(m) if cargas[k] == objetivo)
        cargas[maq] += t[j]
        asign.append(maq)
    return max(final), asign, max_estados


def fptas_carga(t, m, eps):
    n, T = len(t), sum(t)
    # t'_j = piso(t_j / mu), mu = eps T / (m n)  =>  t'_j = piso(t_j m n den / (num T))
    tr = [(x * m * n * eps.denominator) // (eps.numerator * T) for x in t]
    _, asign, estados = tabla_cargas(tr, m)
    cargas = [0] * m
    for j, i in enumerate(asign):
        cargas[i] += t[j]
    return max(cargas), asign, estados, sum(tr)


if __name__ == "__main__":
    rng = random.Random(6)
    # 1. la tabla exacta es exacta
    malos = 0
    for _ in range(200):
        m = rng.randint(2, 3)
        t = [rng.randint(1, 30) for _ in range(rng.randint(m, 9))]
        L, asign, _ = tabla_cargas(t, m)
        cargas = [0] * m
        for j, i in enumerate(asign):
            cargas[i] += t[j]
        malos += not (L == carga_optima(t, m)[0] == max(cargas))
    print("tabla exacta: 200 instancias (m = 2, 3; n <= 9), coincide con carga_optima y la asignación "
          "reconstruida tiene ese makespan: fallos %d" % malos)

    # 2. FPTAS: razón y tamaño
    for eps in [Fraction(1), Fraction(1, 2), Fraction(1, 4), Fraction(1, 10)]:
        peor, viol, viol_tam = Fraction(1), 0, 0
        for _ in range(200):
            m = rng.randint(2, 3)
            n = rng.randint(m, 10)
            t = [rng.randint(1, 10 ** 6) for _ in range(n)]
            opt = carga_optima(t, m)[0]
            L, _, estados, Tr = fptas_carga(t, m, eps)
            viol += L > (1 + eps) * opt
            viol_tam += not (Tr <= m * n / eps and estados <= (Tr + 1) ** (m - 1))
            peor = max(peor, Fraction(L, opt))
        print("eps = %-4s: 200 instancias con t_j <= 10^6: peor razón %.4f (cota %.2f), violaciones %d; "
              "T' <= mn/eps y estados <= (T'+1)^(m-1): violaciones %d" % (eps, float(peor), float(1 + eps), viol,
                                                                        viol_tam))

    # 3. la tabla exacta sobre duraciones grandes contra el FPTAS
    t = [rng.randint(1, 10 ** 6) for _ in range(12)]
    t0 = time.perf_counter()
    L_ex, _, est_ex = tabla_cargas(t, 2)
    t_ex = time.perf_counter() - t0
    t0 = time.perf_counter()
    L_f, _, est_f, _ = fptas_carga(t, 2, Fraction(1, 10))
    t_f = time.perf_counter() - t0
    print("n = 12, m = 2, t_j <= 10^6 (T = %d): tabla exacta %d estados máx. por capa, %.3f s, makespan %d; "
          "FPTAS eps = 1/10: %d estados, %.3f s, makespan %d (razón %.5f)" % (
              sum(t), est_ex, t_ex, L_ex, est_f, t_f, L_f, L_f / L_ex))

    # 4. estados contra 1/eps y contra n
    curvas = {}
    for m in [2, 3]:
        t = [rng.randint(1, 10 ** 6) for _ in range(20)]
        fila = []
        for k in [2, 4, 8, 16, 32]:
            _, _, est, Tr = fptas_carga(t, m, Fraction(1, k))
            fila.append((k, est))
        curvas[m] = fila
        print("m = %d, n = 20: estados máx. por capa contra 1/eps: %s" % (m, fila))
    for m in [2, 3]:
        fila = []
        for n in [5, 10, 20, 40]:
            t = [rng.randint(1, 10 ** 6) for _ in range(n)]
            _, _, est, _ = fptas_carga(t, m, Fraction(1, 4))
            fila.append((n, est))
        print("m = %d, eps = 1/4: estados máx. por capa contra n: %s" % (m, fila))
    for m in [2, 3]:
        (k1, e1), (k2, e2) = curvas[m][1], curvas[m][-1]
        print("m = %d: pendiente log-log de estados contra 1/eps entre 1/eps = 4 y 32: %.2f (cota m - 1 = %d)" % (
            m, math.log(e2 / e1) / math.log(k2 / k1), m - 1))

    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    for m, color in [(2, AZUL), (3, NARANJA)]:
        ks = [k for k, _ in curvas[m]]
        es = [e for _, e in curvas[m]]
        ax.loglog(ks, es, "o-", color=color, label="m = %d" % m)
        ref = [es[-1] * (k / ks[-1]) ** (m - 1) for k in ks]
        ax.loglog(ks, ref, ":", color=GRIS)
    ax.set_xlabel("1/ε")
    ax.set_ylabel("vectores de cargas en la capa más grande")
    ax.set_title("FPTAS de makespan, n = 20: el grado en 1/ε crece con m", fontsize=10)
    ax.legend(fontsize=9, title="punteadas: pendiente m − 1", title_fontsize=8.5)
    ax.grid(alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_estados.png"), dpi=130)
    plt.close(fig)
    guardar_salida()
