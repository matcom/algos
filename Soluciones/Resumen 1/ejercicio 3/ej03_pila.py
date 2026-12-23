"""
Ejercicio 3 del Tema 1: una pila con `minimo` en O(1) en el peor caso.

Diseños (todos implementan push, pop, top, minimo, vacia, len):

  A. PilaMinimo            lista enlazada de nodos (valor, mínimo hasta aquí).  EL DISEÑO PRINCIPAL.
                           O(1) en el PEOR caso (no amortizado). Solo necesita comparar.
  B. PilaMinimoAux         pila de datos + pila auxiliar de mínimos (con `estricto=True`
                           es el error clásico de usar `<` en vez de `<=`).
  C. PilaMinimoCodificada  una sola variable extra, guardando 2x - m: necesita ARITMÉTICA.

Errores para estudiar qué ven las pruebas:

  D. PilaMinimoSinRestaurar   una variable `minimo` que se actualiza en push y nunca se restaura en pop.
  E. PilaIngenua              minimo = min(S): O(n), correcta pero cara.

Medición de costo: cada operación de A y E deja en `.costo_ultima` el número de
operaciones primitivas que hizo (lecturas y escrituras de campos, y comparaciones
entre elementos). Es el modelo de la conferencia 1: cada instrucción cuesta 1.
"""

import random


# ---------------------------------------------------------------------------
# Modelo de referencia: la especificación, sin pretensiones de eficiencia
# ---------------------------------------------------------------------------
class ModeloReferencia:
    """La pila como lista. `minimo` recorre todo: es la definición, no el diseño."""

    def __init__(self):
        self.s = []

    def push(self, x):
        self.s.append(x)

    def pop(self):
        return self.s.pop()

    def top(self):
        return self.s[-1]

    def minimo(self):
        return min(self.s)

    def vacia(self):
        return not self.s

    def __len__(self):
        return len(self.s)


# ---------------------------------------------------------------------------
# A. El diseño principal: lista enlazada de pares (valor, mínimo)
# ---------------------------------------------------------------------------
class Nodo:
    __slots__ = ("valor", "minimo", "siguiente")

    def __init__(self, valor, minimo, siguiente):
        self.valor, self.minimo, self.siguiente = valor, minimo, siguiente


class PilaMinimo:
    """
    Representación: cabeza -> N_{k-1} -> ... -> N_1 -> N_0 (N_{k-1} es el tope).
    Cada nodo guarda su valor v_i y m_i.

    INVARIANTE DE REPRESENTACIÓN:   m_i = min(v_0, ..., v_i)   para todo i   (y n = k).

    Costo (primitivas del modelo, en el peor caso, independientes de n):
        push   <= 7  (1 comparación; 5 sobre pila vacía)     pop    = 4  (0 comparaciones)
        top    = 2                          minimo = 2
    """

    def __init__(self):
        self.cabeza = None
        self.n = 0
        self.costo_ultima = 0            # primitivas de la última operación
        self.comparaciones_ultima = 0    # comparaciones entre elementos de la última operación

    def push(self, x):
        c = 1                                            # leer la cabeza
        if self.cabeza is None:
            m, comp = x, 0
        else:
            c += 1                                       # leer cabeza.minimo
            c += 1                                       # la comparación
            comp = 1
            m = x if x < self.cabeza.minimo else self.cabeza.minimo
        self.cabeza = Nodo(x, m, self.cabeza)
        c += 4                                           # 3 escrituras del nodo + 1 de la cabeza
        self.n += 1
        self.costo_ultima, self.comparaciones_ultima = c, comp

    def pop(self):
        if self.cabeza is None:
            raise IndexError("pop sobre una pila vacía")
        nodo = self.cabeza                               # 1 lectura
        self.cabeza = nodo.siguiente                     # 1 lectura + 1 escritura
        self.n -= 1
        # 4 primitivas: leer la cabeza, leer nodo.siguiente, escribir la cabeza, leer nodo.valor
        self.costo_ultima, self.comparaciones_ultima = 4, 0
        return nodo.valor

    def top(self):
        if self.cabeza is None:
            raise IndexError("top sobre una pila vacía")
        self.costo_ultima, self.comparaciones_ultima = 2, 0
        return self.cabeza.valor

    def minimo(self):
        if self.cabeza is None:
            raise IndexError("minimo sobre una pila vacía")
        self.costo_ultima, self.comparaciones_ultima = 2, 0
        return self.cabeza.minimo

    def vacia(self):
        return self.cabeza is None

    def __len__(self):
        return self.n

    # --- el invariante, ejecutable (O(n), solo para pruebas)
    def verificar_invariante(self):
        nodos = []
        p = self.cabeza
        while p is not None:
            nodos.append(p)
            p = p.siguiente
        nodos.reverse()                                  # N_0 ... N_{k-1}
        assert len(nodos) == self.n, "n no coincide con el largo de la lista"
        corriente = None
        for i, nd in enumerate(nodos):
            corriente = nd.valor if i == 0 else min(corriente, nd.valor)
            assert nd.minimo == corriente, f"m_{i} = {nd.minimo} pero min(v_0..v_{i}) = {corriente}"

    def contenido(self):
        """La pila lógica (abstracción): [v_0, ..., v_{k-1}]."""
        out, p = [], self.cabeza
        while p is not None:
            out.append(p.valor)
            p = p.siguiente
        return out[::-1]


# ---------------------------------------------------------------------------
# B. Pila auxiliar de mínimos
# ---------------------------------------------------------------------------
class PilaMinimoAux:
    """
    Dos pilas: S (datos) y M (mínimos). Se empuja a M cuando x <= tope de M, y se
    desapila de M cuando el valor que sale de S es igual al tope de M.

    INVARIANTE:  M = [ s_i : s_i = min(s_0..s_i) ]  (los "récords no estrictos"),
    en orden de abajo hacia arriba. Con `estricto=True` se usa `<` y el invariante se rompe
    en cuanto hay repetidos.
    """

    def __init__(self, estricto=False):
        self.S, self.M, self.estricto = [], [], estricto

    def push(self, x):
        self.S.append(x)
        if not self.M or (x < self.M[-1] if self.estricto else x <= self.M[-1]):
            self.M.append(x)

    def pop(self):
        y = self.S.pop()
        if self.M and y == self.M[-1]:
            self.M.pop()
        return y

    def top(self):
        return self.S[-1]

    def minimo(self):
        return self.M[-1]

    def vacia(self):
        return not self.S

    def __len__(self):
        return len(self.S)


# ---------------------------------------------------------------------------
# C. Una sola variable extra: se guarda 2x - m (necesita aritmética sobre los valores)
# ---------------------------------------------------------------------------
class PilaMinimoCodificada:
    """
    Pila E de enteros y una variable m. La pila lógica es s_0..s_{k-1}; μ_i = min(s_0..s_i).

    INVARIANTE:  m = μ_{k-1};  E[0] = s_0;  y para i >= 1:
                 E[i] = s_i             si s_i >= μ_{i-1}      (entrada "normal")
                 E[i] = 2 s_i - μ_{i-1} si s_i <  μ_{i-1}      (entrada "codificada")
    Consecuencia clave: en el tope, E[top] < m  <=>  la entrada está codificada.

    Solo vale para enteros (usa +, - y *2): sale del modelo de comparaciones.
    """

    def __init__(self):
        self.E, self.m = [], None

    def push(self, x):
        if not self.E:
            self.E.append(x)
            self.m = x
        elif x >= self.m:
            self.E.append(x)
        else:
            self.E.append(2 * x - self.m)               # < x
            self.m = x

    def pop(self):
        y = self.E.pop()
        if y >= self.m:
            valor = y
        else:                                           # codificada: el valor real era el mínimo m
            valor = self.m
            self.m = 2 * self.m - y                     # recupera μ_{i-1}
        if not self.E:
            self.m = None
        return valor

    def top(self):
        y = self.E[-1]
        return y if y >= self.m else self.m

    def minimo(self):
        return self.m

    def vacia(self):
        return not self.E

    def __len__(self):
        return len(self.E)

    def almacenado(self):
        return list(self.E), self.m


# ---------------------------------------------------------------------------
# D. Error: una variable `minimo` que nunca se restaura
# ---------------------------------------------------------------------------
class PilaMinimoSinRestaurar:
    """Actualiza `minimo` en push. En pop no hace nada: el mínimo puede ya no estar."""

    def __init__(self):
        self.S, self.m = [], None

    def push(self, x):
        self.S.append(x)
        self.m = x if self.m is None or x < self.m else self.m

    def pop(self):
        y = self.S.pop()
        if not self.S:
            self.m = None
        return y

    def top(self):
        return self.S[-1]

    def minimo(self):
        return self.m

    def vacia(self):
        return not self.S

    def __len__(self):
        return len(self.S)


# ---------------------------------------------------------------------------
# E. La solución ingenua: minimo recorre todo
# ---------------------------------------------------------------------------
class PilaIngenua:
    def __init__(self):
        self.S = []
        self.costo_ultima = 0

    def push(self, x):
        self.S.append(x)
        self.costo_ultima = 1

    def pop(self):
        self.costo_ultima = 1
        return self.S.pop()

    def top(self):
        self.costo_ultima = 1
        return self.S[-1]

    def minimo(self):
        # n lecturas y n - 1 comparaciones
        self.costo_ultima = 2 * len(self.S) - 1
        return min(self.S)

    def vacia(self):
        return not self.S

    def __len__(self):
        return len(self.S)


# ---------------------------------------------------------------------------
# Costo de un push en un arreglo dinámico que duplica (conferencia 4, sección 1)
# ---------------------------------------------------------------------------
def costos_push_arreglo(n, base=1):
    """
    Costo de cada uno de n pushes en un arreglo dinámico que duplica su capacidad al llenarse:
    `base` (el trabajo normal del push) más `tamano` copias cuando hay que crecer. Amortizado O(1),
    pero hay pushes de O(n). Con base=7 se compara en igualdad de condiciones con PilaMinimo.push.
    """
    capacidad, tamano, costos = 1, 0, []
    for _ in range(n):
        c = base
        if tamano == capacidad:
            c += tamano
            capacidad *= 2
        tamano += 1
        costos.append(c)
    return costos


# ---------------------------------------------------------------------------
# Ejecución de secuencias de operaciones contra el modelo
# ---------------------------------------------------------------------------
def aplicar(pila, op):
    """Aplica ("push", x) o ("pop",) y devuelve el resultado de pop (o None)."""
    if op[0] == "push":
        pila.push(op[1])
        return None
    return pila.pop()


def primer_desacuerdo(fabrica, ops, vigilar=False):
    """
    Corre `ops` sobre una pila nueva y sobre el modelo. Después de cada operación compara
    pop/top/minimo/len/vacia. Devuelve el índice de la primera operación en que difieren
    (o en que la pila lanza una excepción), o None si todo coincide.
    """
    pila, modelo = fabrica(), ModeloReferencia()
    for i, op in enumerate(ops):
        try:
            r_pila = aplicar(pila, op)
            r_modelo = aplicar(modelo, op)
            if r_pila != r_modelo:
                return i
            if vigilar and hasattr(pila, "verificar_invariante"):
                pila.verificar_invariante()
            if len(pila) != len(modelo) or pila.vacia() != modelo.vacia():
                return i
            if not modelo.vacia():
                if pila.top() != modelo.top() or pila.minimo() != modelo.minimo():
                    return i
        except (AssertionError, IndexError, TypeError, ValueError):
            return i
    return None


def generar_secuencia(rng, largo, valores, p_pop=0.35):
    """
    Secuencia aleatoria de `largo` operaciones válidas (no hace pop sobre una pila vacía).
    `valores`: un entero k (los valores salen de range(k), con repetidos) o None (reales
    distintos con probabilidad 1: nunca hay repetidos).
    """
    ops, tamano = [], 0
    for _ in range(largo):
        if tamano > 0 and rng.random() < p_pop:
            ops.append(("pop",))
            tamano -= 1
        else:
            ops.append(("push", rng.random() if valores is None else rng.randrange(valores)))
            tamano += 1
    return ops


def todas_las_secuencias(largo, valores):
    """
    Todas las secuencias VÁLIDAS de exactamente `largo` operaciones con push de `valores`
    y pop (sin pop sobre pila vacía). Con valores = (0, 1, 2) alcanza para todos los
    órdenes relativos con repetidos entre tres elementos.
    """
    def rec(prefijo, tamano, restante):
        if restante == 0:
            yield list(prefijo)
            return
        for v in valores:
            prefijo.append(("push", v))
            yield from rec(prefijo, tamano + 1, restante - 1)
            prefijo.pop()
        if tamano > 0:
            prefijo.append(("pop",))
            yield from rec(prefijo, tamano - 1, restante - 1)
            prefijo.pop()
    yield from rec([], 0, largo)


if __name__ == "__main__":
    p = PilaMinimo()
    print(f"{'operación':>12} {'tope':>5} {'mínimo':>7}   contenido (abajo -> arriba)")
    for op in [("push", 5), ("push", 3), ("push", 7), ("push", 3), ("push", 1),
               ("pop",), ("pop",), ("pop",)]:
        aplicar(p, op)
        nombre = f"push {op[1]}" if op[0] == "push" else "pop"
        pares = [(nd_v, nd_m) for nd_v, nd_m in zip(p.contenido(), [None] * len(p.contenido()))]
        print(f"{nombre:>12} {p.top():>5} {p.minimo():>7}   {p.contenido()}")
        p.verificar_invariante()
