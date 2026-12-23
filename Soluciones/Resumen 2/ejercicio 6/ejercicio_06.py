"""Ejercicio 6 del resumen de la Parte II: tareas con duraciones y plazos.

La tarea i dura t[i] >= 1 y tiene plazo d[i].  Un conjunto S de tareas es FACTIBLE si se
pueden hacer una tras otra, desde el instante 0 y sin huecos, terminando cada una a más
tardar en su plazo.  Las tareas se numeran desde 0 en el código y desde 1 en el texto.

Se corre con `python ejercicio_06.py` y escribe el informe de las cuentas de ejercicio-06.md.
"""
from __future__ import annotations

import itertools
from collections import defaultdict
from itertools import combinations, combinations_with_replacement, permutations

# La instancia de tres tareas de (b) y (c): t = (2, 1, 1), d = (2, 2, 2), en el texto tareas 1, 2, 3.
T3 = [2, 1, 1]
D3 = [2, 2, 2]


# --------------------------------------------------------------------------- #
# (a) El oráculo: el plazo más cercano primero (capítulo 9) y mirar si alguien llega tarde
# --------------------------------------------------------------------------- #
def terminaciones(orden, t):
    """Instante de terminación de cada tarea de `orden`, atendidas una tras otra desde 0."""
    fin, salida = 0, []
    for i in orden:
        fin += t[i]
        salida.append(fin)
    return salida


def retraso_maximo(orden, t, d):
    """L = max_i max(0, f_i - d_i) (capítulo 9, §2).  El conjunto vacío tiene L = 0."""
    return max([max(0, f - d[i]) for i, f in zip(orden, terminaciones(orden, t))], default=0)


def oraculo(S, t, d):
    """¿Es factible S?  Plazo más cercano primero y una pasada.  Costo O(n log n).

    Correcto por el teorema del capítulo 9: ese orden minimiza L, y S es factible
    si y solo si el mínimo de L vale 0."""
    return retraso_maximo(sorted(S, key=lambda i: d[i]), t, d) == 0


def oraculo_demanda(S, t, d):
    """La misma pregunta, como desigualdad (generaliza el Lema 3 del capítulo 10):
    la duración total de las tareas de plazo <= tau cabe en tau, para todo tau."""
    return all(sum(t[i] for i in S if d[i] <= tau) <= tau for tau in {d[i] for i in S})


def oraculo_fuerza_bruta(S, t, d):
    """Definición literal: existe un orden en que todas terminan a tiempo.  Factorial."""
    S = list(S)
    if not S:
        return True
    return any(all(f <= d[i] for i, f in zip(p, terminaciones(p, t))) for p in permutations(S))


def oraculo_mas_corta_primero(S, t, d):
    """Error plantado: ordena por duración y no por plazo."""
    return retraso_maximo(sorted(S, key=lambda i: t[i]), t, d) == 0


def oraculo_atajo(S, t, d):
    """Error plantado, el atajo del capítulo 10, §9: mira solo el instante del último plazo."""
    S = list(S)
    if not S:
        return True
    ultimo = max(d[i] for i in S)
    return sum(t[i] for i in S) <= ultimo


# --------------------------------------------------------------------------- #
# La familia de conjuntos factibles
# --------------------------------------------------------------------------- #
def familia(t, d, oraculo_=oraculo):
    """Todos los conjuntos factibles, como máscaras de bits (bit i = tarea i)."""
    n = len(t)
    F = set()
    for m in range(1 << n):
        S = [i for i in range(n) if m >> i & 1]
        if oraculo_(S, t, d):
            F.add(m)
    return F


def elementos(m):
    return [i for i in range(m.bit_length()) if m >> i & 1]


def es_sistema_de_independencia(F, n):
    """(I1) el vacío está; (I2) herencia."""
    if 0 not in F:
        return False
    return all((m & ~(1 << i)) in F for m in F for i in elementos(m))


def violaciones_I3(F, n):
    """Todos los pares (A, B) con |A| < |B| en F tales que ningún e de B \\ A se puede agregar a A."""
    pares = []
    for A in F:
        for B in F:
            if bin(A).count("1") < bin(B).count("1"):
                if not any((A | (1 << e)) in F for e in elementos(B & ~A)):
                    pares.append((A, B))
    return pares


def es_matroide(F, n):
    return es_sistema_de_independencia(F, n) and not violaciones_I3(F, n)


def bases(F, n):
    """Los independientes maximales."""
    return sorted(m for m in F if not any((m | (1 << e)) in F for e in range(n) if not m >> e & 1))


# --------------------------------------------------------------------------- #
# El goloso del capítulo 10 y los pesos del Teorema 2
# --------------------------------------------------------------------------- #
def goloso(E, w, independiente, desempate=None):
    """Recorre E de mayor a menor peso y agrega lo que deja el conjunto independiente.
    `desempate` es una lista con los elementos en orden de prioridad para los empates de peso
    (por defecto, por índice creciente)."""
    rango = {e: r for r, e in enumerate(desempate if desempate is not None else sorted(E))}
    S = []
    for e in sorted(E, key=lambda e: (-w[e], rango[e])):
        if independiente(S + [e]):
            S.append(e)
    return S


def peso(S, w):
    return sum(w[e] for e in S)


def optimo(F, w):
    """El mayor peso entre todos los conjuntos factibles (fuerza bruta sobre la familia)."""
    return max(peso(elementos(m), w) for m in F)


def pesos_teorema2(n, A, B):
    """w = a+2 en A, a+1 en B \\ A, 0 en el resto, con a = |A| (capítulo 10, §6)."""
    a = bin(A).count("1")
    return [a + 2 if A >> e & 1 else a + 1 if B >> e & 1 else 0 for e in range(n)]


def pesos_rotos(n, A, B):
    """La versión rota del libro: el mismo peso en A y en B."""
    return [1 if (A | B) >> e & 1 else 0 for e in range(n)]


# --------------------------------------------------------------------------- #
# (d) Duraciones iguales: la reducción al caso unitario
# --------------------------------------------------------------------------- #
def plazos_en_casillas(t_comun, d):
    """d'_i = piso(d_i / t): cuántas casillas completas de largo t caben antes del plazo."""
    return [di // t_comun for di in d]


def cabe_unitario(S, dp):
    """Tareas unitarias con plazos dp (que pueden valer 0): la que va en la posición p (1-based,
    por plazo creciente) necesita dp >= p.  Equivale a N_tau(S) <= tau para todo tau >= 0."""
    return all(p <= dp[i] for p, i in enumerate(sorted(S, key=lambda i: dp[i]), start=1))


def intercambio_constructivo(A, B, dp):
    """La demostración de (I3) del Lema 4 del capítulo 10, ejecutable, con plazos dp >= 0.
    Devuelve (k, x): el mayor k con N_k(B) <= N_k(A) y una tarea x de B \\ A con dp[x] > k."""
    A, B = elementos(A), elementos(B)
    M = max([dp[i] for i in A + B], default=0)
    N = lambda S, k: sum(1 for i in S if dp[i] <= k)
    k = max(k for k in range(M + 1) if N(B, k) <= N(A, k))
    x = next(i for i in B if i not in A and dp[i] > k)
    return k, x


# --------------------------------------------------------------------------- #
# Lo que hacer cuando el matroide falla: programación dinámica sobre el plazo más cercano
# --------------------------------------------------------------------------- #
def mejor_peso_dp(t, d, w):
    """Máximo peso de un conjunto factible.  Se recorren las tareas por plazo creciente y el
    estado es el tiempo total ya ocupado: por (a), un conjunto es factible si y solo si lo es
    en ese orden.  Costo O(n * min(sum t, max d))."""
    mejor = {0: 0}
    for i in sorted(range(len(t)), key=lambda i: d[i]):
        nuevo = dict(mejor)
        for ocupado, valor in mejor.items():
            f = ocupado + t[i]
            if f <= d[i] and nuevo.get(f, -1) < valor + w[i]:
                nuevo[f] = valor + w[i]
        mejor = nuevo
    return max(mejor.values())


# --------------------------------------------------------------------------- #
# Barrido exhaustivo de instancias pequeñas
# --------------------------------------------------------------------------- #
def clasificar(nmax, durs=(1, 2, 3), plazos=range(1, 7)):
    """Todas las instancias de a lo sumo `nmax` tareas con duraciones en `durs` y plazos en `plazos`,
    como multiconjuntos de pares (t, d) (el matroide no depende del orden de las tareas).
    Devuelve {(n, iguales): [instancias, no_matroides, no_sistema]}; iguales = ¿todas duran lo mismo?"""
    tipos = [(ti, di) for ti in durs for di in plazos]
    cuenta = defaultdict(lambda: [0, 0, 0])
    primeros = {}
    for n in range(1, nmax + 1):
        for inst in combinations_with_replacement(tipos, n):
            t = [x[0] for x in inst]
            d = [x[1] for x in inst]
            iguales = len(set(t)) == 1
            F = familia(t, d)
            c = cuenta[(n, iguales)]
            c[0] += 1
            if not es_sistema_de_independencia(F, n):
                c[2] += 1
            elif violaciones_I3(F, n):
                c[1] += 1
                primeros.setdefault((n, iguales), (t, d))
    return dict(cuenta), primeros


def teorema2_en_todas(nmax, durs=(1, 2, 3), plazos=range(1, 7)):
    """Para cada instancia que NO es matroide, toma el primer par violador (A, B) y prueba el goloso con
    TODOS los desempates posibles (n! órdenes de prioridad), con los pesos del Teorema 2 y con los rotos.
    Devuelve un diccionario de conteos:
      no_matroides; t2_falla_siempre (falla con todos los desempates); t2_falla_alguna (con alguno);
      rotos_falla_siempre; rotos_falla_alguna; rotos_nunca."""
    tipos = [(ti, di) for ti in durs for di in plazos]
    r = dict.fromkeys(["no_matroides", "t2_falla_siempre", "t2_falla_alguna",
                       "rotos_falla_siempre", "rotos_falla_alguna", "rotos_nunca"], 0)
    for n in range(1, nmax + 1):
        for inst in combinations_with_replacement(tipos, n):
            t = [x[0] for x in inst]
            d = [x[1] for x in inst]
            F = familia(t, d)
            V = violaciones_I3(F, n)
            if not V:
                continue
            r["no_matroides"] += 1
            A, B = V[0]
            ind = lambda S: sum(1 << e for e in S) in F
            for etiqueta, pesos in (("t2", pesos_teorema2(n, A, B)), ("rotos", pesos_rotos(n, A, B))):
                w = dict(enumerate(pesos))
                mejor = optimo(F, w)
                fallos = [peso(goloso(range(n), w, ind, list(p)), w) < mejor for p in permutations(range(n))]
                if etiqueta == "t2":
                    r["t2_falla_siempre"] += all(fallos)
                    r["t2_falla_alguna"] += any(fallos)
                else:
                    r["rotos_falla_siempre"] += all(fallos)
                    r["rotos_falla_alguna"] += any(fallos)
                    r["rotos_nunca"] += not any(fallos)
    return r


def en_texto(S):
    return "{" + ", ".join(str(i + 1) for i in sorted(S)) + "}" if S else "∅"


# --------------------------------------------------------------------------- #
# Informe
# --------------------------------------------------------------------------- #
def informe():
    t, d, n = T3, D3, 3
    print("== (a) Un ejemplo de traza del oráculo: t = (4, 2, 3, 1), d = (9, 3, 7, 10) ==")
    t4, d4 = [4, 2, 3, 1], [9, 3, 7, 10]
    orden = sorted(range(4), key=lambda i: d4[i])
    print("orden por plazo:", [i + 1 for i in orden], " terminan en", terminaciones(orden, t4),
          " plazos", [d4[i] for i in orden], " L =", retraso_maximo(orden, t4, d4),
          " factible:", oraculo(range(4), t4, d4))

    print("\n== (b) La instancia de tres tareas: t = (2, 1, 1), d = (2, 2, 2) ==")
    F = familia(t, d)
    print("conjuntos factibles:", ", ".join(en_texto(elementos(m)) for m in sorted(F, key=lambda m: (bin(m).count('1'), m))))
    todos = [m for m in range(1 << n)]
    print("no factibles:       ", ", ".join(en_texto(elementos(m)) for m in todos if m not in F))
    print("bases (maximales):  ", ", ".join(en_texto(elementos(m)) for m in bases(F, n)))
    print("(I1), (I2):", es_sistema_de_independencia(F, n), "  matroide:", es_matroide(F, n))
    for A, B in violaciones_I3(F, n):
        print(f"(I3) falla con A = {en_texto(elementos(A))}, B = {en_texto(elementos(B))}")
    print("duración total por plazo 2:  D_2(A) =", sum(t[i] for i in (0,)), " D_2(B) =", t[1] + t[2])

    print("\n== (c) Los pesos del Teorema 2 y el goloso ==")
    (A, B), = violaciones_I3(F, n)
    w = dict(enumerate(pesos_teorema2(n, A, B)))
    print("pesos:", [w[i] for i in range(n)])
    ind = lambda S: oraculo(S, t, d)
    S = goloso(range(n), w, ind)
    print("goloso toma", en_texto(S), "peso", peso(S, w), "; óptimo", optimo(F, w),
          "con", en_texto(elementos(max(F, key=lambda m: peso(elementos(m), w)))))
    wr = dict(enumerate(pesos_rotos(n, A, B)))
    for nombre, desempate in (("empates por índice creciente", [0, 1, 2]), ("empates por índice decreciente", [2, 1, 0])):
        Sr = goloso(range(n), wr, ind, desempate)
        print(f"pesos rotos (1, 1, 1), {nombre}: goloso toma {en_texto(Sr)} peso {peso(Sr, wr)}; óptimo {optimo(F, wr)}")
    for nombre, desempate in (("empates por índice creciente", [0, 1, 2]), ("empates por índice decreciente", [2, 1, 0])):
        S2 = goloso(range(n), w, ind, desempate)
        print(f"pesos del Teorema 2 (3, 2, 2), {nombre}: goloso toma {en_texto(S2)} peso {peso(S2, w)}")
    print("DP:", mejor_peso_dp(t, d, [w[i] for i in range(n)]))

    print("\n== Barrido: instancias de a lo sumo 5 tareas, t en {1,2,3}, d en {1..6} ==")
    cuenta, primeros = clasificar(5)
    print(f"{'n':>2} {'duraciones':>11} {'instancias':>11} {'no matroides':>13} {'no son sistema':>15}")
    for (n_, iguales), (inst, nm, ns) in sorted(cuenta.items()):
        print(f"{n_:>2} {'iguales' if iguales else 'distintas':>11} {inst:>11} {nm:>13} {ns:>15}")
    for clave, (tt, dd) in sorted(primeros.items()):
        print("primera instancia que no es matroide con n =", clave[0], ":", "t =", tt, "d =", dd)
    r = teorema2_en_todas(4)
    print("Teorema 2 contra todos los desempates (n <= 4):")
    for clave, valor in r.items():
        print(f"  {clave:20} {valor}")


if __name__ == "__main__":
    informe()
