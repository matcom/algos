"""Ejercicio 5: detección de ciclos con dos punteros (algoritmo de Floyd).

Una lista enlazada con cola de largo mu y ciclo de largo lam (lam = 0 si no hay
ciclo). Comprueba con asserts:

* el algoritmo dice "hay ciclo" si y solo si lam > 0;
* el invariante (lento = x_i, rápido = x_2i, y no hubo encuentro antes);
* el potencial baja al menos 1 en cada iteración;
* el número de iteraciones es el menor múltiplo de lam que es >= max(mu, 1), y por
  tanto a lo sumo mu + lam <= n; sin ciclo es floor(n / 2);
* la segunda fase encuentra el inicio del ciclo (mu) y la tercera su largo (lam).

También prueba un error plantado: la guarda del ciclo mira solo rapido.sig. Falla
únicamente en listas sin ciclo de largo par, que es el caso de la demostración en que
el rápido se cae de la lista en su primer paso de la iteración.

Uso:  python3 ej05_floyd.py
"""
import random


class Nodo:
    __slots__ = ("id", "sig")

    def __init__(self, i):
        self.id, self.sig = i, None


def construir(mu, lam):
    """Lista x_0 -> x_1 -> ... con cola de mu nodos y ciclo de lam nodos.

    Con lam = 0 la lista tiene mu nodos y termina en None. Devuelve la cabeza."""
    n = mu + lam
    if n == 0:
        return None
    nodos = [Nodo(i) for i in range(n)]
    for a, b in zip(nodos, nodos[1:]):
        a.sig = b
    if lam > 0:
        nodos[-1].sig = nodos[mu]
    return nodos[0]


def floyd(cabeza):
    """Devuelve (hay_ciclo, iteraciones). Velocidades 1 y 2."""
    lento = rapido = cabeza
    i = 0
    while rapido is not None and rapido.sig is not None:
        lento, rapido = lento.sig, rapido.sig.sig
        i += 1
        if lento is rapido:
            return True, i
    return False, i


def floyd_completo(cabeza):
    """Devuelve (mu, lam) con las tres fases, o (n, 0) si no hay ciclo."""
    hay, _ = floyd(cabeza)
    if not hay:
        n, p = 0, cabeza
        while p is not None:
            n, p = n + 1, p.sig
        return n, 0
    lento = rapido = cabeza                    # fase 1 otra vez, para tener el punto
    while True:
        lento, rapido = lento.sig, rapido.sig.sig
        if lento is rapido:
            break
    mu, p = 0, cabeza                          # fase 2: inicio del ciclo
    while p is not lento:
        p, lento, mu = p.sig, lento.sig, mu + 1
    lam, q = 1, lento.sig                      # fase 3: largo del ciclo
    while q is not lento:
        q, lam = q.sig, lam + 1
    return mu, lam


def posicion(i, mu, lam):
    """Índice del nodo x_i en la lista (0..mu+lam-1)."""
    return i if i < mu else mu + (i - mu) % lam


def potencial(i, mu, lam):
    """Phi_i: lo que falta para el encuentro, según la demostración."""
    if i < mu:
        return (mu - i) + lam
    return (i - 2 * i) % lam if lam else 0    # distancia del rápido al lento: (-i) mod lam


def floyd_vigilado(mu, lam):
    """Floyd con el invariante y el potencial comprobados en cada iteración."""
    cabeza = construir(mu, lam)
    lento = rapido = cabeza
    i = 0
    phi_ant = None
    while rapido is not None and rapido.sig is not None:
        lento, rapido = lento.sig, rapido.sig.sig
        i += 1
        # Invariante: lento = x_i, rápido = x_2i (con ciclo; sin ciclo, mientras exista)
        assert lento.id == (posicion(i, mu, lam) if lam else i)
        if rapido is not None:
            assert rapido.id == (posicion(2 * i, mu, lam) if lam else 2 * i)
        if lam:
            phi = potencial(i, mu, lam)
            if phi_ant is not None:
                assert phi <= phi_ant - 1
            phi_ant = phi
            assert (lento is rapido) == (i >= mu and i % lam == 0)
        if lento is rapido:
            return True, i
    return False, i


def menor_multiplo(lam, mu):
    """El menor múltiplo de lam que es >= max(mu, 1)."""
    m = max(mu, 1)
    return -(-m // lam) * lam


def floyd_con_error(cabeza):
    """Error plantado: la guarda solo mira rapido.sig, no rapido."""
    lento = rapido = cabeza
    i = 0
    while rapido.sig is not None:
        lento, rapido = lento.sig, rapido.sig.sig
        i += 1
        if lento is rapido:
            return True, i
    return False, i


def falla(f, cabeza):
    """True si f lanza una excepción o contesta distinto que floyd."""
    try:
        return f(cabeza)[0] != floyd(cabeza)[0]
    except AttributeError:
        return True


GENERADORES = {
    "siempre con ciclo": lambda: (random.randint(0, 50), random.randint(1, 50)),
    "sin ciclo, n impar": lambda: (2 * random.randint(0, 25) + 1, 0),
    "sin ciclo, n al azar": lambda: (random.randint(0, 50), 0),
    "con o sin ciclo (mitad y mitad)": lambda: (random.randint(0, 50),
                                               random.choice([0, random.randint(1, 50)])),
}


def tasa_de_fallos(casos=2000):
    random.seed(9)
    filas = []
    for nombre, gen in GENERADORES.items():
        listas = [construir(*gen()) for _ in range(casos)]
        bien = sum(falla(floyd, c) for c in listas if c is not None)
        mal = sum(falla(floyd_con_error, c) for c in listas if c is not None)
        n = sum(c is not None for c in listas)
        filas.append((nombre, 100 * bien / n, 100 * mal / n))
    return filas


def probar():
    for mu in range(0, 40):
        for lam in range(0, 40):
            if mu + lam == 0:
                assert floyd(None) == (False, 0)
                continue
            hay, it = floyd_vigilado(mu, lam)
            assert hay == (lam > 0)
            if lam:
                assert it == menor_multiplo(lam, mu) <= mu + lam
            else:
                assert it == mu // 2
            assert floyd_completo(construir(mu, lam)) == (mu, lam)
    random.seed(5)
    for _ in range(300):
        mu, lam = random.randint(0, 3000), random.randint(0, 3000)
        if mu + lam:
            hay, it = floyd(construir(mu, lam))
            assert hay == (lam > 0) and it <= mu + lam
            assert floyd_completo(construir(mu, lam)) == (mu, lam)


if __name__ == "__main__":
    probar()
    print("pruebas: todas pasan (mu, lam < 40 con invariante y potencial vigilados, "
          "y 300 listas grandes)\n")

    print("Traza con mu = 3, lam = 5 (posición = índice del nodo)")
    mu, lam = 3, 5
    print(f"{'i':>3} {'lento':>6} {'rápido':>7} {'Phi':>4}")
    for i in range(0, menor_multiplo(lam, mu) + 1):
        print(f"{i:>3} {posicion(i, mu, lam):>6} {posicion(2 * i, mu, lam):>7} "
              f"{potencial(i, mu, lam):>4}")
    print(f"encuentro en la iteración {floyd(construir(mu, lam))[1]}; "
          f"inicio y largo del ciclo: {floyd_completo(construir(mu, lam))}\n")

    print(f"{'mu':>5} {'lam':>5} {'iteraciones':>12} {'mu + lam':>9}")
    for mu, lam in [(0, 1), (0, 10), (10, 0), (11, 0), (7, 3), (9, 3), (1, 100),
                    (100, 1), (500, 500), (1000, 0)]:
        print(f"{mu:>5} {lam:>5} {floyd(construir(mu, lam))[1]:>12} {mu + lam:>9}")
    print()

    print("Error plantado (guarda sin 'rapido is not None'): % de listas que lo atrapan")
    print(f"{'generador':>32} {'correcta':>9} {'con error':>10}")
    for nombre, bien, mal in tasa_de_fallos():
        print(f"{nombre:>32} {bien:>8.1f}% {mal:>9.1f}%")
    # El contraejemplo más chico: la lista de dos nodos sin ciclo
    try:
        floyd_con_error(construir(2, 0))
    except AttributeError as e:
        print(f"contraejemplo mínimo: lista a -> b -> None  ->  {type(e).__name__}")
