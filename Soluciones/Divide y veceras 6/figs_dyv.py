import sys, json, math
sys.path.insert(0, '.')
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from math import comb, log, log2
from fractions import Fraction
from capitulo6_funciones import cota
OUT = "../img/"

# ---- Ej 2
L = 16; n = 2 ** L
niv = [n / (L - i) for i in range(L)]
fig, ax = plt.subplots(1, 2, figsize=(11, 3.9))
ax[0].bar(range(L), [v / n for v in niv], color="#457b9d")
ax[0].set_xlabel("nivel i"); ax[0].set_ylabel("trabajo del nivel / n")
ax[0].set_title("n = 2¹⁶: el nivel i trabaja n/(L−i)\n(armónico: ni constante ni geométrico)")
Ls = list(range(2, 400))
def H(L): return sum(1 / j for j in range(1, L + 1))
ax[1].plot(Ls, [1 + H(l) for l in Ls], label="T(n)/n = 1 + H_L")
ax[1].plot(Ls, [log(l) + 1.577 for l in Ls], "--", label="ln L + 1.577")
ax[1].plot(Ls, [l for l in Ls], ":", label="L = log₂ n  (caso n log n)")
ax[1].set_yscale("log"); ax[1].set_xlabel("L = log₂ n"); ax[1].set_ylim(1, 500)
ax[1].set_title("Ej. 2: T(n)/n crece como log L = log log n"); ax[1].legend(); ax[1].grid(alpha=.3, which="both")
plt.tight_layout(); plt.savefig(OUT + "ej2_niveles.png", dpi=140); plt.close()

# ---- Ej 4
def trabajo_niveles(x):
    niveles, i = [], 0
    while True:
        w = sum(comb(i, j) * x * (1/3)**j * (2/3)**(i-j) for j in range(i + 1) if x * (1/3)**j * (2/3)**(i-j) >= 1)
        if w == 0: break
        niveles.append(w); i += 1
    return niveles
n = 3 ** 10; w = trabajo_niveles(n)
plt.figure(figsize=(8.5, 3.9))
plt.bar(range(len(w)), [v / n for v in w], color="#2a9d8f")
plt.axvline(log(n, 3), color="#e76f51", ls="--", label="log₃ n = 10: último nivel completo")
plt.axvline(log(n, 1.5), color="#264653", ls=":", label="log₃/₂ n ≈ 27: la rama más larga")
plt.xlabel("nivel i"); plt.ylabel("trabajo del nivel / n")
plt.title("Ej. 4: T(n)=T(n/3)+T(2n/3)+n, n=3¹⁰ — cada nivel completo suma exactamente n")
plt.legend(); plt.tight_layout(); plt.savefig(OUT + "ej4_niveles.png", dpi=140); plt.close()

# ---- Ej 6
ns = [int(10 ** (e / 2)) for e in range(4, 15)]
plt.figure(figsize=(7.5, 4))
for g, c in ((3, "#d62828"), (5, "#457b9d"), (7, "#2a9d8f"), (9, "#6a4c93")):
    plt.plot(ns, [cota(m, g) / m for m in ns], marker="o", ms=3, label=f"g = {g}  (suma de fracciones {Fraction(3*(g+1), 4*g)})", color=c)
plt.xscale("log"); plt.xlabel("n"); plt.ylabel("T(n)/n  (a = 1)")
plt.title("Ej. 6: la recurrencia con grupos de g: se aplana si 3(g+1)/(4g) < 1"); plt.grid(alpha=.3); plt.legend(fontsize=8)
plt.tight_layout(); plt.savefig(OUT + "ej6_grupos.png", dpi=140); plt.close()

# ---- Ej 7
T = {}
for f in ("tiempos_16_256.json", "tiempos_512_1024.json"):
    T.update({int(k): v for k, v in json.load(open(f)).items()})
us = [1, 2, 4, 8, 16, 32, 64, 128]; ns7 = sorted(T)
fig, ax = plt.subplots(1, 2, figsize=(12, 4.2), gridspec_kw={"width_ratios": [1.25, 1]})
M = [[(T[n][str(u)] / T[n]["escolar"]) if str(u) in T[n] else float("nan") for n in ns7] for u in us]
im = ax[0].imshow(M, cmap="RdYlGn_r", vmin=0.5, vmax=2.0, aspect="auto")
for i, u in enumerate(us):
    for j, n in enumerate(ns7):
        v = M[i][j]
        if v == v:
            best = min(T[n][k] for k in T[n] if k != "escolar") == T[n][str(u)]
            ax[0].text(j, i, f"{v:.2f}" + ("★" if best else ""), ha="center", va="center", fontsize=8, fontweight="bold" if best else None)
ax[0].set_xticks(range(len(ns7))); ax[0].set_xticklabels(ns7); ax[0].set_yticks(range(len(us))); ax[0].set_yticklabels(us)
ax[0].set_xlabel("n (dígitos)"); ax[0].set_ylabel("umbral")
ax[0].set_title("tiempo de Karatsuba(umbral) / tiempo de la escolar\n(<1 gana Karatsuba; ★ = mejor umbral para ese n)")
eq = json.load(open("equilibrio_un_nivel.json"))
ax[1].plot([a for a, _, _ in eq], [c / b for a, b, c in eq], marker="o")
ax[1].axhline(1, color="k", lw=.8); ax[1].set_xscale("log"); ax[1].set_xlabel("s (dígitos)")
ax[1].set_ylabel("1 nivel de Karatsuba / escolar"); ax[1].set_title("equilibrio de UN nivel: s* ≈ 40"); ax[1].grid(alpha=.3, which="both")
plt.tight_layout(); plt.savefig(OUT + "ej7_umbral.png", dpi=140); plt.close()

# ---- Ej 8
d8 = json.load(open("ex8_datos.json"))
fig, ax = plt.subplots(1, 2, figsize=(11, 3.9))
ax[0].plot([a for a, *_ in d8], [b for _, b, *_ in d8], marker="o", label="comparaciones del merge")
ax[0].plot([a for a, *_ in d8], [a * log2(a) for a, *_ in d8], "--", label="n log₂ n")
ax[0].set_xscale("log"); ax[0].set_yscale("log"); ax[0].set_xlabel("n"); ax[0].legend(); ax[0].grid(alpha=.3, which="both")
ax[0].set_title("Ej. 8: comparaciones ≈ 0.9·n log₂ n")
pts = [(a, c, d) for a, _, c, d in d8 if d == d]
ax[1].plot([a for a, *_ in d8], [c for _, _, c, _ in d8], marker="o", label="mergesort (s)")
ax[1].plot([a for a, _, _ in pts], [d for _, _, d in pts], marker="s", label="fuerza bruta O(n²) (s)")
ax[1].set_xscale("log"); ax[1].set_yscale("log"); ax[1].set_xlabel("n"); ax[1].legend(); ax[1].grid(alpha=.3, which="both")
ax[1].set_title("tiempo medido")
plt.tight_layout(); plt.savefig(OUT + "ej8_inversiones.png", dpi=140); plt.close()

# ---- Ej 9
d9 = json.load(open("ex9_datos.json"))
plt.figure(figsize=(7, 3.8))
plt.plot([log2(a) for a, _ in d9], [b for _, b in d9], "o", label="máximo de comparaciones medido")
plt.plot([log2(a) for a, _ in d9], [log2(a) + 2 for a, _ in d9], "--", label="log₂ n + 2  (= ⌈log₂ 2n⌉ + 1)")
plt.xlabel("log₂ n"); plt.ylabel("comparaciones"); plt.title("Ej. 9: k-ésimo de dos arreglos ordenados de largo n")
plt.legend(); plt.grid(alpha=.3); plt.tight_layout(); plt.savefig(OUT + "ej9_comparaciones.png", dpi=140); plt.close()

# ---- Ej 10
d10 = json.load(open("ex10_datos.json"))
fig, ax = plt.subplots(1, 2, figsize=(11, 3.9))
nn = [a for a, *_ in d10]
ax[0].plot(nn, [b for _, b, *_ in d10], "o-", label="escolar n²")
ax[0].plot(nn, [c for _, _, c, _ in d10], "s-", label="Karatsuba")
ax[0].plot(nn, [d for *_, d in d10], "^-", label="Toom-3")
ax[0].set_xscale("log"); ax[0].set_yscale("log"); ax[0].set_xlabel("n = 3ᵏ dígitos"); ax[0].set_ylabel("mult. de un dígito")
ax[0].legend(); ax[0].grid(alpha=.3, which="both"); ax[0].set_title("Ej. 10: multiplicaciones de un dígito")
ks = list(range(2, 33))
ax[1].plot(ks, [log(2*k - 1, k) for k in ks], "o-", ms=3)
ax[1].axhline(1, color="k", lw=.8, ls=":")
ax[1].set_xlabel("k (pedazos)"); ax[1].set_ylabel("exponente log_k(2k−1)")
ax[1].set_title("k=2: 1.585 · k=3: 1.465 · k→∞: 1"); ax[1].grid(alpha=.3)
plt.tight_layout(); plt.savefig(OUT + "ej10_toom.png", dpi=140); plt.close()
print("figuras ok")
