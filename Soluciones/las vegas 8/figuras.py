import json, math
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from fractions import Fraction as F

# ---- Ej 2 ----
d = json.load(open("ej02_datos.json")); n = d["n"]
k = np.arange(1, n + 1)
plt.figure(figsize=(6.5, 4))
plt.plot(k, d["teo"], "o-", label="teoría 2(H_k + H_{n+1−k}) − 4")
plt.plot(k, d["sim"], "x", ms=8, label="simulación (60 000 corridas)")
plt.axhline(2 * sum(1 / i for i in range(1, n + 1)) - 2, color="gray", ls="--", lw=1)
plt.text(1.2, 2 * sum(1 / i for i in range(1, n + 1)) - 1.75, "2H_n − 2 (rangos extremos)", fontsize=8, color="gray")
plt.xlabel("rango k"); plt.ylabel("E[P_k]"); plt.title(f"Ej. 2: comparaciones esperadas de cada rango, n = {n}")
plt.grid(alpha=.3); plt.legend(fontsize=8); plt.tight_layout(); plt.savefig("img/ej02_rangos.png", dpi=140); plt.close()

# ---- Ej 3 ----
t = json.load(open("ej03_datos.json"))["T_sobre_n"]
ns = np.arange(1, len(t) + 1)
plt.figure(figsize=(6.5, 4))
plt.plot(ns, t, label="T(n)/n exacto (máx. sobre k)")
plt.axhline(2 + 2 * math.log(2), color="green", ls=":", label="2 + 2 ln 2 ≈ 3.386 (mediana, n→∞)")
plt.axhline(4, color="red", ls="--", label="cota del ejercicio: 4")
plt.axhline(8, color="purple", ls="--", label="cota de la conferencia: 8")
plt.xscale("log"); plt.ylim(0, 8.6); plt.xlabel("n"); plt.ylabel("comparaciones esperadas / n")
plt.title("Ej. 3: quickselect, esperanza exacta frente a las cotas"); plt.grid(alpha=.3, which="both"); plt.legend(fontsize=8, loc="center right")
plt.tight_layout(); plt.savefig("img/ej03_quickselect.png", dpi=140); plt.close()

# ---- Ej 5 ----
def tabla(p, m):
    M = np.zeros((p, p))
    for x in range(p):
        for y in range(p):
            if x != y:
                M[x, y] = sum(((a * x) % p) % m == ((a * y) % p) % m for a in range(1, p)) / (p - 1)
    return M
p, m = 13, 11
M = tabla(p, m) * m
fig, ax = plt.subplots(1, 2, figsize=(10, 4.2))
im = ax[0].imshow(M, cmap="RdBu_r", vmin=0, vmax=2)
for x in range(p):
    for y in range(p):
        if x != y and M[x, y] > 1 + 1e-9:
            ax[0].text(y, x, f"{M[x,y]:.1f}", ha="center", va="center", fontsize=6)
ax[0].set_title(f"Pr[choque] · m  (p={p}, m={m}); >1 viola la universalidad")
ax[0].set_xlabel("y"); ax[0].set_ylabel("x"); fig.colorbar(im, ax=ax[0], fraction=.046)
r = json.load(open("ej05_razon_max.json"))
ps = sorted(int(q) for q in r)
ax[1].plot(ps, [r[str(q)][0] for q in ps], "o", label="razón máxima enumerada")
xs = np.linspace(5, 41, 100)
ax[1].plot(xs, 2 * (xs - 2) / (xs - 1), "--", label="2(p−2)/(p−1)")
ax[1].axhline(1, color="red", lw=1); ax[1].text(6, 1.03, "1 = universal", color="red", fontsize=8)
ax[1].set_xlabel("p"); ax[1].set_ylabel("máx Pr[choque] · m"); ax[1].set_ylim(0.9, 2.1)
ax[1].set_title("Mayor razón entre Pr[choque] y 1/m, sin el término b"); ax[1].legend(fontsize=8); ax[1].grid(alpha=.3)
plt.tight_layout(); plt.savefig("img/ej05_sin_b.png", dpi=140); plt.close()

# ---- Ej 7 ----
d = json.load(open("ej07_datos.json"))["sintetico"]
ks = [a for a, _ in d]
plt.figure(figsize=(6.2, 4))
plt.semilogy(ks, [b for _, b in d], "o-", label="medido (algoritmo sintético)")
plt.semilogy(ks, [2.0 ** -k for k in ks], "--", label="cota 2⁻ᵏ")
plt.xlabel("k repeticiones"); plt.ylabel("Pr[todas dicen «no sé»]"); plt.title("Ej. 7: amplificación por repetición")
plt.grid(alpha=.3, which="both"); plt.legend(); plt.tight_layout(); plt.savefig("img/ej07_repeticion.png", dpi=140); plt.close()

# ---- Ej 8 ----
d = json.load(open("ej08_datos.json"))
h = np.array(d["hist"], dtype=float); xs = np.arange(len(h))
plt.figure(figsize=(6.5, 4))
plt.bar(xs, h / h.sum(), width=1.0, color="#9ecae1")
plt.axvline(d["teo"], color="red", label=f"n·H_n = {d['teo']:.1f}")
plt.axvline(d["sim"], color="black", ls=":", label=f"media simulada = {d['sim']:.1f}")
plt.xlim(0, 700); plt.xlabel("peticiones hasta ver las 50 réplicas"); plt.ylabel("frecuencia")
plt.title("Ej. 8: n = 50 réplicas, 200 000 corridas"); plt.legend(); plt.tight_layout(); plt.savefig("img/ej08_replicas.png", dpi=140); plt.close()

# ---- Ej 9 ----
f = json.load(open("ej09_datos.json"))
ns = [x["n"] for x in f]
fig, ax = plt.subplots(1, 2, figsize=(10, 4))
ax[0].errorbar(ns, [x["media"] for x in f], yerr=[[x["media"] - x["minimo"] for x in f], [x["maximo"] - x["media"] for x in f]],
               fmt="o-", capsize=3, label="medido (media, mín–máx de 20)")
ax[0].plot(ns, [x["ref"] for x in f], "s--", label="ln n / ln ln n")
ax[0].plot(ns, [x["x"] for x in f], "^:", label="x tal que x! = n")
ax[0].set_xscale("log"); ax[0].set_xlabel("n"); ax[0].set_ylabel("lista más larga"); ax[0].grid(alpha=.3); ax[0].legend(fontsize=8)
ax[0].set_title("Ej. 9: carga máxima, n claves en n cubetas")
es = np.array([3, 6, 9, 12, 18, 30, 60, 100]); rz = []
for e in es:
    lo, hi = 1.0, 200.0; n_ = 10.0 ** e
    for _ in range(200):
        mid = (lo + hi) / 2
        if math.lgamma(mid + 1) < math.log(n_): lo = mid
        else: hi = mid
    rz.append(lo / (math.log(n_) / math.log(math.log(n_))))
ax[1].plot(np.log10(ns), [x["media"] / x["ref"] for x in f], "o-", label="medido / (ln n/ln ln n)")
ax[1].plot(es, rz, "^:", label="(x! = n) / (ln n/ln ln n)")
ax[1].axhline(1, color="red", lw=1); ax[1].set_xlabel("log₁₀ n"); ax[1].set_ylabel("razón"); ax[1].grid(alpha=.3); ax[1].legend(fontsize=8)
ax[1].set_title("La razón no se estabiliza: tiende a 1 muy despacio")
plt.tight_layout(); plt.savefig("img/ej09_carga_maxima.png", dpi=140); plt.close()
print("ok")
