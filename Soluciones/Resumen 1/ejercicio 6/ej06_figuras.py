"""
Genera las figuras del ejercicio 6 (PNG, en esta misma carpeta).

    python3 ej06_figuras.py
"""

import os
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from ej06_busqueda import (
    Matriz, binaria_por_filas, caso_aleatorio, celdas_criticas, con_x_en, escalera,
    escalera_con_presupuesto, adversario, matriz_adversaria, matriz_aleatoria, x_adversario,
)

AQUI = os.path.dirname(os.path.abspath(__file__))
AZUL, NARANJA, VERDE, GRIS, ROJO = "#1f6f8b", "#d1661a", "#3a8f5c", "#6b7280", "#b3243c"
CLARO_AZUL, CLARO_NARANJA = "#cfe5ee", "#f6dcc8"

plt.rcParams.update({"font.size": 10, "figure.dpi": 130})


def guardar(fig, nombre):
    ruta = os.path.join(AQUI, nombre)
    fig.savefig(ruta, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("escrita", ruta)


def dibujar_matriz(ax, A, colores=None, bordes=None, texto_extra=None, fuente=9):
    """Cuadrícula con los valores. colores[(i,j)] = color de fondo, bordes[(i,j)] = color de borde."""
    n = len(A)
    colores, bordes, texto_extra = colores or {}, bordes or {}, texto_extra or {}
    for i in range(n):
        for j in range(n):
            ax.add_patch(Rectangle((j, n - 1 - i), 1, 1, facecolor=colores.get((i, j), "white"),
                                   edgecolor=bordes.get((i, j), "#c9ced6"),
                                   lw=2.4 if (i, j) in bordes else 0.8, zorder=2 if (i, j) in bordes else 1))
            ax.text(j + 0.5, n - 1 - i + 0.5, str(A[i][j]), ha="center", va="center", fontsize=fuente,
                    color=texto_extra.get((i, j), "black"), zorder=3,
                    bbox=dict(facecolor=colores.get((i, j), "white"), edgecolor="none", pad=0.6))
    ax.set_xlim(-0.1, n + 0.1)
    ax.set_ylim(-0.1, n + 0.1)
    ax.set_aspect("equal")
    ax.axis("off")


# ---------------------------------------------------------------------------
# Figura 1: el adversario. N0 y una instancia M_c, con las dos diagonales críticas.
# ---------------------------------------------------------------------------
def figura_adversario():
    n = 6
    x = x_adversario(n)
    A0 = matriz_adversaria(n)
    criticas = set(celdas_criticas(n))
    colores = {}
    for i in range(n):
        for j in range(n):
            d = i + j
            colores[(i, j)] = CLARO_AZUL if d <= n - 2 else CLARO_NARANJA
    bordes = {c: (AZUL if (c[0] + c[1]) == n - 2 else NARANJA) for c in criticas}

    fig, axs = plt.subplots(1, 3, figsize=(15.5, 5.6))

    # (a) N0 con la numeración de las consultas de la escalera
    ax = axs[0]
    dibujar_matriz(ax, A0, colores, bordes)
    M = Matriz(A0, x)
    escalera(M)
    for k, (i, j) in enumerate(M.consultas, 1):
        ax.text(j + 0.86, n - 1 - i + 0.16, str(k), ha="center", va="center", fontsize=7.5, color=ROJO,
                fontweight="bold", zorder=4)
    xs = [j + 0.5 for (i, j) in M.consultas]
    ys = [n - 1 - i + 0.5 for (i, j) in M.consultas]
    ax.plot(xs, ys, color=ROJO, lw=1.6, alpha=0.45, zorder=2.5)
    ax.set_title(f"(a) La instancia $N_0$ (n = {n}, x = {x}): no hay x\n"
                 "azul: < x   naranja: > x   rojo: orden de consulta", fontsize=10)

    # (b) M_c con x en una celda de la diagonal n-1
    ax = axs[1]
    c = (3, 2)
    A1 = con_x_en(n, c)
    colores1 = dict(colores)
    colores1[c] = "#f3c6cf"
    dibujar_matriz(ax, A1, colores1, {c: ROJO}, {c: ROJO})
    ax.set_title(f"(b) $M_c$ con c = {c}: igual que $N_0$ salvo en c, donde ahora vale x = {x}\n"
                 "(sigue siendo estricta en filas y columnas)", fontsize=10)

    # (c) las dos familias de celdas críticas
    ax = axs[2]
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis("off")
    texto = [
        ("Por qué las 2n − 1 celdas de las dos diagonales", 9.5, 11, "bold", "black"),
        ("d = i + j = n − 2   (n − 1 celdas, borde azul)", 8.2, 10, "normal", AZUL),
        ("  valen n − 2 < x; su vecino de abajo y el de la derecha\n  valen > x. Subirlas a x no rompe el orden.", 7.3, 9.3, "normal", "black"),
        ("d = i + j = n − 1   (n celdas, borde naranja)", 5.6, 10, "normal", NARANJA),
        ("  valen > x; su vecino de arriba y el de la izquierda\n  valen < x. Bajarlas a x no rompe el orden.", 4.7, 9.3, "normal", "black"),
        ("Cualquier otra celda tiene un vecino que la\nobliga: poner x ahí rompe el orden (test).", 2.7, 9.3, "normal", GRIS),
        ("Total: (n − 1) + n = 2n − 1 celdas, y el algoritmo\nque no mira una de ellas no distingue $N_0$ de $M_c$.", 0.8, 9.5, "bold", ROJO),
    ]
    for t, y, fs, w, col in texto:
        ax.text(0, y, t, fontsize=fs, fontweight=w, color=col, va="center", ha="left")
    guardar(fig, "ej06_fig1_adversario.png")


# ---------------------------------------------------------------------------
# Figura 2: el rectángulo vivo que se achica (el invariante en acción)
# ---------------------------------------------------------------------------
def figura_rectangulo():
    n = 7
    rng = random.Random(8)
    A = matriz_aleatoria(n, rng)
    x = A[4][1]                                          # está; la escalera lo encuentra
    pasos, i, j = [], 0, n - 1
    while i < n and j >= 0:
        r = (x > A[i][j]) - (x < A[i][j])
        pasos.append((i, j, r))
        if r == 0:
            break
        if r < 0:
            j -= 1
        else:
            i += 1
    n_pasos = len(pasos)
    instantes = sorted({0, n_pasos // 3, (2 * n_pasos) // 3, n_pasos - 1})

    fig, axs = plt.subplots(1, len(instantes), figsize=(4.0 * len(instantes), 4.5))
    for ax, t in zip(axs, instantes):
        i, j, r = pasos[t]
        colores = {(a, b): "#e8edf2" for a in range(n) for b in range(n)}
        for a in range(i, n):
            for b in range(0, j + 1):
                colores[(a, b)] = CLARO_AZUL
        colores[(i, j)] = "#f3c6cf"
        encontrada = [(a, b) for a in range(n) for b in range(n) if A[a][b] == x][0]
        bordes = {encontrada: VERDE}
        dibujar_matriz(ax, A, colores, bordes, fuente=8.5)
        simbolo = {-1: "x < A[i][j]  →  se va la columna", 0: "x = A[i][j]  →  ¡está!",
                   1: "x > A[i][j]  →  se va la fila"}[r]
        ax.set_title(f"vuelta {t + 1}: celda ({i}, {j}), potencial Φ = {(n - i) + (j + 1)}\n{simbolo}",
                     fontsize=9.5)
    fig.suptitle(f"Buscando x = {x} (borde verde) en una matriz 7×7. Azul: el rectángulo donde "
                 "todavía puede estar x. Rosa: la celda que se compara.", y=1.02, fontsize=10.5)
    guardar(fig, "ej06_fig2_rectangulo.png")


# ---------------------------------------------------------------------------
# Figura 3: costos medidos
# ---------------------------------------------------------------------------
def figura_costos():
    tamanos = [2, 4, 8, 16, 32, 64, 128, 256, 512, 1024]
    bruta, binaria, peor_escalera, media_escalera = [], [], [], []
    rng = random.Random(9)
    for n in tamanos:
        N0 = matriz_adversaria(n)
        x = x_adversario(n)
        M = Matriz(N0, x); fuerza_bruta_cuenta = n * n          # sobre N0 mira todo
        bruta.append(fuerza_bruta_cuenta)
        M = Matriz(N0, x); binaria_por_filas(M); binaria.append(M.costo)
        M = Matriz(N0, x); escalera(M); peor_escalera.append(M.costo)
        pruebas = 400 if n <= 64 else 60 if n <= 256 else 0
        if pruebas:
            c = 0
            for _ in range(pruebas):
                A, xx = caso_aleatorio(n, rng)
                M = Matriz(A, xx); escalera(M); c += M.costo
            media_escalera.append(c / pruebas)
        else:
            media_escalera.append(None)

    fig, ax = plt.subplots(figsize=(8.8, 5.4))
    ax.loglog(tamanos, bruta, "o-", color=GRIS, lw=2, label="fuerza bruta: $n^2$")
    ax.loglog(tamanos, binaria, "s-", color=NARANJA, lw=2, label="búsqueda binaria por filas: $\\Theta(n\\log n)$")
    ax.loglog(tamanos, peor_escalera, "D-", color=ROJO, lw=2.4, label="escalera, peor caso (sobre $N_0$): $2n-1$")
    pares = [(n, m) for n, m in zip(tamanos, media_escalera) if m is not None]
    ax.loglog([p[0] for p in pares], [p[1] for p in pares], "^--", color=VERDE, lw=1.6,
              label="escalera, promedio sobre pruebas al azar")
    ax.loglog(tamanos, [2 * n - 1 for n in tamanos], ":", color="black", lw=1.2,
              label="cota inferior: $2n-1$ (ningún algoritmo baja de ahí)")
    ax.set_xlabel("n (la matriz es n×n)")
    ax.set_ylabel("comparaciones con x en la instancia adversaria $N_0$")
    ax.set_title("Costo medido (sobre $N_0$, salvo la línea verde): la escalera coincide con la cota")
    ax.grid(alpha=0.25, which="both")
    ax.legend(frameon=False, fontsize=9, loc="upper left")
    ax.spines[["top", "right"]].set_visible(False)
    guardar(fig, "ej06_fig3_costos.png")


# ---------------------------------------------------------------------------
# Figura 4: lo que ven las pruebas al azar y lo que ve el adversario
# ---------------------------------------------------------------------------
def figura_deteccion():
    n = 30
    pruebas = 3000
    presupuestos = list(range(0, 2 * n + 1, 1))
    rng = random.Random(10)
    casos = [caso_aleatorio(n, rng) for _ in range(pruebas)]
    tasa_azar, tasa_adv = [], []
    for k in presupuestos:
        alg = escalera_con_presupuesto(k)
        malos = 0
        for A, x in casos:
            M = Matriz(A, x)
            if alg(M) != M.contiene_x():
                malos += 1
        tasa_azar.append(100 * malos / pruebas)
        tasa_adv.append(100 if adversario(alg, n)[0] == "contraejemplo" else 0)

    fig, ax = plt.subplots(figsize=(9.4, 5.2))
    ax.plot(presupuestos, tasa_adv, color=ROJO, lw=2.6, drawstyle="steps-post",
            label="el adversario encuentra un contraejemplo (con una sola corrida)")
    ax.plot(presupuestos, tasa_azar, color=AZUL, lw=2.2, marker="o", ms=3.2,
            label=f"pruebas al azar: % de casos en que se equivoca ({pruebas} casos)")
    ax.axvline(2 * n - 1, color="black", ls=":", lw=1.2)
    ax.text(2 * n - 1 + 0.6, 55, "2n − 1 = 59\n(la escalera completa)", fontsize=9)
    ax.axvline(2 * n - 2, color=GRIS, ls="--", lw=1)
    ax.annotate(f"con 2n − 2 = {2 * n - 2}:\nal azar, {tasa_azar[2 * n - 2]:.2f} % de fallos;\nel adversario, 100 %",
                xy=(2 * n - 2, 100), xytext=(38, 40), fontsize=9,
                arrowprops=dict(arrowstyle="->", color=GRIS))
    ax.set_xlabel("presupuesto k: la escalera se rinde y responde 'no' tras k comparaciones (n = 30)")
    ax.set_ylabel("%")
    ax.set_ylim(-3, 108)
    ax.set_title("Un presupuesto menor que 2n − 1 está mal siempre, pero las pruebas al azar casi no lo ven")
    ax.legend(frameon=False, fontsize=9, loc="upper left", bbox_to_anchor=(0.0, 0.88))
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(alpha=0.25)
    guardar(fig, "ej06_fig4_deteccion.png")


if __name__ == "__main__":
    figura_adversario()
    figura_rectangulo()
    figura_costos()
    figura_deteccion()
