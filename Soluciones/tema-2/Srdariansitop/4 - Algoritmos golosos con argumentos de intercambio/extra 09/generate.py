"""Ejercicio 9 (tema 2, clase 4): tareas con instantes de liberación r_i.

La regla: cada vez que la máquina queda libre, atender entre las liberadas la de plazo
más cercano (si no hay ninguna liberada, esperar a la próxima liberación). Se compara
con el óptimo (para un orden fijo lo mejor es empezar cada tarea lo antes posible, así
que el óptimo es el mínimo sobre los n! órdenes) y se muestran instancias donde dejan
de valer el Lema 3 y el Lema 1 del capítulo, mientras que el Lema 2 sigue valiendo.
"""
import builtins
import itertools
import os
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

_SALIDA = []


def print(*a, **k):                      # imprime y guarda en salida.txt
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: azul = a tiempo, rojo = con retraso, gris = plazo, verde punteado = liberación,
# amarillo = máquina ociosa.
AZUL, ROJO, GRIS, VERDE, AMARILLO = "#2f6fdd", "#d64545", "#7b8794", "#2e9e5b", "#f2c14e"


def horario_de_orden(orden, t, r):
    """Cada tarea, en el orden dado, empieza lo antes posible: max(liberación, reloj)."""
    s, reloj = {}, 0
    for i in orden:
        s[i] = max(reloj, r[i])
        reloj = s[i] + t[i]
    return s


def L_de(s, t, d):
    return max(max(0, s[i] + t[i] - d[i]) for i in s)


def regla(t, d, r):
    """Cada vez que la máquina queda libre: la liberada de plazo más cercano."""
    n, hecho, s, reloj, orden = len(t), set(), {}, 0, []
    while len(hecho) < n:
        libres = [i for i in range(n) if i not in hecho and r[i] <= reloj]
        if not libres:
            reloj = min(r[i] for i in range(n) if i not in hecho)
            continue
        i = min(libres, key=lambda i: (d[i], i))
        s[i] = reloj
        reloj += t[i]
        hecho.add(i)
        orden.append(i)
    return s, orden


def optimo(t, d, r):
    mejor = None
    for orden in itertools.permutations(range(len(t))):
        s = horario_de_orden(orden, t, r)
        v = L_de(s, t, d)
        if mejor is None or v < mejor[0]:
            mejor = (v, list(orden), s)
    return mejor


def edd_con_espera(t, d, r):
    """El orden del plazo más cercano, ignorando las liberaciones, con esperas."""
    orden = sorted(range(len(t)), key=lambda i: (d[i], i))
    return horario_de_orden(orden, t, r), orden


# Instancia (a): la regla no es óptima
TA, DA, RA = [4, 1], [10, 2], [0, 1]
# Lema 3: intercambiar dos vecinas invertidas sube L
T3, D3, R3 = [3, 1], [4, 3], [0, 3]
# Lema 1: dos órdenes sin inversiones (mismo plazo) con distinto L
T1, D1, R1 = [1, 1], [4, 4], [0, 3]


def experimento(N=3000, semilla=0):
    rng = random.Random(semilla)
    malas = malas_edd = lema3_falla = lema3_casos = 0
    for _ in range(N):
        n = rng.randint(2, 6)
        t = [rng.randint(1, 6) for _ in range(n)]
        d = [rng.randint(1, 25) for _ in range(n)]
        r = [rng.randint(0, 10) for _ in range(n)]
        o = optimo(t, d, r)[0]
        malas += L_de(regla(t, d, r)[0], t, d) > o
        malas_edd += L_de(edd_con_espera(t, d, r)[0], t, d) > o
        # Lema 3: en un orden al azar, cambiar la primera vecina invertida
        orden = rng.sample(range(n), n)
        for p in range(n - 1):
            i, j = orden[p], orden[p + 1]
            if d[i] > d[j]:
                nuevo = orden[:p] + [j, i] + orden[p + 2:]
                lema3_casos += 1
                lema3_falla += (L_de(horario_de_orden(nuevo, t, r), t, d) >
                                L_de(horario_de_orden(orden, t, r), t, d))
                break
    return N, malas, malas_edd, lema3_casos, lema3_falla


# Figuras -----------------------------------------------------------------------
def gantt(ax, s, t, d, r, titulo, xmax):
    ax.clear()
    n = len(t)
    orden = sorted(s, key=lambda i: s[i])
    reloj = 0
    for i in orden:
        if s[i] > reloj:
            ax.axvspan(reloj, s[i], color=AMARILLO, alpha=.35, lw=0)
        reloj = s[i] + t[i]
    for i in range(n):
        y = n - 1 - i
        late = s[i] + t[i] > d[i]
        ax.barh(y, t[i], left=s[i], color=ROJO if late else AZUL, height=.6)
        ax.text(s[i] + t[i] / 2, y, str(i + 1), color="white", ha="center", va="center",
                weight="bold")
        if d[i] <= xmax:
            ax.plot([d[i]] * 2, [y - .4, y + .4], color=GRIS, lw=2.5)
        ax.plot([r[i]] * 2, [y - .4, y + .4], color=VERDE, lw=2.5, ls=":")
    ax.set_yticks(range(n))
    ax.set_yticklabels([f"tarea {i+1}" for i in reversed(range(n))], fontsize=8)
    ax.set_xlim(0, xmax)
    ax.grid(axis="x", alpha=.25)
    ax.set_title(f"{titulo}:  L = {L_de(s, t, d)}", fontsize=10)


def fig1():
    fig, axs = plt.subplots(2, 1, figsize=(8.5, 3.8), sharex=True)
    gantt(axs[0], regla(TA, DA, RA)[0], TA, DA, RA, "La regla (en 0 solo está la tarea 1)", 7)
    gantt(axs[1], optimo(TA, DA, RA)[2], TA, DA, RA, "Óptimo: esperar a la tarea 2", 7)
    axs[1].set_xlabel("tiempo  (verde punteado = liberación, gris = plazo; amarillo = ociosa)")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_la_regla_falla.png"), dpi=130)
    plt.close(fig)


def fig2():
    fig, axs = plt.subplots(2, 2, figsize=(12, 3.8), sharex=True)
    gantt(axs[0][0], horario_de_orden([0, 1], T3, R3), T3, D3, R3, "Lema 3: orden 1, 2 "
          "(invertidas: d₁ = 4 > d₂ = 3)", 8)
    gantt(axs[1][0], horario_de_orden([1, 0], T3, R3), T3, D3, R3, "después de cambiarlas", 8)
    gantt(axs[0][1], horario_de_orden([0, 1], T1, R1), T1, D1, R1, "Lema 1: orden 1, 2 "
          "(mismo plazo)", 8)
    gantt(axs[1][1], horario_de_orden([1, 0], T1, R1), T1, D1, R1, "orden 2, 1, también "
          "sin inversiones", 8)
    fig.suptitle("Con liberaciones, la pareja ya no ocupa el mismo intervalo: el intercambio "
                 "y el desempate cambian L", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_lemas_que_fallan.png"), dpi=130)
    plt.close(fig)


def fig3(N=3000, semilla=0):
    """Diferencia L(regla) - L(óptimo) en instancias al azar (las mismas del experimento)."""
    rng = random.Random(semilla)
    dif, dif_edd = [], []
    for _ in range(N):
        n = rng.randint(2, 6)
        t = [rng.randint(1, 6) for _ in range(n)]
        d = [rng.randint(1, 25) for _ in range(n)]
        r = [rng.randint(0, 10) for _ in range(n)]
        o = optimo(t, d, r)[0]
        dif.append(L_de(regla(t, d, r)[0], t, d) - o)
        dif_edd.append(L_de(edd_con_espera(t, d, r)[0], t, d) - o)
        orden = rng.sample(range(n), n)          # mantiene la misma sucesión aleatoria
    fig, ax = plt.subplots(figsize=(8.5, 3.8))
    m = max(max(dif), max(dif_edd))
    bins = [x - .5 for x in range(m + 2)]
    ax.hist([dif, dif_edd], bins=bins, color=[AZUL, "#e08a1e"], log=True,
            label=["la regla del enunciado", "plazo más cercano con esperas"])
    ax.set_xlabel("L de la regla − L óptimo")
    ax.set_ylabel("instancias (escala log)")
    ax.set_title(f"{N} instancias al azar con liberaciones: la barra en 0 son los aciertos",
                 fontsize=10)
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_experimento.png"), dpi=130)
    plt.close(fig)
    return sum(x > 0 for x in dif), sum(x > 0 for x in dif_edd), max(dif)


if __name__ == "__main__":
    s, orden = regla(TA, DA, RA)
    v, o_orden, o_s = optimo(TA, DA, RA)
    print("(a) t =", TA, " d =", DA, " r =", RA)
    print("    regla: orden", [i + 1 for i in orden], " inicios", [s[i] for i in range(2)],
          " L =", L_de(s, TA, DA))
    print("    óptimo: orden", [i + 1 for i in o_orden], " inicios", [o_s[i] for i in range(2)],
          " L =", v)
    se, oe = edd_con_espera(T3, D3, R3)
    print("plazo más cercano con esperas, t =", T3, " d =", D3, " r =", R3, ": orden",
          [i + 1 for i in oe], " L =", L_de(se, T3, D3), "  óptimo L =", optimo(T3, D3, R3)[0])
    print("Lema 3: orden 1,2 L =", L_de(horario_de_orden([0, 1], T3, R3), T3, D3),
          "  cambiadas 2,1 L =", L_de(horario_de_orden([1, 0], T3, R3), T3, D3))
    print("Lema 1: orden 1,2 L =", L_de(horario_de_orden([0, 1], T1, R1), T1, D1),
          "  orden 2,1 L =", L_de(horario_de_orden([1, 0], T1, R1), T1, D1))
    N, m, me, c3, f3 = experimento()
    print(f"instancias al azar: {N}; la regla queda por encima del óptimo en {m}; "
          f"el plazo más cercano con esperas en {me}")
    print(f"Lema 3 en órdenes al azar: {c3} intercambios de vecinas invertidas, "
          f"{f3} subieron L")
    fig1(); fig2()
    print("figura 3: fallos de la regla, del plazo con esperas y mayor diferencia:", fig3())
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
