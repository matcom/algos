"""Verificación numérica y figuras de los ejercicios de la Conferencia 2.

Uso:  python3 verificacion_c2.py        (escribe las figuras en ./img/)
"""
import math
import os
import random
import time
from itertools import combinations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Rectangle, FancyArrowPatch

IMG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "img")
os.makedirs(IMG, exist_ok=True)


# ======================================================================
#  Código de la conferencia (secciones 4, 7 y 9), sin cambios salvo lo
#  que se indica
# ======================================================================
def dist2(p, q):
    return (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2


def fuerza_bruta(P):
    par = min(combinations(P, 2), key=lambda par: dist2(*par))
    return dist2(*par) ** 0.5, par


def par_mas_cercano(P, vecinos=7):
    Q = sorted(P)                                        # por x
    Y = sorted(range(len(Q)), key=lambda j: Q[j][1])     # índices, por y
    d2, par = _rec(Q, Y, 0, len(Q), vecinos)
    return d2 ** 0.5, par


def _rec(Q, Y, lo, hi, vecinos):
    if hi - lo <= 3:
        mejor = (float("inf"), None)
        for a in range(lo, hi):
            for b in range(a + 1, hi):
                if dist2(Q[a], Q[b]) < mejor[0]:
                    mejor = (dist2(Q[a], Q[b]), (Q[a], Q[b]))
        return mejor
    medio = (lo + hi) // 2
    izq = _rec(Q, [j for j in Y if j < medio], lo, medio, vecinos)
    der = _rec(Q, [j for j in Y if j >= medio], medio, hi, vecinos)
    d2, par = izq if izq[0] <= der[0] else der
    delta, corte = d2 ** 0.5, Q[medio][0]
    franja = [j for j in Y if abs(Q[j][0] - corte) < delta]
    for a in range(len(franja)):
        for b in range(a + 1, min(a + 1 + vecinos, len(franja))):
            if dist2(Q[franja[a]], Q[franja[b]]) < d2:
                d2 = dist2(Q[franja[a]], Q[franja[b]])
                par = (Q[franja[a]], Q[franja[b]])
    return d2, par


def par_mas_cercano_aleatorio(P, semilla=0, barajar=True):
    """Sección 9. Añade (a) el parámetro `barajar` y (b) el contador `trabajo`
    (inserciones en la tabla hash hechas por las reconstrucciones)."""
    pts = list(P)
    if barajar:
        random.Random(semilla).shuffle(pts)
    d2, par = dist2(pts[0], pts[1]), (pts[0], pts[1])
    lado = d2 ** 0.5 / 2
    celda = lambda q: (int(q[0] // lado), int(q[1] // lado))
    rejilla = {celda(q): q for q in pts[:2]}
    reconstrucciones, trabajo = 0, 0
    for i in range(2, len(pts)):
        p = pts[i]
        antes, (cx, cy) = d2, celda(p)
        for dx in (-2, -1, 0, 1, 2):
            for dy in (-2, -1, 0, 1, 2):
                q = rejilla.get((cx + dx, cy + dy))
                if q is not None and dist2(p, q) < d2:
                    d2, par = dist2(p, q), (p, q)
        if d2 < antes:
            lado = d2 ** 0.5 / 2
            rejilla = {celda(q): q for q in pts[:i + 1]}
            reconstrucciones += 1
            trabajo += i + 1
        else:
            rejilla[(cx, cy)] = p
    return d2 ** 0.5, par, reconstrucciones, trabajo


# ======================================================================
#  Ejercicio 1: el lema 1D y los empates
# ======================================================================
def e1():
    print("=== Ej. 1: lema 1D con empates ===")
    random.seed(1)
    n_casos, con_empate_no_consecutivo = 0, 0
    for _ in range(20000):
        n = random.randint(2, 8)
        xs = sorted(random.randint(0, 6) for _ in range(n))
        pares = [(abs(xs[j] - xs[i]), i, j) for i in range(n) for j in range(i + 1, n)]
        dmin = min(p[0] for p in pares)
        minimos = [(i, j) for d, i, j in pares if d == dmin]
        assert any(j == i + 1 for i, j in minimos)            # existe uno consecutivo
        if dmin > 0:
            assert all(j == i + 1 for i, j in minimos)         # y entonces todos lo son
        elif any(j > i + 1 for i, j in minimos):
            con_empate_no_consecutivo += 1
        n_casos += 1
    print(f"{n_casos} listas ordenadas: siempre existe un par mínimo consecutivo;")
    print("si d_min > 0 todos los mínimos son consecutivos;")
    print(f"con d_min = 0 hubo {con_empate_no_consecutivo} listas con un mínimo NO consecutivo (p.ej. 0,0,0)\n")


# ======================================================================
#  Ejercicio 2: constante óptima del lema de la franja
# ======================================================================
def config_seis_puntos():
    """Dos triángulos equiláteros de lado 1 girados 15 grados, uno a cada lado de L (x=0)."""
    c15, s15 = math.cos(math.radians(15)), math.sin(math.radians(15))
    c75, s75 = math.cos(math.radians(75)), math.sin(math.radians(75))
    izq = [(0.0, 0.0), (-c15, s15), (-c75, s75)]                 # p = (0, 0)
    eps = 0.002
    der = [(-x, s75 - y + eps) for x, y in izq]                  # giro de 180 grados
    return izq, der


def e2():
    print("=== Ej. 2: constante del lema de la franja ===")
    izq, der = config_seis_puntos()
    for nombre, T in (("izq", izq), ("der", der)):
        d = [math.dist(a, b) for a, b in combinations(T, 2)]
        xs, ys = [t[0] for t in T], [t[1] for t in T]
        print(f"triángulo {nombre}: lados {[round(v, 6) for v in d]}, "
              f"ancho {max(xs) - min(xs):.4f}, alto {max(ys) - min(ys):.4f}")
    P = izq + der
    p, q = izq[0], max(der, key=lambda t: t[1])
    Q = sorted(P)
    medio = len(Q) // 2
    d_i = min(math.dist(a, b) for a, b in combinations(Q[:medio], 2))
    d_d = min(math.dist(a, b) for a, b in combinations(Q[medio:], 2))
    delta, corte = min(d_i, d_d), Q[medio][0]
    franja = sorted((t for t in Q if abs(t[0] - corte) < delta), key=lambda t: t[1])
    print(f"delta_I = {d_i:.6f}, delta_D = {d_d:.6f}, delta = {delta:.6f}, puntos en la franja: {len(franja)}")
    print(f"d(p,q) = {math.dist(p, q):.4f} < delta;  posiciones en el orden por y: "
          f"p -> {franja.index(p)},  q -> {franja.index(q)}  (diferencia {franja.index(q) - franja.index(p)})\n")
    return P


# ======================================================================
#  Ejercicio 3: R^3, la franja es una losa y el orden por y no basta
# ======================================================================
def construir_3d(k, tau=1e-3):
    p, q = (0.0, 0.0, 0.0), (0.0, tau, 0.0)
    izq = [(-tau, tau * j / (2 * k), float(j)) for j in range(1, k)]
    der = [(+tau, tau * (k + j) / (2 * k), float(j)) for j in range(1, k)]
    return p, q, izq, der


def e3():
    print("=== Ej. 3: R^3 ===")
    for k in (5, 20, 100):
        p, q, izq, der = construir_3d(k)
        pts = [p, q] + izq + der
        orden = sorted(pts, key=lambda t: t[1])
        par_min = min(combinations(pts, 2), key=lambda ab: math.dist(*ab))
        unico = sorted(math.dist(a, b) for a, b in combinations(pts, 2))[:2]
        print(f"k={k:3d}: n={len(pts):3d}  par mínimo = (p,q): {set(par_min) == {p, q}}  "
              f"dist {unico[0]:.4g} (siguiente {unico[1]:.4g});  posiciones: p={orden.index(p)}, q={orden.index(q)}  "
              f"-> hay que mirar {orden.index(q) - orden.index(p)} vecinos")
    print()


# ======================================================================
#  Ejercicio 4: par más lejano, el mismo divide y vencerás
# ======================================================================
def lejano_bruta(P):
    par = max(combinations(P, 2), key=lambda par: dist2(*par))
    return dist2(*par), par


def lejano_dc_ingenuo(P, vecinos=7):
    """El divide y vencerás de la sección 5 con max en lugar de min (franja de ancho 2D)."""
    Q = sorted(P)
    Y = sorted(range(len(Q)), key=lambda j: Q[j][1])
    return _rec_lej(Q, Y, 0, len(Q), vecinos)


def _rec_lej(Q, Y, lo, hi, vecinos):
    if hi - lo <= 3:
        mejor = (-1.0, None)
        for a in range(lo, hi):
            for b in range(a + 1, hi):
                if dist2(Q[a], Q[b]) > mejor[0]:
                    mejor = (dist2(Q[a], Q[b]), (Q[a], Q[b]))
        return mejor
    medio = (lo + hi) // 2
    izq = _rec_lej(Q, [j for j in Y if j < medio], lo, medio, vecinos)
    der = _rec_lej(Q, [j for j in Y if j >= medio], medio, hi, vecinos)
    d2, par = izq if izq[0] >= der[0] else der
    D, corte = d2 ** 0.5, Q[medio][0]
    franja = [j for j in Y if abs(Q[j][0] - corte) < D]
    for a in range(len(franja)):
        for b in range(a + 1, min(a + 1 + vecinos, len(franja))):
            if dist2(Q[franja[a]], Q[franja[b]]) > d2:
                d2 = dist2(Q[franja[a]], Q[franja[b]])
                par = (Q[franja[a]], Q[franja[b]])
    return d2, par


PUNTOS_E4 = [(-8.0, 0.0), (-8.0, 0.5), (8.0, 0.3), (8.0, 0.8)]


def e4():
    print("=== Ej. 4: par más lejano ===")
    d2b, parb = lejano_bruta(PUNTOS_E4)
    d2, par = lejano_dc_ingenuo(PUNTOS_E4, vecinos=10 ** 9)
    print(f"fuerza bruta: {d2b ** 0.5:.4f}, par {parb}")
    print(f"divide y vencerás con franja |x-L| < D (aun comparando TODA la franja): {d2 ** 0.5:.4f}, par {par}\n")


# ======================================================================
#  Ejercicio 5: par más cercano bicromático
# ======================================================================
def bic_bruta(P):
    mejor = (float("inf"), None)
    for a, b in combinations(P, 2):
        if a[2] != b[2] and dist2(a, b) < mejor[0]:
            mejor = (dist2(a, b), (a, b))
    return mejor[0] ** 0.5, mejor[1]


def bic_dc(P, vecinos=7):
    Q = sorted(P)
    Y = sorted(range(len(Q)), key=lambda j: Q[j][1])
    d2, par = _rec_bic(Q, Y, 0, len(Q), vecinos)
    return d2 ** 0.5, par


def _rec_bic(Q, Y, lo, hi, vecinos):
    if hi - lo <= 3:
        mejor = (float("inf"), None)
        for a in range(lo, hi):
            for b in range(a + 1, hi):
                if Q[a][2] != Q[b][2] and dist2(Q[a], Q[b]) < mejor[0]:
                    mejor = (dist2(Q[a], Q[b]), (Q[a], Q[b]))
        return mejor
    medio = (lo + hi) // 2
    izq = _rec_bic(Q, [j for j in Y if j < medio], lo, medio, vecinos)
    der = _rec_bic(Q, [j for j in Y if j >= medio], medio, hi, vecinos)
    d2, par = izq if izq[0] <= der[0] else der
    delta, corte = d2 ** 0.5, Q[medio][0]
    franja = [j for j in Y if abs(Q[j][0] - corte) < delta]
    for a in range(len(franja)):
        for b in range(a + 1, min(a + 1 + vecinos, len(franja))):
            A, B = Q[franja[a]], Q[franja[b]]
            if A[2] != B[2] and dist2(A, B) < d2:
                d2, par = dist2(A, B), (A, B)
    return d2, par


ROJO, AZUL = 0, 1


def instancia_bic(m=10, eps=0.004):
    p = (-eps, 0.0, ROJO)
    q = (eps, (m + 1) * eps, AZUL)
    rojos = [(-0.5, i * eps, ROJO) for i in range(1, m + 1)]
    izquierda = [(-100.0, 0.0, AZUL)] + rojos + [p]
    derecha = [q] + [(100.0 + j, 0.0, ROJO) for j in range(m + 1)]
    return izquierda + derecha, p, q, rojos


def e5():
    print("=== Ej. 5: bicromático ===")
    P, p, q, rojos = instancia_bic(10)
    db, parb = bic_bruta(P)
    print(f"n = {len(P)}.  Fuerza bruta: {db:.5f} (par (p,q): {set(parb) == {p, q}})")
    for v in (7, 10, 11, 10 ** 9):
        d, par = bic_dc(P, vecinos=v)
        print(f"  D&C con {v:>10} vecinos: {d:.5f}  {'correcto' if abs(d - db) < 1e-12 else 'INCORRECTO'}")
    print()
    return P, p, q, rojos


# ======================================================================
#  Ejercicio 6: reconstrucciones del algoritmo de la sección 9
# ======================================================================
def e6(trials=(40, 40, 15)):
    print("=== Ej. 6: reconstrucciones ===")
    random.seed(7)
    res = {}
    for n, T in zip((1_000, 10_000, 100_000), trials):
        H = sum(1 / k for k in range(1, n + 1))
        exacto = 2 * (H - 1.5)
        fila = {"exacto": exacto, "2ln": 2 * math.log(n), "T": T}
        for modo in ("barajado", "sin barajar", "ordenado por x"):
            cuentas, trabajos, tiempos = [], [], []
            for t in range(T):
                P = [(random.random(), random.random()) for _ in range(n)]
                if modo == "ordenado por x":
                    P.sort()
                t0 = time.perf_counter()
                r = par_mas_cercano_aleatorio(P, semilla=t, barajar=(modo == "barajado"))
                tiempos.append(time.perf_counter() - t0)
                cuentas.append(r[2])
                trabajos.append(r[3])
            m = sum(cuentas) / T
            sd = (sum((c - m) ** 2 for c in cuentas) / (T - 1)) ** 0.5
            fila[modo] = (m, sd, sum(trabajos) / T, sum(tiempos) / T)
        res[n] = fila
        print(f"n={n:>7,}  (T={T} instancias)  E exacta = 2(H_n - 3/2) = {exacto:5.2f}   2 ln n = {fila['2ln']:5.2f}")
        for modo in ("barajado", "sin barajar", "ordenado por x"):
            m, sd, w, tm = fila[modo]
            print(f"     {modo:>15}: media {m:5.2f} (desv. {sd:4.2f})   trabajo de reconstrucción {w:10.0f} = {w / n:4.2f} n   {tm:6.3f}s")
    print()
    return res


# ======================================================================
#  Ejercicio 7: entrada adversaria
# ======================================================================
def linea_decreciente(n):
    xs = [0.0]
    for i in range(1, n):
        xs.append(xs[-1] + (2 - i / n))
    return [(x, 0.0) for x in xs]


def e7(tamanos=(250, 500, 1000, 2000, 4000)):
    print("=== Ej. 7: entrada adversaria (puntos en una recta con huecos decrecientes) ===")
    filas = []
    print(f"{'n':>6} {'orden':>12} {'reconstr.':>10} {'trabajo':>10} {'trabajo/n^2':>12} {'tiempo':>9}")
    for n in tamanos:
        P = linea_decreciente(n)
        verdad = min(b[0] - a[0] for a, b in zip(P, P[1:]))
        t0 = time.perf_counter()
        d, _, rec, w = par_mas_cercano_aleatorio(P, barajar=False)
        t_adv = time.perf_counter() - t0
        assert abs(d - verdad) < 1e-9
        rec_r, w_r, t_r = [], [], []
        for s in range(5):
            t0 = time.perf_counter()
            d, _, r2, w2 = par_mas_cercano_aleatorio(P, semilla=s, barajar=True)
            t_r.append(time.perf_counter() - t0)
            rec_r.append(r2)
            w_r.append(w2)
            assert abs(d - verdad) < 1e-9
        print(f"{n:>6} {'creciente':>12} {rec:>10} {w:>10} {w / n ** 2:>12.3f} {t_adv:>8.3f}s")
        print(f"{n:>6} {'barajado':>12} {sum(rec_r) / 5:>10.1f} {sum(w_r) / 5:>10.0f} {sum(w_r) / 5 / n ** 2:>12.5f} {sum(t_r) / 5:>8.3f}s")
        filas.append((n, rec, w, t_adv, sum(rec_r) / 5, sum(w_r) / 5, sum(t_r) / 5))
    print()
    return filas


# ======================================================================
#  Figuras
# ======================================================================
AZ, NA, RJ, GR = "#1f77b4", "#d95f02", "#c0143c", "#666666"


def fig_e2(P):
    izq, der = config_seis_puntos()
    p, q = izq[0], max(der, key=lambda t: t[1])
    orden = sorted(izq + der, key=lambda t: t[1])
    fig, ax = plt.subplots(figsize=(6.4, 5.4))
    top = q[1]
    ax.add_patch(Rectangle((-1, p[1]), 2, 1.0, color="#dff0f5", zorder=0))
    ax.add_patch(Rectangle((-1, p[1]), 1, 1.0, fill=False, ls="--", ec=AZ, lw=1))
    ax.add_patch(Rectangle((0, p[1]), 1, 1.0, fill=False, ls="--", ec=NA, lw=1))
    ax.axvline(0, color=RJ, lw=1.5)
    ax.text(0.03, 1.04, "L", color=RJ)
    ax.add_patch(Polygon(izq, closed=True, fill=False, ec=AZ, lw=1.5))
    ax.add_patch(Polygon(der, closed=True, fill=False, ec=NA, lw=1.5))
    for t in izq:
        ax.plot(*t, "o", color=AZ, ms=8, zorder=3)
    for t in der:
        ax.plot(*t, "o", color=NA, ms=8, zorder=3)
    ax.plot([p[0], q[0]], [p[1], q[1]], color=RJ, lw=2, zorder=2)
    for i, t in enumerate(orden, 1):
        lado = -1 if t in izq else 1
        ax.annotate(f"{i}" + (" = p" if t == p else " = q" if t == q else ""), t,
                    xytext=(t[0] + 0.07 * (1 if t[0] >= 0 else -1) * (1 if t != p and t != q else 0) + (0.07 if t in (p, q) and t == q else -0.07 if t == p else 0),
                            t[1] + 0.02), fontsize=10)
    ax.annotate("", (-1, -0.12), (1, -0.12), arrowprops=dict(arrowstyle="<->"))
    ax.text(0, -0.2, "ancho de la franja 2δ  (δ = 1)", ha="center", fontsize=9)
    ax.set_xlim(-1.25, 1.25)
    ax.set_ylim(-0.3, 1.15)
    ax.set_aspect("equal")
    ax.set_title("Ej. 2: 6 puntos en R; p y q están a 5 posiciones en el orden por y")
    ax.set_xticks([])
    ax.set_yticks([])
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "c2_ej2_seis_puntos.png"), dpi=140)
    plt.close(fig)


def fig_e3():
    k = 6
    tau = 0.12
    p = (0.0, 0.0, 0.0)
    q = (0.0, tau, 0.0)
    izq = [(-tau, tau * j / (2 * k), float(j)) for j in range(1, k)]
    der = [(+tau, tau * (k + j) / (2 * k), float(j)) for j in range(1, k)]
    fig = plt.figure(figsize=(10, 4.6))
    ax = fig.add_subplot(1, 2, 1, projection="3d")
    ax.scatter(*zip(*izq), color=AZ, s=40, label="lado izquierdo")
    ax.scatter(*zip(*der), color=NA, s=40, label="lado derecho")
    ax.scatter(*zip(*[p, q]), color=RJ, s=90, label="p, q (par más cercano)")
    ax.plot([p[0], q[0]], [p[1], q[1]], [p[2], q[2]], color=RJ, lw=2)
    ax.set_xlabel("x (L es x = 0)")
    ax.set_ylabel("y")
    ax.set_zlabel("z")
    ax.set_xlim(-0.3, 0.3)
    ax.set_ylim(-0.1, 0.25)
    ax.set_title("La losa |x| < δ es infinita en z")
    ax.legend(loc="upper left", fontsize=8)
    ax2 = fig.add_subplot(1, 2, 2)
    pts = [p, q] + izq + der
    orden = sorted(pts, key=lambda t: t[1])
    for i, t in enumerate(orden):
        c = RJ if t in (p, q) else AZ if t in izq else NA
        ax2.plot(i + 1, 0, "o", color=c, ms=11)
    ax2.annotate("", (len(orden), 0.25), (1, 0.25), arrowprops=dict(arrowstyle="<->", color=RJ))
    ax2.text((len(orden) + 1) / 2, 0.33, f"p y q están a {2 * k - 1} posiciones", ha="center", color=RJ)
    ax2.set_xlim(0, len(orden) + 1)
    ax2.set_ylim(-0.4, 0.6)
    ax2.set_yticks([])
    ax2.set_xlabel("posición en el orden por y")
    ax2.set_title(f"Orden por y de la franja (k = {k}, n = {len(pts)})")
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "c2_ej3_losa.png"), dpi=140)
    plt.close(fig)


def fig_e4():
    P = PUNTOS_E4
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    D = 0.5
    ax.axvspan(-D, D, color="#dff0f5", label=f"franja |x - L| < D = {D}")
    ax.axvline(0, color=RJ, lw=1.5)
    ax.text(0.15, 0.95, "L", color=RJ)
    ax.plot([p[0] for p in P[:2]], [p[1] for p in P[:2]], "o-", color=AZ, label="izquierda (D_I = 0.5)")
    ax.plot([p[0] for p in P[2:]], [p[1] for p in P[2:]], "o-", color=NA, label="derecha (D_D = 0.5)")
    ax.plot([P[0][0], P[3][0]], [P[0][1], P[3][1]], "--", color=RJ, lw=1.6, label="par más lejano (16.02)")
    ax.set_xlim(-9.5, 9.5)
    ax.set_ylim(-0.4, 1.2)
    ax.set_title("Ej. 4: el par más lejano cruza L y sus extremos están lejos de L")
    ax.legend(fontsize=8, loc="upper center", ncol=2)
    ax.set_yticks([])
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "c2_ej4_lejano.png"), dpi=140)
    plt.close(fig)


def fig_e5(p, q, rojos):
    fig, ax = plt.subplots(figsize=(5.8, 5.4))
    ax.axvline(0, color=RJ, lw=1.2)
    for r in rojos:
        ax.plot(r[0], r[1], "o", color="#e41a1c", ms=7)
    ax.plot(p[0], p[1], "o", color="#e41a1c", ms=10, mec="k")
    ax.plot(q[0], q[1], "o", color="#1f4fd8", ms=10, mec="k")
    ax.plot([p[0], q[0]], [p[1], q[1]], color="k", lw=2)
    orden = sorted([p, q] + rojos, key=lambda t: t[1])
    for i, t in enumerate(orden, 1):
        ax.annotate(str(i), t[:2], xytext=(t[0] + (0.02 if t[0] > -0.1 else -0.035), t[1]), fontsize=9)
    ax.annotate("p", p[:2], xytext=(p[0] - 0.06, p[1] - 0.004), fontsize=10)
    ax.annotate("q", q[:2], xytext=(q[0] + 0.045, q[1] - 0.004), fontsize=10)
    ax.text(-0.5, 0.054, "10 rojos apilados\n(ningún azul cerca)", ha="center", fontsize=9)
    ax.set_xlim(-0.65, 0.12)
    ax.set_ylim(-0.01, 0.07)
    ax.set_title("Ej. 5: el par rojo-azul más cercano (p, q)\nqueda a 11 posiciones en el orden por y")
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "c2_ej5_bicromatico.png"), dpi=140)
    plt.close(fig)


def fig_e6(res):
    ns = list(res)
    x = range(len(ns))
    fig, ax = plt.subplots(figsize=(7.6, 4.4))
    ancho = 0.2
    modos = [("barajado", AZ), ("sin barajar", NA), ("ordenado por x", GR)]
    for k, (modo, color) in enumerate(modos):
        ax.bar([i + (k - 1.5) * ancho for i in x], [res[n][modo][0] for n in ns], ancho,
               yerr=[res[n][modo][1] for n in ns], capsize=3, color=color, label=modo)
    ax.bar([i + 1.5 * ancho for i in x], [res[n]["exacto"] for n in ns], ancho, color="#2ca02c",
           label="teoría: 2(H_n − 3/2)")
    ax.plot([i for i in x], [res[n]["2ln"] for n in ns], "k_", ms=40, mew=2, label="2 ln n (la conferencia)")
    ax.set_xticks(list(x))
    ax.set_xticklabels([f"n = {n:,}" for n in ns])
    ax.set_ylabel("reconstrucciones (media ± desv.)")
    ax.set_title("Ej. 6: reconstrucciones con puntos uniformes")
    ax.legend(fontsize=8, ncol=2)
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "c2_ej6_reconstrucciones.png"), dpi=140)
    plt.close(fig)


def fig_e7(filas):
    ns = [f[0] for f in filas]
    fig, (a, b) = plt.subplots(1, 2, figsize=(10, 4))
    a.loglog(ns, [f[1] for f in filas], "o-", color=RJ, label="orden creciente (adversario): n − 2")
    a.loglog(ns, [f[4] for f in filas], "s-", color=AZ, label="orden barajado")
    a.loglog(ns, [2 * math.log(n) for n in ns], "k--", lw=1, label="2 ln n")
    a.set_xlabel("n")
    a.set_ylabel("reconstrucciones")
    a.legend(fontsize=8)
    a.set_title("Número de reconstrucciones")
    b.loglog(ns, [f[3] for f in filas], "o-", color=RJ, label="orden creciente")
    b.loglog(ns, [f[6] for f in filas], "s-", color=AZ, label="orden barajado")
    ref = [filas[0][3] * (n / ns[0]) ** 2 for n in ns]
    b.loglog(ns, ref, "k:", label="pendiente 2")
    ref1 = [filas[0][6] * (n / ns[0]) for n in ns]
    b.loglog(ns, ref1, "k--", lw=1, label="pendiente 1")
    b.set_xlabel("n")
    b.set_ylabel("segundos")
    b.legend(fontsize=8)
    b.set_title("Tiempo: la misma entrada, dos órdenes")
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "c2_ej7_cuadratico.png"), dpi=140)
    plt.close(fig)


def fig_e8():
    fig, ax = plt.subplots(figsize=(8.4, 3.8))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 4.6)
    ax.axis("off")
    for (x, y, t) in ((1.0, 2.2, "distinción de\nelementos (ED)"), (6.6, 2.2, "par más\ncercano (CP)")):
        ax.add_patch(Rectangle((x, y), 2.4, 1.2, fill=False, ec="k", lw=1.4))
        ax.text(x + 1.2, y + 0.6, t, ha="center", va="center", fontsize=11)
    ax.add_patch(FancyArrowPatch((3.5, 3.1), (6.5, 3.1), arrowstyle="-|>", mutation_scale=16, color=AZ, lw=2))
    ax.text(5.0, 3.35, "x_i ↦ (x_i, 0)   costo O(n)", ha="center", color=AZ, fontsize=9)
    ax.add_patch(FancyArrowPatch((6.5, 2.5), (3.5, 2.5), arrowstyle="-|>", mutation_scale=16, color=RJ, lw=2, ls="--"))
    ax.text(5.0, 2.15, "¿?  (CP → ED, hipotética)", ha="center", color=RJ, fontsize=9)
    ax.text(5.0, 1.45, "cotas mínimas viajan con la flecha:  ED ≥ Ω(n log n)  ⟹  CP ≥ Ω(n log n)", ha="center", color=AZ, fontsize=9)
    ax.text(5.0, 0.95, "algoritmos viajan contra la flecha:  CP en O(f)  ⟹  ED en O(f + n)", ha="center", color=AZ, fontsize=9)
    ax.text(5.0, 0.35, "con las dos flechas: equivalentes salvo el costo de las reducciones", ha="center", color=RJ, fontsize=9)
    ax.set_title("Ej. 8: la dirección de una reducción decide qué se transfiere", fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "c2_ej8_reducciones.png"), dpi=140)
    plt.close(fig)


# ======================================================================
if __name__ == "__main__":
    e1()
    P2 = e2()
    e3()
    e4()
    P5, p5, q5, rojos5 = e5()
    res6 = e6()
    filas7 = e7()
    fig_e2(P2)
    fig_e3()
    fig_e4()
    fig_e5(p5, q5, rojos5)
    fig_e6(res6)
    fig_e7(filas7)
    fig_e8()
    print("figuras escritas en", IMG)
