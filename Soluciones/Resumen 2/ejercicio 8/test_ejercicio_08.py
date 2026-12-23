"""Casos de prueba del ejercicio 8.

Se corren con `python test_ejercicio_08.py` (sin dependencias salvo numpy y scipy, que ya usa el módulo) o con
`pytest`.  Cada prueba dice qué afirmación de ejercicio-08.md respalda.

Tres clases de pruebas:
  * las respuestas: que los algoritmos dan el flujo máximo, que las familias son las de los capítulos y que
    cada cota de los capítulos se cumple sobre lo contado;
  * los CONTADORES, que son el instrumento de todo el ejercicio: se validan contra dos reimplementaciones
    escritas aparte (un Dinic iterativo y un FIFO de referencia) que deben dar exactamente las mismas cuentas;
  * la batería con dientes: se plantan errores en una copia del código y se comprueba por qué canal se atrapa
    cada uno.
"""
from __future__ import annotations

import itertools
import math
import random
import signal
import sys
import types
from collections import deque
from fractions import Fraction
from pathlib import Path

import ejercicio_08 as E
import ejercicio_08_medir as M

INF = float("inf")


# --------------------------------------------------------------------------- #
# Redes de apoyo
# --------------------------------------------------------------------------- #
def chicas(semilla=5, aleatorias=120):
    """Redes chicas de las tres familias y al azar: sirven para el oráculo exhaustivo (V <= 14)."""
    out = []
    for fam, tams in (("escaleras", (1, 2, 3)), ("embudo", (7, 8, 9, 10, 11, 12)), ("capas", (2, 3))):
        for tam in tams:
            for i in range(1 if fam == "escaleras" else 6):
                n, A = E.instancia(fam, tam, i)
                if n <= 18:
                    out.append((n, A))
    r = random.Random(semilla)
    for _ in range(aleatorias):
        n = r.randint(4, 10)
        out.append((n, E.aleatoria(n, r.randint(n, 3 * n), 10, r)))
    return out


def columna(m):
    """La familia que muestra que la hipótesis 'unitaria' hace falta: s -> 1 -> ... -> m con capacidad m y
    una arista j -> t de capacidad 1.  Cada vértice tiene UNA arista de entrada, como en las escaleras."""
    t = m + 1
    return m + 2, [(j, j + 1, m) for j in range(m)] + [(j, t, 1) for j in range(1, m + 1)]


def unitaria_al_azar(r):
    """Red bipartita con capacidades 1: s -> x, x -> y, y -> t."""
    L, R_ = r.randint(1, 8), r.randint(1, 8)
    aristas_xy = [(x, y) for x in range(L) for y in range(R_) if r.random() < 0.4]
    return E.red_bipartita(L, R_, aristas_xy, r.sample(range(L), L))


# --------------------------------------------------------------------------- #
# Reimplementaciones independientes, escritas aparte, para validar los contadores
# --------------------------------------------------------------------------- #
def dinic_iterativo(n, aristas, s, t):
    """Dinic con pila explícita en lugar de recursión.  Cuenta lo mismo que dinic_contado, por fase."""
    ady = [[] for _ in range(n)]
    hacia, cap = [], []
    for u, v, c in aristas:
        ady[u].append(len(hacia)); hacia.append(v); cap.append(c)
        ady[v].append(len(hacia)); hacia.append(u); cap.append(0)
    fases = []
    while True:
        nivel = [-1] * n
        nivel[s] = 0
        cola, bfs = deque([s]), 0
        while cola:
            u = cola.popleft()
            bfs += len(ady[u])
            for e in ady[u]:
                if cap[e] > 0 and nivel[hacia[e]] == -1:
                    nivel[hacia[e]] = nivel[u] + 1
                    cola.append(hacia[e])
        if nivel[t] == -1:
            return fases, bfs, cap
        it = [0] * n
        exam = avances = en_camino = llamadas = aug = flujo = 0
        while True:                                   # una "llamada desde s"
            pila, camino, y = [s], [], 0
            while True:
                u = pila[-1]
                if u == t:
                    y = min(cap[e] for e in camino)
                    for e in camino:
                        cap[e] -= y
                        cap[e ^ 1] += y
                    en_camino += len(camino)
                    break
                if it[u] < len(ady[u]):
                    e = ady[u][it[u]]
                    exam += 1
                    if cap[e] > 0 and nivel[hacia[e]] == nivel[u] + 1:
                        pila.append(hacia[e])
                        camino.append(e)
                        llamadas += 1
                        continue
                    it[u] += 1
                    avances += 1
                else:
                    if u == s:
                        break
                    pila.pop()
                    camino.pop()
                    it[pila[-1]] += 1
                    avances += 1
            if y == 0:
                break
            flujo += y
            aug += 1
        fases.append(dict(dist=nivel[t], flujo=flujo, aug=aug, bfs=bfs, dfs=exam, avances=avances,
                          en_camino=en_camino, llamadas=llamadas))


def fifo_referencia(n, aristas, s, t):
    """FIFO puro escrito desde la descripción del capítulo 14, §9, con otra estructura de datos (arco
    inverso explícito, cola como lista).  Devuelve (valor, alturas, cuentas)."""
    desde, hasta, cap, salen = [], [], [], [[] for _ in range(n)]
    for u, v, c in aristas:
        salen[u].append(len(hasta)); desde.append(u); hasta.append(v); cap.append(c)
        salen[v].append(len(hasta)); desde.append(v); hasta.append(u); cap.append(0)

    def inversa(k):
        return k + 1 if k % 2 == 0 else k - 1

    h, exceso, cursor, cola = [0] * n, [0] * n, [0] * n, []
    h[s] = n
    cuenta = dict(sat=0, nosat=0, reetiq=0, descargas=0, avances=0, esc_reetiq=0)

    def mandar(u, k, d):
        v = hasta[k]
        cap[k] -= d
        cap[inversa(k)] += d
        if exceso[v] == 0 and v not in (s, t):
            cola.append(v)
        exceso[u] -= d
        exceso[v] += d

    for k in salen[s]:
        if cap[k] > 0:
            mandar(s, k, cap[k])
    while cola:
        u = cola.pop(0)
        cuenta["descargas"] += 1
        while exceso[u] > 0:
            if cursor[u] == len(salen[u]):
                cuenta["esc_reetiq"] += len(salen[u])
                h[u] = 1 + min(h[hasta[k]] for k in salen[u] if cap[k] > 0)
                cursor[u] = 0
                cuenta["reetiq"] += 1
                cola.append(u)
                break
            k = salen[u][cursor[u]]
            if cap[k] > 0 and h[u] == h[hasta[k]] + 1:
                d = min(exceso[u], cap[k])
                mandar(u, k, d)
                cuenta["sat" if cap[k] == 0 else "nosat"] += 1
            else:
                cursor[u] += 1
                cuenta["avances"] += 1
    return exceso[t], h, cuenta


# --------------------------------------------------------------------------- #
# Las familias son las de los capítulos
# --------------------------------------------------------------------------- #
def test_escaleras_como_en_el_capitulo_13():
    """§12 del cap. 13: con k escaleras V = k² + k + 2 y Dinic hace k fases; el flujo es k(k+1)/2 + ... =
    el emparejamiento máximo, y la red es unitaria."""
    for k in (2, 3, 4, 8, 16, 32):
        n, A = E.instancia("escaleras", k)
        assert n == k * k + k + 2
        assert E.es_unitaria(n, A, 0, n - 1)
        r = E.dinic_contado(n, A, 0, n - 1)
        assert r["n_fases"] == k, (k, r["n_fases"])
        # cada escalera de largo m tiene m vértices x, m vértices y y un emparejamiento perfecto: m
        assert r["valor"] == k * (k + 1) // 2
        assert [f["dist"] for f in r["fases"]] == [3] + [2 * m + 1 for m in range(2, k + 1)]


def test_escaleras_un_camino_de_aumento_por_fase():
    """§12: la primera fase empareja todo con caminos de largo 3 salvo un par por escalera; cada fase siguiente
    tiene exactamente un camino de aumento, el de la escalera de largo m, de largo 2m + 1."""
    for k in (4, 8, 12):
        n, A = E.instancia("escaleras", k)
        r = E.dinic_contado(n, A, 0, n - 1)
        assert r["fases"][0]["flujo"] == k * (k + 1) // 2 - (k - 1)
        assert all(f["aug"] == 1 and f["flujo"] == 1 for f in r["fases"][1:])


def test_es_unitaria_distingue_las_tres_familias():
    """§12: las escaleras son unitarias; el embudo (capacidades hasta 100) y las capas (capacidades hasta 10,
    vértices con varias entradas y salidas) no lo son."""
    for k in (2, 5, 9):
        n, A = E.instancia("escaleras", k)
        assert E.es_unitaria(n, A, 0, n - 1)
    for n_ in (50, 100, 300):
        n, A = E.instancia("embudo", n_, 0)
        assert not E.es_unitaria(n, A, 0, n - 1)
    for w in (4, 8, 12):
        n, A = E.instancia("capas", w, 0)
        assert not E.es_unitaria(n, A, 0, n - 1)


def test_es_unitaria_cada_condicion_por_separado():
    """Cada cláusula de la definición de §12 es necesaria: se rompe una por una."""
    base = [(0, 1, 1), (1, 2, 1), (2, 3, 1)]
    assert E.es_unitaria(4, base, 0, 3)
    assert not E.es_unitaria(4, [(0, 1, 2), (1, 2, 1), (2, 3, 1)], 0, 3)                  # capacidad 2
    assert not E.es_unitaria(4, base + [(2, 1, 1)], 0, 3)                                  # antiparalela
    assert not E.es_unitaria(4, base + [(1, 2, 1)], 0, 3)                                  # paralela
    # un vértice interno con dos entradas y dos salidas
    assert not E.es_unitaria(5, [(0, 1, 1), (0, 2, 1), (1, 3, 1), (2, 3, 1), (3, 4, 1), (3, 4, 1)], 0, 4)


def test_embudo_y_capas_cumplen_su_estructura():
    """§11 del cap. 14 y §8 del cap. 13: en el embudo nada entra a s ni sale de t, s sale a n//4 vértices
    y 5 llegan a t; en las capas todo camino s-t tiene exactamente k + 1 aristas."""
    n, A = E.instancia("embudo", 200, 3)
    assert all(v != 0 and u != n - 1 for u, v, _ in A)
    assert sum(1 for u, v, c in A if u == 0 and c == 100) >= n // 4
    assert sum(1 for u, v, _ in A if v == n - 1) >= 5
    w = 6
    n, A = E.instancia("capas", w, 2)
    assert n == w * w + 2
    nivel = [-1] * n
    nivel[0] = 0
    cola = deque([0])
    ady = {}
    for u, v, _ in A:
        ady.setdefault(u, []).append(v)
    while cola:
        u = cola.popleft()
        for v in ady.get(u, []):
            if nivel[v] < 0:
                nivel[v] = nivel[u] + 1
                cola.append(v)
    assert nivel[n - 1] in (-1, w + 1)                                  # si t es alcanzable, a distancia k + 1


def test_instancias_deterministas():
    """La semilla es de texto: las mismas redes en toda máquina (ejercicio_08_resultados.csv depende de eso)."""
    for fam, tam in (("embudo", 100), ("capas", 8)):
        assert E.instancia(fam, tam, 4) == E.instancia(fam, tam, 4)
        assert E.instancia(fam, tam, 4) != E.instancia(fam, tam, 5)
    assert E.instancia("embudo", 50, 0)[1][:3] == E.instancia("embudo", 50, 0)[1][:3]


# --------------------------------------------------------------------------- #
# Los tres algoritmos dan el flujo máximo
# --------------------------------------------------------------------------- #
def test_oraculo_exhaustivo_en_redes_chicas():
    """Los tres algoritmos coinciden con el mínimo sobre los 2^(V-2) cortes y con scipy, y cada uno entrega
    un flujo válido y un corte de su misma capacidad."""
    for n, A in chicas():
        if n - 2 > 14:
            continue
        s, t = 0, n - 1
        exacto = E.corte_bruto(n, A, s, t)
        assert E.flujo_scipy(n, A, s, t) == exacto
        for alg in (E.dinic_contado, E.fifo_puro, E.fifo_heur):
            r = alg(n, A, s, t)
            assert r["valor"] == exacto
            assert E.certificar(n, A, s, t, r) == exacto


def test_oraculo_scipy_en_tamanos_medios():
    """Lo mismo contra el Dinic en C de scipy, en tamaños de las tres familias que el exhaustivo no alcanza."""
    for fam, tam, inst in (("escaleras", 10, 0), ("escaleras", 20, 0), ("embudo", 150, 1), ("embudo", 250, 2),
                           ("capas", 10, 0), ("capas", 14, 3)):
        n, A = E.instancia(fam, tam, inst)
        esperado = E.flujo_scipy(n, A, 0, n - 1)
        for alg in (E.dinic_contado, E.fifo_puro, E.fifo_heur):
            assert E.certificar(n, A, 0, n - 1, alg(n, A, 0, n - 1)) == esperado


def test_versiones_limpias_son_el_mismo_algoritmo():
    """Lo que se cronometra (dinic_libro, fifo_limpio) deja la MISMA residual y las MISMAS alturas que lo que se
    cuenta: los segundos y los conteos hablan del mismo cómputo."""
    for fam, tam, inst in (("escaleras", 6, 0), ("escaleras", 14, 0), ("embudo", 60, 0), ("embudo", 120, 3),
                           ("capas", 6, 1), ("capas", 9, 2)):
        n, A = E.instancia(fam, tam, inst)
        rd = E.dinic_contado(n, A, 0, n - 1)
        v, cap = E.dinic_libro(n, A, 0, n - 1)
        assert v == rd["valor"] and cap == rd["R"][2]
        for gap, glob in ((False, None), (True, 1)):
            r = E.fifo(n, A, 0, n - 1, gap=gap, global_cada=glob)
            v, h, cap = E.fifo_limpio(n, A, 0, n - 1, gap=gap, global_cada=glob)
            assert v == r["valor"] and h == r["h"] and cap == r["R"][2]


def test_invariantes_en_cada_operacion():
    """§3 y §11 del cap. 14: con la vigilancia encendida, tras CADA empuje, reetiquetado, relabel global y gap se
    cumplen h(u) <= h(v) + 1 en toda arista residual, h(s) = V, h(t) = 0, las alturas no bajan y no pasan de
    2V - 1, el exceso coincide con el flujo, y todo vértice activo espera una sola vez en la cola."""
    for n, A in chicas(aleatorias=60):
        for gap, glob in ((False, None), (True, 1)):
            E.fifo(n, A, 0, n - 1, gap=gap, global_cada=glob, vigilar=True)
    for fam, tam, inst in (("embudo", 40, 0), ("capas", 5, 0), ("escaleras", 5, 0)):
        n, A = E.instancia(fam, tam, inst)
        for gap, glob in ((False, None), (True, 1)):
            E.fifo(n, A, 0, n - 1, gap=gap, global_cada=glob, vigilar=True)


# --------------------------------------------------------------------------- #
# Los contadores, contra dos reimplementaciones independientes
# --------------------------------------------------------------------------- #
def test_contadores_de_dinic_contra_el_iterativo():
    """Cada contador de dinic_contado (distancia, aumentos, aristas de la BFS, examinadas, avances, en camino,
    llamadas) coincide fase por fase con el Dinic de pila explícita, en 120 redes de todas las familias."""
    redes = chicas(aleatorias=60)
    redes += [E.instancia("escaleras", k) for k in (4, 7, 10)]
    redes += [E.instancia("embudo", n_, i) for n_ in (40, 80) for i in range(3)]
    redes += [E.instancia("capas", w, i) for w in (4, 6, 8) for i in range(3)]
    redes += [columna(m) for m in (5, 9)]
    for n, A in redes:
        r = E.dinic_contado(n, A, 0, n - 1)
        fases, bfs_final, cap = dinic_iterativo(n, A, 0, n - 1)
        assert fases == r["fases"], (n, len(A))
        assert bfs_final == r["bfs_final"] and cap == r["R"][2]


def test_contadores_de_fifo_contra_la_referencia():
    """Los contadores del FIFO puro (saturantes, no saturantes, reetiquetados, descargas, avances, posiciones
    leídas al reetiquetar) y las alturas finales coinciden con el FIFO de referencia, en cada red."""
    redes = chicas(aleatorias=80)
    redes += [E.instancia("escaleras", k) for k in (4, 8)]
    redes += [E.instancia("embudo", n_, i) for n_ in (30, 60, 100) for i in range(3)]
    redes += [E.instancia("capas", w, i) for w in (4, 6, 8) for i in range(3)]
    for n, A in redes:
        valor, h, cuenta = fifo_referencia(n, A, 0, n - 1)
        r = E.fifo_puro(n, A, 0, n - 1)
        assert r["valor"] == valor and r["h"] == h
        assert {k: r["C"][k] for k in cuenta} == cuenta, (n, len(A))


def test_identidades_entre_contadores():
    """Identidades que ligan los contadores entre sí y con el estado final (no dependen de la implementación):
    dfs = avances + en_camino; en_camino = ℓ · aumentos; empujes = sat + nosat; subidas <= altura ganada y la
    altura ganada es la suma de las alturas finales de los vértices que no son s ni t."""
    for fam, tam, inst in (("escaleras", 8, 0), ("embudo", 80, 0), ("embudo", 120, 5), ("capas", 8, 0), ("capas", 10, 4)):
        n, A = E.instancia(fam, tam, inst)
        r = E.dinic_contado(n, A, 0, n - 1)
        for f in r["fases"]:
            assert f["dfs"] == f["avances"] + f["en_camino"]
            assert f["en_camino"] == f["dist"] * f["aug"]
            assert f["flujo"] >= f["aug"]
        assert r["examinadas"] == r["bfs_total"] + r["dfs_total"]
        for alg in (E.fifo_puro, E.fifo_heur):
            q = alg(n, A, 0, n - 1)
            C = q["C"]
            assert C["empujes"] == C["sat"] + C["nosat"]
            assert C["subidas"] <= C["sub_total"] == sum(q["h"][v] for v in range(1, n - 1))
            assert C["trabajo"] == (C["empujes"] + C["init"] + C["avances"] + C["esc_reetiq"]
                                    + C["bfs_glob"] + C["esc_gap"])


def test_conteos_son_deterministas():
    """Dos corridas dan exactamente los mismos conteos (los segundos, en cambio, no: ver ejercicio_08_fiabilidad.csv)."""
    n, A = E.instancia("embudo", 120, 2)
    a = (E.dinic_contado(n, A, 0, n - 1)["fases"], E.fifo_heur(n, A, 0, n - 1)["C"])
    b = (E.dinic_contado(n, A, 0, n - 1)["fases"], E.fifo_heur(n, A, 0, n - 1)["C"])
    assert a == b


def test_el_csv_se_reproduce_desde_cero():
    """Las cifras de ejercicio_08_resultados.csv (que son las del documento) se recalculan ahora y coinciden,
    columna por columna, en una muestra de todas las familias y tamaños."""
    filas = M.leer_csv()
    assert len(filas) == 3 * (6 * 1 + 5 * 8 + 6 * 8) == 282
    muestra = [("escaleras", k, 0) for k in M.PLAN["escaleras"]]
    muestra += [("embudo", t, i) for t in (50, 100, 200) for i in (0, 5)]
    muestra += [("capas", t, i) for t in (4, 8, 12) for i in (0, 7)]
    for fam, tam, inst in muestra:
        n, A = E.instancia(fam, tam, inst)
        fila = {f["algoritmo"]: f for f in filas if (f["familia"], f["tam"], f["inst"]) == (fam, tam, inst)}
        r = E.dinic_contado(n, A, 0, n - 1)
        d = fila["dinic"]
        assert (d["V"], d["E"], d["valor"], d["n_fases"], d["examinadas"], d["bfs_total"], d["dfs_total"]) == \
               (n, len(A), r["valor"], r["n_fases"], r["examinadas"], r["bfs_total"], r["dfs_total"])
        for alg, f in (("fifo", E.fifo_puro), ("fifo_heur", E.fifo_heur)):
            q = f(n, A, 0, n - 1)
            for k in ("sat", "nosat", "reetiq", "glob", "gaps", "sub_total", "trabajo", "subidas"):
                assert fila[alg][k] == q["C"][k], (fam, tam, inst, alg, k)


# --------------------------------------------------------------------------- #
# Las cotas
# --------------------------------------------------------------------------- #
def test_las_cotas_valen_sobre_redes_al_azar_y_unitarias():
    """Propiedad: en 250 redes al azar (no unitarias) y 250 unitarias al azar, lo contado cumple TODAS las cotas
    que verifica el experimento (el mismo verificar_cotas que corre en cada instancia medida)."""
    r = random.Random(8)
    for _ in range(250):
        n = r.randint(4, 14)
        A = E.aleatoria(n, r.randint(n, 4 * n), 10, r)
        M.verificar_cotas(n, len(A), E.es_unitaria(n, A, 0, n - 1), E.dinic_contado(n, A, 0, n - 1),
                          E.fifo_puro(n, A, 0, n - 1), E.fifo_heur(n, A, 0, n - 1))
    unitarias = 0
    for _ in range(250):
        n, A = unitaria_al_azar(r)
        assert E.es_unitaria(n, A, 0, n - 1)
        unitarias += 1
        M.verificar_cotas(n, len(A), True, E.dinic_contado(n, A, 0, n - 1), E.fifo_puro(n, A, 0, n - 1),
                          E.fifo_heur(n, A, 0, n - 1))
    assert unitarias == 250


def test_cotas_sobre_las_instancias_medidas_chicas():
    """Los tamaños chicos de cada familia pasan por el mismo medir_instancia que el experimento: oráculo, certificado,
    versión limpia idéntica y todas las cotas."""
    for fam, tams in (("escaleras", (4, 8)), ("embudo", (50, 100)), ("capas", (4, 6, 8))):
        for tam in tams:
            for inst in range(1 if fam == "escaleras" else 2):
                M.medir_instancia(fam, tam, inst)


def test_escaleras_tocan_la_cota_de_fases_salvo_un_factor_2():
    """Resultado (a): con k de 8 a 32, (2√V + 1) / fases baja hacia 2 sin llegar: la cota de §12 queda a un
    factor un poco mayor que 2 de lo medido.  Y las fases quedan justo por debajo de √V."""
    cocientes = []
    for k in (8, 12, 16, 24, 32):
        n = k * k + k + 2
        fases = k
        cocientes.append((2 * math.sqrt(n) + 1) / fases)
        assert fases < math.sqrt(n) < fases + 1
    assert all(2 < c < 2.3 for c in cocientes) and cocientes == sorted(cocientes, reverse=True)


def test_escaleras_examinadas_son_del_orden_de_E_raiz_V():
    """Resultado (b): aristas examinadas / (E√V) cae en [2,7; 3,1] para k de 4 a 32; y es 0,25 a 0,28 de la cota
    explícita de la demostración (la cota es de verdad del mismo orden, no una cota floja)."""
    for k in (4, 8, 12, 16, 24, 32):
        n, A = E.instancia("escaleras", k)
        r = E.dinic_contado(n, A, 0, n - 1)
        q = r["examinadas"] / (len(A) * math.sqrt(n))
        assert 2.7 <= q <= 3.1, (k, q)
        assert 0.25 <= r["examinadas"] / E.cota_examinadas(n, len(A), True) <= 0.29


def test_hipotesis_unitaria_es_necesaria():
    """Contrapunto: la 'columna' tiene en cada vértice UNA arista de entrada, como las escaleras, pero capacidades
    mayores que 1.  Dinic hace V - 2 fases (la cota general V - 1 casi se toca) y 2√V + 1 se rompe: la cota de
    §12 necesita capacidades 1, no solo la forma."""
    for m in (8, 16, 32, 64):
        n, A = columna(m)
        assert not E.es_unitaria(n, A, 0, n - 1)
        assert all(sum(1 for u, v, _ in A if v == x) == 1 for x in range(1, m + 1))
        r = E.dinic_contado(n, A, 0, n - 1)
        assert r["valor"] == m and r["n_fases"] == m == n - 2
        assert r["n_fases"] > 2 * math.sqrt(n) + 1 or m == 8
        assert r["n_fases"] <= n - 1


def test_en_unitarias_el_fifo_no_hace_empujes_no_saturantes():
    """Con capacidades 1 y exceso entero >= 1, min(exceso, cap) = cap = 1: todo empuje satura.  En las otras
    familias sí hay no saturantes (la cota 4V³ de §9 no es vacía allí)."""
    for k in (4, 10, 20):
        n, A = E.instancia("escaleras", k)
        for alg in (E.fifo_puro, E.fifo_heur):
            assert alg(n, A, 0, n - 1)["C"]["nosat"] == 0
    for fam, tam in (("embudo", 100), ("capas", 8)):
        n, A = E.instancia(fam, tam, 0)
        assert E.fifo_puro(n, A, 0, n - 1)["C"]["nosat"] > 0


def test_la_altura_total_casi_toca_su_cota():
    """El hallazgo del §11 reinterpretado: la altura total ganada, acotada por (2V - 1)(V - 2), llega a ~0,5 de su
    cota en el embudo y en las capas, con y sin heurísticas (las heurísticas bajan el NÚMERO de subidas, no la
    altura final).  En las escaleras queda muy por debajo."""
    for fam, tam in (("embudo", 200), ("capas", 12)):
        n, A = E.instancia(fam, tam, 0)
        cota = E.cotas_push_relabel(n, len(A))["sub_total"]
        puro, heur = E.fifo_puro(n, A, 0, n - 1)["C"], E.fifo_heur(n, A, 0, n - 1)["C"]
        assert 0.45 <= puro["sub_total"] / cota <= 0.6 and 0.45 <= heur["sub_total"] / cota <= 0.6
        assert heur["subidas"] < puro["subidas"] / 3
    n, A = E.instancia("escaleras", 20)
    assert E.fifo_puro(n, A, 0, n - 1)["C"]["sub_total"] < 0.01 * E.cotas_push_relabel(n, len(A))["sub_total"]


def test_dinic_una_fase_en_capas_grandes():
    """Hallazgo (datos): en las capas con w >= 12 (8 instancias por tamaño) Dinic hace UNA sola fase; con w chico
    hace hasta 3.  Es una observación de estas instancias, no un teorema."""
    filas = M.leer_csv()
    for w in (12, 16, 20):
        assert all(f["n_fases"] == 1 for f in M.grupo(filas, "capas", w, "dinic"))
    assert max(f["n_fases"] for t in (4, 6) for f in M.grupo(filas, "capas", t, "dinic")) >= 2


def test_el_ganador_por_conteo_y_por_reloj_no_coincide_en_el_embudo():
    """Hallazgo (datos): en el embudo FIFO + heurísticas hace menos trabajo que Dinic en los 5 tamaños, y Dinic
    tarda menos en los 5 (versiones sin contadores).  Un conteo no se traduce en segundos con un factor fijo."""
    filas = M.leer_csv()
    d = [x for x in M.discordancias(filas) if x["familia"] == "embudo"]
    assert len(d) == 5
    assert all(x["por_cuenta"] == "FIFO + heur." and x["por_tiempo"] == "Dinic" for x in d)


def test_los_conteos_son_identicos_con_y_sin_carga():
    """ejercicio_08_fiabilidad.csv: en las 5 parejas (mismo trabajo, solo / con otro proceso) el conteo es idéntico,
    mientras la mediana en milisegundos cambia hasta más de 4 veces."""
    fia = M.leer_fiabilidad()
    pares = {}
    for f in fia:
        pares.setdefault((f["familia"], f["tam"], f["algoritmo"]), {})[f["condicion"]] = f
    assert len(pares) == 5
    for p in pares.values():
        assert p["sola"]["trabajo"] == p["con carga"]["trabajo"]
    razones = [p["con carga"]["ms_mediana"] / p["sola"]["ms_mediana"] for p in pares.values()]
    assert max(razones) > 2 and max(razones) / min(razones) > 2


# --------------------------------------------------------------------------- #
# Funciones de formato y de ajuste que usan las tablas del documento
# --------------------------------------------------------------------------- #
def test_pendiente_y_formatos():
    assert abs(M.pendiente([1, 2, 4, 8], [3, 12, 48, 192]) - 2) < 1e-12
    assert abs(M.pendiente([10, 100, 1000], [5, 5 * 10 ** 1.5, 5 * 10 ** 3]) - 1.5) < 1e-12
    assert M.fmt(1234567.89, 1) == "1 234 567,9" and M.fmt(0.5, 3) == "0,500"
    assert M.sci(0.00032) == "3{,}2 \\cdot 10^{-4}" and M.sci(0) == "0"
    assert M.razon(0.484) == "0,484" and M.razon(9.4e-7) == "$9{,}4 \\cdot 10^{-7}$" and M.razon(0) == "0"
    assert E.cota_fases(100, True) == 21 and E.cota_fases(100, False) == 99


# --------------------------------------------------------------------------- #
# La batería con dientes: errores plantados en una copia del código
# --------------------------------------------------------------------------- #
class _Tiempo(Exception):
    pass


def _alarma(*_):
    raise _Tiempo()


def _cargar(src):
    m = types.ModuleType("mutante")
    m.__dict__["__name__"] = "mutante"
    exec(compile(src, "mutante", "exec"), m.__dict__)
    return m


def _con_limite(f, seg):
    signal.signal(signal.SIGALRM, _alarma)
    signal.setitimer(signal.ITIMER_REAL, seg)
    try:
        return f()
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)


PARCHES = {
    "M1 Dinic avanza el puntero tras empujar (cap. 13, §10)": (
        "                        c[2] += 1\n                        return y",
        "                        c[2] += 1\n                        it[u] += 1\n                        return y"),
    "M2 FIFO no vuelve a la cola tras reetiquetar": (
        "                cola.append(u)                  # vuelve al final aunque le quede exceso\n", ""),
    "M3 el gap no tiene tope superior": (
        "if w != s and viejo < h[w] < n:\n                            subir(w, n + 1, \"gap\")",
        "if w != s and viejo < h[w]:\n                            subir(w, n + 1, \"gap\")"),
    "M4 subir no reinicia la arista actual": (
        "            en_altura[nueva] += 1\n        actual[v] = 0\n        C[\"sub_\" + causa]",
        "            en_altura[nueva] += 1\n        C[\"sub_\" + causa]"),
    "M5 h(s) = 3 en vez de V (cap. 14, §5)": (
        "    h, e, actual = [0] * n, [0] * n, [0] * n\n    h[s] = n\n    en_altura = [0] * (2 * n)                   # vértices",
        "    h, e, actual = [0] * n, [0] * n, [0] * n\n    h[s] = 3\n    en_altura = [0] * (2 * n)                   # vértices"),
    "M7 el relabel global mira cap[k] en vez de cap[k ^ 1]": (
        "                    if cap[k ^ 1] > 0 and nueva[u] is None:\n                        nueva[u] = nueva[v] + 1\n                        q.append(u)\n        for v in range(n):\n            if v in (s, t):\n                continue\n            nv = nueva[v] if nueva[v] is not None else 2 * n - 1\n            if nv > h[v]:\n                subir(v, nv, \"glob\")",
        "                    if cap[k] > 0 and nueva[u] is None:\n                        nueva[u] = nueva[v] + 1\n                        q.append(u)\n        for v in range(n):\n            if v in (s, t):\n                continue\n            nv = nueva[v] if nueva[v] is not None else 2 * n - 1\n            if nv > h[v]:\n                subir(v, nv, \"glob\")"),
    "C1 contador: Dinic no cuenta las posiciones que mandan flujo": (
        "                        c[2] += 1\n                        return y", "                        return y"),
    "C2 contador: FIFO intercambia saturantes y no saturantes": (
        "C[\"sat\" if cap[k] == 0 else \"nosat\"] += 1", "C[\"nosat\" if cap[k] == 0 else \"sat\"] += 1"),
}


def _detectar(modulo, redes, seg=0.05):
    """Por qué canal se detecta el error en `modulo`: {canal: cuántas redes lo disparan}."""
    hits = dict(valor=0, vigilancia=0, no_termina=0, fases=0, contadores=0)
    for n, A in redes:
        s, t = 0, n - 1
        exacto = E.corte_bruto(n, A, s, t)
        for gap, glob in ((False, None), (True, 1)):                  # FIFO sin vigilar: solo el oráculo de valores
            try:
                r = _con_limite(lambda: modulo.fifo(n, A, s, t, gap=gap, global_cada=glob), seg)
                hits["valor"] += r["valor"] != exacto
                if not gap:
                    _, h, cuenta = fifo_referencia(n, A, s, t)
                    if {k: r["C"][k] for k in cuenta} != cuenta:
                        hits["contadores"] += 1
                    if E.es_unitaria(n, A, s, t) and r["C"]["nosat"] != 0:
                        hits["contadores"] += 1
            except _Tiempo:
                hits["no_termina"] += 1
            except Exception:
                hits["valor"] += 1
            try:                                                      # FIFO vigilado: el invariante en cada operación
                _con_limite(lambda: modulo.fifo(n, A, s, t, gap=gap, global_cada=glob, vigilar=True), seg)
            except _Tiempo:
                pass
            except Exception:
                hits["vigilancia"] += 1
        try:
            r = _con_limite(lambda: modulo.dinic_contado(n, A, s, t), seg)
            hits["valor"] += r["valor"] != exacto
            ds = [f["dist"] for f in r["fases"]]
            if any(x >= y for x, y in zip(ds, ds[1:])) or r["n_fases"] > n - 1:
                hits["fases"] += 1
            if any(f["dfs"] != f["avances"] + f["en_camino"] or f["en_camino"] != f["dist"] * f["aug"]
                   for f in r["fases"]):
                hits["contadores"] += 1
        except _Tiempo:
            hits["no_termina"] += 1
        except Exception:
            hits["valor"] += 1
    return hits


def _redes_de_mutacion():
    redes = [(n, A) for n, A in chicas(aleatorias=100) if n - 2 <= 12]
    redes += [E.red_bipartita(*E.escalera(2)), E.red_bipartita(*E.escalera(3))]
    return redes


def _hay_signal():
    return hasattr(signal, "setitimer")


def test_control_el_codigo_original_no_dispara_ninguna_alarma():
    if not _hay_signal():
        return
    assert _detectar(E, _redes_de_mutacion()) == dict(valor=0, vigilancia=0, no_termina=0, fases=0, contadores=0)


def test_mutantes_se_detectan_por_el_canal_esperado():
    """Cada error plantado se atrapa, y por el canal que el capítulo anticipa:
      M1  solo el invariante de las fases (el valor sigue siendo correcto: el oráculo es ciego);
      M2  el valor mal (hay flujo que se pierde) y la vigilancia de la cola;
      M3 y M7  los invariantes de la altura (el valor puede salir bien);
      M4  el algoritmo no termina;
      M5  el valor, pero rara vez (es el error silencioso del cap. 14, §5);
      C1 y C2  los contadores, que solo las reimplementaciones independientes o las identidades ven."""
    if not _hay_signal():
        return
    src = Path(E.__file__).read_text(encoding="utf-8")
    redes = _redes_de_mutacion()
    detectado = {}
    for nombre, (viejo, nuevo) in PARCHES.items():
        assert src.count(viejo) == 1, nombre
        detectado[nombre[:2]] = _detectar(_cargar(src.replace(viejo, nuevo)), redes)
    h = detectado
    assert h["M1"]["fases"] > 0 and h["M1"]["valor"] == 0 and h["M1"]["no_termina"] == 0
    assert h["M2"]["valor"] > 0 and h["M2"]["vigilancia"] > 0
    assert h["M3"]["vigilancia"] > 0
    assert h["M4"]["no_termina"] > 0
    assert 0 < h["M5"]["valor"] <= 0.2 * 2 * len(redes)               # existe, pero es raro: ≤ 20 % de las corridas
    assert h["M7"]["vigilancia"] > 0
    assert h["C1"]["contadores"] > 0 and h["C1"]["valor"] == 0
    assert h["C2"]["contadores"] > 0 and h["C2"]["valor"] == 0


def test_mutante_equivalente_el_relabel_global_nunca_baja_alturas():
    """Lema del §11: el relabel global jamás baja una altura.  Por eso quitar la guarda `nv > h[v]` no cambia
    nada (es un mutante equivalente: ningún canal lo ve) y poner una aserción nv >= h[v] nunca salta."""
    if not _hay_signal():
        return
    src = Path(E.__file__).read_text(encoding="utf-8")
    viejo = "            if nv > h[v]:\n                subir(v, nv, \"glob\")"
    assert src.count(viejo) == 1
    equivalente = _cargar(src.replace(viejo, "            if nv != h[v]:\n                subir(v, nv, \"glob\")"))
    assert _detectar(equivalente, _redes_de_mutacion()) == dict(valor=0, vigilancia=0, no_termina=0, fases=0,
                                                               contadores=0)
    con_asercion = _cargar(src.replace(viejo, "            assert nv >= h[v], (v, nv, h[v])\n" + viejo))
    for fam, tam, inst in (("embudo", 100, 0), ("embudo", 200, 1), ("capas", 10, 0), ("escaleras", 10, 0)):
        n, A = E.instancia(fam, tam, inst)
        assert con_asercion.fifo(n, A, 0, n - 1, gap=True, global_cada=1)["valor"] == E.flujo_scipy(n, A, 0, n - 1)


# --------------------------------------------------------------------------- #
# Ejecución sin pytest
# --------------------------------------------------------------------------- #
if __name__ == "__main__":
    pruebas = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]
    fallos = 0
    for nombre, f in pruebas:
        try:
            f()
            print(f"ok    {nombre}")
        except AssertionError as e:
            fallos += 1
            print(f"FALLA {nombre}: {e!r}")
    print(f"\n{len(pruebas) - fallos} de {len(pruebas)} pruebas pasan")
    sys.exit(1 if fallos else 0)
