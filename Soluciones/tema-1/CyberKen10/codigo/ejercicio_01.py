"""Ejercicio 1. La cola, paso a paso: traza y pruebas de la cola con dos pilas."""
import random
from collections import deque


class Cola:
    """Cola con dos pilas. Cada operación devuelve cuántos push y pop hizo.
    El tope de cada pila es el final de la lista."""

    def __init__(self):
        self.entrada, self.salida = [], []

    def encolar(self, x):
        self.entrada.append(x)
        return 1

    def desencolar(self):
        costo = 0
        if not self.salida:                      # mudanza
            while self.entrada:
                self.salida.append(self.entrada.pop())
                costo += 2
        return self.salida.pop(), costo + 1

    def potencial(self):                         # el del capítulo 4, §2
        return 2 * len(self.entrada)


def mi_invariante(entrada, salida, cola):
    """La salida va de tope a base, seguida de la entrada de base a tope."""
    return salida[::-1] + entrada == list(cola)


SECUENCIA = [("E", 1), ("E", 2), ("E", 3), ("D",), ("E", 4), ("E", 5),
             ("D",), ("D",), ("D",), ("E", 6), ("D",)]


def traza():
    q, total = Cola(), 0
    print(f"{'operación':<16}{'entrada':<13}{'salida':<13}{'costo':>6}{'Φ':>4}{'c + ΔΦ':>8}")
    print(f"{'(inicio)':<16}{'[]':<13}{'[]':<13}{'':>6}{0:>4}")
    for op in SECUENCIA:
        antes = q.potencial()
        if op[0] == "E":
            costo, nombre = q.encolar(op[1]), f"encolar {op[1]}"
        else:
            x, costo = q.desencolar()
            nombre = f"desencolar → {x}"
        total += costo
        print(f"{nombre:<16}{str(q.entrada):<13}{str(q.salida):<13}{costo:>6}"
              f"{q.potencial():>4}{costo + q.potencial() - antes:>8}")
        assert costo + q.potencial() - antes == (3 if op[0] == "E" else 1)
    print(f"costo real total: {total}")


def pruebas(m=100_000):
    random.seed(1)
    q, oraculo, vigilado = Cola(), deque(), 0
    for i in range(m):
        if not oraculo or random.random() < 0.5:
            q.encolar(i)
            oraculo.append(i)
        else:
            assert q.desencolar()[0] == oraculo.popleft()
        r = mi_invariante(q.entrada, q.salida, oraculo)
        assert r, f"falla el invariante: {q.entrada} {q.salida}"
        vigilado += 1
    print(f"{m} operaciones al azar: mismos resultados que collections.deque")
    print(f"invariante: se cumple en {vigilado} estados")


if __name__ == "__main__":
    traza()
    pruebas()
