"""Ejercicio 11. Tutores de tesis: Gale-Shapley con listas incompletas."""
import random
from collections import deque


def asignar(pref_est, pref_tut):
    """pref_est[e]: tutores que e listó, del mejor al peor. pref_tut[t]: los
    estudiantes que listaron a t, del mejor al peor. Devuelve ({e: t}, propuestas)."""
    rango = [{e: r for r, e in enumerate(p)} for p in pref_tut]
    siguiente = [0] * len(pref_est)
    tiene = {}                                   # tutor -> estudiante
    libres, propuestas = deque(range(len(pref_est))), 0
    while libres:
        e = libres.popleft()
        if siguiente[e] == len(pref_est[e]):
            continue                             # agotó su lista: queda sin tutor
        t = pref_est[e][siguiente[e]]
        siguiente[e] += 1
        propuestas += 1
        if t not in tiene:
            tiene[t] = e
        elif rango[t][e] < rango[t][tiene[t]]:
            libres.append(tiene[t])
            tiene[t] = e
        else:
            libres.append(e)
    return {e: t for t, e in tiene.items()}, propuestas


def bloqueantes(pref_est, pref_tut, tutor_de):
    """Parejas (e, t) que se listaron mutuamente y en las que los dos preferirían
    estar juntos antes que como están (estar solo es lo peor para ambos)."""
    est_de = {t: e for e, t in tutor_de.items()}
    rango = [{e: r for r, e in enumerate(p)} for p in pref_tut]
    malas = []
    for e, lista in enumerate(pref_est):
        for t in lista:
            if tutor_de.get(e) == t:
                break                            # los siguientes le gustan menos
            if t not in est_de or rango[t][e] < rango[t][est_de[t]]:
                malas.append((e, t))
    return malas


def instancia(n, m, p):
    """n estudiantes, m tutores; cada estudiante lista a cada tutor con prob. p."""
    pref_est = [[t for t in range(m) if random.random() < p] for _ in range(n)]
    pref_tut = [[e for e in range(n) if t in pref_est[e]] for t in range(m)]
    for lista in pref_est + pref_tut:
        random.shuffle(lista)
    return pref_est, pref_tut


def todas(pref_est, e=0, usados=frozenset()):
    """Todas las asignaciones posibles, por fuerza bruta."""
    if e == len(pref_est):
        yield {}
        return
    yield from todas(pref_est, e + 1, usados)
    for t in pref_est[e]:
        if t not in usados:
            for resto in todas(pref_est, e + 1, usados | {t}):
                yield {e: t, **resto}


if __name__ == "__main__":
    pref_est = [[0, 1], [0], [1, 0], [0]]
    pref_tut = [[2, 1, 0, 3], [0, 2]]
    print("ejemplo: 4 estudiantes, 2 tutores")
    for e, lista in enumerate(pref_est):
        print(f"    E{e} lista {[f'T{t}' for t in lista]}")
    for t, lista in enumerate(pref_tut):
        print(f"    T{t} prefiere {[f'E{e}' for e in lista]}")
    tutor_de, propuestas = asignar(pref_est, pref_tut)
    print("    resultado:", ", ".join(f"E{e}-" + (f"T{tutor_de[e]}" if e in tutor_de else "sin tutor")
                                      for e in range(4)), f"({propuestas} propuestas)")
    print("    parejas bloqueantes:", bloqueantes(pref_est, pref_tut, tutor_de))

    random.seed(11)
    for _ in range(2000):                        # contra fuerza bruta
        pe, pt = instancia(random.randint(1, 5), random.randint(1, 5), random.random())
        estables = [s for s in todas(pe) if not bloqueantes(pe, pt, s)]
        assert asignar(pe, pt)[0] in estables
    print("\n2000 instancias chicas: el resultado siempre está entre las asignaciones estables")

    print(f"\n{'n':>5}{'m':>5}{'prob.':>7}{'entradas L':>12}{'propuestas':>12}{'sin tutor':>11}{'bloqueantes':>13}")
    for n, m, p in [(50, 50, 0.1), (50, 50, 1.0), (200, 100, 0.05), (200, 100, 0.5), (400, 400, 0.1)]:
        pe, pt = instancia(n, m, p)
        s, propuestas = asignar(pe, pt)
        print(f"{n:>5}{m:>5}{p:>7}{sum(map(len, pe)):>12}{propuestas:>12}{n - len(s):>11}"
              f"{len(bloqueantes(pe, pt, s)):>13}")
