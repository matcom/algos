from bisect import bisect_right
from itertools import combinations
from random import Random


def valor(intervalos):
    """Peso máximo de intervalos compatibles (inicio, fin, peso), con inicio < fin."""
    ordenados = sorted(intervalos, key=lambda intervalo: intervalo[1])
    fines = [f for _, f, _ in ordenados]
    dp = [0]
    for i, (s, _, w) in enumerate(ordenados):
        p = bisect_right(fines, s, 0, i)
        dp.append(max(dp[i], w + dp[p]))
    return dp[-1]


def exhaustivo(intervalos):
    return max(
        sum(w for _, _, w in grupo)
        for k in range(len(intervalos) + 1)
        for grupo in combinations(intervalos, k)
        if all(f <= t or g <= s
               for (s, f, _), (t, g, _) in combinations(grupo, 2))
    )


if __name__ == "__main__":
    assert valor([(0,1,2),(1,2,2),(0,2,3)]) == 4
    for caso in ([(0, 1, 2), (1, 2, 2), (0, 2, 3)], [(0, 1, 1), (0, 2, 5)]):
        assert valor(caso) == exhaustivo(caso)
        print(caso, "óptimo:", valor(caso))

    azar = Random(4)
    for n in range(9):
        for _ in range(50):
            caso = []
            for _ in range(n):
                s, f = sorted(azar.sample(range(7), 2))
                caso.append((s, f, azar.randrange(10)))
            assert valor(caso) == exhaustivo(caso), caso
    print("450 casos coinciden con la enumeración de subconjuntos.")
