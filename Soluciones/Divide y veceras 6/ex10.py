import sys, random, math, json
sys.set_int_max_str_digits(0)
sys.path.insert(0, '.')
from capitulo6_funciones import a_digitos, a_entero, karatsuba, numero, escolar

def toom3(x, y, cuenta):
    """Toom-3 sobre enteros de Python; cuenta multiplicaciones de un dígito (como el capítulo)."""
    s = -1 if (x < 0) != (y < 0) else 1
    x, y = abs(x), abs(y)
    n = max(len(str(x)), len(str(y)))
    if n <= 2:                                    # base: escolar (n^2 mults de un dígito, como escolar())
        cuenta[0] += len(str(x)) * len(str(y))
        return s * x * y
    m = -(-n // 3)                                # ceil(n/3) dígitos por pedazo
    B = 10 ** m
    x0, x1, x2 = x % B, (x // B) % B, x // (B * B)
    y0, y1, y2 = y % B, (y // B) % B, y // (B * B)
    # 5 evaluaciones de los polinomios X(t)=x2 t^2+x1 t+x0 en t = 0, 1, -1, -2 e infinito
    r0   = toom3(x0, y0, cuenta)                                             # P(0)
    r1   = toom3(x0 + x1 + x2, y0 + y1 + y2, cuenta)                         # P(1)
    rm1  = toom3(x0 - x1 + x2, y0 - y1 + y2, cuenta)                         # P(-1)
    rm2  = toom3(x0 - 2*x1 + 4*x2, y0 - 2*y1 + 4*y2, cuenta)                 # P(-2)
    rinf = toom3(x2, y2, cuenta)                                             # P(inf) = p4
    # interpolación: P(t) = p0 + p1 t + p2 t^2 + p3 t^3 + p4 t^4
    p0, p4 = r0, rinf
    p2 = (r1 + rm1) // 2 - p0 - p4
    t = (r1 - rm1) // 2                           # p1 + p3
    u = rm2 - p0 - 4 * p2 - 16 * p4               # -2 p1 - 8 p3
    assert (u + 2 * t) % 6 == 0
    p3 = -(u + 2 * t) // 6
    p1 = t - p3
    return s * (p0 + p1 * B + p2 * B**2 + p3 * B**3 + p4 * B**4)

random.seed(10)
ok = True
for _ in range(3000):
    a = random.randrange(10 ** random.randint(1, 60)); b = random.randrange(10 ** random.randint(1, 60))
    ok &= toom3(a, b, [0]) == a * b
for a, b in [(0, 0), (0, 5), (999, 999), (10**30, 10**29), (10**30 - 1, 10**30 - 1), (123456789, 987654321)]:
    ok &= toom3(a, b, [0]) == a * b
print("Toom-3: 3000 pares al azar + casos borde, todos iguales al * de Python:", ok)

# los 5 valores y los coeficientes con un ejemplo a mano: x=123456789 = 123·10^6 + 456·10^3 + 789 (m=3)
x, y = 123456789, 987654321
B = 1000
x0, x1, x2 = 789, 456, 123; y0, y1, y2 = 321, 654, 987
print("\nejemplo: x2,x1,x0 =", x2, x1, x0, " y2,y1,y0 =", y2, y1, y0)
r = [x0*y0, (x0+x1+x2)*(y0+y1+y2), (x0-x1+x2)*(y0-y1+y2), (x0-2*x1+4*x2)*(y0-2*y1+4*y2), x2*y2]
print("P(0), P(1), P(-1), P(-2), P(inf) =", r)
print("p0..p4 por convolución directa:", [x0*y0, x0*y1+x1*y0, x0*y2+x1*y1+x2*y0, x1*y2+x2*y1, x2*y2])
c = [0]; assert toom3(x, y, c) == x * y; print("mults de un dígito en este producto de 9 dígitos:", c[0])

# conteos de multiplicaciones de un dígito
print(f"\n{'n':>6} {'n²':>9} {'Karatsuba':>10} {'Toom-3':>9} {'K/n^1.585':>10} {'T3/n^1.465':>11}")
random.seed(6)
filas = []
for k in range(2, 8):
    n = 3 ** k
    X = random.randrange(10 ** (n - 1), 10 ** n); Y = random.randrange(10 ** (n - 1), 10 ** n)
    cK, cT = [0], [0]
    assert a_entero(karatsuba(a_digitos(X), a_digitos(Y), cK)) == X * Y
    assert toom3(X, Y, cT) == X * Y
    filas.append((n, n * n, cK[0], cT[0]))
    print(f"{n:>6} {n*n:>9} {cK[0]:>10} {cT[0]:>9} {cK[0]/n**math.log2(3):>10.2f} {cT[0]/n**math.log(5, 3):>11.2f}")
print("\npendiente local log(cuenta)/log(n) entre n=3^k y 3^(k+1):")
for (n1, _, k1, t1), (n2, _, k2, t2) in zip(filas, filas[1:]):
    print(f"  {n1:>5}->{n2:>5}:  Karatsuba {math.log(k2/k1)/math.log(3):.3f}   Toom-3 {math.log(t2/t1)/math.log(3):.3f}")
print("exponentes teóricos: log2 3 =", round(math.log2(3), 4), "  log3 5 =", round(math.log(5, 3), 4))
json.dump(filas, open("ex10_datos.json", "w"))

print("\nexponente log_k(2k-1) al partir en k pedazos:")
for k in (2, 3, 4, 5, 8, 16, 64):
    print(f"  k={k:>2}: {2*k-1:>3} productos, exponente {math.log(2*k-1, k):.4f}")
