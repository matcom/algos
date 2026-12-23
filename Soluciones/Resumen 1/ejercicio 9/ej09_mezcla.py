"""
Ejercicio 9 del Tema 1: una mezcla "optimizada".

    Una mezcla "optimizada" de dos listas ordenadas de largo n deja de comparar
    cuando a la primera lista le queda un solo elemento, y lo pone al final.
    Cuenta cuántas comparaciones hace en el peor caso. Sin probarla, usa la
    sección 6 de la conferencia 5 para decidir si es correcta, y construye con
    el adversario la entrada en la que falla.

Este módulo tiene:

1. El modelo de comparaciones: los elementos solo se tocan a través de un
   `Oraculo` que cuenta y registra cada pregunta "¿x < y?".
2. Tres mezclas: la estándar (conferencia 5, §6), la "optimizada" del enunciado
   y una variante correcta con inserción binaria.
3. El adversario de la sección 6 de la conferencia 5, generalizado: corre
   cualquier mezcla sobre la entrada intercalada, encuentra los pares de
   vecinos que nunca comparó y construye con ellos las entradas "gemelas".
"""

from dataclasses import dataclass
from itertools import combinations


# ---------------------------------------------------------------------------
# 1. Modelo de comparaciones
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class E:
    """Un elemento: la lista de la que viene, su posición en ella y su valor."""
    lista: str      # "A" o "B"
    i: int          # posición dentro de su lista
    v: int          # valor (solo el oráculo lo mira)

    def __repr__(self):
        return f"{self.lista}{self.i + 1}={self.v}"


class Oraculo:
    """El único acceso a los valores: pregunta '¿x < y?' y registra la pregunta."""

    def __init__(self):
        self.preguntas = []                     # (x, y, respuesta)

    def menor(self, x, y):
        r = x.v < y.v
        self.preguntas.append((x, y, r))
        return r

    @property
    def cuenta(self):
        return len(self.preguntas)


def elementos(A, B):
    """Valores -> elementos con su posición. Las listas deben venir ordenadas."""
    assert list(A) == sorted(A) and list(B) == sorted(B), "precondición: listas ordenadas"
    return ([E("A", i, v) for i, v in enumerate(A)],
            [E("B", j, v) for j, v in enumerate(B)])


# ---------------------------------------------------------------------------
# 2. Las mezclas. Todas reciben (A, B, menor) y devuelven la lista de salida.
# ---------------------------------------------------------------------------
def mezcla_estandar(A, B, menor):
    """La mezcla de la conferencia 5: compara mientras ninguna lista se agote."""
    i = j = 0
    R = []
    while i < len(A) and j < len(B):
        if menor(A[i], B[j]):
            R.append(A[i])
            i += 1
        else:
            R.append(B[j])
            j += 1
    return R + A[i:] + B[j:]


def mezcla_optimizada(A, B, menor):
    """
    La mezcla del enunciado. Igual que la estándar, pero DEJA DE COMPARAR cuando
    a la primera lista le queda un solo elemento: ese elemento se pone AL FINAL
    de la salida, detrás de todo lo que quede de B, sin compararlo con nada.

    Invariante del ciclo: R contiene los i + j menores elementos, ordenados.
    Cada vuelta hace exactamente una comparación y saca un elemento.
    """
    i = j = 0
    R = []
    while len(A) - i >= 2 and j < len(B):       # ← la "optimización": >= 2, no >= 1
        if menor(A[i], B[j]):
            R.append(A[i])
            i += 1
        else:
            R.append(B[j])
            j += 1
    # Al salir: o B se agotó (queda A[i:], correcto), o a A le queda un solo
    # elemento, que se coloca detrás del resto de B sin mirarlo.
    return R + B[j:] + A[i:]


def mezcla_con_insercion_binaria(A, B, menor):
    """
    Una optimización que SÍ es correcta: cuando a A le queda un elemento, en lugar
    de ponerlo al final se lo INSERTA en el resto de B por búsqueda binaria.
    Ahorra comparaciones en muchos casos, pero no en el peor (ver el .md, §6).
    """
    i = j = 0
    R = []
    while len(A) - i >= 2 and j < len(B):
        if menor(A[i], B[j]):
            R.append(A[i])
            i += 1
        else:
            R.append(B[j])
            j += 1
    if len(A) - i == 1 and j < len(B):
        solo = A[i]
        lo, hi = j, len(B)                      # invariante: B[j:lo] < solo <= B[hi:]
        while lo < hi:
            medio = (lo + hi) // 2
            if menor(B[medio], solo):
                lo = medio + 1
            else:
                hi = medio
        return R + B[j:lo] + [solo] + B[lo:]
    return R + B[j:] + A[i:]


MEZCLAS = {
    "estándar": mezcla_estandar,
    "optimizada (enunciado)": mezcla_optimizada,
    "con inserción binaria": mezcla_con_insercion_binaria,
}


def correr(mezcla, A, B):
    """Corre una mezcla sobre valores. Devuelve (valores de la salida, comparaciones)."""
    o = Oraculo()
    a, b = elementos(A, B)
    salida = mezcla(a, b, o.menor)
    return [e.v for e in salida], o.cuenta


# ---------------------------------------------------------------------------
# 3. Entradas
# ---------------------------------------------------------------------------
def intercaladas(n):
    """
    La entrada del adversario (conferencia 5, §6):
        a1 < b1 < a2 < b2 < ... < an < bn      (valores 0, 1, ..., 2n-1)
    A = 0, 2, 4, ...   y   B = 1, 3, 5, ...
    """
    return list(range(0, 2 * n, 2)), list(range(1, 2 * n, 2))


def todas_las_entradas(n):
    """
    Todas las formas de repartir los valores 0..2n-1 entre A y B (C(2n, n) casos).
    Como solo importa el orden relativo, son TODAS las entradas con elementos distintos.
    """
    for subconjunto in combinations(range(2 * n), n):
        A = list(subconjunto)
        s = set(subconjunto)
        B = [x for x in range(2 * n) if x not in s]
        yield A, B


def es_correcta_en(mezcla, A, B):
    salida, _ = correr(mezcla, A, B)
    return salida == sorted(A + B)


# ---------------------------------------------------------------------------
# 4. El adversario de la conferencia 5, §6, generalizado a cualquier mezcla
# ---------------------------------------------------------------------------
def pares_vecinos(n):
    """Los 2n-1 pares de vecinos de la cadena a1<b1<...<an<bn, como pares de valores (k, k+1)."""
    return [(k, k + 1) for k in range(2 * n - 1)]


def pares_comparados(preguntas):
    """Conjunto de pares de VALORES que el algoritmo comparó, como (menor, mayor)."""
    return {tuple(sorted((x.v, y.v))) for x, y, _ in preguntas}


def intercambiar(A, B, k):
    """
    Intercambia los valores k y k+1 (vecinos en la cadena, uno en cada lista).
    Las dos listas siguen ordenadas porque nada queda entre k y k+1.
    """
    def cambia(v):
        return k + 1 if v == k else k if v == k + 1 else v
    A2, B2 = [cambia(v) for v in A], [cambia(v) for v in B]
    assert A2 == sorted(A2) and B2 == sorted(B2), "el intercambio rompió el orden"
    return A2, B2


def posiciones(salida):
    """La salida vista como posiciones (lista, índice): lo único que el algoritmo 'sabe'."""
    return tuple((e.lista, e.i) for e in salida)


def adversario(mezcla, n):
    """
    Corre `mezcla` sobre la entrada intercalada y devuelve un informe:

    - comparados / sin_comparar: qué pares de vecinos preguntó y cuáles nunca.
    - para cada par sin comparar k: la entrada gemela (valores k y k+1
      intercambiados), si el algoritmo hace las MISMAS preguntas con las MISMAS
      respuestas, si produce las mismas posiciones, y en cuál de las dos
      entradas la salida es incorrecta.
    """
    A, B = intercaladas(n)
    o = Oraculo()
    a, b = elementos(A, B)
    salida = mezcla(a, b, o.menor)
    comparados = pares_comparados(o.preguntas)
    sin_comparar = [p for p in pares_vecinos(n) if p not in comparados]

    gemelas = []
    for k, _ in sin_comparar:
        A2, B2 = intercambiar(A, B, k)
        o2 = Oraculo()
        a2, b2 = elementos(A2, B2)
        salida2 = mezcla(a2, b2, o2.menor)
        # mismas preguntas (a las mismas posiciones) con las mismas respuestas
        mismas_preguntas = (
            [((x.lista, x.i), (y.lista, y.i), r) for x, y, r in o.preguntas]
            == [((x.lista, x.i), (y.lista, y.i), r) for x, y, r in o2.preguntas]
        )
        gemelas.append({
            "k": k,
            "entrada": (A2, B2),
            "mismas_preguntas": mismas_preguntas,
            "mismas_posiciones": posiciones(salida) == posiciones(salida2),
            "salida_original": [e.v for e in salida],
            "salida_gemela": [e.v for e in salida2],
            "original_correcta": [e.v for e in salida] == sorted(A + B),
            "gemela_correcta": [e.v for e in salida2] == sorted(A2 + B2),
        })
    return {
        "n": n, "entrada": (A, B), "comparaciones": o.cuenta,
        "comparados": comparados, "sin_comparar": sin_comparar,
        "salida": [e.v for e in salida], "gemelas": gemelas,
    }


# ---------------------------------------------------------------------------
# 5. Generadores de pruebas (¿qué baterías atrapan el error?)
# ---------------------------------------------------------------------------
def gen_al_azar(rng, n):
    """Dos conjuntos disjuntos al azar de n valores cada uno."""
    valores = rng.sample(range(10 * n), 2 * n)
    return sorted(valores[:n]), sorted(valores[n:])


def gen_a_despues_de_b(rng, n):
    """Todo A es mayor que todo B (el 'caso fácil' de listas ya ordenadas una tras otra)."""
    v = sorted(rng.sample(range(10 * n), 2 * n))
    return v[n:], v[:n]


def gen_b_despues_de_a(rng, n):
    """Todo B es mayor que todo A."""
    v = sorted(rng.sample(range(10 * n), 2 * n))
    return v[:n], v[n:]


def gen_maximo_plantado_en_a(rng, n):
    """Al azar, pero forzando que el máximo esté en A (el análogo de la 'mayoría plantada')."""
    A, B = gen_al_azar(rng, n)
    if A[-1] < B[-1]:
        A, B = sorted(A[:-1] + [B[-1]]), sorted(B[:-1] + [A[-1]])
    return A, B


def gen_con_repetidos(rng, n):
    """Valores en {0, 1, 2}: muchos empates."""
    return sorted(rng.choice((0, 1, 2)) for _ in range(n)), sorted(rng.choice((0, 1, 2)) for _ in range(n))


GENERADORES = {
    "dos conjuntos al azar": gen_al_azar,
    "A después de B": gen_a_despues_de_b,
    "B después de A": gen_b_despues_de_a,
    "máximo plantado en A": gen_maximo_plantado_en_a,
    "con repetidos {0,1,2}": gen_con_repetidos,
}


def tasa_de_fallo(mezcla, generador, casos=4000, semilla=5, n_max=12):
    """Fracción de casos (con n al azar entre 1 y n_max) en que la salida NO está ordenada."""
    import random
    rng = random.Random(semilla)
    malos = 0
    for _ in range(casos):
        A, B = generador(rng, rng.randint(1, n_max))
        malos += not es_correcta_en(mezcla, A, B)
    return malos / casos


if __name__ == "__main__":
    print(f"{'n':>3} {'entradas':>9} {'estándar':>9} {'optimizada':>11} {'binaria':>8} {'2n-1':>5} {'2n-2':>5}")
    for n in range(1, 9):
        peor = {nombre: 0 for nombre in MEZCLAS}
        total = 0
        for A, B in todas_las_entradas(n):
            total += 1
            for nombre, m in MEZCLAS.items():
                peor[nombre] = max(peor[nombre], correr(m, A, B)[1])
        print(f"{n:>3} {total:>9} {peor['estándar']:>9} {peor['optimizada (enunciado)']:>11} "
              f"{peor['con inserción binaria']:>8} {2 * n - 1:>5} {2 * n - 2:>5}")
