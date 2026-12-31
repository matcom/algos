"""Ejercicio 5 (tema 2, clase 5): traza del goloso de tareas unitarias con plazos.

d = (2, 2, 1, 4, 3, 4, 2), w = (60, 50, 45, 40, 35, 30, 25). Usa `goloso`, `cabe`,
`tareas`, `penalizacion_minima`, `cabe_atajo`, `tareas_atajo` y `penalizacion_real` del
capítulo (§8 y §9), y registra en cada paso los conteos N_t y qué t se viola.
"""
import builtins
import itertools
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

_SALIDA = []


def print(*a, **k):                      # imprime y guarda en salida.txt
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: verde = aceptada / a tiempo, rojo = rechazada / tarde, azul = N_t,
# gris = la cota t, naranja = la tarea examinada.
VERDE, ROJO, AZUL, GRIS, NARANJA = "#2e9e5b", "#d64545", "#2f6fdd", "#7b8794", "#e08a1e"

D = [2, 2, 1, 4, 3, 4, 2]
W = [60, 50, 45, 40, 35, 30, 25]
N = len(D)


# --- código del capítulo (§1, §8, §9) ---------------------------------------------
def goloso(E, w, independiente):
    S = []
    for e in sorted(E, key=lambda e: -w[e]):
        if independiente(S + [e]):
            S.append(e)
    return S


def cabe(S, d):
    n = len(d)
    cuenta = [0] * (n + 1)
    for i in S:
        cuenta[d[i]] += 1
    acumulado = 0
    for t in range(1, n + 1):
        acumulado += cuenta[t]
        if acumulado > t:
            return False
    return True


def tareas(d, w):
    E = list(range(len(d)))
    A = goloso(E, dict(enumerate(w)), lambda S: cabe(S, d))
    orden = sorted(A, key=lambda i: d[i])
    return orden, [i for i in E if i not in A]


def penalizacion_minima(d, w):
    return min(sum(w[i] for p, i in enumerate(orden) if p + 1 > d[i])
               for orden in itertools.permutations(range(len(d))))


def cabe_atajo(S, d, x):
    return sum(1 for i in S if d[i] <= d[x]) + 1 <= d[x]


def tareas_atajo(d, w):
    A = []
    for x in sorted(range(len(d)), key=lambda i: -w[i]):
        if cabe_atajo(A, d, x):
            A.append(x)
    return A


def penalizacion_real(A, d, w):
    orden = sorted(A, key=lambda i: d[i])
    tarde = sum(w[i] for p, i in enumerate(orden) if p + 1 > d[i])
    return tarde + sum(w[i] for i in range(len(d)) if i not in A)


# --- la traza -------------------------------------------------------------------------
def conteos(S, d):
    return [sum(1 for i in S if d[i] <= t) for t in range(1, len(d) + 1)]


def traza():
    A, pasos = [], []
    for x in sorted(range(N), key=lambda i: -W[i]):
        cand = conteos(A + [x], D)
        violados = [t + 1 for t in range(N) if cand[t] > t + 1]
        entra = not violados
        assert entra == cabe(A + [x], D)
        pasos.append((x, entra, cand, violados, list(A)))
        if entra:
            A.append(x)
    return A, pasos


def traza_atajo():
    A, pasos = [], []
    for x in sorted(range(N), key=lambda i: -W[i]):
        c = sum(1 for i in A if D[i] <= D[x]) + 1
        entra = c <= D[x]
        pasos.append((x, entra, c))
        if entra:
            A.append(x)
    assert A == tareas_atajo(D, W)
    return A, pasos


# --- figuras -------------------------------------------------------------------------
def fig1(pasos):
    fig, axs = plt.subplots(1, 2, figsize=(12, 4.4), gridspec_kw={"width_ratios": [1.2, 1]})

    def cuadro(q):
        q = min(q, len(pasos) - 1)
        x, entra, cand, violados, A = pasos[q]
        ax = axs[0]
        ax.clear()
        ts = list(range(1, N + 1))
        ax.bar(ts, cand, color=[ROJO if t in violados else AZUL for t in ts], alpha=.85,
               label="N_t con la tarea nueva")
        ax.plot([.5] + ts + [N + .5], [.5] + ts + [N + .5], color=GRIS, lw=2, ls="--",
                label="cota N_t ≤ t")
        for t, c in zip(ts, cand):
            ax.text(t, c + .1, str(c), ha="center", fontsize=9)
        ax.set_xticks(ts)
        ax.set_ylim(0, N + 1)
        ax.set_xlabel("t")
        ax.set_ylabel("tareas con plazo ≤ t")
        ax.legend(loc="upper left", fontsize=8)
        veredicto = ("entra" if entra else
                     "se rechaza: " + ", ".join(f"N_{t} = {cand[t-1]} > {t}" for t in violados))
        ax.set_title(f"Tarea {x+1} (d = {D[x]}, w = {W[x]}): {veredicto}", fontsize=10,
                     color=VERDE if entra else ROJO)
        ax2 = axs[1]
        ax2.clear()
        ax2.axis("off")
        ax2.set_xlim(0, 4)
        ax2.set_ylim(-.5, N + .5)
        for k, (y, e, _, v, _) in enumerate(pasos[:q + 1]):
            fila = N - 1 - k
            ax2.text(.1, fila, f"tarea {y+1}  d={D[y]}  w={W[y]}", fontsize=10,
                     color=NARANJA if k == q else "#222", va="center")
            ax2.text(2.6, fila, "entra" if e else f"rechazo (N_{v[0]})", fontsize=10,
                     color=VERDE if e else ROJO, va="center")
        aceptadas = [y for y, e, _, _, _ in pasos[:q + 1] if e]
        ax2.set_title(f"aceptadas: {[y + 1 for y in aceptadas]}", fontsize=10)
        fig.tight_layout()

    anim = FuncAnimation(fig, cuadro, frames=list(range(len(pasos))) + [len(pasos) - 1] * 2,
                         interval=1300)
    anim.save(os.path.join(OUT, "fig1_traza_goloso.gif"), writer=PillowWriter(fps=.8))
    plt.close(fig)


def horario(ax, A, titulo):
    orden = sorted(A, key=lambda i: D[i])
    resto = [i for i in range(N) if i not in A]
    for p, i in enumerate(orden + resto):
        tarde = p + 1 > D[i]
        ax.barh(0, 1, left=p, color=ROJO if tarde else VERDE, edgecolor="white",
                alpha=1 if i in A else .45)
        ax.text(p + .5, 0, f"{i+1}", color="white", ha="center", va="center", weight="bold")
        ax.text(p + .5, -.55, f"d={D[i]}", ha="center", fontsize=8)
        ax.text(p + .5, .5, f"w={W[i]}", ha="center", fontsize=8)
    ax.axvline(len(A), color="#333", lw=1.5, ls=":")
    ax.set_xlim(0, N)
    ax.set_ylim(-.9, .9)
    ax.set_yticks([])
    ax.set_xticks(range(N + 1))
    ax.set_title(titulo, fontsize=10)


def fig2(A):
    fig, ax = plt.subplots(figsize=(9, 2.2))
    horario(ax, A, f"Horario del goloso: las elegidas por plazo, después las rechazadas "
                   f"(pálidas). Penalización {penalizacion_real(A, D, W)}")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_horario_final.png"), dpi=130)
    plt.close(fig)


def fig3(A, B):
    fig, axs = plt.subplots(2, 1, figsize=(9, 4.2))
    horario(axs[0], A, f"Goloso con `cabe`: elige {[i+1 for i in sorted(A)]}, "
                       f"paga {penalizacion_real(A, D, W)}")
    horario(axs[1], B, f"Atajo de la §9: elige {[i+1 for i in sorted(B)]}, "
                       f"paga {penalizacion_real(B, D, W)} (la tarea 2 llega tarde)")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_atajo.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    A, pasos = traza()
    print("tareas en orden de penalización decreciente:", [i + 1 for i in range(N)])
    for x, entra, cand, violados, antes in pasos:
        det = "entra" if entra else ("se rechaza: " + ", ".join(
            f"N_{t} = {cand[t-1]} > {t}" for t in violados))
        print(f"  tarea {x+1} (d={D[x]}, w={W[x]}): N_1..N_7 con ella = {cand}  →  {det}")
    orden, rech = tareas(D, W)
    print("aceptadas:", [i + 1 for i in sorted(A)], " horario por plazo:",
          [i + 1 for i in orden], " rechazadas:", [i + 1 for i in rech])
    print("instantes de terminación:", {i + 1: p + 1 for p, i in enumerate(orden)})
    print("penalización:", sum(W[i] for i in rech), "  fuerza bruta:",
          penalizacion_minima(D, W))
    print("penalización aceptada:", sum(W[i] for i in A), "  órdenes probados:",
          len(list(itertools.permutations(range(N)))))
    B, pasos_b = traza_atajo()
    for x, entra, c in pasos_b:
        print(f"  atajo, tarea {x+1} (d={D[x]}): elegidas con plazo ≤ {D[x]} más ella = {c}"
              f" {'≤' if entra else '>'} {D[x]}  →  {'entra' if entra else 'rechazo'}")
    ob = sorted(B, key=lambda i: D[i])
    print("atajo elige:", [i + 1 for i in sorted(B)], " orden por plazo:", [i + 1 for i in ob],
          " tarde dentro de las elegidas:", [i + 1 for p, i in enumerate(ob) if p + 1 > D[i]],
          " paga:", penalizacion_real(B, D, W), " ¿cabe?", cabe(B, D))
    print("lo que el atajo cree pagar (solo rechazadas):",
          sum(W[i] for i in range(N) if i not in B))
    fig1(pasos); fig2(A); fig3(A, B)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
