"""
Figuras del ejercicio 12 (PNG en esta carpeta):   python3 ej12_figuras.py
"""

import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

from ej12_experimentos import densidad, propuestas_contra_ell, trayectoria_potencial
from ej12_gale_shapley import EJEMPLO_A, EJEMPLO_B, gale_shapley_incompleto, longitud_total

AQUI = os.path.dirname(os.path.abspath(__file__))
AZUL, NARANJA, VERDE, GRIS, ROJO = "#1f6f8b", "#d1661a", "#3a8f5c", "#6b7280", "#b3243c"
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.alpha": 0.25, "figure.dpi": 130})


def guardar(fig, nombre):
    fig.savefig(os.path.join(AQUI, nombre), bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("escrita", nombre)


# ---------------------------------------------------------------------------
# Figura 1: la instancia, las listas parciales y el resultado
# ---------------------------------------------------------------------------
def fig_instancia():
    M, _ = gale_shapley_incompleto(EJEMPLO_A, EJEMPLO_B)
    n, m = len(EJEMPLO_A), len(EJEMPLO_B)
    ya = {a: 4.4 - a * 1.0 for a in range(n)}
    yb = {b: 4.4 - b * (4.0 / (m - 1)) - 0.0 for b in range(m)}
    xa, xb = 1.5, 6.5
    fig, ax = plt.subplots(figsize=(9, 5.4))
    ax.axis("off")

    for a in range(n):                                    # aristas: el par está en la lista de a
        for lugar, b in enumerate(EJEMPLO_A[a]):
            hacia_b = M[a] == b
            ax.plot([xa, xb], [ya[a], yb[b]], color=AZUL if hacia_b else GRIS,
                    lw=3.2 if hacia_b else 1.0, alpha=1 if hacia_b else 0.55, zorder=1)
            t = 0.17
            ax.text(xa + (xb - xa) * t, ya[a] + (yb[b] - ya[a]) * t + 0.08, str(lugar + 1),
                    color=AZUL if hacia_b else GRIS, fontsize=8, ha="center", zorder=3,
                    bbox=dict(facecolor="white", edgecolor="none", pad=0.6))
    for a in range(n):
        solo = M[a] is None
        ax.add_patch(plt.Circle((xa, ya[a]), 0.27, fc="white", ec=ROJO if solo else AZUL, lw=2.4, zorder=4))
        ax.text(xa, ya[a], f"a{a + 1}", ha="center", va="center", zorder=5, fontsize=10)
        lista = " > ".join(f"b{b + 1}" for b in EJEMPLO_A[a]) or "(vacía)"
        ax.text(xa - 0.5, ya[a], lista, ha="right", va="center", fontsize=9)
        if solo:
            ax.text(xa - 0.5, ya[a] - 0.28, "queda solo", ha="right", va="center", fontsize=8, color=ROJO)
    emparejados = {b for b in M if b is not None}
    for b in range(m):
        solo = b not in emparejados
        ax.add_patch(plt.Circle((xb, yb[b]), 0.27, fc="white", ec=ROJO if solo else AZUL, lw=2.4, zorder=4))
        ax.text(xb, yb[b], f"b{b + 1}", ha="center", va="center", zorder=5, fontsize=10)
        ax.text(xb + 0.5, yb[b], " > ".join(f"a{a + 1}" for a in EJEMPLO_B[b]), ha="left", va="center", fontsize=9)
        if solo:
            ax.text(xb + 0.5, yb[b] - 0.28, "queda sola", ha="left", va="center", fontsize=8, color=ROJO)
    ax.text(xa, 5.15, "proponentes y sus listas", ha="center", fontsize=10, fontweight="bold")
    ax.text(xb, 5.15, "receptores y sus listas", ha="center", fontsize=10, fontweight="bold")
    ax.set_xlim(-2.8, 10.2)
    ax.set_ylim(-0.2, 5.5)
    ax.set_title("Una instancia con listas incompletas. Gris: pares que alguien lista (el número es el lugar en la lista\n"
                 "del proponente). Azul: el emparejamiento que devuelve Gale-Shapley. Rojo: quien queda solo.", fontsize=10)
    guardar(fig, "ej12_fig1_instancia.png")


# ---------------------------------------------------------------------------
# Figura 2: el potencial
# ---------------------------------------------------------------------------
def fig_potencial():
    hist, ell, k = trayectoria_potencial()
    pts = propuestas_contra_ell()
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4.6))
    a1.step(range(len(hist)), hist, where="post", color=AZUL, lw=2)
    a1.axhline(0, color="black", lw=0.8)
    a1.annotate(f"Φ inicial = ℓ = {ell}", xy=(0, hist[0]), xytext=(25, hist[0] + 18), color=AZUL,
                arrowprops=dict(arrowstyle="->", color=AZUL))
    a1.annotate(f"termina en Φ = {hist[-1]} ≥ 0\n(listas que quedaron sin recorrer\nporque el proponente ya tenía pareja)",
                xy=(len(hist) - 1, hist[-1]), xytext=(len(hist) * 0.45, hist[-1] + 60), color=NARANJA, fontsize=9,
                arrowprops=dict(arrowstyle="->", color=NARANJA))
    a1.set_xlabel("vuelta del ciclo (una propuesta cada vuelta)")
    a1.set_ylabel("Φ = propuestas posibles que faltan")
    a1.set_title("El potencial baja exactamente 1 por vuelta (40 × 40, p = 0,3)")
    a1.set_ylim(-25, hist[0] * 1.12)

    ells = [e for e, _, _ in pts]
    ks = [kk for _, kk, _ in pts]
    colores = {0.05: "#6b7280", 0.1: VERDE, 0.2: AZUL, 0.4: NARANJA, 0.7: ROJO, 1.0: "#7a3e9d"}
    for p in sorted(colores):
        xs = [e for e, _, pp in pts if pp == p]
        ys = [kk for _, kk, pp in pts if pp == p]
        a2.scatter(xs, ys, s=14, color=colores[p], label=f"al azar, p = {p}", alpha=0.8)
    # familia de listas idénticas: proponentes con la misma lista, receptores que prefieren por índice
    fam = []
    for nn in range(5, 61, 5):
        pa_f = [list(range(nn)) for _ in range(nn)]
        pb_f = [list(range(nn)) for _ in range(nn)]
        fam.append((longitud_total(pa_f), gale_shapley_incompleto(pa_f, pb_f)[1]))
    a2.plot(*zip(*fam), "D-", color="black", ms=4, lw=1, label="listas idénticas (n = 5..60)")
    tope = max(max(ells), max(e for e, _ in fam)) * 1.05
    a2.plot([0, tope], [0, tope], color="black", lw=1.2, ls="--", label="propuestas = ℓ (la cota)")
    a2.set_xlabel("ℓ = suma de los largos de las listas de los proponentes")
    a2.set_ylabel("propuestas hechas")
    a2.set_title("Las propuestas nunca pasan de ℓ", fontsize=10)
    a2.legend(frameon=False, fontsize=8, ncol=2, loc="upper left")
    guardar(fig, "ej12_fig2_potencial.png")


# ---------------------------------------------------------------------------
# Figura 3: densidad de las listas
# ---------------------------------------------------------------------------
def fig_densidad():
    filas = densidad()
    largos = [f["largo_medio"] for f in filas]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4.6))
    a1.semilogx(largos, [100 * f["frac_prop"] for f in filas], "o-", color=AZUL, lw=2, label="proponentes emparejados\n(= receptores emparejados, porque n = m)")
    a1.set_xlabel("largo medio de las listas de los proponentes  (n = 200)")
    a1.set_ylabel("% emparejados")
    a1.set_ylim(60, 102)
    a1.set_title("Con listas cortas hay quien se queda solo")
    a1.legend(frameon=False, loc="lower right")
    a2.semilogx(largos, [f["propuestas_sobre_ell"] for f in filas], "o-", color=VERDE, lw=2)
    a2.axhline(1, color="black", ls="--", lw=1)
    a2.text(largos[0] * 1.05, 0.93, "cota: propuestas = ℓ", fontsize=9)
    a2.set_ylim(0, 1.1)
    a2.set_xlabel("largo medio de las listas de los proponentes  (n = 200)")
    a2.set_ylabel("propuestas / ℓ")
    a2.set_title("Se usa una fracción cada vez menor de la cota")
    guardar(fig, "ej12_fig3_densidad.png")


# ---------------------------------------------------------------------------
# Figura 4: la demostración de estabilidad, en un dibujo
# ---------------------------------------------------------------------------
def caja(ax, x, y, texto, color):
    ax.add_patch(FancyBboxPatch((x - 0.38, y - 0.24), 0.76, 0.48, boxstyle="round,pad=0.02",
                                fc="white", ec=color, lw=2))
    ax.text(x, y, texto, ha="center", va="center", fontsize=11)


def flecha(ax, p, q, color, texto=None, off=(0, 0.2), ls="-"):
    ax.annotate("", xy=q, xytext=p, arrowprops=dict(arrowstyle="->", color=color, lw=1.8, ls=ls))
    if texto:
        ax.text((p[0] + q[0]) / 2 + off[0], (p[1] + q[1]) / 2 + off[1], texto, color=color, fontsize=8.5, ha="center")


def fig_demostracion():
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.6))
    for ax, titulo, pareja in [(axes[0], "Caso 1:  a termina con b′, y a prefiere b a b′", "b′"),
                               (axes[1], "Caso 2:  a termina solo", None)]:
        ax.axis("off")
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 4.6)
        ax.set_title(titulo, fontsize=10.5, loc="left")
        caja(ax, 1.3, 3.2, "a", AZUL)
        caja(ax, 5.2, 3.2, "b", ROJO)
        caja(ax, 9.0, 3.2, "a″", VERDE)
        if pareja:
            caja(ax, 1.3, 1.1, pareja, AZUL)
            flecha(ax, (1.3, 2.9), (1.3, 1.4), AZUL, "pareja final", off=(0.85, 0))
            ax.text(1.3, 2.05, "", fontsize=8)
            flecha(ax, (1.7, 3.3), (4.8, 3.3), GRIS, "a propuso a b antes que a b′\n(propone en orden)", off=(0, 0.35), ls="--")
        else:
            ax.text(1.3, 1.9, "su lista se agotó:\nle propuso a todos\nlos que lista", ha="center", fontsize=8.5, color=AZUL)
            flecha(ax, (1.7, 3.3), (4.8, 3.3), GRIS, "a le propuso a b\n(b está en su lista)", off=(0, 0.35), ls="--")
        flecha(ax, (4.8, 3.05), (1.7, 3.05), ROJO, "b rechazó a a", off=(0, -0.38))
        flecha(ax, (8.6, 3.2), (5.6, 3.2), VERDE, "pareja final de b\n(b la prefiere a a)", off=(0, 0.35))
        ax.text(5.2, 0.55, "por (I1) la pareja de b solo mejora  ⇒  b no prefiere a a  ⇒  (a, b) no bloquea",
                ha="center", fontsize=9.5, color=ROJO)
    guardar(fig, "ej12_fig4_demostracion.png")


if __name__ == "__main__":
    fig_instancia()
    fig_potencial()
    fig_densidad()
    fig_demostracion()
