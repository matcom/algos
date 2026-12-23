"""Funciones de la conferencia (copiadas tal cual) para reutilizarlas en las comprobaciones."""
import math, random, sys
sys.setrecursionlimit(20_000)

def quicksort(A, pivote, cuenta, registro=None):
    if len(A) <= 1:
        return list(A)
    x = pivote(A)
    cuenta[0] += len(A) - 1
    if registro is not None:
        registro.append((x, list(A)))
    menores = [a for a in A if a < x]
    iguales = [a for a in A if a == x]
    mayores = [a for a in A if a > x]
    return (quicksort(menores, pivote, cuenta, registro) + iguales
            + quicksort(mayores, pivote, cuenta, registro))

def comparaciones(A, pivote):
    cuenta = [0]
    assert quicksort(A, pivote, cuenta) == sorted(A)
    return cuenta[0]

primero = lambda A: A[0]
medio = lambda A: A[len(A) // 2]
al_azar = random.choice

def quickselect(A, k, cuenta):
    while True:
        x = random.choice(A)
        cuenta[0] += len(A) - 1
        menores = [a for a in A if a < x]
        iguales = sum(1 for a in A if a == x)
        if k < len(menores):
            A = menores
        elif k < len(menores) + iguales:
            return x
        else:
            k -= len(menores) + iguales
            A = [a for a in A if a > x]
