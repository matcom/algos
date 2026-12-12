"""Ejercicio 10: par más cercano en una dimensión.

* por_ordenamiento(X): ordenar y mirar vecinos. Theta(n log n) comparaciones; es un
  árbol de decisión algebraico (solo prueba signos de x_i - x_j y de diferencias).
* distincion_por_par_cercano(X): la reducción desde distinción de elementos.
* rejilla(X, rng): el algoritmo incremental aleatorio con celdas de lado delta, parte
  entera y tabla hash (dict). O(n) esperado en la RAM con parte entera y hashing.

Comprueba contra fuerza bruta, cuenta operaciones y reconstrucciones, y compara las
reconstrucciones medidas con la cota 2 H_n del análisis hacia atrás.

Uso:  python3 ej10_par_cercano.py
"""
import math
import random


def fuerza_bruta(X):
    return min(abs(a - b) for i, a in enumerate(X) for b in X[i + 1:])


def por_ordenamiento(X):
    Y = sorted(X)
    return min(b - a for a, b in zip(Y, Y[1:]))


def distincion_por_par_cercano(X, par_cercano=por_ordenamiento):
    """Distinción de elementos usando cualquier algoritmo de par más cercano:
    la entrada se pasa tal cual y se hace una prueba de signo al final."""
    return par_cercano(X) != 0


class Cuenta:
    def __init__(self):
        self.consultas = 0          # accesos a la tabla hash al consultar vecinos
        self.reconstrucciones = 0
        self.reinserciones = 0      # puntos insertados durante reconstrucciones


def rejilla(X, rng, cuenta=None):
    """Par más cercano en 1D en O(n) esperado. Devuelve la distancia mínima."""
    cuenta = cuenta or Cuenta()
    P = list(X)
    rng.shuffle(P)
    if len(P) < 2:
        raise ValueError("hacen falta dos puntos")
    delta = abs(P[0] - P[1])
    if delta == 0:
        return 0
    celda = lambda x, d: math.floor(x / d)
    tabla = {celda(P[0], delta): P[0], celda(P[1], delta): P[1]}
    for i in range(2, len(P)):
        x = P[i]
        c = celda(x, delta)
        mejor = delta
        for k in (c - 1, c, c + 1):          # todo punto a distancia < delta está aquí
            cuenta.consultas += 1
            q = tabla.get(k)
            if q is not None and abs(x - q) < mejor:
                mejor = abs(x - q)
        if mejor == 0:
            return 0
        if mejor < delta:                    # delta cambia: reconstruir con el nuevo lado
            delta = mejor
            cuenta.reconstrucciones += 1
            cuenta.reinserciones += i + 1
            tabla = {}
            for q in P[:i + 1]:
                k = celda(q, delta)
                assert k not in tabla        # invariante: a lo sumo un punto por celda
                tabla[k] = q
        else:
            assert c not in tabla            # invariante: a lo sumo un punto por celda
            tabla[c] = x
    return delta


def armonico(n):
    return sum(1 / k for k in range(1, n + 1))


def probar(rng):
    for _ in range(3000):
        n = rng.randint(2, 40)
        tipo = rng.choice(["enteros chicos", "reales", "con repetidos", "negativos"])
        if tipo == "enteros chicos":
            X = [rng.randint(0, 3 * n) for _ in range(n)]
        elif tipo == "reales":
            X = [rng.uniform(0, 1) for _ in range(n)]
        elif tipo == "con repetidos":
            X = [rng.choice([1.5, 2.25, 7.0, -3.0]) for _ in range(n)]
        else:
            X = [rng.uniform(-100, 100) for _ in range(n)]
        d = fuerza_bruta(X)
        assert por_ordenamiento(X) == d
        assert rejilla(X, rng) == d
        assert distincion_por_par_cercano(X) == (len(set(X)) == len(X))
        assert distincion_por_par_cercano(X, lambda Y: rejilla(Y, rng)) == (len(set(X)) == len(X))


def medir(n, repeticiones, rng):
    rec = rein = cons = 0
    for _ in range(repeticiones):
        X = rng.sample(range(10 ** 12), n)
        c = Cuenta()
        rejilla(X, rng, c)
        rec += c.reconstrucciones
        rein += c.reinserciones
        cons += c.consultas
    return rec / repeticiones, rein / repeticiones, cons / repeticiones


if __name__ == "__main__":
    rng = random.Random(10)
    probar(rng)
    print("pruebas: todas pasan (3000 entradas contra fuerza bruta, con repetidos y negativos)\n")
    print(f"{'n':>8} {'reconstrucciones':>17} {'2 H_n':>7} {'reinserciones / n':>18} "
          f"{'cota 2':>7} {'trabajo total / n':>18}")
    for n, rep in [(10, 20000), (100, 5000), (1000, 1000), (10 ** 4, 200), (10 ** 5, 100)]:
        rec, rein, cons = medir(n, rep, rng)
        print(f"{n:>8} {rec:>17.2f} {2 * armonico(n):>7.2f} {rein / n:>18.3f} {2:>7} "
              f"{(rein + cons + n) / n:>18.3f}")
