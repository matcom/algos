"""Aislamiento mínimo con margen: ¿cuántos cortes de una sola característica hacen falta
para separar una ventana x de todas las ventanas normales, por al menos delta?

Compara el óptimo (fuerza bruta) con el goloso. Los datos son sintéticos, no de
radiofrecuencia: sirven para probar el código, no para sacar conclusiones del proyecto."""
import random
from itertools import combinations


def cortes_utiles(x, normales, delta):
    """Por cada característica j y cada lado, qué ventanas normales quedan separadas de
    x por al menos delta. Son a lo sumo 2d conjuntos."""
    familia = {}
    for j in range(len(x)):
        familia[j, "<"] = frozenset(i for i, p in enumerate(normales)
                                    if x[j] - p[j] >= delta and p[j] != x[j])
        familia[j, ">"] = frozenset(i for i, p in enumerate(normales)
                                    if p[j] - x[j] >= delta and p[j] != x[j])
    return {c: s for c, s in familia.items() if s}


def optimo(x, normales, delta):
    familia, todas = cortes_utiles(x, normales, delta), frozenset(range(len(normales)))
    if frozenset().union(*familia.values()) != todas:
        return None                              # alguna ventana normal está demasiado cerca
    for k in range(len(familia) + 1):
        for eleccion in combinations(familia, k):
            if frozenset().union(*(familia[c] for c in eleccion)) == todas:
                return list(eleccion)


def goloso(x, normales, delta):
    familia, faltan, eleccion = cortes_utiles(x, normales, delta), set(range(len(normales))), []
    while faltan:
        c = max(familia, key=lambda c: len(familia[c] & faltan), default=None)
        if c is None or not familia[c] & faltan:
            return None
        eleccion.append(c)
        faltan -= familia[c]
    return eleccion


def ventana(d, desplazadas=0, cuanto=0.0):
    v = [random.gauss(0, 1) for _ in range(d)]
    for j in random.sample(range(d), desplazadas):
        v[j] += random.choice([-1, 1]) * cuanto
    return v


TIPOS = [("normal", 0, 0), ("1 rasgo, débil", 1, 2.0),
         ("3 rasgos, débil", 3, 2.0), ("1 rasgo, fuerte", 1, 5.0)]

if __name__ == "__main__":
    random.seed(0)
    d, n, casos = 10, 150, 60
    print(f"{n} ventanas normales, {d} características, {casos} ventanas x por fila")
    print(f"{'δ':>4}  {'ventana x':<17}{'aislables':>10}{'óptimo':>8}{'goloso':>8}{'goloso peor':>13}{'peor razón':>12}")
    for delta in [0, 1.0, 1.5]:
        for nombre, k, cuanto in TIPOS:
            pares = []
            for _ in range(casos):
                normales = [ventana(d) for _ in range(n)]
                x = ventana(d, k, cuanto)
                o, g = optimo(x, normales, delta), goloso(x, normales, delta)
                assert (o is None) == (g is None)
                if o is not None:
                    pares.append((len(o), len(g)))
            if not pares:
                print(f"{delta:>4}  {nombre:<17}{0:>7}/{casos}")
                continue
            m = len(pares)
            print(f"{delta:>4}  {nombre:<17}{m:>7}/{casos}{sum(o for o, _ in pares) / m:>8.2f}"
                  f"{sum(g for _, g in pares) / m:>8.2f}{sum(g > o for o, g in pares):>10}/{m}"
                  f"{max(g / o for o, g in pares):>12.2f}")
