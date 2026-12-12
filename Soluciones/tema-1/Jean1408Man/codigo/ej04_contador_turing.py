"""Ejercicio 4: el contador binario en una máquina de Turing, con potencial.

Simula la máquina de una cinta que suma 1 con el cabezal en el bit menos
significativo (LSB) y vuelve a él. Comprueba, incremento por incremento:

* pasos(x) = 2 t(x) + 2, con t(x) = número de unos finales de x;
* con Phi = 2 * (número de unos en la cinta), el costo amortizado es exactamente 4;
* el total de m incrementos desde 0 es 4m - 2 s2(m) <= 4m;
* el incremento más caro entre los m primeros cuesta 2 floor(log2 m) + 2.

Además simula una variante con el cabezal en el bit MÁS significativo, donde la
amortización no ayuda: cada incremento recorre el número entero.

Uso:  python3 ej04_contador_turing.py
"""
BLANCO = "_"

# delta[(estado, leído)] = (nuevo estado, escrito, movimiento)
MAQUINA_LSB = {
    ("acarreo", "1"): ("acarreo", "0", -1),
    ("acarreo", "0"): ("regreso", "1", +1),
    ("acarreo", BLANCO): ("regreso", "1", +1),
    ("regreso", "0"): ("regreso", "0", +1),
    ("regreso", "1"): ("regreso", "1", +1),
    ("regreso", BLANCO): ("fin", BLANCO, -1),
}

# Variante: el cabezal empieza y termina en el bit más significativo (MSB).
MAQUINA_MSB = {
    ("ir", "0"): ("ir", "0", +1),           # ir hasta el blanco a la derecha del LSB
    ("ir", "1"): ("ir", "1", +1),
    ("ir", BLANCO): ("acarreo", BLANCO, -1),
    ("acarreo", "1"): ("acarreo", "0", -1),
    ("acarreo", "0"): ("volver", "1", -1),
    ("acarreo", BLANCO): ("volver", "1", -1),
    ("volver", "0"): ("volver", "0", -1),   # volver hasta el blanco a la izquierda
    ("volver", "1"): ("volver", "1", -1),
    ("volver", BLANCO): ("fin", BLANCO, +1),
}


class Cinta:
    """Cinta infinita en las dos direcciones: diccionario posición -> símbolo."""

    def __init__(self, palabra="0"):
        # El LSB está en la posición 0 y los bits más significativos a la izquierda.
        self.celdas = {-i: b for i, b in enumerate(reversed(palabra))}

    def leer(self, p):
        return self.celdas.get(p, BLANCO)

    def escribir(self, p, s):
        if s == BLANCO:
            self.celdas.pop(p, None)
        else:
            self.celdas[p] = s

    def palabra(self):
        ps = sorted(self.celdas)
        return "".join(self.celdas[p] for p in ps)

    def unos(self):
        return sum(1 for s in self.celdas.values() if s == "1")


def correr(maquina, cinta, cabezal, estado_inicial, registro=None):
    """Ejecuta hasta el estado 'fin'. Devuelve (pasos, posición final del cabezal)."""
    estado, pasos = estado_inicial, 0
    while estado != "fin":
        leido = cinta.leer(cabezal)
        estado, escrito, mov = maquina[(estado, leido)]
        if registro is not None:
            registro.append((cabezal, leido, escrito))
        cinta.escribir(cabezal, escrito)
        cabezal += mov
        pasos += 1
    return pasos, cabezal


def unos_finales(x):
    t = 0
    while x & 1:
        x >>= 1
        t += 1
    return t


def s2(m):
    return bin(m).count("1")


def potencial(cinta):
    return 2 * cinta.unos()


def contar_lsb(m, vigilar=True):
    """m incrementos desde 0 con la máquina LSB. Devuelve la lista de costos."""
    cinta, costos = Cinta("0"), []
    for x in range(m):
        antes = potencial(cinta)
        pasos, cabezal = correr(MAQUINA_LSB, cinta, 0, "acarreo")
        if vigilar:
            assert cabezal == 0                               # vuelve al LSB
            assert cinta.palabra() == bin(x + 1)[2:]          # suma 1 bien
            assert pasos == 2 * unos_finales(x) + 2
            assert pasos + potencial(cinta) - antes == 4      # amortizado exacto
        costos.append(pasos)
    return costos


def contar_msb(m):
    """m incrementos desde 0 con la variante MSB."""
    cinta, costos = Cinta("0"), []
    cabezal = 0                                               # "0" tiene un solo bit
    for x in range(m):
        pasos, cabezal = correr(MAQUINA_MSB, cinta, cabezal, "ir")
        assert cinta.palabra() == bin(x + 1)[2:]
        assert cabezal == min(cinta.celdas)                   # termina en el MSB
        costos.append(pasos)
    return costos


if __name__ == "__main__":
    # Casos a mano
    for palabra, esperado, pasos_esp in [("0", "1", 2), ("1", "10", 4), ("1011", "1100", 6),
                                         ("111", "1000", 8), ("100", "101", 2)]:
        c = Cinta(palabra)
        pasos, cab = correr(MAQUINA_LSB, c, 0, "acarreo")
        assert (c.palabra(), pasos, cab) == (esperado, pasos_esp, 0), (palabra, c.palabra(), pasos)
    # m incrementos, con todos los invariantes vigilados
    costos = contar_lsb(5000)
    total = 0
    for m in range(1, 5001):
        total += costos[m - 1]
        assert total == 4 * m - 2 * s2(m) <= 4 * m
        assert max(costos[:m]) == 2 * (m.bit_length() - 1) + 2
    print("pruebas: todas pasan (5000 incrementos vigilados paso a paso)\n")

    print("Traza de una aplicación: 1011 + 1 (posición 0 = LSB, negativas a la izquierda)")
    reg = []
    c = Cinta("1011")
    correr(MAQUINA_LSB, c, 0, "acarreo", reg)
    for k, (p, l, e) in enumerate(reg, 1):
        print(f"  paso {k}: posición {p:>2}, lee {l}, escribe {e}")
    print(f"  resultado {c.palabra()}\n")

    print(f"{'x':>4} {'binario':>8} {'t(x)':>5} {'pasos':>6} {'Φ antes':>8} {'Φ después':>10} "
          f"{'amortizado':>11}")
    cinta = Cinta("0")
    for x in range(16):
        antes = potencial(cinta)
        pasos, _ = correr(MAQUINA_LSB, cinta, 0, "acarreo")
        despues = potencial(cinta)
        print(f"{x:>4} {bin(x)[2:]:>8} {unos_finales(x):>5} {pasos:>6} {antes:>8} "
              f"{despues:>10} {pasos + despues - antes:>11}")
    print()

    print(f"{'m':>8} {'total LSB':>10} {'4m - 2 s2(m)':>13} {'total/m':>8} {'más caro':>9}"
          f" {'total MSB':>10} {'MSB/m':>7}")
    for m in [10, 100, 1000, 4096, 10000, 65536]:
        cl = contar_lsb(m, vigilar=False)
        cm = contar_msb(m)
        print(f"{m:>8} {sum(cl):>10,} {4 * m - 2 * s2(m):>13,} {sum(cl) / m:>8.3f} "
              f"{max(cl):>9} {sum(cm):>10,} {sum(cm) / m:>7.2f}")
