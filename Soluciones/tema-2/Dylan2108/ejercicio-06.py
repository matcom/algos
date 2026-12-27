"""Ejercicio 6: tareas con plazos y duraciones variables."""

from itertools import permutations, product


def factible(tareas):
    """Cada tarea es un par (duración, plazo)."""
    fin = 0
    for duracion, plazo in sorted(tareas, key=lambda tarea: tarea[1]):
        fin += duracion
        if fin > plazo:
            return False
    return True


if __name__ == "__main__":
    assert factible([(1, 2), (1, 2)]) and not factible([(2, 2), (1, 2)])

    casos = 0
    tipos = list(product((1, 2), range(1, 5)))
    for n in range(5):
        for tareas in product(tipos, repeat=n):
            posible = any(
                all(sum(t for t, _ in orden[:k]) <= d
                    for k, (_, d) in enumerate(orden, 1))
                for orden in permutations(tareas)
            )
            assert factible(tareas) == posible, tareas
            duracion = tareas[0][0] if tareas else 1
            if all(t == duracion for t, _ in tareas):
                assert factible([(1, d // duracion) for _, d in tareas]) == posible
            casos += 1
    print(f"Oráculo y reducción para duraciones iguales: {casos} casos en total.")

    tareas = {"L": (2, 2), "C1": (1, 2), "C2": (1, 2)}
    pesos = {"L": 3, "C1": 2, "C2": 2}
    elegidas = []
    for i in sorted(tareas, key=pesos.get, reverse=True):
        if factible([tareas[j] for j in elegidas + [i]]):
            elegidas.append(i)
    assert elegidas == ["L"]
    goloso = sum(pesos[i] for i in elegidas)
    cortas = pesos["C1"] + pesos["C2"]
    assert goloso == 3 < cortas == 4
    print(f"Pesos: {pesos}. Goloso: {goloso}. Dos cortas: {cortas}.")
