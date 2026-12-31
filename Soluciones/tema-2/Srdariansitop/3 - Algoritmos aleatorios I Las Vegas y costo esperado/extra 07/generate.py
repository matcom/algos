"""Ejercicio 7 (tema 2, clase 3): de Las Vegas a "responde o dice no sé" con Markov.

B corre el algoritmo Las Vegas A con un cronómetro de 2T pasos y dice "no sé" si se le
acaba; B_k repite B hasta k veces con monedas nuevas. Se mide con tres algoritmos:
  * quicksort aleatorio (§2) con n = 200, tiempo = comparaciones, T = 2(n+1)H_n - 4n;
  * búsqueda al azar de una de 10 casillas marcadas entre 100 (tiempo geométrico, T = 10);
  * un algoritmo de juguete en el que la cota 1/2 de Markov casi se alcanza.
Y se compara B_k con monedas nuevas contra B_k que reusa las mismas monedas.
"""
import builtins
import math
import os
import random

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

# Paleta: azul = medido con monedas nuevas, rojo = cota de Markov / 2^(-k),
# naranja = monedas reusadas, verde = responde, gris = dice "no sé".
AZUL, ROJO, NARANJA, VERDE, GRIS = "#2f6fdd", "#d64545", "#e08a1e", "#2e9e5b", "#7b8794"


class SeAcaboElTiempo(Exception):
    pass


class Reloj:
    """Cuenta los pasos de A y corta cuando pasan del presupuesto."""

    def __init__(self, presupuesto):
        self.presupuesto, self.pasos = presupuesto, 0

    def tic(self, k=1):
        self.pasos += k
        if self.pasos > self.presupuesto:
            raise SeAcaboElTiempo


# ----------------------------------------------------------------------------
# Tres algoritmos Las Vegas, cada uno con su reloj
# ----------------------------------------------------------------------------
def quicksort(A, rng, reloj):
    if len(A) <= 1:
        return list(A)
    x = rng.choice(A)
    reloj.tic(len(A) - 1)                       # las comparaciones de la §2
    menores = [a for a in A if a < x]
    mayores = [a for a in A if a > x]
    return quicksort(menores, rng, reloj) + [x] + quicksort(mayores, rng, reloj)


def busqueda(marcadas, n, rng, reloj):
    """Sondea casillas al azar (con reposición) hasta dar con una marcada."""
    while True:
        reloj.tic()
        i = rng.randrange(n)
        if i in marcadas:
            return i


def juguete(T, rng, reloj):
    """1 paso con probabilidad 1 - q, 2T + 1 pasos con probabilidad q = (T-1)/(2T).

    Esperanza (1 - q) + q (2T + 1) = 1 + 2Tq = T: cumple la hipótesis con igualdad.
    """
    q = (T - 1) / (2 * T)
    pasos = 2 * T + 1 if rng.random() < q else 1
    for _ in range(pasos):
        reloj.tic()
    return "respuesta"


def B(A, presupuesto, rng):
    """Corre A con monedas de rng; si pasa de presupuesto pasos, dice 'no sé'."""
    reloj = Reloj(presupuesto)
    try:
        return A(rng, reloj), reloj.pasos
    except SeAcaboElTiempo:
        return "no sé", presupuesto


def B_k(A, T, k, rng, mismas_monedas=False):
    """Hasta k corridas de B, cada una con presupuesto 2T."""
    semilla = rng.random()
    total = 0
    for _ in range(k):
        r = random.Random(semilla) if mismas_monedas else rng
        res, pasos = B(A, 2 * T, r)
        total += pasos
        if res != "no sé":
            return res, total
    return "no sé", total


# ----------------------------------------------------------------------------
# Experimentos
# ----------------------------------------------------------------------------
def experimentos():
    datos = {}
    rng = random.Random(0)

    # 1. Quicksort, n = 200
    n = 200
    entrada = rng.sample(range(10 ** 6), n)
    T = 2 * (n + 1) * sum(1 / j for j in range(1, n + 1)) - 4 * n
    A_qs = lambda r, reloj: quicksort(entrada, r, reloj)
    R = 20_000
    tiempos = []
    for _ in range(R):
        reloj = Reloj(math.inf)
        assert A_qs(rng, reloj) == sorted(entrada)
        tiempos.append(reloj.pasos)
    print(f"quicksort, n = {n}: T = 2(n+1)H_n - 4n = {T:.1f}, media medida "
          f"{sum(tiempos) / R:.1f}, máximo {max(tiempos)} = {max(tiempos) / T:.2f} T")
    nos = sum(B(A_qs, 2 * T, rng)[0] == "no sé" for _ in range(R))
    print(f"  B con presupuesto 2T = {2 * T:.0f}: 'no sé' en {nos} de {R} "
          f"(Markov permite hasta la mitad)")
    for t in [1.1, 1.25, 1.5, 2]:
        fr = sum(x > t * T for x in tiempos) / R
        print(f"  Pr[X > {t} T] medido {fr:.4f}   Markov {1 / t:.3f}")
    datos["qs"] = (tiempos, T)

    # 2. Búsqueda al azar: 10 marcadas de 100, T = 10
    nb, marcadas = 100, set(rng.sample(range(100), 10))
    Tb = nb / len(marcadas)
    A_b = lambda r, reloj: busqueda(marcadas, nb, r, reloj)
    q1 = (1 - len(marcadas) / nb) ** int(2 * Tb)
    print(f"\nbúsqueda al azar (10 de 100 marcadas): T = {Tb:.0f}, "
          f"Pr[X > 2T] = 0.9^20 = {q1:.4f}")
    R = 50_000
    filas = []
    for k in range(1, 7):
        nuevas = sum(B_k(A_b, Tb, k, rng)[0] == "no sé" for _ in range(R)) / R
        mismas = sum(B_k(A_b, Tb, k, rng, mismas_monedas=True)[0] == "no sé"
                     for _ in range(R)) / R
        filas.append((k, nuevas, mismas, q1 ** k, 2.0 ** -k))
        print(f"  k = {k}: 'no sé' con monedas nuevas {nuevas:.5f} (exacto {q1 ** k:.2e}), "
              f"con las mismas monedas {mismas:.4f}, cota 2^-k = {2.0 ** -k:.4f}")
    datos["busqueda"] = filas

    # 3. El juguete: Markov casi exacto
    Tj = 10
    A_j = lambda r, reloj: juguete(Tj, r, reloj)
    R = 100_000
    tj = []
    for _ in range(R):
        reloj = Reloj(math.inf)
        A_j(rng, reloj)
        tj.append(reloj.pasos)
    nos = sum(B(A_j, 2 * Tj, rng)[0] == "no sé" for _ in range(R)) / R
    q = (Tj - 1) / (2 * Tj)
    print(f"\njuguete con T = {Tj}: media medida {sum(tj) / R:.3f}, "
          f"'no sé' con presupuesto 2T: {nos:.4f} (exacto q = (T-1)/(2T) = {q})")
    for k in range(1, 5):
        nk = sum(B_k(A_j, Tj, k, rng)[0] == "no sé" for _ in range(R)) / R
        print(f"  k = {k}: 'no sé' {nk:.4f}, exacto q^k = {q ** k:.4f}, cota 2^-k = {2 ** -k:.4f}")
    datos["juguete"] = (tj, Tj, nos)
    return datos


# ----------------------------------------------------------------------------
# Figuras
# ----------------------------------------------------------------------------
def caja(ax, x, y, w, h, texto, fc="#eef3fb", ec=AZUL, fs=9):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                                boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=fc, ec=ec, lw=1.5))
    ax.text(x, y, texto, ha="center", va="center", fontsize=fs)


def flecha(ax, a, b, texto="", color="black"):
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="-|>", color=color, lw=1.4))
    if texto:
        ax.text((a[0] + b[0]) / 2 + 0.08, (a[1] + b[1]) / 2, texto, fontsize=8, color=color)


def fig1():
    fig, ax = plt.subplots(figsize=(11, 4.6))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 4.6)
    ax.axis("off")
    ax.text(2.6, 4.3, "B: una corrida con cronómetro", ha="center", fontsize=11,
            weight="bold")
    caja(ax, 2.6, 3.5, 3.6, 0.6, "correr A(x) con monedas nuevas,\ncontando sus pasos")
    caja(ax, 2.6, 2.3, 3.0, 0.6, "¿terminó en ≤ 2T pasos?", fc="#fff6e6", ec=NARANJA)
    caja(ax, 1.3, 1.0, 2.0, 0.6, "devolver su\nrespuesta (correcta)", fc="#eaf6ee", ec=VERDE)
    caja(ax, 3.9, 1.0, 2.0, 0.6, "cortarlo y\ndecir \"no sé\"", fc="#f1f3f5", ec=GRIS)
    flecha(ax, (2.6, 3.2), (2.6, 2.6))
    flecha(ax, (2.2, 2.0), (1.5, 1.3), "sí", VERDE)
    flecha(ax, (3.0, 2.0), (3.7, 1.3), "no", GRIS)
    ax.text(2.6, 0.25, "Pr[\"no sé\"] = Pr[X > 2T] ≤ E[X]/(2T) ≤ 1/2   (Markov)",
            ha="center", fontsize=9.5)

    ax.text(8.2, 4.3, "B_k: hasta k corridas de B", ha="center", fontsize=11, weight="bold")
    for i in range(3):
        x = 6.3 + 1.9 * i
        caja(ax, x, 3.0, 1.5, 0.7, f"B, corrida {i + 1 if i < 2 else 'k'}\nmonedas nuevas",
             fs=8.5)
        if i < 2:
            flecha(ax, (x + 0.78, 3.0), (x + 1.12, 3.0), "", GRIS)
            ax.text(x + 0.95, 3.5, "no sé" if i == 0 else "no sé …", fontsize=7.5,
                    color=GRIS, ha="center")
        flecha(ax, (x, 2.65), (x, 2.0), "", VERDE)
    caja(ax, 8.2, 1.6, 4.4, 0.6, "la primera respuesta que aparezca (siempre correcta)",
         fc="#eaf6ee", ec=VERDE, fs=8.5)
    ax.text(8.2, 0.75, "tiempo ≤ k · 2T;   Pr[\"no sé\"] = Π Pr[falla i | fallaron las "
            "anteriores] ≤ 2^(−k)", ha="center", fontsize=9)
    ax.text(8.2, 0.3, "(cada factor ≤ 1/2 porque las monedas de la corrida i son nuevas)",
            ha="center", fontsize=8, color="#444")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_esquema.png"), dpi=130)
    plt.close(fig)


def fig2(datos):
    tiempos, T = datos["qs"]
    tj, Tj, _ = datos["juguete"]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.2))
    a1.hist(tiempos, bins=60, color=AZUL, alpha=0.8)
    a1.axvline(T, color="black", lw=1.5, label=f"T = E[X] = {T:.0f}")
    a1.axvline(2 * T, color=ROJO, lw=2, label=f"corte 2T = {2 * T:.0f}")
    a1.set_xlim(0, 2 * T * 1.08)
    a1.set_xlabel("comparaciones X de una corrida")
    a1.set_ylabel("corridas")
    a1.set_title("Quicksort, n = 200: ninguna de 20 000 corridas llega a 2T", fontsize=10)
    a1.legend(fontsize=8)
    ts = [1 + i / 50 for i in range(51)]
    q = (Tj - 1) / (2 * Tj)
    a2.plot(ts, [1 / t for t in ts], color=ROJO, lw=2, label="Markov: 1/t")
    a2.plot(ts, [sum(x > t * T for x in tiempos) / len(tiempos) for t in ts], color=AZUL,
            label="quicksort (n = 200)")
    a2.plot(ts, [sum(x > t * Tj for x in tj) / len(tj) for t in ts], color=NARANJA,
            label=f"juguete (T = {Tj}): {q} hasta t = 2")
    a2.set_xlabel("t")
    a2.set_ylabel("Pr[X > t · T]")
    a2.set_title("La cola medida contra la cota de Markov", fontsize=10)
    a2.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_cola_y_markov.png"), dpi=130)
    plt.close(fig)


def fig3(datos):
    filas = datos["busqueda"]
    ks = [f[0] for f in filas]
    fig, ax = plt.subplots(figsize=(7.5, 4.4))
    ax.semilogy(ks, [f[4] for f in filas], "-", color=ROJO, lw=2, label="cota 2^(−k)")
    ax.semilogy(ks, [f[3] for f in filas], ":", color="black", label="exacto 0,1216^k")
    pos = [f for f in filas if f[1] > 0]
    ax.semilogy([f[0] for f in pos], [f[1] for f in pos], "o", color=AZUL, ms=7,
                label="medido, monedas nuevas")
    for f in filas:
        if f[1] == 0:
            ax.annotate("medido: 0 de 50 000", (f[0], f[3]), xytext=(f[0] - 0.9, f[3] * 0.4),
                        fontsize=8, color=AZUL, arrowprops=dict(arrowstyle="->", color=AZUL))
    ax.semilogy(ks, [f[2] for f in filas], "s-", color=NARANJA,
                label="medido, las mismas monedas en cada corrida")
    ax.set_ylim(5e-7, 1)
    ax.set_xlabel("k (número de corridas)")
    ax.set_ylabel("Pr[\"no sé\"]")
    ax.set_title("Búsqueda al azar (T = 10): repetir solo sirve con monedas nuevas",
                 fontsize=10)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_repeticiones.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    datos = experimentos()
    fig1()
    fig2(datos)
    fig3(datos)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
