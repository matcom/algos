"""Ejercicio 2 (tema 2, clase 8): Hopcroft-Karp (Dinic sobre la red bipartita de la §12)
con las listas x0: y2, y3, y4; x1: y1, y2, y3; x2: y2; x3: y1; x4: y2.

Usa `red`, `niveles`, `empujar`, `dinic` y `red_bipartita` del capítulo. `empujar` está
instrumentado para anotar cada búsqueda. Al final lee S de la residual, arma
C = (X - S) u (Y n S) y comprueba que toca todas las aristas y que |C| = |M|. Como
control independiente, enumera todos los emparejamientos y todos los cubrimientos.
"""
import builtins
import itertools
import os
from collections import deque

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

_SALIDA = []


def print(*a, **k):
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: verde = arista del emparejamiento / camino de aumento, azul = lado S de la
# residual, naranja = vértices del cubrimiento C, gris = arista del grafo sin usar,
# rojo = arista que una fase deshace.
VERDE, AZUL, NARANJA, GRIS, ROJO = "#2e9e5b", "#2f6fdd", "#e08a1e", "#b8c0ca", "#d64545"
INF = float("inf")

LISTAS = {0: [2, 3, 4], 1: [1, 2, 3], 2: [2], 3: [1], 4: [2]}
XS = list(range(5))
YS = [1, 2, 3, 4]                       # los y que aparecen en las listas
L, R = len(XS), len(YS)
ARISTAS_XY = [(x, YS.index(y)) for x in XS for y in LISTAS[x]]


def nombre(v, n):
    if v == 0:
        return "s"
    if v == n - 1:
        return "t"
    if v <= L:
        return f"x{v - 1}"
    return f"y{YS[v - 1 - L]}"


# --- código del capítulo ------------------------------------------------------------
def red(n, aristas):
    ady = [[] for _ in range(n)]
    hacia, cap = [], []
    for u, v, c in aristas:
        ady[u].append(len(hacia)); hacia.append(v); cap.append(c)
        ady[v].append(len(hacia)); hacia.append(u); cap.append(0)
    return ady, hacia, cap


def niveles(ady, hacia, cap, s):
    nivel = [-1] * len(ady)
    nivel[s] = 0
    cola = deque([s])
    while cola:
        u = cola.popleft()
        for e in ady[u]:
            if cap[e] > 0 and nivel[hacia[e]] < 0:
                nivel[hacia[e]] = nivel[u] + 1
                cola.append(hacia[e])
    return nivel


LOG = []


def empujar(u, x, t, ady, hacia, cap, nivel, it):
    if u == t:
        return x
    while it[u] < len(ady[u]):
        e = ady[u][it[u]]
        v = hacia[e]
        if cap[e] > 0 and nivel[v] == nivel[u] + 1:
            LOG.append(("avanza", u, v))
            y = empujar(v, min(x, cap[e]), t, ady, hacia, cap, nivel, it)
            if y > 0:
                cap[e] -= y
                cap[e ^ 1] += y
                return y
            LOG.append(("vuelve", v, u))
        it[u] += 1
    return 0


def dinic(n, aristas, s, t, traza=None):
    Rd = red(n, aristas)
    ady, hacia, cap = Rd
    total = 0
    while True:
        nivel = niveles(ady, hacia, cap, s)
        if nivel[t] < 0:
            return total, Rd, nivel
        antes, it, fase, busq = cap[:], [0] * n, 0, []
        while True:
            LOG.clear()
            previo = cap[:]
            y = empujar(s, INF, t, ady, hacia, cap, nivel, it)
            busq.append((y, camino_de(previo, cap, ady, hacia, s, t, y), LOG[:]))
            if y == 0:
                break
            fase += y
        total += fase
        if traza is not None:
            traza.append(dict(dist=nivel[t], fase=fase, nivel=nivel, antes=antes,
                              despues=cap[:], busquedas=busq))


def camino_de(previo, cap, ady, hacia, s, t, y):
    if y == 0:
        return []
    bajaron = {e for e in range(len(cap)) if previo[e] - cap[e] == y}
    cam, u = [], s
    while u != t:
        e = next(e for e in ady[u] if e in bajaron)
        cam.append(e); u = hacia[e]
    return cam


def red_bipartita(L, R, aristas_xy, orden_s=None):
    n = L + R + 2
    A = [(0, 1 + x, 1) for x in (orden_s or range(L))]
    A += [(1 + x, 1 + L + y, 1) for x, y in aristas_xy]
    A += [(1 + L + y, n - 1, 1) for y in range(R)]
    return n, A


def alcanzables(ady, hacia, cap, s):
    vistos, pila = {s}, [s]
    while pila:
        u = pila.pop()
        for e in ady[u]:
            if cap[e] > 0 and hacia[e] not in vistos:
                vistos.add(hacia[e]); pila.append(hacia[e])
    return vistos


# --- utilidades ---------------------------------------------------------------------
def emparejamiento(cap, A, n):
    """Pares (x, y) con flujo 1: la gemela de la arista tiene capacidad 1."""
    return [(u, v) for i, (u, v, _) in enumerate(A) if 1 <= u <= L and v > L and v != n - 1
            and cap[2 * i + 1] == 1]


def maximo_bruto():
    E = [(x, YS[j]) for x, j in ARISTAS_XY]
    mejor = 0
    for k in range(len(E) + 1):
        for sub in itertools.combinations(E, k):
            xs, ys = [p[0] for p in sub], [p[1] for p in sub]
            if len(set(xs)) == k and len(set(ys)) == k:
                mejor = max(mejor, k)
    return mejor


def cubrimiento_minimo_bruto():
    E = [(f"x{x}", f"y{YS[j]}") for x, j in ARISTAS_XY]
    V = [f"x{x}" for x in XS] + [f"y{y}" for y in YS]
    for k in range(len(V) + 1):
        sols = [C for C in itertools.combinations(V, k) if all(u in C or v in C for u, v in E)]
        if sols:
            return k, sols
    return None


# --- figuras ------------------------------------------------------------------------
PX = {x: (0, -x) for x in XS}
PY = {y: (2.2, -(y - 1) * 4 / 3) for y in YS}


def dibujar_bipartito(ax, M, titulo, camino=(), deshechas=(), S=None, C=None, niveles_txt=None):
    E = [(x, YS[j]) for x, j in ARISTAS_XY]
    for x, y in E:
        (x1, y1), (x2, y2) = PX[x], PY[y]
        if (x, y) in camino:
            col, lw, ls = VERDE, 3.2, "--" if (x, y) in M else "-"
        elif (x, y) in deshechas:
            col, lw, ls = ROJO, 2.6, ":"
        elif (x, y) in M:
            col, lw, ls = VERDE, 3.2, "-"
        else:
            col, lw, ls = GRIS, 1.3, "-"
        ax.plot([x1, x2], [y1, y2], color=col, lw=lw, ls=ls, zorder=1)
    for v, (px, py), lab in [(f"x{x}", PX[x], f"x{x}") for x in XS] + [(f"y{y}", PY[y], f"y{y}") for y in YS]:
        fc = "#444"
        if S is not None and v in S:
            fc = AZUL
        ax.add_patch(plt.Circle((px, py), .24, color=fc, zorder=3))
        if C is not None and v in C:
            ax.add_patch(plt.Circle((px, py), .33, fill=False, ec=NARANJA, lw=3, zorder=4))
        ax.text(px, py, lab, color="white", ha="center", va="center", fontsize=10, weight="bold", zorder=5)
        if niveles_txt and v in niveles_txt:
            dx = -.55 if v[0] == "x" else .55
            ax.text(px + dx, py, niveles_txt[v], ha="center", va="center", fontsize=8.5, color="#333")
    ax.set_xlim(-1, 3.2); ax.set_ylim(-4.6, .6); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(titulo, fontsize=9.5)


def fig1():
    fig, ax = plt.subplots(figsize=(4.2, 4.6))
    dibujar_bipartito(ax, [], "El grafo bipartito (listas en orden)")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_grafo.png"), dpi=140)
    plt.close(fig)


def pares_de_camino(cam, hacia, n):
    """(x, y) de las aristas x->y del camino, y las que recorre al revés (y->x)."""
    ida, vuelta = [], []
    for e in cam:
        u, v = hacia[e ^ 1], hacia[e]
        if 1 <= u <= L and v > L and v != n - 1:
            ida.append((u - 1, YS[v - 1 - L]))
        if 1 <= v <= L and u > L and u != n - 1:
            vuelta.append((v - 1, YS[u - 1 - L]))
    return ida, vuelta


def fig2(traza, Rd, n, A):
    ady, hacia, _ = Rd
    cuadros, finales = [], []
    for k, F in enumerate(traza, 1):
        cap = F["antes"][:]
        M = [(u - 1, YS[v - 1 - L]) for u, v in emparejamiento(cap, A, n)]
        niv = {nombre(v, n): (f"ℓ={F['nivel'][v]}" if F["nivel"][v] >= 0 else "∞")
               for v in range(1, n - 1)}
        estados = [(M[:], [], [], "niveles de la fase")]
        for h, (y, cam, _) in enumerate([b for b in F["busquedas"] if b[0] > 0], 1):
            for e in cam:
                cap[e] -= y; cap[e ^ 1] += y
            ida, vuelta = pares_de_camino(cam, hacia, n)
            M2 = [(u - 1, YS[v - 1 - L]) for u, v in emparejamiento(cap, A, n)]
            txt = " ".join(nombre(hacia[e ^ 1], n) for e in cam) + " t"
            estados.append((M2, ida, vuelta, f"camino {h}: {txt}"))
            M = M2
        finales.append((k, F, M))
        for M_, ida, vuelta, txt in estados:
            fig, ax = plt.subplots(figsize=(4.6, 5))
            dibujar_bipartito(ax, M_, f"Fase {k} (distancia {F['dist']}): {txt}\n|M| = {len(M_)}",
                              camino=ida, deshechas=vuelta, niveles_txt=niv)
            fig.tight_layout()
            fig.savefig(os.path.join(OUT, "_tmp.png"), dpi=110)
            plt.close(fig)
            cuadros.append(Image.open(os.path.join(OUT, "_tmp.png")).convert("RGB"))
    w = max(c.size[0] for c in cuadros); h_ = max(c.size[1] for c in cuadros)
    cuadros = [c.resize((w, h_)).convert("P", palette=Image.ADAPTIVE) for c in cuadros]
    cuadros[0].save(os.path.join(OUT, "fig2_fases.gif"), save_all=True, append_images=cuadros[1:],
                    duration=1700, loop=0)
    os.remove(os.path.join(OUT, "_tmp.png"))
    fig, axs = plt.subplots(1, len(finales), figsize=(4.4 * len(finales), 5))
    for ax, (k, F, M) in zip(axs, finales):
        niv = {nombre(v, n): (f"ℓ={F['nivel'][v]}" if F["nivel"][v] >= 0 else "∞")
               for v in range(1, n - 1)}
        dibujar_bipartito(ax, M, f"Al terminar la fase {k} (distancia {F['dist']}): |M| = {len(M)}",
                          niveles_txt=niv)
    fig.text(.5, .02, "ℓ = nivel al empezar la fase; verde: emparejamiento al terminarla",
             ha="center", fontsize=9.5)
    fig.tight_layout(rect=[0, .05, 1, 1])
    fig.savefig(os.path.join(OUT, "fig3_fases.png"), dpi=130)
    plt.close(fig)


def fig4(M, S, C, nivel_final, n):
    fig, ax = plt.subplots(figsize=(5.2, 5.2))
    niv = {nombre(v, n): (f"ℓ={nivel_final[v]}" if nivel_final[v] >= 0 else "∞") for v in range(1, n - 1)}
    dibujar_bipartito(ax, M, f"S (azul) y C = (X∖S) ∪ (Y∩S) (aro naranja)\n|C| = {len(C)} = |M| = {len(M)}",
                      S=S, C=C, niveles_txt=niv)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig4_cubrimiento.png"), dpi=140)
    plt.close(fig)


if __name__ == "__main__":
    n, A = red_bipartita(L, R, ARISTAS_XY)
    traza = []
    valor, Rd, nivel_final = dinic(n, A, 0, n - 1, traza=traza)
    ady, hacia, cap = Rd
    print("vértices: s = 0, x0..x4 = 1..5, y1..y4 = 6..9, t = 10")
    for u in range(n):
        print(f"  lista de {nombre(u, n)}: " + ", ".join(
            nombre(hacia[e], n) + ("*" if e % 2 else "") for e in ady[u]))
    for k, F in enumerate(traza, 1):
        nv = F["nivel"]
        print(f"FASE {k}: distancia {F['dist']}; niveles " +
              ", ".join(f"{nombre(v, n)}={nv[v] if nv[v] >= 0 else '∞'}" for v in range(n)))
        for h, (y, cam, log) in enumerate(F["busquedas"], 1):
            pasos = " ".join(f"{nombre(a_, n)}→{nombre(b_, n)}" if ev == "avanza" else
                             f"(vuelve {nombre(a_, n)}→{nombre(b_, n)})" for ev, a_, b_ in log)
            if y:
                print(f"  búsqueda {h}: {pasos} ⇒ camino {' '.join(nombre(hacia[e ^ 1], n) for e in cam)} t")
            else:
                print(f"  búsqueda {h}: {pasos or '(nada)'} ⇒ 0, fin de la fase")
        M = [(nombre(u, n), nombre(v, n)) for u, v in emparejamiento(F["despues"], A, n)]
        print(f"  la fase manda {F['fase']}; emparejamiento: {M} (tamaño {len(M)})")
    print("FINAL: niveles " + ", ".join(f"{nombre(v, n)}={nivel_final[v] if nivel_final[v] >= 0 else '∞'}"
                                        for v in range(n)))
    M = [(u, v) for u, v in emparejamiento(cap, A, n)]
    print("emparejamiento final:", [(nombre(u, n), nombre(v, n)) for u, v in M], "tamaño", valor)
    S = alcanzables(ady, hacia, cap, 0)
    Snom = {nombre(v, n) for v in S}
    print("S =", sorted(Snom, key=lambda z: (z[0] != "s", z)))
    C = [f"x{x}" for x in XS if f"x{x}" not in Snom] + [f"y{y}" for y in YS if f"y{y}" in Snom]
    print("C = (X - S) u (Y n S) =", C, " |C| =", len(C))
    E = [(f"x{x}", f"y{YS[j]}") for x, j in ARISTAS_XY]
    print("aristas no tocadas por C:", [e for e in E if e[0] not in C and e[1] not in C])
    print("aristas de X n S a Y - S:", [e for e in E if e[0] in Snom and e[1] not in Snom])
    cort = [(nombre(u, n), nombre(v, n)) for u, v, _ in A if u in S and v not in S]
    print("aristas del corte (S a T):", cort, " capacidad", len(cort))
    print("cada arista del emparejamiento tiene exactamente un extremo en C:",
          all((nombre(u, n) in C) != (nombre(v, n) in C) for u, v in M))
    print("control (enumeración, no hace falta para la demostración): emparejamiento máximo",
          maximo_bruto(), "| cubrimiento mínimo", cubrimiento_minimo_bruto()[0],
          "con", len(cubrimiento_minimo_bruto()[1]), "soluciones:", cubrimiento_minimo_bruto()[1])

    fig1(); fig2(traza, Rd, n, A)
    fig4([(u - 1, YS[v - 1 - L]) for u, v in M], Snom, set(C), nivel_final, n)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
