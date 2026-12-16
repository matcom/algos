"""Verificación numérica y figuras de los ejercicios de la Conferencia 4 (análisis amortizado).

Uso:  python3 verificacion_c4.py        (escribe las figuras en ./img/)
"""
import math
import os
import random
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

IMG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "img")
os.makedirs(IMG, exist_ok=True)
AZ, NA, RJ, GR = "#1f77b4", "#d95f02", "#c0143c", "#666666"


# ======================================================================
#  Código de la conferencia: splay trees (sección 4)
# ======================================================================
class Nodo:
    def __init__(self, clave):
        self.clave, self.izq, self.der, self.padre = clave, None, None, None


def rotar(x):
    """Sube x un nivel rotando la arista con su padre. Preserva el orden."""
    p, g = x.padre, x.padre.padre
    if p.izq is x:
        p.izq, x.der = x.der, p
        if p.izq:
            p.izq.padre = p
    else:
        p.der, x.izq = x.izq, p
        if p.der:
            p.der.padre = p
    p.padre, x.padre = x, g
    if g:
        if g.izq is p:
            g.izq = x
        else:
            g.der = x


def splay(x):
    rotaciones = 0
    while x.padre:
        p, g = x.padre, x.padre.padre
        if g is None:                                  # zig
            rotar(x)
            rotaciones += 1
        elif (g.izq is p) == (p.izq is x):             # zig-zig: primero el padre
            rotar(p)
            rotar(x)
            rotaciones += 2
        else:                                          # zig-zag
            rotar(x)
            rotar(x)
            rotaciones += 2
    return rotaciones


def subir_a_la_raiz(x):
    rotaciones = 0
    while x.padre:
        rotar(x)
        rotaciones += 1
    return rotaciones


def buscar(raiz, clave):
    x = raiz
    while x.clave != clave:
        x = x.izq if clave < x.clave else x.der
    return x


def camino(n):
    """El peor árbol inicial: n en la raíz, cada clave hija izquierda de la siguiente."""
    nodos = [Nodo(k) for k in range(1, n + 1)]
    for k in range(1, n):
        nodos[k].izq, nodos[k - 1].padre = nodos[k - 1], nodos[k]
    return nodos[-1]


def forma(x):
    return None if x is None else (x.clave, forma(x.izq), forma(x.der))


# ======================================================================
#  Ejercicio 1: arreglo dinámico (duplicar al llenarse, reducir al cuarto)
# ======================================================================
class ArregloDinamico:
    """Costo = escrituras de elemento (copias + el elemento añadido o quitado)."""

    def __init__(self, politica="cuarto"):
        self.C = self.n = 0
        self.politica = politica

    def phi(self):
        return 2 * self.n - self.C if 2 * self.n >= self.C else self.C / 2 - self.n

    def append(self):
        costo = 1
        if self.n == self.C:                    # lleno: duplicar y copiar
            costo += self.n
            self.C = max(1, 2 * self.C)
        self.n += 1
        return costo

    def pop(self):
        assert self.n > 0
        costo = 1
        self.n -= 1
        if self.politica == "cuarto":           # reducir a la mitad cuando queda a un cuarto
            if self.C >= 4 and 4 * self.n == self.C:
                costo += self.n
                self.C //= 2
        else:                                   # "mitad": reducir cuando queda a la mitad
            if self.C >= 2 and 2 * self.n == self.C:
                costo += self.n
                self.C //= 2
        return costo


def secuencias_ej1(rng):
    for p in (0.45, 0.5, 0.55, 0.7):
        yield "aleatoria p=%.2f" % p, [("a" if rng.random() < p else "p") for _ in range(20000)]
    ops = []
    for s in (5, 17, 64, 301, 1000):               # sube a s y baja a s/4 y s/8, varias veces
        for _ in range(6):
            ops += ["a"] * s + ["p"] * (s - s // 8)
    yield "subidas y bajadas", ops
    for k in (4, 7, 10):                           # oscila alrededor de los umbrales
        s = 2 ** k
        ops = ["a"] * s
        for _ in range(3 * s):
            ops += ["a", "p"]
        yield f"oscilar en n=2^{k}", ops
        ops = ["a"] * (s + s // 2) + ["p"] * (s // 2)
        for _ in range(3 * s):
            ops += ["p", "a"]
        yield f"oscilar en n=1.0*2^{k} (umbral 1/4)", ops


def e1():
    print("=== Ej. 1: arreglo dinámico ===")
    rng = random.Random(1)
    maxc, minc, nseq, nops = -10, 10, 0, 0
    for nombre, ops in secuencias_ej1(rng):
        A = ArregloDinamico("cuarto")
        total = m = 0
        for o in ops:
            if o == "p" and A.n == 0:
                continue
            antes = A.phi()
            c = A.append() if o == "a" else A.pop()
            ch = c + A.phi() - antes
            assert A.phi() >= 0 and A.n <= A.C
            assert ch <= 3 + 1e-9, (nombre, ch)
            maxc, minc = max(maxc, ch), min(minc, ch)
            total += c
            m += 1
        assert total <= 3 * m
        nseq += 1
        nops += m
    print(f"política 'cuarto': {nseq} secuencias, {nops} operaciones: costo amortizado en [{minc}, {maxc}], "
          "potencial siempre >= 0, costo total <= 3m en todas")
    print(f"{'k':>3} {'n':>7} {'ops':>8} {'costo/op (mitad)':>18} {'costo/op (cuarto)':>19}")
    filas = []
    for k in range(4, 15):
        res = {}
        for pol in ("mitad", "cuarto"):
            A = ArregloDinamico(pol)
            tot, m = 0, 0
            for _ in range(2 ** k):
                tot += A.append()
                m += 1
            tramo = []
            for _ in range(2 ** k):
                tramo.append(A.append())
                tramo.append(A.pop())
                tot += tramo[-2] + tramo[-1]
                m += 2
            res[pol] = (tot / m, tramo)
        filas.append((k, 2 ** k, res["mitad"][0], res["cuarto"][0], res["mitad"][1][:40], res["cuarto"][1][:40]))
        print(f"{k:>3} {2 ** k:>7} {3 * 2 ** k:>8} {res['mitad'][0]:>18.1f} {res['cuarto'][0]:>19.2f}")
    print()
    return filas


# ======================================================================
#  Ejercicio 2: contador binario con incrementar y decrementar
# ======================================================================
def correr_contador(k, ops, inicio=0):
    bits = [(inicio >> i) & 1 for i in range(k)]
    costos = []
    for op in ops:
        c, i = 0, 0
        if op == "+":
            while i < k and bits[i] == 1:
                bits[i] = 0
                c += 1
                i += 1
            if i < k:
                bits[i] = 1
                c += 1
        else:
            while i < k and bits[i] == 0:
                bits[i] = 1
                c += 1
                i += 1
            if i < k:
                bits[i] = 0
                c += 1
        costos.append(c)
    return costos, bits


def e2():
    print("=== Ej. 2: contador binario ===")
    k = 16
    costos, _ = correr_contador(k, "-+" * 500, inicio=1 << (k - 1))
    print(f"k={k}: desde 10...0, alternar -+ : costo por operación = {sorted(set(costos))}  (k = {k})")
    prep, _ = correr_contador(k, "+" * (1 << (k - 1)))
    print(f"   llegar a 10...0 con {1 << (k - 1)} incrementos cuesta {sum(prep)} (< 2^k = {1 << k}); "
          f"secuencia completa de {len(prep) + len(costos)} operaciones cuesta {sum(prep) + sum(costos)} "
          f"= {(sum(prep) + sum(costos)) / (len(prep) + len(costos)):.2f} por operación")
    for kk in (8, 12, 16, 20):
        m = 1 << (kk - 1)
        pre, _ = correr_contador(kk, "+" * m)
        alt, _ = correr_contador(kk, "-+" * m, inicio=1 << (kk - 1))
        print(f"   k={kk:2}: {2 * m + len(pre)} operaciones, costo medio total {(sum(pre) + sum(alt)) / (len(pre) + len(alt)):6.2f}; "
              f"en el tramo alternado {sum(alt) / len(alt):5.1f} por operación")
    # solo incrementos: potencial = número de unos
    for kk in (8, 16):
        bits = [0] * kk
        ok = True
        pasos = 1 << (kk + 1)
        tot = 0
        for _ in range(pasos):
            unos_antes = sum(bits)
            c, i = 0, 0
            while i < kk and bits[i] == 1:
                bits[i] = 0
                c += 1
                i += 1
            if i < kk:
                bits[i] = 1
                c += 1
            ch = c + sum(bits) - unos_antes
            ok &= ch <= 2
            tot += c
        print(f"   solo incrementos, k={kk}: {pasos} operaciones (con desbordamiento), costo amortizado <= 2: {ok}; "
              f"costo medio {tot / pasos:.3f}")
    # con decrementos el potencial 'número de unos' no sirve
    c, b = correr_contador(8, "-", inicio=1 << 7)
    print(f"   decrementar 10000000 -> {''.join(map(str, b[::-1]))}: costo {c[0]}, unos: 1 -> {sum(b)} (ΔΦ = {sum(b) - 1})")
    print()
    cs = {"alternar - +  (desde 10…0)": correr_contador(k, "-+" * 400, inicio=1 << (k - 1))[0],
          "solo incrementar (desde 0)": correr_contador(k, "+" * 800)[0]}
    return cs


# ======================================================================
#  Ejercicio 3: cola doble con dos pilas
# ======================================================================
class DequePilas:
    """L: tope = frente.  R: tope = fondo.  `costo` cuenta operaciones de pila (push/pop)."""

    def __init__(self, modo="mitad"):
        self.L, self.R, self.modo, self.costo = [], [], modo, 0

    def _push(self, pila, x):
        pila.append(x)
        self.costo += 1

    def _pop(self, pila):
        self.costo += 1
        return pila.pop()

    def push_front(self, x):
        self._push(self.L, x)

    def push_back(self, x):
        self._push(self.R, x)

    def pop_front(self):
        if not self.L:
            self._mudar(self.R, self.L)
        return self._pop(self.L)

    def pop_back(self):
        if not self.R:
            self._mudar(self.L, self.R)
        return self._pop(self.R)

    def _mudar(self, origen, destino):
        k = len(origen)
        assert k > 0, "cola doble vacía"
        if self.modo == "todo":                        # la mudanza de la cola de la conferencia
            for _ in range(k):
                self._push(destino, self._pop(origen))
            return
        h = (k + 1) // 2                               # solo la mitad va al destino
        temporal = []
        for _ in range(k - h):                         # 1) la mitad de arriba, a un temporal
            self._push(temporal, self._pop(origen))
        for _ in range(h):                             # 2) la mitad de abajo, al destino (se invierte)
            self._push(destino, self._pop(origen))
        for _ in range(k - h):                         # 3) el temporal vuelve al origen (se invierte otra vez)
            self._push(origen, self._pop(temporal))

    def phi(self):
        return 3 * abs(len(self.L) - len(self.R))


def e3():
    print("=== Ej. 3: cola doble con dos pilas ===")
    rng = random.Random(3)
    for modo in ("mitad", "todo"):
        D, ref = DequePilas(modo), []
        maxch, nops = -1e9, 0
        from collections import deque as _dq
        ref = _dq()
        for _ in range(60000):
            op = rng.choice(["pf", "pb", "qf", "qb"]) if ref else rng.choice(["pf", "pb"])
            antes, c0 = D.phi(), D.costo
            if op == "pf":
                x = rng.random()
                D.push_front(x)
                ref.appendleft(x)
            elif op == "pb":
                x = rng.random()
                D.push_back(x)
                ref.append(x)
            elif op == "qf":
                assert D.pop_front() == ref.popleft()
            else:
                assert D.pop_back() == ref.pop()
            maxch = max(maxch, (D.costo - c0) + D.phi() - antes)
            nops += 1
        print(f"  modo '{modo}': {nops} operaciones aleatorias, contenido idéntico a collections.deque; "
              f"costo amortizado máximo con Φ = 3|ℓ−r|: {maxch}")
    # peor caso: n elementos y se extrae alternando por los dos extremos
    print(f"  {'n':>6} {'total (todo)':>14} {'por op':>8} {'total (mitad)':>15} {'por op':>8}")
    filas = []
    for n in (100, 200, 400, 800, 1600, 3200):
        tot = {}
        for modo in ("todo", "mitad"):
            D = DequePilas(modo)
            for i in range(n):
                D.push_back(i)
            base = D.costo
            ops = 0
            while len(D.L) + len(D.R) > 0:
                (D.pop_front if ops % 2 == 0 else D.pop_back)()
                ops += 1
            tot[modo] = (D.costo - base, ops)
        filas.append((n, tot["todo"][0], tot["mitad"][0]))
        print(f"  {n:>6} {tot['todo'][0]:>14} {tot['todo'][0] / n:>8.1f} {tot['mitad'][0]:>15} {tot['mitad'][0] / n:>8.2f}")
    por_op = {}
    for modo in ("todo", "mitad"):
        D = DequePilas(modo)
        for i in range(400):
            D.push_back(i)
        costos, ops = [], 0
        while len(D.L) + len(D.R) > 100:
            c0 = D.costo
            (D.pop_front if ops % 2 == 0 else D.pop_back)()
            costos.append(D.costo - c0)
            ops += 1
        por_op[modo] = costos
    print()
    return filas, por_op


# ======================================================================
#  Ejercicio 4: subir a la raíz, accesos en orden
# ======================================================================
def P(a, b):
    """Camino izquierdo con claves a..b: b en la raíz y cada clave hija izquierda de la siguiente."""
    return None if a > b else (b, P(a, b - 1), None)


def T(k, n):
    return P(1, n) if k == 1 else (k - 1, P(1, k - 2), P(k, n))


def ronda(n, reorganizar, raiz=None, comprobar=False):
    raiz = camino(n) if raiz is None else raiz
    costos = []
    for k in range(1, n + 1):
        if comprobar:
            assert forma(raiz) == T(k, n), (n, k)
        x = buscar(raiz, k)
        costos.append(max(reorganizar(x), 1))
        raiz = x
    if comprobar:
        assert forma(raiz) == T(1, n)
    return costos, raiz


def e4():
    print("=== Ej. 4: subir a la raíz, accesos 1..n en orden ===")
    for n in (2, 3, 5, 8, 12, 30, 60):
        costos, _ = ronda(n, subir_a_la_raiz, comprobar=True)
        esperado = [n - 1] + [n - k + 1 for k in range(2, n + 1)]
        assert costos == esperado
        assert sum(costos) == (n - 1) * (n + 2) // 2
    print("  forma del árbol antes de cada acceso = T_k, costo del acceso k = n-k+1 (n-1 para k=1), "
          "y tras n accesos vuelve el camino: comprobado para n = 2, 3, 5, 8, 12, 30, 60")
    print(f"  {'n':>5} {'total subir a la raíz':>22} {'(n-1)(n+2)/2':>13} {'por acceso':>11} {'total splay':>12} {'por acceso':>11}")
    filas = []
    for n in (10, 20, 50, 100, 200, 400):
        t, _ = ronda(n, subir_a_la_raiz)
        s, _ = ronda(n, splay)
        filas.append((n, sum(t), sum(s)))
        print(f"  {n:>5} {sum(t):>22} {(n - 1) * (n + 2) // 2:>13} {sum(t) / n:>11.1f} {sum(s):>12} {sum(s) / n:>11.2f}")
    # tres rondas, como la tabla de la conferencia
    for n in (100, 800):
        raiz, tot = camino(n), 0
        for _ in range(3):
            c, raiz = ronda(n, subir_a_la_raiz, raiz)
            tot += sum(c)
        print(f"  n={n}: tres rondas, costo medio por acceso {tot / (3 * n):.1f}  (la conferencia: {'50.5' if n == 100 else '400.5'})")
    c40, _ = ronda(40, subir_a_la_raiz)
    s40, _ = ronda(40, splay)
    print()
    return filas, c40, s40


# ======================================================================
#  Ejercicios 5 y 6: union-find con variantes
# ======================================================================
class UF:
    """criterio: 'rango' (la conferencia), 'olvida' (rango sin incrementar en los empates),
    'tamano' (unión por tamaño) o 'ninguno'."""

    def __init__(self, n, criterio="rango", compresion=True):
        self.padre, self.rango, self.tam = list(range(n)), [0] * n, [1] * n
        self.criterio, self.compresion, self.pasos = criterio, compresion, 0

    def find(self, x):
        raiz = x
        while self.padre[raiz] != raiz:
            raiz = self.padre[raiz]
            self.pasos += 1
        if self.compresion:
            while self.padre[x] != raiz:
                self.padre[x], x = raiz, self.padre[x]
        return raiz

    def union(self, a, b):
        a, b = self.find(a), self.find(b)
        if a == b:
            return
        if self.criterio in ("rango", "olvida"):
            if self.rango[a] < self.rango[b]:
                a, b = b, a
            self.padre[b] = a
            if self.criterio == "rango" and self.rango[a] == self.rango[b]:
                self.rango[a] += 1
        elif self.criterio == "tamano":
            if self.tam[a] < self.tam[b]:
                a, b = b, a
            self.padre[b] = a
            self.tam[a] += self.tam[b]
        else:
            self.padre[b] = a


def profundidad(uf, x):
    d = 0
    while uf.padre[x] != x:
        x, d = uf.padre[x], d + 1
    return d


def prof_max(uf):
    return max(profundidad(uf, x) for x in range(len(uf.padre)))


def violaciones_prop1(uf):
    return sum(1 for x in range(len(uf.padre)) if uf.padre[x] != x and not uf.rango[x] < uf.rango[uf.padre[x]])


def binomial(uf, n):
    tam = 1
    while tam < n:
        for i in range(0, n, 2 * tam):
            uf.union(i, i + tam)
        tam *= 2


def e5():
    print("=== Ej. 5: union-find olvidando incrementar el rango en los empates ===")
    print(f"  {'n':>6} {'prof. máx. cadena (olvida)':>27} {'(rango)':>9} {'(tamaño)':>9}")
    filas = []
    for k in range(4, 14):
        n = 1 << k
        res = {}
        for crit in ("olvida", "rango", "tamano"):
            uf = UF(n, crit, compresion=False)
            for i in range(n - 1):
                uf.union(i + 1, i)
            res[crit] = prof_max(uf)
        filas.append((n, res["olvida"], res["rango"], res["tamano"]))
        print(f"  {n:>6} {res['olvida']:>27} {res['rango']:>9} {res['tamano']:>9}")
        assert res["olvida"] == n - 1
    n = 1 << 12
    uf = UF(n, "olvida", compresion=True)
    for i in range(n - 1):
        uf.union(i + 1, i)
    d = prof_max(uf)
    uf.pasos = 0
    uf.find(0)
    primero = uf.pasos
    uf.pasos = 0
    uf.find(0)
    print(f"  con compresión, n={n}: tras construir la cadena la profundidad es {d}; el primer find(0) recorre "
          f"{primero} punteros y el segundo {uf.pasos}")
    # las tres propiedades
    for crit in ("rango", "olvida"):
        rng = random.Random(6)
        n = 1 << 12
        uf = UF(n, crit, compresion=True)
        for _ in range(3 * n):
            if rng.random() < 0.6:
                uf.union(rng.randrange(n), rng.randrange(n))
            else:
                uf.find(rng.randrange(n))
        cuenta = {}
        for r in uf.rango:
            cuenta[r] = cuenta.get(r, 0) + 1
        p3 = all(c <= n / 2 ** r for r, c in cuenta.items())
        print(f"  criterio '{crit}', {3 * n} operaciones al azar con compresión: propiedad 1 violada en "
              f"{violaciones_prop1(uf)} nodos; propiedad 3 (#rango r <= n/2^r): {p3}; rangos presentes: {sorted(cuenta)}")
    print()
    return filas


def e6():
    print("=== Ej. 6: unión por tamaño, sin compresión ===")
    rng = random.Random(9)
    print(f"  {'n':>6} {'prof. máx. (aleatorio)':>23} {'prof. máx. (binomial)':>23} {'log2 n':>8}")
    filas = []
    for k in range(4, 14):
        n = 1 << k
        mejor = 0
        for _ in range(8 if k < 12 else 3):
            uf = UF(n, "tamano", compresion=False)
            for i in range(3 * n):
                uf.union(rng.randrange(n), rng.randrange(n))        # pares al azar de todo el conjunto
                if i % 211 == 0 or i == 3 * n - 1:
                    for x in range(n):
                        d = 0
                        y = x
                        while uf.padre[y] != y:
                            y, d = uf.padre[y], d + 1
                        assert d <= math.log2(uf.tam[y]) + 1e-9
            mejor = max(mejor, prof_max(uf))
        ub = UF(n, "tamano", compresion=False)
        binomial(ub, n)
        filas.append((n, mejor, prof_max(ub), k))
        print(f"  {n:>6} {mejor:>23} {prof_max(ub):>23} {k:>8}")
        assert mejor <= k and prof_max(ub) == k
    print("  invariante 'profundidad(x) <= log2 tamaño(árbol de x)' comprobado después de cada unión muestreada\n")
    return filas


# ======================================================================
#  Ejercicio 7: Ackermann, log* y alfa
# ======================================================================
def A(k, j):
    if k == 0:
        return j + 1
    for _ in range(j + 1):
        j = A(k - 1, j)
    return j


def log_estrella(n):
    k = 0
    while n > 1:
        n, k = math.log2(n), k + 1
    return k


def e7():
    print("=== Ej. 7: Ackermann ===")
    for j in range(0, 9):
        assert A(1, j) == 2 * j + 1
        assert A(2, j) == 2 ** (j + 1) * (j + 1) - 1
    print("  A_1(j) = 2j+1 y A_2(j) = 2^(j+1)(j+1) - 1 comprobados para j = 0..8")
    print("  A_k(1), k=0..3:", [A(k, 1) for k in range(4)])
    A2 = lambda j: 2 ** (j + 1) * (j + 1) - 1
    x = A2(2047)
    print(f"  A_2(2047) = 2^2048 * 2048 - 1 tiene {len(str(x))} cifras; log2 = {x.bit_length()}")
    # A_4(1) = A_3(2047) = A_2 aplicada 2048 veces a 2047 >= A_2(A_2(2047)) > 2^(A_2(2047)).
    # Basta A_2(2047) >= 65536 para tener A_4(1) > 2^65536 (no se calcula 2^x: x tiene ~2059 bits).
    assert x >= 65536
    print("  A_4(1) >= A_2(A_2(2047)) > 2^(A_2(2047)) >= 2^65536 porque A_2(2047) >= 65536 (comprobado)")
    filas = []
    for texto, e in (("2", 1), ("4", 2), ("16", 4), ("2^16", 16), ("2^2048", 2048), ("2^65536", 65536)):
        n = 2 ** e
        ls = log_estrella(n) if e <= 16 else (log_estrella(e) + 1)
        # alpha(n) = menor k con A_k(1) >= n, y A_0(1), ..., A_3(1) = 2, 3, 7, 2047
        if n <= 2:
            al = 0
        elif n <= 3:
            al = 1
        elif n <= 7:
            al = 2
        elif n <= 2047:
            al = 3
        else:
            al = 4
        filas.append((texto, ls, al))
        print(f"  n = {texto:>7}: log* n = {ls}   alpha(n) = {al}")
    print("  (log* de 2^65536: se aplica un log2 a 2^65536 -> 65536 y quedan log*(65536) = 4 pasos más)")
    print()
    return filas


# ======================================================================
#  Ejercicio 8: de amortizado a peor caso
# ======================================================================
class ArregloDesamortizado:
    """Cada append hace a lo sumo 3 escrituras: la mudanza se reparte en los appends siguientes."""

    def __init__(self):
        self.viejo, self.cap, self.n = [None] * 2, 2, 0
        self.nuevo, self.m0, self.copiados = None, 0, 0

    def append(self, x):
        costo = 1
        if self.nuevo is None and self.n >= 1 and self.n >= self.cap // 2:   # a media capacidad: empezar a mudar
            self.nuevo, self.m0, self.copiados = [None] * (2 * self.cap), self.n, 0
        if self.nuevo is not None:
            self.nuevo[self.n] = x
            for _ in range(2):
                if self.copiados < self.m0:
                    self.nuevo[self.copiados] = self.viejo[self.copiados]
                    self.copiados += 1
                    costo += 1
            self.n += 1
            if self.copiados == self.m0:
                self.viejo, self.nuevo, self.cap = self.nuevo, None, 2 * self.cap
        else:
            self.viejo[self.n] = x
            self.n += 1
        return costo

    def get(self, i):
        if self.nuevo is not None and (i >= self.m0 or i < self.copiados):
            return self.nuevo[i]
        return self.viejo[i]


def e8():
    print("=== Ej. 8: amortizado frente a peor caso ===")
    n = 1 << 18
    # modelo de conteo: escrituras por append
    C, m, estandar = 1, 0, []
    for _ in range(n):
        c = 1
        if m == C:
            c += m
            C *= 2
        m += 1
        estandar.append(c)
    D, des = ArregloDesamortizado(), []
    for i in range(n):
        des.append(D.append(i))
        if i % 5003 == 0:
            assert all(D.get(j) == j for j in range(0, D.n, max(1, D.n // 50)))
    assert all(D.get(j) == j for j in range(D.n))
    presupuesto = 8
    print(f"  {n} appends (modelo de conteo, escrituras de elemento por operación):")
    print(f"    duplicar al llenarse:  media {sum(estandar) / n:.2f}, máximo {max(estandar):,}, "
          f"operaciones que pasan de {presupuesto}: {sum(c > presupuesto for c in estandar)}")
    print(f"    mudanza repartida:     media {sum(des) / n:.2f}, máximo {max(des)}, "
          f"operaciones que pasan de {presupuesto}: {sum(c > presupuesto for c in des)}")
    # tiempo real con numpy (depende de la máquina)
    N = 1 << 21
    arr = np.empty(1, dtype=np.int64)
    cap, cnt = 1, 0
    t_std = np.empty(N)
    pc = time.perf_counter_ns
    for i in range(N):
        t0 = pc()
        if cnt == cap:
            nuevo = np.empty(2 * cap, dtype=np.int64)
            nuevo[:cnt] = arr[:cnt]
            arr, cap = nuevo, 2 * cap
        arr[cnt] = i
        cnt += 1
        t_std[i] = pc() - t0
    viejo = np.empty(2, dtype=np.int64)
    cap, cnt, nuevo, m0, cop = 2, 0, None, 0, 0
    t_des = np.empty(N)
    for i in range(N):
        t0 = pc()
        if nuevo is None and cnt >= 1 and cnt >= cap // 2:
            nuevo, m0, cop = np.empty(2 * cap, dtype=np.int64), cnt, 0
        if nuevo is not None:
            nuevo[cnt] = i
            k = min(2, m0 - cop)
            if k:
                nuevo[cop:cop + k] = viejo[cop:cop + k]
                cop += k
            cnt += 1
            if cop == m0:
                viejo, nuevo, cap = nuevo, None, 2 * cap
        else:
            viejo[cnt] = i
            cnt += 1
        t_des[i] = pc() - t0
    print(f"  {N} appends con numpy, tiempo real por append (esta máquina, en µs):")
    for nombre, t in (("duplicar al llenarse", t_std), ("mudanza repartida  ", t_des)):
        print(f"    {nombre}: mediana {np.median(t) / 1e3:7.2f}   p99.99 {np.percentile(t, 99.99) / 1e3:8.2f}   "
              f"máximo {t.max() / 1e3:10.2f}   total {t.sum() / 1e6:7.1f} ms")
    print()
    return estandar, des, t_std, t_des


# ======================================================================
#  Figuras
# ======================================================================
def fig_e1(filas):
    k0 = 10
    fila = [f for f in filas if f[0] == k0][0]
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4))
    a.semilogy(range(1, 41), fila[4], "o-", color=RJ, label="reducir a la mitad cuando queda a la mitad")
    a.semilogy(range(1, 41), fila[5], "s-", color=AZ, label="reducir a la mitad cuando queda a un cuarto")
    a.set_xlabel("operación (append, pop, append, pop, ... desde n = 1024 lleno)")
    a.set_ylabel("costo real de la operación")
    a.set_title("El adversario: alternar append y pop")
    a.legend(fontsize=8)
    ns = [f[1] for f in filas]
    b.loglog(ns, [f[2] for f in filas], "o-", color=RJ, label="mitad: Θ(n) por operación")
    b.loglog(ns, [f[3] for f in filas], "s-", color=AZ, label="cuarto: ≤ 3")
    b.set_xlabel("n")
    b.set_ylabel("costo medio por operación")
    b.set_title("Costo medio de la secuencia adversaria")
    b.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "c4_ej1_arreglo.png"), dpi=140)
    plt.close(fig)


def fig_e2(cs):
    fig, ax = plt.subplots(figsize=(6.8, 4))
    for (nombre, c), col in zip(cs.items(), (RJ, AZ)):
        ax.plot(range(1, len(c) + 1), np.cumsum(c) / np.arange(1, len(c) + 1), color=col, label=nombre)
    ax.set_xlabel("operaciones")
    ax.set_ylabel("costo medio acumulado (bits cambiados)")
    ax.set_title("Ej. 2: contador de 16 bits")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "c4_ej2_contador.png"), dpi=140)
    plt.close(fig)


def fig_e3(filas, por_op):
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4))
    a.semilogy(range(1, len(por_op["todo"]) + 1), por_op["todo"], color=RJ, label="mudanza de todo")
    a.semilogy(range(1, len(por_op["mitad"]) + 1), por_op["mitad"], color=AZ, label="mudanza de la mitad")
    a.set_xlabel("extracción (alternando frente y fondo)")
    a.set_ylabel("costo real (operaciones de pila)")
    a.set_title("Costo de cada extracción (n = 400)")
    a.legend(fontsize=8)
    ns = [f[0] for f in filas]
    b.loglog(ns, [f[1] for f in filas], "o-", color=RJ, label="mudanza de todo: Θ(n²)")
    b.loglog(ns, [f[2] for f in filas], "s-", color=AZ, label="mudanza de la mitad: Θ(n)")
    b.set_xlabel("n (elementos y extracciones)")
    b.set_ylabel("costo total")
    b.legend(fontsize=8)
    b.set_title("Vaciar la cola doble alternando extremos")
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "c4_ej3_deque.png"), dpi=140)
    plt.close(fig)


def fig_e4(filas, c40, s40):
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4))
    a.plot(range(1, 41), c40, "o-", color=RJ, label="subir a la raíz: n−k+1")
    a.plot(range(1, 41), s40, "s-", color=AZ, label="splay")
    a.set_xlabel("clave k accedida (n = 40)")
    a.set_ylabel("rotaciones")
    a.set_title("Una ronda de accesos 1, 2, ..., n")
    a.legend(fontsize=8)
    ns = [f[0] for f in filas]
    b.loglog(ns, [f[1] for f in filas], "o-", color=RJ, label="subir a la raíz (medido)")
    b.loglog(ns, [(n - 1) * (n + 2) / 2 for n in ns], "k:", label="(n−1)(n+2)/2")
    b.loglog(ns, [f[2] for f in filas], "s-", color=AZ, label="splay (medido)")
    b.set_xlabel("n")
    b.set_ylabel("rotaciones en una ronda")
    b.legend(fontsize=8)
    b.set_title("Total por ronda")
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "c4_ej4_accesos.png"), dpi=140)
    plt.close(fig)


def fig_e5(filas):
    ns = [f[0] for f in filas]
    fig, ax = plt.subplots(figsize=(6.8, 4))
    ax.loglog(ns, [f[1] for f in filas], "o-", color=RJ, label="olvida incrementar en los empates")
    ax.loglog(ns, [max(f[2], 1) for f in filas], "s-", color=AZ, label="unión por rango (la conferencia)")
    ax.loglog(ns, [max(f[3], 1) for f in filas], "^--", color=GR, label="unión por tamaño")
    ax.set_xlabel("n")
    ax.set_ylabel("profundidad máxima tras union(i+1, i), i = 0..n−2")
    ax.set_title("Ej. 5: la cadena llega a profundidad n − 1")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "c4_ej5_rango_olvidado.png"), dpi=140)
    plt.close(fig)


def fig_e6(filas):
    ns = [f[0] for f in filas]
    fig, ax = plt.subplots(figsize=(6.8, 4))
    ax.semilogx(ns, [f[1] for f in filas], "o-", color=AZ, label="uniones aleatorias")
    ax.semilogx(ns, [f[2] for f in filas], "s-", color=RJ, label="binomial (el peor caso)")
    ax.semilogx(ns, [f[3] for f in filas], "k--", label="log₂ n")
    ax.set_xlabel("n")
    ax.set_ylabel("profundidad máxima")
    ax.set_title("Ej. 6: unión por tamaño, sin compresión")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "c4_ej6_tamano.png"), dpi=140)
    plt.close(fig)


def fig_e7(filas):
    fig, ax = plt.subplots(figsize=(7.2, 4))
    xs = np.arange(len(filas))
    ax.bar(xs - 0.2, [f[1] for f in filas], 0.4, color=AZ, label="log* n")
    ax.bar(xs + 0.2, [f[2] for f in filas], 0.4, color=NA, label="α(n)")
    ax.set_xticks(xs)
    ax.set_xticklabels(["n = " + f[0] for f in filas], fontsize=8)
    ax.set_ylabel("valor")
    ax.set_title("Ej. 7: log* n y α(n) para entradas astronómicas")
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "c4_ej7_log_alfa.png"), dpi=140)
    plt.close(fig)


def fig_e8(estandar, des, t_std, t_des):
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4))
    a.semilogy(estandar[:20000], ".", ms=2, color=RJ, label="duplicar al llenarse")
    a.semilogy(des[:20000], ".", ms=2, color=AZ, label="mudanza repartida")
    a.axhline(8, color="k", ls=":", label="presupuesto por operación = 8")
    a.set_xlabel("append")
    a.set_ylabel("escrituras de elemento")
    a.set_title("Modelo de conteo")
    a.legend(fontsize=8)
    b.semilogy(t_std[:200000] / 1e3, ".", ms=1.5, color=RJ, label="duplicar al llenarse")
    b.semilogy(t_des[:200000] / 1e3, ".", ms=1.5, color=AZ, label="mudanza repartida")
    b.set_xlabel("append")
    b.set_ylabel("tiempo real (µs)")
    b.set_title("Tiempo medido (numpy, esta máquina)")
    b.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(IMG, "c4_ej8_picos.png"), dpi=140)
    plt.close(fig)


# ======================================================================
if __name__ == "__main__":
    f1 = e1()
    cs2 = e2()
    f3, po3 = e3()
    f4, c40, s40 = e4()
    f5 = e5()
    f6 = e6()
    f7 = e7()
    est, des, tstd, tdes = e8()
    fig_e1(f1)
    fig_e2(cs2)
    fig_e3(f3, po3)
    fig_e4(f4, c40, s40)
    fig_e5(f5)
    fig_e6(f6)
    fig_e7(f7)
    fig_e8(est, des, tstd, tdes)
    print("figuras escritas en", IMG)
