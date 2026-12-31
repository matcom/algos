"""Ejercicio 10 (tema 3, clase 2): SAT con cada variable a lo sumo dos veces está en P.

- Limpieza: se quitan literales repetidos dentro de una cláusula y las cláusulas tautológicas.
- Variable con un solo signo (una o dos apariciones): se fija para hacer verdaderos sus literales y se borran sus
  cláusulas (literal puro).
- Variable con dos apariciones de signo opuesto, en (x ∨ A) y (¬x ∨ B): se reemplazan por (A ∨ B) (resolución).
  Si queda la cláusula vacía, la fórmula es insatisfacible.
- Se reconstruye una asignación en orden inverso. Comprobación contra fuerza bruta en fórmulas al azar y tiempo.
"""
import builtins
import itertools
import os
import random
import time
from collections import defaultdict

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
# Paleta: azul = literal puro, naranja = resolución, verde = satisfacible, rojo = insatisfacible, gris = referencias.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"


def limpia(c):
    s = frozenset(c)
    if any(-l in s for l in s):
        return None
    return s


def resuelve(n, clausulas, traza=None, conteo=None):
    """Devuelve una asignación (dict) o None. conteo: dict con 'puros', 'resoluciones', 'max_apariciones'."""
    cl = {}
    ocurre = defaultdict(set)                # variable -> ids de cláusulas
    sig = 0
    for c in clausulas:
        s = limpia(c)
        if s is None:
            continue
        if not s:
            return None
        cl[sig] = s
        for l in s:
            ocurre[abs(l)].add(sig)
        sig += 1
    pila = []
    pendientes = list(range(1, n + 1))
    maxap = 0
    for x in pendientes:
        ids = list(ocurre[x])
        lits = [l for i in ids for l in cl[i] if abs(l) == x]
        maxap = max(maxap, len(lits))
        if not lits:
            continue
        if all(l > 0 for l in lits) or all(l < 0 for l in lits):
            pila.append(("puro", x, lits[0] > 0))
            if traza is not None:
                traza.append(f"{x} puro ({'+' if lits[0] > 0 else '−'}): se borran {len(ids)} cláusulas")
            if conteo is not None:
                conteo["puros"] += 1
            for i in ids:
                for l in cl[i]:
                    ocurre[abs(l)].discard(i)
                del cl[i]
            continue
        # signos opuestos: dos cláusulas distintas (las tautológicas ya no están)
        ip = next(i for i in ids if x in cl[i])
        im = next(i for i in ids if -x in cl[i])
        A = cl[ip] - {x}
        B = cl[im] - {-x}
        pila.append(("resolucion", x, A))
        if conteo is not None:
            conteo["resoluciones"] += 1
        for i in (ip, im):
            for l in cl[i]:
                ocurre[abs(l)].discard(i)
            del cl[i]
        nueva = limpia(A | B)
        if traza is not None:
            traza.append(f"{x} resuelta: (x ∨ {sorted(A)}) y (¬x ∨ {sorted(B)}) -> "
                         + ("tautología, se borra" if nueva is None else f"{sorted(nueva)}"))
        if nueva is None:
            continue
        if not nueva:
            return None
        cl[sig] = nueva
        for l in nueva:
            ocurre[abs(l)].add(sig)
        sig += 1
    if conteo is not None:
        conteo["max_apariciones"] = max(conteo.get("max_apariciones", 0), maxap)
    asig = {x: False for x in range(1, n + 1)}
    for tipo, x, dato in reversed(pila):
        if tipo == "puro":
            asig[x] = dato
        else:
            A = dato
            asig[x] = not any(asig[abs(l)] == (l > 0) for l in A)    # si A ya es verdadera, x = falso
    return asig


def vale(clausulas, a):
    return all(any(a[abs(l)] == (l > 0) for l in c) for c in clausulas)


def al_azar(n, rng, p_dos=0.8):
    lits = []
    for x in range(1, n + 1):
        k = 2 if rng.random() < p_dos else rng.choice([0, 1])
        for _ in range(k):
            lits.append(x if rng.random() < 0.5 else -x)
    rng.shuffle(lits)
    cls = []
    i = 0
    while i < len(lits):
        t = rng.choice([1, 1, 2, 2, 3])
        cls.append(lits[i:i + t])
        i += t
    return cls


def fig1(tiempos):
    fig, ax = plt.subplots(figsize=(7.6, 3.8))
    xs = [t[0] for t in tiempos]
    ax.loglog(xs, [t[1] * 1e3 for t in tiempos], "o-", color=AZUL, label="tiempo medido")
    c = tiempos[0][1] / tiempos[0][0]
    ax.loglog(xs, [c * x * 1e3 for x in xs], "--", color=GRIS, label="recta ∝ tamaño")
    ax.set_xlabel("literales de la fórmula"); ax.set_ylabel("ms")
    ax.set_title("El proceso elimina una variable por paso, con trabajo acotado por paso", fontsize=10)
    ax.legend(fontsize=8); ax.grid(alpha=.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_tiempo.png"), dpi=130)
    plt.close(fig)


def fig2(por_tipo):
    fig, ax = plt.subplots(figsize=(7.6, 3.6))
    ns = sorted(por_tipo)
    pu = [por_tipo[n][0] for n in ns]
    re = [por_tipo[n][1] for n in ns]
    sat = [por_tipo[n][2] for n in ns]
    ax.bar([n - 0.2 for n in ns], pu, 0.4, color=AZUL, label="pasos de literal puro (promedio)")
    ax.bar([n + 0.2 for n in ns], re, 0.4, color=NARANJA, label="pasos de resolución (promedio)")
    ax2 = ax.twinx()
    ax2.plot(ns, sat, "o-", color=VERDE, label="fracción satisfacible")
    ax2.set_ylim(0, 1.05); ax2.set_ylabel("fracción satisfacible")
    ax.set_xlabel("n (variables)"); ax.set_ylabel("pasos")
    ax.set_title("Fórmulas al azar con cada variable a lo sumo dos veces", fontsize=10)
    h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, fontsize=8, loc="upper left"); ax.grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_pasos.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    rng = random.Random(0)
    ej = [[1, 2], [-1, 3], [-2, -3], [4], [-4, 5]]
    traza = []
    a = resuelve(5, ej, traza)
    print(f"ejemplo: {ej}")
    for t in traza:
        print("    " + t)
    print(f"    asignación: {a}; satisface: {vale(ej, a)}")
    ej2 = [[1], [-1, 2], [-2]]
    print(f"ejemplo insatisfacible {ej2}: {resuelve(2, ej2)}")
    dif = malas = total = 0
    maxap = 0
    por_tipo = {}
    for n in range(1, 13):
        pu = re = sat = 0
        for _ in range(200):
            cls = al_azar(n, rng)
            cnt = {"puros": 0, "resoluciones": 0}
            r = resuelve(n, cls, conteo=cnt)
            b = any(vale(cls, dict(zip(range(1, n + 1), bits))) for bits in itertools.product((False, True), repeat=n))
            dif += (r is not None) != b
            malas += r is not None and not vale(cls, r)
            total += 1
            pu += cnt["puros"]; re += cnt["resoluciones"]; sat += b
            maxap = max(maxap, cnt.get("max_apariciones", 0))
        por_tipo[n] = (pu / 200, re / 200, sat / 200)
    print(f"{total} fórmulas al azar con n de 1 a 12 y cada variable a lo sumo dos veces: decisión distinta de la "
          f"fuerza bruta en {dif}; asignaciones devueltas que no satisfacen: {malas}; máximo de apariciones de una "
          f"variable al momento de eliminarla: {maxap}")
    print("fracción satisfacible: " + ", ".join(f"n = {n}: {por_tipo[n][2]:.2f}" for n in (1, 4, 8, 12)))
    tiempos = []
    for n in (1000, 3000, 10000, 30000, 100000, 300000):
        cls = al_azar(n, rng)
        L = sum(map(len, cls))
        mejor = float("inf")
        for _ in range(3):
            t0 = time.perf_counter()
            resuelve(n, cls)
            mejor = min(mejor, time.perf_counter() - t0)
        tiempos.append((L, mejor))
        print(f"n = {n}: {L} literales, {mejor * 1e3:.1f} ms, {mejor / L * 1e9:.0f} ns por literal")
    fig1(tiempos)
    fig2(por_tipo)
    guardar_salida()
