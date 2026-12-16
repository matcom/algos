"""Genera las figuras de ejercicio-03.md.  Uso: python ejercicio_03_figuras.py

  ejercicio-03-fig-bucle.png         el algoritmo Las Vegas de (a), con lo que cuesta cada caja
  ejercicio-03-fig-iteraciones.png   la cola del número de iteraciones: medida, exacta y la que da el teorema
  ejercicio-03-fig-semilla.png       monedas nuevas contra la misma semilla (el error plantado de (a))
  ejercicio-03-fig-freivalds.png     (b) costos en multiplicaciones: la conversión nunca baja de n³
  ejercicio-03-fig-karger.png        (c) costos medidos de la conversión de Karger con el verificador por flujos
  ejercicio-03-fig-markov.png        (d) la ida y vuelta con Markov: 4T de (a), 2T refinado, y lo exacto
"""
from __future__ import annotations

import random
from fractions import Fraction
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

import ejercicio_03 as E

AQUI = Path(__file__).resolve().parent
OSCURO, ALARMA, CALIDO, VERDE, GRIS = "#1f3a5f", "#c0392b", "#e08e0b", "#2e8b57", "#8a8f98"

plt.rcParams.update({
    "font.size": 10.5, "axes.spines.top": False, "axes.spines.right": False,
    "axes.titleweight": "bold", "figure.dpi": 160, "savefig.dpi": 160,
})


# --------------------------------------------------------------------------- #
def figura_bucle():
    fig, ax = plt.subplots(figsize=(11.8, 3.5))
    ax.set_xlim(0, 11.8)
    ax.set_ylim(0, 3.5)
    ax.axis("off")

    def caja(x, y, w, h, texto, color, sub=None):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.06,rounding_size=0.12",
                                    fc="#eef2f7" if color == OSCURO else "#f6e4e1" if color == ALARMA else "#f1f1f1",
                                    ec=color, lw=2))
        ax.text(x + w / 2, y + h / 2 + (0.12 if sub else 0), texto, ha="center", va="center", fontsize=11,
                fontweight="bold", color=color)
        if sub:
            ax.text(x + w / 2, y + h / 2 - 0.30, sub, ha="center", va="center", fontsize=9, color="#333")

    def flecha(x0, y0, x1, y1, texto=None, color="#333", rad=0.0, dy=0.2, dx=0.0):
        ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=14, lw=1.6, color=color,
                                     connectionstyle=f"arc3,rad={rad}"))
        if texto:
            ax.text((x0 + x1) / 2 + dx, (y0 + y1) / 2 + dy, texto, ha="center", fontsize=9.2, color=color)

    caja(0.3, 1.2, 2.2, 1.1, "entrada $x$", GRIS)
    caja(3.2, 1.2, 2.6, 1.1, "$y \\leftarrow M(x)$", OSCURO, "monedas nuevas;  costo $\\leq T$")
    caja(6.5, 1.2, 2.2, 1.1, "$V(x, y)$", OSCURO, "determinista;  costo $\\leq T'$")
    caja(10.0, 1.2, 1.6, 1.1, "devolver $y$", VERDE)
    flecha(2.5, 1.75, 3.2, 1.75)
    flecha(5.8, 1.75, 6.5, 1.75)
    flecha(8.7, 1.75, 10.0, 1.75, "acepta", VERDE, dy=0.14)
    flecha(7.6, 1.2, 4.5, 1.2, None, ALARMA, rad=-0.45)
    ax.text(6.05, 0.30, "rechaza: se repite con monedas nuevas", ha="center", fontsize=9.6, color=ALARMA)
    ax.text(5.9, 3.15, "cada vuelta acierta con probabilidad $\\geq p$, independiente de las anteriores  "
                       "$\\Rightarrow$  $N \\leq$ geométrica($p$),  $\\mathbb{E}[N] \\leq 1/p$",
            ha="center", fontsize=10.2, color=OSCURO)
    ax.text(5.9, 2.72, "tiempo $\\leq (T + T')\\,N$   $\\Rightarrow$   $\\mathbb{E}[\\text{tiempo}] \\leq (T + T')/p$",
            ha="center", fontsize=10.2, color=OSCURO)
    fig.savefig(AQUI / "ejercicio-03-fig-bucle.png", bbox_inches="tight")
    plt.close(fig)


def figura_iteraciones():
    G8 = E.grafo_g8()
    n = 8
    p = E.p_exito_exacta(n, G8)
    pf = float(p)
    rng = random.Random(21)
    N = 40000
    its = [E.las_vegas(E.M_karger, E.V_flujos, (n, G8), rng)[1] for _ in range(N)]
    ks = list(range(0, 41))
    medida = [sum(i > k for i in its) / N for k in ks]
    fig, ax = plt.subplots(figsize=(8.6, 5.0))
    ax.plot(ks, [(1 - pf) ** k for k in ks], "-", color=OSCURO, lw=2, label=f"exacta $(1-p)^k$,  $p = 463/2145 \\approx {pf:.3f}$")
    visibles = [(k, m) for k, m in zip(ks, medida) if m * N >= 20]
    ax.plot([k for k, _ in visibles], [m for _, m in visibles], "o", color=ALARMA, ms=5,
            label="medida (40 000 corridas; se omiten puntos con < 20 casos)")
    ax.plot(ks, [(1 - 2 / 56) ** k for k in ks], "--", color=CALIDO, lw=2,
            label="la que da el teorema: $(1 - 2/(n(n-1)))^k = (27/28)^k$")
    ax.set_yscale("log")
    ax.set_ylim(1e-5, 1.4)
    ax.set_xlabel("iteraciones $k$")
    ax.set_ylabel("$\\Pr[N > k]$")
    ax.set_title("Cuántas veces se repite: Las Vegas sobre Karger y $G_8$ (dos $K_4$ unidos por dos aristas)", fontsize=10.2, loc="left")
    ax.axvline(1 / pf, color=GRIS, lw=1, ls=":")
    ax.text(1 / pf + 0.4, 2.2e-3, f"$\\mathbb{{E}}[N] = 1/p \\approx {1 / pf:.2f}$", color="#444", fontsize=9.6)
    ax.axvline(28, color=CALIDO, lw=1, ls=":")
    ax.text(28.4, 1.6e-3, "$1/p_{\\mathrm{teorema}} = 28$", color=CALIDO, fontsize=9.6)
    ax.grid(color="#e3e5e8", lw=0.8)
    ax.legend(loc="lower left", fontsize=9, frameon=False)
    fig.tight_layout()
    fig.savefig(AQUI / "ejercicio-03-fig-iteraciones.png", bbox_inches="tight")
    plt.close(fig)
    return pf, sum(its) / N


def figura_semilla():
    G8 = E.grafo_g8()
    n = 8
    p = float(E.p_exito_exacta(n, G8))
    rng = random.Random(22)
    K, S = 30, 4000
    nuevas = [E.las_vegas(E.M_karger, E.V_flujos, (n, G8), rng)[1] for _ in range(S)]
    terminadas_nuevas = [sum(i <= k for i in nuevas) / S for k in range(0, K + 1)]
    iter_misma = [E.las_vegas_misma_semilla(E.M_karger, E.V_flujos, (n, G8), s, K)[1] for s in range(S)]
    ok_misma = [E.las_vegas_misma_semilla(E.M_karger, E.V_flujos, (n, G8), s, K)[0] is not None for s in range(S)]
    terminadas_misma = [sum(ok and i <= k for ok, i in zip(ok_misma, iter_misma)) / S for k in range(0, K + 1)]
    fig, ax = plt.subplots(figsize=(8.4, 4.8))
    ks = list(range(0, K + 1))
    ax.plot(ks, terminadas_nuevas, "o-", color=OSCURO, ms=4, label="monedas nuevas en cada corrida")
    ax.plot(ks, [1 - (1 - p) ** k for k in ks], "-", color=CALIDO, lw=1.6, label="$1 - (1-p)^k$")
    ax.plot(ks, terminadas_misma, "s-", color=ALARMA, ms=4, label="la misma semilla en todas las corridas")
    ax.axhline(p, color=ALARMA, lw=1, ls=":")
    ax.text(K - 0.3, p + 0.025, f"$p = {p:.3f}$: el resto no termina nunca", ha="right", color=ALARMA, fontsize=9.6)
    ax.set_xlabel("iteraciones $k$")
    ax.set_ylabel("fracción de ejecuciones que ya terminaron")
    ax.set_title("El error plantado de (a): ¿qué pasa si las corridas no son independientes?", fontsize=10.4, loc="left")
    ax.set_ylim(0, 1.04)
    ax.grid(color="#e3e5e8", lw=0.8)
    ax.legend(loc="center right", fontsize=9.2, frameon=False)
    fig.tight_layout()
    fig.savefig(AQUI / "ejercicio-03-fig-semilla.png", bbox_inches="tight")
    plt.close(fig)
    return terminadas_nuevas[K], terminadas_misma[K], p


def figura_freivalds():
    ns = [4, 8, 16, 32, 64, 128, 256]
    T = [3 * n * n for n in ns]
    Tp = [n ** 3 for n in ns]
    si = [3 * n * n + n ** 3 for n in ns]
    no = [2 * (3 * n * n + n ** 3) for n in ns]
    testigo = [6 * n * n for n in ns]
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(12.4, 4.8), gridspec_kw={"width_ratios": [1.2, 1]})
    ax.loglog(ns, Tp, "-", color=OSCURO, lw=2.2, label="el verificador solo: $n^3$")
    ax.loglog(ns, no, "o-", color=ALARMA, ms=5, label="conversión, si $AB \\neq C$: $2(3n^2 + n^3)$")
    ax.loglog(ns, si, "s--", color=CALIDO, ms=4.5, lw=1.4, label="conversión, si $AB = C$: $3n^2 + n^3$")
    ax.loglog(ns, T, "-", color=GRIS, lw=1.6, label="una ronda de Freivalds: $3n^2$")
    ax.loglog(ns, testigo, "D-", color=VERDE, ms=4.5, lw=1.6, label="parar solo con testigo, si $AB \\neq C$: $6n^2$ (y nunca si $AB = C$)")
    ax.set_xlabel("$n$")
    ax.set_ylabel("multiplicaciones")
    ax.set_title("(b) Costos de la conversión aplicada a Freivalds", fontsize=10.6, loc="left")
    ax.grid(color="#e3e5e8", lw=0.8, which="major")
    ax.legend(loc="upper left", fontsize=8.6, frameon=False)
    bx.plot(ns, [a / b for a, b in zip(no, Tp)], "o-", color=ALARMA, ms=5, label="si $AB \\neq C$")
    bx.plot(ns, [a / b for a, b in zip(si, Tp)], "s--", color=CALIDO, ms=4.5, label="si $AB = C$")
    bx.axhline(1, color=OSCURO, lw=1.2)
    bx.text(ns[-1], 1.03, "el verificador solo", ha="right", color=OSCURO, fontsize=9.4, va="bottom")
    bx.set_xscale("log")
    bx.set_ylim(0.8, 3.7)
    bx.set_xlabel("$n$")
    bx.set_ylabel("costo de la conversión / $n^3$")
    bx.set_title("Nunca baja de 1: no gana al verificador", fontsize=10.6, loc="left")
    bx.grid(color="#e3e5e8", lw=0.8, which="major")
    bx.legend(loc="upper right", fontsize=9, frameon=False)
    fig.tight_layout()
    fig.savefig(AQUI / "ejercicio-03-fig-freivalds.png", bbox_inches="tight")
    plt.close(fig)


def figura_karger():
    rng = random.Random(23)
    R = 3000
    familias = (("dos cliques unidas por una arista", E.dos_cliques, [6, 8, 10, 12, 14, 16]),
                ("ciclo con aristas dobles salvo dos", E.ciclo_doble, [6, 8, 10, 12, 14, 16]))
    fig, ejes = plt.subplots(1, 2, figsize=(12.6, 4.8), sharey=True)
    filas = []
    for ax, (nombre, gen, tams) in zip(ejes, familias):
        Tm, Tp, med, cota = [], [], [], []
        for n in tams:
            aristas = gen(n)
            lam, tp = E.lambda_por_flujos(n, aristas)
            exitos, T = 0, 0
            for _ in range(R):
                corte, ops = E.karger(n, aristas, rng)
                T += ops
                exitos += len(corte) == lam
            T /= R
            phat = exitos / R
            Tm.append(T)
            Tp.append(tp)
            med.append((T + tp) / phat)
            cota.append((T + tp) * n * (n - 1) / 2)
            filas.append((nombre, n, len(aristas), lam, phat, T, tp, med[-1], cota[-1]))
        ax.semilogy(tams, cota, "--", color=CALIDO, lw=2, label="cota de (a): $(T + T')\\,n(n-1)/2$")
        ax.semilogy(tams, med, "o-", color=ALARMA, ms=5, label="conversión, medida: $(\\bar T + T')/\\hat p$")
        ax.semilogy(tams, Tp, "s-", color=OSCURO, ms=5, label="el verificador solo, $T'$")
        ax.semilogy(tams, Tm, "-", color=GRIS, lw=1.6, label="una corrida de Karger, $\\bar T$")
        ax.set_xlabel("vértices $n$")
        ax.set_title(nombre, fontsize=10.4, loc="left")
        ax.set_xticks(tams)
        ax.grid(color="#e3e5e8", lw=0.8, which="both")
    ejes[0].set_ylabel("operaciones sobre aristas (cuentas, no segundos)")
    ejes[0].legend(loc="upper left", fontsize=8.8, frameon=False)
    fig.tight_layout()
    fig.savefig(AQUI / "ejercicio-03-fig-karger.png", bbox_inches="tight")
    plt.close(fig)
    return filas


def figura_markov():
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(12.6, 4.8))
    cs = [1 + i / 200 for i in range(1, 801)]
    ax.plot(cs, [E.cota_con_corte_c(c) for c in cs], "-", color=ALARMA, lw=2, label="(a) con Markov: $c^2/(c-1)$")
    ax.plot(cs, [c / (c - 1) for c in cs], "-", color=VERDE, lw=2, label="cuenta refinada: $c/(c-1)$")
    ax.plot([2], [4], "o", color=ALARMA, ms=8)
    ax.annotate("mínimo 4 en $c = 2$", xy=(2, 4), xytext=(2.6, 6.2), fontsize=9.8, color=ALARMA,
                arrowprops=dict(arrowstyle="->", color=ALARMA))
    ax.set_ylim(0, 10)
    ax.set_xlim(1, 5)
    ax.set_xlabel("se corta a $c \\cdot T$ pasos")
    ax.set_ylabel("tiempo esperado garantizado / $T$")
    ax.set_title("Cortar a $cT$ y reiniciar", fontsize=10.6, loc="left")
    ax.grid(color="#e3e5e8", lw=0.8)
    ax.legend(loc="upper right", fontsize=9, frameon=False)

    Ts = [1, 2, 5, 10, 30, 100, 300, 1000, 10 ** 4, 10 ** 5]
    exacto = [float(E.tiempo_reiniciado_exacto(E.dist_dos_puntos(T), T)) / T for T in Ts]
    a_ = [E.cota_a_para_A1(T) / T for T in Ts]
    ref = [E.cota_refinada_para_A1(T) / T for T in Ts]
    geom, Tg = [], []
    for T in [t for t in Ts if t >= 2]:
        # Las Vegas sin memoria (X = Geom(p), E[X] = T = 1/p): cortar a 2T y reiniciar cuesta exactamente T + 1/q
        # (verificado con fracciones en test_d_el_reinicio_de_un_las_vegas_sin_memoria_cuesta_T_mas_1_sobre_q)
        p = 1 / max(2, T)
        q = 1 - (1 - p) ** int(2 / p)
        geom.append((1 / p + 1 / q) / (1 / p))
        Tg.append(T)
    bx.semilogx(Ts, a_, "--", color=ALARMA, lw=2, label="lo que dice (a): $2(2T+1)/T \\to 4$")
    bx.semilogx(Ts, ref, "--", color=VERDE, lw=2, label="refinada: $2(T+1)/T \\to 2$")
    bx.semilogx(Ts, exacto, "o-", color=OSCURO, ms=5, label="exacto, $X \\in \\{0,\\ 2T+1\\}$ con $\\mathbb{E}[X] = T$")
    bx.semilogx(Tg, geom, "s-", color=GRIS, ms=4.5, label="exacto, $X$ geométrica (sin memoria)")
    bx.set_ylim(0.8, 6.4)
    bx.set_xlabel("$T$ = cota del tiempo esperado del Las Vegas original")
    bx.set_ylabel("(tiempo esperado tras la ida y vuelta) / $T$")
    bx.set_title("(d) Las Vegas $\\to$ Monte Carlo $\\to$ Las Vegas", fontsize=10.6, loc="left")
    bx.grid(color="#e3e5e8", lw=0.8, which="major")
    bx.legend(loc="upper right", fontsize=8.8, frameon=False)
    fig.tight_layout()
    fig.savefig(AQUI / "ejercicio-03-fig-markov.png", bbox_inches="tight")
    plt.close(fig)
    return exacto, geom


if __name__ == "__main__":
    figura_bucle()
    pf, media = figura_iteraciones()
    print(f"iteraciones sobre G8: p exacta {pf:.5f}, 1/p = {1 / pf:.3f}, media medida {media:.3f}")
    fin_nuevas, fin_misma, p = figura_semilla()
    print(f"a las 30 iteraciones terminaron: monedas nuevas {fin_nuevas:.4f}, misma semilla {fin_misma:.4f}  (p = {p:.4f})")
    figura_freivalds()
    filas = figura_karger()
    print(f"{'familia':<36} {'n':>3} {'m':>3} {'λ':>2} {'p̂':>7} {'T̄':>7} {'T´':>6} {'(T+T´)/p̂':>10} {'cota (a)':>10} {'(T+T´)/p̂ / T´':>15}")
    for nombre, n, m, lam, phat, T, tp, med, cota in filas:
        print(f"{nombre:<36} {n:>3} {m:>3} {lam:>2} {phat:>7.4f} {T:>7.1f} {tp:>6} {med:>10.0f} {cota:>10.0f} {med / tp:>15.2f}")
    exacto, geom = figura_markov()
    print("ida y vuelta, dos puntos:", [round(x, 4) for x in exacto])
    print("ida y vuelta, geométrica:", [round(x, 4) for x in geom])
    print("figuras escritas en", AQUI)
