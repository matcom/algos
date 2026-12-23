"""
Experimentos del ejercicio 12 (conteo de operaciones, no segundos):

    python3 ej12_experimentos.py        (unos 15 s)

1. Cuántas propuestas hace el algoritmo comparadas con la cota ℓ = suma de las listas.
2. Qué fracción de los proponentes queda emparejada según la densidad de las listas.
3. Cómo baja el potencial vuelta a vuelta.
"""

import random

from ej12_gale_shapley import (
    gale_shapley_incompleto, instancia_incompleta, longitud_total, es_estable,
)


def propuestas_contra_ell(n=60, instancias=300, semilla=5):
    """Pares (ℓ, propuestas) sobre instancias con densidades y receptores variados."""
    rng = random.Random(semilla)
    puntos = []
    for _ in range(instancias):
        p = rng.choice([0.05, 0.1, 0.2, 0.4, 0.7, 1.0])
        pa, pb = instancia_incompleta(n, n, p, rng)
        _, k = gale_shapley_incompleto(pa, pb)
        puntos.append((longitud_total(pa), k, p))
    return puntos


def densidad(n=200, ps=(0.01, 0.02, 0.03, 0.05, 0.08, 0.12, 0.2, 0.35, 0.6, 1.0),
             repeticiones=12, semilla=7):
    """
    Para cada densidad p: fracción de proponentes emparejados, propuestas/ℓ y
    fracción de receptores emparejados, promediadas sobre `repeticiones` instancias de n × n.
    """
    rng = random.Random(semilla)
    filas = []
    for p in ps:
        fa = fb = ratio = largo = 0.0
        for _ in range(repeticiones):
            pa, pb = instancia_incompleta(n, n, p, rng)
            M, k = gale_shapley_incompleto(pa, pb)
            ell = longitud_total(pa)
            fa += sum(b is not None for b in M) / n
            fb += len({b for b in M if b is not None}) / n
            ratio += k / ell if ell else 0
            largo += ell / n
        r = repeticiones
        filas.append({"p": p, "largo_medio": largo / r, "frac_prop": fa / r,
                      "frac_rec": fb / r, "propuestas_sobre_ell": ratio / r})
    return filas


def trayectoria_potencial(n=40, p=0.3, semilla=3):
    rng = random.Random(semilla)
    pa, pb = instancia_incompleta(n, n, p, rng)
    hist = []
    M, k = gale_shapley_incompleto(pa, pb, historial_phi=hist)
    assert es_estable(M, pa, pb)
    return hist, longitud_total(pa), k


if __name__ == "__main__":
    pts = propuestas_contra_ell()
    peor = max(k / ell for ell, k, _ in pts if ell)
    print(f"{len(pts)} instancias de 60×60: propuestas <= ℓ siempre: {all(k <= ell for ell, k, _ in pts)}; "
          f"mayor cociente propuestas/ℓ = {peor:.3f}")
    print(f"\n{'p':>5} {'largo medio':>12} {'proponentes emp.':>17} {'receptores emp.':>16} {'propuestas/ℓ':>13}")
    for f in densidad():
        print(f"{f['p']:>5} {f['largo_medio']:>12.1f} {100 * f['frac_prop']:>16.1f}% "
              f"{100 * f['frac_rec']:>15.1f}% {f['propuestas_sobre_ell']:>13.3f}")
    hist, ell, k = trayectoria_potencial()
    print(f"\npotencial: empieza en {hist[0]} (= ℓ = {ell}), {k} vueltas, termina en {hist[-1]}")
