import sys, random, math
sys.path.insert(0, '.')
from capitulo6_funciones import *
sys.setrecursionlimit(20000)
from fractions import Fraction

# ---- 1) cota de descarte con grupos de g (g impar): al menos ((g+1)/2)(ceil(ceil(n/g)/2) - 2) >= (g+1)n/(4g) - (g+1) son >= x
print("g  suma de fracciones 3(g+1)/(4g)   lado grande de la recursión (3g-1)/(4g)")
for g in (3, 5, 7, 9, 11, 21):
    s = Fraction(3 * (g + 1), 4 * g)
    print(f"{g:>2}  {str(s):>8} = {float(s):.4f}   lado: {Fraction(3*g-1, 4*g)} = {float(Fraction(3*g-1,4*g)):.4f}")

# ---- 2) g = 7: comprobar la cota |cubeta| <= 5n/7 + 8 con muchos repartos al azar y con una entrada construida
def reparto_g(A, g):
    x = pivote(A, [0], g)
    return sum(a < x for a in A), sum(a > x for a in A)
random.seed(8); peor = 0.0; viol = 0
for _ in range(3000):
    n = random.randint(8, 2000)
    A = random.sample(range(10 * n), n)
    lado = max(reparto_g(A, 7))
    viol += lado > 5 * n / 7 + 8
    if n >= 200: peor = max(peor, lado / n)
print("\ng=7: violaciones de 5n/7+8 en 3000 repartos:", viol, "; peor fracción con n>=200:", round(peor, 3), "(5/7 =", round(5/7, 3), ")")
A = construida(7, 201)
print("construida g=7, n =", len(A), ": menores =", reparto_g(A, 7)[0], "=", round(reparto_g(A, 7)[0] / len(A), 3), "n   (cota 5/7 =", round(5/7, 3), ")")

# ---- 3) la recurrencia de la §10 con g=7 (la función cota del capítulo ya usa (g+1)//2 por grupo)
print("\nT(n)/n con la recurrencia exacta:")
print(f"{'n':>11} {'g=3':>7} {'g=5':>7} {'g=7':>7} {'g=9':>7}")
for n in [10**3, 10**4, 10**5, 10**6, 10**7]:
    print(f"{n:>11,} " + " ".join(f"{cota(n, g) / n:>7.2f}" for g in (3, 5, 7, 9)))
print("g=7: T(n) <= 14 n para n < 30 000:", all(cota(n, 7) <= 14 * n for n in range(1, 30000)),
      "  máx T(n)/n =", round(max(cota(n, 7) / n for n in range(1, 30000)), 2))
print("g=5: T(n) <= 20 n para n < 30 000:", all(cota(n, 5) <= 20 * n for n in range(1, 30000)))

# ---- 4) el paso inductivo con g = 7: n >= 126, c >= 14a
print("\npaso inductivo g=7: c(n/7 - 9) >= a n  con c=14a  para n>=126:",
      all(14 * (n / 7 - 9) >= n for n in range(126, 100000)),
      " | falla en n=125?", not (14 * (125 / 7 - 9) >= 125))

# ---- 5) comparaciones medidas (insertion sort en los grupos) por elemento
print("\ncomparaciones por elemento (mediana, al azar / ordenada):")
print(f"{'n':>6} " + " ".join(f"{'g='+str(g)+' azar':>10} {'g='+str(g)+' ord':>10}" for g in (3, 5, 7, 9, 11)))
for n in (1000, 4000, 16000):
    print(f"{n:>6} " + " ".join(f"{comparaciones_por_elemento(g, n, 'azar'):>10.2f} {comparaciones_por_elemento(g, n, 'ordenada'):>10.2f}" for g in (3, 5, 7, 9, 11)))
