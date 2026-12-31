"""Ejercicio 10 (tema 2, clase 7): Hirschberg para la distancia de edición con costos
arbitrarios, y por qué falla si un hueco de largo l cuesta l^2.

Una alineación es un camino de (0, 0) a (n, m) con pasos
  abajo     (borrar x_i,          cuesta delta(x_i)),
  derecha   (insertar y_j,        cuesta iota(y_j)),
  diagonal  (sustituir x_i por y_j, cuesta sigma(x_i, y_j)).
E(X, Y) = costo mínimo de una alineación.

1. Costos aditivos: DP completa, filas hacia adelante y hacia atrás, Lema 3' (E = min_k F_k + B_k)
   y Hirschberg que devuelve la alineación; pruebas con costos al azar, también negativos.
2. Huecos con costo l^2: DP exacta, fuerza bruta sobre caminos, y búsqueda de entradas con
   min_k (F_k + B_k) < E.
"""
import builtins
import functools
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

# Paleta: azul = camino / mitad de arriba, naranja = mitad de abajo, verde = corte y
# resultados correctos, rojo = hueco partido / fallos, gris = rejilla.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#c8ced6"
INF = float("inf")


# ===================== 1. costos aditivos ===============================================
class Costos:
    def __init__(self, delta, iota, sigma):
        self.d, self.i, self.s = delta, iota, sigma


def tabla_edicion(X, Y, C):
    n, m = len(X), len(Y)
    E = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        E[i][0] = E[i - 1][0] + C.d(X[i - 1])
    for j in range(1, m + 1):
        E[0][j] = E[0][j - 1] + C.i(Y[j - 1])
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            E[i][j] = min(E[i - 1][j] + C.d(X[i - 1]), E[i][j - 1] + C.i(Y[j - 1]),
                          E[i - 1][j - 1] + C.s(X[i - 1], Y[j - 1]))
    return E


def fila_adelante(X, Y, i0, i1, j0, j1, C):
    """F[t] = E(X[i0:i1], Y[j0:j0+t]), con una sola fila."""
    prev = [0] * (j1 - j0 + 1)
    for t in range(1, j1 - j0 + 1):
        prev[t] = prev[t - 1] + C.i(Y[j0 + t - 1])
    for i in range(i0, i1):
        cur = [prev[0] + C.d(X[i])]
        for j in range(j0, j1):
            t = j - j0
            cur.append(min(prev[t + 1] + C.d(X[i]), cur[t] + C.i(Y[j]), prev[t] + C.s(X[i], Y[j])))
        prev = cur
    return prev


def fila_atras(X, Y, i0, i1, j0, j1, C):
    """B[t] = E(X[i0:i1], Y[j0+t:j1]), la misma DP de derecha a izquierda."""
    L = j1 - j0
    prev = [0] * (L + 1)
    for t in range(L - 1, -1, -1):
        prev[t] = prev[t + 1] + C.i(Y[j0 + t])
    for i in range(i1 - 1, i0 - 1, -1):
        cur = [0] * (L + 1)
        cur[L] = prev[L] + C.d(X[i])
        for t in range(L - 1, -1, -1):
            j = j0 + t
            cur[t] = min(prev[t] + C.d(X[i]), cur[t + 1] + C.i(Y[j]), prev[t + 1] + C.s(X[i], Y[j]))
        prev = cur
    return prev


def hirschberg_edicion(X, Y, C, i0=0, i1=None, j0=0, j1=None, salida=None):
    """Devuelve la lista de operaciones ('B', x) borrar, ('I', y) insertar, ('S', x, y) sustituir."""
    if i1 is None:
        i1, j1, salida = len(X), len(Y), []
    if i0 == i1:
        salida.extend(("I", Y[j]) for j in range(j0, j1))
    elif j0 == j1:
        salida.extend(("B", X[i]) for i in range(i0, i1))
    elif i1 - i0 == 1:
        x = X[i0]
        mejor = (C.d(x) + sum(C.i(Y[j]) for j in range(j0, j1)), None)    # borrar x
        for j in range(j0, j1):                                            # x con y_j
            v = C.s(x, Y[j]) + sum(C.i(Y[l]) for l in range(j0, j1) if l != j)
            if v < mejor[0]:
                mejor = (v, j)
        if mejor[1] is None:
            salida.append(("B", x))
            salida.extend(("I", Y[j]) for j in range(j0, j1))
        else:
            jj = mejor[1]
            salida.extend(("I", Y[j]) for j in range(j0, jj))
            salida.append(("S", x, Y[jj]))
            salida.extend(("I", Y[j]) for j in range(jj + 1, j1))
    else:
        h = (i0 + i1) // 2
        F = fila_adelante(X, Y, i0, h, j0, j1, C)
        B = fila_atras(X, Y, h, i1, j0, j1, C)
        t = min(range(j1 - j0 + 1), key=lambda t: F[t] + B[t])
        hirschberg_edicion(X, Y, C, i0, h, j0, j0 + t, salida)
        hirschberg_edicion(X, Y, C, h, i1, j0 + t, j1, salida)
    return salida


def costo_operaciones(ops, C):
    return sum(C.d(o[1]) if o[0] == "B" else C.i(o[1]) if o[0] == "I" else C.s(o[1], o[2]) for o in ops)


def es_alineacion(ops, X, Y):
    xs = "".join(o[1] for o in ops if o[0] in ("B", "S"))
    ys = "".join(o[1] if o[0] == "I" else o[2] for o in ops if o[0] in ("I", "S"))
    return xs == X and ys == Y


def costos_al_azar(rng, alfabeto, lo=-3, hi=6):
    d = {x: rng.randint(lo, hi) for x in alfabeto}
    i = {x: rng.randint(lo, hi) for x in alfabeto}
    s = {(x, y): rng.randint(lo, hi) for x in alfabeto for y in alfabeto}
    return Costos(d.get, i.get, lambda x, y: s[(x, y)])


# ===================== 2. huecos con costo l^2 ==========================================
def sigma_cuad(x, y):
    return 0 if x == y else 3


def g(l):
    return l * l


def costo_camino(pasos, X, Y):
    """pasos: cadena de 'D' (diagonal), 'B' (abajo), 'I' (derecha). Los huecos son las
    corridas maximales de B o de I; cada una cuesta g(largo)."""
    i = j = 0
    total = 0
    for clave, grupo in itertools.groupby(pasos):
        l = len(list(grupo))
        if clave == "D":
            for _ in range(l):
                total += sigma_cuad(X[i], Y[j]); i += 1; j += 1
        elif clave == "B":
            total += g(l); i += l
        else:
            total += g(l); j += l
    return total


def caminos(n, m):
    @functools.lru_cache(None)
    def rec(i, j):
        if i == n and j == m:
            return [""]
        res = []
        if i < n and j < m:
            res += ["D" + r for r in rec(i + 1, j + 1)]
        if i < n:
            res += ["B" + r for r in rec(i + 1, j)]
        if j < m:
            res += ["I" + r for r in rec(i, j + 1)]
        return res
    return rec(0, 0)


def E_cuad_bruta(X, Y):
    return min((costo_camino(p, X, Y), p) for p in caminos(len(X), len(Y)))


def E_cuad_dp(X, Y):
    """DP exacta con huecos l^2: M = termina en diagonal (o vacío), Bo = termina borrando,
    In = termina insertando. Un hueco se cierra entero: Bo(i,j) = min_l (no-Bo(i-l, j) + l^2)."""
    n, m = len(X), len(Y)
    M = [[INF] * (m + 1) for _ in range(n + 1)]
    Bo = [[INF] * (m + 1) for _ in range(n + 1)]
    In = [[INF] * (m + 1) for _ in range(n + 1)]
    M[0][0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            if i and j:
                M[i][j] = min(M[i - 1][j - 1], Bo[i - 1][j - 1], In[i - 1][j - 1]) + sigma_cuad(X[i - 1], Y[j - 1])
            if i:
                Bo[i][j] = min(min(M[i - l][j], In[i - l][j]) + g(l) for l in range(1, i + 1))
            if j:
                In[i][j] = min(min(M[i][j - l], Bo[i][j - l]) + g(l) for l in range(1, j + 1))
    return min(M[n][m], Bo[n][m], In[n][m])


def split_cuad(X, Y):
    h = len(X) // 2
    F = [E_cuad_dp(X[:h], Y[:k]) for k in range(len(Y) + 1)]
    B = [E_cuad_dp(X[h:], Y[k:]) for k in range(len(Y) + 1)]
    return h, F, B


def hirschberg_cuad(X, Y):
    """Hirschberg aplicado tal cual: corta donde F + B es mínimo y pega los pedazos."""
    if len(X) <= 1 or len(Y) == 0:
        return E_cuad_bruta(X, Y)[1]
    h, F, B = split_cuad(X, Y)
    k = min(range(len(Y) + 1), key=lambda t: F[t] + B[t])
    return hirschberg_cuad(X[:h], Y[:k]) + hirschberg_cuad(X[h:], Y[k:])


# ===================== figuras ===========================================================
def dibujar_camino(ax, X, Y, pasos, h, k, titulo, rojos=()):
    n, m = len(X), len(Y)
    for i in range(n + 1):
        ax.plot([0, m], [i, i], color=GRIS, lw=.7)
    for j in range(m + 1):
        ax.plot([j, j], [0, n], color=GRIS, lw=.7)
    ax.plot([0, m], [h, h], color="#333", lw=2)
    ax.add_patch(plt.Rectangle((0, 0), k, h, fc=AZUL, alpha=.08))
    ax.add_patch(plt.Rectangle((k, h), m - k, n - h, fc=NARANJA, alpha=.1))
    i = j = 0
    for idx, p in enumerate(pasos):
        i2, j2 = (i + 1, j + 1) if p == "D" else (i + 1, j) if p == "B" else (i, j + 1)
        col = AZUL if i2 <= h else NARANJA
        if idx in rojos:
            col = ROJO
        ax.plot([j, j2], [i, i2], color=col, lw=3, solid_capstyle="round")
        i, j = i2, j2
    ax.plot(k, h, "o", color=VERDE, ms=10, zorder=5)
    for t, ch in enumerate(Y):
        ax.text(t + .5, -.3, ch, ha="center", fontsize=11, weight="bold")
    for t, ch in enumerate(X):
        ax.text(-.3, t + .55, ch, ha="center", va="center", fontsize=11, weight="bold")
    ax.set_xlim(-.7, m + .3); ax.set_ylim(n + .3, -.7); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(titulo, fontsize=9)


def camino_de_ops(ops):
    return "".join("D" if o[0] == "S" else o[0] for o in ops)


def fig1(X, Y, C, F, B, k, ops):
    fig, (ax, axt) = plt.subplots(1, 2, figsize=(11, 4.6), gridspec_kw=dict(width_ratios=[1, 1.15]))
    pasos = camino_de_ops(ops)
    dibujar_camino(ax, X, Y, pasos, len(X) // 2, k,
                   f"Una alineación óptima de {X} y {Y} cruza la fila h = {len(X) // 2} en (h, k = {k})")
    axt.axis("off")
    lineas = ["F_t = E(X<h, Y<t)   : " + " ".join(f"{v:3d}" for v in F),
              "B_t = E(X≥h, Y≥t)   : " + " ".join(f"{v:3d}" for v in B),
              "F_t + B_t           : " + " ".join(f"{a + b:3d}" for a, b in zip(F, B)),
              "", f"mínimo {F[k] + B[k]} en k = {k}  =  E(X, Y) = {tabla_edicion(X, Y, C)[len(X)][len(Y)]}",
              "", "El tramo azul es una alineación de las mitades de arriba,",
              "el naranja una de las de abajo, y el costo se suma."]
    axt.text(0, .85, "\n".join(lineas), va="top", family="monospace", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_lema3_edicion.png"), dpi=130)
    plt.close(fig)


def fig2(res):
    etiquetas = list(res.keys())
    fig, ax = plt.subplots(figsize=(8.5, 3.8))
    y = range(len(etiquetas))
    for yy, e in zip(y, etiquetas):
        ok, tot = res[e]
        ax.barh(yy, ok / tot, color=VERDE if ok == tot else ROJO)
        ax.text(ok / tot + .01, yy, f"{ok} de {tot}", va="center", fontsize=9)
    ax.set_yticks(list(y)); ax.set_yticklabels(etiquetas, fontsize=8.5)
    ax.set_xlim(0, 1.25); ax.set_xlabel("fracción de instancias en que vale")
    ax.set_title("Costos aditivos (al azar, también negativos) frente a huecos l²", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_comprobaciones.png"), dpi=130)
    plt.close(fig)


def corrida_cruzada(pasos, h):
    """Índices de los pasos de la corrida de borrados que pasa por la fila h (si la hay)."""
    filas, i = [], 0
    for p in pasos:
        filas.append(i)
        i += p in "DB"
    for a, p in enumerate(pasos):
        if p == "B" and filas[a] == h - 1 and a + 1 < len(pasos) and pasos[a + 1] == "B":
            b = a
            while b + 1 < len(pasos) and pasos[b + 1] == "B":
                b += 1
            c = a
            while c - 1 >= 0 and pasos[c - 1] == "B":
                c -= 1
            return set(range(c, b + 1))
    return set()


def fig3(X, Y, h, F, B, k, arriba, abajo, opt_camino, E):
    pegado = arriba + abajo
    fig, axs = plt.subplots(1, 3, figsize=(13, 4.4), gridspec_kw=dict(width_ratios=[1, 1, 1.25]))
    dibujar_camino(axs[0], X, Y, pegado, h, k,
                   f"pegar las mitades óptimas en k = {k}:\n{F[k]} + {B[k]} = {F[k] + B[k]} por separado, "
                   f"costo real {costo_camino(pegado, X, Y)}", rojos=corrida_cruzada(pegado, h))
    kk = 0
    i = j = 0
    for p in opt_camino:
        if i == h:
            kk = j
            break
        i, j = (i + 1, j + 1) if p == "D" else (i + 1, j) if p == "B" else (i, j + 1)
    dibujar_camino(axs[1], X, Y, opt_camino, h, kk, f"una alineación óptima: costo E = {E}")
    axs[2].axis("off")
    lineas = [f"X = {X}, Y = {Y}", "sustituir: 0 si iguales, 3 si no", "hueco de largo l: l²", "",
              "k   F_k   B_k   F_k + B_k"]
    for t in range(len(F)):
        lineas.append(f"{t}   {F[t]:3d}   {B[t]:3d}   {F[t] + B[t]:5d}")
    lineas += ["", f"min_k (F_k + B_k) = {min(a + b for a, b in zip(F, B))} < E = {E}", "",
               "Los dos borrados rojos son un solo", "hueco de largo 2: cuesta 4, no 1 + 1."]
    axs[2].text(0, .95, "\n".join(lineas), va="top", family="monospace", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_contraejemplo_cuadratico.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    # ---- 1. ejemplo con costos arbitrarios
    vocales = set("AEIOU")
    C = Costos(lambda x: 2 if x in vocales else 3,
               lambda y: 1,
               lambda x, y: 0 if x == y else 1 if (x in vocales and y in vocales) else 4)
    X, Y = "PERRO", "PERA"
    E = tabla_edicion(X, Y, C)
    h = len(X) // 2
    F = fila_adelante(X, Y, 0, h, 0, len(Y), C)
    B = fila_atras(X, Y, h, len(X), 0, len(Y), C)
    k = min(range(len(Y) + 1), key=lambda t: F[t] + B[t])
    ops = hirschberg_edicion(X, Y, C)
    print("ejemplo X =", X, " Y =", Y, " borrar: vocal 2 / consonante 3; insertar 1; "
          "sustituir 0 igual, 1 vocal-vocal, 4 si no")
    print("  E(X, Y) =", E[len(X)][len(Y)], "  h =", h)
    print("  F =", F, "  (fila", h, "de la tabla:", E[h], ")")
    print("  B =", B)
    print("  F + B =", [a + b for a, b in zip(F, B)], "  k =", k)
    print("  Hirschberg:", ops, " costo", costo_operaciones(ops, C))

    # ---- pruebas con costos al azar
    rng = random.Random(10)
    lema = hir = tot = 0
    for _ in range(3000):
        alf = "ABC"
        Cr = costos_al_azar(rng, alf)
        Xr = "".join(rng.choice(alf) for _ in range(rng.randint(0, 9)))
        Yr = "".join(rng.choice(alf) for _ in range(rng.randint(0, 9)))
        Er = tabla_edicion(Xr, Yr, Cr)[len(Xr)][len(Yr)]
        tot += 1
        if len(Xr) >= 1:
            hh = len(Xr) // 2
            Fr = fila_adelante(Xr, Yr, 0, hh, 0, len(Yr), Cr)
            Br = fila_atras(Xr, Yr, hh, len(Xr), 0, len(Yr), Cr)
            lema += min(a + b for a, b in zip(Fr, Br)) == Er
        else:
            lema += 1
        o = hirschberg_edicion(Xr, Yr, Cr)
        hir += es_alineacion(o, Xr, Yr) and costo_operaciones(o, Cr) == Er
    print(f"costos al azar entre -3 y 6 (delta, iota, sigma independientes, sigma no simétrica): "
          f"Lema 3' en {lema} de {tot}; Hirschberg devuelve una alineación óptima en {hir} de {tot}")

    # ---- 2. huecos l^2
    rng = random.Random(11)
    ok_dp = tot_dp = 0
    for _ in range(300):
        Xr = "".join(rng.choice("AB") for _ in range(rng.randint(0, 4)))
        Yr = "".join(rng.choice("AB") for _ in range(rng.randint(0, 4)))
        tot_dp += 1
        ok_dp += E_cuad_dp(Xr, Yr) == E_cuad_bruta(Xr, Yr)[0]
    print(f"huecos l^2: DP exacta = fuerza bruta sobre caminos en {ok_dp} de {tot_dp}")

    malos = []
    tot_q = 0
    for nX in range(2, 6):
        for nY in range(0, 5):
            for Xr in itertools.product("AB", repeat=nX):
                for Yr in itertools.product("AB", repeat=nY):
                    Xs, Ys = "".join(Xr), "".join(Yr)
                    Eq = E_cuad_dp(Xs, Ys)
                    hh, Fq, Bq = split_cuad(Xs, Ys)
                    mn = min(a + b for a, b in zip(Fq, Bq))
                    assert mn <= Eq
                    tot_q += 1
                    if mn < Eq:
                        malos.append((len(Xs) + len(Ys), Xs, Ys, Eq, mn))
    malos.sort()
    print(f"huecos l^2, todas las cadenas sobre {{A,B}} con |X| = 2..5, |Y| = 0..4: {tot_q} pares; "
          f"min_k(F_k+B_k) < E en {len(malos)}; nunca mayor")
    print("  los más cortos:", malos[:4])
    # un contraejemplo con |Y| >= 1 para la figura
    ej = next(mm for mm in malos if len(mm[2]) >= 1)
    _, Xq, Yq, Eq, mn = ej
    hq, Fq, Bq = split_cuad(Xq, Yq)
    kq = min(range(len(Yq) + 1), key=lambda t: Fq[t] + Bq[t])
    Eb, camino_opt = E_cuad_bruta(Xq, Yq)
    cam_h = hirschberg_cuad(Xq, Yq)
    print(f"  contraejemplo con Y no vacío: X = {Xq}, Y = {Yq}: E = {Eq} (camino óptimo {camino_opt}), "
          f"h = {hq}, F = {Fq}, B = {Bq}, min F+B = {mn} en k = {kq}")
    print(f"  Hirschberg tal cual devuelve el camino {cam_h} de costo real {costo_camino(cam_h, Xq, Yq)}")
    peores = 0
    tot_h = 0
    for _, Xs, Ys, Eq2, _ in malos:
        if len(Xs) <= 4 and len(Ys) <= 3:
            tot_h += 1
            peores += costo_camino(hirschberg_cuad(Xs, Ys), Xs, Ys) > Eq2
    print(f"  entre los contraejemplos con |X| <= 4, |Y| <= 3 ({tot_h}), Hirschberg tal cual devuelve "
          f"una alineación no óptima en {peores}")
    print("  X = AB, Y = vacío: E =", E_cuad_dp("AB", ""), " F_0 + B_0 =", E_cuad_dp("A", "") + E_cuad_dp("B", ""))

    res = {"aditivos: Lema 3'": (lema, tot), "aditivos: Hirschberg óptimo": (hir, tot),
           "huecos l²: min(F+B) = E": (tot_q - len(malos), tot_q)}
    fig1(X, Y, C, F, B, k, ops); fig2(res); arriba = E_cuad_bruta(Xq[:hq], Yq[:kq])[1]
    abajo = E_cuad_bruta(Xq[hq:], Yq[kq:])[1]
    print(f"  mitades óptimas en k = {kq}: arriba {arriba!r} (costo {costo_camino(arriba, Xq[:hq], Yq[:kq])}), "
          f"abajo {abajo!r} (costo {costo_camino(abajo, Xq[hq:], Yq[kq:])}); pegadas {arriba + abajo!r} "
          f"cuestan {costo_camino(arriba + abajo, Xq, Yq)}")
    fig3(Xq, Yq, hq, Fq, Bq, kq, arriba, abajo, camino_opt, Eq)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
