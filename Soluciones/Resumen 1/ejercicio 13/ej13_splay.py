"""
Ejercicio 13 del Tema 1: splay tree que empieza como un camino de n nodos, claves 1..n en orden.

    Acota el costo total con el lema de acceso y la cuenta de la sección 5 de la
    conferencia 4, y compáralo con lo que mide la sección 6. ¿Es ajustada la cota?

Este módulo tiene:

1. El splay de la conferencia 4 (rotar, splay, subir a la raíz), con las mismas
   reglas de conteo: el costo de un acceso es el número de rotaciones.
2. El potencial Φ = Σ log2 s(x) y las funciones para vigilar el lema de acceso.
3. `analisis_secuencial(n)`: corre el acceso 1, 2, ..., n y devuelve, por acceso,
   el costo real, el tamaño del subárbol del nodo accedido, el costo amortizado
   y la cota del lema.
4. Las cotas de la sección 5 y sus refinamientos.
5. Lo que sale de mirar la estructura del árbol durante el recorrido (el
   invariante de la sección 3 del .md): la espina izquierda del subárbol derecho.
"""

import math
import random
import sys

sys.setrecursionlimit(100000)


# ---------------------------------------------------------------------------
# 1. El splay de la conferencia 4
# ---------------------------------------------------------------------------
class Nodo:
    __slots__ = ("clave", "izq", "der", "padre")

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
    """Sube x a la raíz de dos niveles en dos. Devuelve las rotaciones hechas."""
    rotaciones = 0
    while x.padre:
        p, g = x.padre, x.padre.padre
        if g is None:                                   # zig
            rotar(x)
            rotaciones += 1
        elif (g.izq is p) == (p.izq is x):              # zig-zig: primero el padre
            rotar(p)
            rotar(x)
            rotaciones += 2
        else:                                           # zig-zag
            rotar(x)
            rotar(x)
            rotaciones += 2
    return rotaciones


def subir_a_la_raiz(x):
    """La heurística mala de la conferencia: rotaciones simples."""
    rotaciones = 0
    while x.padre:
        rotar(x)
        rotaciones += 1
    return rotaciones


def camino(n):
    """
    El árbol inicial del ejercicio: n en la raíz y cada clave hija izquierda de la
    siguiente (la clave 1 es la hoja, a profundidad n - 1).
    Devuelve (raiz, nodos) con nodos[k - 1] = el nodo de clave k.
    """
    nodos = [Nodo(k) for k in range(1, n + 1)]
    for k in range(1, n):
        nodos[k].izq, nodos[k - 1].padre = nodos[k - 1], nodos[k]
    return nodos[-1], nodos


# ---------------------------------------------------------------------------
# 2. Tamaños, rangos y potencial (iterativos: sirven para n grande)
# ---------------------------------------------------------------------------
def _postorden(raiz):
    """Los nodos del subárbol de raíz en postorden (hijos antes que padre)."""
    if raiz is None:
        return []
    orden, pila = [], [raiz]
    while pila:
        x = pila.pop()
        orden.append(x)
        if x.izq:
            pila.append(x.izq)
        if x.der:
            pila.append(x.der)
    orden.reverse()
    return orden


def tamano_subarbol(x):
    return len(_postorden(x))


def potencial(raiz):
    """Φ = suma de log2 s(x) sobre todos los nodos."""
    tam = {}
    total = 0.0
    for x in _postorden(raiz):
        s = 1 + (tam[x.izq] if x.izq else 0) + (tam[x.der] if x.der else 0)
        tam[x] = s
        total += math.log2(s)
    return total


def profundidad(x):
    d = 0
    while x.padre:
        x, d = x.padre, d + 1
    return d


def in_orden(raiz):
    """Claves en orden (iterativo)."""
    out, pila, x = [], [], raiz
    while pila or x:
        while x:
            pila.append(x)
            x = x.izq
        x = pila.pop()
        out.append(x.clave)
        x = x.der
    return out


def espina_izquierda(x):
    """Los nodos x, x.izq, x.izq.izq, ... (la espina izquierda de un subárbol)."""
    out = []
    while x:
        out.append(x)
        x = x.izq
    return out


def forma(x):
    """Texto 'k(izq,der)' del subárbol, con '.' para vacío: sirve para comparar y dibujar."""
    if x is None:
        return "."
    if not x.izq and not x.der:
        return str(x.clave)
    return f"{x.clave}({forma(x.izq)},{forma(x.der)})"


def forma_del_camino(n):
    """La forma que tiene el camino inicial de n nodos (sin construirlo)."""
    s = "1"
    for k in range(2, n + 1):
        s = f"{k}({s},.)"
    return s


def es_camino_izquierdo(x, desde, hasta):
    """¿El subárbol de raíz x es el camino desde > desde-1 > ... > hasta (cada uno hijo izq. del anterior)?"""
    if hasta > desde:
        return x is None
    for k in range(desde, hasta - 1, -1):
        if x is None or x.clave != k or x.der is not None:
            return False
        x = x.izq
    return x is None


# ---------------------------------------------------------------------------
# 3. El recorrido en orden, con todo lo que hace falta medir
# ---------------------------------------------------------------------------
def acceso_secuencial(n, rondas=1, reorganizar=splay):
    """Costos (rotaciones por acceso) de acceder a 1..n en orden, `rondas` veces, desde el camino."""
    raiz, nodos = camino(n)
    costos = []
    for _ in range(rondas):
        for k in range(1, n + 1):
            costos.append(reorganizar(nodos[k - 1]))
    return costos


def costo_total(n, rondas=1, reorganizar=splay):
    return sum(acceso_secuencial(n, rondas, reorganizar))


def costo_por_acceso_como_en_la_conferencia(reorganizar, n, rondas=3):
    """La función `costo_por_acceso` de la sección 6 de la conferencia 4: cuenta max(rotaciones, 1)."""
    raiz, nodos = camino(n)
    total = 0
    for _ in range(rondas):
        for k in range(1, n + 1):
            total += max(reorganizar(nodos[k - 1]), 1)
    return total / (rondas * n)


def analisis_secuencial(n):
    """
    Corre 1, 2, ..., n una vez desde el camino. Para cada acceso k (en el orden de la lista):

      costo        rotaciones reales (cuentan como mínimo 1, como en la conferencia)
      tamano       s(x) del nodo accedido, ANTES del splay
      cota         3(log2 n - log2 s(x)) + 1: la cota del lema de acceso
      amortizado   costo + Φ_después - Φ_antes
      lam          largo de la espina izquierda del subárbol derecho de x, ANTES del splay
      sigma        nodos de la espina izquierda del subárbol derecho de la raíz, ANTES del
                   splay (el costo de acceder a la clave siguiente es la profundidad, que es sigma)
    """
    raiz, nodos = camino(n)
    phi0 = phi = potencial(raiz)
    filas = []
    for k in range(1, n + 1):
        x = nodos[k - 1]
        s = tamano_subarbol(x)
        lam = len(espina_izquierda(x.der))
        rot = max(splay(x), 1)
        nuevo = potencial(x)
        filas.append({
            "k": k, "costo": rot, "tamano": s,
            "cota": 3 * (math.log2(n) - math.log2(s)) + 1,
            "amortizado": rot + nuevo - phi, "lam": lam,
        })
        phi = nuevo
    return {"n": n, "filas": filas, "phi0": phi0, "phif": phi, "raiz_final": x}


# ---------------------------------------------------------------------------
# 4. Las cotas
# ---------------------------------------------------------------------------
def log2_factorial(n):
    return math.lgamma(n + 1) / math.log(2)


def cota_seccion_5(n, m=None):
    """
    La cuenta de la conferencia 4 (sección 5, "Consecuencia"):
        Σ c_i  <=  m (3 log2 n + 1) + Φ_0,       con Φ_0 = log2 n!  (el camino).
    (Se usa Φ_m >= 0.)  Con m = n accesos.
    """
    m = n if m is None else m
    return m * (3 * math.log2(n) + 1) + log2_factorial(n)


def cota_con_periodicidad(n):
    """Si el árbol vuelve al camino, Φ_final = Φ_0 y se cancelan: Σ c_i <= n (3 log2 n + 1)."""
    return n * (3 * math.log2(n) + 1)


def cota_con_rangos_reales(tamanos, n):
    """Σ (3 (log2 n - log2 s_i) + 1) con los s_i verdaderos (r(x) >= 0 ya no se usa)."""
    return sum(3 * (math.log2(n) - math.log2(s)) + 1 for s in tamanos)


# ---------------------------------------------------------------------------
# 5. Accesos aleatorios (donde el lema SÍ es ajustado)
# ---------------------------------------------------------------------------
def costo_aleatorio_por_acceso(n, accesos, semilla=1, calentamiento=0):
    """Rotaciones medias por acceso con claves uniformes en 1..n, desde el camino."""
    rng = random.Random(semilla)
    raiz, nodos = camino(n)
    total = 0
    for i in range(calentamiento + accesos):
        r = splay(nodos[rng.randrange(n)])
        if i >= calentamiento:
            total += max(r, 1)
    return total / accesos


def cuantos_nodos_hay_a_profundidad_al_menos(raiz, d):
    """Cuántos nodos tienen profundidad >= d (para el argumento de entropía)."""
    cuenta, pila = 0, [(raiz, 0)]
    while pila:
        x, p = pila.pop()
        if x is None:
            continue
        cuenta += p >= d
        pila.append((x.izq, p + 1))
        pila.append((x.der, p + 1))
    return cuenta


if __name__ == "__main__":
    print(f"{'n':>6} {'costo total':>12} {'por acceso':>11} {'cota sec. 5':>12} {'n(3 log n+1)':>13}")
    for n in [16, 64, 100, 256, 1000]:
        T = costo_total(n)
        print(f"{n:>6} {T:>12} {T / n:>11.3f} {cota_seccion_5(n):>12.0f} {cota_con_periodicidad(n):>13.0f}")
