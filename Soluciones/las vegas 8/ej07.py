import random, math, json
from lib_lv import *

print("=== Ej 7: Las Vegas -> tiempo acotado, con Markov ===")
class Presupuesto(Exception):
    pass

def quicksort_con_tope(A, tope):
    """Quicksort aleatorio que corta si pasa de `tope` comparaciones. Devuelve la lista o None ('no sé')."""
    cuenta = [0]
    def rec(B):
        if len(B) <= 1:
            return list(B)
        x = random.choice(B)
        cuenta[0] += len(B) - 1
        if cuenta[0] > tope:
            raise Presupuesto
        return (rec([b for b in B if b < x]) + [b for b in B if b == x] + rec([b for b in B if b > x]))
    try:
        return rec(A)
    except Presupuesto:
        return None

n = 200
random.seed(70)
A = random.sample(range(10 ** 6), n)
T = 2 * (n + 1) * sum(1 / k for k in range(1, n + 1)) - 4 * n          # esperanza exacta de la sección 5
print(f"  n={n}: T = E[comparaciones] = {T:.1f}")
R = 6000
res = {}
for t in (1.0, 1.1, 1.2, 1.5, 2.0):
    fallos = 0
    for _ in range(R):
        r = quicksort_con_tope(A, t * T)
        if r is None:
            fallos += 1
        else:
            assert r == sorted(A)                 # cuando responde, responde bien
    res[t] = fallos / R
    print(f"  tope = {t:.1f} T: Pr[no sé] medido {fallos/R:.4f}   cota de Markov 1/t = {1/t:.3f}")

# Caso de Markov ajustado: tiempo 1 con prob 1-p y 2T0+1 con prob p, E = T0
print("\n  algoritmo Las Vegas sintético con Markov casi ajustado (E[tiempo] <= T0 = 100, tope 2*T0):")
T0 = 100
p = (T0 - 1) / (2 * T0)
random.seed(7)
def sintetico():
    return 2 * T0 + 1 if random.random() < p else 1
print(f"    E[tiempo] = {1 + 2*T0*p:.1f},  Pr[tiempo > 2 T0] = {p:.4f}  (Markov dice <= 0.5)")
datos = []
M = 200_000
for k in (1, 2, 3, 4, 5, 8):
    fallos = 0
    for _ in range(M // k if k > 1 else M):
        todos = True
        for _ in range(k):
            if sintetico() <= 2 * T0:             # esta repetición terminó dentro del tope
                todos = False
                break
        fallos += todos
    ensayos = M // k if k > 1 else M
    datos.append((k, fallos / ensayos))
    print(f"    k={k}: Pr[las {k} repeticiones dicen 'no sé'] = {fallos/ensayos:.5f}   cota 2^-k = {2**-k:.5f}   p^k = {p**k:.5f}")
json.dump({"quicksort": res, "sintetico": datos}, open("ej07_datos.json", "w"))
# tiempo esperado total si se corta en el primer éxito: <= 2T0 * 1/(1-p)
print(f"    tiempo esperado del algoritmo repetido (para en el primer éxito): <= 2 T0 / (1 - p) = {2*T0/(1-p):.0f}  <= 4 T0 = {4*T0}")
