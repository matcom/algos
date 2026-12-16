"""Ejercicio 1 del resumen de la Parte II: comprobar un producto de polinomios en Z_p.

Un polinomio se guarda como la lista de sus coeficientes de menor a mayor grado:
[1, 2, 3] es 1 + 2x + 3x².  Todo lo que aquí se calcula se puede comprobar a mano;
el módulo existe para que el texto de ejercicio-01.md no afirme nada que no se haya
ejecutado.  Se corre con `python ejercicio_01.py` y escribe el informe de las cuentas.
"""
from __future__ import annotations

import itertools
import random
from fractions import Fraction
from math import ceil, comb, log10

P = 17                                   # el primo del enunciado
A = [1, 2, 3]                            # 1 + 2x + 3x²
B = [4, 5]                               # 4 + 5x
AFIRMADO = [6, 10, 23, 15]               # lo que afirma "alguien"


# --------------------------------------------------------------------------- #
# Polinomios sobre Z (o Z_p si se pasa p)
# --------------------------------------------------------------------------- #
def recortar(a):
    """Quita los ceros de más arriba, para comparar polinomios y calcular grados."""
    a = list(a)
    while a and a[-1] == 0:
        a.pop()
    return a


def grado(a):
    """Grado del polinomio; el polinomio cero tiene grado -1 por convención."""
    return len(recortar(a)) - 1


def reducir(a, p):
    return recortar([x % p for x in a])


def multiplicar(a, b, p=None):
    """Producto escolar (convolución): n·m multiplicaciones.  Es el oráculo."""
    c = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            c[i + j] += x * y
    return reducir(c, p) if p else c


def restar(a, b, p=None):
    n = max(len(a), len(b))
    a = list(a) + [0] * (n - len(a))
    b = list(b) + [0] * (n - len(b))
    c = [x - y for x, y in zip(a, b)]
    return reducir(c, p) if p else recortar(c)


def sumar(a, b, p=None):
    n = max(len(a), len(b))
    a = list(a) + [0] * (n - len(a))
    b = list(b) + [0] * (n - len(b))
    c = [x + y for x, y in zip(a, b)]
    return reducir(c, p) if p else recortar(c)


def evaluar(a, r, p):
    """Horner módulo p: una multiplicación y una suma por coeficiente."""
    acc = 0
    for coef in reversed(a):
        acc = (acc * r + coef) % p
    return acc


def traza_horner(a, r, p):
    """Los pasos de Horner, para mostrarlos: lista de (cuenta escrita, resultado mod p)."""
    pasos = []
    acc = 0
    for k, coef in enumerate(reversed(a)):
        if k == 0:
            acc = coef % p
            pasos.append((f"{coef}", acc))
        else:
            previo = acc
            acc = (previo * r + coef) % p
            pasos.append((f"{previo}·{r} + {coef} = {previo * r + coef}", acc))
    return pasos


def en_cadena(a):
    """2 - 3x + x^2 como texto, con signos bien puestos, para los informes."""
    salida = ""
    for k, c in enumerate(a):
        if c == 0:
            continue
        mon = "" if k == 0 else ("x" if k == 1 else f"x^{k}")
        mag = "" if (abs(c) == 1 and mon) else str(abs(c))
        termino = f"{mag}{mon}"
        if not salida:
            salida = ("-" if c < 0 else "") + termino
        else:
            salida += (" - " if c < 0 else " + ") + termino
    return salida or "0"


# --------------------------------------------------------------------------- #
# La comprobación del capítulo 15 para polinomios
# --------------------------------------------------------------------------- #
def ronda(a, b, c, r, p):
    """Una ronda con el punto r ya sorteado: "sí" si A(r)·B(r) = C(r) en Z_p."""
    return (evaluar(a, r, p) * evaluar(b, r, p)) % p == evaluar(c, r, p)


def puntos_que_pasan(a, b, c, p):
    """Todos los r de Z_p para los que la ronda dice "sí"."""
    return [r for r in range(p) if ronda(a, b, c, r, p)]


def comprobar(a, b, c, p, k, rng):
    """k rondas con monedas nuevas: "sí" solo si las k dicen "sí"."""
    return all(ronda(a, b, c, rng.randrange(p), p) for _ in range(k))


def comprobar_mismo_r(a, b, c, p, k, rng):
    """El error plantado: UN sorteo reutilizado en las k rondas."""
    r = rng.randrange(p)
    return all(ronda(a, b, c, r, p) for _ in range(k))


def rondas_necesarias(raices, p, error):
    """Menor k con (raices/p)^k < error, con fracciones exactas (sin flotantes)."""
    f = Fraction(raices, p)
    k = 1
    while f ** k >= error:
        k += 1
    return k


def rondas_por_logaritmo(raices, p, error):
    """La misma cuenta con logaritmos: k > log(1/error) / log(p/raices)."""
    return ceil(log10(1 / error) / log10(p / raices))


# --------------------------------------------------------------------------- #
# Enumeración exhaustiva de todas las afirmaciones de grado <= d sobre Z_p
# --------------------------------------------------------------------------- #
def histograma_exhaustivo(a, b, p, d):
    """Para CADA afirmación C' de grado <= d en Z_p[x] distinta de A·B, cuenta en cuántos
    puntos r pasa la ronda.  Devuelve {número de r que pasan: cuántas afirmaciones}."""
    producto = multiplicar(a, b, p)
    producto = producto + [0] * (d + 1 - len(producto))
    cuenta = {}
    for c in itertools.product(range(p), repeat=d + 1):
        if list(c) == producto:
            continue
        pasan = sum(
            1 for r in range(p)
            if (evaluar(a, r, p) * evaluar(b, r, p)) % p == evaluar(list(c), r, p)
        )
        cuenta[pasan] = cuenta.get(pasan, 0) + 1
    return cuenta


def histograma_teorico(p, d):
    """Lo mismo, por inclusión-exclusión, sin enumerar.

    D = AB - C' recorre todos los polinomios NO nulos de grado <= d.  Para un conjunto S
    de s puntos, los D que se anulan en S son los múltiplos de prod(x - a), a en S, por
    un Q de grado <= d - s: p^(d+1-s) polinomios, p^(d+1-s) - 1 no nulos, y ninguno si
    s > d (un no nulo de grado <= d tiene a lo sumo d raíces).  Con Z_s ese número,
        E_j = sum_{s>=j} (-1)^(s-j) C(s, j) C(p, s) Z_s
    es la cantidad de D con exactamente j raíces."""
    def Z(s):
        return p ** (d + 1 - s) - 1 if s <= d else 0
    return {
        j: sum((-1) ** (s - j) * comb(s, j) * comb(p, s) * Z(s) for s in range(j, d + 1))
        for j in range(d + 1)
    }


# --------------------------------------------------------------------------- #
# Informe
# --------------------------------------------------------------------------- #
def informe():
    d = 3
    print("== El producto verdadero (oráculo: convolución escolar) ==")
    AB = multiplicar(A, B)
    print(f"A·B                 = {en_cadena(AB)}")
    print(f"lo que se afirma    = {en_cadena(AFIRMADO)}")
    print(f"D = afirmado - A·B  = {en_cadena(restar(AFIRMADO, AB))}")

    print("\n== (a) La traza en r = 4 ==")
    r = 4
    for nombre, pol in (("A", A), ("B", B), ("afirmado", AFIRMADO)):
        print(f"{nombre}({r}): ", " ; ".join(f"{cuenta} -> {res}" for cuenta, res in traza_horner(pol, r, P)))
    a4, b4, c4 = evaluar(A, r, P), evaluar(B, r, P), evaluar(AFIRMADO, r, P)
    print(f"A(4)·B(4) = {a4}·{b4} = {a4 * b4} = {a4 * b4 % P} (mod 17);   C(4) = {c4}   "
          f"-> {'sí' if ronda(A, B, AFIRMADO, r, P) else 'no'}")

    print("\n== (b) Los 17 valores de r ==")
    print(" r  A(r) B(r) A·B  C(r)  D(r)  veredicto")
    D = restar(AFIRMADO, AB, P)
    for r in range(P):
        a_, b_, c_ = evaluar(A, r, P), evaluar(B, r, P), evaluar(AFIRMADO, r, P)
        print(f"{r:>2}  {a_:>3}  {b_:>3}  {a_ * b_ % P:>3}  {c_:>4}  {evaluar(D, r, P):>4}  "
              f"{'sí' if ronda(A, B, AFIRMADO, r, P) else 'no'}")
    pasan = puntos_que_pasan(A, B, AFIRMADO, P)
    print(f"pasan r = {pasan}: {len(pasan)}/{P} = {len(pasan) / P:.4f};  cota d/p = {d}/{P} = {d / P:.4f}")

    print("\n== (c) La afirmación que alcanza la cota ==")
    cubica = multiplicar([-1, 1], multiplicar([-2, 1], [-3, 1]))          # (x-1)(x-2)(x-3)
    peor = restar(AB, cubica)                                             # A·B - (x-1)(x-2)(x-3)
    print(f"(x-1)(x-2)(x-3) = {en_cadena(cubica)}")
    print(f"C' = A·B - (x-1)(x-2)(x-3) = {en_cadena(peor)}   (mod 17: {en_cadena(reducir(peor, P))})")
    pasan_peor = puntos_que_pasan(A, B, peor, P)
    print(f"grado {grado(reducir(peor, P))}; pasan r = {pasan_peor}: {len(pasan_peor)}/{P}")

    print("\n== (c) Las 17^4 - 1 afirmaciones de grado <= 3, una por una ==")
    exh = histograma_exhaustivo(A, B, P, d)
    teo = histograma_teorico(P, d)
    total = sum(exh.values())
    print(f"{'pasan':>5} {'enumerado':>10} {'teoría':>8} {'fracción':>9}")
    for j in sorted(exh):
        print(f"{j:>5} {exh[j]:>10} {teo[j]:>8} {exh[j] / total:>9.4f}")
    media = sum(j * n for j, n in exh.items()) / total / P
    print(f"total {total} = 17^4 - 1;  fracción media que pasa {media:.5f}  (1/17 = {1 / P:.5f})")

    print("\n== (d) Número de rondas ==")
    err = Fraction(1, 10 ** 6)
    for raices in (3, 2):
        k = rondas_necesarias(raices, P, err)
        print(f"{raices} raíces: k = {k}; "
              f"({raices}/17)^{k - 1} = {float(Fraction(raices, P) ** (k - 1)):.3e}, "
              f"({raices}/17)^{k} = {float(Fraction(raices, P) ** k):.3e}; "
              f"por logaritmos k = {rondas_por_logaritmo(raices, P, 10 ** -6)}")


if __name__ == "__main__":
    informe()
