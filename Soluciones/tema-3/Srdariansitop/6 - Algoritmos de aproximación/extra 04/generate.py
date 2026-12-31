"""Ejercicio 4 (tema 3, clase 6): si P != NP, empaquetamiento en cajas no tiene razón alpha < 3/2.

- Reducción: PARTICIÓN (a_1, ..., a_n), S = suma -> objetos de tamaños s_i = 2 a_i / S (fracciones exactas).
  Hay partición <=> caben en 2 cajas; si no, hacen falta al menos 3.
- Comprobación con fuerza bruta (partición y empaquetamiento óptimo) en instancias al azar.
- First fit decreasing como ejemplo de algoritmo polinomial: se buscan instancias "sí" donde usa 3 cajas
  (razón exactamente 3/2).
"""
import builtins
import itertools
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
# Paleta: un color por objeto (ciclo), gris = capacidad 1.
PALETA = ["#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#8e5cc2", "#1aa3a3", "#b0702b", "#7f8c8d"]
GRIS = "#9aa5b1"


def hay_particion(a):
    S = sum(a)
    if S % 2:
        return False
    return any(sum(c) * 2 == S for r in range(len(a) + 1) for c in itertools.combinations(a, r))


def reduccion(a):
    S = sum(a)
    return [Fraction(2 * x, S) for x in a]


def cajas_optimas(s):
    """Menor número de cajas, por ramificación (cada objeto en una caja abierta o en una nueva)."""
    s = sorted(s, reverse=True)
    mejor = [len(s)]

    def poner(j, cajas):
        if len(cajas) >= mejor[0]:
            return
        if j == len(s):
            mejor[0] = len(cajas)
            return
        vistos = set()
        for i in range(len(cajas)):
            if cajas[i] + s[j] <= 1 and cajas[i] not in vistos:
                vistos.add(cajas[i])
                cajas[i] += s[j]
                poner(j + 1, cajas)
                cajas[i] -= s[j]
        cajas.append(s[j])
        poner(j + 1, cajas)
        cajas.pop()

    poner(0, [])
    return mejor[0]


def ffd(s):
    orden = sorted(range(len(s)), key=lambda i: s[i], reverse=True)
    cajas, contenido = [], []
    for i in orden:
        for b in range(len(cajas)):
            if cajas[b] + s[i] <= 1:
                cajas[b] += s[i]
                contenido[b].append(i)
                break
        else:
            cajas.append(s[i])
            contenido.append([i])
    return len(cajas), contenido


def comprobar():
    rng = random.Random(0)
    malos = 0
    si = no = 0
    for _ in range(1500):
        n = rng.randint(2, 8)
        a = [rng.randint(1, 12) for _ in range(n)]
        S = sum(a)
        if S % 2 or max(a) * 2 > S:
            continue                      # se responde "no" sin reducir (ver la prosa)
        s = reduccion(a)
        assert all(0 < x <= 1 for x in s) and sum(s) == 2
        opt = cajas_optimas(s)
        p = hay_particion(a)
        malos += (opt == 2) != p or (not p and opt < 3)
        si += p
        no += not p
    print("1500 sorteos (n de 2 a 8, a_i en 1..12), %d reducidos: %d con partición, %d sin; "
          "'OPT = 2 <=> hay partición' y 'sin partición => OPT >= 3' fallan en %d" % (si + no, si, no, malos))


def buscar_ffd():
    rng = random.Random(1)
    ejemplos = []
    total = malos = 0
    for _ in range(20000):
        n = rng.randint(3, 9)
        a = [rng.randint(1, 20) for _ in range(n)]
        S = sum(a)
        if S % 2 or max(a) * 2 > S or not hay_particion(a):
            continue
        s = reduccion(a)
        total += 1
        k, _ = ffd(s)
        if k == 3:
            malos += 1
            ejemplos.append(a)
    ejemplos.sort(key=lambda a: (len(a), sum(a)))
    print("FFD en %d instancias 'sí' al azar: usa 3 cajas (razón 3/2) en %d" % (total, malos))
    print("ejemplo más corto encontrado:", ejemplos[0], "-> tamaños", [str(x) for x in reduccion(ejemplos[0])])
    return ejemplos[0]


def dibujar(ax, s, contenido, titulo, etiquetas):
    for b, objs in enumerate(contenido):
        y = 0
        for i in objs:
            ax.bar(b, float(s[i]), bottom=y, color=PALETA[i % len(PALETA)], ec="white", width=0.6)
            ax.text(b, y + float(s[i]) / 2, etiquetas[i], ha="center", va="center", color="white", fontsize=9)
            y += float(s[i])
    ax.axhline(1, color=GRIS, ls="--")
    ax.set_xticks(range(len(contenido)))
    ax.set_xticklabels(["caja %d" % (b + 1) for b in range(len(contenido))])
    ax.set_ylim(0, 1.15)
    ax.set_title(titulo, fontsize=9.5)


def fig1(ej_ffd):
    a_si = [3, 3, 2, 2, 2]
    a_no = [3, 3, 3, 1]
    fig, axs = plt.subplots(1, 3, figsize=(13, 4))
    s = reduccion(a_si)
    dibujar(axs[0], s, [[0, 1], [2, 3, 4]], "PARTICIÓN %s (sí: 3+3 = 2+2+2)\n-> 2 cajas" % a_si,
            ["a=%d\n%s" % (x, y) for x, y in zip(a_si, s)])
    s = reduccion(a_no)
    opt = cajas_optimas(s)
    dibujar(axs[1], s, [[0, 3], [1], [2]], "PARTICIÓN %s (no: suma 10, ningún grupo suma 5)\n-> óptimo %d cajas" % (a_no, opt),
            ["a=%d\n%s" % (x, y) for x, y in zip(a_no, s)])
    s = reduccion(ej_ffd)
    k, cont = ffd(s)
    dibujar(axs[2], s, cont, "FFD en %s (sí):\n%d cajas, razón 3/2" % (ej_ffd, k),
            ["%s" % y for y in s])
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_reduccion.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    comprobar()
    ej = buscar_ffd()
    print("ejemplo 'no' de la prosa: [3, 3, 3, 1] -> cajas óptimas", cajas_optimas(reduccion([3, 3, 3, 1])),
          "; partición:", hay_particion([3, 3, 3, 1]))
    fig1(ej)
    guardar_salida()
