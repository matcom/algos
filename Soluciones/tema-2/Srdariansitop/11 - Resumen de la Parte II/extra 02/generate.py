"""Ejercicio 2 (tema 2, clase 11): dos golosos para el árbol binario de búsqueda óptimo.

- Costo como en el capítulo 12, §2: cada clave k a profundidad d (raíz = 0) cuesta f_k (d + 1), y
  c[i][j] = min_k (c[i][k-1] + c[k][j]) + w(i, j), con c[i][i] = 0.
- Regla (i): la raíz es la clave más buscada. Regla (ii): la raíz minimiza el peso del más pesado de sus
  dos subárboles. Las dos siguen por recursión en cada lado.
- (a) Búsqueda exhaustiva de la instancia más chica (menos claves, y luego menor frecuencia máxima) con
  frecuencias distintas, y sin empates en la regla (ii) en ningún nivel, donde cada regla no da el óptimo.
  Los dos costos se comprueban con la recurrencia y enumerando todos los árboles.
- (b) La rotación que sube la clave más buscada a la raíz: qué sube, qué baja y cuánto cambia el costo.
"""
import builtins
import itertools
import os
import random
from functools import lru_cache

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
# Paleta: azul = árbol óptimo, naranja = árbol del goloso, verde = lo que sube en la rotación,
# rojo = lo que baja, gris = aristas y referencias.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"


# ---------------------------------------------------------------- la recurrencia de la §2
def abb_optimo(f):
    """c[i][j] y una raíz óptima R[i][j] para las claves i+1..j (claves numeradas desde 1)."""
    n = len(f)
    pre = [0]
    for x in f:
        pre.append(pre[-1] + x)
    c = [[0] * (n + 1) for _ in range(n + 1)]
    R = [[0] * (n + 1) for _ in range(n + 1)]
    for d in range(1, n + 1):
        for i in range(0, n - d + 1):
            j = i + d
            mejor = None
            for k in range(i + 1, j + 1):
                v = c[i][k - 1] + c[k][j]
                if mejor is None or v < mejor:
                    mejor, R[i][j] = v, k
            c[i][j] = mejor + pre[j] - pre[i]
    return c, R


def arbol_de_raices(R, i, j):
    """Árbol (raíz, izq, der) de las claves i+1..j según la tabla de raíces."""
    if i == j:
        return None
    k = R[i][j]
    return (k, arbol_de_raices(R, i, k - 1), arbol_de_raices(R, k, j))


def costo(t, f, nivel=1):
    if t is None:
        return 0
    k, a, b = t
    return f[k - 1] * nivel + costo(a, f, nivel + 1) + costo(b, f, nivel + 1)


def todos_los_arboles(i, j):
    if i == j:
        yield None
        return
    for k in range(i + 1, j + 1):
        for a in todos_los_arboles(i, k - 1):
            for b in todos_los_arboles(k, j):
                yield (k, a, b)


# ---------------------------------------------------------------- las dos reglas golosas
def goloso(f, regla, i=0, j=None, empates=None):
    """Árbol de la regla 'i' o 'ii' sobre las claves i+1..j. Anota en empates si la regla (ii) empata."""
    if j is None:
        j = len(f)
    if i == j:
        return None
    ks = range(i + 1, j + 1)
    if regla == "i":
        k = max(ks, key=lambda k: f[k - 1])
    else:
        def peor(k):
            return max(sum(f[i:k - 1]), sum(f[k:j]))
        valores = sorted(peor(k) for k in ks)
        if empates is not None and len(valores) > 1 and valores[0] == valores[1]:
            empates.append((i, j))
        k = min(ks, key=peor)
    return (k, goloso(f, regla, i, k - 1, empates), goloso(f, regla, k, j, empates))


def buscar(regla, n_max=6, f_max=12):
    for n in range(1, n_max + 1):
        for fm in range(n, f_max + 1):                  # menor frecuencia máxima primero
            hallados = []
            for f in itertools.permutations(range(1, fm + 1), n):
                if max(f) != fm:
                    continue
                empates = []
                g = goloso(list(f), regla, empates=empates)
                if regla == "ii" and empates:
                    continue
                c, _ = abb_optimo(list(f))
                if costo(g, f) > c[0][n]:
                    hallados.append(f)
            if hallados:
                # de los de menor frecuencia máxima, el de menor suma y luego lexicográfico
                return n, min(hallados, key=lambda f: (sum(f), f))
    return None


# ---------------------------------------------------------------- dibujo
def posiciones(t, x0=0, prof=0, pos=None):
    """Coordenadas en orden simétrico: x = número de la clave."""
    if pos is None:
        pos = {}
    if t is None:
        return pos
    k, a, b = t
    pos[k] = (k, -prof)
    posiciones(a, x0, prof + 1, pos)
    posiciones(b, x0, prof + 1, pos)
    return pos


def aristas(t, out=None):
    if out is None:
        out = []
    if t is None:
        return out
    k, a, b = t
    for h in (a, b):
        if h is not None:
            out.append((k, h[0]))
            aristas(h, out)
    return out


def dibujar(ax, t, f, color, titulo, sube=(), baja=()):
    pos = posiciones(t)
    for u, v in aristas(t):
        ax.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]], color=GRIS, lw=1.6, zorder=1)
    for k, (x, y) in pos.items():
        fc = color
        if k in sube:
            fc = VERDE
        elif k in baja:
            fc = ROJO
        ax.scatter([x], [y], s=900, color=fc, zorder=2, ec="white", lw=1.5)
        ax.text(x, y, str(k), ha="center", va="center", color="white", fontsize=11, weight="bold", zorder=3)
        ax.text(x, y - 0.38, f"f={f[k - 1]}", ha="center", va="top", fontsize=8, color="#333333")
    ax.set_title(titulo, fontsize=9.5)
    ax.set_xlim(0.3, len(f) + 0.7)
    ax.set_ylim(-len(f) + 0.2, 0.6)
    ax.axis("off")


def fig1(casos):
    fig, axs = plt.subplots(2, 2, figsize=(9, 6.6))
    for fila, (regla, f) in enumerate(casos):
        g = goloso(list(f), regla)
        c, R = abb_optimo(list(f))
        opt = arbol_de_raices(R, 0, len(f))
        nombre = "(i) la más buscada" if regla == "i" else "(ii) el subárbol más pesado, lo más liviano"
        dibujar(axs[fila][0], g, f, NARANJA, f"Regla {nombre}\nf = {f}: costo {costo(g, f)}")
        dibujar(axs[fila][1], opt, f, AZUL, f"Óptimo de la recurrencia de la §2\ncosto {c[0][len(f)]}")
    fig.suptitle("Las dos reglas golosas contra el óptimo (clave k en la columna k; costo = Σ f·(profundidad+1))",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_golosos_contra_optimo.png"), dpi=130)
    plt.close(fig)


def fig2(f, opt, rotado, m, p):
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.9))
    dibujar(axs[0], opt, f, AZUL, f"Óptimo, costo {costo(opt, f)}: la raíz es {p}, la más buscada es {m}")
    sube = [m]
    baja = [k for k in posiciones(rotado) if posiciones(rotado)[k][1] < posiciones(opt)[k][1]]
    dibujar(axs[1], rotado, f, AZUL,
            f"Rotar {m} a la raíz: costo {costo(rotado, f)}\nsube {m} (verde), bajan {baja} (rojo)",
            sube=sube, baja=baja)
    fig.suptitle("Cambiar las etiquetas de dos nodos no deja un ABB; la rotación sí, pero baja subárboles enteros",
                 fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_la_rotacion.png"), dpi=130)
    plt.close(fig)


def rotar_a_raiz(t, m):
    """Sube la clave m a la raíz con rotaciones simples (splay sin zig-zig)."""
    k, a, b = t
    if k == m:
        return t
    if m < k:
        a = rotar_a_raiz(a, m)
        mk, ma, mb = a
        return (mk, ma, (k, mb, b))
    b = rotar_a_raiz(b, m)
    mk, ma, mb = b
    return (mk, (k, a, ma), mb)


if __name__ == "__main__":
    casos = []
    for regla in ("i", "ii"):
        n, f = buscar(regla)
        casos.append((regla, f))
        g = goloso(list(f), regla)
        c, R = abb_optimo(list(f))
        opt = arbol_de_raices(R, 0, n)
        fuerza = min(costo(t, f) for t in todos_los_arboles(0, n))
        print(f"(a) regla ({regla}): instancia mínima n = {n}, f = {f}")
        print(f"    árbol del goloso {g}: costo {costo(g, f)}; óptimo {opt}: costo c[0][{n}] = {c[0][n]} "
              f"(enumerando los árboles: {fuerza})")
        print(f"    tabla c[i][j]: " + "; ".join(f"c[{i}][{j}]={c[i][j]}" for i in range(n + 1)
                                                for j in range(i + 1, n + 1)))
        if regla == "ii":
            for k in range(1, n + 1):
                print(f"    regla (ii), raíz {k}: izquierda {sum(f[:k - 1])}, derecha {sum(f[k:])}, "
                      f"más pesado {max(sum(f[:k - 1]), sum(f[k:]))}")
    # ¿con dos claves puede fallar la regla (i)?
    malos2 = [f for f in itertools.permutations(range(1, 30), 2)
              if costo(goloso(list(f), "i"), f) > abb_optimo(list(f))[0][0][2]]
    print(f"    con n = 2 la regla (i) falla en {len(malos2)} instancias (frecuencias 1..29)")
    # frecuencia de fallos al azar
    rng = random.Random(0)
    for regla in ("i", "ii"):
        fallos, total = 0, 0
        for _ in range(2000):
            n = rng.randint(3, 8)
            f = rng.sample(range(1, 100), n)
            c, _ = abb_optimo(f)
            total += 1
            fallos += costo(goloso(f, regla), f) > c[0][n]
        print(f"    regla ({regla}): no da el óptimo en {fallos} de {total} instancias al azar "
              f"(n de 3 a 8, frecuencias distintas en 1..99)")
    # (b) la rotación sobre la instancia de la regla (i)
    f = casos[0][1]
    n = len(f)
    c, R = abb_optimo(list(f))
    opt = arbol_de_raices(R, 0, n)
    m = max(range(1, n + 1), key=lambda k: f[k - 1])
    rotado = rotar_a_raiz(opt, m)
    print(f"(b) óptimo {opt}, raíz {opt[0]}, más buscada {m}; rotar {m} a la raíz da {rotado}, "
          f"costo {costo(rotado, f)} > {costo(opt, f)}")
    # cambiar las etiquetas de la raíz y m: misma forma, pero 2 y 3 intercambiados (ya no es un ABB)
    canje = {opt[0]: m, m: opt[0]}

    def renombrar(t):
        return None if t is None else (canje.get(t[0], t[0]), renombrar(t[1]), renombrar(t[2]))
    falso = renombrar(opt)
    orden = []

    def inorden(t):
        if t is not None:
            inorden(t[1]); orden.append(t[0]); inorden(t[2])
    inorden(falso)
    print(f"    cambiar las etiquetas {opt[0]} y {m} da {falso}: recorrido simétrico {orden} "
          f"(¿ordenado? {orden == sorted(orden)}), 'costo' {costo(falso, f)}")
    fig1(casos)
    fig2(f, opt, rotado, m, opt[0])
    guardar_salida()
