"""Ejercicio 6 (tema 2, clase 6): diámetro y excentricidades con aristas de longitud
positiva.

(a) alt(v) = max_c (alt(c) + l(v,c)); el diámetro es el máximo, sobre v, de la suma de
las dos mayores ramas que bajan de v. (b) arriba(c) = l(v,c) + max(arriba(v), mejor rama
de v que no sea la de c); para eso cada vértice guarda sus dos mejores ramas y de qué
hijo viene la mejor. Se compara con la fuerza bruta y con dos versiones erróneas.
"""
import builtins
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

# Paleta: rojo = camino del diámetro, azul = lo que sube (alt), ocre = lo que baja
# (arriba), gris = resto, naranja = versión con error.
ROJO, AZUL, OCRE, GRIS, NARANJA = "#d64545", "#2f6fdd", "#b8860b", "#9aa5b1", "#e08a1e"


def hijos_de(padre):
    hijos = [[] for _ in padre]
    for v in range(1, len(padre)):
        hijos[padre[v]].append(v)
    return hijos


# --- (a) diámetro en una pasada -------------------------------------------------------
def diametro(padre, l):
    """l[c] = longitud de la arista c–padre(c). Devuelve (diámetro, alt, mejor1, mejor2)."""
    n = len(padre)
    hijos = hijos_de(padre)
    alt = [0] * n
    m1, m2 = [0] * n, [0] * n             # las dos mayores ramas que bajan (0 si no hay)
    diam = 0
    for v in reversed(range(n)):
        for c in hijos[v]:
            r = alt[c] + l[c]
            if r > m1[v]:
                m1[v], m2[v] = r, m1[v]
            elif r > m2[v]:
                m2[v] = r
        alt[v] = m1[v]
        diam = max(diam, m1[v] + m2[v])
    return diam, alt, m1, m2


# --- (b) excentricidades ------------------------------------------------------------
def excentricidades(padre, l):
    n = len(padre)
    hijos = hijos_de(padre)
    _, alt, _, _ = diametro(padre, l)
    m1, m2, quien = [0] * n, [0] * n, [-1] * n
    for v in range(n):
        for c in hijos[v]:
            r = alt[c] + l[c]
            if r > m1[v]:
                m1[v], m2[v], quien[v] = r, m1[v], c
            elif r > m2[v]:
                m2[v] = r
    arriba = [0] * n                      # arriba(0) = 0: el resto del árbol es vacío
    for v in range(n):
        for c in hijos[v]:
            otra = m2[v] if quien[v] == c else m1[v]     # la mejor rama que no es la de c
            arriba[c] = l[c] + max(arriba[v], otra)
    return [max(alt[v], arriba[v]) for v in range(n)], alt, arriba, m1, m2, quien


def excentricidades_con_error(padre, l):
    """Error: baja la mejor rama de v sin excluir la de c."""
    n = len(padre)
    hijos = hijos_de(padre)
    _, alt, m1, _ = diametro(padre, l)
    arriba = [0] * n
    for v in range(n):
        for c in hijos[v]:
            arriba[c] = l[c] + max(arriba[v], m1[v])
    return [max(alt[v], arriba[v]) for v in range(n)]


def distancias_desde(padre, l, r):
    n = len(padre)
    vec = [[] for _ in range(n)]
    for v in range(1, n):
        vec[v].append((padre[v], l[v]))
        vec[padre[v]].append((v, l[v]))
    dist = [None] * n
    dist[r] = 0
    pila = [r]
    while pila:
        u = pila.pop()
        for x, d in vec[u]:
            if dist[x] is None:
                dist[x] = dist[u] + d
                pila.append(x)
    return dist


def bruta(padre, l):
    ecc = [max(distancias_desde(padre, l, r)) for r in range(len(padre))]
    return max(ecc), ecc


def comprobar(semilla=6):
    rng = random.Random(semilla)
    mal_error = 0
    for _ in range(400):
        n = rng.randint(1, 40)
        padre = [-1] + [rng.randrange(i) for i in range(1, n)]
        l = [0] + [rng.randint(1, 20) for _ in range(1, n)]
        d, ecc = bruta(padre, l)
        assert diametro(padre, l)[0] == d
        assert excentricidades(padre, l)[0] == ecc
        assert max(ecc) == d
        mal_error += excentricidades_con_error(padre, l) != ecc
    return 400, mal_error


# --- figuras -------------------------------------------------------------------------
PADRE = [-1, 0, 0, 1, 1, 3, 4, 5, 7]     # la forma del ejercicio 1
L = [0, 2, 9, 3, 1, 4, 6, 2, 5]           # L[v] = longitud de la arista v–padre(v)


def posiciones(padre):
    hijos = hijos_de(padre)
    pos, sig = {}, [0]

    def ubicar(v, prof):
        if not hijos[v]:
            pos[v] = (2.8 * sig[0], -prof)
            sig[0] += 1
        else:
            for c in hijos[v]:
                ubicar(c, prof + 1)
            xs = [pos[c][0] for c in hijos[v]]
            pos[v] = (sum(xs) / len(xs), -prof)
    ubicar(0, 0)
    return pos


def camino_diametro(padre, l):
    d, ecc = bruta(padre, l)
    n = len(padre)
    for a in range(n):
        dist = distancias_desde(padre, l, a)
        b = max(range(n), key=lambda x: dist[x])
        if dist[b] == d:
            # reconstruye el camino a–b por los padres
            def ancestros(x):
                r = [x]
                while padre[r[-1]] != -1:
                    r.append(padre[r[-1]])
                return r
            pa, pb = ancestros(a), ancestros(b)
            comun = next(x for x in pa if x in pb)
            ruta = pa[:pa.index(comun) + 1] + list(reversed(pb[:pb.index(comun)]))
            return d, ruta
    return d, [0]


def dibujar(ax, etiquetas, resaltadas, titulo, colores=None):
    pos = posiciones(PADRE)
    for v in range(1, len(PADRE)):
        (x1, y1), (x2, y2) = pos[v], pos[PADRE[v]]
        en = (v, PADRE[v]) in resaltadas or (PADRE[v], v) in resaltadas
        ax.plot([x1, x2], [y1, y2], color=ROJO if en else "#bbb", lw=4 if en else 1.5,
                zorder=1)
        ax.text((x1 + x2) / 2 - .2, (y1 + y2) / 2, str(L[v]), fontsize=8, color="#555",
                ha="right")
    for v, (x, y) in pos.items():
        ax.add_patch(plt.Circle((x, y), .25, color=(colores or {}).get(v, "#333"), zorder=2))
        ax.text(x, y, str(v), ha="center", va="center", color="white", zorder=3)
        if v in etiquetas:
            ax.text(x + .32, y, etiquetas[v][0], fontsize=8, va="center",
                    color=etiquetas[v][1])
    ax.set_xlim(-.6, 11.6)
    ax.set_ylim(-5.6, .6)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(titulo, fontsize=10)


def fig1(alt, m1, m2, d, ruta):
    fig, ax = plt.subplots(figsize=(8.5, 6.2))
    aristas = set(zip(ruta, ruta[1:]))
    dibujar(ax, {v: (f"alt {alt[v]}; ramas {m1[v]}, {m2[v]}", AZUL) for v in range(9)},
            aristas, f"(a) diámetro = {d}: el camino {ruta} (rojo).\n"
                     "Su vértice más alto suma sus dos mejores ramas")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_diametro.png"), dpi=130)
    plt.close(fig)


def fig2(ecc, arriba):
    fig, ax = plt.subplots(figsize=(8.5, 6.2))
    dibujar(ax, {v: (f"exc {ecc[v]} (arriba {arriba[v]})", OCRE) for v in range(9)}, set(),
            "(b) excentricidad = max(alt, arriba) en cada vértice")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_excentricidades.png"), dpi=130)
    plt.close(fig)


def fig3(ecc, ecc_mal):
    fig, ax = plt.subplots(figsize=(7.5, 3.4))
    vs = list(range(9))
    ax.bar([v - .2 for v in vs], ecc, width=.4, color=OCRE, label="correcta (dos mejores ramas)")
    ax.bar([v + .2 for v in vs], ecc_mal, width=.4, color=NARANJA,
           label="con error (baja la mejor rama sin excluir la de c)")
    for v in vs:
        if ecc[v] != ecc_mal[v]:
            ax.text(v + .2, ecc_mal[v] + .3, "✗", ha="center", color=ROJO)
    ax.set_xticks(vs)
    ax.set_xlabel("vértice")
    ax.set_ylabel("excentricidad")
    ax.set_ylim(0, 42)
    ax.legend(fontsize=8, loc="upper left")
    ax.set_title("Si la mejor rama de v es la de c, bajarla a c cuenta el camino c → v → c",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_error.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    d, alt, m1, m2 = diametro(PADRE, L)
    ecc, alt, arriba, m1, m2, quien = excentricidades(PADRE, L)
    db, eccb = bruta(PADRE, L)
    print("longitudes (arista v–padre(v)):", L)
    print("alt:   ", alt)
    print("mejor1:", m1, " mejor2:", m2, " hijo de la mejor:", quien)
    _, ruta = camino_diametro(PADRE, L)
    print("diámetro:", d, " fuerza bruta:", db, " camino:", ruta)
    print("arriba:", arriba)
    print("excentricidad:", ecc, " fuerza bruta:", eccb)
    mal = excentricidades_con_error(PADRE, L)
    print("versión con error:", mal, " vértices mal:", [v for v in range(9) if mal[v] != ecc[v]])
    N, merr = comprobar()
    print("árboles al azar: diámetro y excentricidades correctos en", N, "de", N,
          "; la versión con error falla en", merr)
    fig1(alt, m1, m2, d, ruta); fig2(ecc, arriba); fig3(ecc, mal)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
