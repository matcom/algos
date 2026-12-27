"""Ejercicio 10. Ordenar con pocos valores distintos, solo con preguntas a_i < a_j."""
import math
import random
import sys
from pathlib import Path


class Contado:
    """Un valor que solo se puede comparar con <, y que cuenta esas preguntas."""
    comparaciones = 0

    def __init__(self, v):
        self.v = v

    def __lt__(self, otro):
        Contado.comparaciones += 1
        return self.v < otro.v


def ordenar(A):
    """Un grupo por valor distinto, con los grupos en orden creciente. Cada elemento
    busca el suyo con búsqueda binaria. No conoce los valores ni cuántos hay."""
    grupos = []
    for x in A:
        lo, hi = 0, len(grupos)
        while lo < hi:                           # primer grupo que no es menor que x
            mid = (lo + hi) // 2
            if grupos[mid][0] < x:
                lo = mid + 1
            else:
                hi = mid
        if lo < len(grupos) and not x < grupos[lo][0]:
            grupos[lo].append(x)                 # ni menor ni mayor: es igual
        else:
            grupos.insert(lo, [x])
    return [x for g in grupos for x in g]


class _Grupo:
    """Nodo AVL con todos los elementos que tienen la misma clave."""
    def __init__(self, x):
        self.elementos = [x]
        self.izq = self.der = None
        self.altura = 1


def _altura(t):
    return t.altura if t is not None else 0


def _actualizar(t):
    t.altura = 1 + max(_altura(t.izq), _altura(t.der))


def _rotar_derecha(t):
    u = t.izq
    t.izq, u.der = u.der, t
    _actualizar(t)
    _actualizar(u)
    return u


def _rotar_izquierda(t):
    u = t.der
    t.der, u.izq = u.izq, t
    _actualizar(t)
    _actualizar(u)
    return u


def _agregar(t, x):
    if t is None:
        return _Grupo(x)
    if x < t.elementos[0]:
        t.izq = _agregar(t.izq, x)
    elif t.elementos[0] < x:
        t.der = _agregar(t.der, x)
    else:
        t.elementos.append(x)
        return t
    _actualizar(t)
    balance = _altura(t.izq) - _altura(t.der)
    if balance > 1:
        if _altura(t.izq.der) > _altura(t.izq.izq):
            t.izq = _rotar_izquierda(t.izq)
        return _rotar_derecha(t)
    if balance < -1:
        if _altura(t.der.izq) > _altura(t.der.der):
            t.der = _rotar_derecha(t.der)
        return _rotar_izquierda(t)
    return t


def ordenar_avl(A):
    """Variante O(n log(k+1)) también en tiempo RAM. Solo compara con <."""
    raiz = None
    for x in A:
        raiz = _agregar(raiz, x)
    salida = []

    def recorrer(t):
        if t is not None:
            recorrer(t.izq)
            salida.extend(t.elementos)
            recorrer(t.der)

    recorrer(raiz)
    return salida


def medir(n, k, repeticiones=5):
    peor = 0
    for _ in range(repeticiones):
        valores = random.sample(range(10 * n), k)
        V = [v for v in valores for _ in range(n // k)]
        random.shuffle(V)
        Contado.comparaciones = 0
        S = ordenar([Contado(v) for v in V])
        c = Contado.comparaciones
        assert [x.v for x in S] == sorted(V)
        # Medición y gráfica corresponden a la lista. Verificamos además el AVL.
        assert [x.v for x in ordenar_avl([Contado(v) for v in V])] == sorted(V)
        peor = max(peor, c)
    return peor


def figura(n, filas):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ks = [f[0] for f in filas]
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(ks, [f[1] / n for f in filas], "o-", color="#4878a8", label="medido")
    ax.plot(ks, [max(f[2], 0) / n for f in filas], "s--", color="#c0392b",
            label="cota del enunciado (0 si es negativa)")
    ax.set_xscale("log", base=2)
    ax.set_xlabel("k, valores distintos")
    ax.set_ylabel("comparaciones por elemento")
    ax.legend(frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(Path(__file__).resolve().parent.parent / "figuras/ejercicio-10.png", dpi=150)


if __name__ == "__main__":
    random.seed(10)
    n, filas = 4096, []
    print(f"n = {n}, n log2 n = {n * math.log2(n):.0f}")
    print(f"{'k':>6}{'medido':>9}{'cota del enunciado':>20}{'medido/n':>10}{'log2 k':>8}")
    for k in [2, 4, 16, 64, 256, 1024, 4096]:
        c, cota = medir(n, k), n * math.log2(k) - 1.443 * n
        filas.append((k, c, cota))
        print(f"{k:>6}{c:>9}{cota:>20.0f}{c / n:>10.2f}{math.log2(k):>8.0f}")
    if "--figuras" in sys.argv:
        figura(n, filas)
