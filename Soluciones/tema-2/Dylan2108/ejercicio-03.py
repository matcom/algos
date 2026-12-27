"""Cola del número de intentos con monedas justas independientes."""

from fractions import Fraction
from itertools import product


def intentos(resultados):
    for numero, exito in enumerate(resultados, start=1):
        if exito:
            return numero
    raise ValueError("La secuencia terminó sin éxito")


if __name__ == "__main__":
    assert intentos(iter([False, False, True])) == 3
    for k in range(7):
        # Un éxito adicional permite contar incluso cuando fallan los k primeros.
        fallos = sum(intentos((*serie, True)) > k
                     for serie in product((False, True), repeat=k))
        cola = Fraction(fallos, 2**k)
        assert cola == Fraction(1, 2)**k
        print(f"k={k}: P(N > k) = {cola}")
