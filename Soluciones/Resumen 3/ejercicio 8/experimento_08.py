"""
Experimentos del ejercicio 8 (c).  Cada «celda» (familia, tamaño) se calcula con
semillas fijas y se guarda en datos_08.json, de modo que las corridas se pueden
repartir:

    python3 experimento_08.py ralo   10 15 20 25 30
    python3 experimento_08.py medio  10 15 20 25 30
    python3 experimento_08.py arbol  10 15 20 25 30
    python3 experimento_08.py p4     2 3 4 ... 20        (c = nº de copias de P4)
    python3 experimento_08.py ablacion 20

Familias:
    ralo     G(n, p) con p = 3/(n-1)   (grado medio ≈ 3)
    medio    G(n, p) con p = 0.2       (grado medio ≈ 0,2 (n-1))
    arbol    árbol al azar (cada vértice i se pega a uno anterior al azar)
    p4       c copias disjuntas del camino P4, la arista del medio de cada copia primero:
             el emparejamiento maximal toma solo esa arista (cota 1 por copia) y el LP es exacto
    ablacion G(20, 0.2): LP con techo contra LP sin techo
"""
import json
import os
import random
import statistics
import sys
import time

from ejercicio_08 import (COTAS, cota_cero, cota_emparejamiento, cota_lp, cota_lp_fraccionaria,
                          grafo_al_azar, vc_bb)

AQUI = os.path.dirname(os.path.abspath(__file__))
RUTA = os.path.join(AQUI, "datos_08.json")
INSTANCIAS = int(os.environ.get("INST", 8))   # n=30 en «medio» usa INST=4: el simplex exacto es lento


def copias_p4(c):
    med = [(4 * i + 1, 4 * i + 2) for i in range(c)]
    ext = [(4 * i, 4 * i + 1) for i in range(c)] + [(4 * i + 2, 4 * i + 3) for i in range(c)]
    return med + ext


def arbol_al_azar(n, rng):
    return [(rng.randrange(i), i) for i in range(1, n)]


def generar(familia, n, rng):
    if familia == "ralo":
        return grafo_al_azar(n, 3 / (n - 1), rng)
    if familia == "medio":
        return grafo_al_azar(n, 0.2, rng)
    if familia == "arbol":
        return arbol_al_azar(n, rng)
    if familia == "ablacion":
        return grafo_al_azar(n, 0.2, rng)
    raise ValueError(familia)


def correr(E, cota):
    t = time.perf_counter()
    tam, C, nodos = vc_bb(E, cota)
    return tam, nodos, time.perf_counter() - t


def celda(familia, n, variantes, cuantas):
    rng = random.Random(f"{familia}-{n}")
    filas = {v: dict(nodos=[], tiempos=[]) for v in variantes}
    optimos, aristas = [], []
    while len(optimos) < cuantas:
        E = copias_p4(n) if familia == "p4" else generar(familia, n, rng)
        if not E:
            continue
        tams = set()
        for v in variantes:
            tam, nodos, dt = correr(E, COTAS[v])
            tams.add(tam)
            filas[v]["nodos"].append(nodos)
            filas[v]["tiempos"].append(dt)
        assert len(tams) == 1, "las cotas deben dar el mismo óptimo"   # exactitud (teorema)
        optimos.append(tams.pop()); aristas.append(len(E))
        if familia == "p4":
            break
    return dict(familia=familia, n=n, variantes=list(variantes), optimos=optimos,
                aristas=aristas, resultados=filas)


def guardar(clave, valor):
    datos = json.load(open(RUTA)) if os.path.exists(RUTA) else {}
    datos[clave] = valor
    json.dump(datos, open(RUTA, "w"))


if __name__ == "__main__":
    familia, tamanos = sys.argv[1], [int(x) for x in sys.argv[2:]]
    for n in tamanos:
        if familia == "p4":
            variantes = ["cero", "emparejamiento", "LP"] if n <= 10 else ["emparejamiento", "LP"]
            cel = celda("p4", n, variantes, 1)
        elif familia == "ablacion":
            cel = celda("ablacion", n, ["emparejamiento", "LP sin techo", "LP"], 12)
        else:
            variantes = ["cero", "emparejamiento", "LP"] if n <= 20 else ["emparejamiento", "LP"]
            cel = celda(familia, n, variantes, INSTANCIAS)
        guardar(f"{familia}|{n}", cel)
        r = cel["resultados"]
        print(familia, n, {v: (round(statistics.mean(r[v]["nodos"]), 1),
                               round(statistics.mean(r[v]["tiempos"]), 4)) for v in r}, flush=True)
