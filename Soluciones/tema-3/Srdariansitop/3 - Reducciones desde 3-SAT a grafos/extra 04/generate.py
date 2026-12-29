"""Ejercicio 4 (tema 3, clase 3): SET-COVER y HITTING-SET, y VERTEX-COVER como hitting set.

- SET-COVER -> HITTING-SET: los conjuntos pasan a ser elementos; cada elemento e da el conjunto {i : e ∈ S_i}.
- HITTING-SET -> SET-COVER: los índices de los A_i pasan a ser el universo; cada u da el conjunto {i : u ∈ A_i}.
- Las dos son la transpuesta de la matriz de incidencia elemento/conjunto.
- VERTEX-COVER: universo V, un conjunto {u, v} por arista, mismo k.
- Comprobación por fuerza bruta en instancias al azar (con conjuntos vacíos y elementos sin conjunto).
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
# Paleta: azul = pertenece, verde = elegido, naranja = cubierto/cortado, gris = referencias.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"


def sc_a_hs(U, fam, k):
    """U: lista de elementos; fam: lista de conjuntos. Devuelve (U', A, k)."""
    return list(range(len(fam))), [{i for i, S in enumerate(fam) if e in S} for e in U], k


def hs_a_sc(U, A, k):
    return list(range(len(A))), [{i for i, Ai in enumerate(A) if u in Ai} for u in U], k


def min_sc(U, fam):
    for k in range(len(fam) + 1):
        for sel in itertools.combinations(range(len(fam)), k):
            if set(U) <= set().union(*(fam[i] for i in sel)):
                return k
    return None                                       # no hay cubrimiento


def min_hs(U, A):
    for k in range(len(U) + 1):
        for H in itertools.combinations(U, k):
            if all(set(H) & Ai for Ai in A):
                return k
    return None


def hay(minimo, k):
    return minimo is not None and minimo <= k


def min_vc(n, E):
    for k in range(n + 1):
        for C in itertools.combinations(range(n), k):
            if all(u in C or v in C for u, v in E):
                return k


def al_azar(rng):
    nu = rng.randint(1, 7)
    nf = rng.randint(1, 7)
    U = list(range(nu))
    fam = [{e for e in U if rng.random() < rng.choice([0.2, 0.4, 0.6])} for _ in range(nf)]
    return U, fam


def fig1(U, fam, sel):
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.8))
    nu, nf = len(U), len(fam)
    cub = set().union(*(fam[i] for i in sel))
    ax = axs[0]
    for e in range(nu):
        for i in range(nf):
            col = (VERDE if i in sel else AZUL) if e in fam[i] else "white"
            ax.add_patch(plt.Rectangle((i, -e), 1, 1, facecolor=col, edgecolor=GRIS))
    for i in range(nf):
        ax.text(i + .5, 1.25, f"S{i + 1}", ha="center", fontsize=9, color=VERDE if i in sel else "black")
    for e in range(nu):
        ax.text(-.2, -e + .5, f"e{e + 1}", ha="right", va="center", fontsize=9, color=NARANJA if e in cub else "black")
    ax.set_xlim(-1, nf + .2); ax.set_ylim(-nu + .8, 1.8); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("SET-COVER: filas = elementos, columnas = conjuntos.\nColumnas verdes cubren todas las filas",
                 fontsize=9)
    ax = axs[1]
    A = [{i for i in range(nf) if e in fam[i]} for e in U]
    for i in range(nf):
        for e in range(nu):
            col = (VERDE if i in sel else AZUL) if i in A[e] else "white"
            ax.add_patch(plt.Rectangle((e, -i), 1, 1, facecolor=col, edgecolor=GRIS))
    for e in range(nu):
        ax.text(e + .5, 1.25, f"A_e{e + 1}", ha="center", fontsize=9)
    for i in range(nf):
        ax.text(-.2, -i + .5, f"{i + 1}", ha="right", va="center", fontsize=9, color=VERDE if i in sel else "black")
    ax.set_xlim(-1, nu + .2); ax.set_ylim(-nf + .8, 1.8); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title("HITTING-SET: la transpuesta. Filas = elementos 1..r,\ncolumnas = A_e. Las filas verdes cortan todas",
                 fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_transpuesta.png"), dpi=130)
    plt.close(fig)


def fig2(datos):
    fig, ax = plt.subplots(figsize=(7.6, 3.6))
    et = list(datos)
    si = [datos[k][0] for k in et]
    no = [datos[k][1] for k in et]
    ax.bar(et, si, color=VERDE, label="sí")
    ax.bar(et, no, bottom=si, color=GRIS, label="no")
    for i, k in enumerate(et):
        ax.text(i, si[i] + no[i] + 40, f"{datos[k][2]} fallos", ha="center", fontsize=8)
    ax.set_ylabel("instancias (con cada k)"); ax.set_ylim(0, max(a + b for a, b in zip(si, no)) * 1.2)
    ax.set_title("Las tres reducciones contra fuerza bruta", fontsize=10)
    ax.legend(fontsize=8, loc="lower left", framealpha=1); ax.grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_comprobacion.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    rng = random.Random(4)
    datos = {}
    # SC -> HS
    si = no = fallos = minimos_distintos = 0
    sin_cubrir = 0
    for _ in range(300):
        U, fam = al_azar(rng)
        U2, A, _ = sc_a_hs(U, fam, 0)
        m1, m2 = min_sc(U, fam), min_hs(U2, A)
        minimos_distintos += m1 != m2
        sin_cubrir += m1 is None
        for k in range(len(fam) + 1):
            a, b = hay(m1, k), hay(m2, k)
            fallos += a != b; si += a; no += not a
    datos["SC → HS"] = (si, no, fallos)
    print(f"SC -> HS: 300 instancias ({sin_cubrir} con algún elemento en ningún conjunto), {si + no} pares (instancia, k): "
          f"{si} sí, {no} no; respuesta distinta en {fallos}; mínimos distintos en {minimos_distintos}")
    # HS -> SC
    si = no = fallos = minimos_distintos = vacios = 0
    for _ in range(300):
        U, A = al_azar(rng)
        U2, fam, _ = hs_a_sc(U, A, 0)
        m1, m2 = min_hs(U, A), min_sc(U2, fam)
        minimos_distintos += m1 != m2
        vacios += any(not Ai for Ai in A)
        for k in range(len(U) + 1):
            a, b = hay(m1, k), hay(m2, k)
            fallos += a != b; si += a; no += not a
    datos["HS → SC"] = (si, no, fallos)
    print(f"HS -> SC: 300 instancias ({vacios} con algún A_i vacío), {si + no} pares (instancia, k): {si} sí, {no} no; "
          f"respuesta distinta en {fallos}; mínimos distintos en {minimos_distintos}")
    # ida y vuelta: la transpuesta de la transpuesta
    vuelta = 0
    for _ in range(200):
        U, fam = al_azar(rng)
        U2, A, _ = sc_a_hs(U, fam, 0)
        U3, fam3, _ = hs_a_sc(U2, A, 0)
        vuelta += fam3 == fam and U3 == U
    print(f"SC -> HS -> SC devuelve la misma instancia en {vuelta} de 200")
    # VC como HS
    si = no = fallos = 0
    for _ in range(200):
        n = rng.randint(1, 7)
        E = [(u, v) for u, v in itertools.combinations(range(n), 2) if rng.random() < 0.45]
        A = [{u, v} for u, v in E]
        m1, m2 = min_vc(n, E), min_hs(list(range(n)), A)
        for k in range(n + 1):
            a, b = m1 <= k, hay(m2, k)
            fallos += a != b; si += a; no += not a
    datos["VC como HS"] = (si, no, fallos)
    print(f"VC como HS (conjuntos de tamaño 2): 200 grafos, {si + no} pares (G, k): {si} sí, {no} no; "
          f"respuesta distinta en {fallos}")
    # ejemplo
    U = list(range(5))
    fam = [{0, 1, 2}, {1, 3}, {2, 3, 4}, {0, 4}]
    U2, A, _ = sc_a_hs(U, fam, 2)
    print(f"ejemplo: U = e1..e5, S1 = {{e1,e2,e3}}, S2 = {{e2,e4}}, S3 = {{e3,e4,e5}}, S4 = {{e1,e5}}; "
          f"mínimo set cover: {min_sc(U, fam)} (S1, S3)")
    print("    hitting set: " + ", ".join(f"A_e{e + 1} = {sorted(i + 1 for i in Ae)}" for e, Ae in enumerate(A))
          + f"; mínimo: {min_hs(U2, A)}")
    fig1(U, fam, {0, 2})
    fig2(datos)
    guardar_salida()
