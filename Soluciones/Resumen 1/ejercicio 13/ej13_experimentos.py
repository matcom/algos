"""
Experimentos del ejercicio 13.   python3 ej13_experimentos.py      (unos 30 segundos)

Todo son conteos de rotaciones; nada se mide en segundos.
"""

import math

from ej13_splay import (
    analisis_secuencial, acceso_secuencial, cota_con_periodicidad,
    cota_con_rangos_reales, cota_seccion_5, costo_aleatorio_por_acceso,
    costo_por_acceso_como_en_la_conferencia, costo_total, splay, subir_a_la_raiz,
)


def tabla_costo_total(ns):
    """(n, T(n), T/n) con T(n) = rotaciones de acceder a 1..n una vez desde el camino."""
    return [(n, costo_total(n), costo_total(n) / n) for n in ns]


def tabla_lema(ns):
    """
    Para cada n: costo real T, suma de cotas del lema con los rangos verdaderos,
    cota de la sección 5, cota con periodicidad, y cuántos accesos son a una hoja.
    """
    filas = []
    for n in ns:
        a = analisis_secuencial(n)
        f = a["filas"]
        T = sum(r["costo"] for r in f)
        filas.append({
            "n": n, "T": T,
            "rangos_reales": cota_con_rangos_reales([r["tamano"] for r in f], n),
            "seccion5": cota_seccion_5(n), "periodica": cota_con_periodicidad(n),
            "hojas": sum(r["tamano"] == 1 for r in f),
            "phi0": a["phi0"], "phif": a["phif"],
            "suma_lam": sum(r["lam"] for r in f),
            "max_amortizado": max(r["amortizado"] for r in f),
        })
    return filas


def tabla_aleatorio(ns, factor=4):
    """Rotaciones por acceso con claves uniformes (calentamiento 2n, luego factor·n accesos)."""
    return [(n, costo_aleatorio_por_acceso(n, factor * n, semilla=n, calentamiento=2 * n)) for n in ns]


def tabla_subir_a_la_raiz(ns):
    return [(n, costo_por_acceso_como_en_la_conferencia(subir_a_la_raiz, n),
             costo_por_acceso_como_en_la_conferencia(splay, n)) for n in ns]


if __name__ == "__main__":
    print("== costo total del recorrido 1..n desde el camino ==")
    print(f"{'n':>8} {'T(n)':>10} {'T/n':>8}")
    for n, T, r in tabla_costo_total([2 ** k for k in range(2, 18)] + [100, 200, 400, 800, 1000]):
        print(f"{n:>8} {T:>10} {r:>8.4f}")

    print("\n== lema de acceso con rangos verdaderos ==")
    print(f"{'n':>6} {'T':>7} {'Σ cotas (rangos reales)':>24} {'n(3log n+1)':>12} {'sec.5':>9} {'hojas':>6} {'Σλ':>6}")
    for r in tabla_lema([2 ** k for k in range(3, 11)]):
        print(f"{r['n']:>6} {r['T']:>7} {r['rangos_reales']:>24.0f} {r['periodica']:>12.0f} "
              f"{r['seccion5']:>9.0f} {r['hojas']:>6} {r['suma_lam']:>6}")

    print("\n== accesos aleatorios ==")
    print(f"{'n':>7} {'rot./acceso':>12} {'log2 n':>8} {'3 log2 n+1':>11}")
    for n, c in tabla_aleatorio([2 ** k for k in range(4, 15, 2)]):
        print(f"{n:>7} {c:>12.2f} {math.log2(n):>8.2f} {3 * math.log2(n) + 1:>11.2f}")

    print("\n== subir a la raíz vs splay, claves en orden, 3 rondas (sección 6 de la conferencia) ==")
    print(f"{'n':>6} {'subir a la raíz':>16} {'splay':>8}")
    for n, a, b in tabla_subir_a_la_raiz([100, 200, 400, 800]):
        print(f"{n:>6} {a:>16.1f} {b:>8.2f}")
