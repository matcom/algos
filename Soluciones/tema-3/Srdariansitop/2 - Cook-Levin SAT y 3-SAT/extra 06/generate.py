"""Ejercicio 6 (tema 3, clase 2): 3-SAT con cada variable a lo sumo tres veces sigue siendo NP-completo.

- Una variable x con k >= 2 apariciones se reemplaza por copias x_1..x_k, una por aparición, y se agrega el ciclo
  (¬x_1 ∨ x_2)(¬x_2 ∨ x_3)...(¬x_k ∨ x_1). Cada copia aparece tres veces: una en su cláusula y dos en el ciclo.
- Comprobación con fórmulas 3-SAT al azar: a lo sumo 3 apariciones por variable, cláusulas de 2 o 3 literales,
  equisatisfacibilidad, y número de modelos igual (las copias quedan forzadas a valer lo mismo).
- Tamaño: con L apariciones en total se agregan a lo sumo L cláusulas de 2 literales y L variables.
"""
import builtins
import itertools
import os
import random
from collections import Counter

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
# Paleta: azul = cláusulas originales, naranja = cláusulas del ciclo, gris = referencias.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"


def transforma(n, clausulas):
    """Devuelve (n', cláusulas', copias) con copias[x] = lista de variables nuevas de x."""
    apar = Counter(abs(l) for c in clausulas for l in c)
    sig = 1
    copias, usadas = {}, {}
    for x in range(1, n + 1):
        k = apar[x]
        copias[x] = list(range(sig, sig + max(k, 1)))
        sig += max(k, 1)
        usadas[x] = 0
    nuevas = []
    for c in clausulas:
        nc = []
        for l in c:
            x = abs(l)
            v = copias[x][usadas[x]] if apar[x] >= 2 else copias[x][0]
            usadas[x] += 1
            nc.append(v if l > 0 else -v)
        nuevas.append(nc)
    ciclo = []
    for x in range(1, n + 1):
        cs = copias[x]
        if apar[x] >= 2:
            for i in range(len(cs)):
                ciclo.append([-cs[i], cs[(i + 1) % len(cs)]])
    return sig - 1, nuevas, ciclo, copias


def modelos(n, clausulas):
    """Cuenta modelos con máscaras de bits."""
    pos = [(sum(1 << (l - 1) for l in c if l > 0), sum(1 << (-l - 1) for l in c if l < 0)) for c in clausulas]
    cnt = 0
    for a in range(1 << n):
        if all((p & a) or (q & ~a) for p, q in pos):
            cnt += 1
    return cnt


def dpll(clausulas):
    """Satisfacibilidad con propagación unitaria y ramificación; las cláusulas son listas de enteros."""
    cl = [list(c) for c in clausulas]
    while True:
        if any(len(c) == 0 for c in cl):
            return False
        unit = next((c[0] for c in cl if len(c) == 1), None)
        if unit is None:
            break
        cl = [[m for m in c if m != -unit] for c in cl if unit not in c]
    if not cl:
        return True
    l = cl[0][0]
    for v in (l, -l):
        if dpll([[m for m in c if m != -v] for c in cl if v not in c]):
            return True
    return False


def al_azar(n, m, rng):
    return [[v if rng.random() < 0.5 else -v for v in rng.sample(range(1, n + 1), 3)] for _ in range(m)]


def nombre(v, copias):
    for x, cs in copias.items():
        if v in cs:
            return f"{'xyzw'[x - 1]}{cs.index(v) + 1}" if len(cs) > 1 else "xyzw"[x - 1]


def fig1():
    phi = [[1, 2, 3], [-1, 2, -3], [1, -2, 3], [-1, -2, -3]]
    n2, nuevas, ciclo, copias = transforma(3, phi)
    lit = lambda l: ("¬" if l < 0 else "") + nombre(abs(l), copias)
    orig = lambda l: ("¬" if l < 0 else "") + "xyz"[abs(l) - 1]
    fig, ax = plt.subplots(figsize=(9.4, 3.9))
    ax.text(0.0, 0.95, "φ = " + " ∧ ".join("(" + " ∨ ".join(orig(l) for l in c) + ")" for c in phi),
            fontsize=10, transform=ax.transAxes)
    ax.text(0.0, 0.75, "cláusulas originales con copias:", fontsize=9, color=AZUL, transform=ax.transAxes)
    ax.text(0.0, 0.62, " ∧ ".join("(" + " ∨ ".join(lit(l) for l in c) + ")" for c in nuevas),
            fontsize=10, color=AZUL, transform=ax.transAxes)
    ax.text(0.0, 0.45, "ciclos de implicaciones (cláusulas de 2 literales):", fontsize=9, color=NARANJA, transform=ax.transAxes)
    for k, x in enumerate((1, 2, 3)):
        cs = copias[x]
        texto = " ∧ ".join("(" + lit(-cs[i]) + " ∨ " + lit(cs[(i + 1) % len(cs)]) + ")" for i in range(len(cs)))
        cadena = " → ".join(nombre(v, copias) for v in cs + [cs[0]])
        ax.text(0.0, 0.32 - 0.12 * k, f"{texto}     es decir  {cadena}", fontsize=9, color=NARANJA,
                transform=ax.transAxes)
    ax.axis("off")
    ax.set_title("Cada variable aparece 4 veces en φ; cada copia aparece 3 veces en φ'", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_copias.png"), dpi=130)
    plt.close(fig)
    return phi, n2, nuevas, ciclo


def fig2(datos):
    fig, ax = plt.subplots(figsize=(7.4, 3.8))
    Ls = [d[0] for d in datos]
    ax.plot(Ls, [d[1] for d in datos], "o", color=AZUL, ms=4, label="variables de φ'")
    ax.plot(Ls, [d[2] for d in datos], "s", color=NARANJA, ms=4, label="cláusulas de φ'")
    ax.plot([0, max(Ls)], [0, max(Ls)], "--", color=GRIS, label="L")
    ax.plot([0, max(Ls)], [0, 4 / 3 * max(Ls)], ":", color=GRIS, label="m + L = 4L/3")
    ax.set_xlabel("L = apariciones de variables en φ"); ax.set_ylabel("tamaño de φ'")
    ax.set_title("El tamaño crece linealmente con el de φ", fontsize=10)
    ax.legend(fontsize=8); ax.grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_tamano.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    rng = random.Random(0)
    phi, n2, nuevas, ciclo = fig1()
    print(f"ejemplo: φ con 3 variables y 4 cláusulas -> φ' con {n2} variables, {len(nuevas)} + {len(ciclo)} cláusulas; "
          f"modelos de φ: {modelos(3, phi)}, de φ': {modelos(n2, nuevas + ciclo)}")
    malas = dif = dif_modelos = largos = total = 0
    sat = 0
    contados = 0
    for i in range(600):
        n = 3 if i % 2 else rng.randint(3, 5)
        m = rng.randint(4, 8) if i % 2 else rng.randint(1, 5)
        phi = al_azar(n, m, rng)
        if i % 10 == 1:                                  # las 8 cláusulas sobre x, y, z: insatisfacible
            phi = [[a * 1, b * 2, c * 3] for a in (1, -1) for b in (1, -1) for c in (1, -1)]
        n2, nuevas, ciclo, _ = transforma(n, phi)
        todas = nuevas + ciclo
        ap = Counter(abs(l) for c in todas for l in c)
        malas += max(ap.values()) > 3
        largos += any(len(c) not in (2, 3) for c in todas)
        m1 = modelos(n, phi)
        dif += (m1 > 0) != dpll(todas)
        if n2 <= 16:
            dif_modelos += m1 != modelos(n2, todas)
            contados += 1
        sat += m1 > 0
        total += 1
    print(f"{total} fórmulas 3-SAT al azar ({sat} satisfacibles, {total - sat} no): variables con más de 3 "
          f"apariciones en φ': {malas}; cláusulas que no tienen 2 o 3 literales: {largos}; satisfacibilidad distinta "
          f"(DPLL sobre φ'): {dif}; número de modelos distinto, en las {contados} con φ' de hasta 16 variables: {dif_modelos}")
    datos = []
    for m in (5, 10, 20, 40, 80, 160):
        phi = al_azar(max(3, m // 4), m, rng)
        n2, nuevas, ciclo, _ = transforma(max(3, m // 4), phi)
        L = 3 * m
        datos.append((L, n2, len(nuevas) + len(ciclo)))
        print(f"m = {m}: L = {L} apariciones; φ' tiene {n2} variables y {len(nuevas) + len(ciclo)} cláusulas")
    fig2(datos)
    guardar_salida()
