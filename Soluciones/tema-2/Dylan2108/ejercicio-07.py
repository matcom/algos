def estrella(k):
    """Pesos goloso y óptimo con centro de peso 3 y k hojas de peso 2."""
    centro = 3
    tom_hoja, no_hoja = 2, 0
    # El centro es el máximo único y al elegirlo se borran todas las hojas.
    goloso = centro
    tom = centro + k * no_hoja
    no = k * max(tom_hoja, no_hoja)
    return goloso, max(tom, no)


if __name__ == "__main__":
    assert estrella(1) == (3, 3)
    assert estrella(2) == (3, 4)
    print("hojas  goloso  óptimo  goloso/óptimo")
    for k in (2, 10, 100, 1000):
        goloso, optimo = estrella(k)
        assert (goloso, optimo) == (3, 2 * k)
        print(f"{k:5}  {goloso:6}  {optimo:6}  {goloso / optimo:.4f}")
