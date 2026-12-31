"""Ejercicio 6 (tema 3, clase 4): PARTICIÓN y EMPAQUETAMIENTO son NP-completos.

- SUMA -> PARTICIÓN: con S = suma de los números, se agrega x = |S - 2T| (si T > S, una instancia "no" fija;
  si S = 2T, no hace falta agregar nada).
- PARTICIÓN -> EMPAQUETAMIENTO: los mismos tamaños, q = 2 cajas de capacidad S/2 (si S es impar, una instancia "no").
- Comprobación por fuerza bruta en instancias al azar, con respuestas sí y no.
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
# Paleta: azul = subconjunto A, naranja = número agregado x, gris = el resto, verde/rojo = sí/no.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"

NO_PARTICION = [1, 2]


def suma_subconj(a, T):
    for r in range(len(a) + 1):
        for S in itertools.combinations(range(len(a)), r):
            if sum(a[i] for i in S) == T:
                return S
    return None


def particion(a):
    s = sum(a)
    return s % 2 == 0 and suma_subconj(a, s // 2) is not None


def a_particion(a, T):
    S = sum(a)
    if T > S:
        return list(NO_PARTICION), "T > S"
    if S == 2 * T:
        return list(a), "S = 2T"
    return list(a) + [abs(S - 2 * T)], ("x = S − 2T" if S > 2 * T else "x = 2T − S")


def a_empaquetamiento(a):
    S = sum(a)
    if S % 2:
        return [2], 1, 1
    return list(a), 2, S // 2


def empaqueta(s, q, C):
    """¿Caben los objetos s en q cajas de capacidad C? Fuerza bruta sobre la caja de cada objeto."""
    if any(x > C for x in s):
        return False
    for asig in itertools.product(range(q), repeat=len(s)):
        cargas = [0] * q
        for x, c in zip(s, asig):
            cargas[c] += x
        if max(cargas) <= C:
            return True
    return False


def fig1(a, T, A):
    S = sum(a)
    x = abs(S - 2 * T)
    fig, ax = plt.subplots(figsize=(8.4, 3.0))
    izq = [a[i] for i in A] + [x]
    der = [a[i] for i in range(len(a)) if i not in A]
    for fila, nums, nombre in ((1, izq, "grupo 1"), (0, der, "grupo 2")):
        pos = 0
        for j, v in enumerate(nums):
            es_x = fila == 1 and j == len(nums) - 1
            ax.add_patch(plt.Rectangle((pos, fila), v, .7, facecolor=NARANJA if es_x else (AZUL if fila else GRIS),
                                       edgecolor="white"))
            ax.text(pos + v / 2, fila + .35, f"x={v}" if es_x else str(v), ha="center", va="center", color="white",
                    fontsize=9)
            pos += v
        ax.text(pos + .3, fila + .35, f"= {sum(nums)}", va="center", fontsize=10)
        ax.text(-.4, fila + .35, nombre, ha="right", va="center", fontsize=9)
    ax.set_xlim(-3, S - T + 4); ax.set_ylim(-.3, 2); ax.axis("off")
    ax.set_title(f"Números {a}, T = {T}, S = {S}: se agrega x = S − 2T = {x}. "
                 f"A (azul) suma T, y con x llega a S − T", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_particion.png"), dpi=130)
    plt.close(fig)


def fig2(datos):
    fig, ax = plt.subplots(figsize=(7.6, 3.6))
    et = list(datos)
    si = [datos[k][0] for k in et]
    no = [datos[k][1] for k in et]
    ax.bar(et, si, color=VERDE, label="sí")
    ax.bar(et, no, bottom=si, color=GRIS, label="no")
    for i, k in enumerate(et):
        ax.text(i, si[i] + no[i] + 6, f"{datos[k][2]} fallos", ha="center", fontsize=8)
    ax.set_ylabel("instancias"); ax.set_ylim(0, max(a + b for a, b in zip(si, no)) * 1.2)
    ax.set_title("Las dos reducciones contra fuerza bruta", fontsize=10)
    ax.legend(fontsize=8, loc="lower left", framealpha=1); ax.grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_comprobacion.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    rng = random.Random(6)
    datos = {}
    si = no = fallos = 0
    casos = {"T > S": 0, "S = 2T": 0, "x = S − 2T": 0, "x = 2T − S": 0}
    for _ in range(400):
        r = rng.randint(1, 8)
        a = [rng.randint(1, 12) for _ in range(r)]
        T = rng.randint(0, sum(a) + 3)
        p, caso = a_particion(a, T)
        casos[caso] += 1
        r1 = suma_subconj(a, T) is not None
        r2 = particion(p)
        fallos += r1 != r2; si += r1; no += not r1
    datos["SUMA → PARTICIÓN"] = (si, no, fallos)
    print(f"SUMA -> PARTICIÓN: 400 instancias ({si} sí, {no} no); respuesta distinta en {fallos}; casos {casos}")
    si = no = fallos = 0
    for _ in range(300):
        r = rng.randint(1, 8)
        a = [rng.randint(1, 10) for _ in range(r)]
        s, q, C = a_empaquetamiento(a)
        r1 = particion(a)
        r2 = empaqueta(s, q, C)
        fallos += r1 != r2; si += r1; no += not r1
    datos["PARTICIÓN → EMPAQUETAMIENTO"] = (si, no, fallos)
    print(f"PARTICIÓN -> EMPAQUETAMIENTO: 300 instancias ({si} sí, {no} no); respuesta distinta en {fallos}")
    # ejemplo
    a, T = [3, 5, 7, 8, 9], 12
    p, caso = a_particion(a, T)
    A = suma_subconj(a, T)
    print(f"ejemplo: números {a}, T = {T}, S = {sum(a)}; {caso}: instancia de partición {p} (suma {sum(p)}); "
          f"A = {[a[i] for i in A]}; grupos {sorted([a[i] for i in A] + [p[-1]])} y "
          f"{[a[i] for i in range(len(a)) if i not in A]}, de suma {sum(a[i] for i in A) + p[-1]} cada uno")
    a2, T2 = [3, 5, 7, 8, 9], 26
    p2, caso2 = a_particion(a2, T2)
    print(f"ejemplo con T > S/2: T = {T2}; {caso2}: se agrega {p2[-1]}; suma {sum(p2)}; "
          f"partición: {particion(p2)}")
    fig1(a, T, A)
    fig2(datos)
    guardar_salida()
