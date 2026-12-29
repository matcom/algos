"""Ejercicio 8 (tema 3, clase 2): NAE-3SAT es NP-completo.

- Observación: si una asignación cumple una instancia NAE, su complemento (todas las variables cambiadas) también.
- Reducción desde 3-SAT: (a ∨ b ∨ c) -> NAE(a, b, z) ∧ NAE(¬z, c, s), con z nueva por cláusula y s una sola
  variable nueva para toda la fórmula.
- Comprobación con fórmulas 3-SAT al azar (satisfacibles e insatisfacibles), por fuerza bruta; la extensión
  explícita z = ¬(a ∨ b), s = falso; y la simetría por complemento en instancias NAE al azar.
"""
import builtins
import itertools
import os
import random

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
# Paleta: verde = cumple, rojo = no cumple, azul = 3-SAT, naranja = NAE, gris = referencias.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"


def val(l, a):
    return a[abs(l)] if l > 0 else not a[abs(l)]


def sat3(cls, a):
    return all(any(val(l, a) for l in c) for c in cls)


def nae(cls, a):
    return all(any(val(l, a) for l in c) and not all(val(l, a) for l in c) for c in cls)


def reduce(n, cls):
    """Variables nuevas: z_i = n + 1 + i, s = n + m + 1."""
    m = len(cls)
    s = n + m + 1
    res = []
    for i, (a, b, c) in enumerate(cls):
        z = n + 1 + i
        res.append((a, b, z))
        res.append((-z, c, s))
    return n + m + 1, res


def asignaciones(N):
    for bits in itertools.product((False, True), repeat=N):
        yield dict(zip(range(1, N + 1), bits))


def al_azar(n, m, rng):
    return [tuple(v if rng.random() < 0.5 else -v for v in rng.sample(range(1, n + 1), 3)) for _ in range(m)]


def fig1():
    fig, ax = plt.subplots(figsize=(8.8, 3.6))
    cab = ["a", "b", "c", "a∨b∨c", "z = ¬(a∨b)", "NAE(a, b, z)", "NAE(¬z, c, s=0)"]
    filas = []
    colores = []
    for a, b, c in itertools.product((0, 1), repeat=3):
        z = int(not (a or b))
        ok1 = (a or b or z) and not (a and b and z)
        s = 0
        ok2 = ((not z) or c or s) and not ((not z) and c and s)
        cl = int(a or b or c)
        filas.append([a, b, c, cl, z, int(ok1), int(ok2)])
        colores.append(["white"] * 3 + [VERDE if cl else ROJO, "white", VERDE if ok1 else ROJO, VERDE if ok2 else ROJO])
    t = ax.table(cellText=filas, colLabels=cab, cellColours=colores, loc="center", cellLoc="center")
    t.scale(1, 1.3)
    ax.axis("off")
    ax.set_title("Con s = 0 y z = ¬(a ∨ b), las dos cláusulas NAE se cumplen justo cuando a ∨ b ∨ c", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_gadget.png"), dpi=130)
    plt.close(fig)


def fig2(datos):
    fig, ax = plt.subplots(figsize=(7.6, 3.6))
    etiquetas = list(datos)
    si = [datos[k][0] for k in etiquetas]
    no = [datos[k][1] for k in etiquetas]
    ax.bar(etiquetas, si, color=VERDE, label="satisfacibles")
    ax.bar(etiquetas, no, bottom=si, color=GRIS, label="insatisfacibles")
    for i, k in enumerate(etiquetas):
        ax.text(i, si[i] + no[i] + 4, f"{datos[k][2]} fallos", ha="center", fontsize=8)
    ax.set_ylabel("fórmulas"); ax.set_ylim(0, max(a + b for a, b in zip(si, no)) * 1.2)
    ax.set_title("3-SAT al azar contra NAE de la reducción, por fuerza bruta", fontsize=10)
    ax.legend(fontsize=8, loc="lower left", framealpha=1); ax.grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_comprobacion.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    rng = random.Random(0)
    # simetría
    rotas = total = 0
    for _ in range(300):
        n = rng.randint(3, 6)
        cls = al_azar(n, rng.randint(1, 6), rng)
        for a in asignaciones(n):
            if nae(cls, a):
                total += 1
                rotas += not nae(cls, {v: not x for v, x in a.items()})
    print(f"simetría: {total} pares (instancia NAE, asignación que la cumple) al azar; el complemento no la cumple en {rotas}")
    fig1()
    datos = {}
    fallos_ext = 0
    for etiqueta, (nmin, nmax, mmin, mmax) in {"n = 3, m = 1..8": (3, 3, 1, 8), "n = 4, m = 4..10": (4, 4, 4, 10),
                                               "n = 5, m = 1..6": (5, 5, 1, 6)}.items():
        si = no = fallos = 0
        for i in range(200):
            n = rng.randint(nmin, nmax)
            m = rng.randint(mmin, mmax)
            cls = al_azar(n, m, rng)
            if etiqueta.startswith("n = 3") and i % 4 == 0:
                cls = [(x * 1, y * 2, w * 3) for x in (1, -1) for y in (1, -1) for w in (1, -1)]
                m = 8
            N, nae_cls = reduce(n, cls)
            r3 = any(sat3(cls, a) for a in asignaciones(n))
            rn = any(nae(nae_cls, a) for a in asignaciones(N))
            fallos += r3 != rn
            si += r3
            no += not r3
            # la extensión explícita de la prueba
            for a in asignaciones(n):
                if sat3(cls, a):
                    ext = dict(a)
                    for j, (x, y, _) in enumerate(cls):
                        ext[n + 1 + j] = not (val(x, a) or val(y, a))
                    ext[N] = False
                    fallos_ext += not nae(nae_cls, ext)
        datos[etiqueta] = (si, no, fallos)
        print(f"{etiqueta}: 200 fórmulas ({si} satisfacibles, {no} no); respuesta distinta en {fallos}")
    print(f"la extensión z = ¬(a ∨ b), s = falso falla en {fallos_ext} asignaciones que satisfacen la fórmula 3-SAT")
    fig2(datos)
    guardar_salida()
