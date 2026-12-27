"""Tareas unitarias en máquinas iguales (capítulos 10 y 13)."""

from collections import deque
from itertools import permutations
from random import Random


def conteo(plazos, m):
    k = len(plazos)
    frecuencia = [0] * (k + 1)
    for d in plazos:
        frecuencia[min(d, k)] += 1
    total = 0
    for t in range(1, k + 1):
        total += frecuencia[t]
        if total > m * t:
            return False
    return True


def emparejable(plazos, m):
    """Hopcroft-Karp. El índice k representa el extremo libre de un camino."""
    k = len(plazos)
    vecinos = [range(m * min(d, k)) for d in plazos]
    pareja = [k] * (m * k)
    libres = list(range(k))
    infinito = k + 1

    def aumentar(i):
        if i == k:
            return True
        for turno in vecinos[i]:
            j = pareja[turno]
            if nivel[j] == nivel[i] + 1 and aumentar(j):
                pareja[turno] = i
                return True
        nivel[i] = infinito
        return False

    while libres:
        nivel = [infinito] * (k + 1)
        cola = deque(libres)
        for i in libres:
            nivel[i] = 0
        while cola:
            i = cola.popleft()
            if nivel[i] >= nivel[k]:
                continue
            for turno in vecinos[i]:
                j = pareja[turno]
                if nivel[j] == infinito:
                    nivel[j] = nivel[i] + 1
                    if j != k:
                        cola.append(j)
        if nivel[k] == infinito:
            return False
        libres = [i for i in libres if not aumentar(i)]
    return True


def goloso(tareas, m, oraculo):
    aceptados = []
    pago = 0
    for d, w in sorted(tareas, key=lambda tarea: tarea[1], reverse=True):
        if oraculo(aceptados + [d], m):
            aceptados.append(d)
        else:
            pago += w
    return pago


def enumerar(tareas, m):
    return min(sum(w for p, (d, w) in enumerate(orden) if p // m + 1 > d)
               for orden in permutations(tareas))


def comprobar():
    assert conteo([1, 1, 10**6], 2) and not conteo([1, 1, 1], 2)
    for plazos in ([], [1, 1, 10**6], [1, 1, 1], [2, 2, 2, 2, 2], [2, 2, 1]):
        assert conteo(plazos, 2) == emparejable(plazos, 2)

    tareas = [(1, 8), (1, 5), (1, 3), (10**6, 2)]
    for oraculo in (conteo, emparejable):
        assert goloso(tareas, 2, oraculo) == enumerar(tareas, 2) == 3
    print("Ejemplo: penalización mínima 3")

    rng = Random(10)
    for _ in range(200):
        n = rng.randint(1, 7)
        m = rng.randint(1, 4)
        tareas = [(rng.randint(1, n), rng.randint(0, 10)) for _ in range(n)]
        plazos = [d for d, _ in tareas]
        assert conteo(plazos, m) == emparejable(plazos, m)
        optimo = enumerar(tareas, m)
        for oraculo in (conteo, emparejable):
            assert goloso(tareas, m, oraculo) == optimo
    print("200 casos aleatorios: ambos oráculos coinciden y el goloso alcanza el óptimo")


if __name__ == "__main__":
    comprobar()
