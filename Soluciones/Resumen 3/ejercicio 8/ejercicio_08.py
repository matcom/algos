"""
Ejercicio 8 del Resumen de la Parte III: branch and bound para vertex cover mínimo.

Reutiliza, sin tocarlas, las funciones del libro que ya están en ejercicio_01.py:
    cubrimiento_emparejamiento (cap. 21, §3)   -> cota del emparejamiento maximal
    relajacion                 (cap. 22, §11)  -> cota de la relajación lineal
    cubrimiento_optimo         (cap. 21, §3)   -> el oráculo de fuerza bruta
    cover_k                    (cap. 20, §8)   -> la ramificación que imitamos

Lo nuevo (NUESTRO) es `vc_bb`: ramifica en la PRIMERA arista como cover_k (primero un
extremo, luego el otro), y poda un nodo cuando
        |elegidos| + cota(grafo que queda)  >=  mejor visto.
"""
import itertools
import math
import random
import time
from fractions import Fraction

from ejercicio_01 import cover_k, cubrimiento_emparejamiento, cubrimiento_optimo, relajacion


# --------------------------------------------------------------------------------
# El grafo que queda
# --------------------------------------------------------------------------------
def quitar(aristas, x):
    """Aristas que NO toca el vértice x (exactamente la línea `resto` de cover_k)."""
    return [(a, b) for a, b in aristas if a != x and b != x]


def compactar(aristas):
    """Renumera 0..k-1 los vértices que aún tienen alguna arista.  La relajación del
    grafo que queda no necesita a los vértices aislados: con peso 1 > 0 valen 0 en el
    óptimo (ver §3 del .md), y así el simplex trabaja con k variables y no con n."""
    vs = sorted({v for a in aristas for v in a})
    nuevo = {v: i for i, v in enumerate(vs)}
    return len(vs), [(nuevo[a], nuevo[b]) for a, b in aristas]


# --------------------------------------------------------------------------------
# Las cotas inferiores sobre el grafo que queda  (todas devuelven un ENTERO)
# --------------------------------------------------------------------------------
def cota_cero(aristas):
    return 0


def cota_emparejamiento(aristas):
    """|M| para el emparejamiento maximal que arma cubrimiento_emparejamiento (cap. 21)."""
    return len(cubrimiento_emparejamiento(aristas)[1])


def cota_lp_fraccionaria(aristas):
    """Óptimo de la relajación (cap. 22, §11), como Fraction, sin redondear."""
    if not aristas:
        return Fraction(0)
    k, E = compactar(aristas)
    return relajacion(k, E, [1] * k)[0]


def cota_lp(aristas):
    """Óptimo de la relajación, redondeado hacia arriba: un cubrimiento tiene tamaño
    entero y es >= LP, luego es >= techo(LP)."""
    return math.ceil(cota_lp_fraccionaria(aristas))


# Dos cotas FALSAS (errores plantados, §7 del .md).  No se usan en COTAS.
def cota_mala_aristas(aristas):
    """«Cada arista necesita un vértice»: |E'|.  Es una cota superior (o cualquier cosa),
    no inferior: una estrella con k aristas se cubre con 1 vértice."""
    return len(aristas)


def cota_mala_doble(aristas):
    """2|M|: el tamaño del cubrimiento del emparejamiento, una cota SUPERIOR de OPT."""
    return 2 * len(cubrimiento_emparejamiento(aristas)[1])


COTAS = {"cero": cota_cero, "emparejamiento": cota_emparejamiento, "LP": cota_lp,
         "LP sin techo": cota_lp_fraccionaria}


# --------------------------------------------------------------------------------
# El branch and bound
# --------------------------------------------------------------------------------
def vc_bb(aristas, cota=cota_emparejamiento, registro=None, podar=True, estricto=False):
    """Devuelve (tamaño del mínimo, un cubrimiento mínimo, nodos visitados).

    Nodo = (S, E'): S son los vértices elegidos en el camino y E' las aristas que S
    no toca.  Hoja = E' vacío (S es un cubrimiento).  Con `registro` guarda el árbol.
    `estricto=True` poda solo si la cota SUPERA a mejor (variante más lenta, para comparar)."""
    mejor = [math.inf, None]
    nodos = [0]

    def rec(E, S, padre, etiqueta):
        nodos[0] += 1
        yo = nodos[0]
        c = cota(E) if (E and podar) else 0
        info = dict(id=yo, padre=padre, etiqueta=etiqueta, S=list(S), quedan=list(E),
                    cota=c, estado=None, mejor_antes=mejor[0])
        if registro is not None:
            registro.append(info)
        if not E:                                   # hoja: S cubre todo
            if len(S) < mejor[0]:
                mejor[0], mejor[1] = len(S), set(S)
            info["estado"] = "hoja"
            return
        if podar and (len(S) + c > mejor[0] if estricto else len(S) + c >= mejor[0]):  # no mejora
            info["estado"] = "poda"
            return
        info["estado"] = "abre"
        u, v = E[0]
        for x in (u, v):                            # igual que cover_k
            rec(quitar(E, x), S + [x], yo, x)

    rec(list(aristas), [], None, None)
    return mejor[0], mejor[1], nodos[0]


def es_cubrimiento(C, aristas):
    return all(u in C or v in C for u, v in aristas)


# --------------------------------------------------------------------------------
# Utilidades para las pruebas y los experimentos
# --------------------------------------------------------------------------------
def grafo_al_azar(n, p, rng):
    return [a for a in itertools.combinations(range(n), 2) if rng.random() < p]


def optimo_bruto(aristas):
    vs = sorted({v for a in aristas for v in a})
    if not aristas:
        return 0
    return min(k for k in range(len(vs) + 1)
               for S in itertools.combinations(vs, k) if es_cubrimiento(set(S), aristas))


def medir(aristas, cota):
    t = time.perf_counter()
    tam, C, nodos = vc_bb(aristas, cota)
    return tam, nodos, time.perf_counter() - t


if __name__ == "__main__":
    rng = random.Random(0)
    E = grafo_al_azar(12, 0.25, rng)
    for nombre, c in COTAS.items():
        print(f"{nombre:16s}", vc_bb(E, c)[::2])
    print("cover_k de referencia:", min(k for k in range(13) if cover_k(E, k)))
