
import random
import itertools

from statistics import mean

# REDUCCIÓN 3-SAT -> CONJUNTO INDEPENDIENTE (Capítulo 18, sección 2)
def a_independiente(phi):
    V = [
        (j, i)
        for j in range(len(phi))
        for i in range(3)
    ]

    E = []

    for a, b in itertools.combinations(range(len(V)), 2):
        j1, i1 = V[a]
        j2, i2 = V[b]

        if (
            j1 == j2
            or phi[j1][i1] == -phi[j2][i2]
        ):
            E.append((a, b))

    return V, E, len(phi)



# INDEPENDIENTE_MAX (Capítulo 20, sección 10)

def independiente_max(n, aristas):

    vec = [0] * n

    for a, b in aristas:
        vec[a] |= 1 << b
        vec[b] |= 1 << a

    llamadas = 0

    def caminos_y_ciclos(S, g):
        total, vistos = 0, 0

        for x in range(n):
            if S >> x & 1 and not vistos >> x & 1:

                comp, pila = 0, [x]
                vistos |= 1 << x

                while pila:
                    y = pila.pop()
                    comp |= 1 << y

                    r = vec[y] & S & ~vistos

                    while r:
                        z = (r & -r).bit_length() - 1
                        r &= r - 1
                        vistos |= 1 << z
                        pila.append(z)

                c = bin(comp).count("1")

                e = sum(
                    g[y]
                    for y in range(n)
                    if comp >> y & 1
                ) // 2

                total += c // 2 if e == c else (c + 1) // 2

        return total

    def rec(S):
        nonlocal llamadas
        llamadas += 1

        if not S:
            return 0

        g = {
            x: bin(vec[x] & S).count("1")
            for x in range(n)
            if S >> x & 1
        }

        v = max(g, key=lambda x: g[x])

        if g[v] <= 2:
            return caminos_y_ciclos(S, g)

        sin_v = rec(S & ~(1 << v))

        con_v = 1 + rec(
            S & ~(1 << v) & ~vec[v]
        )

        return max(sin_v, con_v)

    resultado = rec((1 << n) - 1)

    return resultado, llamadas



# GENERACIÓN DE FÓRMULAS 3-SAT ALEATORIAS

def generar_formula(n, m, rng):

    phi = []

    for _ in range(m):

        # Tres variables distintas por cláusula
        variables = rng.sample(range(1, n + 1), 3)

        clausula = [
            v if rng.choice([True, False]) else -v
            for v in variables
        ]

        phi.append(clausula)

    return phi



# FUERZA BRUTA SOBRE 3-SAT

def satisface(phi, asignacion):

    return all(
        any(
            asignacion[abs(l)] == (l > 0)
            for l in clausula
        )
        for clausula in phi
    )


def satisfacible_bruta(phi, n):

    resultado = False

    for bits in itertools.product([False, True], repeat=n):

        asignacion = dict(enumerate(bits, 1))

        if satisface(phi, asignacion):
            resultado = True

    return resultado



# CONSTANTE ALPHA DEL TEOREMA 7

def calcular_alpha():

    alpha = 1.5

    for _ in range(100):

        alpha -= (
            alpha**4 - alpha**3 - 1
        ) / (
            4 * alpha**3 - 3 * alpha**2
        )

    return alpha


# EXPERIMENTO
def experimento(repeticiones=30, semilla=42):

    rng = random.Random(semilla)
    alpha = calcular_alpha()

    print(f"alpha = {alpha:.6f}")
    print(f"Fórmulas por combinación: {repeticiones}")
    print("=" * 105)

    print(
        f"{'n':>3} {'m':>4} {'N=3m':>5} "
        f"{'SAT':>8} {'Llamadas medias':>17} "
        f"{'Mínimo':>9} {'Máximo':>9} "
        f"{'2^n':>8} {'2*alpha^N':>15}"
    )

    print("-" * 105)

    for n in range(3, 7):

        for factor in (2, 4):

            m = factor * n
            N = 3 * m

            llamadas_lista = []
            satisfacibles = 0

            for _ in range(repeticiones):

                # Generar fórmula
                phi = generar_formula(n, m, rng)

                # Comprobar con fuerza bruta
                sat_bruta = satisfacible_bruta(phi, n)

                # Aplicar reducción
                V, E, k = a_independiente(phi)

                # Ejecutar independiente_max
                tamano, llamadas = independiente_max(len(V), E)

                # Decidir mediante conjunto independiente
                sat_reduccion = tamano >= k

                # Verificar que ambos métodos coinciden
                assert sat_bruta == sat_reduccion

                satisfacibles += sat_bruta
                llamadas_lista.append(llamadas)

            # Estadísticas
            promedio = mean(llamadas_lista)
            minimo = min(llamadas_lista)
            maximo = max(llamadas_lista)

            fuerza_bruta = 2**n
            cota_teorica = 2 * alpha**N

            print(
                f"{n:>3} {m:>4} {N:>5} "
                f"{satisfacibles:>3}/{repeticiones:<4} "
                f"{promedio:>17.2f} "
                f"{minimo:>9} {maximo:>9} "
                f"{fuerza_bruta:>8} "
                f"{cota_teorica:>15.2f}"
            )

    print()
    print("Experimento terminado correctamente.")


if __name__ == "__main__":
    experimento(repeticiones=30, semilla=42)
