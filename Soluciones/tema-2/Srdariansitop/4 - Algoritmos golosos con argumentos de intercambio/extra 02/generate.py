"""Ejercicio 2 (tema 2, clase 4): la menor holgura y la más corta primero con dos tareas.

(a) Busca exhaustivamente la instancia de dos tareas más chica (en max(t, d)) donde la
    menor holgura no es óptima, y muestra la del texto.
(b) Recorre todas las instancias de dos tareas con t, d en 1..V y comprueba que la más
    corta primero y la menor holgura nunca fallan a la vez, con cualquier desempate.
    Con tres tareas sí pueden fallar a la vez: se busca un ejemplo.
"""
import builtins
import itertools
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

_SALIDA = []


def print(*a, **k):                      # imprime y guarda en salida.txt
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: azul = a tiempo, rojo = con retraso / falla, verde = óptimo,
# naranja = falla solo la menor holgura, morado = falla solo la más corta, gris = plazo.
AZUL, ROJO, VERDE, NARANJA, MORADO, GRIS = ("#2f6fdd", "#d64545", "#2e9e5b", "#e08a1e",
                                            "#7d4cc2", "#7b8794")


def detalle(orden, t, d):
    fin, finales, retrasos = 0, {}, {}
    for i in orden:
        fin += t[i]
        finales[i] = fin
        retrasos[i] = max(0, fin - d[i])
    return finales, retrasos


def retraso(orden, t, d):
    return max(detalle(orden, t, d)[1].values())


def optimo(t, d):
    return min(retraso(p, t, d) for p in itertools.permutations(range(len(t))))


def ordenes_de(clave, n):
    """Todos los órdenes que la regla puede devolver (uno por cada desempate)."""
    return [list(p) for p in itertools.permutations(range(n))
            if all(clave(p[q]) <= clave(p[q + 1]) for q in range(n - 1))]


def falla(clave, t, d):
    """True si algún desempate de la regla da un orden no óptimo."""
    o = optimo(t, d)
    return any(retraso(p, t, d) > o for p in ordenes_de(clave, len(t)))


# (a) ------------------------------------------------------------------------
T_A, D_A = [1, 10], [2, 10]


def busca_a(V=6):
    for m in range(1, V + 1):
        for t1, t2, d1, d2 in itertools.product(range(1, m + 1), repeat=4):
            t, d = [t1, t2], [d1, d2]
            if t1 == t2 or d1 - t1 == d2 - t2 or max(t + d) != m:
                continue
            if falla(lambda i: d[i] - t[i], t, d):
                return t, d
    return None


# (b) ------------------------------------------------------------------------
def barrido_b(V=12):
    total = sin_empates = solo_spt = solo_hol = ambas = 0
    ambas_con_empates = 0
    ej_spt = ej_hol = None
    for t1, t2, d1, d2 in itertools.product(range(1, V + 1), repeat=4):
        t, d = [t1, t2], [d1, d2]
        fs = falla(lambda i: t[i], t, d)
        fh = falla(lambda i: d[i] - t[i], t, d)
        total += 1
        ambas_con_empates += fs and fh
        if t1 == t2 or d1 - t1 == d2 - t2:
            continue
        sin_empates += 1
        if fs and fh:
            ambas += 1
        elif fs:
            solo_spt += 1
            ej_spt = ej_spt or (t, d)
        elif fh:
            solo_hol += 1
            ej_hol = ej_hol or (t, d)
    return dict(total=total, sin_empates=sin_empates, solo_spt=solo_spt,
                solo_hol=solo_hol, ambas=ambas, ambas_con_empates=ambas_con_empates,
                ej_spt=ej_spt, ej_hol=ej_hol)


def busca_tres(V=6):
    for m in range(1, V + 1):
        for vals in itertools.product(range(1, m + 1), repeat=6):
            t, d = list(vals[:3]), list(vals[3:])
            if max(vals) != m or len(set(t)) < 3 or len({d[i] - t[i] for i in range(3)}) < 3:
                continue
            if falla(lambda i: t[i], t, d) and falla(lambda i: d[i] - t[i], t, d):
                return t, d
    return None


# Figuras ----------------------------------------------------------------------
def gantt(ax, orden, t, d, titulo):
    fin, ret = detalle(orden, t, d)
    for fila, i in enumerate(orden):
        y = len(orden) - 1 - fila
        ax.barh(y, t[i], left=fin[i] - t[i], color=ROJO if ret[i] else AZUL)
        ax.text(fin[i] - t[i] / 2, y, f"{i+1}", color="white", ha="center", va="center",
                weight="bold")
        ax.plot([d[i]] * 2, [y - .42, y + .42], color=GRIS, lw=2.5)
        ax.text(max(fin.values()) + .6, y, f"t={t[i]}, d={d[i]}, holgura={d[i]-t[i]}, "
                f"f={fin[i]}, ℓ={ret[i]}", va="center", fontsize=9)
    ax.set_xlim(0, max(fin.values()) + 11)
    ax.set_yticks([])
    ax.set_title(f"{titulo}:  L = {retraso(orden, t, d)}", fontsize=10)
    ax.grid(axis="x", alpha=.25)


def fig1(t3, d3):
    fig, axs = plt.subplots(2, 2, figsize=(13, 5.4))
    hol = sorted(range(2), key=lambda i: D_A[i] - T_A[i])
    gantt(axs[0][0], hol, T_A, D_A, "(a) Menor holgura: la tarea 2 primero")
    gantt(axs[0][1], [0, 1], T_A, D_A, "(a) Óptimo: la tarea 1 primero")
    spt3 = sorted(range(3), key=lambda i: t3[i])
    hol3 = sorted(range(3), key=lambda i: d3[i] - t3[i])
    gantt(axs[1][0], spt3, t3, d3, "Tres tareas, más corta primero")
    gantt(axs[1][1], hol3, t3, d3, f"Tres tareas, menor holgura (óptimo {optimo(t3, d3)})")
    fig.suptitle("Arriba, la instancia de (a). Abajo, con tres tareas las dos reglas "
                 "sí pueden fallar a la vez", fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_instancias.png"), dpi=130)
    plt.close(fig)


def fig2(V=12):
    """Mapa de t2, d2 con la tarea 1 fija: dónde falla cada regla."""
    t1, d1 = 3, 6
    fig, ax = plt.subplots(figsize=(7.5, 6))
    for t2 in range(1, V + 1):
        for d2 in range(1, 2 * V + 1):
            t, d = [t1, t2], [d1, d2]
            fs = falla(lambda i: t[i], t, d)
            fh = falla(lambda i: d[i] - t[i], t, d)
            empate = t1 == t2 or d1 - t1 == d2 - t2
            c = ROJO if fs and fh else MORADO if fs else NARANJA if fh else "#e9edf2"
            ax.add_patch(plt.Rectangle((t2 - .5, d2 - .5), 1, 1, color=c,
                                       alpha=.35 if empate else 1))
    ax.set_xlim(.5, V + .5)
    ax.set_ylim(.5, 2 * V + .5)
    ax.set_xlabel("duración t₂ de la tarea 2")
    ax.set_ylabel("plazo d₂ de la tarea 2")
    ax.set_title("Tarea 1 fija (t₁ = 3, d₁ = 6). Morado: falla solo la más corta;\n"
                 "naranja: falla solo la menor holgura; rojo (no aparece): fallan las dos",
                 fontsize=10)
    ax.text(V - .3, 2 * V - .5, "celdas pálidas: empate\nen t o en la holgura",
            ha="right", va="top", fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_mapa_de_fallos.png"), dpi=130)
    plt.close(fig)


def fig3():
    fig, ax = plt.subplots(figsize=(14, 3.6))
    ax.axis("off")
    pasos = [
        "Las dos fallan\n⇒ eligen el mismo\norden (a, b), que\nno es óptimo",
        "Más corta primero\neligió a:\nt_a ≤ t_b",
        "Menor holgura\neligió a:\nd_a − t_a ≤ d_b − t_b",
        "Despejando d_a:\nd_a ≤ d_b + (t_a − t_b)\n≤ d_b",
        "(a, b) no tiene\ninversiones ⇒\nL(a, b) ≤ L(b, a)\n¡contradicción!",
    ]
    colores = [ROJO, MORADO, NARANJA, AZUL, VERDE]
    for k, (p, c) in enumerate(zip(pasos, colores)):
        x = .02 + k * .197
        ax.add_patch(FancyBboxPatch((x, .15), .17, .7, boxstyle="round,pad=0.01",
                                    fc=c, alpha=.15, ec=c, lw=2, transform=ax.transAxes))
        ax.text(x + .085, .5, p, ha="center", va="center", fontsize=9.5,
                transform=ax.transAxes)
        if k < 4:
            ax.annotate("", xy=(x + .195, .5), xytext=(x + .172, .5),
                        xycoords="axes fraction",
                        arrowprops=dict(arrowstyle="-|>", color="#333", lw=1.5))
    ax.set_title("(b) Por qué no pueden fallar a la vez con dos tareas", fontsize=11)
    fig.savefig(os.path.join(OUT, "fig3_demostracion_b.png"), dpi=130, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    hol = sorted(range(2), key=lambda i: D_A[i] - T_A[i])
    print("(a) t =", T_A, " d =", D_A, " holguras =", [D_A[i] - T_A[i] for i in range(2)])
    print("    menor holgura: orden", [i + 1 for i in hol], " L =", retraso(hol, T_A, D_A))
    print("    orden 1, 2: L =", retraso([0, 1], T_A, D_A), "  óptimo =", optimo(T_A, D_A))
    print("    instancia más chica (max de t y d mínimo):", busca_a())
    V = 12
    r = barrido_b(V)
    print(f"(b) instancias de dos tareas con t, d en 1..{V}: {r['total']}, "
          f"sin empates: {r['sin_empates']}")
    print("    falla solo la más corta:", r["solo_spt"], " ej.", r["ej_spt"])
    print("    falla solo la menor holgura:", r["solo_hol"], " ej.", r["ej_hol"])
    print("    fallan las dos:", r["ambas"])
    print("    fallan las dos contando también instancias con empates:", r["ambas_con_empates"])
    t3, d3 = busca_tres()
    print("tres tareas donde fallan las dos: t =", t3, " d =", d3,
          " más corta L =", retraso(sorted(range(3), key=lambda i: t3[i]), t3, d3),
          " menor holgura L =", retraso(sorted(range(3), key=lambda i: d3[i] - t3[i]), t3, d3),
          " óptimo =", optimo(t3, d3))
    fig1(t3, d3); fig2(); fig3()
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
