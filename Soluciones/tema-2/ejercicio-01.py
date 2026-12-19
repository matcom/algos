"""
Ejercicio 01: comprobación probabilista de un producto de polinomios en Z_p.

Problema: dados A, B y C, decidir si A(x)·B(x) = C(x).

Algoritmo: se sortea r en Z_p y se compara A(r)·B(r) con C(r) (mod p).
  - Si A·B = C, la igualdad se cumple para todo r: respuesta "sí" siempre.
  - Si A·B != C, D = A·B - C es un polinomio no nulo de grado <= d, con a lo
    sumo d raíces en Z_p. Por tanto Pr[error] <= d/p por ronda.
  - Con k rondas independientes, Pr[error] <= (d/p)^k.

Representación: lista de coeficientes [a0, a1, ..., an] (grado creciente),
como en la conferencia 7.

"""

import itertools
import random
from fractions import Fraction


# ---------------------------------------------------------------------------
# Polinomios sobre Z_p
# ---------------------------------------------------------------------------

def ingenua(a, b, p=None):
    """Producto escolar, usado como oráculo (conferencia 7). Si se da p, reduce mod p."""
    c = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            c[i + j] += x * y
    return [x % p for x in c] if p else c


def horner(coef, r, p):
    """Valor de coef(r) mod p con len(coef) multiplicaciones."""
    v = 0
    for c in reversed(coef):
        v = (v * r + c) % p
    return v


def restar(a, b, p):
    """a - b mod p, rellenando con ceros."""
    n = max(len(a), len(b))
    a = a + [0] * (n - len(a))
    b = b + [0] * (n - len(b))
    return [(x - y) % p for x, y in zip(a, b)]


def grado(coef):
    """Grado real (ignora ceros de la cola); el polinomio cero tiene grado -1."""
    for i in range(len(coef) - 1, -1, -1):
        if coef[i] != 0:
            return i
    return -1


def con_raices(raices, p):
    """Coeficientes de (x - r1)(x - r2)...(x - rk) mod p."""
    poli = [1]
    for r in raices:
        poli = ingenua(poli, [(-r) % p, 1], p)
    return poli


# ---------------------------------------------------------------------------
# Algoritmo
# ---------------------------------------------------------------------------

def ronda(A, B, C, p, r):
    """Una ronda con el punto r: compara A(r)·B(r) con C(r) en Z_p."""
    return horner(A, r, p) * horner(B, r, p) % p == horner(C, r, p)


def comprobar(A, B, C, p, k, rng=random):
    """
    Algoritmo Monte Carlo con error de un lado.
    k rondas con puntos NUEVOS e independientes en Z_p.
    Devuelve False ("no": hay testigo r) en cuanto una ronda falla;
    True ("sí") solo si pasa las k rondas.
    """
    return all(ronda(A, B, C, p, rng.randrange(p)) for _ in range(k))


def comprobar_mal(A, B, C, p, k, rng=random):
    """VERSIÓN INCORRECTA: sortea r una sola vez y lo reutiliza en las k rondas."""
    r = rng.randrange(p)
    return all(ronda(A, B, C, p, r) for _ in range(k))


def rondas_necesarias(d, p, delta):
    """Menor k con (d/p)^k < delta, en aritmética exacta (sin floats)."""
    cota = Fraction(d, p)
    k = 1
    while cota ** k >= delta:
        k += 1
    return k


# ---------------------------------------------------------------------------
# Análisis exacto (con p pequeño se pueden recorrer todos los r)
# ---------------------------------------------------------------------------

def puntos_que_pasan(A, B, C, p):
    """Todos los r en Z_p para los que la comprobación dice 'sí'."""
    return [r for r in range(p) if ronda(A, B, C, p, r)]


def main():
    p = 17
    A = [1, 2, 3]            # 1 + 2x + 3x^2
    B = [4, 5]               # 4 + 5x
    C_afirmado = [6, 10, 23, 15]   # lo que dice "alguien"
    d = 3                    # grado del producto: deg A + deg B

    # ------------------------------------------------------------------
    print("=== (a) Comprobación en r = 4 sobre Z_17 ===")
    producto = ingenua(A, B)
    print("A·B sobre Z (oráculo):", producto)
    print("¿Coincide con lo afirmado?", producto == C_afirmado)

    r = 4
    izq = horner(A, r, p) * horner(B, r, p) % p
    der = horner(C_afirmado, r, p)
    print(f"A(4) = {horner(A, r, p)},  B(4) = {horner(B, r, p)},  "
          f"A(4)·B(4) mod 17 = {izq}")
    print(f"C(4) mod 17 = {der}")
    print("Veredicto:", "sí" if izq == der else "NO -> la afirmación es falsa")
    assert (izq, der) == (8, 14)       # valores obtenidos a mano
    assert not ronda(A, B, C_afirmado, p, 4)

    # ------------------------------------------------------------------
    print("\n=== (b) Todos los r que pasan, y la cota d/p ===")
    D = restar(producto, C_afirmado, p)          # A·B - C mod 17
    print("D = A·B - C mod 17 =", D, " de grado", grado(D))
    pasan = puntos_que_pasan(A, B, C_afirmado, p)
    print("r que pasan:", pasan)
    frac = Fraction(len(pasan), p)
    cota = Fraction(d, p)
    print(f"fracción real = {len(pasan)}/{p} = {float(frac):.4f}")
    print(f"cota d/p      = {d}/{p} = {float(cota):.4f}")
    assert pasan == [1, 2]                       # D = (x-1)(x-2)
    # A·B - C = -2 + 3x - x^2 = -(x-1)(x-2) -> [15, 3, 16] mod 17
    assert D[:3] == [15, 3, 16] and grado(D) == 2
    assert D == [(-c) % p for c in con_raices([1, 2], p)] + [0]
    assert frac <= cota
    # deg D = 2, luego con el grado real la cota 2/17 sí se alcanza.
    assert frac == Fraction(grado(D), p)

    # ------------------------------------------------------------------
    print("\n=== (c) Polinomio de grado 3 que pasa con la mayor probabilidad ===")
    # D debe tener 3 raíces distintas en Z_17: se toma (x-1)(x-2)(x-3).
    raices = [1, 2, 3]
    malo = [(x + y) % p for x, y in
            zip(ingenua(A, B, p) + [0], con_raices(raices, p))]
    print("polinomio:", malo, "(grado", grado(malo), ")")
    pasan_malo = puntos_que_pasan(A, B, malo, p)
    print("r que pasan:", pasan_malo, f"-> {len(pasan_malo)}/{p}")
    assert grado(malo) == 3 and malo != [x % p for x in producto + [0]]
    assert pasan_malo == raices
    assert Fraction(len(pasan_malo), p) == cota      # se alcanza la cota

    # Comprobación exhaustiva: ningún polinomio de grado 3 distinto del producto
    # pasa en más de 3 puntos (se recorren los 16·17^3 candidatos).
    prod17 = ingenua(A, B, p)
    mejor, cuantos = 0, 0
    for cand in itertools.product(range(p), repeat=4):
        cand = list(cand)
        if cand[3] == 0 or cand == prod17:
            continue
        n = sum(1 for r in range(p) if ronda(A, B, cand, p, r))
        if n > mejor:
            mejor, cuantos = n, 0
        if n == mejor:
            cuantos += 1
    print(f"máximo de puntos que pasan entre todos los candidatos: {mejor}")
    print(f"candidatos de grado 3 que lo alcanzan: {cuantos}")
    assert mejor == 3
    # C(17,3) ternas de raíces x 15 valores de c (c != 2, para que el grado siga en 3)
    assert cuantos == 680 * 15

    # Afirmaciones falsas sobre Z que la comprobación mod 17 nunca detecta:
    # las que difieren de A·B en un múltiplo de 17 en cada coeficiente.
    invisibles = []
    for cand in itertools.product(*[range(c % p, 34, p) for c in producto]):
        cand = list(cand)
        if cand != producto:
            invisibles.append(cand)
    print(f"\nAfirmaciones falsas sobre Z (coef. en [0,34)) que pasan SIEMPRE: "
          f"{len(invisibles)}")
    print("ejemplo:", invisibles[0])
    for cand in invisibles:
        assert len(puntos_que_pasan(A, B, cand, p)) == p     # pasan con prob. 1
    assert len(invisibles) == 2 ** 4 - 1

    # ------------------------------------------------------------------
    print("\n=== (d) Rondas para bajar el error de 1e-6 ===")
    delta = Fraction(1, 10 ** 6)
    k = rondas_necesarias(d, p, delta)
    print(f"k = {k}")
    print(f"(3/17)^{k}   = {float(cota ** k):.3e}  < 1e-6: {cota ** k < delta}")
    print(f"(3/17)^{k-1} = {float(cota ** (k-1)):.3e}  < 1e-6: {cota ** (k-1) < delta}")
    assert cota ** k < delta <= cota ** (k - 1)
    assert k == 8
    k_real = rondas_necesarias(2, p, delta)
    print(f"(si se supiera que grado(D) = 2, bastarían {k_real} rondas)")

    # Mismo r en todas las rondas frente a r nuevo en cada una (cálculo exacto):
    print("\nProb. de error con el polinomio adversario (3 raíces):")
    print(" k | monedas nuevas | mismo r")
    for kk in range(1, 5):
        nuevas = sum(all(ronda(A, B, malo, p, r) for r in tupla)
                     for tupla in itertools.product(range(p), repeat=kk))
        nuevas = Fraction(nuevas, p ** kk)
        mismo = sum(all(ronda(A, B, malo, p, r) for _ in range(kk))
                    for r in range(p))
        mismo = Fraction(mismo, p)
        print(f" {kk} | {float(nuevas):.6f}       | {float(mismo):.6f}")
        assert nuevas == cota ** kk
        assert mismo == cota          # nunca baja de 3/17

    # ------------------------------------------------------------------
    print("\n=== Prueba contra el oráculo (p grande, polinomios al azar) ===")
    rng = random.Random(7)
    pg = 998244353
    for _ in range(300):
        a = [rng.randrange(pg) for _ in range(rng.randint(1, 30))]
        b = [rng.randrange(pg) for _ in range(rng.randint(1, 30))]
        c = ingenua(a, b, pg)
        assert comprobar(a, b, c, pg, 3, rng)            # AB = C -> siempre "sí"
        c[rng.randrange(len(c))] += rng.randint(1, pg - 1)
        c = [x % pg for x in c]
        assert not comprobar(a, b, c, pg, 3, rng)        # falla con prob. < 1e-20
    print("300 pruebas contra el producto escolar: iguales")

    # Con p = 17 y el polinomio del apartado (c), la versión que reutiliza r
    # falla con probabilidad 3/17 aunque k = 8.
    T = 200_000
    rng = random.Random(1)
    buena = sum(comprobar(A, B, malo, p, 8, rng) for _ in range(T))
    mala = sum(comprobar_mal(A, B, malo, p, 8, rng) for _ in range(T))
    print(f"k = 8, {T} intentos: monedas nuevas pasan {buena}, "
          f"mismo r pasan {mala} (≈ {T * 3 / 17:.0f})")


if __name__ == "__main__":
    main()
