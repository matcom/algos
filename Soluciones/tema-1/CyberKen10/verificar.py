"""Pruebas complementarias para las demostraciones. Ejecutar con python verificar.py."""
import sys
from itertools import combinations_with_replacement, product
from math import comb
from pathlib import Path

raiz = Path(__file__).resolve().parent
sys.path.insert(0, str(raiz / "codigo"))
import ejercicio_01 as cola
import ejercicio_02 as torneo
import ejercicio_03 as pila
import ejercicio_04 as contador
import ejercicio_05 as matriz
import ejercicio_06 as mediana
import ejercicio_07 as candidatos
import ejercicio_08 as splay
import ejercicio_09 as mezcla
import ejercicio_10 as grupos
import ejercicio_11 as tutores
import ejercicio_12 as picos


def estructuras():
    q, valores, costo = cola.Cola(), [], 0
    for op in cola.SECUENCIA:
        if op[0] == "E":
            costo += q.encolar(op[1])
        else:
            v, c = q.desencolar()
            valores.append(v)
            costo += c
    assert (valores, costo, q.potencial()) == ([1, 2, 3, 4, 5], 21, 2)
    assert cola.mi_invariante(q.entrada, q.salida, [6])
    for n in range(2, 130):
        A = list(range(n, 0, -1))
        a, b, rondas, f1, f2 = torneo.torneo(A)
        assert (a, b, f1 + f2) == (n, n - 1, torneo.formula(n))
        assert all(torneo.mi_invariante(vivos, A) for _, vivos in rondas)
    p = pila.PilaMin()
    for v in [5, 2, 2]:
        p.apilar(v)
    assert p.desapilar() == p.minimo() == p.desapilar() == 2 and p.minimo() == 5
    costos, am, _, _ = contador.simular(8192)
    total = 0
    for m, c in enumerate(costos, 1):
        total += c
        assert total == 4 * m - 2 * bin(m).count("1") and am[m-1] == 4
    print("01–04   Traza, torneo con pases libres, mínimos repetidos y 8192 incrementos.")


def busquedas():
    for n in range(1, 31):
        M = [[2 * (i + j - n + 1) - 1 for j in range(n)] for i in range(n)]
        assert matriz.buscar(M, 0) == (False, 2 * n - 1)
        for i in range(n):
            for j in (n-1-i, n-i):
                if j >= n:
                    continue
                viejo, M[i][j] = M[i][j], 0
                assert matriz.buscar(M, 0)[0]
                M[i][j] = viejo
    for n in range(1, 9):
        listas = list(combinations_with_replacement(range(3), n))
        for A, B in product(listas, repeat=2):
            valor, c = mediana.mediana(A, B, mediana.vigilante(A, B))
            assert valor == sorted(A + B)[n - 1] and c <= n.bit_length() + 1
    for n in range(2, 200):
        A, B = [0] + list(range(n+1, 2*n)), list(range(1, n+1))
        assert mediana.mediana(A, B)[1] == n.bit_length() + 1
    print("05–06   Dos antidiagonales, medianas con empates y corte interior extremo.")


def secuencias():
    for n in range(1, 11):
        errores = 0
        for A in product(range(2), repeat=n):
            errores += candidatos.atajo(A) != candidatos.oraculo(A)
        assert errores == 2 * sum(comb(n, j) for j in range(1, n//3 + 1))
    for n in range(1, 9):
        for A in product(range(3), repeat=n):
            assert candidatos.correcta(A) == candidatos.oraculo(A)
            assert candidatos.mi_invariante(A, candidatos.sobrevivientes(A))
    for n in range(1, 125):
        costos, inicio, fin = splay.experimento(n)
        assert 2*n-2 <= sum(costos) <= splay.cota_capitulo(n, inicio)
        assert inicio == fin
    for n in range(1, 7):
        listas = list(combinations_with_replacement(range(4), n))
        for A, B in product(listas, repeat=2):
            T, c = mezcla.mezcla_optimizada(list(A), list(B))
            assert (T != sorted(A+B)) == (A[-1] < B[-1]) and c <= 2*n-2
    print("07–09   Fallos binarios, cancelaciones, recorrido splay y mezclas con empates.")


def orden_y_asignacion():
    for n in range(8):
        for A in product(range(4), repeat=n):
            assert grupos.ordenar(A) == grupos.ordenar_avl(A) == sorted(A)
    for n in range(1, 11):
        pe = [list(range(n)) for _ in range(n)]
        pt = [list(range(n)) for _ in range(n)]
        sol, _ = tutores.asignar(pe, pt)
        assert sol == {i: i for i in range(n)}
        for i in range(n):
            for h in range(i):
                for j in range(i+1, n):
                    pe[i][h], pe[i][j] = pe[i][j], pe[i][h]
                    assert (i,j) in tutores.bloqueantes(pe, pt, sol)
                    pe[i][h], pe[i][j] = pe[i][j], pe[i][h]
    assert tutores.asignar([[], []], [[]]) == ({}, 0)
    for n in range(1, 100):
        for p in range(1, n+1):
            V = [i if i <= p else -i for i in range(1, n+1)]
            assert picos.pico(picos.Sensor(V), n) == p
            assert sum(picos.es_pico(V, i) for i in range(1, n+1)) == 1
    print("10–12   Ordenación por lista y AVL, preferencias modificadas y picos únicos.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Ejecuta sin -O para habilitar las comprobaciones.")
    estructuras()
    busquedas()
    secuencias()
    orden_y_asignacion()
    print("Todas las comprobaciones adicionales pasaron.")
