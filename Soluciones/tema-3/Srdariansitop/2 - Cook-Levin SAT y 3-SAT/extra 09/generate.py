"""Ejercicio 9 (tema 3, clase 2): EXACTAMENTE-UNO-3SAT es NP-completo.

- Gadget para (x ∨ y ∨ z), con cuatro variables nuevas a, b, c, d:
      R(¬x, a, b) ∧ R(b, y, c) ∧ R(c, d, ¬z),     R = "exactamente uno verdadero".
- Fuerza bruta sobre los 8 casos de (x, y, z): cuántas extensiones (a, b, c, d) cumplen las tres cláusulas.
- Comprobación global: fórmulas 3-SAT al azar contra la instancia de exactamente-uno, por fuerza bruta.
- Búsqueda: cuántos gadgets de la misma forma R(±x, ·, ·) R(·, ±y, ·) R(·, ·, ±z) con variables nuevas funcionan.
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
# Paleta: verde = cumple / hay extensión, rojo = no, azul = variables nuevas, gris = referencias.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"


def val(l, asig):
    return asig[abs(l)] if l > 0 else not asig[abs(l)]


def uno(cls, asig):
    return all(sum(val(l, asig) for l in c) == 1 for c in cls)


def gadget(x, y, z, nuevas):
    a, b, c, d = nuevas
    return [(-x, a, b), (b, y, c), (c, d, -z)]


def extensiones(cls, asig, nuevas):
    res = []
    for bits in itertools.product((False, True), repeat=len(nuevas)):
        aa = dict(asig)
        aa.update(zip(nuevas, bits))
        if uno(cls, aa):
            res.append(bits)
    return res


def reduce(n, cls):
    res = []
    sig = n + 1
    for (x, y, z) in cls:
        nuevas = list(range(sig, sig + 4))
        sig += 4
        res += gadget(x, y, z, nuevas)
    return sig - 1, res


def al_azar(n, m, rng):
    return [tuple(v if rng.random() < 0.5 else -v for v in rng.sample(range(1, n + 1), 3)) for _ in range(m)]


def fig1(tabla):
    fig, ax = plt.subplots(figsize=(8.6, 3.7))
    cab = ["x", "y", "z", "x∨y∨z", "extensiones (a, b, c, d)", "cuántas"]
    filas, colores = [], []
    for (x, y, z), exts in tabla:
        cl = int(x or y or z)
        texto = ", ".join("".join(str(int(v)) for v in e) for e in exts) or "ninguna"
        filas.append([int(x), int(y), int(z), cl, texto, len(exts)])
        c = VERDE if exts else ROJO
        colores.append(["white"] * 3 + [VERDE if cl else ROJO, c, c])
    t = ax.table(cellText=filas, colLabels=cab, cellColours=colores, loc="center", cellLoc="center",
                 colWidths=[0.07, 0.07, 0.07, 0.12, 0.45, 0.1])
    t.scale(1, 1.3)
    ax.axis("off")
    ax.set_title("R(¬x, a, b) ∧ R(b, y, c) ∧ R(c, d, ¬z): hay extensión exactamente cuando x ∨ y ∨ z", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_ocho_casos.png"), dpi=130)
    plt.close(fig)


def fig2(datos):
    fig, ax = plt.subplots(figsize=(7.6, 3.6))
    etiquetas = list(datos)
    si = [datos[k][0] for k in etiquetas]
    no = [datos[k][1] for k in etiquetas]
    ax.bar(etiquetas, si, color=VERDE, label="satisfacibles")
    ax.bar(etiquetas, no, bottom=si, color=GRIS, label="insatisfacibles")
    for i, k in enumerate(etiquetas):
        ax.text(i, si[i] + no[i] + 3, f"{datos[k][2]} fallos", ha="center", fontsize=8)
    ax.set_ylabel("fórmulas"); ax.set_ylim(0, max(a + b for a, b in zip(si, no)) * 1.2)
    ax.set_title("3-SAT al azar contra exactamente-uno de la reducción, por fuerza bruta", fontsize=10)
    ax.legend(fontsize=8, loc="lower left", framealpha=1); ax.grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_comprobacion.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    rng = random.Random(0)
    x, y, z = 1, 2, 3
    nuevas = [4, 5, 6, 7]
    G = gadget(x, y, z, nuevas)
    tabla = []
    mal = 0
    for bits in itertools.product((False, True), repeat=3):
        asig = {1: bits[0], 2: bits[1], 3: bits[2]}
        exts = extensiones(G, asig, nuevas)
        tabla.append((bits, exts))
        mal += bool(exts) != any(bits)
        print(f"x y z = {''.join(str(int(b)) for b in bits)}: cláusula {any(bits)}; extensiones (a b c d) = "
              f"{[''.join(str(int(v)) for v in e) for e in exts]}")
    print(f"casos en que 'hay extensión' difiere de 'x ∨ y ∨ z': {mal} de 8")
    fig1(tabla)
    # con literales negados en la cláusula original: el gadget se aplica a literales
    mal = 0
    for signos in itertools.product((1, -1), repeat=3):
        Gs = gadget(signos[0] * 1, signos[1] * 2, signos[2] * 3, nuevas)
        for bits in itertools.product((False, True), repeat=3):
            asig = {1: bits[0], 2: bits[1], 3: bits[2]}
            cl = any(val(s * (i + 1), asig) for i, s in enumerate(signos))
            mal += bool(extensiones(Gs, asig, nuevas)) != cl
    print(f"con las 8 combinaciones de signos en la cláusula original: {mal} fallos en 64 casos")
    datos = {}
    for etiqueta, (n, mmin, mmax) in {"n = 3, m = 1..8": (3, 1, 8), "n = 4, m = 1..4": (4, 1, 4)}.items():
        si = no = fallos = 0
        for i in range(150):
            m = rng.randint(mmin, mmax)
            cls = al_azar(n, m, rng)
            if n == 3 and i % 5 == 0:
                cls = [(a * 1, b * 2, c * 3) for a in (1, -1) for b in (1, -1) for c in (1, -1)]
                cls = cls[: rng.choice([7, 8])]
            N, res = reduce(n, cls)
            r3 = any(all(any(val(l, dict(zip(range(1, n + 1), bits))) for l in c) for c in cls)
                     for bits in itertools.product((False, True), repeat=n))
            # exactamente-uno: las variables nuevas de cada gadget son propias, así que basta buscar
            # por cada asignación de las originales una extensión por gadget
            r1 = False
            for bits in itertools.product((False, True), repeat=n):
                asig = dict(zip(range(1, n + 1), bits))
                if all(extensiones(res[3 * j:3 * j + 3], asig, list(range(n + 1 + 4 * j, n + 5 + 4 * j)))
                       for j in range(len(cls))):
                    r1 = True
                    break
            fallos += r3 != r1
            si += r3
            no += not r3
        datos[etiqueta] = (si, no, fallos)
        print(f"{etiqueta}: 150 fórmulas ({si} satisfacibles, {no} no); respuesta distinta en {fallos}")
    # una comprobación sin separar por gadget, por fuerza bruta total, en fórmulas chicas
    fallos = total = 0
    for _ in range(60):
        cls = al_azar(3, rng.randint(1, 3), rng)
        N, res = reduce(3, cls)
        r3 = any(all(any(val(l, dict(zip((1, 2, 3), b))) for l in c) for c in cls)
                 for b in itertools.product((False, True), repeat=3))
        r1 = any(uno(res, dict(zip(range(1, N + 1), b))) for b in itertools.product((False, True), repeat=N))
        fallos += r3 != r1
        total += 1
    print(f"fuerza bruta sobre todas las variables ({total} fórmulas de hasta 3 cláusulas, hasta 15 variables): "
          f"{fallos} fallos")
    # cuántos gadgets de esta forma funcionan
    buenos = 0
    for s1, s2, s3 in itertools.product((1, -1), repeat=3):
        Gs = [(s1 * 1, 4, 5), (5, s2 * 2, 6), (6, 7, s3 * 3)]
        ok = all(bool(extensiones(Gs, {1: b[0], 2: b[1], 3: b[2]}, nuevas)) == any(b)
                 for b in itertools.product((False, True), repeat=3))
        buenos += ok
        if ok:
            print(f"    signos que funcionan: x {'¬' if s1 < 0 else ''}, y {'¬' if s2 < 0 else ''}, z {'¬' if s3 < 0 else ''}")
    print(f"de las 8 elecciones de signo para x, y, z en esta forma, funcionan {buenos}")
    fig2(datos)
    guardar_salida()
