"""Ejercicio 1 (tema 3, clase 4): el grafo de la §3 para (x1 ∨ x2 ∨ ¬x3) ∧ (¬x1 ∨ ¬x2 ∨ x3).

- Construcción del capítulo (a_hamiltoniano): filas de b = 3k + 3 vértices, s, t, cadenas entre filas y un vértice
  por cláusula con dos arcos por literal.
- Conteo de vértices y arcos, arcos de cada vértice de cláusula.
- Todos los ciclos hamiltonianos (DFS desde s con poda de alcanzabilidad), agrupados por asignación; los de
  x1 = 1, x2 = 0, x3 = 0, y la fórmula de la §4: ciclos = suma sobre asignaciones del producto de literales verdaderos.
"""
import builtins
import itertools
import os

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
# Paleta: azul = ciclo, naranja = vértices y arcos de cláusula, gris = arcos no usados, verde = s y t.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"

PHI = [[1, 2, -3], [-1, -2, 3]]
N = 3


def a_hamiltoniano(clausulas, n):
    """3-SAT -> ciclo hamiltoniano dirigido (como en el capítulo). Las variables son 1..n; -i es ¬x_i."""
    k = len(clausulas)
    b = 3 * k + 3
    v = lambda i, p: ("v", i, p)
    arcos = []
    for i in range(1, n + 1):
        for p in range(1, b):
            arcos += [(v(i, p), v(i, p + 1)), (v(i, p + 1), v(i, p))]
    extremos = lambda i: [v(i, 1), v(i, b)]
    arcos += [("s", e) for e in extremos(1)]
    for i in range(1, n):
        arcos += [(e, f) for e in extremos(i) for f in extremos(i + 1)]
    arcos += [(e, "t") for e in extremos(n)] + [("t", "s")]
    for j, c in enumerate(clausulas, 1):
        for l in c:
            i, p = abs(l), 3 * j
            if l > 0:
                arcos += [(v(i, p), ("c", j)), (("c", j), v(i, p + 1))]
            else:
                arcos += [(v(i, p + 1), ("c", j)), (("c", j), v(i, p))]
    vertices = list(dict.fromkeys(x for a in arcos for x in a))
    return vertices, arcos


def ciclos_hamiltonianos(vertices, arcos):
    sal = {u: [] for u in vertices}
    for u, w in arcos:
        sal[u].append(w)
    N = len(vertices)
    camino = ["s"]
    visto = {"s"}

    def alcanzables(u):
        pila, vis = [u], {u}
        while pila:
            x = pila.pop()
            for y in sal[x]:
                if y not in visto and y not in vis:
                    vis.add(y); pila.append(y)
        return len(vis) - 1 == N - len(visto)

    def ir(u):
        if len(camino) == N:
            if "s" in sal[u]:
                yield list(camino)
            return
        if not alcanzables(u):
            return
        for w in sal[u]:
            if w not in visto:
                visto.add(w); camino.append(w)
                yield from ir(w)
                visto.discard(w); camino.pop()
    yield from ir("s")


def asignacion_del_ciclo(ciclo, n):
    pos = {x: i for i, x in enumerate(ciclo)}
    return {i: pos[("v", i, 1)] < pos[("v", i, 2)] for i in range(1, n + 1)}


def desvios(ciclo):
    """(fila, cláusula) de cada vértice de cláusula: la fila desde la que se entra."""
    res = []
    for a, b in zip(ciclo, ciclo[1:] + ciclo[:1]):
        if b[0] == "c":
            res.append((a[1], b[1]))
    return sorted(res, key=lambda x: x[1])


def cuenta_predicha(clausulas, n):
    tot = 0
    for bits in itertools.product((False, True), repeat=n):
        a = dict(zip(range(1, n + 1), bits))
        prod = 1
        for c in clausulas:
            prod *= sum(a[abs(l)] == (l > 0) for l in c)
        tot += prod
    return tot


def nombre(x):
    if x in ("s", "t"):
        return x
    if x[0] == "c":
        return f"c{x[1]}"
    return f"v{x[1]},{x[2]}"


def lit(l):
    return ("¬" if l < 0 else "") + f"x{abs(l)}"


def resumen(ciclo):
    """Recorrido compacto: por fila, sentido y desvíos."""
    partes = []
    a = asignacion_del_ciclo(ciclo, N)
    d = desvios(ciclo)
    for i in range(1, N + 1):
        sentido = "→" if a[i] else "←"
        cl = [f"c{j}" for (f, j) in d if f == i]
        partes.append(f"fila {i} {sentido}" + (f" (desvío por {', '.join(cl)})" if cl else ""))
    return "; ".join(partes)


def coords(x, b):
    if x == "s":
        return (0, 1.2)
    if x == "t":
        return (b + 1, -2 * N - .2)
    if x[0] == "c":
        return (3 * x[1] + .5, 1.6 if x[1] == 1 else -2 * N - .6)
    return (x[2], -2 * (x[1] - 1))


def fig1(V, A, ciclos):
    b = 3 * len(PHI) + 3
    fig, axs = plt.subplots(1, len(ciclos), figsize=(6.4 * len(ciclos), 5.2))
    for ax, ciclo in zip(axs, ciclos):
        usados = set(zip(ciclo, ciclo[1:] + ciclo[:1]))
        for u, w in A:
            if (u, w) in usados:
                continue
            (x1, y1), (x2, y2) = coords(u, b), coords(w, b)
            ax.plot([x1, x2], [y1, y2], color=GRIS, lw=.5, alpha=.5, zorder=1)
        for u, w in usados:
            (x1, y1), (x2, y2) = coords(u, b), coords(w, b)
            col = NARANJA if "c" in (u[0], w[0]) else AZUL
            ax.annotate("", xy=(x2, y2), xytext=(x1, y1), zorder=2,
                        arrowprops=dict(arrowstyle="-|>", color=col, lw=1.4, shrinkA=6, shrinkB=6,
                                        connectionstyle="arc3,rad=0.12" if (u in ("s", "t") or w in ("s", "t"))
                                        else "arc3,rad=0"))
        for x in V:
            cx, cy = coords(x, b)
            col = VERDE if x in ("s", "t") else (NARANJA if x[0] == "c" else "white")
            ax.scatter([cx], [cy], s=150 if x[0] != "v" else 60, color=col, edgecolor="black", zorder=3)
            if x[0] != "v":
                ax.text(cx, cy + .35, nombre(x), ha="center", fontsize=9)
        for i in range(1, N + 1):
            ax.text(-.4, -2 * (i - 1), f"x{i}", ha="right", va="center", fontsize=10)
        ax.set_xlim(-1.2, b + 1.6); ax.set_ylim(-2 * N - 1.3, 2.3); ax.axis("off")
        ax.set_title(resumen(ciclo), fontsize=8)
    fig.suptitle("Los dos ciclos hamiltonianos de x1 = 1, x2 = 0, x3 = 0 (filas: → verdadera, ← falsa)", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_ciclos.png"), dpi=130)
    plt.close(fig)


def fig2(por_asig, pred):
    fig, ax = plt.subplots(figsize=(8.4, 3.6))
    et = ["".join(str(int(v)) for _, v in a) for a in pred]
    ax.bar([i - .2 for i in range(8)], [pred[a] for a in pred], .4, color=GRIS, label="predicho: ∏ literales verdaderos")
    ax.bar([i + .2 for i in range(8)], [por_asig.get(a, 0) for a in pred], .4, color=AZUL, label="ciclos encontrados")
    ax.set_xticks(range(8)); ax.set_xticklabels(et)
    ax.set_xlabel("asignación x1 x2 x3"); ax.set_ylabel("ciclos hamiltonianos")
    ax.set_title("Ciclos por asignación: coinciden con la fórmula de la §4", fontsize=10)
    ax.set_ylim(0, 2.8); ax.set_yticks([0, 1, 2])
    ax.legend(fontsize=8, loc="upper center", ncol=2); ax.grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_por_asignacion.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    k = len(PHI)
    V, A = a_hamiltoniano(PHI, N)
    print(f"φ = (x1 ∨ x2 ∨ ¬x3) ∧ (¬x1 ∨ ¬x2 ∨ x3); n = {N}, k = {k}, filas de b = 3k + 3 = {3 * k + 3} vértices")
    print(f"vértices: {len(V)}  n(3k+3)+k+2 = {N * (3 * k + 3) + k + 2}")
    print(f"arcos:    {len(A)}  6nk+8n+6k+1 = {6 * N * k + 8 * N + 6 * k + 1}")
    for j in range(1, k + 1):
        ent = [nombre(u) for u, w in A if w == ("c", j)]
        sal = [nombre(w) for u, w in A if u == ("c", j)]
        print(f"c{j} ({' ∨ '.join(lit(l) for l in PHI[j - 1])}): entran desde {ent}; salen hacia {sal}")
    todos = list(ciclos_hamiltonianos(V, A))
    por_asig = {}
    for c in todos:
        a = tuple(sorted(asignacion_del_ciclo(c, N).items()))
        por_asig.setdefault(a, []).append(c)
    print(f"ciclos hamiltonianos en total: {len(todos)}; predichos por la §4: {cuenta_predicha(PHI, N)}")
    pred = {}
    for bits in itertools.product((False, True), repeat=N):
        a = dict(zip(range(1, N + 1), bits))
        p = 1
        for c in PHI:
            p *= sum(a[abs(l)] == (l > 0) for l in c)
        pred[tuple(sorted(a.items()))] = p
    print("por asignación (x1 x2 x3: encontrados / predichos): "
          + ", ".join(f"{''.join(str(int(v)) for _, v in a)}: {len(por_asig.get(a, []))}/{p}" for a, p in pred.items()))
    objetivo = ((1, True), (2, False), (3, False))
    cs = por_asig[objetivo]
    print(f"x1 = 1, x2 = 0, x3 = 0: literales verdaderos por cláusula "
          f"{[[lit(l) for l in c if dict(objetivo)[abs(l)] == (l > 0)] for c in PHI]}; ciclos {len(cs)}")
    for c in cs:
        print(f"    {resumen(c)}")
        print("      " + " → ".join(nombre(x) for x in c) + " → s")
    fig1(V, A, cs)
    fig2({a: len(v) for a, v in por_asig.items()}, pred)
    guardar_salida()
