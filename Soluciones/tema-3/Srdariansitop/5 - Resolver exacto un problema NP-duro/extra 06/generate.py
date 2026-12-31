"""Ejercicio 6 (tema 3, clase 5): suma de subconjuntos por encuentro a mitad de camino (Horowitz y Sahni).

- sumas_ordenando: todas las sumas de una mitad, ordenadas con mergesort (O(2^h h) comparaciones).
- sumas_mezclando: las mismas sumas ordenadas, mezclando S_i con S_i + x en O(|S_i|) (O(2^h) en total).
- dos_punteros: busca a + b = T con a en la lista A (de menor a mayor) y b en la lista B (de mayor a menor).
- Ejemplo de la prosa: (3, 34, 4, 12, 5, 2), T = 9, con la traza de los punteros.
- Comprobación contra la fuerza bruta (enteros con signo) y conteo de comparaciones frente a 2^(n/2) n y 2^(n/2).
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
# Paleta: azul = mitad A, naranja = mitad B, verde = par encontrado, gris = descartado, rojo = suma > T.
AZUL, NARANJA, VERDE, GRIS, ROJO = "#2f6fdd", "#e08a1e", "#2e9e5b", "#9aa5b1", "#d64545"


def todas_las_sumas(xs):
    """Sumas de todos los subconjuntos, en orden de máscara, con la máscara."""
    res = [(0, 0)]
    for i, x in enumerate(xs):
        res += [(s + x, m | 1 << i) for s, m in res]
    return res


def mergesort(L, cnt):
    if len(L) <= 1:
        return L
    a, b = mergesort(L[:len(L) // 2], cnt), mergesort(L[len(L) // 2:], cnt)
    return mezclar(a, b, cnt)


def mezclar(a, b, cnt):
    out, i, j = [], 0, 0
    while i < len(a) and j < len(b):
        cnt[0] += 1
        if a[i][0] <= b[j][0]:
            out.append(a[i]); i += 1
        else:
            out.append(b[j]); j += 1
    out += a[i:] + b[j:]
    return out


def sumas_ordenando(xs, cnt):
    return mergesort(todas_las_sumas(xs), cnt)


def sumas_mezclando(xs, cnt):
    S = [(0, 0)]
    for i, x in enumerate(xs):
        S = mezclar(S, [(s + x, m | 1 << i) for s, m in S], cnt)   # sumar x no cambia el orden
    return S


def dos_punteros(A, B, T, cnt, traza=None):
    i, j = 0, len(B) - 1
    while i < len(A) and j >= 0:
        cnt[0] += 1
        s = A[i][0] + B[j][0]
        if traza is not None:
            traza.append((i, j, s))
        if s == T:
            return A[i][1], B[j][1]
        if s < T:
            i += 1
        else:
            j -= 1
    return None


def horowitz_sahni(xs, T, mezcla=True, traza=None):
    h = len(xs) // 2
    cnt = [0]
    f = sumas_mezclando if mezcla else sumas_ordenando
    A, B = f(xs[:h], cnt), f(xs[h:], cnt)
    ordenar = cnt[0]
    r = dos_punteros(A, B, T, cnt, traza)
    sol = None
    if r is not None:
        sol = [xs[i] for i in range(h) if r[0] >> i & 1] + [xs[h + i] for i in range(len(xs) - h) if r[1] >> i & 1]
    return sol, ordenar, cnt[0] - ordenar, A, B


def bruta(xs, T):
    return any(sum(c) == T for r in range(len(xs) + 1) for c in itertools.combinations(xs, r))


EJ, TEJ = [3, 34, 4, 12, 5, 2], 9


def ejemplo():
    traza = []
    sol, _, _, A, B = horowitz_sahni(EJ, TEJ, traza=traza)
    print("Ejemplo", EJ, "T =", TEJ)
    print("  A = sumas de", EJ[:3], ":", [s for s, _ in A])
    print("  B = sumas de", EJ[3:], ":", [s for s, _ in B])
    for i, j, s in traza:
        print("  i=%d (A=%d)  j=%d (B=%d)  suma %d %s" % (i, A[i][0], j, B[j][0], s,
                                                         "= T" if s == TEJ else ("< T: i+1" if s < TEJ else "> T: j-1")))
    print("  subconjunto encontrado:", sol, "suma", sum(sol))
    return traza, A, B


def comprobar():
    rng = random.Random(0)
    malos = 0
    for _ in range(3000):
        n = rng.randint(0, 12)
        xs = [rng.randint(-20, 30) for _ in range(n)]
        T = rng.randint(-30, 60)
        for mezcla in (True, False):
            sol, *_ = horowitz_sahni(xs, T, mezcla)
            ok = (sol is not None) == bruta(xs, T)
            if sol is not None:
                c = list(xs)
                for y in sol:
                    c.remove(y)                          # sol es un submulticonjunto de xs
                ok = ok and sum(sol) == T
            malos += not ok
    print("3000 instancias con n <= 12 y enteros entre -20 y 30, las dos variantes contra la fuerza bruta: fallos =", malos)


def medir():
    rng = random.Random(1)
    filas = []
    print("n | comparaciones ordenando | / (2^(n/2) n) | comparaciones mezclando | / 2^(n/2) | pasos de los punteros")
    for n in range(4, 33, 4):
        xs = [rng.randint(1, 10 ** 9) for _ in range(n)]
        T = sum(xs) + 1                                  # respuesta no: los punteros recorren todo
        _, c_ord, p1, _, _ = horowitz_sahni(xs, T, mezcla=False)
        _, c_mez, p2, _, _ = horowitz_sahni(xs, T, mezcla=True)
        base = 2 ** (n / 2)
        filas.append((n, c_ord, c_mez, p2))
        print("%2d | %d | %.3f | %d | %.3f | %d" % (n, c_ord, c_ord / (base * n), c_mez, c_mez / base, p2))
    return filas


def fig1(traza, A, B):
    """La matriz A[i] + B[j]: filas crecientes hacia abajo, columnas crecientes a la derecha; los punteros
    parten de la esquina (i = 0, j = último) y bajan o van a la izquierda."""
    nA, nB = len(A), len(B)
    fig, ax = plt.subplots(figsize=(8.5, 6.2))
    visit = {(i, j): s for i, j, s in traza}
    for i in range(nA):
        for j in range(nB):
            s = A[i][0] + B[j][0]
            if (i, j) in visit:
                fc = "#d7f0df" if s == TEJ else ("#eef0f3" if s < TEJ else "#fbdcdc")
                ec = VERDE if s == TEJ else (GRIS if s < TEJ else ROJO)
                lw = 2.2
            else:
                fc, ec, lw = "white", "#dddddd", 0.8
            ax.add_patch(plt.Rectangle((j, -i), 1, 1, fc=fc, ec=ec, lw=lw))
            ax.text(j + 0.5, -i + 0.5, str(s), ha="center", va="center", fontsize=10,
                    color="black" if (i, j) in visit else "#aaaaaa")
    xs = [j + 0.5 for _, j, _ in traza]
    ys = [-i + 0.5 for i, _, _ in traza]
    ax.plot(xs, ys, color="black", lw=1.2, ls="--", zorder=3)
    for k, (x, y) in enumerate(zip(xs, ys), 1):
        ax.text(x + 0.33, y + 0.3, str(k), fontsize=7.5, color="#333", zorder=4)
    for i in range(nA):
        ax.text(-0.15, -i + 0.5, str(A[i][0]), ha="right", va="center", fontsize=10, color=AZUL, weight="bold")
    for j in range(nB):
        ax.text(j + 0.5, 1.15, str(B[j][0]), ha="center", va="bottom", fontsize=10, color=NARANJA, weight="bold")
    ax.text(-1.0, -nA / 2 + 1, "A: sumas de 3, 34, 4", rotation=90, ha="center", va="center", color=AZUL)
    ax.text(nB / 2, 1.75, "B: sumas de 12, 5, 2", ha="center", color=NARANJA)
    ax.set_xlim(-1.4, nB + 0.2)
    ax.set_ylim(-nA + 0.8, 2.2)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Dos punteros para T = 9 sobre la matriz A[i] + B[j] (solo se calculan las casillas marcadas)\n"
                 "rojo: suma > T, j baja   gris: suma < T, i sube   verde: 4 + 5 = 9", fontsize=9.5)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_dos_punteros.png"), dpi=130)
    plt.close(fig)


def fig2(filas):
    fig, ax = plt.subplots(figsize=(7.5, 4.4))
    ns = [f[0] for f in filas]
    ax.plot(ns, [f[1] / 2 ** (n / 2) for n, f in zip(ns, filas)], "o-", color=ROJO,
            label="ordenando con mergesort")
    ax.plot(ns, [f[2] / 2 ** (n / 2) for n, f in zip(ns, filas)], "s-", color=VERDE,
            label="mezclando S y S + x")
    ax.plot(ns, [f[3] / 2 ** (n / 2) for n, f in zip(ns, filas)], "^-", color=AZUL, label="dos punteros")
    ax.set_xlabel("n")
    ax.set_ylabel("comparaciones / 2^(n/2)")
    ax.set_title("Ordenar cuesta un factor n más; mezclar, una constante", fontsize=10)
    ax.legend(fontsize=9)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_comparaciones.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    tr, A, B = ejemplo()
    comprobar()
    filas = medir()
    fig1(tr, A, B)
    fig2(filas)
    guardar_salida()
