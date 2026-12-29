"""Ejercicio 1 (tema 3, clase 2): el tamaño exacto de phi_w, familia por familia.

- Reconstruye la construcción del capítulo 17: tabla de (t + 1) filas y (t + 4) columnas sobre el alfabeto
  Q ∪ Γ ∪ {#}, variables x[i, j, s], y las familias celda, inicio, acepta y mov (ventanas de 2 x 3 agrupadas
  por la fila de arriba).
- Para la máquina del capítulo (Q = {q0, qa}, Γ = {0, 1, _}) comprueba las 182 ventanas legales, K = 446,
  y las 240 variables y 11 353 cláusulas con t = 4.
- Cuenta variables, cláusulas y literales de la fórmula construida y los compara con las fórmulas cerradas
  para t = 1..8; decide la fórmula con un DPLL y la compara con la máquina en las 30 cadenas de largo 1 a 4.
"""
import builtins
import itertools
import math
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
# Paleta: una por familia: celda azul, inicio verde, acepta rojo, mov naranja; gris = referencias.
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2f6fdd", "#e08a1e", "#2e9e5b", "#d64545", "#9aa5b1"

Q = ["q0", "qa"]
GAMMA = ["0", "1", "_"]
ACEPTA = ["qa"]
DELTA = {("q0", "0"): [("q0", "0", 1)], ("q0", "1"): [("q0", "1", 1), ("qa", "1", 1)]}


# ---------------------------------------------------------------- máquina y ventanas
def sucesoras(fila, delta, Q):
    j = next(i for i, s in enumerate(fila) if s in Q)
    q, a = fila[j], fila[j + 1]
    movs = delta.get((q, a), [])
    if not movs:
        return [fila]                        # detenida: se repite
    res = []
    for q2, b, d in movs:
        f = list(fila)
        if d == 1:
            if fila[j + 2] == "#":
                continue
            f[j], f[j + 1] = b, q2
        else:
            if fila[j - 1] == "#":
                continue
            f[j - 1], f[j], f[j + 1] = q2, fila[j - 1], b
        res.append(tuple(f))
    return res


def legales(delta, Q, G, L=5):
    S = set()
    for cinta in itertools.product(G, repeat=L):
        for h in range(L):
            for q in Q:
                fila = ("#",) + cinta[:h] + (q,) + cinta[h:] + ("#",)
                for g in sucesoras(fila, delta, Q):
                    for j in range(1, len(fila) - 1):
                        S.add(fila[j - 1:j + 2] + g[j - 1:j + 2])
    return S


def ventana_agrupada(LEG, SIM):
    """Cláusulas de una ventana: listas de (posición 0..5, símbolo, signo). Posiciones 0-2 arriba, 3-5 abajo."""
    cl = []
    for a in itertools.product(SIM, repeat=3):
        abajo = [w[3:] for w in LEG if w[:3] == a]
        neg_a = [(k, a[k], False) for k in range(3)]
        if not abajo:
            cl.append(neg_a)
            continue
        Sk = [sorted({b[k] for b in abajo}) for k in range(3)]
        for k in range(3):
            cl.append(neg_a + [(3 + k, s, True) for s in Sk[k]])
        bs = set(abajo)
        for b in itertools.product(*Sk):
            if b not in bs:
                cl.append(neg_a + [(3 + k, b[k], False) for k in range(3)])
    return cl


# ---------------------------------------------------------------- la fórmula
def cook_levin(w, t, Q, G, acepta, VENT):
    SIM = Q + G + ["#"]
    C = len(SIM)
    idx = {s: k for k, s in enumerate(SIM)}
    W = t + 4

    def x(i, j, s):
        return 1 + (i * W + j) * C + idx[s]

    fam = {"celda": [], "inicio": [], "acepta": [], "mov": []}
    for i in range(t + 1):
        for j in range(W):
            fam["celda"].append([x(i, j, s) for s in SIM])
            for s, r in itertools.combinations(SIM, 2):
                fam["celda"].append([-x(i, j, s), -x(i, j, r)])
    inicio = ["#", Q[0]] + list(w) + ["_"] * (t + 1 - len(w)) + ["#"]
    for j, s in enumerate(inicio):
        fam["inicio"].append([x(0, j, s)])
    fam["acepta"].append([x(i, j, q) for i in range(t + 1) for j in range(W) for q in acepta])
    for i in range(t):
        for j in range(1, W - 1):
            pos = [(i, j - 1), (i, j), (i, j + 1), (i + 1, j - 1), (i + 1, j), (i + 1, j + 1)]
            for c in VENT:
                fam["mov"].append([x(*pos[p], s) if sg else -x(*pos[p], s) for p, s, sg in c])
    return fam, C * (t + 1) * W


def dpll(clausulas, nvars):
    asig = [0] * (nvars + 1)
    ocurre = [[] for _ in range(2 * nvars + 2)]
    for k, c in enumerate(clausulas):
        for l in c:
            ocurre[l if l > 0 else nvars - l].append(k)

    def val(l):
        v = asig[abs(l)]
        return 0 if v == 0 else (v if l > 0 else -v)

    def propaga(rastro, cola):
        while cola:
            l = cola.pop()
            if val(l) == 1:
                continue
            if val(l) == -1:
                return False
            asig[abs(l)] = 1 if l > 0 else -1
            rastro.append(abs(l))
            neg = -l
            for k in ocurre[neg if neg > 0 else nvars - neg]:
                libres, sat = [], False
                for m in clausulas[k]:
                    v = val(m)
                    if v == 1:
                        sat = True
                        break
                    if v == 0:
                        libres.append(m)
                if sat:
                    continue
                if not libres:
                    return False
                if len(libres) == 1:
                    cola.append(libres[0])
        return True

    def resuelve():
        rastro = []
        for c in clausulas:
            if all(val(m) == -1 for m in c):
                return False
        for c in clausulas:
            if not any(val(m) == 1 for m in c):
                libres = [m for m in c if val(m) == 0]
                for l in libres:
                    rastro = []
                    if propaga(rastro, [l]) and resuelve():
                        return True
                    for v in rastro:
                        asig[v] = 0
                return False
        return True

    inicial = []
    unit = [c[0] for c in clausulas if len(c) == 1]
    if not propaga(inicial, unit):
        return False
    return resuelve()


def acepta_maquina(w, t):
    fila = ("#", Q[0]) + tuple(w) + ("_",) * (t + 1 - len(w)) + ("#",)
    frente = {fila}
    for _ in range(t + 1):
        if any(s in ACEPTA for f in frente for s in f):
            return True
        frente = {g for f in frente for g in sucesoras(f, DELTA, Q)}
    return False


def cerrado(Qn, Gn, t, K, LK, F=1):
    C = Qn + Gn + 1
    celdas = (t + 1) * (t + 4)
    v = C * celdas
    c = dict(celda=celdas * (1 + math.comb(C, 2)), inicio=t + 4, acepta=1, mov=t * (t + 2) * K)
    l = dict(celda=celdas * C * C, inicio=t + 4, acepta=F * celdas, mov=t * (t + 2) * LK)
    return v, c, l


def fig1(ts, filas):
    fig, axs = plt.subplots(1, 2, figsize=(10.6, 3.9))
    fams = [("celda", AZUL), ("inicio", VERDE), ("acepta", ROJO), ("mov", NARANJA)]
    for k, (titulo, col) in enumerate((("cláusulas", 1), ("literales", 2))):
        ax = axs[k]
        for f, c in fams:
            ax.loglog(ts, [filas[t][col][f] for t in ts], "o-", color=c, label=f, ms=4)
        ax.loglog(ts, [3 * t * t for t in ts], ":", color=GRIS, label="∝ t²")
        ax.set_xlabel("t"); ax.set_ylabel(titulo); ax.legend(fontsize=7); ax.grid(alpha=.3, which="both")
        ax.set_title(f"{titulo.capitalize()} por familia (máquina del capítulo)", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_familias.png"), dpi=130)
    plt.close(fig)


def fig2(VENT):
    from collections import Counter
    cnt = Counter(len(c) for c in VENT)
    tipos = sorted(cnt)
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    ax.bar([str(t) for t in tipos], [cnt[t] for t in tipos], color=NARANJA)
    for t in tipos:
        ax.text(str(t), cnt[t] + 4, str(cnt[t]), ha="center", fontsize=9)
    ax.set_xlabel("literales por cláusula"); ax.set_ylabel("cláusulas")
    ax.set_title(f"Las K = {len(VENT)} cláusulas de una ventana, por largo "
                 f"({sum(map(len, VENT))} literales)", fontsize=10)
    ax.grid(alpha=.3, axis="y"); ax.set_ylim(0, max(cnt.values()) * 1.12)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_ventana.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    SIM = Q + GAMMA + ["#"]
    LEG = {L: legales(DELTA, Q, GAMMA, L) for L in (4, 5, 6, 7)}
    print(f"ventanas legales con 4, 5, 6 y 7 celdas de cinta: {[len(v) for v in LEG.values()]} de "
          f"{len(SIM) ** 6} posibles")
    VENT = ventana_agrupada(LEG[5], SIM)
    K, LK = len(VENT), sum(map(len, VENT))
    from collections import Counter
    print(f"K = {K} cláusulas por ventana, con {LK} literales; por largo: {sorted(Counter(len(c) for c in VENT).items())}")
    vacias = sum(1 for a in itertools.product(SIM, repeat=3) if not any(w[:3] == a for w in LEG[5]))
    print(f"tuplas de arriba sin ventana legal: {vacias} de {len(SIM) ** 3}; con alguna: {len(SIM) ** 3 - vacias}")
    prod = 0
    for a in itertools.product(SIM, repeat=3):
        ab = {w[3:] for w in LEG[5] if w[:3] == a}
        if ab:
            Sk = [{b[k] for b in ab} for k in range(3)]
            prod += len(Sk[0]) * len(Sk[1]) * len(Sk[2]) - len(ab)
    print(f"cláusulas por columna: {3 * (len(SIM) ** 3 - vacias)}; cláusulas de combinaciones ilegales de abajo: {prod}")
    filas = {}
    for t in range(1, 9):
        fam, nv = cook_levin("0" * t, t, Q, GAMMA, ACEPTA, VENT)
        c = {f: len(v) for f, v in fam.items()}
        l = {f: sum(map(len, v)) for f, v in fam.items()}
        v2, c2, l2 = cerrado(len(Q), len(GAMMA), t, K, LK)
        assert nv == v2 and c == c2 and l == l2, (t, c, c2, l, l2)
        filas[t] = (nv, c, l)
    for t in (4, 8):
        nv, c, l = filas[t]
        print(f"t = {t}: variables {nv}; cláusulas {c} = {sum(c.values())}; literales {l} = {sum(l.values())}")
    print("las fórmulas cerradas coinciden con la fórmula construida para t = 1..8")
    c4 = filas[4][1]
    print(f"con t = 4, mov tiene el {100 * c4['mov'] / sum(c4.values()):.0f} % de las cláusulas")
    # el capítulo calcula el tamaño hasta t = 128 con la fórmula cerrada
    for t in (64, 128):
        _, c, l = cerrado(len(Q), len(GAMMA), t, K, LK)
        print(f"t = {t}: cláusulas {sum(c.values())}, literales {sum(l.values())}")
    r = sum(cerrado(2, 3, 128, K, LK)[1].values()) / sum(cerrado(2, 3, 64, K, LK)[1].values())
    print(f"cláusulas con t = 128 / con t = 64: {r:.2f}")
    # la fórmula decide lo mismo que la máquina
    dif = 0
    n = 0
    for L in range(1, 5):
        for w in itertools.product("01", repeat=L):
            w = "".join(w)
            fam, nv = cook_levin(w, L, Q, GAMMA, ACEPTA, VENT)
            cl = [c for v in fam.values() for c in v]
            dif += dpll(cl, nv) != acepta_maquina(w, L)
            n += 1
    print(f"DPLL sobre phi_w contra la máquina en las {n} cadenas de largo 1 a 4 (t = |w|): {dif} diferencias")
    fig1(list(range(1, 9)) + [16, 32, 64, 128], {**filas, **{t: (None,) + cerrado(len(Q), len(GAMMA), t, K, LK)[1:]
                                                          for t in (16, 32, 64, 128)}})
    fig2(VENT)
    guardar_salida()
