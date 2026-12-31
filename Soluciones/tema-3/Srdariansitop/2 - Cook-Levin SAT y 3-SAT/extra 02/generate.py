"""Ejercicio 2 (tema 3, clase 2): una máquina no determinista para "hay dos ceros seguidos".

- Q = {q0, q1, qa}, Γ = {0, 1, _}. q0 avanza; leyendo un 0 puede además adivinar "aquí empieza el par" y pasar
  a q1; q1 acepta si lee otro 0. q1 con 1 o _ se detiene sin aceptar.
- Tabla de la rama que acepta 1001 (t = 4), la ventana del paso en que adivina, y un par real donde aparece.
- Comprobación: la máquina contra "contiene 00" en todas las cadenas de largo 1 a 8; las ventanas de la tabla son
  todas legales; y phi_w (construcción del capítulo 17) decidida con DPLL coincide con la máquina en todas las
  cadenas de largo 1 a 5.
"""
import builtins
import itertools
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

_SALIDA = []


def print(*a, **k):
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


def guardar_salida():
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")


OUT = os.path.dirname(os.path.abspath(__file__))
# Paleta: azul = q0, naranja = q1, verde = qa, rojo = la ventana, gris = bordes.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"
COLOR = {"q0": AZUL, "q1": NARANJA, "qa": VERDE}

Q = ["q0", "q1", "qa"]
GAMMA = ["0", "1", "_"]
ACEPTA = ["qa"]
DELTA = {("q0", "0"): [("q0", "0", 1), ("q1", "0", 1)],
         ("q0", "1"): [("q0", "1", 1)],
         ("q1", "0"): [("qa", "0", 1)]}


def sucesoras(fila):
    j = next(i for i, s in enumerate(fila) if s in Q)
    q, a = fila[j], fila[j + 1]
    movs = DELTA.get((q, a), [])
    if not movs:
        return [fila]
    res = []
    for q2, b, d in movs:
        if fila[j + 2] == "#":
            continue
        f = list(fila)
        f[j], f[j + 1] = b, q2
        res.append(tuple(f))
    return res


def inicial(w, t):
    return ("#", "q0") + tuple(w) + ("_",) * (t + 1 - len(w)) + ("#",)


def acepta_maquina(w, t):
    frente = {inicial(w, t)}
    for _ in range(t + 1):
        if any(s in ACEPTA for f in frente for s in f):
            return True
        frente = {g for f in frente for g in sucesoras(f)}
    return False


def legales(L=5):
    S = set()
    for cinta in itertools.product(GAMMA, repeat=L):
        for h in range(L):
            for q in Q:
                fila = ("#",) + cinta[:h] + (q,) + cinta[h:] + ("#",)
                for g in sucesoras(fila):
                    for j in range(1, len(fila) - 1):
                        S.add(fila[j - 1:j + 2] + g[j - 1:j + 2])
    return S


def ventana_agrupada(LEG, SIM):
    cl = []
    for a in itertools.product(SIM, repeat=3):
        abajo = [w[3:] for w in LEG if w[:3] == a]
        neg_a = [(k, a[k], False) for k in range(3)]
        if not abajo:
            cl.append(neg_a)
            continue
        Sk = [sorted({b[k] for b in abajo}) for k in range(3)]
        for k in range(3):
            cl.append(neg_a + [(3 + k, s, True) for s in Sk[k]])
        bs = set(abajo)
        for b in itertools.product(*Sk):
            if b not in bs:
                cl.append(neg_a + [(3 + k, b[k], False) for k in range(3)])
    return cl


def cook_levin(w, t, VENT):
    SIM = Q + GAMMA + ["#"]
    C, W = len(SIM), t + 4
    idx = {s: k for k, s in enumerate(SIM)}

    def x(i, j, s):
        return 1 + (i * W + j) * C + idx[s]

    cl = []
    for i in range(t + 1):
        for j in range(W):
            cl.append([x(i, j, s) for s in SIM])
            for s, r in itertools.combinations(SIM, 2):
                cl.append([-x(i, j, s), -x(i, j, r)])
    for j, s in enumerate(inicial(w, t)):
        cl.append([x(0, j, s)])
    cl.append([x(i, j, q) for i in range(t + 1) for j in range(W) for q in ACEPTA])
    for i in range(t):
        for j in range(1, W - 1):
            pos = [(i, j - 1), (i, j), (i, j + 1), (i + 1, j - 1), (i + 1, j), (i + 1, j + 1)]
            for c in VENT:
                cl.append([x(*pos[p], s) if sg else -x(*pos[p], s) for p, s, sg in c])
    return cl, C * (t + 1) * W


def dpll(clausulas, nvars):
    asig = [0] * (nvars + 1)
    ocurre = [[] for _ in range(2 * nvars + 2)]
    for k, c in enumerate(clausulas):
        for l in c:
            ocurre[l if l > 0 else nvars - l].append(k)

    def val(l):
        v = asig[abs(l)]
        return 0 if v == 0 else (v if l > 0 else -v)

    def propaga(rastro, cola):
        while cola:
            l = cola.pop()
            if val(l) == 1:
                continue
            if val(l) == -1:
                return False
            asig[abs(l)] = 1 if l > 0 else -1
            rastro.append(abs(l))
            neg = -l
            for k in ocurre[neg if neg > 0 else nvars - neg]:
                libres, sat = [], False
                for m in clausulas[k]:
                    v = val(m)
                    if v == 1:
                        sat = True
                        break
                    if v == 0:
                        libres.append(m)
                if sat:
                    continue
                if not libres:
                    return False
                if len(libres) == 1:
                    cola.append(libres[0])
        return True

    def resuelve():
        for c in clausulas:
            if not any(val(m) == 1 for m in c):
                libres = [m for m in c if val(m) == 0]
                if not libres:
                    return False
                for l in libres:
                    rastro = []
                    if propaga(rastro, [l]) and resuelve():
                        return True
                    for v in rastro:
                        asig[v] = 0
                return False
        return True

    if not propaga([], [c[0] for c in clausulas if len(c) == 1]):
        return False
    return resuelve()


def rama_que_acepta(w, t):
    """DFS por el árbol de cómputo: devuelve la lista de filas de una rama que acepta."""
    def ir(filas):
        f = filas[-1]
        if any(s in ACEPTA for s in f):
            return filas + [f] * (t + 1 - len(filas))
        if len(filas) == t + 1:
            return None
        for g in sucesoras(f):
            if g == f:
                return None
            r = ir(filas + [g])
            if r:
                return r
        return None
    return ir([inicial(w, t)])


def fig1(tabla, i, j):
    filas, cols = len(tabla), len(tabla[0])
    fig, ax = plt.subplots(figsize=(7.4, 3.9))
    for r, fila in enumerate(tabla):
        for c, s in enumerate(fila):
            fc = COLOR.get(s, "#eeeeee" if s == "#" else "white")
            ax.add_patch(Rectangle((c, filas - 1 - r), 1, 1, fc=fc, ec="black", lw=0.6))
            ax.text(c + 0.5, filas - 0.5 - r, s, ha="center", va="center", fontsize=10,
                    color="white" if s in COLOR else "black")
        ax.text(-0.3, filas - 0.5 - r, f"fila {r}", ha="right", va="center", fontsize=8)
    ax.add_patch(Rectangle((j - 1, filas - 2 - i), 3, 2, fill=False, ec=ROJO, lw=3))
    ax.set_xlim(-1.4, cols + 0.1); ax.set_ylim(-0.1, filas + 0.1); ax.axis("off")
    ax.set_title("Rama que acepta 1001 (t = 4); en rojo, la ventana del paso en que adivina", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_tabla.png"), dpi=130)
    plt.close(fig)


def fig2(w, t):
    """Árbol de cómputo: cada nodo es una configuración (se muestra la cinta con el estado)."""
    fig, ax = plt.subplots(figsize=(9.6, 4.2))
    niveles = [[(inicial(w, t), None)]]
    for _ in range(t):
        sig = []
        for k, (f, _) in enumerate(niveles[-1]):
            if any(s in ACEPTA for s in f):
                continue
            hijos = sucesoras(f)
            if hijos == [f]:
                continue
            for g in hijos:
                sig.append((g, k))
        niveles.append(sig)
    pos = {}
    for d, nivel in enumerate(niveles):
        for k, (f, padre) in enumerate(nivel):
            x = (k + 1) / (len(nivel) + 1)
            y = -d
            pos[(d, k)] = (x, y)
            if padre is not None:
                ax.plot([pos[(d - 1, padre)][0], x], [y + 1, y], color=GRIS, zorder=1)
            q = next(s for s in f if s in Q)
            detiene = sucesoras(f) == [f]
            etiqueta = " ".join(f[1:-1]).replace("_", "␣")
            if q == "qa":
                etiqueta += "\nacepta"
            elif detiene:
                etiqueta += "\nse detiene"
            ax.text(x, y, etiqueta, ha="center", va="center", fontsize=8,
                    bbox=dict(boxstyle="round", fc=COLOR[q], ec="none", alpha=0.85), color="white", zorder=2)
    ax.set_xlim(0, 1); ax.set_ylim(-t - 0.6, 0.6); ax.axis("off")
    ax.set_title("Árbol de cómputo con 1001: en cada 0 que lee q0, la máquina se ramifica", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_arbol.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    w, t = "1001", 4
    tabla = rama_que_acepta(w, t)
    for r, f in enumerate(tabla):
        print(f"fila {r}: {' '.join(f)}")
    LEG = legales(5)
    print(f"ventanas legales de esta máquina: {len(LEG)} de {7 ** 6}; con 4 y 6 celdas de cinta: "
          f"{len(legales(4))}, {len(legales(6))}")
    # el paso en que adivina: fila 1 -> fila 2, ventana centrada en la columna del estado de la fila 1
    i = 1
    jq = next(c for c, s in enumerate(tabla[i]) if s in Q)
    j = jq + 1
    vent = tabla[i][j - 1:j + 2] + tabla[i + 1][j - 1:j + 2]
    print(f"ventana del paso que adivina (filas {i}-{i + 1}, columnas {j - 1}-{j + 1}): arriba {vent[:3]}, "
          f"abajo {vent[3:]}; legal: {vent in LEG}")
    par = (("#", "q0", "0", "0", "#"), ("#", "0", "q1", "0", "#"))
    print(f"par real más corto: {' '.join(par[0])} -> {' '.join(par[1])}; es sucesora: {par[1] in sucesoras(par[0])}; "
          f"ventana en columnas 1-3: {par[0][1:4] + par[1][1:4] == vent}")
    otra = ("q0", "0", "0", "0", "q0", "0")
    mala = ("q0", "0", "0", "0", "qa", "0")
    print(f"la otra elección {otra[:3]} / {otra[3:]}: legal {otra in LEG}; {mala[:3]} / {mala[3:]}: legal {mala in LEG}")
    todas = all(tabla[r][c - 1:c + 2] + tabla[r + 1][c - 1:c + 2] in LEG
                for r in range(t) for c in range(1, t + 3))
    print(f"todas las {t * (t + 2)} ventanas de la tabla son legales: {todas}")
    dif = 0
    for L in range(1, 9):
        for c in itertools.product("01", repeat=L):
            c = "".join(c)
            dif += acepta_maquina(c, L) != ("00" in c)
    print(f"máquina contra 'contiene 00' en las {2 ** 9 - 2} cadenas de largo 1 a 8: {dif} diferencias")
    VENT = ventana_agrupada(LEG, Q + GAMMA + ["#"])
    print(f"K = {len(VENT)} cláusulas por ventana")
    dif = n = 0
    for L in range(1, 6):
        for c in itertools.product("01", repeat=L):
            c = "".join(c)
            cl, nv = cook_levin(c, L, VENT)
            dif += dpll(cl, nv) != acepta_maquina(c, L)
            n += 1
    cl, nv = cook_levin(w, t, VENT)
    print(f"phi_w con DPLL contra la máquina en las {n} cadenas de largo 1 a 5: {dif} diferencias; "
          f"para 1001: {nv} variables, {len(cl)} cláusulas")
    fig1(tabla, i, j)
    fig2(w, t)
    guardar_salida()
