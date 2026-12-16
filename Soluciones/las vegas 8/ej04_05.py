import json
from fractions import Fraction as F

def es_primo(q):
    return q > 1 and all(q % d for d in range(2, int(q ** 0.5) + 1))

# ---------------- Ej 4: la familia con a = 0 permitido ----------------
print("=== Ej 4 ===")
def prob_a0(p, m, x, y):
    """Pr de choque con a en {0..p-1}, b en {0..p-1}: enumeración completa."""
    c = 0
    for a in range(p):
        for b in range(p):
            c += ((a * x + b) % p) % m == ((a * y + b) % p) % m
    return F(c, p * p)

def q_formula(p, m):                 # fracción de (r,s), r != s, con r ≡ s (mod m)
    clases = [len(range(c, p, m)) for c in range(m)]
    return F(sum(n * (n - 1) for n in clases), p * (p - 1))

# caso concreto
p, m = 5, 2
print(f"  p={p}, m={m}, x=0, y=1: Pr[choque] = {prob_a0(p, m, 0, 1)} = {float(prob_a0(p, m, 0, 1)):.3f}  > 1/m = {1/m}")
print("  todas las parejas dan lo mismo:", len({prob_a0(p, m, x, y) for x in range(p) for y in range(p) if x != y}) == 1)
# formula Pr = 1/p + (1-1/p) q  y cota <= 1/m + 1/p, para muchos (p, m)
mal = 0; viol = 0; tot = 0
for p in [q for q in range(3, 60) if es_primo(q)]:
    for m in range(2, p):
        x, y = 0, 1
        pr = prob_a0(p, m, x, y)
        assert pr == F(1, p) + (1 - F(1, p)) * q_formula(p, m)
        assert pr <= F(1, m) + F(1, p)
        assert q_formula(p, m) <= F(1, m)
        tot += 1; viol += pr > F(1, m)
print(f"  formula Pr = 1/p + (1-1/p) q  y cota 1/m+1/p comprobadas en {tot} pares (p, m), p primo < 60")
ok_exacta = all(prob_a0(p, m, 0, 1) == F(1, m) + F((p % m) * (m - p % m), m * p * p)
                for p in [q for q in range(3, 40) if es_primo(q)] for m in range(2, p))
print("  formula exacta Pr = 1/m + s(m-s)/(m p^2), s = p mod m:", ok_exacta)
print(f"  universal (Pr <= 1/m) solo en {tot - viol} de {tot} casos; no universal en {viol}")
ej = [(p, m) for p in [q for q in range(3, 60) if es_primo(q)] for m in range(2, p) if prob_a0(p, m, 0, 1) <= F(1, m)]
print("  casos donde SI cumple Pr<=1/m con a=0 permitido:", ej[:10])
for p, m in [(5, 2), (5, 3), (5, 4), (7, 2), (11, 3), (13, 5)]:
    pr = prob_a0(p, m, 0, 1)
    print(f"    p={p:2} m={m}: Pr = {pr} = {float(pr):.4f}  1/m = {1/m:.4f}  1/m + 1/p = {1/m + 1/p:.4f}")

# ---------------- Ej 5: sin el término b ----------------
print("\n=== Ej 5 ===")
def tabla(p, m):
    """probabilidad exacta de choque de cada par x<y en {0..p-1} para h_a(x) = (a x mod p) mod m, a=1..p-1."""
    res = {}
    for x in range(p):
        for y in range(x + 1, p):
            c = sum(((a * x) % p) % m == ((a * y) % p) % m for a in range(1, p))
            res[(x, y)] = F(c, p - 1)
    return res

mejor = (F(0), None); filas = []
no_univ = 0; total = 0
for p in (5, 7, 11, 13):
    for m in range(2, p):
        T = tabla(p, m)
        (x, y), pr = max(T.items(), key=lambda kv: kv[1])
        razon = pr * m
        total += 1; no_univ += pr > F(1, m)
        filas.append((p, m, x, y, pr, razon))
        if razon > mejor[0]:
            mejor = (razon, (p, m, x, y, pr))
print(f"  (p,m) con algún par que pasa de 1/m: {no_univ} de {total}")
print("  mayor razón Pr*m para cada p:")
for p in (5, 7, 11, 13):
    f = max((r for r in filas if r[0] == p), key=lambda r: r[5])
    print(f"    p={p:2}: m={f[1]}, par ({f[2]},{f[3]}), Pr = {f[4]} = {float(f[4]):.4f},  1/m = {1/f[1]:.4f},  razón = {float(f[5]):.3f}")
print("  mejor global:", mejor[0], "=", float(mejor[0]), mejor[1])
# ejemplo pequeño explícito: p=5, m=3, par (1,4)
p, m = 5, 3
print(f"  ejemplo p=5, m=3, par (1,4): a=1..4 -> h(1)={[((a*1)%p)%m for a in range(1,p)]}, h(4)={[((a*4)%p)%m for a in range(1,p)]}"
      f"  -> Pr = {tabla(p, m)[(1, 4)]} > 1/m = 1/3")
# familia general: par (1, p-1) con m = p-2 da 2/(p-1)
print("  par (1,p-1), m=p-2 da Pr = 2/(p-1) y razón 2(p-2)/(p-1):",
      all(tabla(p, p - 2)[(1, p - 1)] == F(2, p - 1) for p in (5, 7, 11, 13, 17, 19, 23)))
# pares (0,y) nunca pasan de 1/m
ok0 = all(tabla(p, m)[(0, y)] <= F(1, m) for p in (5, 7, 11, 13) for m in range(2, p) for y in range(1, p))
print("  los pares (0, y) nunca pasan de 1/m:", ok0)
# barrido más amplio (más allá de lo pedido) para ver el comportamiento de la razón máxima
print("  razón máxima Pr*m sobre todos los m y todos los pares, p primo hasta 41:")
mx = {}
for p in [q for q in range(5, 42) if es_primo(q)]:
    best = max(((max(tabla(p, m).values()) * m), m) for m in range(2, p))
    mx[p] = best
    print(f"     p={p:2}: razón máxima {float(best[0]):.4f} en m={best[1]}   (2(p-2)/(p-1) = {2*(p-2)/(p-1):.4f})")
json.dump([(p, m, x, y, float(pr), float(r)) for p, m, x, y, pr, r in filas], open("ej05_datos.json", "w"))
json.dump({str(p): [float(v[0]), v[1]] for p, v in mx.items()}, open("ej05_razon_max.json", "w"))
