"""
Ejercicio 7: herramientas exhaustivas, independientes de los algoritmos.

1. `optimo_exacto(n)`: el MÍNIMO número de comparaciones en el peor caso que
   necesita CUALQUIER algoritmo de comparaciones para hallar la mediana de dos
   arreglos ordenados de largo n. Se calcula por búsqueda minimax sobre todos los
   estados de conocimiento posibles (juego contra un adversario perfecto), sin
   usar ninguno de los dos algoritmos. Sirve para comprobar la cota de información.

   Un estado de conocimiento es el conjunto de intercalaciones (órdenes totales de
   los 2n elementos con A y B cada uno en su orden) todavía compatibles con las
   respuestas dadas. Hay C(2n, n) intercalaciones. Una comparación A[i] < B[j]
   parte el conjunto en dos; el adversario elige el lado más difícil.

       costo(S) = 0                                si todas las intercalaciones de S
                                                   tienen la misma mediana
       costo(S) = 1 + min_{(i,j)} max(costo(S_<), costo(S_>))     en otro caso

2. `arbol_de_decision(n, algoritmo)`: el árbol de decisión de un algoritmo, obtenido
   corriéndolo sobre las C(2n, n) intercalaciones (como en la conferencia 5, §2).

Uso:  python3 ej07_optimo.py 5      (n = 6 tarda ~1 minuto y medio)
"""

import functools
import itertools
import math
import sys

from ej07_mediana import cota_informacion, mediana_descarte, mediana_particion


def intercalaciones(n):
    """Todas las formas de intercalar A y B: cada una es la lista de posiciones que ocupa A."""
    return [list(pos) for pos in itertools.combinations(range(2 * n), n)]


def _datos(n):
    """
    Para cada intercalación: rango de cada A[i] y cada B[j] en el orden total, y
    la identidad de la mediana (("A", i) o ("B", j)).
    """
    datos = []
    for pos in intercalaciones(n):
        es_a = set(pos)
        rango_a, rango_b = [], []
        for r in range(2 * n):
            (rango_a if r in es_a else rango_b).append(r)
        mediana = ("A", rango_a.index(n - 1)) if (n - 1) in es_a else ("B", rango_b.index(n - 1))
        datos.append((rango_a, rango_b, mediana))
    return datos


def optimo_exacto(n):
    datos = _datos(n)

    @functools.lru_cache(maxsize=None)
    def costo(S):
        if len({datos[k][2] for k in S}) == 1:
            return 0
        mejor = 10 ** 9
        for i in range(n):
            for j in range(n):
                menor = frozenset(k for k in S if datos[k][0][i] < datos[k][1][j])
                if not menor or len(menor) == len(S):
                    continue                          # no aporta información
                c = 1 + max(costo(menor), costo(S - menor))
                mejor = min(mejor, c)
        return mejor

    return costo(frozenset(range(len(datos))))


def arbol_de_decision(n, algoritmo=mediana_descarte):
    """
    Árbol de decisión de `algoritmo` para n dado. Devuelve un diccionario anidado:
        nodo interno: {"cmp": (i, j), "si": subárbol, "no": subárbol}   (i, j absolutos)
        hoja:         {"salida": ("A", i) | ("B", j)}
    El algoritmo tiene que aceptar el argumento `traza` (el de descarte lo acepta).
    Una comparación "sí" significa A[i] <= B[j].
    """
    raiz = {}
    for pos in intercalaciones(n):
        es_a = set(pos)
        A = [r for r in range(2 * n) if r in es_a]
        B = [r for r in range(2 * n) if r not in es_a]
        traza = []
        valor = algoritmo(A, B, traza=traza)
        salida = ("A", A.index(valor)) if valor in es_a else ("B", B.index(valor))
        nodo = raiz
        for (i, j, resp) in traza:
            if "cmp" not in nodo:
                nodo["cmp"] = (i, j)
            assert nodo["cmp"] == (i, j), "el algoritmo no es determinista en lo que pregunta"
            nodo = nodo.setdefault("si" if resp else "no", {})
        assert nodo.get("salida", salida) == salida, "dos entradas en la misma hoja con salidas distintas"
        nodo["salida"] = salida
    return raiz


def hojas(arbol):
    if "salida" in arbol:
        return [arbol["salida"]]
    return hojas(arbol["si"]) + hojas(arbol["no"])


def altura(arbol):
    if "salida" in arbol:
        return 0
    return 1 + max(altura(arbol["si"]), altura(arbol["no"]))


if __name__ == "__main__":
    tope = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    print(f"{'n':>3} {'óptimo exacto':>14} {'⌈log2 2n⌉':>10}")
    for n in range(1, tope + 1):
        print(f"{n:>3} {optimo_exacto(n):>14} {cota_informacion(n):>10}", flush=True)
