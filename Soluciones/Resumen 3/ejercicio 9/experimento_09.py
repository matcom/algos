"""
Experimento del ejercicio 9.  Cada «celda» es (n variables, c = m/n cláusulas por variable) con
c en {2, 4}.  Para cada celda se generan T fórmulas al azar con una semilla fija, y de cada una
se guarda:

    llamadas   llamadas a `rec` de independiente_max sobre el grafo de la reducción
    N, E       vértices y aristas de ese grafo (N = 3m)
    alfa       el independiente máximo que devuelve independiente_max
    sat        la decisión de la composición (alfa >= m)
    intentos   asignaciones que prueba la fuerza bruta sobre la fórmula (a lo sumo 2^n)
    t_comp     segundos de la composición completa (reducción + independiente_max)
    t_bf       segundos de la fuerza bruta

y se COMPRUEBA, instancia por instancia, que (i) la composición y la fuerza bruta deciden igual,
(ii) alfa <= m, (iii) llamadas <= C(N) < 2 alfa^N (teorema 7).  Si algo falla, el experimento
se detiene: no se publican números de una corrida que contradiga una demostración.

Uso:   python3 experimento_09.py [T] n1 n2 ...        (T por defecto 100; mezcla en datos_09.json)
       python3 experimento_09.py 100 3 4 5 6          <- las celdas que pide el enunciado
"""
import json
import os
import random
import statistics
import sys
import time

from ejercicio_09 import (ALFA, cota_teorema7, decidir, formula_con_rng,
                          satisfacible_contando, tabla_C)

AQUI = os.path.dirname(os.path.abspath(__file__))
DATOS = os.path.join(AQUI, "datos_09.json")
DENSIDADES = (2, 4)


def semilla(n, c):
    return 90_000 + 100 * n + c


def celda(n, c, T):
    rng = random.Random(semilla(n, c))
    m = c * n
    C = tabla_C(3 * m)
    reg = {k: [] for k in ("llamadas", "N", "E", "alfa", "sat", "intentos", "t_comp", "t_bf")}
    for _ in range(T):
        phi = formula_con_rng(rng, n, m)
        t0 = time.perf_counter()
        r = decidir(phi)
        t1 = time.perf_counter()
        a, intentos = satisfacible_contando(phi, n)
        t2 = time.perf_counter()
        # --- las tres comprobaciones ---
        assert r["sat"] == (a is not None), f"decisión distinta en n={n} c={c}: {phi}"
        assert r["alfa"] <= m, f"alfa > m en n={n} c={c}"
        assert r["llamadas"] <= C[3 * m] < cota_teorema7(3 * m), f"cota del teorema 7 rota: {phi}"
        reg["llamadas"].append(r["llamadas"]); reg["N"].append(r["N"]); reg["E"].append(r["E"])
        reg["alfa"].append(r["alfa"]); reg["sat"].append(r["sat"]); reg["intentos"].append(intentos)
        reg["t_comp"].append(t1 - t0); reg["t_bf"].append(t2 - t1)
    return dict(n=n, c=c, m=m, T=T, semilla=semilla(n, c), **reg)


def cargar():
    if os.path.exists(DATOS):
        with open(DATOS) as f:
            return json.load(f)
    return {}


def main(argv):
    T = int(argv[0])
    datos = cargar()
    for n in map(int, argv[1:]):
        for c in DENSIDADES:
            t = time.perf_counter()
            d = celda(n, c, T)
            datos[f"n{n}_c{c}"] = d
            L = d["llamadas"]
            print(f"n={n} m={d['m']:3d} (c={c})  N={3 * d['m']:3d}  T={T}  "
                  f"llamadas media={statistics.mean(L):9.1f} mediana={statistics.median(L):8.1f} "
                  f"máx={max(L):7d}  2^n={2 ** n:3d}  sat={sum(d['sat'])}/{T}  "
                  f"({time.perf_counter() - t:.1f} s)", flush=True)
    with open(DATOS, "w") as f:
        json.dump(datos, f)


if __name__ == "__main__":
    main(sys.argv[1:])
