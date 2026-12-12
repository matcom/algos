"""Ejercicio 3: una pila con `minimo` en O(1) en el peor caso.

* `PilaMinimo`: cada nodo guarda su valor y el mínimo de él hacia abajo.
* `PilaMinimoCompacta`: una pila auxiliar guarda solo los "récords" (los valores
  que, al apilarse, eran <= que todo lo de abajo).
* `PilaMinimoConError`: la compacta con < en vez de <= (error plantado).

Las pilas están hechas con nodos enlazados, para que cada operación sea O(1) en
el peor caso (con un arreglo dinámico, apilar sería O(1) solo amortizado).

Uso:  python3 ej03_pila_minimo.py
"""
import random


class Nodo:
    __slots__ = ("valor", "minimo", "abajo")

    def __init__(self, valor, minimo, abajo):
        self.valor, self.minimo, self.abajo = valor, minimo, abajo


class PilaMinimo:
    def __init__(self):
        self.tope, self.n = None, 0

    def apilar(self, x):
        m = x if self.tope is None or x < self.tope.minimo else self.tope.minimo
        self.tope = Nodo(x, m, self.tope)
        self.n += 1

    def desapilar(self):
        if self.tope is None:
            raise IndexError("pila vacía")
        x, self.tope = self.tope.valor, self.tope.abajo
        self.n -= 1
        return x

    def minimo(self):
        if self.tope is None:
            raise IndexError("pila vacía")
        return self.tope.minimo

    def valores(self):
        """De abajo hacia arriba (solo para pruebas y figuras)."""
        r, p = [], self.tope
        while p:
            r.append((p.valor, p.minimo))
            p = p.abajo
        return r[::-1]


class PilaSimple:
    """Pila enlazada sin nada más."""

    def __init__(self):
        self.tope = None

    def apilar(self, x):
        self.tope = Nodo(x, None, self.tope)

    def desapilar(self):
        x, self.tope = self.tope.valor, self.tope.abajo
        return x

    def mirar(self):
        return self.tope.valor

    def vacia(self):
        return self.tope is None

    def lista(self):
        r, p = [], self.tope
        while p:
            r.append(p.valor)
            p = p.abajo
        return r[::-1]


class PilaMinimoCompacta:
    estricto = False                        # la versión correcta usa <=

    def __init__(self):
        self.P, self.M = PilaSimple(), PilaSimple()

    def apilar(self, x):
        self.P.apilar(x)
        if self.M.vacia() or (x < self.M.mirar() if self.estricto else x <= self.M.mirar()):
            self.M.apilar(x)

    def desapilar(self):
        if self.P.vacia():
            raise IndexError("pila vacía")
        x = self.P.desapilar()
        if not self.M.vacia() and x == self.M.mirar():
            self.M.desapilar()
        return x

    def minimo(self):
        if self.M.vacia():
            raise IndexError("pila vacía" if self.P.vacia() else "pila de mínimos vacía")
        return self.M.mirar()


class PilaMinimoConError(PilaMinimoCompacta):
    estricto = True                         # error plantado: < en vez de <=


# ----------------------------------------------------------------------------
# Invariantes
# ----------------------------------------------------------------------------

def invariante_pares(pila):
    """Cada nodo guarda el mínimo de su valor y de todo lo que tiene debajo."""
    vals = pila.valores()
    for k, (v, m) in enumerate(vals):
        assert m == min(x for x, _ in vals[:k + 1])


def invariante_records(pila):
    """M es exactamente la subsecuencia de récords de P."""
    P = pila.P.lista()
    records, actual = [], None
    for x in P:
        if actual is None or x <= actual:
            records.append(x)
            actual = x
    assert pila.M.lista() == records


# ----------------------------------------------------------------------------
# Pruebas contra un oráculo
# ----------------------------------------------------------------------------

def secuencia(m, generador, rng):
    """Operaciones al azar: ('a', x), ('d',) o ('m',)."""
    ops, tam = [], 0
    for _ in range(m):
        r = rng.random()
        if tam == 0 or r < 0.45:
            ops.append(("a", generador(rng)))
            tam += 1
        elif r < 0.75:
            ops.append(("d",))
            tam -= 1
        else:
            ops.append(("m",))
    return ops


def ejecutar(clase, ops, vigilar=None):
    """Corre las operaciones contra la pila y contra una lista. Devuelve True si
    todas las respuestas coinciden."""
    pila, oraculo = clase(), []
    for op in ops:
        try:
            if op[0] == "a":
                pila.apilar(op[1]); oraculo.append(op[1])
            elif op[0] == "d":
                if pila.desapilar() != oraculo.pop():
                    return False
            elif pila.minimo() != min(oraculo):
                return False
        except IndexError:
            return False
        if vigilar:
            vigilar(pila)
    return True


GENERADORES = {
    "valores distintos (0..10⁹)": lambda rng: rng.randrange(10**9),
    "alfabeto de 10 valores": lambda rng: rng.randrange(10),
    "alfabeto de 3 valores": lambda rng: rng.randrange(3),
}


def tasa_de_fallos(clase, generador, pruebas=2000, m=30, semilla=0):
    rng = random.Random(semilla)
    fallos = sum(not ejecutar(clase, secuencia(m, generador, rng)) for _ in range(pruebas))
    return fallos / pruebas


if __name__ == "__main__":
    rng = random.Random(1)
    for nombre, gen in GENERADORES.items():
        for _ in range(500):
            ops = secuencia(rng.randint(1, 60), gen, rng)
            assert ejecutar(PilaMinimo, ops, invariante_pares)
            assert ejecutar(PilaMinimoCompacta, ops, invariante_records)
    # Casos a mano
    p = PilaMinimo()
    for x in [5, 3, 7, 3, 2, 8]:
        p.apilar(x)
    assert p.valores() == [(5, 5), (3, 3), (7, 3), (3, 3), (2, 2), (8, 2)]
    assert [p.minimo() for _ in range(1)] == [2]
    resp = []
    while p.n:
        resp.append((p.minimo(), p.desapilar()))
    assert resp == [(2, 8), (2, 2), (3, 3), (3, 7), (3, 3), (5, 5)]
    print("pruebas: todas pasan (1500 secuencias por versión, invariantes vigilados)\n")

    print("Traza: apilar 5, 3, 7, 3, 2, 8 y desapilar hasta vaciar")
    p, q = PilaMinimo(), PilaMinimoCompacta()
    for x in [5, 3, 7, 3, 2, 8]:
        p.apilar(x); q.apilar(x)
        print(f"  apilar {x}:  pares {p.valores()}   M = {q.M.lista()}   mínimo {p.minimo()}")
    while p.n:
        x = p.desapilar(); q.desapilar()
        m = p.minimo() if p.n else "-"
        print(f"  desapilar {x}:  pares {p.valores()}   M = {q.M.lista()}   mínimo {m}")
    print()

    print("Error plantado (< en vez de <=): fracción de secuencias de 30 operaciones que lo atrapan")
    print(f"{'generador':>30} {'correcta':>9} {'con error':>10}")
    for nombre, gen in GENERADORES.items():
        print(f"{nombre:>30} {100 * tasa_de_fallos(PilaMinimoCompacta, gen):>8.1f}% "
              f"{100 * tasa_de_fallos(PilaMinimoConError, gen):>9.1f}%")
    print()
    e = PilaMinimoConError()
    for x in [3, 3]:
        e.apilar(x)
    e.desapilar()
    try:
        print("contraejemplo mínimo: apilar 3, apilar 3, desapilar, minimo ->", e.minimo())
    except IndexError as err:
        print(f"contraejemplo mínimo: apilar 3, apilar 3, desapilar, minimo -> error ({err})")
