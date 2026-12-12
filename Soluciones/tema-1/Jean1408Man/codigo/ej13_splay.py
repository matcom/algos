"""Ejercicio 13: splay tree que empieza como un camino; se accede a 1, ..., n en orden.

* Las rotaciones y el splay son los de la conferencia (zig, zig-zig, zig-zag).
* cota_del_lema(n): n (3 log2 n + 1) + log2 n!, la cuenta con el lema de acceso.
* evaluar_lema(n): la cuenta del lema con los rangos reales de cada acceso, comprobando
  en cada paso que costo + delta Phi <= 3 (r(t) - r(x)) + 1.
* Compara con el costo real, con subir a la raíz y con varias rondas.

Uso:  python3 ej13_splay.py
"""
import math
import sys

sys.setrecursionlimit(1 << 20)


class Nodo:
    __slots__ = ("clave", "izq", "der", "padre", "tam")

    def __init__(self, clave):
        self.clave, self.izq, self.der, self.padre, self.tam = clave, None, None, None, 1


def tam(x):
    return x.tam if x else 0


def actualizar(x):
    x.tam = 1 + tam(x.izq) + tam(x.der)


def rotar(x):
    """Sube x un nivel rotando la arista con su padre. Preserva el orden y los tamaños."""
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
    actualizar(p)
    actualizar(x)


def splay(x):
    rot = 0
    while x.padre:
        p, g = x.padre, x.padre.padre
        if g is None:
            rotar(x); rot += 1
        elif (g.izq is p) == (p.izq is x):
            rotar(p); rotar(x); rot += 2
        else:
            rotar(x); rotar(x); rot += 2
    return rot


def subir_a_la_raiz(x):
    rot = 0
    while x.padre:
        rotar(x); rot += 1
    return rot


def camino(n):
    """n en la raíz, cada clave hija izquierda de la siguiente (1 en el fondo)."""
    nodos = [Nodo(k) for k in range(1, n + 1)]
    for k in range(1, n):
        nodos[k].izq, nodos[k - 1].padre = nodos[k - 1], nodos[k]
        actualizar(nodos[k])
    return nodos[-1], nodos


def potencial(nodos):
    return sum(math.log2(x.tam) for x in nodos)


def es_bst(raiz, n):
    claves, pila, x = [], [], raiz
    while pila or x:
        while x:
            pila.append(x); x = x.izq
        x = pila.pop()
        claves.append(x.clave)
        assert x.tam == 1 + tam(x.izq) + tam(x.der)
        x = x.der
    return claves == list(range(1, n + 1))


def accesos(n, reorganizar=splay, rondas=1, vigilar=False):
    """Costos (rotaciones, o 1 si ya es la raíz) de acceder 1..n en orden, `rondas` veces."""
    raiz, nodos = camino(n)
    costos, lema = [], []
    for _ in range(rondas):
        for k in range(1, n + 1):
            x = nodos[k - 1]
            if vigilar:
                phi_antes, r_x = potencial(nodos), math.log2(x.tam)
            c = max(reorganizar(x), 1)
            raiz = x
            costos.append(c)
            if vigilar:
                cota = 3 * (math.log2(n) - r_x) + 1
                amortizado = c + potencial(nodos) - phi_antes
                assert amortizado <= cota + 1e-9
                lema.append(cota)
    if vigilar:
        assert es_bst(raiz, n)
    return costos, lema


def cota_del_lema(n):
    """La cuenta de la sección 5: n accesos de a lo sumo 3 log2 n + 1, más Phi_0 = log2 n!."""
    return n * (3 * math.log2(n) + 1) + math.lgamma(n + 1) / math.log(2)


def es_camino(raiz, nodos):
    """¿El árbol es el camino inicial (n en la raíz, cada clave hija izquierda de la siguiente)?"""
    n = len(nodos)
    if raiz is not nodos[-1] or raiz.padre is not None:
        return False
    for k in range(n - 1, 0, -1):
        x = nodos[k]
        if x.der is not None or x.izq is not nodos[k - 1]:
            return False
    return nodos[0].izq is None and nodos[0].der is None


def invariante_secuencial(raiz, nodos, k):
    """Después de acceder a k: k en la raíz y 1..k-1 forman un camino a su izquierda."""
    if raiz is not nodos[k - 1]:
        return False
    x = raiz
    for j in range(k - 1, 0, -1):
        if x.izq is not nodos[j - 1] or (j < k - 1 and x.der is not None):
            return False
        x = x.izq
    return x.izq is None


def probar():
    for n in range(1, 150):
        raiz, nodos = camino(n)
        phi0 = potencial(nodos)
        for k in range(1, n + 1):
            splay(nodos[k - 1])
            assert invariante_secuencial(nodos[k - 1], nodos, k)
        assert es_camino(nodos[-1], nodos) and abs(potencial(nodos) - phi0) < 1e-9
    for n in range(1, 120):
        c, lema = accesos(n, vigilar=True)
        assert c[0] == max(n - 1, 1)                 # el primer acceso baja hasta el fondo
        assert sum(c) <= cota_del_lema(n) + 1e-9
        assert sum(c) <= sum(lema) + math.lgamma(n + 1) / math.log(2) + 1e-9
        assert sum(c) <= 5 * n                        # lo que se observa: lineal
    for n in range(2, 60):
        c, _ = accesos(n, subir_a_la_raiz)
        assert sum(c) == n * (n - 1) // 2 + (n - 1)   # subir a la raíz: Theta(n^2)


if __name__ == "__main__":
    probar()
    print("pruebas: todas pasan (invariante secuencial y vuelta al camino para n < 150; "
          "lema de acceso vigilado en cada acceso para n < 120)\n")
    print(f"{'n':>7} {'costo real':>11} {'real / n':>9} {'lema con rangos reales':>23} "
          f"{'cota n(3 log n + 1) + log n!':>29} {'subir a la raíz':>16}")
    for n in (10, 100, 1000, 10 ** 4, 10 ** 5):
        c, lema = accesos(n, vigilar=(n <= 1000))
        evaluado = (sum(lema) + math.lgamma(n + 1) / math.log(2)) if lema else float("nan")
        sr = n * (n - 1) // 2 + (n - 1)
        print(f"{n:>7} {sum(c):>11,} {sum(c) / n:>9.3f} {evaluado:>23,.0f} "
              f"{cota_del_lema(n):>29,.0f} {sr:>16,}")
    print()
    print("Costo de los primeros accesos desde el camino (n = 1000):")
    c, _ = accesos(1000)
    print("  ", c[:16])
    print()
    print("Varias rondas (como la sección 6): costo por acceso")
    print(f"{'n':>6} {'ronda 1':>8} {'ronda 2':>8} {'ronda 3':>8}")
    for n in (100, 200, 400, 800):
        c, _ = accesos(n, rondas=3)
        print(f"{n:>6} " + " ".join(f"{sum(c[r * n:(r + 1) * n]) / n:>8.2f}" for r in range(3)))
