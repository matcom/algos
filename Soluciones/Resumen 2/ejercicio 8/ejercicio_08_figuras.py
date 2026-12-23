"""Genera las cuatro figuras de ejercicio-08.md a partir de los CSV.  Uso: python ejercicio_08_figuras.py

  ejercicio-08-fig-escaleras.png   la escalera, y por qué en ella las cotas de Dinic se tocan
  ejercicio-08-fig-conteos.png     lo contado contra las cotas, en log-log, por familia
  ejercicio-08-fig-cotas.png       medido / cota en el mayor tamaño, cantidad por cantidad
  ejercicio-08-fig-tiempos.png     por qué los segundos no sirven para comparar con una cota
"""
from __future__ import annotations

import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import numpy as np
from matplotlib.patches import Circle

import ejercicio_08 as E
import ejercicio_08_medir as M

AQUI = Path(__file__).resolve().parent
OSCURO, ALARMA, CALIDO, VERDE, GRIS = "#1f3a5f", "#c0392b", "#e08e0b", "#2e8b57", "#8a8f98"
COLOR = {"dinic": OSCURO, "fifo": GRIS, "fifo_heur": CALIDO}
plt.rcParams.update({
    "font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
    "axes.titleweight": "bold", "figure.dpi": 160, "savefig.dpi": 160,
})
FILAS = M.leer_csv()
FIA = M.leer_fiabilidad()


def corto(v):
    """0,484 o 9,9·10⁻⁴ en mathtext (para las etiquetas de las barras)."""
    if v >= 0.01:
        return f"{v:.3f}".replace(".", ",")
    e = math.floor(math.log10(v))
    return f"${v / 10 ** e:.1f}".replace(".", "{,}") + f"\\cdot 10^{{{e}}}$"


def pendiente_txt(p):
    return f"{p:.2f}".replace(".", ",")


# --------------------------------------------------------------------------- #
def dibujar_escalera(ax, m=4):
    """Una escalera de largo m: x arriba, y abajo; la emparejan en la fase 1 las diagonales x_i - y_{i-1}."""
    X = {i: (i, 1.0) for i in range(1, m + 1)}
    Y = {i: (i, 0.0) for i in range(1, m + 1)}
    for i in range(1, m + 1):                                   # aristas del grafo
        ax.plot(*zip(X[i], Y[i]), color="#c9ccd1", lw=2, zorder=1)
        if i > 1:
            ax.plot(*zip(X[i], Y[i - 1]), color="#c9ccd1", lw=2, zorder=1)
    for i in range(2, m + 1):                                   # el emparejamiento de la fase 1
        ax.plot(*zip(X[i], Y[i - 1]), color=CALIDO, lw=4.5, zorder=2, solid_capstyle="round")
    camino = []
    for i in range(1, m + 1):                                   # x_1 y_1 x_2 y_2 ... x_m y_m
        camino += [X[i], Y[i]]
    ax.plot(*zip(*camino), color=ALARMA, lw=1.8, ls=(0, (4, 2)), zorder=3)
    for i in range(1, m + 1):
        for (px, py), nombre, libre in ((X[i], f"$x_{i}$", i == 1), (Y[i], f"$y_{i}$", i == m)):
            ax.add_patch(Circle((px, py), 0.17, fc="white", ec=ALARMA if libre else OSCURO,
                                lw=2.6 if libre else 1.6, zorder=4))
            ax.text(px, py, nombre, ha="center", va="center", fontsize=9, zorder=5)
    ax.text(0.45, 1.0, "$s$", ha="center", va="center", fontsize=11, color=OSCURO)
    ax.text(m + 0.55, 0.0, "$t$", ha="center", va="center", fontsize=11, color=OSCURO)
    ax.set_xlim(0.1, m + 0.9)
    ax.set_ylim(-0.75, 1.75)
    ax.set_aspect("equal", adjustable="box")
    ax.axis("off")
    ax.set_title("Una escalera de largo $m = 4$", loc="left", fontsize=10)
    ax.text(0.5 * (m + 1), -0.68, "naranja: emparejamiento de la fase 1 · rojo: único camino de\n"
            f"aumento, de {2 * m + 1} aristas con $s$ y $t$ · círculos rojos: libres",
            ha="center", va="center", fontsize=8.3, color="#444")


def figura_escaleras():
    fig = plt.figure(figsize=(14.2, 4.5))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.05, 1, 1], wspace=0.3)
    dibujar_escalera(fig.add_subplot(gs[0]))
    # (b) fases
    ax = fig.add_subplot(gs[1])
    datos = M.fases_escaleras(FILAS)
    Vs = np.array([v for _, v, _ in datos])
    xs = np.logspace(math.log10(Vs[0] * 0.8), math.log10(Vs[-1] * 1.25), 100)
    ax.plot(xs, xs - 1, color=GRIS, lw=1.3, label="$V - 1$ (cota general, §9)")
    ax.plot(xs, 2 * np.sqrt(xs) + 1, color=CALIDO, lw=2, label=r"$2\sqrt{V} + 1$ (unitarias, §12)")
    ax.plot(xs, np.sqrt(xs), color=OSCURO, lw=1.2, ls=":", label=r"$\sqrt{V}$")
    ax.plot(Vs, [f for _, _, f in datos], "o", color=ALARMA, ms=7, zorder=5, label="fases medidas ($= k$)")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("$V = k^2 + k + 2$")
    ax.set_ylabel("fases de Dinic")
    ax.set_title("Las fases tocan la cota, salvo un factor 2", loc="left", fontsize=10)
    ax.legend(frameon=False, fontsize=8.5, loc="upper left")
    ax.grid(color="#e3e5e8", lw=0.8, which="both")
    # (c) aristas examinadas / E√V
    ax = fig.add_subplot(gs[2])
    g = [M.grupo(FILAS, "escaleras", k, "dinic")[0] for k in M.PLAN["escaleras"]]
    V = np.array([x["V"] for x in g])
    ax.plot(V, [x["examinadas"] / (x["E"] * math.sqrt(x["V"])) for x in g], "o-", color=OSCURO, ms=6,
            label="medido")
    ax.plot(V, [E.cota_examinadas(x["V"], x["E"], True) / (x["E"] * math.sqrt(x["V"])) for x in g], "--",
            color=CALIDO, lw=2, label="cota explícita de la demostración")
    ax.set_xscale("log")
    ax.set_ylim(0, 14)
    ax.set_xlabel("$V$")
    ax.set_ylabel(r"aristas examinadas $/\,(E\sqrt{V})$")
    ax.set_title("Con $V$ de 22 a 1058 el cociente se mantiene en 2,8 a 3", loc="left", fontsize=10)
    ax.legend(frameon=False, fontsize=8.5, loc="center right")
    ax.grid(color="#e3e5e8", lw=0.8, which="both")
    fig.savefig(AQUI / "ejercicio-08-fig-escaleras.png", bbox_inches="tight")
    plt.close(fig)


# --------------------------------------------------------------------------- #
def banda(ax, fam, alg, campo, color, etiqueta, marcador, estilo="-"):
    Vs, ys = M.serie(FILAS, fam, alg, campo)
    _, lo = M.serie(FILAS, fam, alg, campo, min)
    _, hi = M.serie(FILAS, fam, alg, campo, max)
    p = M.pendiente(Vs, ys)
    ax.plot(Vs, ys, marcador + estilo, color=color, ms=5.5, lw=1.8,
            label=f"{etiqueta} (pendiente {pendiente_txt(p)})", zorder=4)
    if any(h > l for l, h in zip(lo, hi)):
        ax.fill_between(Vs, lo, hi, color=color, alpha=0.16, lw=0, zorder=2)
    return Vs


def figura_conteos():
    fig, ejes = plt.subplots(1, 3, figsize=(14.6, 4.9), sharey=True)
    for ax, fam in zip(ejes, M.PLAN):
        unit = M.es_unitaria(FILAS, fam)
        Vs = banda(ax, fam, "dinic", "examinadas", OSCURO, "Dinic: aristas examinadas", "o")
        banda(ax, fam, "fifo", "trabajo", GRIS, "FIFO puro: trabajo", "s")
        banda(ax, fam, "fifo_heur", "trabajo", CALIDO, "FIFO + heur.: trabajo", "D")
        _, Es = M.serie(FILAS, fam, "dinic", "E")
        Vs = np.array(Vs)
        if unit:
            ax.plot(Vs, [E.cota_examinadas(v, e, True) for v, e in zip(Vs, Es)], "--", color=ALARMA, lw=1.6,
                    label=r"cota de Dinic $O(E\sqrt{V})$, explícita")
        ax.plot(Vs, [E.cota_examinadas(v, e, False) for v, e in zip(Vs, Es)], "--", color="#7b241c", lw=1.2,
                label=r"cota de Dinic $O(V^2E)$, explícita")
        ax.plot(Vs, Vs ** 3, ":", color="black", lw=1.4, label=r"$V^3$ (cota de FIFO)")
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_ylim(1e1, 3e11)
        ax.set_xlabel("$V$")
        ax.set_xticks(Vs)
        ax.set_xticklabels([str(int(v)) for v in Vs], fontsize=8)
        ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
        ax.set_title(M.FAMILIAS[fam], loc="left", fontsize=10)
        ax.grid(color="#e3e5e8", lw=0.8, which="major")
        ax.legend(frameon=False, fontsize=7.6, loc="upper left")
    ejes[0].set_ylabel("operaciones contadas (media; banda = mín.-máx.)")
    fig.tight_layout()
    fig.savefig(AQUI / "ejercicio-08-fig-conteos.png", bbox_inches="tight")
    plt.close(fig)


# --------------------------------------------------------------------------- #
def figura_cotas():
    etiquetas = ["Dinic: fases / cota de fases", "Dinic: examinadas / cota explícita",
                 "FIFO + heur.: saturantes / $(2V-1)E$", "FIFO + heur.: no saturantes / $4V^3$",
                 "FIFO + heur.: altura ganada / $(2V-1)(V-2)$", "FIFO + heur.: trabajo / $V^3$ (orden)"]
    colores = [OSCURO, OSCURO, CALIDO, CALIDO, CALIDO, CALIDO]
    fig, ax = plt.subplots(figsize=(10.2, 7.0))
    y, marcas, nombres = 0, [], []
    for fam in M.PLAN:
        unit = M.es_unitaria(FILAS, fam)
        gd = M.grupo(FILAS, fam, M.PLAN[fam][-1], "dinic")
        gh = M.grupo(FILAS, fam, M.PLAN[fam][-1], "fifo_heur")
        cot = [E.cotas_push_relabel(x["V"], x["E"]) for x in gh]
        valores = [max(x["n_fases"] / E.cota_fases(x["V"], unit) for x in gd),
                   max(x["examinadas"] / E.cota_examinadas(x["V"], x["E"], unit) for x in gd),
                   max((x["sat"] + x["init"]) / c["sat"] for x, c in zip(gh, cot)),
                   max(x["nosat"] / c["nosat_fifo"] for x, c in zip(gh, cot)),
                   max(x["sub_total"] / c["sub_total"] for x, c in zip(gh, cot)),
                   max(x["trabajo"] / x["V"] ** 3 for x in gh)]
        ax.text(1.2e-9, y + 6.55, f"{M.FAMILIAS[fam]}, $V = {M.fmt(gd[0]['V'])}$", fontsize=10.5,
                fontweight="bold", va="center")
        for k, (v, c, et) in enumerate(zip(valores, colores, etiquetas)):
            yy = y + 5.4 - k
            if v == 0:
                ax.text(1.6e-9, yy, "0: con capacidades 1 todo empuje satura", va="center", fontsize=8.5, color="#555")
            else:
                ax.barh(yy, v, color=c, height=0.72, left=0, zorder=3)
                ax.text(v * 1.25, yy, corto(v), va="center", fontsize=8.5, color="#333", zorder=6,
                        bbox=dict(fc="white", ec="none", pad=0.8))
            marcas.append(yy)
            nombres.append(et)
        y -= 9.0
    ax.set_xscale("log")
    ax.set_xlim(1e-9, 30)
    ax.axvline(1, color=ALARMA, lw=1.4)
    ax.text(1.12, 5.2, "cota", color=ALARMA, fontsize=9, rotation=90, va="top")
    ax.set_yticks(marcas)
    ax.set_yticklabels(nombres, fontsize=8.4)
    ax.set_xlabel("medido / cota, en el mayor tamaño de la familia (el peor de las instancias)")
    ax.grid(axis="x", color="#e3e5e8", lw=0.8, zorder=0)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    fig.savefig(AQUI / "ejercicio-08-fig-cotas.png", bbox_inches="tight")
    plt.close(fig)


# --------------------------------------------------------------------------- #
def figura_tiempos():
    fig, (a, b) = plt.subplots(1, 2, figsize=(14.2, 5.0), gridspec_kw=dict(width_ratios=[1.0, 1.15], wspace=0.22))
    estilo = {"escaleras": ("o", "-"), "embudo": ("s", "--"), "capas": ("^", ":")}
    for fam in M.PLAN:
        for alg in M.ALGS:
            Vs, ms = M.serie(FILAS, fam, alg, "ms")
            _, tr = M.serie(FILAS, fam, alg, "trabajo")
            mk, ls = estilo[fam]
            a.plot(Vs, [1e6 * m / t for m, t in zip(ms, tr)], mk + ls, color=COLOR[alg], ms=5, lw=1.3, alpha=0.9)
    a.set_xscale("log")
    a.set_yscale("log")
    a.set_xlabel("$V$")
    a.set_ylabel("nanosegundos por unidad de trabajo contada")
    a.set_title("Una \"operación\" no cuesta lo mismo en todos lados", loc="left", fontsize=10)
    a.grid(color="#e3e5e8", lw=0.8, which="both")
    from matplotlib.lines import Line2D
    leyenda = [Line2D([], [], color=COLOR[x], lw=2, label=M.NOMBRE[x]) for x in M.ALGS]
    leyenda += [Line2D([], [], color="#555", marker=estilo[f][0], ls=estilo[f][1], label=M.FAMILIAS[f].split(" (")[0])
                for f in M.PLAN]
    a.legend(handles=leyenda, frameon=False, fontsize=8.2, loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=2)
    numero = matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}")
    a.yaxis.set_major_formatter(numero)
    a.yaxis.set_minor_formatter(numero)
    a.xaxis.set_major_formatter(numero)
    a.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    # (b) las mismas corridas repetidas, con y sin carga
    casos = []
    for f in FIA:
        c = (f["familia"], f["tam"], f["algoritmo"])
        if c not in casos:
            casos.append(c)
    rng = np.random.default_rng(1)
    nombre = {"dinic": "Dinic", "fifo": "FIFO puro", "fifo_heur": "FIFO + heur."}
    for i, c in enumerate(casos):
        sola = next(f for f in FIA if (f["familia"], f["tam"], f["algoritmo"]) == c and f["condicion"] == "sola")
        carga = next(f for f in FIA if (f["familia"], f["tam"], f["algoritmo"]) == c and f["condicion"] == "con carga")
        base = sola["ms_mediana"]
        for f, color, dx in ((sola, VERDE, -0.17), (carga, ALARMA, 0.17)):
            v = np.array([float(x) for x in f["ms_todos"].split(";")]) / base
            b.plot(i + dx + rng.uniform(-0.07, 0.07, len(v)), v, "o", color=color, ms=4.5, alpha=0.75)
        b.text(i, 0.52, f"trabajo\n{M.fmt(sola['trabajo'])}", ha="center", va="top", fontsize=8, color="#333")
    b.axhline(1, color="black", lw=0.8)
    b.set_yscale("log")
    b.set_ylim(0.3, 8)
    b.set_yticks([0.5, 1, 2, 4, 8])
    b.set_yticklabels(["×0,5", "×1", "×2", "×4", "×8"])
    b.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    b.set_xlim(-0.6, len(casos) - 0.4)
    b.set_xticks(range(len(casos)))
    b.set_xticklabels([f"{nombre[c[2]]}\n{c[0]} {c[1]}" for c in casos], fontsize=8.4)
    b.set_ylabel("tiempo de cada corrida / mediana de las corridas sin carga")
    b.set_title("El mismo trabajo, 15 veces: solo (verde) y con otro proceso (rojo)", loc="left", fontsize=10)
    b.grid(axis="y", color="#e3e5e8", lw=0.8, which="both")
    fig.savefig(AQUI / "ejercicio-08-fig-tiempos.png", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    figura_escaleras()
    figura_conteos()
    figura_cotas()
    figura_tiempos()
    print("figuras escritas en", AQUI)
