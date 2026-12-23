"""Genera las figuras de ejercicio-10.md y escribe las tablas de mediciones.  Uso:
    python ejercicio_10_figuras.py

  ejercicio-10-fig-modelo.png     el bipartito de (a) y el horario de la instancia de trabajo
  ejercicio-10-fig-criterio.png   N_t contra m·t en las tres consultas decisivas del goloso
  ejercicio-10-fig-costos.png     operaciones medidas de los tres oráculos
  ejercicio-10-mediciones.txt     las tablas con las que se dibuja la figura de costos
"""
from __future__ import annotations

import random
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle

import ejercicio_10 as E
from ejercicio_10 import D_TRABAJO as D, M_TRABAJO as M, W_TRABAJO as W

AQUI = Path(__file__).resolve().parent
OSCURO, ALARMA, CALIDO, VERDE, GRIS = "#1f3a5f", "#c0392b", "#e08e0b", "#2e8b57", "#8a8f98"
CLARO = "#e3e5e8"

plt.rcParams.update({
    "font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False,
    "axes.titleweight": "bold", "figure.dpi": 160, "savefig.dpi": 160,
})


# --------------------------------------------------------------------------- #
# Figura 1: el modelo bipartito y el horario
# --------------------------------------------------------------------------- #
def figura_modelo():
    A, R = E.tareas_multi(D, W, M)
    horario = E.horario_edf(A, D, M)
    T = 3
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 5.6), gridspec_kw={"width_ratios": [1.15, 1]})

    # --- izquierda: el grafo bipartito, tareas ordenadas por plazo ---
    orden = sorted(A, key=lambda i: (D[i], i))
    ytarea = {i: len(orden) - 1 - k for k, i in enumerate(orden)}
    slots = E.turnos(M, T)                                         # (j, t)
    yslot = {}
    for (j, t) in slots:
        yslot[(j, t)] = (T - t) * (M + 0.6) + (M - 1 - j) - 0.0
    top = max(yslot.values())
    esc = (len(orden) - 1) / top
    for k in yslot:
        yslot[k] *= esc
    for t in range(1, T + 1):                                      # franjas por instante
        ys = [yslot[(j, t)] for j in range(M)]
        ax1.add_patch(Rectangle((0.93, min(ys) - 0.28), 0.14, max(ys) - min(ys) + 0.56,
                                color=CLARO, zorder=0, lw=0))
        ax1.text(1.10, np.mean(ys), f"instante {t}", va="center", fontsize=9.5, color=GRIS)
    for i in A:
        for (j, t) in slots:
            if t <= D[i]:
                ax1.plot([0, 1], [ytarea[i], yslot[(j, t)]], color=GRIS, lw=0.8, alpha=0.38, zorder=1)
    for i in A:
        j, t = horario[i]
        ax1.plot([0, 1], [ytarea[i], yslot[(j, t)]], color=ALARMA, lw=2.6, zorder=3)
    for i in A:
        ax1.scatter([0], [ytarea[i]], s=420, color=OSCURO, zorder=4)
        ax1.text(0, ytarea[i], str(i + 1), color="white", ha="center", va="center", fontsize=10, fontweight="bold", zorder=5)
        ax1.text(-0.07, ytarea[i], f"plazo {D[i]}", ha="right", va="center", fontsize=9.5)
    for (j, t) in slots:
        ax1.scatter([1], [yslot[(j, t)]], s=300, color="white", edgecolor=OSCURO, lw=1.6, zorder=4)
        ax1.text(1, yslot[(j, t)], f"m{j + 1}", ha="center", va="center", fontsize=8.5, zorder=5)
    ax1.set_xlim(-0.55, 1.45)
    ax1.set_ylim(-0.6, len(orden) - 0.4)
    ax1.axis("off")
    ax1.set_title("(a) El bipartito: tareas → turnos (máquina, instante)", loc="left", fontsize=10.5)
    ax1.text(0.5, -0.55, "gris: aristas permitidas ($t \\leq d_i$);  rojo: el emparejamiento", ha="center",
             fontsize=9.3, color=GRIS)

    # --- derecha: el horario (máquina 1 arriba) ---
    paleta = {i: plt.cm.tab20(k) for k, i in enumerate(sorted(A))}
    fila = lambda j: M - 1 - j                                   # la máquina 1 va arriba
    for t in range(1, 5):
        for j in range(M):
            ax2.add_patch(Rectangle((t - 1, fila(j)), 1, 1, fill=False, edgecolor=GRIS, lw=0.8))
    for i in A:
        j, t = horario[i]
        ax2.add_patch(Rectangle((t - 1, fila(j)), 1, 1, facecolor=paleta[i], edgecolor="white", lw=2.5, alpha=0.95))
        ax2.text(t - 0.5, fila(j) + 0.58, str(i + 1), ha="center", va="center", fontsize=15, fontweight="bold", color="white")
        ax2.text(t - 0.5, fila(j) + 0.25, f"plazo {D[i]}", ha="center", va="center", fontsize=8.8, color="white")
    for k, i in enumerate(sorted(R)):
        ax2.add_patch(Rectangle((3, fila(k)), 1, 1, facecolor="white", edgecolor=ALARMA, hatch="////", lw=1.5, alpha=0.55))
        caja = dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor="none")
        ax2.text(3.5, fila(k) + 0.6, str(i + 1), ha="center", va="center", fontsize=15, fontweight="bold", color=ALARMA, bbox=caja)
        ax2.text(3.5, fila(k) + 0.27, f"paga {W[i]}", ha="center", va="center", fontsize=9, color=ALARMA, bbox=caja)
    ax2.axvline(3, color=OSCURO, lw=1.2, ls="--")
    ax2.set_xlim(-0.1, 4.1)
    ax2.set_ylim(-0.1, M + 0.1)
    ax2.set_xticks([0.5, 1.5, 2.5, 3.5])
    ax2.set_xticklabels(["1", "2", "3", "tarde"])
    ax2.set_yticks([0.5, 1.5])
    ax2.set_yticklabels(["máquina 2", "máquina 1"])
    ax2.spines["left"].set_visible(False)
    ax2.spines["bottom"].set_visible(False)
    ax2.tick_params(length=0)
    ax2.set_xlabel("instante en que termina la tarea")
    ax2.set_title("El horario del goloso: penalización 50", loc="left", fontsize=10.5)
    fig.tight_layout()
    fig.savefig(AQUI / "ejercicio-10-fig-modelo.png", bbox_inches="tight")
    plt.close(fig)


# --------------------------------------------------------------------------- #
# Figura 2: el criterio N_t <= m t en las consultas decisivas
# --------------------------------------------------------------------------- #
def figura_criterio():
    casos = [
        ("S final: cabe\n(con holgura 0 en $t = 2, 3$)", [0, 1, 2, 3, 5, 6], None),
        ("+ tarea 5 (plazo 1): no cabe\nel atajo mira solo $t = 1$", [0, 1, 2, 3, 4], 4),
        ("+ tarea 8 (plazo 3): no cabe\nse viola en $t = d_x = 3$", [0, 1, 2, 3, 5, 6, 7], 7),
    ]
    fig, ejes = plt.subplots(1, 3, figsize=(11.6, 3.9), sharey=True)
    ts = np.arange(1, 4)
    for ax, (titulo, S, x) in zip(ejes, casos):
        N = [sum(1 for i in S if D[i] <= t) for t in ts]
        colores = [ALARMA if n > M * t else OSCURO for n, t in zip(N, ts)]
        ax.bar(ts, N, width=0.55, color=colores, zorder=3)
        ax.step(np.r_[0.5, ts + 0.5], np.r_[M * 1, M * ts], where="pre", color=CALIDO, lw=2.2, zorder=4)
        ax.plot(ts, M * ts, "o", color=CALIDO, ms=7, zorder=5)
        for t, n in zip(ts, N):
            ax.text(t, n / 2, str(n), ha="center", va="center", fontsize=12, color="white", fontweight="bold", zorder=6)
        ax.set_xticks(ts)
        ax.set_xlabel("instante $t$")
        ax.set_title(titulo, loc="left", fontsize=10)
        ax.grid(axis="y", color=CLARO, lw=0.8, zorder=0)
        ax.set_ylim(0, 8.3)
        ax.set_xlim(0.4, 3.6)
    ejes[0].set_ylabel("tareas con plazo $\\leq t$")
    ejes[1].annotate("$N_1 = 2 \\leq 2$: el atajo\nlo acepta", xy=(1, 2.1), xytext=(0.45, 3.05), fontsize=9.3,
                     color=GRIS, arrowprops=dict(arrowstyle="->", color=GRIS))
    ejes[1].annotate("$N_2 = 5 > 4$", xy=(2, 5), xytext=(2.15, 6.9), fontsize=9.6, color=ALARMA,
                     arrowprops=dict(arrowstyle="->", color=ALARMA))
    ejes[2].annotate("$N_3 = 7 > 6$", xy=(3, 7), xytext=(1.9, 7.7), fontsize=9.6, color=ALARMA,
                     arrowprops=dict(arrowstyle="->", color=ALARMA))
    ejes[0].plot([], [], "o-", color=CALIDO, label="$m\\,t = 2t$")
    from matplotlib.patches import Patch
    manejadores, etiquetas = ejes[0].get_legend_handles_labels()
    ejes[0].legend(manejadores + [Patch(color=OSCURO)], etiquetas + ["$N_t(S)$"], loc="upper left", frameon=False, fontsize=9.5)
    fig.tight_layout()
    fig.savefig(AQUI / "ejercicio-10-fig-criterio.png", bbox_inches="tight")
    plt.close(fig)


# --------------------------------------------------------------------------- #
# Figura 3 y tablas: costos medidos
# --------------------------------------------------------------------------- #
def medir(n, m, repeticiones, semilla):
    rng = random.Random(semilla)
    acum = {"conteo": 0, "hk": 0, "incremental": 0}
    segundos = {"conteo": 0.0, "hk": 0.0, "incremental": 0.0}
    for _ in range(repeticiones):
        d, w = E.instancia_tensa(n, m, rng)
        t0 = time.perf_counter(); oc, Sc = E.costo_conteo(d, w, m); segundos["conteo"] += time.perf_counter() - t0
        t0 = time.perf_counter(); oh, Sh, V, Ed = E.costo_hk(d, w, m)[:4]; segundos["hk"] += time.perf_counter() - t0
        t0 = time.perf_counter(); oi, Si = E.costo_incremental(d, w, m); segundos["incremental"] += time.perf_counter() - t0
        assert sorted(Sc) == sorted(Sh) == sorted(Si)
        acum["conteo"] += oc; acum["hk"] += oh; acum["incremental"] += oi
    return ({k: v / repeticiones for k, v in acum.items()},
            {k: v / repeticiones for k, v in segundos.items()})


def figura_costos():
    tamanos = [10, 20, 40, 80, 160, 320]
    filas = []
    for n in tamanos:
        ops, seg = medir(n, 2, 5, 100 + n)
        filas.append((n, ops, seg))
    por_m = []
    for m in (1, 2, 4, 8):
        ops, seg = medir(120, m, 5, 500 + m)
        por_m.append((m, ops, seg))

    ns = np.array(tamanos, dtype=float)
    pendiente = {}
    for clave in ("conteo", "incremental", "hk"):
        ys = np.array([f[1][clave] for f in filas])
        pendiente[clave] = np.polyfit(np.log(ns), np.log(ys), 1)[0]

    with open(AQUI / "ejercicio-10-mediciones.txt", "w", encoding="utf-8") as f:
        f.write("m = 2, plazos 1..n//(2m)+1, promedio de 5 instancias por tamaño; operaciones (aristas/pasos examinados)\n")
        f.write(f"{'n':>5} {'conteo':>12} {'incremental':>12} {'hk':>14} {'hk/conteo':>10} {'s conteo':>9} {'s incr':>8} {'s hk':>8}\n")
        for n, ops, seg in filas:
            f.write(f"{n:>5} {ops['conteo']:>12.0f} {ops['incremental']:>12.0f} {ops['hk']:>14.0f} "
                    f"{ops['hk'] / ops['conteo']:>10.0f} {seg['conteo']:>9.4f} {seg['incremental']:>8.3f} {seg['hk']:>8.3f}\n")
        f.write("pendientes log-log: " + "  ".join(f"{k} {v:.2f}" for k, v in pendiente.items()) + "\n\n")
        f.write("n = 120, promedio de 5 instancias, según el número de máquinas\n")
        f.write(f"{'m':>3} {'conteo':>10} {'incremental':>12} {'hk':>12} {'hk/conteo':>10}\n")
        for m, ops, seg in por_m:
            f.write(f"{m:>3} {ops['conteo']:>10.0f} {ops['incremental']:>12.0f} {ops['hk']:>12.0f} "
                    f"{ops['hk'] / ops['conteo']:>10.0f}\n")

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.2, 5.0), gridspec_kw={"width_ratios": [1.25, 1]})
    estilos = {"hk": ("Hopcroft-Karp desde cero en cada consulta", ALARMA, "s"),
               "incremental": ("un camino de aumento por consulta", CALIDO, "D"),
               "conteo": ("conteo $N_t \\leq m\\,t$", OSCURO, "o")}
    for clave in ("hk", "incremental", "conteo"):
        etiqueta, color, marca = estilos[clave]
        ax1.plot(ns, [f[1][clave] for f in filas], marca + "-", color=color, lw=1.8, ms=7,
                 label=f"{etiqueta}  (pendiente {pendiente[clave]:.2f})")
    base = filas[0][1]["conteo"]
    ax1.plot(ns, base * (ns / ns[0]) ** 2, ":", color=GRIS, lw=1.2)
    ax1.text(ns[-1] * 1.08, base * (ns[-1] / ns[0]) ** 2, "$n^2$", color=GRIS, ha="left", va="center")
    ax1.plot(ns, base * 5 * (ns / ns[0]) ** 3, ":", color=GRIS, lw=1.2)
    ax1.text(ns[-1] * 1.08, base * 5 * (ns[-1] / ns[0]) ** 3, "$n^3$", color=GRIS, ha="left", va="center")
    ax1.set_xlim(8, 480)
    ax1.set_xscale("log"); ax1.set_yscale("log")
    ax1.set_xticks(tamanos); ax1.set_xticklabels(tamanos)
    ax1.set_xlabel("número de tareas $n$  ($m = 2$)")
    ax1.set_ylabel("operaciones de todo el goloso")
    ax1.grid(color=CLARO, lw=0.8)
    ax1.legend(loc="upper left", fontsize=8.8, frameon=False)
    ax1.set_title("El costo total crece distinto con cada oráculo", loc="left", fontsize=10.5)

    ms = [p[0] for p in por_m]
    for clave in ("hk", "incremental", "conteo"):
        etiqueta, color, marca = estilos[clave]
        ax2.plot(ms, [p[1][clave] for p in por_m], marca + "-", color=color, lw=1.8, ms=7)
    ax2.set_xscale("log", base=2); ax2.set_yscale("log")
    ax2.set_xticks(ms); ax2.set_xticklabels([str(m) for m in ms])
    ax2.minorticks_off()
    ax2.set_xlabel("número de máquinas $m$")
    ax2.set_ylabel("operaciones ($n = 120$)")
    ax2.grid(color=CLARO, lw=0.8)
    ax2.set_title("Casi no cambia con $m$ (los plazos se reescalan)", loc="left", fontsize=10.5)
    fig.tight_layout()
    fig.savefig(AQUI / "ejercicio-10-fig-costos.png", bbox_inches="tight")
    plt.close(fig)
    return filas, por_m, pendiente


if __name__ == "__main__":
    figura_modelo()
    figura_criterio()
    filas, por_m, pend = figura_costos()
    print((AQUI / "ejercicio-10-mediciones.txt").read_text(encoding="utf-8"))
