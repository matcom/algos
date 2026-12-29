"""Ejercicio 8 (tema 3, clase 1): TAUTOLOGÍA está en co-NP.

- Fórmulas al azar como árboles con y, o, no y variables; se evalúan en tiempo lineal en su tamaño.
- El certificado de que phi NO es tautología es una asignación que la hace falsa. El verificador la evalúa.
- Comprobación contra la fuerza bruta: phi no es tautología si y solo si algún certificado es aceptado.
- La reducción entre los complementos: phi es insatisfacible si y solo si no phi es tautología (la usa la
  figura 2 para comparar las fracciones).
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
# Paleta: verde = verdadero, rojo = falso (el certificado), azul = tautologías, gris = referencias.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"


def al_azar(n, nodos, rng):
    """Una fórmula: ('v', i) | ('no', f) | ('y', f, g) | ('o', f, g), con alrededor de `nodos` conectivos."""
    if nodos <= 0:
        return ("v", rng.randrange(n))
    op = rng.choice(["no", "y", "o", "o"])
    if op == "no":
        return ("no", al_azar(n, nodos - 1, rng))
    izq = rng.randint(0, nodos - 1)
    return (op, al_azar(n, izq, rng), al_azar(n, nodos - 1 - izq, rng))


def evalua(f, a, pasos=None):
    if pasos is not None:
        pasos[0] += 1
    t = f[0]
    if t == "v":
        return a[f[1]]
    if t == "no":
        return not evalua(f[1], a, pasos)
    x, y = evalua(f[1], a, pasos), evalua(f[2], a, pasos)
    return (x and y) if t == "y" else (x or y)


def tam(f):
    return 1 if f[0] == "v" else 1 + sum(tam(g) for g in f[1:])


def verifica_no_tautologia(f, n, cert, pasos):
    """Acepta si cert es una asignación de n bits que hace falsa a f."""
    if len(cert) != n or any(b not in (0, 1) for b in cert):
        return False
    return not evalua(f, [bool(b) for b in cert], pasos)


def es_tautologia(f, n):
    return all(evalua(f, a) for a in itertools.product((False, True), repeat=n))


def texto(f):
    t = f[0]
    if t == "v":
        return f"x{f[1] + 1}"
    if t == "no":
        return "¬" + texto(f[1])
    return "(" + texto(f[1]) + (" ∧ " if t == "y" else " ∨ ") + texto(f[2]) + ")"


def fig1(f, n):
    filas = list(itertools.product((0, 1), repeat=n))
    vals = [evalua(f, [bool(b) for b in r]) for r in filas]
    fig, ax = plt.subplots(figsize=(6.6, 3.6))
    ax.axis("off")
    cab = [f"x{i + 1}" for i in range(n)] + ["φ"]
    tabla = ax.table(cellText=[[str(b) for b in r] + ["V" if v else "F"] for r, v in zip(filas, vals)],
                     colLabels=cab, loc="center", cellLoc="center")
    tabla.scale(1, 1.25)
    for i, v in enumerate(vals):
        color = "#f6d5d5" if not v else "#d9efe1"
        for j in range(n + 1):
            tabla[i + 1, j].set_facecolor(color)
    ax.set_title(f"φ = {texto(f)}\ncada fila roja es un certificado de que φ no es tautología", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_certificado.png"), dpi=130)
    plt.close(fig)


def fig2(datos):
    ns = sorted(datos)
    fig, ax = plt.subplots(figsize=(7.6, 3.8))
    ax.plot(ns, [datos[n][0] for n in ns], "o-", color=AZUL, label="fracción de tautologías (φ)")
    ax.plot(ns, [datos[n][1] for n in ns], "s--", color=NARANJA, label="fracción de ¬φ insatisfacibles")
    ax.plot(ns, [datos[n][2] for n in ns], "^-", color=ROJO, label="fracción de certificados (filas falsas), media")
    ax.set_xlabel("n (variables)"); ax.set_ylabel("fracción")
    ax.set_title("φ es tautología ⇔ ¬φ es insatisfacible; las curvas azul y naranja coinciden", fontsize=9)
    ax.legend(fontsize=8); ax.grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_complementos.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    rng = random.Random(0)
    ej = ("o", ("y", ("v", 0), ("v", 1)), ("o", ("no", ("v", 0)), ("no", ("v", 2))))
    print(f"ejemplo: φ = {texto(ej)}; tautología: {es_tautologia(ej, 3)}; "
          f"certificados: {[r for r in itertools.product((0, 1), repeat=3) if not evalua(ej, list(map(bool, r)))]}")
    fig1(ej, 3)
    total = dif = mal = 0
    datos = {}
    peor = 0
    for n in range(1, 9):
        taut = insat = 0
        fr = 0.0
        K = 300
        for _ in range(K):
            f = al_azar(n, rng.randint(1, 3 * n), rng)
            t = es_tautologia(f, n)
            alguno = any(verifica_no_tautologia(f, n, c, [0]) for c in itertools.product((0, 1), repeat=n))
            dif += alguno == t
            mal += verifica_no_tautologia(f, n, [2] * n, [0]) or verifica_no_tautologia(f, n, [0] * (n + 1), [0])
            neg = ("no", f)
            insat_neg = not any(evalua(neg, a) for a in itertools.product((False, True), repeat=n))
            dif += insat_neg != t
            taut += t
            insat += insat_neg
            fr += sum(not evalua(f, a) for a in itertools.product((False, True), repeat=n)) / 2 ** n
            p = [0]
            evalua(f, [False] * n, p)
            peor = max(peor, p[0] / tam(f))
            total += 1
        datos[n] = (taut / K, insat / K, fr / K)
    print(f"{total} fórmulas al azar con n de 1 a 8: diferencias entre 'algún certificado aceptado' y "
          f"'no es tautología', o entre 'φ tautología' y '¬φ insatisfacible': {dif}; certificados mal formados "
          f"aceptados: {mal}; pasos del verificador / tamaño de la fórmula: máximo {peor:.3f}")
    print("fracción de tautologías: " + ", ".join(f"n = {n}: {datos[n][0]:.3f}" for n in (1, 2, 4, 8)))
    fig2(datos)
    guardar_salida()
