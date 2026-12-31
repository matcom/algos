"""Ejercicio 1 (tema 3, clase 5): traza de mochila_bb sobre pesos (8, 8, 2, 6, 10), valores (9, 8, 14, 15, 6), W = 17.

- mochila_bb como en la §2 y la §3: objetos ordenados por densidad v/p decreciente, cota de la mochila
  fraccionaria, primero la rama "tomar" (solo si cabe) y después "no tomar", poda si c <= mejor en un nodo interno,
  y cada llamada cuenta como un nodo visitado.
- Registra cada nodo (profundidad, capacidad, ganado, cota, mejor al entrar, podado o no) para dibujar el árbol.
- Compara con la fuerza bruta (las 2^5 = 32 elecciones) y con la versión sin poda.
"""
import builtins
import itertools
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

_SALIDA = []


def print(*a, **k):
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


def guardar_salida():
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")


OUT = os.path.dirname(os.path.abspath(__file__))
# Paleta: azul = nodo abierto, rojo = nodo podado, verde = camino del óptimo, gris = hoja, naranja = nodo actual.
AZUL, ROJO, VERDE, GRIS, NARANJA = "#2f6fdd", "#d64545", "#2e9e5b", "#9aa5b1", "#e08a1e"

PESOS = [8, 8, 2, 6, 10]
VALORES = [9, 8, 14, 15, 6]
W = 17


def mochila_bb(pesos, valores, W, ordenar=True, podar=True, registro=None):
    n = len(pesos)
    orden = sorted(range(n), key=lambda i: valores[i] / pesos[i], reverse=True) if ordenar else list(range(n))
    p = [pesos[i] for i in orden]
    v = [valores[i] for i in orden]
    mejor, nodos = 0, 0

    def cota(i, cap):
        total = 0
        for j in range(i, n):
            if p[j] <= cap:
                cap -= p[j]
                total += v[j]
            else:
                return total + v[j] * cap / p[j]
        return total

    def rama(i, cap, val, padre, etiqueta):
        nonlocal mejor, nodos
        nodos += 1
        yo = nodos
        mejor = max(mejor, val)
        c = val + cota(i, cap) if i < n else val
        podado = i < n and podar and c <= mejor
        if registro is not None:
            registro.append(dict(id=yo, padre=padre, i=i, cap=cap, val=val, cota=c, mejor=mejor,
                                 podado=podado, etiqueta=etiqueta))
        if i == n or podado:
            return
        if p[i] <= cap:
            rama(i + 1, cap - p[i], val + v[i], yo, "+%d" % orden[i])
        rama(i + 1, cap, val, yo, "-%d" % orden[i])

    rama(0, W, 0, None, "raíz")
    return mejor, nodos, orden


def fuerza_bruta(pesos, valores, W):
    n = len(pesos)
    mejor, arg = 0, ()
    for r in range(n + 1):
        for S in itertools.combinations(range(n), r):
            if sum(pesos[i] for i in S) <= W and sum(valores[i] for i in S) > mejor:
                mejor, arg = sum(valores[i] for i in S), S
    return mejor, arg


REG = []
MEJOR, NODOS, ORDEN = mochila_bb(PESOS, VALORES, W, registro=REG)
OPT, ARG = fuerza_bruta(PESOS, VALORES, W)
_, NODOS_SIN, _ = mochila_bb(PESOS, VALORES, W, podar=False)
POR_ID = {r["id"]: r for r in REG}


def fmt(x):
    return ("%.2f" % x).rstrip("0").rstrip(".") if isinstance(x, float) else str(x)


def informe():
    print("Orden por densidad (índices 1..5 del enunciado):",
          [(i + 1, PESOS[i], VALORES[i], round(VALORES[i] / PESOS[i], 3)) for i in ORDEN])
    print("id | prof | decisión | cap | ganado | cota | mejor | podado")
    for r in REG:
        et = r["etiqueta"]
        if et != "raíz":
            et = ("toma " if et[0] == "+" else "no toma ") + "o%d" % (int(et[1:]) + 1)
        print("%2d | %d | %-10s | %2d | %2d | %s | %d | %s" % (
            r["id"], r["i"], et, r["cap"], r["val"], fmt(r["cota"]), r["mejor"], "sí" if r["podado"] else "no"))
    print("mejor =", MEJOR, " nodos visitados =", NODOS, " podados =", sum(r["podado"] for r in REG),
          " hojas (i = n) =", sum(r["i"] == 5 for r in REG))
    print("fuerza bruta: óptimo =", OPT, "con objetos", [i + 1 for i in ARG])
    print("sin poda: nodos =", NODOS_SIN)
    assert MEJOR == OPT


def posiciones():
    """x por orden de hojas del recorrido (in-order de hojas), y = -profundidad."""
    hijos = {r["id"]: [] for r in REG}
    for r in REG:
        if r["padre"] is not None:
            hijos[r["padre"]].append(r["id"])
    pos, cont = {}, [0]

    def dfs(u):
        if not hijos[u]:
            pos[u] = cont[0]
            cont[0] += 1
        else:
            for h in hijos[u]:
                dfs(h)
            pos[u] = sum(pos[h] for h in hijos[u]) / len(hijos[u])
    dfs(1)
    return {u: (x, -POR_ID[u]["i"]) for u, x in pos.items()}, hijos


def camino_optimo():
    """Nodos donde se alcanzó por primera vez el valor final."""
    obj = next(r["id"] for r in REG if r["val"] == MEJOR)
    cam = set()
    while obj is not None:
        cam.add(obj)
        obj = POR_ID[obj]["padre"]
    return cam


def dibujar_arbol(ax, hasta=None, titulo=""):
    pos, hijos = posiciones()
    cam = camino_optimo()
    vis = [r for r in REG if hasta is None or r["id"] <= hasta]
    ids = {r["id"] for r in vis}
    xs = [x for x, _ in pos.values()]
    ax.set_xlim(min(xs) - 0.8, max(xs) + 0.8)
    ax.set_ylim(-5.8, 0.8)
    ax.axis("off")
    for r in vis:
        if r["padre"] is not None:
            (x0, y0), (x1, y1) = pos[r["padre"]], pos[r["id"]]
            col = VERDE if (hasta is None and r["id"] in cam) else GRIS
            ax.plot([x0, x1], [y0, y1], color=col, lw=2.5 if col == VERDE else 1.2, zorder=1)
            ax.text((x0 + x1) / 2, (y0 + y1) / 2, ("+" if r["etiqueta"][0] == "+" else "−") +
                    "o%d" % (int(r["etiqueta"][1:]) + 1), fontsize=7, ha="center", va="center",
                    bbox=dict(boxstyle="round,pad=0.1", fc="white", ec="none"), zorder=2)
    for r in vis:
        x, y = pos[r["id"]]
        if r["podado"]:
            ec = ROJO
        elif r["i"] == 5:
            ec = GRIS
        else:
            ec = AZUL
        if hasta is not None and r["id"] == hasta:
            ec = NARANJA
        fc = "#e6f4ea" if (hasta is None and r["id"] in cam) else "white"
        ax.add_patch(plt.Rectangle((x - 0.42, y - 0.3), 0.84, 0.6, fc=fc, ec=ec, lw=2, zorder=3))
        ax.text(x, y + 0.12, "#%d  g=%d" % (r["id"], r["val"]), fontsize=7, ha="center", va="center", zorder=4)
        ax.text(x, y - 0.13, "c=%s" % fmt(r["cota"]), fontsize=7, ha="center", va="center", zorder=4,
                color=ROJO if r["podado"] else "black")
        if r["podado"]:
            ax.text(x, y - 0.48, "podado", fontsize=6.5, ha="center", color=ROJO, zorder=4)
    for d in range(6):
        if d < 5:
            o = ORDEN[d]
            ax.text(min(xs) - 0.75, -d - 0.5, "o%d (p=%d, v=%d)" % (o + 1, PESOS[o], VALORES[o]),
                    fontsize=7, color="#555", va="center")
    ax.set_title(titulo, fontsize=10)


def fig1():
    fig, ax = plt.subplots(figsize=(13, 6.2))
    dibujar_arbol(ax, titulo="mochila_bb: %d nodos visitados, %d podados (rojo); óptimo %d en verde"
                  % (NODOS, sum(r["podado"] for r in REG), MEJOR))
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_arbol_bb.png"), dpi=130)
    plt.close(fig)


def fig2():
    frames = []
    for k in range(1, NODOS + 1):
        r = POR_ID[k]
        fig, ax = plt.subplots(figsize=(11, 5.6))
        dibujar_arbol(ax, hasta=k, titulo="Nodo #%d: ganado %d, cota %s, mejor %d%s" % (
            k, r["val"], fmt(r["cota"]), r["mejor"], "  ->  c <= mejor: PODA" if r["podado"] else ""))
        fig.tight_layout()
        fig.canvas.draw()
        frames.append(Image.frombuffer("RGBA", fig.canvas.get_width_height(), fig.canvas.buffer_rgba()).convert("RGB"))
        plt.close(fig)
    frames[0].save(os.path.join(OUT, "fig2_traza_bb.gif"), save_all=True, append_images=frames[1:] + [frames[-1]] * 3,
                   duration=1100, loop=0)


if __name__ == "__main__":
    informe()
    fig1()
    fig2()
    guardar_salida()
