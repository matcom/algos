"""Ejercicio 3 (tema 3, clase 5): kernel de Buss para vertex cover con parámetro k.

- kernel(n, aristas, k): mete en el cover cada vértice de grado mayor que el parámetro actual (con cubetas por grado,
  en O(n + m)), borra los aislados y responde "no" si quedan más de k'^2 aristas o si el parámetro se hace negativo.
- cover_k como en la §7 (ramifica en los dos extremos de la primera arista), y la fuerza bruta.
- Comprobaciones al azar: (a) un vértice de grado > k está en todo cover de tamaño <= k; la respuesta del kernel
  coincide con la fuerza bruta; m' <= k'^2 y n' <= 2k'^2 en los kernels que no se rechazan.
- Ejemplo de la prosa: estrella de centro a con 5 hojas más un ciclo de 4, con k = 3 y k = 2.
- Medición: cover_k solo contra kernel + cover_k en un grafo de n = 3000 con estrellas grandes y un emparejamiento.
"""
import builtins
import itertools
import os
import random
import time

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
# Paleta: rojo = metido en el cover por la regla (a), gris = borrado por aislado, azul = queda en el kernel,
# verde = respuesta sí, naranja = respuesta no.
ROJO, GRIS, AZUL, VERDE, NARANJA = "#d64545", "#9aa5b1", "#2f6fdd", "#2e9e5b", "#e08a1e"


def cover_k(aristas, k, cuenta=None):
    """La de la §7: ramifica en los dos extremos de la primera arista."""
    if cuenta is not None:
        cuenta[0] += 1
    if not aristas:
        return True
    if k == 0:
        return False
    u, v = aristas[0]
    for x in (u, v):
        resto = [(a, b) for a, b in aristas if a != x and b != x]
        if cover_k(resto, k - 1, cuenta):
            return True
    return False


def cover_bruta(n, aristas, k):
    for r in range(min(k, n) + 1):
        for C in itertools.combinations(range(n), r):
            s = set(C)
            if all(a in s or b in s for a, b in aristas):
                return True
    return False


def kernel(n, aristas, k):
    """Devuelve (estado, forzados, aristas', k'). estado: 'no' o 'kernel'. Cubetas por grado: O(n + m)."""
    ady = [[] for _ in range(n)]
    for a, b in aristas:
        ady[a].append(b)
        ady[b].append(a)
    grado = [len(x) for x in ady]
    cubeta = [set() for _ in range(n)]          # cubeta[d] = vértices vivos de grado d
    for v in range(n):
        cubeta[grado[v]].add(v)
    vivo = [True] * n
    forzados = []
    gmax = max(grado, default=0)
    while True:
        while gmax > 0 and not cubeta[gmax]:
            gmax -= 1                             # el grado máximo solo baja: el puntero avanza O(n) en total
        if gmax <= k:
            break
        if k == 0:                                # habría que meter un vértice más con presupuesto 0
            return "no", forzados, None, -1
        v = cubeta[gmax].pop()
        vivo[v] = False
        forzados.append(v)
        k -= 1
        for u in ady[v]:
            if vivo[u]:
                cubeta[grado[u]].discard(u)
                grado[u] -= 1
                cubeta[grado[u]].add(u)
    resto = [(a, b) for a, b in aristas if vivo[a] and vivo[b]]
    if len(resto) > k * k:
        return "no", forzados, resto, k
    return "kernel", forzados, resto, k


def resolver(n, aristas, k, cuenta=None):
    estado, _, resto, k2 = kernel(n, aristas, k)
    if estado == "no":
        return False
    return cover_k(resto, k2, cuenta)


def grafo_azar(rng, n, p):
    return [(a, b) for a in range(n) for b in range(a + 1, n) if rng.random() < p]


def comprobar():
    rng = random.Random(0)
    T = 3000
    fallos_a = fallos_kernel = fallos_cota = 0
    casos_a = no_por_aristas = no_por_k = kern_si = 0
    puntos = []
    for _ in range(T):
        n = rng.randint(1, 9)
        A = grafo_azar(rng, n, rng.choice([0.2, 0.4, 0.6]))
        if rng.random() < 0.4:                      # estrellas pegadas para que haya grados altos
            c = rng.randrange(n)
            A = sorted(set(A) | {(min(c, x), max(c, x)) for x in range(n) if x != c})
        k = rng.randint(0, 4)
        gr = [0] * n
        for a, b in A:
            gr[a] += 1
            gr[b] += 1
        # (a): todo cover de tamaño <= k contiene a los de grado > k
        altos = {v for v in range(n) if gr[v] > k}
        if altos:
            for r in range(k + 1):
                for C in itertools.combinations(range(n), r):
                    s = set(C)
                    if all(a in s or b in s for a, b in A):
                        casos_a += 1
                        fallos_a += not altos <= s
        bruta = cover_bruta(n, A, k)
        estado, forz, resto, k2 = kernel(n, A, k)
        fallos_kernel += resolver(n, A, k) != bruta
        if resto is not None:
            puntos.append((k2, len(resto), bruta))
        if estado == "no":
            if resto is None:
                no_por_k += 1
            else:
                no_por_aristas += 1
        else:
            vivos = {x for e in resto for x in e}
            if bruta:
                kern_si += 1
                fallos_cota += len(resto) > k2 * k2 or len(vivos) > 2 * k2 * k2
    print("Grafos al azar:", T, "(n <= 9, k <= 4)")
    print("(a) covers de tamaño <= k revisados con algún vértice de grado > k:", casos_a, " sin ese vértice:", fallos_a)
    print("kernel + cover_k distinto de la fuerza bruta:", fallos_kernel)
    print("rechazados por parámetro negativo:", no_por_k, " por más de k'^2 aristas:", no_por_aristas)
    print("kernels con respuesta sí:", kern_si, " con m' > k'^2 o n' > 2k'^2:", fallos_cota)
    return puntos


EJ_N = 12           # a = 0, hojas 1..5, ciclo 6-7-8-9-10-11
EJ_A = [(0, x) for x in range(1, 6)] + [(6 + i, 6 + (i + 1) % 6) for i in range(6)]
NOMBRES = ["a", "1", "2", "3", "4", "5", "c1", "c2", "c3", "c4", "c5", "c6"]
EJ_K = (4, 3)


def ejemplo():
    for k in EJ_K:
        estado, forz, resto, k2 = kernel(EJ_N, EJ_A, k)
        resto = resto or []
        print("Ejemplo k = %d: forzados %s, k' = %d, aristas que quedan %d, k'^2 = %d, estado %s, respuesta %s,"
              " fuerza bruta %s" % (k, [NOMBRES[v] for v in forz], k2, len(resto), k2 * k2, estado,
                                    resolver(EJ_N, EJ_A, k), cover_bruta(EJ_N, EJ_A, k)))


def fig1():
    pos = {0: (0, 0)}
    import math
    for i in range(1, 6):
        ang = math.pi / 2 + 2 * math.pi * (i - 1) / 5
        pos[i] = (1.3 * math.cos(ang), 1.3 * math.sin(ang))
    for j in range(6, 12):
        ang = math.pi / 2 - 2 * math.pi * (j - 6) / 6
        pos[j] = (3.6 + 1.1 * math.cos(ang), 1.1 * math.sin(ang))
    fig, axs = plt.subplots(1, 3, figsize=(13, 3.6))
    for ax, k in zip(axs[1:], EJ_K):
        estado, forz, resto, k2 = kernel(EJ_N, EJ_A, k)
        vivos = {x for e in resto for x in e}
        for a, b in EJ_A:
            en = (a, b) in resto
            ax.plot([pos[a][0], pos[b][0]], [pos[a][1], pos[b][1]], color=AZUL if en else GRIS,
                    lw=2 if en else 1, ls="-" if en else ":")
        for v in range(EJ_N):
            col = ROJO if v in forz else (AZUL if v in vivos else GRIS)
            ax.scatter(*pos[v], s=480, fc="white", ec=col, lw=2.2, zorder=3)
            ax.text(*pos[v], NOMBRES[v], ha="center", va="center", fontsize=10, zorder=4)
        res = "sí" if resolver(EJ_N, EJ_A, k) else "no"
        motivo = ("%d aristas > k'^2 = %d: NO" % (len(resto), k2 * k2)) if estado == "no" else \
            ("%d aristas <= k'^2 = %d: cover_k(G', %d) = %s" % (len(resto), k2 * k2, k2, res))
        ax.set_title("k = %d: a entra (grado 5 > %d), k' = %d\n%s" % (k, k, k2, motivo), fontsize=9.5,
                     color=VERDE if res == "sí" else NARANJA)
        ax.set_aspect("equal")
        ax.axis("off")
    ax = axs[0]
    for a, b in EJ_A:
        ax.plot([pos[a][0], pos[b][0]], [pos[a][1], pos[b][1]], color="black", lw=1.3)
    for v in range(EJ_N):
        ax.scatter(*pos[v], s=480, fc="white", ec="black", lw=1.5, zorder=3)
        ax.text(*pos[v], NOMBRES[v], ha="center", va="center", fontsize=10, zorder=4)
    ax.set_title("G: estrella de 5 hojas + ciclo de 6\n(vertex cover mínimo = 4)", fontsize=9.5)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.text(0.5, 0.02, "rojo: metido por la regla (a)   gris punteado: borrado (aislado o arista cubierta)"
             "   azul: el kernel G'", ha="center", fontsize=9)
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    fig.savefig(os.path.join(OUT, "fig1_kernel_ejemplo.png"), dpi=130)
    plt.close(fig)


def fig2(puntos):
    fig, ax = plt.subplots(figsize=(7, 4.5))
    rng = random.Random(3)
    for k2, m2, si in puntos:
        ax.scatter(k2 + rng.uniform(-0.18, 0.18), m2, s=12, alpha=0.5, color=VERDE if si else NARANJA)
    xs = [x / 10 for x in range(0, 46)]
    ax.plot(xs, [x * x for x in xs], color="black", lw=1.5, label="m' = k'^2")
    ax.scatter([], [], color=VERDE, label="respuesta sí")
    ax.scatter([], [], color=NARANJA, label="respuesta no")
    ax.set_xlabel("parámetro k' del kernel")
    ax.set_ylabel("aristas m' del kernel")
    ax.set_title("Grafo que deja la regla (a): con respuesta sí, nunca más de k'^2 aristas", fontsize=10)
    ax.legend(fontsize=9)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_aristas_kernel.png"), dpi=130)
    plt.close(fig)


def instancia_medicion(n, k):
    """k//2 centros con 40 hojas propias cada uno, más un emparejamiento de k - k//2 + 1 aristas, en n vértices.
    El cover mínimo tiene k + 1 vértices, así que la pregunta por k tiene respuesta no."""
    h = k // 2
    A, nxt = [], 0
    for _ in range(h):
        c = nxt
        nxt += 1
        for _ in range(40):
            A.append((c, nxt))
            nxt += 1
    for _ in range(k - h + 1):
        A.append((nxt, nxt + 1))
        nxt += 2
    assert nxt <= n
    return A


def fig3():
    n = 3000
    filas = []
    print("Medición: n = %d; k//2 centros de 40 hojas + emparejamiento de k - k//2 + 1 aristas; se pregunta por k" % n)
    print("k | m | nodos cover_k solo | s cover_k solo | k' | aristas kernel | nodos kernel+cover_k | s kernel+cover_k")
    for k in (4, 6, 8, 10, 12, 14):
        A = instancia_medicion(n, k)
        c1 = [0]
        t = time.perf_counter()
        r1 = cover_k(A, k, c1)
        t1 = time.perf_counter() - t
        c2 = [0]
        t = time.perf_counter()
        r2 = resolver(n, A, k, c2)
        t2 = time.perf_counter() - t
        assert r1 == r2 == False
        _, _, resto, k2 = kernel(n, A, k)
        filas.append((k, t1, t2))
        print("%2d | %d | %d | %.3f | %d | %d | %d | %.4f" % (k, len(A), c1[0], t1, k2, len(resto), c2[0], t2))
    fig, ax = plt.subplots(figsize=(7, 4.3))
    ax.semilogy([f[0] for f in filas], [f[1] for f in filas], "o-", color=NARANJA, label="cover_k solo")
    ax.semilogy([f[0] for f in filas], [f[2] for f in filas], "s-", color=AZUL, label="kernel + cover_k")
    ax.set_xlabel("parámetro k (respuesta no: el cover mínimo es k + 1)")
    ax.set_ylabel("segundos (escala log)")
    ax.set_title("n = %d: k/2 estrellas de 40 hojas + un emparejamiento" % n, fontsize=10)
    ax.legend(fontsize=9)
    ax.grid(alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_medicion.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    ejemplo()
    pts = comprobar()
    fig1()
    fig2(pts)
    fig3()
    guardar_salida()
