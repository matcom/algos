"""
Imprime las tablas que cita ejercicio-06.md.   python3 ej06_experimentos.py

1. Costo de cada algoritmo sobre la instancia adversaria N0.
2. Costo de la escalera sobre pruebas al azar (promedio y máximo).
3. Qué fracción de pruebas al azar detecta cada error plantado, contra el adversario.
"""

import random

from ej06_busqueda import (
    Matriz, adversario, binaria_por_filas, caso_aleatorio, escalera, escalera_con_presupuesto,
    escalera_descarta_mal, escalera_esquina_superior_izquierda, fuerza_bruta,
    matriz_adversaria, x_adversario,
)


def costo_sobre_n0(algoritmo, n):
    M = Matriz(matriz_adversaria(n), x_adversario(n))
    algoritmo(M)
    return M.costo


def tabla_costos():
    print("1. comparaciones sobre la instancia adversaria N0 (respuesta correcta: no)")
    print(f"{'n':>6} {'fuerza bruta':>13} {'binaria/filas':>14} {'escalera':>9} {'2n-1':>6}")
    for n in [2, 4, 8, 16, 32, 64, 128, 256]:
        print(f"{n:>6} {costo_sobre_n0(fuerza_bruta, n):>13} {costo_sobre_n0(binaria_por_filas, n):>14} "
              f"{costo_sobre_n0(escalera, n):>9} {2 * n - 1:>6}")
    print()


def tabla_azar(pruebas=3000):
    print(f"2. escalera sobre {pruebas} pruebas al azar (x está con prob. 1/2)")
    print(f"{'n':>6} {'promedio':>9} {'máximo':>7} {'2n-1':>6}")
    for n in [5, 10, 20, 40]:
        rng = random.Random(n)
        costos = []
        for _ in range(pruebas):
            A, x = caso_aleatorio(n, rng)
            M = Matriz(A, x)
            escalera(M)
            costos.append(M.costo)
        print(f"{n:>6} {sum(costos) / pruebas:>9.2f} {max(costos):>7} {2 * n - 1:>6}")
    print()


def tabla_errores(pruebas=3000):
    print(f"3. % de {pruebas} pruebas al azar en que cada variante se equivoca  /  ¿lo encuentra el adversario?")
    cabecera = f"{'n':>4} | " + " | ".join(f"{t:>22}" for t in
                ["presupuesto 2n-2", "presupuesto n", "descarta mal", "esquina sup. izq."])
    print(cabecera)
    for n in [5, 10, 20, 40]:
        filas = []
        for alg in [escalera_con_presupuesto(2 * n - 2), escalera_con_presupuesto(n),
                    escalera_descarta_mal, escalera_esquina_superior_izquierda]:
            rng = random.Random(n)
            malos = 0
            for _ in range(pruebas):
                A, x = caso_aleatorio(n, rng)
                M = Matriz(A, x)
                if alg(M) != M.contiene_x():
                    malos += 1
            adv = "sí" if adversario(alg, n)[0] == "contraejemplo" else "no"
            filas.append(f"{100 * malos / pruebas:>13.2f} %  /  {adv:>2}")
        print(f"{n:>4} | " + " | ".join(filas))
    print()


if __name__ == "__main__":
    tabla_costos()
    tabla_azar()
    tabla_errores()
