"""Ejercicio 8 del resumen de la Parte II: Dinic contra push-relabel FIFO (con relabel global y gap),
medidos en operaciones y en tiempo sobre tres familias de redes.

Todo lo que ejercicio-08.md afirma sale de una ejecución de este módulo, de ejercicio_08_medir.py
(que escribe ejercicio_08_resultados.csv) o de test_ejercicio_08.py.

Qué es del libro y qué es nuevo
  * Las tres familias son las de los capítulos: escalera / red_bipartita (cap. 13, §12), embudo y
    aleatoria (cap. 14, §11) y red_en_capas (cap. 13, §8), copiadas sin cambiar su comportamiento
    para medir sobre exactamente las mismas redes.
  * dinic_contado es el Dinic del capítulo 13, §8 (niveles + empujar con el puntero it[u]) con contadores.
    dinic_libro es el mismo código sin contadores, para medir cuánto cuestan los contadores.
  * fifo es la descarga con cola FIFO y arista actual del capítulo 14, §9, con las dos heurísticas del §11
    escritas como en mayor_etiqueta del libro (mover, relabel_global, gap).  Sin las heurísticas es el FIFO
    "puro" de la demostración de O(V³).

Convención de redes: una red es (n, aristas, s, t) con aristas = [(u, v, capacidad)], s = 0, t = n - 1.
La arista i ocupa la posición 2i de `cap` y su inversa la 2i + 1, como en los dos capítulos.
"""
from __future__ import annotations

import math
import random
import sys
from collections import deque

sys.setrecursionlimit(10_000)
INF = float("inf")


# --------------------------------------------------------------------------- #
# Las tres familias (copiadas de los capítulos)
# --------------------------------------------------------------------------- #
def aleatoria(n, m, cmax, rng):                        # cap. 14, §4
    return [(*rng.sample(range(n), 2), rng.randint(1, cmax)) for _ in range(m)]


def red_bipartita(L, R, aristas_xy, orden_s=None):    # cap. 13, §12
    n = L + R + 2
    A = [(0, 1 + x, 1) for x in (orden_s or range(L))]
    A += [(1 + x, 1 + L + y, 1) for x, y in aristas_xy]
    A += [(1 + L + y, n - 1, 1) for y in range(R)]
    return n, A


def escalera(k):                                       # cap. 13, §12
    aristas_xy, orden_s, base = [], [], 0
    for m in range(1, k + 1):
        xs = list(range(base, base + m))
        orden_s += xs[1:] + xs[:1]                      # x_1 al final
        for i in range(m):
            if i > 0:
                aristas_xy.append((base + i, base + i - 1))   # primero y_{i-1}
            aristas_xy.append((base + i, base + i))
        base += m
    return base, base, aristas_xy, orden_s


def embudo(n, r):                                      # cap. 14, §11
    A = [(u, v, c) for u, v, c in aleatoria(n, 4 * n, 100, r)
         if v != 0 and u != n - 1]                      # nada entra a s ni sale de t
    A += [(0, v, 100) for v in r.sample(range(1, n - 1), n // 4)]
    A += [(u, n - 1, r.randint(1, 100)) for u in r.sample(range(1, n - 1), 5)]
    return A


def red_en_capas(rng, k, w, cmax):                     # cap. 13, §8
    n = k * w + 2
    A = [(0, 1 + j, rng.randint(1, cmax)) for j in range(w)]
    for c in range(k - 1):                              # capa c -> capa c + 1
        for i in range(w):
            for j in range(w):
                if rng.random() < 0.5:
                    u, v = 1 + c * w + i, 1 + (c + 1) * w + j
                    A.append((u, v, rng.randint(1, cmax)))
    A += [(1 + (k - 1) * w + j, n - 1, rng.randint(1, cmax)) for j in range(w)]
    return n, A


def semilla(familia, tam, i):
    """Semilla de texto: Python la convierte con sha512, así que no depende de la máquina."""
    return random.Random(f"ej08/{familia}/{tam}/{i}")


def instancia(familia, tam, i=0):
    """La red (n, aristas) de la familia con parámetro `tam`.

    escaleras: tam = k, k escaleras de largo 1..k, V = k² + k + 2 (determinista, ignora i)
    embudo:    tam = V
    capas:     tam = w, k = w capas de w vértices, V = w² + 2
    """
    if familia == "escaleras":
        return red_bipartita(*escalera(tam))
    rng = semilla(familia, tam, i)
    if familia == "embudo":
        return tam, embudo(tam, rng)
    if familia == "capas":
        return red_en_capas(rng, tam, tam, 10)
    raise ValueError(familia)


def es_unitaria(n, aristas, s, t):
    """La definición del capítulo 13, §12: capacidades 1, sin antiparalelas (ni paralelas) y cada
    vértice distinto de s y t con una sola arista de entrada o una sola de salida (a lo sumo una)."""
    if any(c != 1 for _, _, c in aristas):
        return False
    pares = [(u, v) for u, v, _ in aristas]
    if len(set(pares)) != len(pares):
        return False
    conj = set(pares)
    if any((v, u) in conj for u, v in conj):
        return False
    entra, sale = [0] * n, [0] * n
    for u, v in pares:
        sale[u] += 1
        entra[v] += 1
    return all(entra[v] <= 1 or sale[v] <= 1 for v in range(n) if v not in (s, t))


# --------------------------------------------------------------------------- #
# La red residual (la del capítulo 13: la arista i en 2i, su inversa en 2i + 1)
# --------------------------------------------------------------------------- #
def red(n, aristas):
    ady = [[] for _ in range(n)]
    hacia, cap = [], []
    for u, v, c in aristas:
        ady[u].append(len(hacia)); hacia.append(v); cap.append(c)
        ady[v].append(len(hacia)); hacia.append(u); cap.append(0)
    return ady, hacia, cap


# --------------------------------------------------------------------------- #
# Dinic (cap. 13, §8)
# --------------------------------------------------------------------------- #
def dinic_contado(n, aristas, s, t):
    """Dinic con contadores.  Cuenta, por fase (una fase = una BFS que llega a t):

      dist       distancia de s a t al empezar la fase
      aug        aumentos (llamadas de empujar desde s que devuelven flujo)
      bfs        aristas examinadas por la BFS: cada vértice sacado de la cola examina todas sus posiciones
      dfs        aristas examinadas por empujar: una por cada vuelta de su `while`
      avances    de ellas, las que avanzan el puntero it[u]
      en_camino  de ellas, las que mandaron flujo y dejan el puntero (cada aumento de largo ℓ aporta ℓ)
      llamadas   las veces que empujar entra en un vértice nuevo (los "pasos" del Lema 4)

    Siempre dfs = avances + en_camino.  La BFS final, la que no llega a t, no es una fase pero se paga:
    sus aristas van en bfs_final."""
    ady, hacia, cap = R = red(n, aristas)
    fases, total, bfs_final = [], 0, 0
    while True:
        nivel = [-1] * n
        nivel[s] = 0
        cola, bfs = deque([s]), 0
        while cola:
            u = cola.popleft()
            bfs += len(ady[u])
            for e in ady[u]:
                if cap[e] > 0 and nivel[hacia[e]] < 0:
                    nivel[hacia[e]] = nivel[u] + 1
                    cola.append(hacia[e])
        if nivel[t] < 0:
            bfs_final = bfs
            break
        it = [0] * n
        c = [0, 0, 0, 0]                       # examinadas, avances, en_camino, llamadas

        def empujar(u, x):
            if u == t:
                return x
            lista = ady[u]
            while it[u] < len(lista):
                e = lista[it[u]]
                c[0] += 1
                v = hacia[e]
                if cap[e] > 0 and nivel[v] == nivel[u] + 1:
                    c[3] += 1
                    y = empujar(v, min(x, cap[e]))
                    if y > 0:
                        cap[e] -= y
                        cap[e ^ 1] += y
                        c[2] += 1
                        return y               # el puntero se queda: a e le puede sobrar
                it[u] += 1                     # e no sirve más en esta fase
                c[1] += 1
            return 0

        flujo, aug = 0, 0
        while (y := empujar(s, INF)) > 0:
            flujo += y
            aug += 1
        total += flujo
        fases.append(dict(dist=nivel[t], flujo=flujo, aug=aug, bfs=bfs, dfs=c[0],
                          avances=c[1], en_camino=c[2], llamadas=c[3]))
    bfs_total = sum(f["bfs"] for f in fases) + bfs_final
    dfs_total = sum(f["dfs"] for f in fases)
    return dict(valor=total, fases=fases, n_fases=len(fases), bfs_final=bfs_final,
                bfs_total=bfs_total, dfs_total=dfs_total, examinadas=bfs_total + dfs_total,
                trabajo=bfs_total + dfs_total, aug=sum(f["aug"] for f in fases),
                R=R)


def dinic_libro(n, aristas, s, t):
    """El Dinic del capítulo 13, §8, sin contadores (niveles, empujar, dinic).  Es la versión que se cronometra;
    devuelve (valor, residual final) para exigir que coincida con la de dinic_contado."""
    ady, hacia, cap = red(n, aristas)

    def empujar(u, x, nivel, it):
        if u == t:
            return x
        while it[u] < len(ady[u]):
            e = ady[u][it[u]]
            v = hacia[e]
            if cap[e] > 0 and nivel[v] == nivel[u] + 1:
                y = empujar(v, min(x, cap[e]), nivel, it)
                if y > 0:
                    cap[e] -= y
                    cap[e ^ 1] += y
                    return y
            it[u] += 1
        return 0

    total = 0
    while True:
        nivel = [-1] * n
        nivel[s] = 0
        cola = deque([s])
        while cola:
            u = cola.popleft()
            for e in ady[u]:
                if cap[e] > 0 and nivel[hacia[e]] < 0:
                    nivel[hacia[e]] = nivel[u] + 1
                    cola.append(hacia[e])
        if nivel[t] < 0:
            return total, cap
        it, fase = [0] * n, 0
        while (y := empujar(s, INF, nivel, it)) > 0:
            fase += y
        total += fase


# --------------------------------------------------------------------------- #
# Push-relabel FIFO (cap. 14, §9) con relabel global y gap (§11)
# --------------------------------------------------------------------------- #
def fifo(n, aristas, s, t, gap=False, global_cada=None, vigilar=False):
    """Descarga con cola FIFO y arista actual.  `gap` y `global_cada` activan las heurísticas del §11
    exactamente como mayor_etiqueta del libro: el relabel global se hace al empezar y cada
    `global_cada * n` reetiquetados locales; el gap, tras cada reetiquetado, recorre los n vértices.

    Contadores:
      sat, nosat          empujes saturantes y no saturantes (los de la inicialización van en `init`)
      reetiq              reetiquetados locales
      sub_loc/glob/gap    altura total ganada por cada causa (suma de las subidas), y n_sub_* cuántas
                          veces subió un vértice por esa causa.  Las demostraciones de las §6 a §9 acotan
                          la suma de las tres por (2V - 1)(V - 2) < 2V².
      glob, gaps          relabels globales y huecos detectados
      descargas           vértices sacados de la cola
      avances             posiciones de la arista actual que se dejan atrás
      esc_reetiq          posiciones leídas para calcular los reetiquetados (grado del vértice, cada vez)
      bfs_glob, esc_gap   aristas leídas por las BFS globales y vértices recorridos por los gaps
    `trabajo` suma todo lo anterior que cuesta tiempo: es lo que O(V³) acota."""
    ady, dst, cap = red(n, aristas)
    h, e, actual = [0] * n, [0] * n, [0] * n
    h[s] = n
    en_altura = [0] * (2 * n)                   # vértices distintos de s con altura k < n
    en_altura[0] = n - 1
    cola = deque()
    C = dict(sat=0, nosat=0, init=0, reetiq=0, glob=0, gaps=0, descargas=0, avances=0,
             esc_reetiq=0, bfs_glob=0, esc_gap=0)
    for causa in ("loc", "glob", "gap"):
        C["sub_" + causa] = 0
        C["n_sub_" + causa] = 0
    previa = [0] * n

    def empujar(u, k, d):
        v = dst[k]
        cap[k] -= d
        cap[k ^ 1] += d
        if e[v] == 0 and v != s and v != t:
            cola.append(v)
        e[u] -= d
        e[v] += d

    def subir(v, nueva, causa):                 # cambia la altura, la cuenta y reinicia la arista actual
        viejo = h[v]
        if viejo < n:
            en_altura[viejo] -= 1
        h[v] = nueva
        if nueva < n:
            en_altura[nueva] += 1
        actual[v] = 0
        C["sub_" + causa] += nueva - viejo
        C["n_sub_" + causa] += 1

    def relabel_global():                       # h(v) = distancia residual a t, o a s más n, o 2n - 1
        nueva = [None] * n
        for raiz, base in ((t, 0), (s, n)):
            nueva[raiz] = base
            q = deque([raiz])
            while q:
                v = q.popleft()
                C["bfs_glob"] += len(ady[v])
                for k in ady[v]:
                    u = dst[k]                  # la arista residual es u -> v: k ^ 1
                    if cap[k ^ 1] > 0 and nueva[u] is None:
                        nueva[u] = nueva[v] + 1
                        q.append(u)
        for v in range(n):
            if v in (s, t):
                continue
            nv = nueva[v] if nueva[v] is not None else 2 * n - 1
            if nv > h[v]:
                subir(v, nv, "glob")
        C["glob"] += 1

    def chequear_alturas():                     # el invariante de la §3 y el estado de la §1
        assert h[s] == n and h[t] == 0
        for u in range(n):
            assert 0 <= h[u] <= 2 * n - 1 and h[u] >= previa[u], (u, h[u], previa[u])
            for k in ady[u]:
                assert cap[k] >= 0
                if cap[k] > 0:
                    assert h[u] <= h[dst[k]] + 1, f"arista residual ({u}, {dst[k]})"
        previa[:] = h
        exceso = [0] * n
        for i, (u, v, c) in enumerate(aristas):
            f = cap[2 * i + 1]
            assert 0 <= f <= c and cap[2 * i] == c - f
            exceso[u] -= f
            exceso[v] += f
        assert all(e[v] == exceso[v] >= 0 for v in range(n) if v not in (s, t))

    def chequear_cola():                        # todo activo espera, una sola vez, en la cola
        activos = {v for v in range(n) if v not in (s, t) and e[v] > 0}
        assert activos == set(cola) and len(cola) == len(set(cola)), (activos, list(cola))

    for k in ady[s]:                            # inicio: saturar todo lo que sale de s
        if cap[k] > 0:
            empujar(s, k, cap[k])
            C["init"] += 1
    if global_cada:
        relabel_global()
    desde_global = 0
    if vigilar:
        chequear_alturas()
        chequear_cola()
    while cola:
        u = cola.popleft()
        C["descargas"] += 1
        while e[u] > 0:
            if actual[u] == len(ady[u]):        # la arista actual llegó al final: reetiquetar (§9, lema)
                viejo = h[u]
                C["esc_reetiq"] += len(ady[u])
                subir(u, 1 + min(h[dst[k]] for k in ady[u] if cap[k] > 0), "loc")
                C["reetiq"] += 1
                desde_global += 1
                if gap and viejo < n and en_altura[viejo] == 0:        # el hueco
                    C["gaps"] += 1
                    C["esc_gap"] += n
                    for w in range(n):
                        if w != s and viejo < h[w] < n:
                            subir(w, n + 1, "gap")
                cola.append(u)                  # vuelve al final aunque le quede exceso
                if vigilar:
                    chequear_alturas()
                break
            k = ady[u][actual[u]]
            if cap[k] > 0 and h[u] == h[dst[k]] + 1:
                d = min(e[u], cap[k])
                empujar(u, k, d)
                C["sat" if cap[k] == 0 else "nosat"] += 1
                if vigilar:
                    chequear_alturas()
            else:
                actual[u] += 1
                C["avances"] += 1
        if global_cada and desde_global >= global_cada * n:
            relabel_global()
            desde_global = 0
            if vigilar:
                chequear_alturas()
        if vigilar:
            chequear_cola()
    C["empujes"] = C["sat"] + C["nosat"]
    C["subidas"] = C["reetiq"] + C["n_sub_glob"] + C["n_sub_gap"]
    C["sub_total"] = C["sub_loc"] + C["sub_glob"] + C["sub_gap"]
    C["trabajo"] = (C["empujes"] + C["init"] + C["avances"] + C["esc_reetiq"]
                    + C["bfs_glob"] + C["esc_gap"])
    return dict(valor=e[t], C=C, h=h, R=(ady, dst, cap))


def fifo_limpio(n, aristas, s, t, gap=False, global_cada=None):
    """Exactamente el mismo algoritmo que fifo(), sin contadores ni vigilancia: es lo que se cronometra.
    Devuelve (valor, alturas, residual final); los tests exigen que sean idénticos a los de fifo()."""
    ady, dst, cap = red(n, aristas)
    h, e, actual = [0] * n, [0] * n, [0] * n
    h[s] = n
    en_altura = [0] * (2 * n)
    en_altura[0] = n - 1
    cola = deque()

    def empujar(u, k, d):
        v = dst[k]
        cap[k] -= d
        cap[k ^ 1] += d
        if e[v] == 0 and v != s and v != t:
            cola.append(v)
        e[u] -= d
        e[v] += d

    def subir(v, nueva):
        viejo = h[v]
        if viejo < n:
            en_altura[viejo] -= 1
        h[v] = nueva
        if nueva < n:
            en_altura[nueva] += 1
        actual[v] = 0

    def relabel_global():
        nueva = [None] * n
        for raiz, base in ((t, 0), (s, n)):
            nueva[raiz] = base
            q = deque([raiz])
            while q:
                v = q.popleft()
                for k in ady[v]:
                    u = dst[k]
                    if cap[k ^ 1] > 0 and nueva[u] is None:
                        nueva[u] = nueva[v] + 1
                        q.append(u)
        for v in range(n):
            if v in (s, t):
                continue
            nv = nueva[v] if nueva[v] is not None else 2 * n - 1
            if nv > h[v]:
                subir(v, nv)

    for k in ady[s]:
        if cap[k] > 0:
            empujar(s, k, cap[k])
    if global_cada:
        relabel_global()
    desde_global = 0
    while cola:
        u = cola.popleft()
        while e[u] > 0:
            if actual[u] == len(ady[u]):
                viejo = h[u]
                subir(u, 1 + min(h[dst[k]] for k in ady[u] if cap[k] > 0))
                desde_global += 1
                if gap and viejo < n and en_altura[viejo] == 0:
                    for w in range(n):
                        if w != s and viejo < h[w] < n:
                            subir(w, n + 1)
                cola.append(u)
                break
            k = ady[u][actual[u]]
            if cap[k] > 0 and h[u] == h[dst[k]] + 1:
                empujar(u, k, min(e[u], cap[k]))
            else:
                actual[u] += 1
        if global_cada and desde_global >= global_cada * n:
            relabel_global()
            desde_global = 0
    return e[t], h, cap


def fifo_puro(n, aristas, s, t, **kw):
    return fifo(n, aristas, s, t, gap=False, global_cada=None, **kw)


def fifo_heur(n, aristas, s, t, **kw):
    return fifo(n, aristas, s, t, gap=True, global_cada=1, **kw)


# --------------------------------------------------------------------------- #
# Verificadores: certificados que no dependen del algoritmo
# --------------------------------------------------------------------------- #
def valor_del_flujo(n, aristas, s, t, cap):
    """Valida capacidad y conservación sobre la residual final y devuelve el valor del flujo."""
    neto = [0] * n
    for i, (u, v, c) in enumerate(aristas):
        f = cap[2 * i + 1]
        assert 0 <= f <= c and cap[2 * i] == c - f, (i, u, v, f, c)
        neto[u] -= f
        neto[v] += f
    assert all(neto[v] == 0 for v in range(n) if v not in (s, t)), "no se conserva el flujo"
    return -neto[s]


def capacidad_del_corte(n, aristas, s, t, R):
    """El corte que fabrica la residual: S = lo alcanzable desde s por aristas con capacidad residual."""
    ady, hacia, cap = R
    S = {s}
    cola = deque([s])
    while cola:
        u = cola.popleft()
        for e in ady[u]:
            if cap[e] > 0 and hacia[e] not in S:
                S.add(hacia[e])
                cola.append(hacia[e])
    assert t not in S, "queda un camino de aumento"
    return sum(c for u, v, c in aristas if u in S and v not in S)


def certificar(n, aristas, s, t, resultado):
    """Flujo válido de valor v y corte de capacidad v: por dualidad débil, v es el máximo."""
    v = valor_del_flujo(n, aristas, s, t, resultado["R"][2])
    assert v == resultado["valor"], (v, resultado["valor"])
    assert capacidad_del_corte(n, aristas, s, t, resultado["R"]) == v
    return v


def flujo_scipy(n, aristas, s, t):
    """Oráculo ajeno: el Dinic en C de scipy.  Las paralelas se suman al armar la matriz."""
    import numpy as np
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import maximum_flow
    if not aristas:
        return 0
    u, v, c = (np.array(x, dtype=np.int32) for x in zip(*aristas))
    return int(maximum_flow(csr_matrix((c, (u, v)), shape=(n, n)), s, t).flow_value)


def corte_bruto(n, aristas, s, t):
    """El mínimo sobre los 2^(V-2) cortes: el oráculo del capítulo 14, §4."""
    import itertools
    otros = [v for v in range(n) if v not in (s, t)]
    return min(sum(c for u, v, c in aristas if u in S and v not in S)
               for k in range(len(otros) + 1)
               for S in ({s, *X} for X in itertools.combinations(otros, k)))


# --------------------------------------------------------------------------- #
# Las cotas de los capítulos, con sus constantes explícitas
# --------------------------------------------------------------------------- #
def cota_fases(V, unitaria):
    """Fases de Dinic: V - 1 (cap. 13, §9) y, si la red es unitaria, menos de 2√V + 1 (§12)."""
    return 2 * math.sqrt(V) + 1 if unitaria else V - 1


def cota_examinadas(V, E, unitaria):
    """Aristas examinadas por Dinic, siguiendo las demostraciones (Lema 4 y teorema de §12).
    Por fase: la BFS lee a lo sumo 2E posiciones; empujar avanza el puntero a lo sumo 2E veces y
    deja en el camino ℓ por aumento, con a lo sumo E aumentos (cada uno satura una arista del grafo de
    niveles) y ℓ <= V - 1.  Con capacidades unitarias los caminos usan aristas distintas: ℓ·aug <= E.
    Más la BFS final, de 2E."""
    if unitaria:
        return 5 * E * (2 * math.sqrt(V) + 1) + 2 * E
    return (V - 1) * (4 * E + (V - 1) * E) + 2 * E


def cotas_push_relabel(V, E):
    """Las constantes de los teoremas: saturantes < 2VE (§7), no saturantes de FIFO < 4V³ (§9) y,
    del genérico, <= 4V²(V + E) (§8), y altura total ganada <= (2V - 1)(V - 2) < 2V² (§6, leída
    como "cualquier subida de altura" en el §11)."""
    return dict(sat=(2 * V - 1) * E, nosat_fifo=4 * V ** 3, nosat_generico=4 * V * V * (V + E),
                sub_total=(2 * V - 1) * (V - 2),
                # recorridos de listas (§8, §9, §11): la arista actual de u pasa por sus posiciones una vez por
                # "época" (se reinicia al subir u, y u sube a lo sumo 2V - 1 veces); las listas suman 2E posiciones
                avances=4 * V * E, esc_reetiq=2 * E * (2 * V - 1))
