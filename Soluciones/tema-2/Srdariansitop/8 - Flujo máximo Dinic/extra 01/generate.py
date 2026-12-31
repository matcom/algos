"""Ejercicio 1 (tema 2, clase 8): Dinic a mano sobre la red
s->a 4, s->b 8, b->a 1, a->c 4, a->d 2, b->c 7, c->t 9, d->t 9, d->b 2.

Usa `red`, `niveles`, `empujar` y `dinic` del capítulo (§2 y §8). `empujar` está
instrumentado para anotar cada búsqueda (por dónde avanza, dónde retrocede y qué
camino llega a t); la lógica es la del capítulo, línea por línea. Al final lee el
corte de la residual (§6) y lo compara con la fuerza bruta de la §5.
"""
import builtins
import itertools
import os
from collections import deque

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch
from PIL import Image

_SALIDA = []


def print(*a, **k):
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: naranja = arista saturada, azul = arista con flujo y sobrante / lado S del
# corte, rojo = aristas del corte (de S a T), gris = arista sin flujo o fuera del grafo
# de niveles, verde = camino que llega a t.
NARANJA, AZUL, ROJO, GRIS, VERDE = "#e08a1e", "#2f6fdd", "#d64545", "#b8c0ca", "#2e9e5b"
INF = float("inf")

NOMBRES = "sabcdt"
s, a, b, c, d, t = range(6)
RED = [(s, a, 4), (s, b, 8), (b, a, 1), (a, c, 4), (a, d, 2),
       (b, c, 7), (c, t, 9), (d, t, 9), (d, b, 2)]
POS = {s: (0, 0), a: (1.3, 1), b: (1.3, -1), c: (2.9, 1), d: (2.9, -1), t: (4.2, 0)}


# --- código del capítulo ------------------------------------------------------------
def red(n, aristas):
    ady = [[] for _ in range(n)]
    hacia, cap = [], []
    for u, v, cc in aristas:
        ady[u].append(len(hacia)); hacia.append(v); cap.append(cc)
        ady[v].append(len(hacia)); hacia.append(u); cap.append(0)
    return ady, hacia, cap


def niveles(ady, hacia, cap, s):
    nivel = [-1] * len(ady)
    nivel[s] = 0
    cola = deque([s])
    while cola:
        u = cola.popleft()
        for e in ady[u]:
            if cap[e] > 0 and nivel[hacia[e]] < 0:
                nivel[hacia[e]] = nivel[u] + 1
                cola.append(hacia[e])
    return nivel


LOG = []


def empujar(u, x, t, ady, hacia, cap, nivel, it):
    """El empujar de la §8, con anotaciones en LOG."""
    if u == t:
        return x
    while it[u] < len(ady[u]):
        e = ady[u][it[u]]
        v = hacia[e]
        if cap[e] > 0 and nivel[v] == nivel[u] + 1:
            LOG.append(("avanza", u, v, e))
            y = empujar(v, min(x, cap[e]), t, ady, hacia, cap, nivel, it)
            if y > 0:
                cap[e] -= y
                cap[e ^ 1] += y
                return y              # el puntero se queda: a e le puede sobrar
            LOG.append(("vuelve", v, u, e))
        it[u] += 1                    # e no sirve más en esta fase
    return 0


def dinic(n, aristas, s, t, traza=None):
    R = red(n, aristas)
    ady, hacia, cap = R
    total = 0
    while True:
        nivel = niveles(ady, hacia, cap, s)
        if nivel[t] < 0:
            return total, R, nivel
        antes, it, fase = cap[:], [0] * n, 0
        busquedas = []
        while True:
            LOG.clear()
            previo = cap[:]
            y = empujar(s, INF, t, ady, hacia, cap, nivel, it)
            busquedas.append((y, camino_de(previo, cap, ady, hacia, s, t, y), LOG[:]))
            if y == 0:
                break
            fase += y
        total += fase
        if traza is not None:
            traza.append(dict(dist=nivel[t], fase=fase, nivel=nivel, antes=antes,
                              despues=cap[:], busquedas=busquedas))


def camino_de(previo, cap, ady, hacia, s, t, y):
    """Las aristas cuya capacidad residual bajó en y, ordenadas de s a t."""
    if y == 0:
        return []
    bajaron = {e for e in range(len(cap)) if previo[e] - cap[e] == y}
    cam, u = [], s
    while u != t:
        e = next(e for e in ady[u] if e in bajaron)
        cam.append(e); u = hacia[e]
    return cam


def alcanzables(ady, hacia, cap, s):
    vistos, pila = {s}, [s]
    while pila:
        u = pila.pop()
        for e in ady[u]:
            if cap[e] > 0 and hacia[e] not in vistos:
                vistos.add(hacia[e]); pila.append(hacia[e])
    return vistos


def capacidad(aristas, S):
    return sum(cc for u, v, cc in aristas if u in S and v not in S)


def cortes_brutos(n, aristas, s, t):
    otros = [v for v in range(n) if v not in (s, t)]
    return sorted((capacidad(aristas, {s, *X}), "".join(NOMBRES[v] for v in sorted({s, *X})))
                  for k in range(len(otros) + 1) for X in itertools.combinations(otros, k))


def flujo_bruto(n, aristas, s, t):
    """Fuerza bruta independiente: el mayor valor entre todos los flujos enteros."""
    mejor = -1
    for f in itertools.product(*[range(cc + 1) for _, _, cc in aristas]):
        neto = [0] * n
        for (u, v, _), x in zip(aristas, f):
            neto[u] -= x; neto[v] += x
        if all(neto[v] == 0 for v in range(n) if v not in (s, t)):
            mejor = max(mejor, -neto[s])
    return mejor


# --- texto -------------------------------------------------------------------------
def nom(e, hacia):
    return NOMBRES[hacia[e ^ 1]] + NOMBRES[hacia[e]]


def flujo_de(cap):
    return [cap[2 * i + 1] for i in range(len(RED))]


# --- figuras -----------------------------------------------------------------------
def flecha(ax, u, v, color, lw=2, estilo="-", curva=0.0, texto=None, ctexto="#333"):
    (x1, y1), (x2, y2) = POS[u], POS[v]
    ar = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=16, color=color,
                         lw=lw, linestyle=estilo, shrinkA=17, shrinkB=17,
                         connectionstyle=f"arc3,rad={curva}", zorder=2)
    ax.add_patch(ar)
    if texto is not None:
        fr = FRACCION.get((u, v), .5)
        mx, my = x1 + (x2 - x1) * fr, y1 + (y2 - y1) * fr
        dx, dy = x2 - x1, y2 - y1
        nx, ny = -dy, dx
        L = (nx * nx + ny * ny) ** .5
        off = .17 + abs(curva) * .9
        sg = -1 if curva > 0 else 1
        ax.text(mx + sg * nx / L * off * (1 if curva else 1), my + sg * ny / L * off, texto,
                ha="center", va="center", fontsize=9, color=ctexto,
                bbox=dict(fc="white", ec="none", pad=.5), zorder=4)


CURVA = {(b, a): 0.0, (d, b): 0.0, (a, d): 0.0, (b, c): 0.0}
FRACCION = {(a, d): .27, (b, c): .27}   # las dos aristas que se cruzan: etiqueta cerca del origen


def nodos(ax, colores=None, etiquetas=None):
    for v, (x, y) in POS.items():
        col = (colores or {}).get(v, "#444")
        ax.add_patch(plt.Circle((x, y), .22, color=col, zorder=5))
        ax.text(x, y, NOMBRES[v], color="white", ha="center", va="center", fontsize=12,
                weight="bold", zorder=6)
        if etiquetas and v in etiquetas:
            ax.text(x, y + .36, etiquetas[v], ha="center", fontsize=8.5, color="#333", zorder=6)


def marco(ax, titulo):
    ax.set_xlim(-.5, 4.7); ax.set_ylim(-1.6, 1.6); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(titulo, fontsize=9.5)


def fig1():
    fig, ax = plt.subplots(figsize=(6.5, 3.4))
    for u, v, cc in RED:
        flecha(ax, u, v, "#555", texto=str(cc), curva=CURVA.get((u, v), 0))
    nodos(ax)
    marco(ax, "La red del ejercicio (capacidades)")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_red.png"), dpi=140)
    plt.close(fig)


def dibujar_fase(ax, R, F, paso, busq_hasta, resaltar=True):
    """Grafo de niveles de la fase F con el flujo empujado por las primeras busq_hasta búsquedas."""
    ady, hacia, _ = R
    nivel, antes = F["nivel"], F["antes"]
    cap = antes[:]
    ultimo = []
    for y, cam, _ in F["busquedas"][:busq_hasta]:
        for e in cam:
            cap[e] -= y; cap[e ^ 1] += y
        if cam:
            ultimo = cam
    etiquetas = {v: f"nivel {nivel[v]}" if nivel[v] >= 0 else "∞" for v in range(6)}
    for e in range(len(antes)):
        if antes[e] <= 0:
            continue
        u, v = hacia[e ^ 1], hacia[e]
        de_nivel = nivel[v] == nivel[u] + 1 and nivel[u] >= 0
        if not de_nivel:
            flecha(ax, u, v, GRIS, lw=1, estilo=":", curva=.25 if e % 2 else 0)
            continue
        empujado = antes[e] - cap[e]
        col = NARANJA if cap[e] == 0 else AZUL if empujado > 0 else "#555"
        if resaltar and e in ultimo:
            col = VERDE
        flecha(ax, u, v, col, lw=2.6 if empujado else 1.6, curva=.25 if e % 2 else 0,
               texto=f"{empujado}/{antes[e]}")
    nodos(ax, etiquetas=etiquetas)
    total = sum(y for y, _, _ in F["busquedas"][:busq_hasta])
    marco(ax, f"Fase {paso}: distancia {F['dist']}, empujado {total} de {F['fase']}")


def fig2(R, traza):
    cuadros = []
    for k, F in enumerate(traza, 1):
        for h in range(len([x for x in F["busquedas"] if x[0] > 0]) + 1):
            fig, ax = plt.subplots(figsize=(6.5, 3.6))
            dibujar_fase(ax, R, F, k, h)
            if h:
                y, cam, _ = F["busquedas"][h - 1]
                txt = "búsqueda %d: %s, manda %d" % (h, " ".join(NOMBRES[R[1][e ^ 1]] for e in cam) + " t", y)
            else:
                txt = "niveles recién calculados (punteadas: residuales que no son de nivel)"
            ax.text(2.1, -1.55, txt, ha="center", fontsize=9, color=VERDE if h else "#333")
            fig.savefig(os.path.join(OUT, "_tmp.png"), dpi=110)
            plt.close(fig)
            cuadros.append(Image.open(os.path.join(OUT, "_tmp.png")).convert("P", palette=Image.ADAPTIVE))
    cuadros[0].save(os.path.join(OUT, "fig2_fases.gif"), save_all=True, append_images=cuadros[1:],
                    duration=1800, loop=0)
    os.remove(os.path.join(OUT, "_tmp.png"))
    # versión estática: el final de cada fase
    fig, axs = plt.subplots(1, len(traza), figsize=(6.2 * len(traza), 3.6))
    for k, (ax, F) in enumerate(zip(axs, traza), 1):
        dibujar_fase(ax, R, F, k, len(F["busquedas"]), resaltar=False)
    fig.text(.5, .03, "naranja: saturada en la fase; azul: con flujo y sobrante; gris: sin flujo; "
             "punteadas: residuales fuera del grafo de niveles", ha="center", fontsize=10, color="#333")
    fig.tight_layout(rect=[0, .07, 1, 1])
    fig.savefig(os.path.join(OUT, "fig3_bloqueantes.png"), dpi=120)
    plt.close(fig)


def fig4(R, S):
    ady, hacia, cap = R
    F = flujo_de(cap)
    fig, ax = plt.subplots(figsize=(6.8, 3.6))
    for (x, y) in [POS[v] for v in S]:
        ax.add_patch(plt.Circle((x, y), .42, color=AZUL, alpha=.15, zorder=1))
    for (u, v, cc), x in zip(RED, F):
        if u in S and v not in S:
            col = ROJO
        elif u not in S and v in S:
            col = AZUL
        else:
            col = NARANJA if x == cc else "#555" if x else GRIS
        flecha(ax, u, v, col, lw=2.6 if col in (ROJO, AZUL) else 1.6, texto=f"{x}/{cc}")
    nodos(ax, colores={v: AZUL for v in S})
    marco(ax, f"Flujo final y corte S = {{{', '.join(NOMBRES[v] for v in sorted(S))}}}: "
              f"rojo, de S a T (llenas); azul, de T a S (vacías)")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig4_corte_minimo.png"), dpi=140)
    plt.close(fig)


if __name__ == "__main__":
    traza = []
    valor, R, nivel_final = dinic(6, RED, s, t, traza=traza)
    ady, hacia, cap = R
    print("listas de adyacencia (posición: arista):")
    for u in range(6):
        print(f"  {NOMBRES[u]}: " + ", ".join(f"{e}:{nom(e, hacia)}{'*' if e % 2 else ''}" for e in ady[u]))
    for k, F in enumerate(traza, 1):
        print(f"FASE {k}: niveles " + ", ".join(f"{NOMBRES[v]}={F['nivel'][v] if F['nivel'][v] >= 0 else '∞'}"
                                              for v in range(6)) + f"  distancia {F['dist']}")
        de_nivel = [(nom(e, hacia), F["antes"][e]) for e in range(len(F["antes"]))
                    if F["antes"][e] > 0 and F["nivel"][hacia[e ^ 1]] >= 0
                    and F["nivel"][hacia[e]] == F["nivel"][hacia[e ^ 1]] + 1]
        print("  grafo de niveles (arista, residual):", de_nivel)
        fuera = [(nom(e, hacia), F["antes"][e]) for e in range(len(F["antes"]))
                 if F["antes"][e] > 0 and (nom(e, hacia), F["antes"][e]) not in de_nivel]
        print("  residuales fuera del grafo de niveles:", fuera)
        for h, (y, cam, log) in enumerate(F["busquedas"], 1):
            pasos = " ".join(("%s→%s" % (NOMBRES[x], NOMBRES[z])) if ev == "avanza" else
                             ("(vuelve %s→%s)" % (NOMBRES[x], NOMBRES[z])) for ev, x, z, _ in log)
            if y:
                print(f"  búsqueda {h}: {pasos}  ⇒ camino {' '.join(NOMBRES[hacia[e ^ 1]] for e in cam)} t, "
                      f"manda {y}; saturadas: {[nom(e, hacia) for e in cam if F['despues'][e] == 0 and e in cam and sum(yy for yy, cc2, _ in F['busquedas'][:h] if e in cc2) == F['antes'][e]]}")
            else:
                print(f"  búsqueda {h}: {pasos or '(nada)'}  ⇒ 0, fin de la fase")
        print(f"  flujo bloqueante de la fase: {F['fase']}")
        emp = {nom(e, hacia): F["antes"][e] - F["despues"][e] for e in range(len(F["antes"]))
               if F["antes"][e] - F["despues"][e] > 0 and F["nivel"][hacia[e]] == F["nivel"][hacia[e ^ 1]] + 1}
        print("  empujado por arista de nivel:", emp)
        print("  flujo acumulado (aristas de la red):",
              {NOMBRES[u] + NOMBRES[v]: x for (u, v, _), x in zip(RED, flujo_de(F["despues"]))})
    print("FINAL: niveles", ", ".join(f"{NOMBRES[v]}={nivel_final[v] if nivel_final[v] >= 0 else '∞'}"
                                      for v in range(6)), "  t inalcanzable")
    print("valor de Dinic:", valor)
    Fin = flujo_de(cap)
    print("flujo final:", {NOMBRES[u] + NOMBRES[v]: f"{x}/{cc}" for (u, v, cc), x in zip(RED, Fin)})
    print("residual final (capacidad > 0):", [(nom(e, hacia), cap[e]) for e in range(len(cap)) if cap[e] > 0])
    S = alcanzables(ady, hacia, cap, s)
    print("S = alcanzables desde s en la residual final:", sorted(NOMBRES[v] for v in S))
    print("aristas de S a T:", [(NOMBRES[u] + NOMBRES[v], f"{x}/{cc}") for (u, v, cc), x in zip(RED, Fin)
                                if u in S and v not in S])
    print("aristas de T a S:", [(NOMBRES[u] + NOMBRES[v], f"{x}/{cc}") for (u, v, cc), x in zip(RED, Fin)
                                if u not in S and v in S])
    print("capacidad del corte:", capacidad(RED, S))
    cb = cortes_brutos(6, RED, s, t)
    print("fuerza bruta: corte mínimo", cb[0][0], "| cortes mínimos:", [x for cc, x in cb if cc == cb[0][0]])
    print("fuerza bruta sobre todos los flujos enteros: máximo", flujo_bruto(6, RED, s, t))

    fig1(); fig2(R, traza); fig4(R, S)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
