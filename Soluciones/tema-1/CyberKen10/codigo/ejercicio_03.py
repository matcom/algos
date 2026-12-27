"""Ejercicio 3. Pila con mínimo: implementación y pruebas."""
import random


class PilaMin:
    """Cada celda guarda (valor, mínimo de la pila hasta esa celda)."""

    def __init__(self):
        self.tope = None

    def apilar(self, x):
        m = x if self.tope is None or x < self.tope[1] else self.tope[1]
        self.tope = (x, m, self.tope)

    def desapilar(self):
        if self.tope is None:
            raise IndexError("pila vacía")
        x, _, self.tope = self.tope
        return x

    def minimo(self):
        if self.tope is None:
            raise IndexError("pila vacía")
        return self.tope[1]

    @property
    def celdas(self):
        """Vista de base a tope en tiempo lineal, solo para la verificación."""
        nodo, pares = self.tope, []
        while nodo is not None:
            x, m, nodo = nodo
            pares.append((x, m))
        pares.reverse()
        return pares


def mi_invariante(celdas):
    """Compara cada mínimo almacenado con el del prefijo que acaba en esa celda."""
    for i, (x, guardado) in enumerate(celdas):
        minimo = x if i == 0 or x < minimo else minimo
        if guardado != minimo:
            return False
    return True


class Contado:
    """Un valor que cuenta sus comparaciones."""
    comparaciones = 0

    def __init__(self, v):
        self.v = v

    def __lt__(self, otro):
        Contado.comparaciones += 1
        return self.v < otro.v


def pruebas(m=60_000):
    random.seed(3)
    vigilado = 0
    for nombre, valores in [("valores distintos", 10**9), ("muchos repetidos", 4)]:
        p, oraculo = PilaMin(), []
        peor = {"apilar": 0, "desapilar": 0, "minimo": 0}
        for _ in range(m):
            op = random.choice(["apilar", "apilar", "desapilar", "minimo"])
            if len(oraculo) > 40:
                op = "desapilar"
            if not oraculo:
                op = "apilar"
            Contado.comparaciones = 0
            if op == "apilar":
                x = random.randrange(valores)
                p.apilar(Contado(x))
                oraculo.append(x)
            elif op == "desapilar":
                assert p.desapilar().v == oraculo.pop()
            else:
                assert p.minimo().v == min(oraculo)
            peor[op] = max(peor[op], Contado.comparaciones)
            r = mi_invariante([(a.v, b.v) for a, b in p.celdas])
            assert r is True, "falla el invariante"
            vigilado += r is True
        print(f"{nombre}: {m} operaciones correctas; comparaciones en la peor: "
              + ", ".join(f"{k} {v}" for k, v in peor.items()))
    print(f"invariante: se cumple en {vigilado} estados")


if __name__ == "__main__":
    pruebas()
