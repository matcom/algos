"""
Ejercicio 12 del Tema 1: Gale-Shapley con listas incompletas.

    cada proponente lista solo a algunos receptores, y prefiere quedarse solo
    antes que con uno que no listó. Adapta el algoritmo, su potencial y la
    definición de pareja bloqueante. ¿Sigue siendo estable el resultado?

Representación (la misma de la conferencia 3, pero con listas de cualquier largo):

    pref_a[a] = lista de receptores que el proponente a acepta, de mejor a peor.
    pref_b[b] = lista de proponentes que el receptor b acepta, de mejor a peor.

Un proponente que no aparece en pref_b[b] es inaceptable para b, y un receptor que
no aparece en pref_a[a] es inaceptable para a. El enunciado del ejercicio es el caso
particular en que todos los pref_b[b] son completos; el código y las demostraciones
cubren también el caso general en que las dos partes tienen listas incompletas.

Un emparejamiento es una lista M con M[a] = b si a está con b, y M[a] = None si a
queda solo. Hay n proponentes y m receptores (m puede ser distinto de n).

Este módulo tiene:

1. `gale_shapley_incompleto`: el algoritmo adaptado, con un modo `vigilar` que comprueba
   en cada vuelta el potencial y los invariantes (como el invariante vigilado de la
   conferencia 3, sección 4).
2. Las definiciones adaptadas: `es_individualmente_racional`, `pares_bloqueantes`, `es_estable`.
3. `todos_estables`: el oráculo por fuerza bruta (conferencia 2, sección 4).
4. Dos definiciones INCORRECTAS a propósito, para ver qué falla si no se adapta bien.
5. `gale_shapley_completo`: el programa del PDF (conferencia 3, sección 7), para comprobar
   que el caso de listas completas se reproduce exactamente.
"""

import random
from collections import deque

# ---------------------------------------------------------------------------
# 0. Validación de instancias
# ---------------------------------------------------------------------------


def validar_instancia(pref_a, pref_b):
    """Listas sin repetidos y con índices válidos. Lanza ValueError si no."""
    n, m = len(pref_a), len(pref_b)
    for a, lista in enumerate(pref_a):
        if len(set(lista)) != len(lista):
            raise ValueError(f"el proponente {a} repite a un receptor")
        if any(not (0 <= b < m) for b in lista):
            raise ValueError(f"el proponente {a} lista a un receptor que no existe")
    for b, lista in enumerate(pref_b):
        if len(set(lista)) != len(lista):
            raise ValueError(f"el receptor {b} repite a un proponente")
        if any(not (0 <= a < n) for a in lista):
            raise ValueError(f"el receptor {b} lista a un proponente que no existe")


def longitud_total(pref_a):
    """ℓ = suma de los largos de las listas de los proponentes: el potencial inicial."""
    return sum(len(lista) for lista in pref_a)


# ---------------------------------------------------------------------------
# 1. El algoritmo adaptado
# ---------------------------------------------------------------------------


def potencial(pref_a, siguiente):
    """
    Φ = número de pares (a, b), con b en la lista de a, a los que a todavía no les propuso.
    Se calcula desde el estado (no se lleva una cuenta aparte) para poder vigilarlo.
    """
    return sum(len(pref_a[a]) - siguiente[a] for a in range(len(pref_a)))


def gale_shapley_incompleto(pref_a, pref_b, orden="cola", semilla=0, traza=None,
                            vigilar=False, historial_phi=None):
    """
    Devuelve (M, propuestas).

    Mientras haya un proponente libre al que todavía le quede alguien por proponer,
    ese proponente le propone al mejor receptor de su lista al que no le ha propuesto.
    El receptor:
      - rechaza si el proponente no está en su lista (inaceptable);
      - si está libre, acepta;
      - si ya tiene pareja, se queda con el que prefiere y rechaza al otro.
    Un proponente rechazado vuelve a estar libre; si ya no le queda nadie en su lista,
    se queda solo para siempre y no se vuelve a considerar.

    `orden` elige qué proponente libre actúa ("cola", "pila" o "azar"): el algoritmo
    es no determinista y todo lo que se demuestra vale para cualquier elección.

    Con vigilar=True comprueba en cada vuelta (es lento: O(n) por vuelta):
      (P)  el potencial Φ baja EXACTAMENTE 1 y nunca es negativo;
      (I1) un receptor que tuvo pareja nunca queda libre, y su pareja solo mejora;
      (I2) cada proponente avanza en su lista de uno en uno (propone en orden).
    Si `historial_phi` es una lista, se le agrega Φ al inicio y después de cada vuelta.
    """
    validar_instancia(pref_a, pref_b)
    n, m = len(pref_a), len(pref_b)
    rango = [{a: lugar for lugar, a in enumerate(lista)} for lista in pref_b]
    siguiente = [0] * n
    pareja_de_b = [None] * m
    libres = deque(a for a in range(n) if pref_a[a])     # lista vacía: nace soltero
    azar = random.Random(semilla)
    propuestas = 0
    if historial_phi is not None:
        historial_phi.append(potencial(pref_a, siguiente))

    while libres:
        if orden == "azar":
            libres.rotate(azar.randrange(len(libres)))
        a = libres.popleft() if orden == "cola" else libres.pop()
        phi_antes = potencial(pref_a, siguiente) if vigilar else None
        rango_antes = {b: rango[b][p] for b, p in enumerate(pareja_de_b) if p is not None} if vigilar else None

        b = pref_a[a][siguiente[a]]
        siguiente[a] += 1
        propuestas += 1
        actual = pareja_de_b[b]

        if a not in rango[b]:                     # a es inaceptable para b
            rechazado = a
        elif actual is None:                      # b libre y a aceptable: acepta
            pareja_de_b[b] = a
            rechazado = None
        elif rango[b][a] < rango[b][actual]:      # b prefiere a: cambia
            pareja_de_b[b] = a
            rechazado = actual
        else:                                     # b se queda con la que tenía
            rechazado = a

        if rechazado is not None and siguiente[rechazado] < len(pref_a[rechazado]):
            libres.append(rechazado)              # todavía le quedan receptores: sigue libre
        # si no le quedan, queda soltero para siempre (no vuelve a la cola)

        if traza is not None:
            traza.append((a, b, actual, pareja_de_b[b]))
        if historial_phi is not None:
            historial_phi.append(potencial(pref_a, siguiente))
        if vigilar:
            phi_despues = potencial(pref_a, siguiente)
            assert phi_despues == phi_antes - 1, "el potencial no bajó exactamente 1"       # (P)
            assert phi_despues >= 0
            for bb, r_antes in rango_antes.items():                                        # (I1)
                assert pareja_de_b[bb] is not None, "un receptor comprometido quedó libre"
                assert rango[bb][pareja_de_b[bb]] <= r_antes, "la pareja de un receptor empeoró"
            assert siguiente[a] <= len(pref_a[a])                                          # (I2)

    M = [None] * n
    for b, a in enumerate(pareja_de_b):
        if a is not None:
            M[a] = b
    return M, propuestas


# ---------------------------------------------------------------------------
# 2. Las definiciones adaptadas
# ---------------------------------------------------------------------------


def _rangos(pref_a, pref_b):
    return ([{b: l for l, b in enumerate(lista)} for lista in pref_a],
            [{a: l for l, a in enumerate(lista)} for lista in pref_b])


def es_emparejamiento(M, pref_a, pref_b):
    """M asigna a cada proponente un receptor o None, sin usar a un receptor dos veces."""
    usados = [b for b in M if b is not None]
    return (len(M) == len(pref_a) and len(set(usados)) == len(usados)
            and all(0 <= b < len(pref_b) for b in usados))


def es_individualmente_racional(M, pref_a, pref_b):
    """
    Cada pareja de M es aceptable para los dos: a lista a b, y b lista a a.
    (Es "prefiere quedarse solo antes que con uno que no listó", en los dos lados.)
    """
    return all(b in pref_a[a] and a in pref_b[b] for a, b in enumerate(M) if b is not None)


def pares_bloqueantes(M, pref_a, pref_b):
    """
    Pareja bloqueante adaptada. (a, b) bloquea a M si:
      1. (a, b) es aceptable: a lista a b y b lista a a;
      2. no están emparejados entre sí en M;
      3. a prefiere a b a su situación en M: a está solo, o b está antes que M[a] en su lista;
      4. b prefiere a a su situación en M: b está sola, o a está antes que su pareja en su lista.
    Estar solo es peor que cualquier pareja aceptable.
    """
    rango_a, rango_b = _rangos(pref_a, pref_b)
    pareja_de_b = {b: a for a, b in enumerate(M) if b is not None}
    bloqueantes = []
    for a, lista in enumerate(pref_a):
        for b in lista:
            if a not in rango_b[b] or M[a] == b:
                continue                                           # (1) y (2)
            a_gana = M[a] is None or rango_a[a][b] < rango_a[a][M[a]]            # (3)
            b_gana = b not in pareja_de_b or rango_b[b][a] < rango_b[b][pareja_de_b[b]]   # (4)
            if a_gana and b_gana:
                bloqueantes.append((a, b))
    return bloqueantes


def es_estable(M, pref_a, pref_b):
    """Estable = emparejamiento válido + individualmente racional + sin parejas bloqueantes."""
    return (es_emparejamiento(M, pref_a, pref_b)
            and es_individualmente_racional(M, pref_a, pref_b)
            and not pares_bloqueantes(M, pref_a, pref_b))


# ---------------------------------------------------------------------------
# 3. Oráculo: todos los emparejamientos y los estables, por fuerza bruta
# ---------------------------------------------------------------------------


def todos_los_emparejamientos(pref_a, pref_b):
    """
    Todos los emparejamientos formados solo por parejas aceptables (incluye el vacío).
    Explosivo: solo para instancias con n <= 7.
    """
    n = len(pref_a)
    acepta_b = [set(lista) for lista in pref_b]
    aceptables = [[b for b in pref_a[a] if a in acepta_b[b]] for a in range(n)]
    salida = []

    def rec(a, usados, actual):
        if a == n:
            salida.append(list(actual))
            return
        actual.append(None)                       # a queda solo
        rec(a + 1, usados, actual)
        actual.pop()
        for b in aceptables[a]:
            if b not in usados:
                usados.add(b)
                actual.append(b)
                rec(a + 1, usados, actual)
                actual.pop()
                usados.discard(b)

    rec(0, set(), [])
    return salida


def todos_estables(pref_a, pref_b):
    return [M for M in todos_los_emparejamientos(pref_a, pref_b) if es_estable(M, pref_a, pref_b)]


def mejor_pareja_valida(pref_a, pref_b):
    """
    Para cada proponente: su mejor pareja válida (la mejor que tiene en algún
    emparejamiento estable), o None si en todos los estables queda solo.
    """
    estables = todos_estables(pref_a, pref_b)
    mejor = []
    for a, lista in enumerate(pref_a):
        validas = {M[a] for M in estables if M[a] is not None}
        mejor.append(next((b for b in lista if b in validas), None))
    return mejor


# ---------------------------------------------------------------------------
# 4. Dos definiciones mal adaptadas (para ver por qué hacen falta las cuatro cláusulas)
# ---------------------------------------------------------------------------


def pares_bloqueantes_ignorando_solos(M, pref_a, pref_b):
    """
    MAL: solo mira parejas donde los dos ya tienen pareja en M (olvida que estar solo
    es peor que cualquier pareja). Declara estable al emparejamiento vacío.
    """
    rango_a, rango_b = _rangos(pref_a, pref_b)
    pareja_de_b = {b: a for a, b in enumerate(M) if b is not None}
    res = []
    for a, lista in enumerate(pref_a):
        for b in lista:
            if M[a] is None or b not in pareja_de_b or M[a] == b or a not in rango_b[b]:
                continue
            if rango_a[a][b] < rango_a[a][M[a]] and rango_b[b][a] < rango_b[b][pareja_de_b[b]]:
                res.append((a, b))
    return res


def es_estable_sin_racionalidad(M, pref_a, pref_b):
    """MAL: solo exige que no haya parejas bloqueantes; permite emparejar a quien no se lista."""
    return es_emparejamiento(M, pref_a, pref_b) and not pares_bloqueantes(M, pref_a, pref_b)


# ---------------------------------------------------------------------------
# 5. El programa del PDF (listas completas), para la prueba de regresión
# ---------------------------------------------------------------------------


def gale_shapley_completo(pref_a, pref_b, orden="cola", semilla=0):
    """Conferencia 3, sección 7, tal cual (con rango[b][a] como arreglo). Devuelve (M, propuestas)."""
    n = len(pref_a)
    rango = [[0] * n for _ in range(n)]
    for b in range(n):
        for lugar, a in enumerate(pref_b[b]):
            rango[b][a] = lugar
    siguiente = [0] * n
    pareja_de_b = [None] * n
    libres = deque(range(n))
    azar = random.Random(semilla)
    propuestas = 0
    while libres:
        if orden == "azar":
            libres.rotate(azar.randrange(len(libres)))
        a = libres.popleft() if orden == "cola" else libres.pop()
        b = pref_a[a][siguiente[a]]
        siguiente[a] += 1
        propuestas += 1
        actual = pareja_de_b[b]
        if actual is None:
            pareja_de_b[b] = a
        elif rango[b][a] < rango[b][actual]:
            pareja_de_b[b] = a
            libres.append(actual)
        else:
            libres.append(a)
    M = [None] * n
    for b, a in enumerate(pareja_de_b):
        M[a] = b
    return M, propuestas


# ---------------------------------------------------------------------------
# 6. Generadores de instancias
# ---------------------------------------------------------------------------


def instancia_incompleta(n, m, p, rng, receptores_completos=True, q=1.0):
    """
    n proponentes y m receptores. Cada proponente lista a cada receptor con probabilidad p
    (en orden aleatorio). Si receptores_completos, cada receptor lista a todos los proponentes
    (el caso del enunciado); si no, a cada uno con probabilidad q.
    """
    pref_a = []
    for _ in range(n):
        lista = [b for b in range(m) if rng.random() < p]
        rng.shuffle(lista)
        pref_a.append(lista)
    pref_b = []
    for _ in range(m):
        lista = [a for a in range(n) if receptores_completos or rng.random() < q]
        rng.shuffle(lista)
        pref_b.append(lista)
    return pref_a, pref_b


# ---------------------------------------------------------------------------
# 7. La instancia de la figura del documento
# ---------------------------------------------------------------------------

#  5 proponentes, 4 receptores (índices desde 0: a1 = 0, b1 = 0).
EJEMPLO_A = [[0, 1], [0, 2, 1], [0], [2, 3], [2]]
EJEMPLO_B = [[1, 0, 2, 3, 4], [0, 1, 2, 3, 4], [3, 1, 4, 0, 2], [3, 4, 0, 1, 2]]


def nombre(a=None, b=None):
    return f"a{a + 1}" if a is not None else f"b{b + 1}"


if __name__ == "__main__":
    traza = []
    M, k = gale_shapley_incompleto(EJEMPLO_A, EJEMPLO_B, traza=traza)
    print("ℓ =", longitud_total(EJEMPLO_A), " propuestas =", k)
    for paso, (a, b, antes, despues) in enumerate(traza, 1):
        print(paso, nombre(a=a), "->", nombre(b=b),
              "tenía:", "—" if antes is None else nombre(a=antes),
              "queda con:", "—" if despues is None else nombre(a=despues))
    print("M =", {nombre(a=a): (nombre(b=b) if b is not None else "solo") for a, b in enumerate(M)})
    print("estable:", es_estable(M, EJEMPLO_A, EJEMPLO_B))
