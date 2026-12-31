"""Ejercicio 10 (tema 3, clase 3): VERTEX-COVER es NP-completo en grafos de grado máximo 3.

- Se parte de la forma del ejercicio 6 del capítulo 17: cada variable x con k >= 2 apariciones se cambia por copias
  x1..xk, una por aparición, con el ciclo (¬x1 ∨ x2)(¬x2 ∨ x3)...(¬xk ∨ x1).
- Grafo de la §2 adaptado: un vértice por aparición; triángulo por cláusula de 3, arista por cláusula de 2; aristas
  entre apariciones opuestas. φ satisfacible <=> independiente de tamaño m <=> vertex cover de tamaño |V| - m.
- Se cuentan los grados: aparición en cláusula de c literales tiene grado (c - 1) + (apariciones del literal opuesto).
- Sin la forma de la pista (solo "a lo sumo tres veces") el grado llega a 4.
"""
import builtins
import itertools
import os
import random
from collections import Counter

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
# Paleta: azul = forma de la pista, rojo = solo "a lo sumo tres veces", verde = coincide, gris = referencias.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"


def forma_pista(n, cls):
    """Transformación del ejercicio 6 (capítulo 17). Devuelve (n', cláusulas')."""
    apar = Counter(abs(l) for c in cls for l in c)
    sig = n + 1
    copias = {}
    for x in range(1, n + 1):
        if apar[x] >= 2:
            copias[x] = list(range(sig, sig + apar[x]))
            sig += apar[x]
    usado = Counter()
    nuevas = []
    for c in cls:
        cc = []
        for l in c:
            x = abs(l)
            if x in copias:
                y = copias[x][usado[x]]
                usado[x] += 1
                cc.append(y if l > 0 else -y)
            else:
                cc.append(l)
        nuevas.append(cc)
    for x, cs in copias.items():
        for i in range(len(cs)):
            nuevas.append([-cs[i], cs[(i + 1) % len(cs)]])
    return sig - 1, nuevas


def grafo(cls):
    V = [(j, i) for j, c in enumerate(cls) for i in range(len(c))]
    E = [(u, v) for u, v in itertools.combinations(V, 2)
         if u[0] == v[0] or cls[u[0]][u[1]] == -cls[v[0]][v[1]]]
    return V, E


def grados(V, E):
    g = Counter()
    for u, v in E:
        g[u] += 1; g[v] += 1
    return {v: g[v] for v in V}


def max_independiente(V, E):
    """Ramificación sencilla: un vértice de grado <= 1 se toma; si no, se ramifica en el de mayor grado."""
    ady = {v: set() for v in V}
    for u, v in E:
        ady[u].add(v); ady[v].add(u)

    def mis(vivos):
        if not vivos:
            return 0
        g = {v: len(ady[v] & vivos) for v in vivos}
        v = min(vivos, key=lambda x: g[x])
        if g[v] <= 1:
            return 1 + mis(vivos - {v} - ady[v])
        v = max(vivos, key=lambda x: g[x])
        return max(mis(vivos - {v}), 1 + mis(vivos - {v} - ady[v]))
    return mis(frozenset(V))


def satisfacible(n, cls):
    for bits in itertools.product((False, True), repeat=n):
        if all(any(bits[abs(l) - 1] == (l > 0) for l in c) for c in cls):
            return True
    return False


def al_azar(n, m, rng):
    return [[v if rng.random() < .5 else -v for v in rng.sample(range(1, n + 1), 3)] for _ in range(m)]


def solo_tres_veces(n, rng):
    """Cláusulas de 3 literales con cada variable a lo sumo 3 veces (sin la forma de la pista)."""
    disp = [x for x in range(1, n + 1) for _ in range(3)]
    rng.shuffle(disp)
    cls = []
    while len(disp) >= 3:
        trio = disp[:3]
        if len(set(trio)) < 3:
            rng.shuffle(disp)
            if all(len(set(disp[i:i + 3])) < 3 for i in range(0, len(disp) - 2, 3)):
                break
            continue
        disp = disp[3:]
        cls.append([v if rng.random() < .5 else -v for v in trio])
    return cls


def fig1(hist_pista, hist_libre):
    fig, ax = plt.subplots(figsize=(7.6, 3.6))
    ks = range(0, 6)
    tot1 = sum(hist_pista.values()); tot2 = sum(hist_libre.values())
    w = .38
    ax.bar([k - w / 2 for k in ks], [hist_pista.get(k, 0) / tot1 for k in ks], w, color=AZUL,
           label="forma de la pista")
    ax.bar([k + w / 2 for k in ks], [hist_libre.get(k, 0) / tot2 for k in ks], w, color=ROJO,
           label="solo \"a lo sumo tres veces\"")
    ax.axvline(3.5, color=GRIS, ls="--")
    ax.set_xlabel("grado del vértice"); ax.set_ylabel("fracción de vértices")
    ax.set_title("Grados en el grafo de la §2 adaptado", fontsize=10)
    ax.legend(fontsize=8); ax.grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_grados.png"), dpi=130)
    plt.close(fig)


def fig2(si, no, fallos):
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    ax.bar(["satisfacibles", "insatisfacibles"], [si, no], color=[VERDE, GRIS])
    for i, v in enumerate((si, no)):
        ax.text(i, v + 2, str(v), ha="center", fontsize=9)
    ax.set_ylabel("fórmulas")
    ax.set_ylim(0, max(si, no) * 1.2)
    ax.set_title(f"Vertex cover <= |V| − m en el grafo de grado <= 3: {fallos} fallos", fontsize=10)
    ax.grid(alpha=.3, axis="y")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_comprobacion.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    rng = random.Random(10)
    hist_pista = Counter()
    si = no = fallos = 0
    maxgrado = 0
    por_tipo = Counter()
    tam = []
    for i in range(200):
        n = rng.randint(3, 4)
        m = rng.randint(1, 6)
        cls = al_azar(n, m, rng)
        if i % 4 == 0:
            cls = [[s1 * 1, s2 * 2, s3 * 3] for s1 in (1, -1) for s2 in (1, -1) for s3 in (1, -1)]
            rng.shuffle(cls)
            cls = cls[:rng.choice([6, 7, 8])]
        n2, cls2 = forma_pista(n, cls)
        V, E = grafo(cls2)
        g = grados(V, E)
        hist_pista.update(g.values())
        maxgrado = max(maxgrado, max(g.values()))
        for v, d in g.items():
            c = len(cls2[v[0]])
            opp = sum(1 for w in V if cls2[w[0]][w[1]] == -cls2[v[0]][v[1]])
            por_tipo[(c, opp, d)] += 1
        s = satisfacible(n, cls)
        mis = max_independiente(V, E)
        k = len(cls2)
        vc_ok = len(V) - mis <= len(V) - k                        # VC mínimo = |V| - α
        fallos += s != vc_ok
        si += s; no += not s
        tam.append((len(V), len(E), k))
    print(f"200 fórmulas 3-SAT con 3 o 4 variables ({si} satisfacibles, {no} no) pasadas a la forma de la pista:")
    print(f"    grado máximo del grafo: {maxgrado}; satisfacible <=> vertex cover de tamaño <= |V| - m: {fallos} fallos")
    print(f"    vértices: de {min(t[0] for t in tam)} a {max(t[0] for t in tam)}")
    print("    (cláusula de c literales, apariciones del literal opuesto, grado): "
          + ", ".join(f"{k}: {v}" for k, v in sorted(por_tipo.items())))
    # sin la forma de la pista
    hist_libre = Counter()
    con4 = 0
    total = 0
    for _ in range(200):
        cls = solo_tres_veces(rng.randint(4, 8), rng)
        if not cls:
            continue
        V, E = grafo(cls)
        g = grados(V, E)
        hist_libre.update(g.values())
        con4 += max(g.values()) >= 4
        total += 1
    print(f"solo 'cada variable a lo sumo tres veces', cláusulas de 3: {total} fórmulas, con algún vértice de grado 4: "
          f"{con4}; grado máximo visto: {max(hist_libre)}")
    ej = [[1, 2, 3], [-1, 4, 5], [-1, 6, 7]]
    V, E = grafo(ej)
    print(f"ejemplo (x1 ∨ x2 ∨ x3)(¬x1 ∨ x4 ∨ x5)(¬x1 ∨ x6 ∨ x7): grado de la aparición de x1: {grados(V, E)[(0, 0)]}")
    n2, ej2 = forma_pista(7, ej)
    V2, E2 = grafo(ej2)
    print(f"    en la forma de la pista: {len(ej2)} cláusulas, {len(V2)} vértices, grado máximo "
          f"{max(grados(V2, E2).values())}")
    fig1(hist_pista, hist_libre)
    fig2(si, no, fallos)
    guardar_salida()
