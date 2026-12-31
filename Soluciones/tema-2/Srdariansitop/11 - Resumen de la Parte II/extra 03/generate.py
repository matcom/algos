"""Ejercicio 3 (tema 2, clase 11): de Monte Carlo + verificador a Las Vegas.

- (a) El esquema: repetir M con monedas nuevas hasta que el verificador acepte. Se simula con la
  contracción de Karger sobre un ciclo de 10 vértices con aristas dobles salvo dos simples
  (corte mínimo único, de tamaño 2).
- (c) El verificador del capítulo 15, §8: n - 1 flujos máximos desde un vértice fijo, con caminos
  aumentantes por BFS. Se cuentan las aristas examinadas por una contracción (T) y por el verificador
  (T'), y el costo total del esquema contra el del verificador solo.
- (d) El algoritmo del ejercicio 7 del capítulo 8 (Las Vegas cortado en 2T, "no sé" si no termina)
  metido en el esquema de (a): se vuelve a Las Vegas con tiempo esperado a lo sumo 4T. Se mide con el
  quicksort aleatorio del capítulo 8 y con un algoritmo de cola pesada.
"""
import builtins
import math
import os
import random
from collections import deque

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

_SALIDA = []


def print(*a, **k):
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


def guardar_salida():
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")


OUT = os.path.dirname(os.path.abspath(__file__))
# Paleta: azul = medido, rojo = cota teórica, naranja = el verificador, verde = la contracción, gris = referencias.
AZUL, ROJO, NARANJA, VERDE, GRIS = "#2f6fdd", "#d64545", "#e08a1e", "#2e9e5b", "#9aa5b1"


# ---------------------------------------------------------------- el grafo
def ciclo_reforzado(n):
    """Multigrafo: el ciclo de n vértices con cada arista doble salvo {0,1} y {n/2, n/2+1}, que son simples.
    Su único corte mínimo, de tamaño 2, son esas dos aristas."""
    E = []
    for i in range(n):
        E += [(i, (i + 1) % n)] * (1 if i in (0, n // 2) else 2)
    return n, E


# ---------------------------------------------------------------- M: una contracción de Karger
def karger(n, E, rng):
    """Una corrida (capítulo 15, §9): aristas en orden al azar con unión-búsqueda. Devuelve (corte, costo)."""
    padre = list(range(n))

    def raiz(x):
        while padre[x] != x:
            padre[x] = padre[padre[x]]
            x = padre[x]
        return x
    orden = E[:]
    rng.shuffle(orden)
    comp, costo = n, 0
    for u, v in orden:
        costo += 1
        if comp == 2:
            break
        a, b = raiz(u), raiz(v)
        if a != b:
            padre[a] = b
            comp -= 1
    corte = [(u, v) for u, v in E if raiz(u) != raiz(v)]
    return corte, costo + len(E)


# ---------------------------------------------------------------- el verificador: n - 1 flujos
def flujo_max(n, E, s, t):
    """Flujo máximo con caminos más cortos (aristas no dirigidas = dos arcos de capacidad 1)."""
    cap = {}
    ady = [[] for _ in range(n)]
    for u, v in E:
        for a, b in ((u, v), (v, u)):
            if (a, b) not in cap:
                ady[a].append(b)
                ady[b].append(a)
                cap[(b, a)] = cap.get((b, a), 0)
            cap[(a, b)] = cap.get((a, b), 0) + 1
    valor, examinadas = 0, 0
    while True:
        prev = [-1] * n
        prev[s] = s
        cola = deque([s])
        while cola and prev[t] == -1:
            x = cola.popleft()
            for y in ady[x]:
                examinadas += 1
                if prev[y] == -1 and cap[(x, y)] > 0:
                    prev[y] = x
                    cola.append(y)
        if prev[t] == -1:
            return valor, examinadas
        y = t
        while y != s:
            x = prev[y]
            cap[(x, y)] -= 1
            cap[(y, x)] += 1
            y = x
        valor += 1


def lambda_global(n, E):
    total, lam = 0, None
    for u in range(1, n):
        v, ex = flujo_max(n, E, 0, u)
        total += ex
        lam = v if lam is None else min(lam, v)
    return lam, total


def verificar(n, E, corte):
    """El verificador de (c): calcula lambda con n - 1 flujos y compara. Devuelve (correcto, costo)."""
    lam, costo = lambda_global(n, E)
    return len(corte) == lam, costo + len(corte)


# ---------------------------------------------------------------- el esquema de (a)
def las_vegas(M, V, rng):
    """Repite M con monedas nuevas hasta que V acepte. Devuelve (objeto, corridas, costo)."""
    corridas, costo = 0, 0
    while True:
        corridas += 1
        x, t = M(rng)
        ok, t2 = V(x)
        costo += t + t2
        if ok:
            return x, corridas, costo


# ---------------------------------------------------------------- (d) quicksort aleatorio cortado en 2T
class Corte(Exception):
    pass


def quicksort_contado(A, rng, limite):
    cuenta = [0]

    def qs(a):
        if len(a) <= 1:
            return a
        p = a[rng.randrange(len(a))]
        men, may = [], []
        for x in a:
            if x == p:
                continue
            cuenta[0] += 1
            if cuenta[0] > limite:
                raise Corte
            (men if x < p else may).append(x)
        return qs(men) + [p] + qs(may)
    return qs(A), cuenta[0]


def cola_pesada(rng, limite):
    """Un Las Vegas de juguete con tiempo X = 2^G, Pr[G = g] = (3/4)(1/4)^g: E[X] = 3/2."""
    g = 0
    while rng.random() < 0.25:
        g += 1
    x = 2 ** g
    if x > limite:
        raise Corte
    return x


def fig1(corridas, p_med, cota):
    fig, ax = plt.subplots(figsize=(7.8, 4))
    mx = max(corridas)
    bins = range(1, min(mx, 200) + 2, 2)
    ax.hist(corridas, bins=bins, color=AZUL, alpha=.75, label=f"{len(corridas)} ejecuciones del esquema")
    media = sum(corridas) / len(corridas)
    ax.axvline(media, color=AZUL, ls="--", label=f"media medida {media:.1f}")
    ax.axvline(1 / p_med, color=VERDE, ls=":", lw=2, label=f"1/p con p medido = {1 / p_med:.1f}")
    ax.axvline(cota, color=ROJO, lw=2, label=f"1/p con la cota p ≥ 2/(n(n-1)): {cota}")
    ax.set_xlim(0, min(mx, 200) + 2)
    ax.set_xlabel("corridas de Karger hasta que el verificador acepta")
    ax.set_ylabel("ejecuciones")
    ax.set_title("El número de corridas es geométrico: su media es 1/p", fontsize=10)
    ax.legend(fontsize=8); ax.grid(alpha=.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_corridas_geometricas.png"), dpi=130)
    plt.close(fig)


def fig2(T, Tp, media_corridas, costo_medio, cota):
    fig, ax = plt.subplots(figsize=(7.8, 3.6))
    filas = [("el verificador solo (T′)", Tp, NARANJA),
             ("una contracción (T)", T, VERDE),
             (f"el esquema, medido ({media_corridas:.1f} corridas)", costo_medio, AZUL),
             (f"el esquema, cota (T + T′)/p con 1/p = {cota}", cota * (T + Tp), ROJO)]
    ys = range(len(filas))
    ax.barh(list(ys), [f[1] for f in filas], color=[f[2] for f in filas])
    for y, (_, v, _) in zip(ys, filas):
        ax.text(v * 1.1, y, f"{v:,.0f}".replace(",", " "), va="center", fontsize=8)
    ax.set_yticks(list(ys)); ax.set_yticklabels([f[0] for f in filas], fontsize=8)
    ax.set_xscale("log"); ax.set_xlim(right=cota * (T + Tp) * 8)
    ax.set_xlabel("aristas examinadas (escala logarítmica)")
    ax.set_title("El verificador ya resuelve el problema: el esquema cuesta 1/p veces más", fontsize=10)
    ax.grid(alpha=.3, axis="x")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_costo_del_esquema.png"), dpi=130)
    plt.close(fig)


def fig3(datos):
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.8))
    for ax, (nombre, T, media_A, tiempos) in zip(axs, datos):
        media = sum(tiempos) / len(tiempos)
        ax.hist(tiempos, bins=40, color=AZUL, alpha=.75)
        ax.axvline(media_A, color=VERDE, ls=":", lw=2, label=f"E[tiempo de A] medido {media_A:.1f}")
        ax.axvline(media, color=AZUL, ls="--", label=f"reiniciado, medido {media:.1f}")
        ax.axvline(4 * T, color=ROJO, lw=2, label=f"cota 4T = {4 * T:.0f}")
        ax.set_title(nombre, fontsize=9)
        ax.set_xlabel("pasos hasta responder"); ax.set_ylabel("ejecuciones")
        ax.legend(fontsize=7); ax.grid(alpha=.3)
    fig.suptitle("(d) Cortar en 2T y reiniciar devuelve un Las Vegas con tiempo esperado ≤ 4T", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_vuelta_a_las_vegas.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    rng = random.Random(0)
    n, E = ciclo_reforzado(10)
    lam, Tp = lambda_global(n, E)
    cota = math.comb(n, 2)
    print(f"grafo: ciclo de {n} vértices, aristas dobles salvo dos simples, m = {len(E)}; lambda = {lam} (corte mínimo único)")
    print(f"T' (verificador, n - 1 = {n - 1} flujos): {Tp} aristas examinadas")
    # p medido
    R = 20000
    exitos, Ts = 0, []
    for _ in range(R):
        c, t = karger(n, E, rng)
        Ts.append(t)
        exitos += len(c) == lam
    p_med = exitos / R
    T = max(Ts)
    print(f"una corrida de Karger: a lo sumo {T} aristas examinadas (2m = {2 * len(E)}); "
          f"p medido = {exitos}/{R} = {p_med:.4f}; cota 2/(n(n-1)) = {2 / (n * (n - 1)):.4f}")
    # el esquema de (a)
    corridas, costos = [], []
    for _ in range(5000):
        _, k, cst = las_vegas(lambda r: karger(n, E, r), lambda c: verificar(n, E, c), rng)
        corridas.append(k)
        costos.append(cst)
    media = sum(corridas) / len(corridas)
    print(f"(a) esquema, {len(corridas)} ejecuciones: corridas medias {media:.2f} (1/p medido = {1 / p_med:.2f}, "
          f"cota C(n,2) = {cota}); siempre devuelve un corte de tamaño lambda")
    print(f"    costo medio {sum(costos) / len(costos):,.0f}; (T + T')/p_medido = {(T + Tp) / p_med:,.0f}; "
          f"(T + T')·C(n,2) = {(T + Tp) * cota:,.0f}")
    print(f"(c) el verificador solo cuesta {Tp}; el esquema, {sum(costos) / len(costos) / Tp:.1f} veces eso en promedio")
    # (d)
    datos = []
    N = 60
    base = list(range(N))
    reps = 3000
    medidas = []
    for _ in range(reps):
        A = base[:]
        rng.shuffle(A)
        medidas.append(quicksort_contado(A, rng, float("inf"))[1])
    T_qs = 2 * N * math.log(N)
    media_qs = sum(medidas) / reps
    tiempos, cortes = [], 0
    for _ in range(reps):
        total = 0
        while True:
            A = base[:]
            rng.shuffle(A)
            try:
                _, c = quicksort_contado(A, rng, 2 * T_qs)
                total += c
                break
            except Corte:
                total += int(2 * T_qs)
                cortes += 1
        tiempos.append(total)
    print(f"(d) quicksort aleatorio, n = {N}: T = 2n ln n = {T_qs:.1f}; E[comparaciones] medido {media_qs:.1f}; "
          f"reiniciado en 2T: media {sum(tiempos) / reps:.1f} (cota 4T = {4 * T_qs:.1f}), {cortes} cortes en {reps}")
    datos.append((f"quicksort aleatorio, n = {N}, T = 2n ln n", T_qs, media_qs, tiempos))
    medidas = []
    for _ in range(100000):
        medidas.append(cola_pesada(rng, float("inf")))
    media_cp = sum(medidas) / len(medidas)
    T_cp = 1.5          # E[2^G] = sum (3/4)(1/4)^g 2^g = (3/4)/(1 - 1/2) = 3/2
    tiempos, cortes = [], 0
    for _ in range(100000):
        total = 0
        while True:
            try:
                total += cola_pesada(rng, 2 * T_cp)
                break
            except Corte:
                total += 2 * T_cp
                cortes += 1
        tiempos.append(total)
    print(f"    juguete X = 2^G: E[X] = 3/2 (medido {media_cp:.3f}); reiniciado en 2T = 3: "
          f"media {sum(tiempos) / len(tiempos):.3f} (cota 4T = 6), {cortes} cortes en 100000")
    datos.append(("juguete X = 2^G, T = E[X] = 3/2", T_cp, media_cp, tiempos))
    fig1(corridas, p_med, cota)
    fig2(T, Tp, media, sum(costos) / len(costos), cota)
    fig3(datos)
    guardar_salida()
