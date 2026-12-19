"""ejercicio-08: branch and bound para vertex cover mínimo.

Uso:
    python3 ejercicio-08.py --solo-pruebas
    python3 ejercicio-08.py --rapido
    python3 ejercicio-08.py
"""

from __future__ import annotations

import argparse
import itertools
import math
import os
import random
import sys
import time
from fractions import Fraction

DIR_FIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figuras")


# ---------------------------------------------------------------------------
# Emparejamiento, simplex, relajación (como en las notas)
# ---------------------------------------------------------------------------

def cubrimiento_emparejamiento(aristas):
    C, M = set(), []
    for u, v in aristas:
        if u not in C and v not in C:
            C |= {u, v}
            M.append((u, v))
    return C, M


def emparejamiento_maximal(aristas):
    return cubrimiento_emparejamiento(aristas)[1]


def es_cubrimiento(C, aristas):
    C = set(C)
    return all(u in C or v in C for u, v in aristas)


def cubrimiento_optimo(n, aristas):
    for k in range(n + 1):
        for S in itertools.combinations(range(n), k):
            if es_cubrimiento(S, aristas):
                return k, set(S)
    return n, set(range(n))


def simplex(A, b, c):
    """max c·z con A z <= b, z >= 0 y b >= 0, en fracciones (Bland)."""
    m, n = len(A), len(c)
    T = [[Fraction(x) for x in A[i]] + [Fraction(int(i == k)) for k in range(m)]
         + [Fraction(b[i])] for i in range(m)]
    obj = [Fraction(-x) for x in c] + [Fraction(0)] * (m + 1)
    base = list(range(n, n + m))
    while (e := next((j for j in range(n + m) if obj[j] < 0), None)) is not None:
        candidatos = [i for i in range(m) if T[i][e] > 0]
        if not candidatos:
            raise RuntimeError("el dual es no acotado")
        r = min(candidatos, key=lambda i: (T[i][-1] / T[i][e], base[i]))
        T[r] = [x / T[r][e] for x in T[r]]
        for i in range(m):
            if i != r and T[i][e] != 0:
                T[i] = [a - T[i][e] * b for a, b in zip(T[i], T[r])]
        obj = [a - obj[e] * b for a, b in zip(obj, T[r])]
        base[r] = e
    z = [Fraction(0)] * n
    for i, v in enumerate(base):
        if v < n:
            z[v] = T[i][-1]
    return obj[-1], z


def relajacion(n, aristas, w):
    if n == 0:
        return Fraction(0), []
    A = ([[int(k in a) for k in range(n)] for a in aristas]
         + [[int(k == v) for k in range(n)] for v in range(n)])
    valor, z = simplex(A, [1] * (len(aristas) + n), w)
    return sum(w) - valor, [1 - zi for zi in z]


def cota_lp_resto(aristas):
    """LP del subgrafo que queda, solo vértices incidentes. 0 si no hay aristas."""
    if not aristas:
        return Fraction(0)
    verts = sorted({x for e in aristas for x in e})
    idx = {v: i for i, v in enumerate(verts)}
    E = [(idx[u], idx[v]) for u, v in aristas]
    lp, _x = relajacion(len(verts), E, [1] * len(verts))
    return lp


# ---------------------------------------------------------------------------
# Branch and bound
# ---------------------------------------------------------------------------

def cover_bb(n, aristas, cota="emparejamiento", registro=None):
    """Vertex cover mínimo. cota: 'emparejamiento' | 'lp' | 'ninguna'."""
    E0 = list(aristas)
    C0, M0 = cubrimiento_emparejamiento(E0)
    mejor = [len(C0) if E0 else 0]
    sol = [sorted(C0)]
    nodos = [0]

    def rec(elegidos, resto, padre=None, etiqueta="raíz"):
        nodos[0] += 1
        yo = len(registro) if registro is not None else None
        if registro is not None:
            registro.append(dict(
                padre=padre, etiqueta=etiqueta,
                k=len(elegidos), arista=resto[0] if resto else None,
                cota=None, mejor=mejor[0], estado=None, fin=None,
            ))

        if not resto:
            if len(elegidos) < mejor[0]:
                mejor[0] = len(elegidos)
                sol[0] = list(elegidos)
            if registro is not None:
                registro[yo]["estado"] = "hoja"
                registro[yo]["fin"] = "sí"
                registro[yo]["cota"] = len(elegidos)
            return

        if cota == "emparejamiento":
            lb_resto = len(emparejamiento_maximal(resto))
        elif cota == "lp":
            lp = cota_lp_resto(resto)
            lb_resto = int(math.ceil(float(lp) - 1e-12))
        else:
            lb_resto = 0
        lb = len(elegidos) + lb_resto
        if registro is not None:
            registro[yo]["cota"] = lb

        if lb >= mejor[0]:
            if registro is not None:
                registro[yo]["estado"] = "poda"
                registro[yo]["fin"] = "no"
            return

        u, v = resto[0]
        for x in (u, v):
            nuevo = [(a, b) for a, b in resto if a != x and b != x]
            rec(elegidos + [x], nuevo, yo, str(x))
        if registro is not None and registro[yo]["estado"] is None:
            registro[yo]["estado"] = "rama"

    rec([], E0)
    return mejor[0], sol[0], nodos[0]


def grafo_al_azar(n, p, rng):
    aristas = [(u, v) for u in range(n) for v in range(u + 1, n)
               if rng.random() < p]
    rng.shuffle(aristas)
    return aristas


# ---------------------------------------------------------------------------
# Medición
# ---------------------------------------------------------------------------

def medir(ns, grafos, p, semilla, cotas=("emparejamiento", "lp")):
    rng = random.Random(semilla)
    filas = []
    for n in ns:
        for g in range(grafos):
            E = grafo_al_azar(n, p, rng)
            fila = {"n": n, "g": g, "m": len(E)}
            for nombre in cotas:
                t0 = time.perf_counter()
                opt, _S, nodos = cover_bb(n, E, cota=nombre)
                dt = time.perf_counter() - t0
                fila[f"opt_{nombre}"] = opt
                fila[f"nodos_{nombre}"] = nodos
                fila[f"t_{nombre}"] = dt
            filas.append(fila)
    return filas


# ---------------------------------------------------------------------------
# Figuras
# ---------------------------------------------------------------------------

def _posiciones_arbol(registro, dx=1.15, dy=1.2):
    hijos = {i: [] for i in range(len(registro))}
    raiz = 0
    for i, r in enumerate(registro):
        p = r["padre"]
        if p is None:
            raiz = i
        else:
            hijos[p].append(i)
    pos, siguiente = {}, [0]

    def colocar(v, nivel):
        if not hijos[v]:
            pos[v] = (siguiente[0] * dx, -nivel * dy)
            siguiente[0] += 1
            return
        for h in hijos[v]:
            colocar(h, nivel + 1)
        xs = [pos[h][0] for h in hijos[v]]
        pos[v] = ((min(xs) + max(xs)) / 2, -nivel * dy)

    colocar(raiz, 0)
    return pos


def _dibujar_arbol(ax, registro, titulo=""):
    pos = _posiciones_arbol(registro)
    for i, r in enumerate(registro):
        p = r["padre"]
        if p is not None:
            ax.plot([pos[p][0], pos[i][0]], [pos[p][1], pos[i][1]],
                    color="#94a3b8", linewidth=1.2, zorder=1)
            mx = (pos[p][0] + pos[i][0]) / 2
            my = (pos[p][1] + pos[i][1]) / 2
            ax.text(mx + (0.14 if pos[i][0] >= pos[p][0] else -0.14), my,
                    r["etiqueta"], color="#e07a3d", fontsize=9, ha="center")
    for i, r in enumerate(registro):
        x, y = pos[i]
        estado = r.get("estado")
        cota = r.get("cota")
        if estado == "poda":
            ax.scatter([x], [y], s=520, c="#f8d7da", edgecolors="#9b2226",
                       linewidths=1.4, zorder=3)
            ax.text(x, y, "✗", ha="center", va="center", color="#9b2226",
                    fontsize=12, zorder=4)
        elif estado == "hoja":
            ax.scatter([x], [y], s=520, c="#d8f3dc", edgecolors="#2d6a4f",
                       linewidths=1.4, zorder=3)
            ax.text(x, y, "✓", ha="center", va="center", color="#2d6a4f",
                    fontsize=12, zorder=4)
        else:
            u, v = r["arista"] if r["arista"] else ("?", "?")
            ax.scatter([x], [y], s=1100, c="white", edgecolors="#1d3557",
                       linewidths=1.3, zorder=3)
            ax.text(x, y, f"{u}–{v}", ha="center", va="center", color="#1d3557",
                    fontsize=9, zorder=4)
        if cota is not None:
            txt = f"{cota}" if not isinstance(cota, Fraction) else str(cota)
            ax.text(x, y - 0.32, f"lb={txt}", ha="center", va="top",
                    color="#64748b", fontsize=8)
    xs = [p[0] for p in pos.values()]
    ys = [p[1] for p in pos.values()]
    ax.set_xlim(min(xs) - 0.8, max(xs) + 0.8)
    ax.set_ylim(min(ys) - 0.65, max(ys) + 0.5)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(titulo, fontsize=11)


def figuras(ruta, filas):
    import matplotlib.pyplot as plt
    from matplotlib.patches import FancyBboxPatch

    os.makedirs(ruta, exist_ok=True)
    C5 = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 4)]

    # matching vs LP on C5
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 4.0))
    pts = []
    for i in range(5):
        ang = math.pi / 2 - i * 2 * math.pi / 5
        pts.append((math.cos(ang), math.sin(ang)))
    C, M = cubrimiento_emparejamiento(C5)
    lp, x = relajacion(5, C5, [1] * 5)
    for ax, titulo, resaltar_M, valores in (
        (axes[0], rf"emparejamiento maximal $|M|={len(M)}$ $\leq$ OPT", True, None),
        (axes[1], rf"relajación LP $={lp}$ $\leq$ OPT", False,
         [f"{xi}" for xi in x]),
    ):
        Mset = {frozenset(e) for e in M} if resaltar_M else set()
        for u, v in C5:
            xx = [pts[u][0], pts[v][0]]
            yy = [pts[u][1], pts[v][1]]
            if frozenset((u, v)) in Mset:
                ax.plot(xx, yy, color="#9b2226", linewidth=3.0, zorder=2)
            else:
                ax.plot(xx, yy, color="#94a3b8", linewidth=1.6, zorder=1)
        for i, (px, py) in enumerate(pts):
            ax.scatter([px], [py], s=520, c="#f8fafc", edgecolors="#1d3557",
                       linewidths=1.5, zorder=3)
            lab = str(i) if valores is None else valores[i]
            ax.text(px, py, lab, ha="center", va="center", fontsize=10, zorder=4)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_xlim(-1.45, 1.45)
        ax.set_ylim(-1.45, 1.45)
        ax.set_title(titulo, fontsize=11)
    fig.suptitle(r"$C_5$: $|M|=2$, LP $=5/2$, OPT $=3$; LP $\geq |M|$", fontsize=12)
    fig.tight_layout()
    fig.savefig(os.path.join(ruta, "ejercicio-08-cotas.png"), dpi=140)
    plt.close(fig)

    # two trees on K3: |M|=1, LP=3/2, OPT=2
    K3 = [(0, 1), (1, 2), (0, 2)]
    reg_m, reg_lp = [], []
    cover_bb(3, K3, "emparejamiento", registro=reg_m)
    cover_bb(3, K3, "lp", registro=reg_lp)
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 4.4))
    _dibujar_arbol(axes[0], reg_m,
                   titulo=rf"cota $|M|$: {len(reg_m)} nodos, lb raíz $=1$")
    _dibujar_arbol(axes[1], reg_lp,
                   titulo=rf"cota LP: {len(reg_lp)} nodos, lb raíz $=2$")
    fig.suptitle(r"branch and bound en $K_3$: la LP poda en la raíz", fontsize=12)
    fig.tight_layout()
    fig.savefig(os.path.join(ruta, "ejercicio-08-arboles.png"), dpi=140)
    plt.close(fig)

    # LP ≥ |M| cartoon
    fig, ax = plt.subplots(figsize=(8.2, 3.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4)
    ax.axis("off")
    ax.set_title(r"para todo emparejamiento $M$: $\mathrm{LP} \geq |M|$")
    ax.add_patch(FancyBboxPatch((0.4, 1.3), 2.2, 1.6, boxstyle="round,pad=0.05",
                                facecolor="#edf2fb", edgecolor="#3d5a80"))
    ax.text(1.5, 2.35, r"$x_0+x_1\geq 1$", ha="center", fontsize=11)
    ax.text(1.5, 1.7, r"$M$: $0$—$1$", ha="center", fontsize=10, color="#334155")
    ax.add_patch(FancyBboxPatch((3.5, 1.3), 2.2, 1.6, boxstyle="round,pad=0.05",
                                facecolor="#edf2fb", edgecolor="#3d5a80"))
    ax.text(4.6, 2.35, r"$x_2+x_3\geq 1$", ha="center", fontsize=11)
    ax.text(4.6, 1.7, r"$M$: $2$—$3$", ha="center", fontsize=10, color="#334155")
    ax.annotate("", xy=(7.3, 2.1), xytext=(5.9, 2.1),
                arrowprops=dict(arrowstyle="->", color="#1d3557"))
    ax.text(8.4, 2.4, r"suman $\geq |M|$", ha="center", fontsize=11)
    ax.text(8.4, 1.7, r"vértices disjuntos", ha="center", fontsize=10, color="#334155")
    ax.text(5, 0.45, r"$\sum_v x_v \geq \sum_{\{u,v\}\in M}(x_u+x_v) \geq |M|$",
            ha="center", fontsize=12, color="#1d3557")
    fig.tight_layout()
    fig.savefig(os.path.join(ruta, "ejercicio-08-lp-matching.png"), dpi=140)
    plt.close(fig)

    if filas:
        from collections import defaultdict
        acc = defaultdict(lambda: {"nm": [], "nl": [], "tm": [], "tl": []})
        for f in filas:
            if "nodos_emparejamiento" not in f or "nodos_lp" not in f:
                continue
            acc[f["n"]]["nm"].append(f["nodos_emparejamiento"])
            acc[f["n"]]["nl"].append(f["nodos_lp"])
            acc[f["n"]]["tm"].append(f["t_emparejamiento"])
            acc[f["n"]]["tl"].append(f["t_lp"])
        ns = sorted(acc)
        if ns:
            def media(xs):
                return sum(xs) / len(xs)

            fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.2))
            axes[0].semilogy(ns, [media(acc[n]["nm"]) for n in ns], "o-",
                             color="#3d5a80", label="emparejamiento")
            axes[0].semilogy(ns, [media(acc[n]["nl"]) for n in ns], "s-",
                             color="#9b2226", label="LP")
            axes[0].set_xlabel(r"$n$")
            axes[0].set_ylabel("nodos (media)")
            axes[0].set_title("nodos visitados")
            axes[0].legend(frameon=False)
            axes[0].spines["top"].set_visible(False)
            axes[0].spines["right"].set_visible(False)
            axes[1].semilogy(ns, [media(acc[n]["tm"]) for n in ns], "o-",
                             color="#3d5a80", label="emparejamiento")
            axes[1].semilogy(ns, [media(acc[n]["tl"]) for n in ns], "s-",
                             color="#9b2226", label="LP")
            axes[1].set_xlabel(r"$n$")
            axes[1].set_ylabel("segundos (media)")
            axes[1].set_title("tiempo")
            axes[1].legend(frameon=False)
            axes[1].spines["top"].set_visible(False)
            axes[1].spines["right"].set_visible(False)
            fig.suptitle("grafos al azar: la LP visita menos nodos; el matching es más barato")
            fig.tight_layout()
            fig.savefig(os.path.join(ruta, "ejercicio-08-medida.png"), dpi=140)
            plt.close(fig)

            fig, ax = plt.subplots(figsize=(7.6, 4.4))
            for n in ns:
                for nm, nl, tm, tl in zip(acc[n]["nm"], acc[n]["nl"],
                                          acc[n]["tm"], acc[n]["tl"]):
                    if nm and tm:
                        ax.scatter([nm / max(nl, 1)], [tl / tm],
                                   c="#3d5a80", s=36, alpha=0.75)
            ax.axhline(1, color="#9b2226", linestyle="--", linewidth=1)
            ax.set_xlabel(r"nodos matching / nodos LP")
            ax.set_ylabel(r"tiempo LP / tiempo matching")
            ax.set_title("la LP compensa cuando ahorra tantos nodos como cuesta cada simplex")
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)
            fig.tight_layout()
            fig.savefig(os.path.join(ruta, "ejercicio-08-compensa.png"), dpi=140)
            plt.close(fig)

    print(f"figuras en {ruta}")


# ---------------------------------------------------------------------------
# Traza y pruebas
# ---------------------------------------------------------------------------

def traza(filas):
    C5 = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 4)]
    C, M = cubrimiento_emparejamiento(C5)
    lp, x = relajacion(5, C5, [1] * 5)
    opt, S = cubrimiento_optimo(5, C5)
    print("C5")
    print(f"  |M| = {len(M)}, LP = {lp}, OPT = {opt}, cubrimiento 2-aprox = {len(C)}")
    print(f"  x = {[str(xi) for xi in x]}")
    for nombre in ("ninguna", "emparejamiento", "lp"):
        k, sol, nodos = cover_bb(5, C5, cota=nombre)
        print(f"  cota {nombre:<16} OPT={k}  sol={sol}  nodos={nodos}")

    if filas:
        print()
        print(f"  {'n':>3} {'g':>2} {'m':>4} {'opt':>4} {'nodos_M':>8} "
              f"{'nodos_LP':>8} {'t_M':>8} {'t_LP':>8}")
        for f in filas:
            opt = f.get("opt_emparejamiento", f.get("opt_lp"))
            nl = f.get("nodos_lp")
            tl = f.get("t_lp")
            nl_s = f"{nl:8d}" if nl is not None else f"{'—':>8}"
            tl_s = f"{tl:8.4f}" if tl is not None else f"{'—':>8}"
            print(f"  {f['n']:3d} {f['g']:2d} {f['m']:4d} {opt:4d} "
                  f"{f['nodos_emparejamiento']:8d} {nl_s} "
                  f"{f['t_emparejamiento']:8.4f} {tl_s}")


def probar():
    rng = random.Random(8)
    for _ in range(40):
        n = rng.randint(2, 8)
        E = grafo_al_azar(n, 0.45, rng)
        opt, _S = cubrimiento_optimo(n, E)
        M = emparejamiento_maximal(E)
        lp = cota_lp_resto(E) if E else Fraction(0)
        assert len(M) <= opt
        assert lp <= opt + Fraction(0)
        assert lp >= len(M)
        for nombre in ("emparejamiento", "lp", "ninguna"):
            k, sol, nodos = cover_bb(n, E, cota=nombre)
            assert k == opt
            assert es_cubrimiento(sol, E)
            assert nodos >= 1

    # C5
    C5 = [(0, 1), (1, 2), (2, 3), (3, 4), (0, 4)]
    assert len(emparejamiento_maximal(C5)) == 2
    assert relajacion(5, C5, [1] * 5)[0] == Fraction(5, 2)
    assert cover_bb(5, C5, "lp")[0] == 3
    assert cover_bb(5, C5, "emparejamiento")[0] == 3

    # estrella: OPT=1, matching=1, LP=1
    estrella = [(0, i) for i in range(1, 6)]
    assert cubrimiento_optimo(6, estrella)[0] == 1
    assert cover_bb(6, estrella, "emparejamiento")[0] == 1
    assert cover_bb(6, estrella, "lp")[0] == 1
    assert cota_lp_resto(estrella) == 1

    # triángulo: |M|=1, LP=3/2, OPT=2
    T = [(0, 1), (1, 2), (0, 2)]
    assert len(emparejamiento_maximal(T)) == 1
    assert relajacion(3, T, [1] * 3)[0] == Fraction(3, 2)
    assert cover_bb(3, T, "lp")[0] == 2

    print("cotas |M| ≤ LP ≤ OPT; BB = fuerza bruta en 40 grafos y C5/estrella/K3")


def parse_args(argv):
    p = argparse.ArgumentParser(description="ejercicio-08: BB vertex cover")
    p.add_argument("--solo-pruebas", action="store_true")
    p.add_argument("--rapido", action="store_true")
    p.add_argument("--completo", action="store_true")
    return p.parse_args(argv)


def main(argv=None):
    args = parse_args(argv if argv is not None else sys.argv[1:])
    probar()
    if args.solo_pruebas:
        return 0
    p = 0.25
    if args.completo:
        ns_lp, ns_m, grafos = list(range(10, 25, 2)), list(range(26, 31, 2)), 2
    elif args.rapido:
        ns_lp, ns_m, grafos = [10, 12, 14], [], 2
    else:
        ns_lp, ns_m, grafos = list(range(10, 23, 2)), list(range(24, 31, 2)), 3
    print()
    print(f"medición LP: n={ns_lp[0]}..{ns_lp[-1]}, {grafos} grafos, p={p}")
    if ns_m:
        print(f"medición solo matching: n={ns_m[0]}..{ns_m[-1]} "
              "(el simplex con fracciones no escala)")
    filas = medir(ns_lp, grafos, p, semilla=8)
    if ns_m:
        filas += medir(ns_m, min(grafos, 2), p, semilla=9,
                       cotas=("emparejamiento",))
    print()
    traza(filas)
    print()
    figuras(DIR_FIG, filas)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
