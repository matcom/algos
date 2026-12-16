import math

# ---------- Ej 4: programa de la sección 7 con k = 1, 100 ----------
def mayor_n(costo, presupuesto):
    alto = 2
    while costo(alto) <= presupuesto:
        alto *= 2
    bajo = alto // 2
    while bajo + 1 < alto:
        medio = (bajo + alto) // 2
        if costo(medio) <= presupuesto:
            bajo = medio
        else:
            alto = medio
    return bajo

hora = 3600 * 10**9
c = lambda n: n * math.log2(n)
n1 = mayor_n(c, hora)
n100 = mayor_n(c, hora * 100)
print("n log n: actual", n1, " 100x", n100, " factor", n100 / n1)
for k in (10, 1000):
    print("  k =", k, "factor", mayor_n(c, hora * k) / n1)
# estimación por punto fijo f = 100/(1+log2 f / log2 n)
f = 100.0
for _ in range(20):
    f = 100 / (1 + math.log2(f) / math.log2(n1))
print("estimacion punto fijo f =", f)
# comparación con otros costos
for nombre, cc in {"n": lambda n: n, "n^2": lambda n: n**2, "n^3": lambda n: n**3}.items():
    a, b = mayor_n(cc, hora), mayor_n(cc, hora * 100)
    print(nombre, b / a)

# ---------- Ej 6: coste en bits de Fibonacci ----------
def fib_bits(n):
    a, b = 0, 1
    total = 0
    for _ in range(n):
        total += max(a.bit_length(), b.bit_length())   # coste de la suma ~ bits del mayor
        a, b = b, a + b
    return total, a.bit_length()
for n in (100, 1000, 10000):
    t, bl = fib_bits(n)
    print(f"n={n}: bits(F_n)={bl}  bits/n={bl/n:.4f}  suma bits={t}  t/n^2={t/n**2:.4f}")
print("log2(phi)=", math.log2((1+5**0.5)/2), " log2(phi)/2=", math.log2((1+5**0.5)/2)/2)

# ---------- Ej 7: simulador de la MT incrementadora ----------
delta = {
 ('q0','1'): ('q0','0','L'),
 ('q0','0'): ('qr','1','R'),
 ('q0','_'): ('qr','1','R'),
 ('qr','0'): ('qr','0','R'),
 ('qr','1'): ('qr','1','R'),
 ('qr','_'): ('qf','_','L'),
}
def run(tape_str):
    tape = {i: ch for i, ch in enumerate(tape_str)}   # índice 0 = MSB
    head = len(tape_str) - 1                          # empieza en LSB
    lsb = head
    state, steps = 'q0', 0
    while state != 'qf':
        s = tape.get(head, '_')
        state, w, mv = delta[(state, s)]
        tape[head] = w
        head += 1 if mv == 'R' else -1
        steps += 1
    lo = min(tape); hi = max(tape)
    out = ''.join(tape.get(i, '_') for i in range(lo, hi + 1)).strip('_')
    # el cabezal debe terminar en el LSB (la última celda no blanca)
    last = max(i for i in tape if tape[i] != '_')
    return out, steps, head == last

# todas las entradas hasta 12 bits: pasos == 2t+2
ok = True
for v in range(0, 4096):
    s = bin(v)[2:]
    out, steps, back = run(s)
    t = len(s) - len(s.rstrip('1'))
    ok &= (out == bin(v + 1)[2:]) and (steps == 2 * t + 2) and back
print("TM correcta, pasos=2t+2, cabezal vuelve al LSB:", ok)
for b in (1, 5, 10):
    print("peor caso b =", b, "->", run('1' * b)[1], "pasos (2b+2 =", 2*b+2, ")")

# m incrementos desde 0
def total(m):
    v, tot = 0, 0
    s = '0'
    for _ in range(m):
        out, st, _ = run(s)
        tot += st
        s = out
    return tot
for m in (1, 2, 3, 4, 7, 8, 100, 1000, 1023, 1024):
    s2 = bin(m).count('1')
    print(f"m={m:5}: total={total(m):6}  4m-2*s2(m)={4*m-2*s2:6}")
