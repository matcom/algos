import sys, itertools, random
sys.path.insert(0, '.')
from capitulo6_funciones import *
sys.setrecursionlimit(20000)

def seleccionar_sin_iguales(A, k, cuenta, g=5):
    """§9 pero SOLO dos cubetas: estrictamente menores y estrictamente mayores que x.
       Si k == |menores| devuelve x; si k < |menores| sigue en menores; si no, sigue en
       mayores con k - |menores| - 1."""
    if len(A) <= g:
        return ordenar_grupo(A, cuenta)[k]
    x = pivote(A, cuenta, g)                 # el mismo pivote (mediana de medianas)
    menores = [a for a in A if a < x]
    mayores = [a for a in A if a > x]
    if k == len(menores):
        return x
    if k < len(menores):
        return seleccionar_sin_iguales(menores, k, cuenta, g)
    return seleccionar_sin_iguales(mayores, k - len(menores) - 1, cuenta, g)

def prueba(A, k):
    esperado = sorted(A)[k]
    try:
        obtenido = seleccionar_sin_iguales(list(A), k, [0])
    except Exception as e:
        return "excepción", type(e).__name__, esperado
    return ("ok" if obtenido == esperado else "valor incorrecto"), obtenido, esperado

# 1) con elementos distintos pasa todo (miles de pruebas)
random.seed(1)
malas = 0
for _ in range(5000):
    n = random.randint(1, 200)
    A = random.sample(range(10 * n), n); k = random.randrange(n)
    malas += prueba(A, k)[0] != "ok"
print("5000 instancias con elementos distintos, fallos:", malas)

# 2) búsqueda exhaustiva de la entrada más corta que falla (alfabeto {0,1,2}, todas las k)
for n in range(1, 9):
    fallos = []
    for A in itertools.product(range(3), repeat=n):
        for k in range(n):
            estado, obt, esp = prueba(A, k)
            if estado != "ok": fallos.append((A, k, estado, obt, esp))
    print(f"n = {n}: {len(fallos)} fallos")
    if fallos:
        break
print("primeros fallos con n =", n)
for f in fallos[:6]: print("  A =", list(f[0]), " k =", f[1], "->", f[2], "| obtuvo:", f[3], "| correcto:", f[4])
vi = [f for f in fallos if f[2] == "valor incorrecto"]
print("fallos de tipo 'valor incorrecto':", len(vi), "; ejemplo:", (list(vi[0][0]), vi[0][1], vi[0][3], vi[0][4]) if vi else None)
# la entrada 'canónica' [0]*6
print("[0,0,0,0,0,0], k=1 ->", prueba([0]*6, 1))
print("[0,0,0,0,0,1], k=1 ->", prueba([0,0,0,0,0,1], 1))

# traza de [0,0,0,0,0,1], k=1 con el pivote
A = [0,0,0,0,0,1]; x = pivote(A, [0]); print("pivote de", A, "=", x, "; menores:", [a for a in A if a < x], "; mayores:", [a for a in A if a > x])

# 3) la versión del capítulo (3 cubetas) en las mismas entradas: todo correcto
ok = all(seleccionar(list(A), k, [0]) == sorted(A)[k] for n in range(1, 9) for A in itertools.product(range(3), repeat=n) for k in range(n))
print("versión de la §9 (con iguales) correcta en TODAS las entradas n<=8, alfabeto {0,1,2}:", ok)

# 4) Variante 'iguales a la derecha' (mayores = a >= x quitando UN x): correcta, pero ¿cuesta cuadrático con muchos repetidos?
def seleccionar_iguales_a_la_derecha(A, k, cuenta, g=5):
    if len(A) <= g:
        return ordenar_grupo(A, cuenta)[k]
    x = pivote(A, cuenta, g)
    menores, mayores, visto = [], [], False
    for a in A:
        cuenta[0] += 1
        if a < x: menores.append(a)
        elif a == x and not visto: visto = True
        else: mayores.append(a)
    if k == len(menores): return x
    if k < len(menores): return seleccionar_iguales_a_la_derecha(menores, k, cuenta, g)
    return seleccionar_iguales_a_la_derecha(mayores, k - len(menores) - 1, cuenta, g)

print("\nTodos los elementos iguales, k = n//2: comparaciones")
print(f"{'n':>6} {'3 cubetas (§9)':>15} {'iguales a la derecha':>21} {'cociente/n':>11}")
for n in (100, 200, 400, 800):
    c1, c2 = [0], [0]
    A = [7] * n
    assert seleccionar(A, n // 2, c1) == 7 and seleccionar_iguales_a_la_derecha(A, n // 2, c2) == 7
    print(f"{n:>6} {c1[0]:>15} {c2[0]:>21} {c2[0] / n:>11.1f}")
