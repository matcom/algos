import time
from lib_lv import *

def mala_para_medio(n):
    """Permutación de {0..n-1} con la que quicksort (pivote A[len(A)//2]) hace n(n-1)/2 comparaciones.
    Se construye al revés: L_1 = [n-1]; L_m = L_{m-1} con el valor n-m insertado en la posición m//2."""
    L = [n - 1] if n >= 1 else []
    for m in range(2, n + 1):
        L.insert(m // 2, n - m)
    return L

print("n=5:", mala_para_medio(5))
t0 = time.time()
bien = True
for n in range(1, 1001):
    A = mala_para_medio(n)
    assert sorted(A) == list(range(n))
    c = comparaciones(A, medio)
    if c != n * (n - 1) // 2:
        bien = False; print("FALLA en n =", n, c)
print(f"construcción correcta para todo n = 1..1000: {bien}   ({time.time()-t0:.1f} s)")

# el pivote en cada paso es el mínimo del subarreglo actual
def pivotes(A):
    reg = []
    quicksort(A, medio, [0], reg)
    return reg
A = mala_para_medio(12)
reg = pivotes(A)
print("n=12:", A)
print("  pivotes sucesivos y tamaños:", [(x, len(B)) for x, B in reg][:6], "...")
print("  cada pivote es el mínimo del subarreglo:", all(x == min(B) for x, B in reg))

# contraste: misma n con permutaciones al azar y con la entrada ordenada
random.seed(6)
n = 1000
alz = sum(comparaciones(random.sample(range(n), n), medio) for _ in range(20)) / 20
print(f"n=1000: mala = {comparaciones(mala_para_medio(n), medio)}  ordenada = {comparaciones(list(range(n)), medio)}  al azar (media de 20) = {alz:.0f}")
