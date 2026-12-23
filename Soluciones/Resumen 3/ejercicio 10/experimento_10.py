"""
Imprime todos los números que cita ejercicio-10.md (semillas fijas).  `python3 experimento_10.py`
Los CONTEOS (celdas, asignaciones, nodos) son exactos; los TIEMPOS son de esta máquina y orientativos.
"""
import math
import random
import time
from collections import Counter
from fractions import Fraction

from ejercicio_10 import *

def titulo(s):
    print("\n" + "=" * 8, s)

# ---------------------------------------------------------------- (a)
titulo("(a) la noche de 200 trabajos, m = 4  (semilla 10)")
rng = random.Random(10)
t = duraciones_noche(rng)
L, asign = lpt_asignacion(t, 4)
cargas = [sum(t[j] for j in range(200) if asign[j] == i) for i in range(4)]
print("T =", sum(t), " mayor tarea =", max(t), " T/m =", sum(t) / 4, " cota inferior =", cota_inferior(t, 4))
print("LPT: makespan", L, " cargas", cargas, " Graham (orden de llegada):", graham(t, 4)[0])

titulo("(a) 1000 noches: LPT contra la cota inferior")
filas = bateria_lpt(1000)
cuenta = Counter(a - b for a, b in filas)
print("diferencia LPT - cota:", dict(sorted(cuenta.items())))
print("peor razón certificada L/cota:", float(max(Fraction(a, b) for a, b in filas)))

titulo("(a) la entrada donde LPT alcanza la garantía")
for m in (3, 4, 5):
    tt = peor_lpt(m)
    print(f"m={m}: tareas {tt}  LPT {lpt(tt, m)[0]}  OPT {carga_optima(tt, m)}  "
          f"razón {Fraction(lpt(tt, m)[0], carga_optima(tt, m))}  garantía {Fraction(4,3)-Fraction(1,3*m)}")

titulo("(a) costo del PTAS (m^k asignaciones) con n = 200")
for m in (4, 200):
    for q in (2, 3, 4, 5, 10):
        eps = Fraction(1, q)
        k = k_largas(200, m, eps)
        cota = 1 + (1 - Fraction(1, m)) * eps
        print(f"m={m:3d} eps=1/{q:<2d} k={k:3d}  m^k = 10^{k*math.log10(m):.1f}  cota 1+(1-1/m)eps = {float(cota):.4f}"
              f"  (LPT: {float(Fraction(4,3)-Fraction(1,3*m)):.4f})")

titulo("(a) m = 200")
rng = random.Random(8)
t5 = duraciones_noche(rng, 5000)
print("5000 trabajos, 200 servidores: LPT", lpt(t5, 200)[0], " cota", cota_inferior(t5, 200),
      " razón <=", float(Fraction(lpt(t5, 200)[0], cota_inferior(t5, 200))))
print("garantía LPT con m=200:", float(Fraction(4, 3) - Fraction(1, 600)), " Graham:", float(2 - Fraction(1, 200)))
print("200 trabajos y 200 servidores: LPT =", lpt(duraciones_noche(random.Random(5), 200), 200)[0],
      " mayor tarea =", max(duraciones_noche(random.Random(5), 200)))

# ---------------------------------------------------------------- (b)
titulo("(b) un servidor, W = 480 min  (semilla 11)")
rng = random.Random(11)
dur = duraciones_noche(rng); ben = beneficios_noche(rng, dur)
t0 = time.perf_counter(); val, S = mochila_pesos(dur, ben, 480); t1 = time.perf_counter()
v2, _ = mochila_valores(dur, ben, 480); t2 = time.perf_counter()
print("T =", sum(dur), "min de trabajo contra 480 disponibles;", "beneficio total", sum(ben))
print(f"tabla por pesos : valor {val}, {len(S)} trabajos, {sum(dur[i] for i in S)} min, {celdas_pesos(200,480)} celdas, {t1-t0:.4f} s")
print(f"tabla por valores: valor {v2}, {celdas_valores(ben)} celdas, {t2-t1:.4f} s")
for e in (Fraction(1, 2), Fraction(1, 10)):
    t3 = time.perf_counter(); fv, _ = fptas_mochila(dur, ben, 480, e); t4 = time.perf_counter()
    print(f"FPTAS eps={e}: valor {fv} ({float(Fraction(fv, val)):.4f} del óptimo), {celdas_fptas(dur, ben, 480, e)} celdas, {t4-t3:.3f} s")
print("FPTAS eps=1/100:", celdas_fptas(dur, ben, 480, Fraction(1, 100)), "celdas")
g, Sg = codicioso_densidad(dur, ben, 480)
print(f"goloso por densidad: valor {g} ({float(Fraction(g, val)):.4f} del óptimo)")
rng = random.Random(13); perd = 0; peor = Fraction(1)
for _ in range(1000):
    d_ = duraciones_noche(rng); b_ = beneficios_noche(rng, d_)
    gg = codicioso_densidad(d_, b_, 480)[0]; oo = mochila_pesos(d_, b_, 480)[0]
    perd += gg < oo; peor = min(peor, Fraction(gg, oo))
print(f"1000 noches: el goloso queda por debajo del óptimo en {perd}; peor fracción {float(peor):.4f}")
print("goloso sin razón: W=480, (p=1,v=2), (p=480,v=480):", codicioso_densidad([1, 480], [2, 480], 480)[0], "contra", mochila_pesos([1, 480], [2, 480], 480)[0])

titulo("(b) varios servidores: mochilas sucesivas (heurística, sin garantía del libro)")
rng = random.Random(17); peor = Fraction(1); veces = 0
for _ in range(300):
    m = rng.randint(2, 3); n = rng.randint(m + 1, 7)
    p = [rng.randint(1, 12) for _ in range(n)]; v = [rng.randint(1, 30) for _ in range(n)]
    caps = [rng.randint(5, 20) for _ in range(m)]
    val, _ = mochilas_sucesivas(p, v, caps); opt = mkp_bruta(p, v, caps)
    if opt:
        peor = min(peor, Fraction(val, opt)); veces += val < opt
print(f"300 entradas pequeñas: peor fracción {float(peor):.3f}; dejó de ser óptima en {veces}")
dur2 = duraciones_noche(random.Random(18), 200); ben2 = beneficios_noche(random.Random(19), dur2)
print("4 servidores de 480, 200 trabajos, sucesivas:", mochilas_sucesivas(dur2, ben2, [480] * 4)[0],
      "| cota superior trivial: suma de beneficios =", sum(ben2), "| 1 servidor:", mochila_pesos(dur2, ben2, 480)[0])

# ---------------------------------------------------------------- (c)
titulo("(c) 12 locales  (semilla 21)")
P, d = instancia_locales(random.Random(21), 12)
t0 = time.perf_counter(); c_opt, g_opt = gira_optima(d); t1 = time.perf_counter()
T = prim(d); gd = doble_arbol(d); gc, T2, I, M = christofides_pasos(d)
print(f"Held-Karp: {c_opt:.2f} min, {t1-t0:.3f} s; operaciones 2^n n^2 = {operaciones_held_karp(12)}")
print(f"árbol mínimo {peso_arbol(d,T):.2f} | doble árbol {costo(d,gd):.2f} ({costo(d,gd)/c_opt:.4f}) | Christofides {costo(d,gc):.2f} ({costo(d,gc)/c_opt:.4f}), impares {len(I)}, w(M) {sum(d[a][b] for a,b in M):.2f}")
rng = random.Random(20); pd = pc = 0; sd = sc = 0
for _ in range(20):
    _, dd = instancia_locales(rng, 12); o = held_karp(dd)
    r1, r2 = costo(dd, doble_arbol(dd)) / o, costo(dd, christofides(dd)) / o
    pd, pc, sd, sc = max(pd, r1), max(pc, r2), sd + r1, sc + r2
print(f"20 mapas de 12 locales: doble árbol peor {pd:.3f}, medio {sd/20:.3f}; Christofides peor {pc:.3f}, medio {sc/20:.3f}")

titulo("(c) 120 locales  (semilla 23)")
P, d = instancia_locales(random.Random(23), 120)
t0 = time.perf_counter(); T = prim(d); gd = doble_arbol(d); t1 = time.perf_counter()
gc, T2, M = christofides_edmonds(d); t2 = time.perf_counter()
g2d, g2c = dos_opt(d, gd), dos_opt(d, gc); t3 = time.perf_counter()
wT, wM = peso_arbol(d, T), sum(d[a][b] for a, b in M)
cota = max(wT, 2 * wM)
print(f"w(T) = {wT:.2f}, w(M) = {wM:.2f}, cota inferior max(w(T), 2w(M)) = {cota:.2f}")
print(f"doble árbol {costo(d,gd):.2f} (razón certificada <= {costo(d,gd)/cota:.3f}); {t1-t0:.3f} s")
print(f"vértices de grado impar en el árbol: {2*len(M)}")
print(f"Christofides-Edmonds {costo(d,gc):.2f} (<= {costo(d,gc)/cota:.3f}); {t2-t1:.3f} s")
print(f"+ 2-opt sobre doble árbol {costo(d,g2d):.2f} (<= {costo(d,g2d)/cota:.3f}); sobre Christofides {costo(d,g2c):.2f} (<= {costo(d,g2c)/cota:.3f}); {t3-t2:.3f} s")
ops = operaciones_held_karp(120)
print(f"Held-Karp n=120: {ops:.3e} operaciones = {ops/1e9/(365.25*24*3600):.2e} años a 10^9 op/s; "
      f"cociente con n=12: {ops/operaciones_held_karp(12):.2e}")
print("memoria Held-Karp n=120: 2^119 * 120 =", f"{2**119*120:.2e}", "celdas")
