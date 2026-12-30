"""Ejercicio 8. Splay sobre las claves en orden, empezando desde un camino.
Nodo, rotar, splay y camino siguen el código del capítulo 4, §4."""
import math
import sys
from pathlib import Path


class Nodo:
    def __init__(self, clave):
        self.clave, self.izq, self.der, self.padre = clave, None, None, None


def rotar(x):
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
        if g is None:                            # zig
            rotar(x)
            rotaciones += 1
        elif (g.izq is p) == (p.izq is x):       # zig-zig: primero el padre
            rotar(p)
            rotar(x)
            rotaciones += 2
        else:                                    # zig-zag
            rotar(x)
            rotar(x)
            rotaciones += 2
    return rotaciones


def camino(n):
    """n en la raíz y cada clave hija izquierda de la siguiente."""
    nodos = [Nodo(k) for k in range(1, n + 1)]
    for k in range(1, n):
        nodos[k].izq, nodos[k - 1].padre = nodos[k - 1], nodos[k]
    return nodos[-1]


def buscar(raiz, clave):
    x = raiz
    while x.clave != clave:
        x = x.izq if clave < x.clave else x.der
    return x


def potencial(raiz):
    """Suma de log2 del tamaño de cada subárbol, sin recursión (el árbol es hondo)."""
    orden, pila = [], [raiz]
    while pila:
        x = pila.pop()
        orden.append(x)
        pila += [h for h in (x.izq, x.der) if h]
    tam, phi = {}, 0.0
    for x in reversed(orden):
        tam[x] = 1 + sum(tam[h] for h in (x.izq, x.der) if h)
        phi += math.log2(tam[x])
    return phi


def en_orden(raiz):
    claves, pila, x = [], [], raiz
    while pila or x:
        while x:
            pila.append(x)
            x = x.izq
        x = pila.pop()
        claves.append(x.clave)
        x = x.der
    return claves


def experimento(n, rangos=None):
    raiz = camino(n)
    phi0, costos = potencial(raiz), []
    for clave in range(1, n + 1):
        x = buscar(raiz, clave)
        if rangos is not None:
            # Instrumentación opcional, fuera del costo en rotaciones.
            rangos.append(math.log2(len(en_orden(x))))
        costos.append(splay(x))
        raiz = x
    assert en_orden(raiz) == list(range(1, n + 1))
    actual = raiz
    for clave in range(n, 0, -1):
        assert actual.clave == clave and actual.der is None
        actual = actual.izq
    assert costos[0] == n - 1 and math.isclose(phi0, potencial(raiz))
    return costos, phi0, potencial(raiz)


def cota_capitulo(n, phi0):
    """La cota general del capítulo 4, §5, con m = n accesos: m(3 log2 n + 1) + Φ0."""
    return n * (3 * math.log2(n) + 1) + phi0


def figura(filas):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ns = [f[0] for f in filas]
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.loglog(ns, [f[1] for f in filas], "o-", color="#4878a8", label="rotaciones medidas")
    ax.loglog(ns, [f[5] for f in filas], "s--", color="#c0392b", label="cota del capítulo 4, §5")
    ax.set_xticks(ns, [str(n) for n in ns])
    ax.minorticks_off()
    ax.set_xlabel("n")
    ax.set_ylabel("rotaciones en total")
    ax.legend(frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(Path(__file__).resolve().parent.parent / "figuras/ejercicio-08.png", dpi=150)


if __name__ == "__main__":
    filas = []
    print(f"{'n':>5}{'total':>8}{'total/n':>9}{'1er acceso':>12}{'% del total':>13}"
          f"{'Φ inicial':>11}{'Φ final':>10}{'cota':>10}{'cota/total':>12}")
    for n in [100, 200, 400, 800]:
        costos, phi0, phif = experimento(n)
        total, cota = sum(costos), cota_capitulo(n, phi0)
        filas.append((n, total, costos[0], phi0, phif, cota))
        print(f"{n:>5}{total:>8}{total / n:>9.2f}{costos[0]:>12}"
              f"{100 * costos[0] / total:>12.1f}%{phi0:>11.1f}{phif:>10.1f}"
              f"{cota:>10.0f}{cota / total:>12.2f}")
    if "--rangos" in sys.argv:
        print("\n    n   rangos nulos    suma de rangos   cota sin descartar términos")
        for n, total, *_ in filas:
            rangos = []
            experimento(n, rangos)
            cota = n * (3 * math.log2(n) + 1) - 3 * sum(rangos)
            assert total <= cota + 1e-9
            print(f"{n:>5}{rangos.count(0):>15}{sum(rangos):>18.2f}{cota:>32.2f}")
    if "--figuras" in sys.argv:
        figura(filas)
