"""Ejercicio 2. El torneo, paso a paso: rondas, comparaciones y pruebas."""
import math
import random


def torneo(A):
    """Devuelve (máximo, segundo, rondas, comparaciones fase 1, comparaciones fase 2).
    Cada jugador lleva la lista de los rivales a los que venció."""
    jugadores, rondas, fase1 = [(x, []) for x in A], [], 0
    while len(jugadores) > 1:
        siguiente, partidos = [], []
        for i in range(0, len(jugadores) - 1, 2):
            (a, va), (b, vb) = jugadores[i], jugadores[i + 1]
            fase1 += 1
            partidos.append((a, b))
            siguiente.append((a, va + [b]) if a > b else (b, vb + [a]))
        if len(jugadores) % 2:
            siguiente.append(jugadores[-1])      # pasa de ronda sin jugar
        jugadores = siguiente
        rondas.append((partidos, list(jugadores)))
    maximo, vencidos = jugadores[0]
    segundo, fase2 = vencidos[0], 0
    for c in vencidos[1:]:
        fase2 += 1
        if c > segundo:
            segundo = c
    return maximo, segundo, rondas, fase1, fase2


def mi_invariante(vivos, A):
    """Reconstruye por bloques los ganadores y sus rivales directos (claves distintas)."""
    if not 1 <= len(vivos) <= len(A):
        return False
    ancho = 1
    while (len(A) + ancho - 1) // ancho > len(vivos):
        ancho *= 2
    bloques = [A[i:i + ancho] for i in range(0, len(A), ancho)]
    if len(bloques) != len(vivos):
        return False
    for bloque, (x, rivales) in zip(bloques, vivos):
        if x != max(bloque):
            return False
        # El otro medio bloque de cada nivel da un rival, salvo pase libre.
        pos, paso, esperados = bloque.index(x), 1, []
        while paso < ancho:
            inicio = ((pos // paso) ^ 1) * paso
            otro = bloque[inicio:inicio + paso]
            if otro:
                esperados.append(max(otro))
            paso *= 2
        if esperados != rivales:
            return False
    return True


def formula(n):
    return n + math.ceil(math.log2(n)) - 2


def traza(A):
    maximo, segundo, rondas, f1, f2 = torneo(A)
    print("entrada:", A)
    for i, (partidos, vivos) in enumerate(rondas, 1):
        print(f"ronda {i}: " + ", ".join(f"{a}-{b}" for a, b in partidos)
              + f"   (comparaciones: {len(partidos)})")
        for x, v in vivos:
            print(f"    sigue {x}, venció a {v}")
    print(f"máximo {maximo}, sus rivales directos {rondas[-1][1][0][1]}, segundo {segundo}")
    print(f"fase 1: {f1}, fase 2: {f2}, total: {f1 + f2}; fórmula: {formula(len(A))}")


def pruebas():
    random.seed(2)
    vigilado = 0
    print(f"\n{'n':>5}{'peor medido':>13}{'fórmula':>9}")
    for n in [2, 3, 5, 8, 13, 64, 100, 1000]:
        peor = 0
        for _ in range(500):
            A = random.sample(range(10 * n), n)
            maximo, segundo, rondas, f1, f2 = torneo(A)
            assert [segundo, maximo] == sorted(A)[-2:]
            assert f1 == n - 1 and f1 + f2 <= formula(n)
            peor = max(peor, f1 + f2)
            if n <= 13:
                for _, vivos in rondas:
                    r = mi_invariante(vivos, A)
                    assert r is True, f"falla el invariante: {vivos}, A = {A}"
                    vigilado += r is True
        print(f"{n:>5}{peor:>13}{formula(n):>9}")
    print(f"invariante: se cumple en {vigilado} rondas")


if __name__ == "__main__":
    traza([31, 8, 57, 22, 40, 13, 65, 9])
    pruebas()
