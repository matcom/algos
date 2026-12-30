"""Ejercicio 7. Dos candidatos y un atajo: Boyer-Moore con k = 3 contra un oráculo."""
import random
import sys
from collections import Counter
from pathlib import Path


def sobrevivientes(A):
    """Primera pasada: dos candidatos con su contador (diccionario valor -> contador)."""
    c = {}
    for x in A:
        if x in c:
            c[x] += 1
        elif len(c) < 2:
            c[x] = 1
        else:                                    # x y una copia de cada candidato
            c = {y: k - 1 for y, k in c.items() if k > 1}
    return c


def atajo(A):
    """Versión incorrecta: devuelve los candidatos sin verificarlos."""
    return set(sobrevivientes(A))


def correcta(A):
    """Con la segunda pasada, que cuenta de verdad."""
    c = sobrevivientes(A)
    cuenta = {y: 0 for y in c}
    for x in A:
        if x in cuenta:
            cuenta[x] += 1
    return {y for y, k in cuenta.items() if 3 * k > len(A)}


def oraculo(A):
    return {y for y, k in Counter(A).items() if 3 * k > len(A)}


def mi_invariante(prefijo, contadores):
    """Los elementos descontados se pueden repartir en ternas sin repeticiones."""
    if len(contadores) > 2 or any(k <= 0 for k in contadores.values()):
        return False
    restos = Counter(prefijo)
    restos.subtract(contadores)
    ternas, sobrantes = divmod(sum(restos.values()), 3)
    # Con 3t copias, basta que ninguna multiplicidad supere t.
    return sobrantes == 0 and all(0 <= v <= ternas for v in restos.values())


def simbolos(alfabeto):
    return lambda n: [random.choice(alfabeto) for _ in range(n)]


def plantados(cuantos):
    """Planta `cuantos` elementos que aparecen n//3 + 1 veces o más. Devuelve None si
    no caben en n posiciones."""
    def generar(n):
        copias = n // 3 + 1
        if cuantos * copias > n:
            return None
        A = [y for y in random.sample("ABCDE", cuantos) for _ in range(copias)]
        A += [random.choice("ABCDE") for _ in range(n - len(A))]
        random.shuffle(A)
        return A
    return generar


GENERADORES = {
    "2 símbolos": simbolos("AB"),
    "3 símbolos": simbolos("ABC"),
    "5 símbolos": simbolos("ABCDE"),
    "1 plantado": plantados(1),
    "2 plantados": plantados(2),
}


def medir(generar, tamano, casos):
    f_correcta = f_atajo = hechos = 0
    while hechos < casos:
        A = generar(tamano())
        if A is None:
            continue
        hechos += 1
        verdad = oraculo(A)
        f_correcta += correcta(A) != verdad
        f_atajo += atajo(A) != verdad
    return 100 * f_correcta / casos, 100 * f_atajo / casos


def figura(chicos, grandes):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(8, 3.6))
    xs = range(len(GENERADORES))
    for d, datos, color, nombre in [(-0.2, chicos, "#4878a8", "n entre 1 y 15"),
                                    (0.2, grandes, "#e08a3c", "n = 1000")]:
        barras = ax.bar([x + d for x in xs], datos, 0.38, color=color, label=nombre)
        ax.bar_label(barras, fmt="%.1f", fontsize=8)
    ax.set_xticks(list(xs), list(GENERADORES))
    ax.set_ylabel("% de fallos del atajo")
    ax.set_ylim(0, 118)
    ax.legend(frameon=False, ncols=2, loc="upper right")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(Path(__file__).resolve().parent.parent / "figuras/ejercicio-07.png", dpi=150)


if __name__ == "__main__":
    random.seed(7)
    atajos = []
    for titulo, tamano, casos in [("n al azar entre 1 y 15", lambda: random.randint(1, 15), 10_000),
                                  ("n = 1000", lambda: 1000, 1000)]:
        print(f"{titulo} ({casos} arreglos por generador)")
        print(f"{'generador':>14}{'correcta':>10}{'atajo':>9}")
        atajos.append([])
        for nombre, generar in GENERADORES.items():
            fc, fa = medir(generar, tamano, casos)
            atajos[-1].append(fa)
            print(f"{nombre:>14}{fc:>9.1f}%{fa:>8.1f}%")
        print()
    vigilado = 0
    for _ in range(3000):
        A = simbolos("ABCDE")(random.randint(1, 12))
        for i in range(len(A) + 1):
            r = mi_invariante(A[:i], sobrevivientes(A[:i]))
            assert r is True, f"falla el invariante tras leer {A[:i]}"
            vigilado += r is True
    print(f"invariante: se cumple en {vigilado} prefijos")
    if "--figuras" in sys.argv:
        figura(*atajos)
