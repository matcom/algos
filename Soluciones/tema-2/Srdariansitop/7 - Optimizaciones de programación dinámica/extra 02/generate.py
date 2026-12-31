"""Ejercicio 2 (tema 2, clase 7): el Lema 2 para la menor raíz óptima y Knuth con
criterios mezclados.

1. Comprueba la monotonía de la menor raíz óptima en instancias al azar con empates.
2. Muestra una instancia con empates donde la mayor y la menor raíz difieren, y la tabla
   que guarda un programa que mezcla criterios.
3. Recorre, para todas las instancias pequeñas, TODAS las maneras de elegir en cada celda
   una raíz óptima dentro de la franja (en particular, mezclar la mayor y la menor), y
   cuenta franjas vacías y costos equivocados.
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


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: azul = mayor raíz, naranja = menor raíz, verde = celda correcta / sin fallos,
# gris = celdas sin empate (las dos raíces coinciden).
AZUL, NARANJA, VERDE, GRIS, ROJO = "#2f6fdd", "#e08a1e", "#2e9e5b", "#eef1f4", "#d64545"


def prefijos(f):
    p = [0]
    for x in f:
        p.append(p[-1] + x)
    return p


def tablas(f):
    """c, la mayor raíz óptima Kmax y la menor Kmin, con la DP cúbica."""
    n, pre = len(f), prefijos(f)
    c = [[0] * (n + 1) for _ in range(n + 1)]
    Kmax = [[0] * (n + 1) for _ in range(n + 1)]
    Kmin = [[0] * (n + 1) for _ in range(n + 1)]
    for d in range(1, n + 1):
        for i in range(n - d + 1):
            j = i + d
            vals = [(k, c[i][k - 1] + c[k][j]) for k in range(i + 1, j + 1)]
            m = min(v for _, v in vals)
            opt = [k for k, v in vals if v == m]
            Kmin[i][j], Kmax[i][j] = opt[0], opt[-1]
            c[i][j] = m + pre[j] - pre[i]
    return c, Kmax, Kmin


def monotona(K, n):
    return all(K[i][j - 1] <= K[i][j] <= K[i + 1][j]
               for i in range(n) for j in range(i + 2, n + 1))


def knuth_regla(f, mayor):
    """Knuth con la franja; en la celda (i, j) guarda la mayor raíz de la franja si
    mayor(i, j) y la menor si no. Devuelve (c, K) o (None, celda) si la franja queda vacía."""
    n, pre = len(f), prefijos(f)
    c = [[0] * (n + 1) for _ in range(n + 1)]
    K = [[0] * (n + 1) for _ in range(n + 1)]
    for i in range(n):
        c[i][i + 1], K[i][i + 1] = f[i], i + 1
    for d in range(2, n + 1):
        for i in range(n - d + 1):
            j = i + d
            lo, hi = K[i][j - 1], K[i + 1][j]
            if lo > hi:
                return None, (i, j)
            mejor = None
            for k in range(lo, hi + 1):
                v = c[i][k - 1] + c[k][j]
                if mejor is None or (v <= mejor if mayor(i, j) else v < mejor):
                    mejor, K[i][j] = v, k
            c[i][j] = mejor + pre[j] - pre[i]
    return c, K


def todas_las_elecciones(f, solo_extremos):
    """Recorre todas las maneras de elegir, en cada celda, una raíz óptima de la franja
    (si solo_extremos, solo la mayor o la menor de la franja). Devuelve
    (número de ejecuciones, franjas vacías, celdas con costo equivocado)."""
    n, pre = len(f), prefijos(f)
    ctrue = tablas(f)[0]
    celdas = [(i, i + d) for d in range(2, n + 1) for i in range(n - d + 1)]
    cuenta = [0, 0, 0]
    c0 = {(i, i): 0 for i in range(n + 1)}
    K0 = {}
    for i in range(n):
        c0[(i, i + 1)], K0[(i, i + 1)] = f[i], i + 1

    def rec(t, c, K):
        if t == len(celdas):
            cuenta[0] += 1
            return
        i, j = celdas[t]
        lo, hi = K[(i, j - 1)], K[(i + 1, j)]
        if lo > hi:
            cuenta[1] += 1
            return
        vals = {k: c[(i, k - 1)] + c[(k, j)] for k in range(lo, hi + 1)}
        m = min(vals.values())
        if m + pre[j] - pre[i] != ctrue[i][j]:
            cuenta[2] += 1
            return
        opt = [k for k in sorted(vals) if vals[k] == m]
        for k in (sorted({opt[0], opt[-1]}) if solo_extremos else opt):
            c[(i, j)], K[(i, j)] = m + pre[j] - pre[i], k
            rec(t + 1, c, K)
        c.pop((i, j), None)
        K.pop((i, j), None)

    rec(0, dict(c0), dict(K0))
    return tuple(cuenta)


# --- figuras -------------------------------------------------------------------------
def dibujar_K(ax, K, n, titulo, resaltar=None, color=AZUL):
    ax.set_xlim(.5, n + .5)
    ax.set_ylim(n - .5, -.5)
    for i in range(n):
        for j in range(i + 1, n + 1):
            col = color if resaltar and (i, j) in resaltar else "white"
            ax.add_patch(plt.Rectangle((j - .5, i - .5), 1, 1, fc=col, ec="#555", lw=.8,
                                       alpha=.35 if col != "white" else 1))
            ax.text(j, i, str(K[i][j]), ha="center", va="center", fontsize=11)
    ax.set_xticks(range(1, n + 1))
    ax.set_xticklabels([f"j={j}" for j in range(1, n + 1)], fontsize=8)
    ax.set_yticks(range(n))
    ax.set_yticklabels([f"i={i}" for i in range(n)], fontsize=8)
    ax.xaxis.tick_top()
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_title(titulo, fontsize=9.5, pad=18)


def fig1():
    """Esquema: la misma desigualdad (*) leída en las dos direcciones."""
    fig, ax = plt.subplots(figsize=(10, 4.3))
    ax.axis("off")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.3)
    ax.text(5, 4.0, r"$(*)\quad c_{k'}(i+1,j) - c_k(i+1,j) \leq c_{k'}(i,j) - c_k(i,j)"
            r"\qquad (k < k')$", ha="center", fontsize=13)
    cajas = [
        (2.5, AZUL, "mayor raíz  K(i, j)",
         "Supón K(i,j) = k' > k = K(i+1,j).\n"
         "k' óptima en [i,j]  ⇒  lado derecho ≤ 0\n"
         "⇒  k' también óptima en [i+1, j]\n"
         "contradice que K(i+1,j) = k es la mayor.\n\n"
         "La raíz pasa de [i,j] a [i+1,j]."),
        (7.5, NARANJA, "menor raíz  k(i, j)",
         "Supón k(i,j) = k' > k = k(i+1,j).\n"
         "k óptima en [i+1,j]  ⇒  lado izquierdo ≥ 0\n"
         "⇒  k también óptima en [i, j]\n"
         "contradice que k(i,j) = k' es la menor.\n\n"
         "La raíz pasa de [i+1,j] a [i,j]."),
    ]
    for x, col, tit, txt in cajas:
        ax.add_patch(plt.Rectangle((x - 2.3, .25), 4.6, 3.1, fc=col, alpha=.12, ec=col, lw=1.5))
        ax.text(x, 3.05, tit, ha="center", fontsize=11, color=col, weight="bold")
        ax.text(x, 1.75, txt, ha="center", va="center", fontsize=9.5)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_dos_lecturas.png"), dpi=130)
    plt.close(fig)


def fig2(f, Kmax, Kmin, Kmix, regla_txt):
    n = len(f)
    distintas = {(i, j) for i in range(n) for j in range(i + 1, n + 1) if Kmax[i][j] != Kmin[i][j]}
    fig, axs = plt.subplots(1, 3, figsize=(13, 4.4))
    dibujar_K(axs[0], Kmax, n, "mayor raíz óptima Kmax", distintas, AZUL)
    dibujar_K(axs[1], Kmin, n, "menor raíz óptima Kmin", distintas, NARANJA)
    dibujar_K(axs[2], Kmix, n, f"Knuth mezclando ({regla_txt})", distintas, VERDE)
    fig.suptitle(f"f = {tuple(f)}: sombreadas las celdas con empate (Kmax ≠ Kmin)", fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_tablas_mayor_menor_mezcla.png"), dpi=130)
    plt.close(fig)


def fig3(resumen):
    etiquetas = [r[0] for r in resumen]
    ejec = [r[1] for r in resumen]
    fallos = [r[2] + r[3] for r in resumen]
    fig, ax = plt.subplots(figsize=(8, 4))
    y = range(len(etiquetas))
    ax.barh(y, ejec, color=VERDE, label="ejecuciones con el costo correcto")
    ax.barh(y, fallos, left=ejec, color=ROJO, label="franja vacía o costo equivocado")
    for yy, e, fa in zip(y, ejec, fallos):
        ax.text(e, yy, f"  {e} correctas, {fa} fallos", va="center", fontsize=9)
    ax.set_yticks(list(y))
    ax.set_yticklabels(etiquetas, fontsize=9)
    ax.set_xscale("log")
    ax.set_xlabel("ejecuciones (escala logarítmica)")
    ax.set_xlim(1, max(ejec) * 30)
    ax.legend(fontsize=8, loc="upper center", bbox_to_anchor=(.5, -.22), ncol=2, frameon=False)
    ax.set_title("Todas las elecciones de raíz en todas las instancias pequeñas", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_comprobacion_exhaustiva.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    # 1. Monotonía de la menor raíz, como el experimento de la §3 pero con Kmin.
    random.seed(3)
    casos = [[random.randint(0, 4) for _ in range(random.randint(2, 12))] for _ in range(3000)]
    viol_min = sum(not monotona(tablas(f)[2], len(f)) for f in casos)
    viol_max = sum(not monotona(tablas(f)[1], len(f)) for f in casos)
    con_empate = sum(tablas(f)[1] != tablas(f)[2] for f in casos)
    print(f"3000 instancias al azar (frecuencias 0..4): violaciones Kmax {viol_max}, "
          f"Kmin {viol_min}; instancias con Kmax != Kmin: {con_empate}")
    ok_menor = all(knuth_regla(f, lambda i, j: False)[0][0][len(f)] == tablas(f)[0][0][len(f)]
                   for f in casos)
    print("Knuth con < (guarda la menor) coincide con la DP cúbica en las 3000:", ok_menor)

    # 2. Instancia con empates y una regla que mezcla.
    f = [1, 0, 2, 0, 2, 0, 1]
    n = len(f)
    c, Kmax, Kmin = tablas(f)
    regla = lambda i, j: (i + j) % 2 == 0
    cmix, Kmix = knuth_regla(f, regla)
    print("f =", f, " costo óptimo", c[0][n], " costo con la mezcla", cmix[0][n])
    for nombre, K in (("Kmax", Kmax), ("Kmin", Kmin), ("mezcla", Kmix)):
        print(f"{nombre}:")
        for i in range(n):
            print("   ", " ".join(f"{K[i][j]:2d}" if j > i else " ." for j in range(1, n + 1)))
    distintas = [(i, j) for i in range(n) for j in range(i + 1, n + 1) if Kmax[i][j] != Kmin[i][j]]
    otra = [(i, j) for (i, j) in distintas if Kmix[i][j] not in (Kmax[i][j],)]
    print("celdas con empate:", len(distintas), " celdas donde la mezcla no guarda Kmax:", otra)
    print("la tabla mezclada es monótona:", monotona(Kmix, n))

    # 3. Exhaustivo.
    resumen = []
    for extremos, nombre in ((True, "mayor o menor"), (False, "cualquier óptima")):
        for lo, hi in ((0, 3), (1, 3)):
            tot = [0, 0, 0]
            inst = 0
            for m in range(2, 7):
                top = hi if m < 6 else min(hi, 2)
                for g in itertools.product(range(lo, top + 1), repeat=m):
                    r = todas_las_elecciones(list(g), extremos)
                    inst += 1
                    for t in range(3):
                        tot[t] += r[t]
            etiqueta = f"{nombre}, frec. {lo}..{hi}"
            print(f"{etiqueta}: {inst} instancias, {tot[0]} ejecuciones completas, "
                  f"{tot[1]} franjas vacías, {tot[2]} celdas con costo equivocado")
            resumen.append((etiqueta, tot[0], tot[1], tot[2]))

    fig1(); fig2(f, Kmax, Kmin, Kmix, "mayor si i+j par"); fig3(resumen)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
