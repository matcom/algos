from fractions import Fraction


def producto(r):
    return (1 + 2*r + 3*r**2) * (4 + 5*r)


def propuesta(r):
    return 6 + 10*r + 23*r**2 + 15*r**3


def extremo(r):
    return 4 + 15*r + 19*r**2 + 16*r**3


def pasa(r, candidato=propuesta):
    return (candidato(r) - producto(r)) % 17 == 0


def aceptados(candidato):
    return [r for r in range(17) if pasa(r, candidato)]


if __name__ == "__main__":
    cota = Fraction(3, 17)
    rondas = 1
    while cota**rondas >= Fraction(1, 10**6):
        rondas += 1
    error_repetido = Fraction(len(aceptados(propuesta)), 17)

    assert pasa(4) == ((6+10*4+23*16+15*64-57*24)%17 == 0)
    assert (producto(4) % 17, propuesta(4) % 17) == (8, 14)
    assert aceptados(propuesta) == [1, 2]
    assert aceptados(extremo) == [0, 1, 2]
    assert aceptados(lambda r: producto(r) + 17) == list(range(17))
    assert rondas == 8
    assert cota**rondas < Fraction(1, 10**6) <= cota**(rondas - 1)
    assert error_repetido == Fraction(2, 17)

    print("En 4: producto y propuesta:", producto(4), propuesta(4))
    print("Residuos:", producto(4) % 17, propuesta(4) % 17)
    print("Propuesta:", aceptados(propuesta), "Probabilidad:", error_repetido)
    print("Caso extremo:", aceptados(extremo), "Probabilidad:", cota)
    print("Producto + 17:", aceptados(lambda r: producto(r) + 17))
    for k in (rondas - 1, rondas):
        print(f"{k} rondas independientes: cota {float(cota**k):.4g}")
    print("Con el mismo r, el error de la propuesta sigue en", error_repetido)
