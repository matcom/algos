"""
Ejercicio 4 del Tema 1: el contador binario en una máquina de Turing.

La pregunta que la conferencia 1 dejó abierta (ejercicio 7): una máquina de Turing de una
cinta que suma 1 a un número escrito en binario, con el cabezal empezando en el bit menos
significativo y VOLVIENDO a él al terminar. ¿Cuántos pasos da una vez? ¿Y m veces seguidas
desde 0? Aquí se usan las herramientas de la conferencia 4 (potencial) para responder.

Este módulo tiene:

1. Un simulador de máquinas de Turing de una cinta (genérico, con ganchos para vigilar
   invariantes en cada paso).
2. La máquina INCREMENTAR (6 transiciones) y dos variantes incorrectas.
3. Las fórmulas que se demuestran en el .md: costo exacto de un incremento 2t+2, costo exacto
   de m incrementos 4m - 2·popcount(m), potencial Φ = 2·(número de unos).

Convenciones de coordenadas: la celda x = -i guarda el bit i (el de peso 2^i). El bit menos
significativo está en x = 0 y el cabezal se mueve a la izquierda (x decrece) para llevar el
acarreo hacia los bits más significativos. Las celdas en blanco guardan "B".
"""

BLANCO = "B"

# ---------------------------------------------------------------------------
# Las máquinas. Cada transición:  (estado, símbolo leído) -> (símbolo escrito, movimiento, estado nuevo)
# ---------------------------------------------------------------------------
INCREMENTAR = {
    # modo acarreo: sube hacia los bits más significativos
    ("inc", "1"): ("0", "L", "inc"),     # 1 + acarreo = 0, el acarreo sigue
    ("inc", "0"): ("1", "R", "ret"),     # 0 + acarreo = 1, el acarreo se acaba: volver
    ("inc", BLANCO): ("1", "R", "ret"),  # el acarreo pasó el bit más significativo: escribir un 1 nuevo
    # modo retorno: ir a la derecha hasta el blanco, y dar un paso atrás
    ("ret", "0"): ("0", "R", "ret"),
    ("ret", "1"): ("1", "R", "ret"),
    ("ret", BLANCO): (BLANCO, "L", "fin"),
}

# Error 1: se "olvida" volver al bit menos significativo. Un solo incremento da el resultado correcto,
# pero el cabezal queda mal puesto para el siguiente.
SIN_RETORNO = {
    ("inc", "1"): ("0", "L", "inc"),
    ("inc", "0"): ("1", "R", "fin"),
    ("inc", BLANCO): ("1", "R", "fin"),
}

# Error 2: se olvida la transición del acarreo que pasa el bit más significativo. La máquina queda
# atascada solo cuando el número es 2^k - 1 (todos unos).
SIN_DESBORDE = {k: v for k, v in INCREMENTAR.items() if k != ("inc", BLANCO)}


# ---------------------------------------------------------------------------
# Cintas
# ---------------------------------------------------------------------------
def cinta_desde_entero(n):
    """La cinta con n en binario, el bit menos significativo en x = 0. (0 se escribe "0".)"""
    bits = bin(n)[2:]
    return {-i: bits[len(bits) - 1 - i] for i in range(len(bits))}


def texto_cinta(cinta):
    """Las celdas no blancas, de izquierda a derecha (el bit más significativo primero)."""
    xs = [x for x, s in cinta.items() if s != BLANCO]
    if not xs:
        return ""
    return "".join(cinta.get(x, BLANCO) for x in range(min(xs), max(xs) + 1))


def decodificar(cinta):
    """
    Valor del número en la cinta, o None si la cinta no tiene la forma correcta: el bit menos
    significativo en x = 0, nada a su derecha, celdas contiguas, solo ceros y unos, y sin ceros
    a la izquierda (salvo el número "0").
    """
    xs = sorted(x for x, s in cinta.items() if s != BLANCO)
    if not xs or xs[-1] != 0 or xs != list(range(xs[0], 1)):
        return None
    texto = "".join(cinta[x] for x in xs)
    if any(c not in "01" for c in texto) or (len(texto) > 1 and texto[0] == "0"):
        return None
    return int(texto, 2)


def valor_sin_validar(cinta):
    """La suma de 2^i sobre los unos en x = -i <= 0 (para los invariantes: no exige forma canónica)."""
    return sum(2 ** (-x) for x, s in cinta.items() if s == "1" and x <= 0)


def unos(cinta):
    return sum(1 for s in cinta.values() if s == "1")


def potencial(cinta):
    """Φ = 2 · (número de unos en la cinta). Es el potencial de la sección 4 del .md."""
    return 2 * unos(cinta)


# ---------------------------------------------------------------------------
# El simulador
# ---------------------------------------------------------------------------
def correr(tabla, cinta, x=0, estado="inc", gancho=None, tope=10 ** 7):
    """
    Corre la máquina hasta el estado "fin" (o hasta atascarse: no hay transición definida,
    estado "atascada"). Cuenta pasos = transiciones ejecutadas. Modifica `cinta`.
    `gancho(estado, x, cinta, pasos)` se llama en la configuración inicial y después de cada paso.
    """
    pasos = 0
    if gancho:
        gancho(estado, x, cinta, pasos)
    while estado != "fin":
        simbolo = cinta.get(x, BLANCO)
        if (estado, simbolo) not in tabla:
            return {"estado": "atascada", "x": x, "pasos": pasos}
        escribe, mueve, estado = tabla[(estado, simbolo)]
        if escribe == BLANCO:
            cinta.pop(x, None)
        else:
            cinta[x] = escribe
        x += 1 if mueve == "R" else -1
        pasos += 1
        if gancho:
            gancho(estado, x, cinta, pasos)
        if pasos > tope:
            raise RuntimeError("la máquina no termina")
    return {"estado": estado, "x": x, "pasos": pasos}


def un_incremento(n, tabla=INCREMENTAR, gancho=None):
    """Aplica la máquina UNA vez a una cinta nueva con n y el cabezal en el bit menos significativo."""
    cinta = cinta_desde_entero(n)
    r = correr(tabla, cinta, 0, "inc", gancho)
    r["cinta"] = cinta
    return r


def incrementos_encadenados(m, tabla=INCREMENTAR, n0=0):
    """
    Aplica la máquina m veces SEGUIDAS sobre la misma cinta y el mismo cabezal (que es el escenario
    de la pregunta: la salida de un incremento es la entrada del siguiente). Devuelve la lista de
    pasos de cada incremento, la cinta, el cabezal, y el índice del primer error (o None).
    """
    cinta = cinta_desde_entero(n0)
    x, pasos_por_incremento, primer_error = 0, [], None
    for i in range(m):
        r = correr(tabla, cinta, x, "inc")
        pasos_por_incremento.append(r["pasos"])
        x = r["x"]
        if primer_error is None and (r["estado"] != "fin" or decodificar(cinta) != n0 + i + 1 or x != 0):
            primer_error = i
        if r["estado"] == "atascada":
            break
    return {"pasos": pasos_por_incremento, "cinta": cinta, "x": x, "primer_error": primer_error}


# ---------------------------------------------------------------------------
# Fórmulas (las que se demuestran en el .md)
# ---------------------------------------------------------------------------
def unos_finales(n):
    """t(n): número de unos al final de n en binario. Es la longitud del acarreo."""
    t = 0
    while n & 1:
        n >>= 1
        t += 1
    return t


def costo_exacto(n):
    """Pasos de INCREMENTAR sobre n: 2·t(n) + 2."""
    return 2 * unos_finales(n) + 2


def total_exacto(m):
    """Pasos totales de m incrementos desde 0:  4m - 2·popcount(m)."""
    return 4 * m - 2 * bin(m).count("1")


def peor_costo_con_k_bits(k):
    """El peor incremento sobre números de k bits: 2k + 2, con n = 2^k - 1."""
    return 2 * k + 2


# ---------------------------------------------------------------------------
# Vigilancia de invariantes, paso a paso
# ---------------------------------------------------------------------------
def gancho_invariantes(n):
    """
    Devuelve un gancho que comprueba, en CADA configuración de una corrida de INCREMENTAR sobre n:

      estado inc  (cabezal en el bit i, x = -i):
          valor(cinta) + 2^i == n + 1      y      los bits 0..i-1 son todos 0
      estado ret  (acarreo terminado):
          valor(cinta) == n + 1            y      todas las celdas de x..0 son no blancas (si x <= 0)
      estado fin:
          valor(cinta) == n + 1            y      el cabezal está en x = 0
    """
    def gancho(estado, x, cinta, pasos):
        v = valor_sin_validar(cinta)
        if estado == "inc":
            i = -x
            assert i >= 0, f"el cabezal en modo acarreo salió por la derecha: x = {x}"
            assert v + 2 ** i == n + 1, f"valor + 2^i = {v} + {2 ** i} != {n + 1}"
            assert all(cinta.get(-j) == "0" for j in range(i)), "los bits 0..i-1 debían ser 0"
        elif estado == "ret":
            assert v == n + 1, f"al volver, el valor es {v} y debía ser {n + 1}"
            if x <= 0:
                assert all(cinta.get(y, BLANCO) != BLANCO for y in range(x, 1)), "hay un blanco entre el cabezal y x = 0"
        elif estado == "fin":
            assert v == n + 1 and x == 0, f"al terminar: valor {v}, cabezal {x}"
    return gancho


def traza_configuraciones(n, tabla=INCREMENTAR):
    """Todas las configuraciones (paso, estado, x, texto de las celdas x = 1 .. -k-1) de un incremento."""
    k = n.bit_length() or 1
    ventana = list(range(1, -k - 2, -1))               # de derecha a izquierda; se muestra de izq. a der.
    filas = []

    def gancho(estado, x, cinta, pasos):
        celdas = [cinta.get(y, BLANCO) for y in sorted(ventana)]
        filas.append((pasos, estado, x, celdas))

    un_incremento(n, tabla, gancho)
    return sorted(ventana), filas


if __name__ == "__main__":
    n = 23
    print(f"INCREMENTAR sobre {n} = {bin(n)[2:]}  (t = {unos_finales(n)}, costo = {costo_exacto(n)})")
    ventana, filas = traza_configuraciones(n)
    for paso, estado, x, celdas in filas:
        marca = ["[" + c + "]" if y == x else " " + c + " " for y, c in zip(ventana, celdas)]
        print(f"paso {paso}:  {estado:>3}  " + "".join(marca))
    print()
    print(f"{'m':>8} {'pasos totales':>14} {'4m - 2·popcount(m)':>20} {'m·(peor incremento)':>20}")
    for m in (1, 2, 3, 4, 7, 8, 100, 1000, 2 ** 16):
        r = incrementos_encadenados(m)
        print(f"{m:>8} {sum(r['pasos']):>14} {total_exacto(m):>20} {m * max(r['pasos']):>20}")
