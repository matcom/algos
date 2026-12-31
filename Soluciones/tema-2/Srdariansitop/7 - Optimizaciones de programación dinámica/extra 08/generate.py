"""Ejercicio 8 (tema 2, clase 7): envolvente de rectas (convex hull trick).

D(0) = 0,  D(i) = min_{j < i} (D(j) + b_j a_i)  para i = 1..n,
con b_0 > b_1 > ... (pendientes decrecientes) y a_1 <= a_2 <= ... (consultas crecientes).

- `envolvente` guarda las rectas y = b_j x + D(j) en una cola doble: entran por atrás, salen
  por atrás si quedan inútiles y por delante si ya no pueden ganar en consultas futuras.
- Se prueba contra la DP cuadrática y se cuentan las operaciones.
- Se comprueba, en cada salida, que la recta no vuelve a ser estrictamente mínima en
  ninguna consulta futura.
"""
import builtins
import os
import random
from collections import deque

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

_SALIDA = []


def print(*a, **k):
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: azul = rectas guardadas, gris = rectas que ya salieron, verde = envolvente / recta
# que da el mínimo, rojo = recta que sale por atrás, naranja = recta que sale por delante.
AZUL, GRIS, VERDE, ROJO, NARANJA = "#2f6fdd", "#c3cad3", "#2e9e5b", "#d64545", "#e08a1e"


def dp_cuadratica(a, b):
    """a[1..n] (a[0] sin usar), b[0..n-1]."""
    n = len(a) - 1
    D = [0] * (n + 1)
    for i in range(1, n + 1):
        D[i] = min(D[j] + b[j] * a[i] for j in range(i))
    return D


def inutil(l1, l2, l3):
    """Con pendientes b1 > b2 > b3: l2 nunca es estrictamente menor que min(l1, l3)
    si la intersección de l1 y l3 está a la izquierda (o encima) de la de l1 y l2."""
    (b1, c1), (b2, c2), (b3, c3) = l1, l2, l3
    return (c3 - c1) * (b1 - b2) <= (c2 - c1) * (b1 - b3)


def envolvente(a, b, registro=None):
    """Devuelve D y el número de operaciones (entradas, salidas y comparaciones)."""
    n = len(a) - 1
    D = [0] * (n + 1)
    Q = deque()                              # rectas (pendiente, ordenada, j)
    ops = dict(entradas=0, salidas_atras=0, salidas_delante=0, consultas=0)
    for i in range(1, n + 1):
        nueva = (b[i - 1], D[i - 1], i - 1)          # la recta de j = i - 1
        descartada = False
        if Q and Q[-1][0] == nueva[0]:               # pendientes iguales
            if Q[-1][1] <= nueva[1]:
                descartada = True
            else:
                sale = Q.pop(); ops["salidas_atras"] += 1
                if registro is not None:
                    registro.append(("atrás", i, sale))
        if not descartada:
            while len(Q) >= 2 and inutil(Q[-2][:2], Q[-1][:2], nueva[:2]):
                sale = Q.pop(); ops["salidas_atras"] += 1
                if registro is not None:
                    registro.append(("atrás", i, sale))
            Q.append(nueva); ops["entradas"] += 1
        elif registro is not None:
            registro.append(("no entra", i, nueva))
        x = a[i]
        while len(Q) >= 2 and Q[1][0] * x + Q[1][1] <= Q[0][0] * x + Q[0][1]:
            sale = Q.popleft(); ops["salidas_delante"] += 1
            if registro is not None:
                registro.append(("delante", i, sale))
        ops["consultas"] += 1
        D[i] = Q[0][0] * x + Q[0][1]
        if registro is not None:
            registro.append(("consulta", i, Q[0], list(Q), D[i]))
    return D, ops


def instancia(n, rng, estricta=True, rango=50):
    if estricta:
        b = sorted(rng.sample(range(-rango * 4, rango * 4), n), reverse=True)
    else:
        b = sorted((rng.randint(-rango, rango) for _ in range(n)), reverse=True)
    a = [0] + sorted(rng.randint(-rango, rango) for _ in range(n))
    return a, b


def comprobar_salidas(a, b):
    """Para cada recta que salió (o no entró), y para cada consulta posterior a su salida,
    comprueba que la recta no es estrictamente menor que el mínimo de las rectas que siguen
    guardadas en ese momento (que es el valor que devuelve la consulta).
    Devuelve (comprobaciones hechas, comprobaciones que fallan)."""
    reg = []
    envolvente(a, b, reg)
    fuera = []
    hechas = malas = 0
    for ev in reg:
        if ev[0] in ("atrás", "delante", "no entra"):
            fuera.append(ev[2])
        elif ev[0] == "consulta":
            i, Q = ev[1], ev[3]
            x = a[i]
            minimo_guardadas = min(bq * x + cq for (bq, cq, _) in Q)
            for (bj, cj, _) in fuera:
                hechas += 1
                malas += bj * x + cj < minimo_guardadas
    return hechas, malas


# --- figuras -------------------------------------------------------------------------
EJ_A = [0, 1, 2, 4, 5]
EJ_B = [5, 3, 2, 0]


def fig1(D):
    """Las rectas del ejemplo, la envolvente y las consultas."""
    n = len(EJ_A) - 1
    xs = [x / 20 for x in range(0, 121)]
    fig, ax = plt.subplots(figsize=(7.5, 4.6))
    for j in range(n):
        ax.plot(xs, [EJ_B[j] * x + D[j] for x in xs], color=AZUL, alpha=.7, lw=1.3)
        ax.text(6.05, EJ_B[j] * 6 + D[j], f"L{j}: {EJ_B[j]}x + {D[j]}", fontsize=8, va="center")
    env = [min(EJ_B[j] * x + D[j] for j in range(n)) for x in xs]
    ax.plot(xs, env, color=VERDE, lw=3, alpha=.6, label="envolvente inferior (las 4 rectas)")
    for i in range(1, n + 1):
        ax.plot(EJ_A[i], D[i], "o", color=VERDE, ms=8, zorder=5)
        ax.annotate(f"D({i}) = {D[i]}", (EJ_A[i], D[i]), xytext=(-6, 10), textcoords="offset points",
                    fontsize=8, ha="right")
    ax.set_xlim(0, 7.3); ax.set_ylim(0, 36)
    ax.set_xlabel("x"); ax.set_ylabel("y")
    ax.legend(fontsize=8, loc="upper left")
    ax.set_title("Ejemplo: a = (1, 2, 4, 5), b = (5, 3, 2, 0). Cada consulta es el mínimo en x = a_i,\n"
                 "pero solo sobre las rectas j < i (L3 no existe todavía al consultar i = 3)", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_rectas_ejemplo.png"), dpi=130)
    plt.close(fig)


def fig2(D, reg):
    """GIF: un fotograma por evento de la cola."""
    n = len(EJ_A) - 1
    xs = [x / 20 for x in range(0, 121)]
    eventos = [e for e in reg]
    fig, (ax, axt) = plt.subplots(1, 2, figsize=(10.5, 4.6), gridspec_kw=dict(width_ratios=[1.4, 1]))

    def cuadro(t):
        ax.clear(); axt.clear(); axt.axis("off")
        ev = eventos[t]
        i = ev[1]
        # estado de la cola después del evento: reconstruido re-ejecutando hasta t
        Q = []
        salidas = set()
        for e in eventos[:t + 1]:
            if e[0] == "consulta":
                Q = [l[2] for l in e[3]]
            elif e[0] in ("atrás", "delante"):
                salidas.add(e[2][2])
        existentes = list(range(i))
        vivas = [j for j in existentes if j not in salidas]
        for j in existentes:
            col = GRIS
            if j in vivas:
                col = AZUL
            if ev[0] in ("atrás", "delante") and ev[2][2] == j:
                col = ROJO if ev[0] == "atrás" else NARANJA
            ax.plot(xs, [EJ_B[j] * x + D[j] for x in xs], color=col,
                    lw=2.2 if col in (ROJO, NARANJA) else 1.4)
            ax.text(6.05, EJ_B[j] * 6 + D[j], f"L{j}", fontsize=8, va="center", color=col)
        ax.axvline(EJ_A[i], color="#999", ls=":", lw=1)
        if ev[0] == "consulta":
            ax.plot(EJ_A[i], ev[4], "o", color=VERDE, ms=9, zorder=5)
        ax.set_xlim(0, 7); ax.set_ylim(0, 36)
        ax.set_title(f"i = {i}, consulta en x = a_{i} = {EJ_A[i]}", fontsize=9.5)
        if ev[0] == "consulta":
            txt = (f"consulta x = {EJ_A[i]}:\nla primera de la cola es L{ev[2][2]}\n"
                   f"D({i}) = {ev[4]}\n\ncola: " + " ".join(f"L{l[2]}" for l in ev[3]))
        elif ev[0] == "atrás":
            txt = (f"entra L{i - 1}; sale por atrás L{ev[2][2]}:\n"
                   "queda debajo de sus dos vecinas\nen todo x (inútil para siempre)")
        else:
            txt = (f"sale por delante L{ev[2][2]}:\nla siguiente ya es ≤ en x = {EJ_A[i]}\n"
                   "y tiene menor pendiente: lo seguirá\nsiendo en toda consulta futura")
        axt.text(0, .9, txt, va="top", fontsize=10.5)
        return []

    anim = FuncAnimation(fig, cuadro, frames=len(eventos), interval=1600)
    anim.save(os.path.join(OUT, "fig2_traza_cola.gif"), writer=PillowWriter(fps=.7))
    plt.close(fig)


def fig3():
    """Las dos razones por las que una recta sale."""
    fig, axs = plt.subplots(1, 2, figsize=(10.5, 4))
    xs = [x / 20 for x in range(-20, 161)]
    ax = axs[0]
    l1, l2, l3 = (3, 5), (2, 10), (0, 17)          # L1, L2, L3 del ejemplo
    for (bb, cc), col, nom in ((l1, AZUL, "l1"), (l2, ROJO, "l2"), (l3, AZUL, "l3")):
        ax.plot(xs, [bb * x + cc for x in xs], color=col, lw=2, label=f"{nom}: {bb}x + {cc}")
    ax.plot(xs, [min(l1[0] * x + l1[1], l3[0] * x + l3[1]) for x in xs], color=VERDE, lw=4, alpha=.35,
            label="min(l1, l3)")
    ax.axvline(4, color="#999", ls=":"); ax.text(4.05, 2, "x13 = 4", fontsize=8)
    ax.axvline(5, color="#999", ls=":"); ax.text(5.05, 6, "x12 = 5", fontsize=8)
    ax.set_xlim(-1, 8); ax.set_ylim(0, 35)
    ax.legend(fontsize=8, loc="upper left")
    ax.set_title("Salida por atrás: x13 ≤ x12, y l2 queda\npor encima de min(l1, l3) en todo x", fontsize=9.5)
    ax = axs[1]
    l0, l1b = (5, 0), (3, 5)
    for (bb, cc), col, nom in ((l0, NARANJA, "l0"), (l1b, AZUL, "l1")):
        ax.plot(xs, [bb * x + cc for x in xs], color=col, lw=2, label=f"{nom}: {bb}x + {cc}")
    ax.axvspan(4, 8, color=VERDE, alpha=.08)
    ax.axvline(4, color="#999", ls=":"); ax.text(4.05, 2, "consulta x = 4", fontsize=8)
    ax.text(5.6, 31, "consultas futuras\n(x ≥ 4): l1 ≤ l0", fontsize=8, ha="center")
    ax.set_xlim(-1, 8); ax.set_ylim(0, 35)
    ax.legend(fontsize=8, loc="upper left")
    ax.set_title("Salida por delante: l1 ≤ l0 en x = 4 y l1 tiene menor\npendiente: "
                 "su ventaja sobre l0 crece con x", fontsize=9.5)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_por_que_no_vuelve.png"), dpi=130)
    plt.close(fig)


def fig4(med):
    ns = [m[0] for m in med]
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(ns, [m[1] for m in med], "o-", color=ROJO, label="DP cuadrática: n(n+1)/2 evaluaciones")
    ax.plot(ns, [m[2] for m in med], "o-", color=AZUL, label="envolvente: entradas + salidas + consultas")
    ax.plot(ns, [3 * n for n in ns], "--", color=GRIS, label="3n")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel("n"); ax.set_ylabel("operaciones")
    ax.legend(fontsize=8)
    ax.set_title("Cada recta entra una vez y sale a lo sumo una: O(n)", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig4_operaciones.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    reg = []
    D, ops = envolvente(EJ_A, EJ_B, reg)
    print("ejemplo a =", EJ_A[1:], " b =", EJ_B)
    for ev in reg:
        if ev[0] == "consulta":
            print(f"  i={ev[1]}: consulta x={EJ_A[ev[1]]}, gana L{ev[2][2]}, D({ev[1]}) = {ev[4]}, "
                  f"cola {[f'L{l[2]}' for l in ev[3]]}")
        else:
            print(f"  i={ev[1]}: sale por {ev[0]} L{ev[2][2]} = {ev[2][0]}x + {ev[2][1]}")
    print("  DP cuadrática:", dp_cuadratica(EJ_A, EJ_B), " envolvente:", D)
    for i in range(1, len(EJ_A)):
        print(f"  D({i}) candidatos:", [D[j] + EJ_B[j] * EJ_A[i] for j in range(i)])

    rng = random.Random(12)
    ok = tot = malas = hechas = 0
    for estricta in (True, False):
        for _ in range(2000):
            n = rng.randint(1, 25)
            a, b = instancia(n, rng, estricta)
            tot += 1
            ok += envolvente(a, b)[0] == dp_cuadratica(a, b)
            h, m_ = comprobar_salidas(a, b)
            hechas += h
            malas += m_
    print(f"envolvente = DP cuadrática en {ok} de {tot} instancias "
          f"(la mitad con pendientes iguales permitidas, valores negativos incluidos)")
    print(f"comprobaciones (recta que salió, consulta posterior): {hechas}; en {malas} la recta que salió "
          f"habría sido estrictamente menor que todas las guardadas")

    med = []
    for n in (10, 100, 1000, 10000, 100000):
        a, b = instancia(n, rng, True, rango=10 ** 6)
        D, ops = envolvente(a, b)
        if n <= 1000:
            assert D == dp_cuadratica(a, b)
        total = ops["entradas"] + ops["salidas_atras"] + ops["salidas_delante"] + ops["consultas"]
        med.append((n, n * (n + 1) // 2, total))
        print(f"n={n:6d}: entradas {ops['entradas']}, salidas atrás {ops['salidas_atras']}, "
              f"delante {ops['salidas_delante']}, consultas {ops['consultas']}; total {total} "
              f"(<= 3n = {3 * n});  cuadrática {n * (n + 1) // 2}")

    fig1(dp_cuadratica(EJ_A, EJ_B)); fig2(dp_cuadratica(EJ_A, EJ_B), reg); fig3(); fig4(med)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
