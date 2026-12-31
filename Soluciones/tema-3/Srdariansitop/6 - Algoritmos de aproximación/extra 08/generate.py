"""Ejercicio 8 (tema 3, clase 6): buscador de malas entradas para LPT y para Graham con m = 2.

- graham, lpt y carga_optima copiados del capítulo.
- Búsqueda al azar: entradas de 2 a 7 tareas con duraciones en [1, 30].
- Búsqueda local (ascenso con reinicios): mueve una duración (al azar o +-1..3), agrega o quita una tarea y,
  para Graham, intercambia dos posiciones del orden de llegada. Acepta movimientos que no empeoran la razón.
- Variante "local + copiar": agrega el movimiento t[i] = t[j] (copiar una duración), que favorece repeticiones.
- Se compara con las cotas 4/3 - 1/(3m) = 7/6 (LPT) y 2 - 1/m = 3/2 (Graham), y con el experimento de la §6,
  reproducido aquí con su misma semilla.
"""
import builtins
import os
import random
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
# Paleta: azul = LPT, naranja = Graham, gris punteado = búsqueda al azar, líneas discontinuas = cotas.
AZUL, NARANJA, GRIS, VERDE, ROJO = "#2f6fdd", "#e08a1e", "#9aa5b1", "#2e9e5b", "#d64545"
M = 2
LO, HI, MAXT = 1, 30, 7


def graham(t, m):
    carga, asign = [0] * m, []
    for x in t:
        i = min(range(m), key=lambda i: carga[i])
        carga[i] += x
        asign.append(i)
    return max(carga), asign


def lpt(t, m):
    return graham(sorted(t, reverse=True), m)


def carga_optima(t, m):
    mejor = sum(t)
    t = sorted(t, reverse=True)

    def poner(j, carga):
        nonlocal mejor
        if max(carga) >= mejor:
            return
        if j == len(t):
            mejor = max(carga)
            return
        for i in range(m):
            if carga[i] not in carga[:i]:
                carga[i] += t[j]
                poner(j + 1, carga)
                carga[i] -= t[j]

    poner(0, [0] * m)
    return mejor


_CACHE = {}


def opt(t):
    clave = tuple(sorted(t))
    if clave not in _CACHE:
        _CACHE[clave] = carga_optima(list(t), M)
    return _CACHE[clave]


def razon(alg, t):
    return Fraction(alg(t, M)[0], opt(t))


def azar(alg, rng, n_eval):
    mejor, arg, curva = Fraction(0), None, []
    for _ in range(n_eval):
        t = [rng.randint(LO, HI) for _ in range(rng.randint(2, MAXT))]
        r = razon(alg, t)
        if r > mejor:
            mejor, arg = r, t
        curva.append(mejor)
    return mejor, arg, curva


def vecino(t, rng, permutar, copiar):
    t = list(t)
    op = rng.random()
    if op < 0.35:
        i = rng.randrange(len(t))
        t[i] = min(HI, max(LO, t[i] + rng.choice([-3, -2, -1, 1, 2, 3])))
    elif op < 0.55:
        t[rng.randrange(len(t))] = rng.randint(LO, HI)
    elif op < 0.7 and len(t) < MAXT:
        t.insert(rng.randrange(len(t) + 1), rng.randint(LO, HI))
    elif op < 0.8 and len(t) > 2:
        t.pop(rng.randrange(len(t)))
    elif op < 0.9 and copiar and len(t) > 1:
        i, j = rng.sample(range(len(t)), 2)
        t[i] = t[j]
    elif permutar and len(t) > 1:
        i, j = rng.sample(range(len(t)), 2)
        t[i], t[j] = t[j], t[i]
    else:
        t[rng.randrange(len(t))] = rng.randint(LO, HI)
    return t


def local(alg, rng, n_eval, permutar, copiar=False, pasos_reinicio=400):
    mejor, arg, curva = Fraction(0), None, []
    evals = 0
    while evals < n_eval:
        t = [rng.randint(LO, HI) for _ in range(rng.randint(2, MAXT))]
        r = razon(alg, t)
        evals += 1
        curva.append(max(mejor, r))
        for _ in range(pasos_reinicio):
            if evals >= n_eval:
                break
            u = vecino(t, rng, permutar, copiar)
            ru = razon(alg, u)
            evals += 1
            if ru >= r:
                t, r = u, ru
            if r > mejor:
                mejor, arg = r, list(t)
            curva.append(max(mejor, r))
    return mejor, arg, curva


def seccion6():
    rng = random.Random(21)
    peor_g, peor_l = {}, {}
    for _ in range(2000):
        m = rng.randint(2, 4)
        t = [rng.randint(1, 20) for _ in range(rng.randint(m + 1, 9))]
        o = carga_optima(t, m)
        g, l = graham(t, m)[0], lpt(t, m)[0]
        peor_g[m] = max(peor_g.get(m, 0), Fraction(g, o))
        peor_l[m] = max(peor_l.get(m, 0), Fraction(l, o))
    print("Experimento de la §6 (Random(21), 2000 entradas, m de 2 a 4, duraciones 1..20):")
    for m in sorted(peor_g):
        print("  m = %d: Graham peor %s (%.3f), LPT peor %s (%.3f)" % (
            m, peor_g[m], float(peor_g[m]), peor_l[m], float(peor_l[m])))
    return peor_g[2], peor_l[2]


def detalle(nombre, alg, t):
    L, asign = alg(t, M)
    orden = sorted(t, reverse=True) if alg is lpt else t
    maq = [[orden[k] for k in range(len(orden)) if asign[k] == i] for i in range(M)]
    print("  %s: entrada %s -> máquinas %s, makespan %d, óptimo %d, razón %s" % (
        nombre, t, maq, L, opt(t), Fraction(L, opt(t))))


if __name__ == "__main__":
    N = 20000
    g6, l6 = seccion6()
    cota_l, cota_g = Fraction(4, 3) - Fraction(1, 3 * M), 2 - Fraction(1, M)
    res = {}
    for nombre, alg, perm in [("LPT", lpt, False), ("Graham", graham, True)]:
        ra, ta, ca = azar(alg, random.Random(1), N)
        rl, tl, cl = local(alg, random.Random(2), N, perm)
        rc, tc, cc = local(alg, random.Random(3), N, perm, copiar=True)
        res[nombre] = (ca, cl, cc)
        cota = cota_l if alg is lpt else cota_g
        print("%s, m = 2, %d evaluaciones por búsqueda (cota %s = %.4f):" % (nombre, N, cota, float(cota)))
        print("  al azar: razón máxima %s (%.4f) en %s; primera vez en la evaluación %d" % (
            ra, float(ra), ta, ca.index(ra) + 1))
        print("  local:   razón máxima %s (%.4f) en %s; primera vez en la evaluación %d" % (
            rl, float(rl), tl, cl.index(rl) + 1))
        print("  local + copiar: razón máxima %s (%.4f) en %s; primera vez en la evaluación %d" % (
            rc, float(rc), tc, cc.index(rc) + 1))
        assert max(ra, rl, rc) <= cota
        detalle("mejor local " + nombre, alg, tl)
        detalle("mejor local + copiar " + nombre, alg, tc)
    print("Comparación con la §6 (m = 2): LPT %s (%.3f) frente a %s; Graham %s (%.3f) frente a %s" % (
        l6, float(l6), cota_l, g6, float(g6), cota_g))

    fig, axs = plt.subplots(1, 2, figsize=(11, 4))
    for ax, nombre, cota, s6 in [(axs[0], "LPT", cota_l, l6), (axs[1], "Graham", cota_g, g6)]:
        ca, cl, cc = res[nombre]
        ax.semilogx(range(1, len(ca) + 1), [float(x) for x in ca], color=GRIS, ls=":", lw=2, label="búsqueda al azar")
        ax.semilogx(range(1, len(cl) + 1), [float(x) for x in cl], color=AZUL if nombre == "LPT" else NARANJA, lw=2,
                    label="búsqueda local")
        ax.semilogx(range(1, len(cc) + 1), [float(x) for x in cc], color="#222222", lw=1.2,
                    label="local + copiar duraciones")
        ax.axhline(float(cota), color=ROJO, ls="--", label="cota %s" % cota)
        ax.axhline(float(s6), color=VERDE, ls="-.", label="peor de la §6 con m = 2: %.3f" % float(s6))
        ax.set_xlabel("evaluaciones (escala log)")
        ax.set_ylabel("mejor razón encontrada")
        ax.set_title("%s, m = 2, a lo sumo 7 tareas en [1, 30]" % nombre, fontsize=10)
        ax.legend(fontsize=8.5, loc="lower right")
        ax.grid(alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_busqueda.png"), dpi=130)
    plt.close(fig)
    guardar_salida()
