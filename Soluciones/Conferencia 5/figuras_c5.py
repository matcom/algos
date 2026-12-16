import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch

OUT = "img/"

# ---------- Fig 1 (ej. 1): máx y mín ----------
ns = list(range(2, 41))
plt.figure(figsize=(6.5, 4))
plt.plot(ns, [2*n - 3 for n in ns], "s--", ms=3, label="ingenuo: 2n − 3")
plt.plot(ns, [math.ceil(3*n/2) - 2 for n in ns], "o-", ms=4, label="por parejas: ⌈3n/2⌉ − 2 (óptimo)")
plt.plot(ns, [n - 1 for n in ns], ":", label="solo el máximo: n − 1")
plt.xlabel("n"); plt.ylabel("comparaciones en el peor caso"); plt.grid(alpha=.3); plt.legend()
plt.title("Ej. 1: máximo y mínimo a la vez"); plt.tight_layout()
plt.savefig(OUT + "ej1_maxmin.png", dpi=140); plt.close()

# ---------- Fig 2 (ej. 4): diagramas del algoritmo de la mediana de 5 ----------
def panel(ax, titulo, nodos, aristas, resaltar=None, nota=None):
    ax.set_xlim(0, 4); ax.set_ylim(-0.4, 3.2); ax.axis("off")
    ax.set_title(titulo, fontsize=9)
    for k, (x, y) in nodos.items():
        col = "#f4b6b6" if resaltar and k in resaltar else "#cfe6f2"
        ax.add_patch(plt.Circle((x, y), 0.27, fc=col, ec="k", lw=1))
        ax.text(x, y, k, ha="center", va="center", fontsize=11)
    for u, v in aristas:   # u < v : flecha hacia arriba
        (x1, y1), (x2, y2) = nodos[u], nodos[v]
        dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy)
        ax.add_patch(FancyArrowPatch((x1 + .28*dx/L, y1 + .28*dy/L), (x2 - .28*dx/L, y2 - .28*dy/L),
                                     arrowstyle="-|>", mutation_scale=10, lw=1))
    if nota:
        ax.text(2, -0.3, nota, ha="center", fontsize=8)

fig, axs = plt.subplots(1, 4, figsize=(13, 3.6))
panel(axs[0], "tras 3 comparaciones\n(a:b, c:d, b:d)",
      {"a": (0.5, 0.5), "b": (0.5, 1.5), "d": (1.5, 2.6), "c": (2.5, 0.8), "e": (3.5, 1.5)},
      [("a", "b"), ("b", "d"), ("c", "d")], resaltar={"d"}, nota="d > a, b, c: no es la mediana")
panel(axs[1], "comparo c:e y renombro p<q\n(4ª comparación)",
      {"a": (0.6, 0.6), "b": (0.6, 1.8), "p": (2.8, 0.6), "q": (2.8, 1.8)},
      [("a", "b"), ("p", "q")], nota="mediana = 2º mayor de {a,b,p,q}")
panel(axs[2], "caso b < q  (5ª)\nq es el máximo",
      {"a": (0.6, 0.4), "b": (0.6, 1.4), "p": (2.8, 0.9), "q": (1.7, 2.6)},
      [("a", "b"), ("b", "q"), ("p", "q")], resaltar={"b", "p"}, nota="6ª: respuesta = máx(b, p)")
panel(axs[3], "caso b > q  (5ª)\nb es el máximo",
      {"a": (0.6, 0.9), "p": (2.8, 0.4), "q": (2.8, 1.4), "b": (1.7, 2.6)},
      [("a", "b"), ("p", "q"), ("q", "b")], resaltar={"a", "q"}, nota="6ª: respuesta = máx(a, q)")
plt.suptitle("Ej. 4: mediana de 5 con 6 comparaciones (flecha: menor → mayor)", fontsize=11)
plt.tight_layout(); plt.savefig(OUT + "ej4_mediana5.png", dpi=140); plt.close()

# ---------- Fig 3 (ej. 5): región convexa de una hoja ----------
fig, ax = plt.subplots(figsize=(5.2, 4.6))
ax.axhline(0, lw=0)  # placeholder
import numpy as np
xs = np.linspace(0, 4, 50)
ax.plot(xs, xs, "k-", lw=1.2, label="x_i = x_j (empate)")
ax.fill_between(xs, xs, 4, color="#cfe6f2", alpha=.5)
ax.fill_between(xs, 0, xs, color="#f4d6b6", alpha=.5)
pi, sg = (1, 3), (3, 1)   # π_i<π_j ; σ_i>σ_j
ax.plot(*zip(pi, sg), "r--", lw=1.5)
t = (pi[1] - pi[0]) / ((pi[1] - pi[0]) + (sg[0] - sg[1]))
mid = ((1 - t) * pi[0] + t * sg[0], (1 - t) * pi[1] + t * sg[1])
ax.plot(*pi, "bo"); ax.plot(*sg, "bo"); ax.plot(*mid, "r*", ms=15)
ax.annotate("π", pi, textcoords="offset points", xytext=(-14, 4), fontsize=12)
ax.annotate("σ", sg, textcoords="offset points", xytext=(6, 4), fontsize=12)
ax.annotate("x(t): empate,\nmisma hoja", mid, textcoords="offset points", xytext=(8, -26), fontsize=9, color="r")
ax.set_xlabel("x_i"); ax.set_ylabel("x_j"); ax.set_xlim(0, 4); ax.set_ylim(0, 4)
ax.set_title("Ej. 5: si π y σ comparten hoja, el segmento\nentre ellos (convexo) cruza un empate", fontsize=10)
ax.legend(loc="lower right", fontsize=8); plt.tight_layout()
plt.savefig(OUT + "ej5_convexa.png", dpi=140); plt.close()

# ---------- Fig 4 (ej. 7): radix vs cota de comparaciones ----------
n = 2**20; d = 20
bs = list(range(1, 257))
radix = [math.ceil(b / d) * (2 * n + 2**d) for b in bs]
info = math.lgamma(n + 1) / math.log(2)
plt.figure(figsize=(6.5, 4))
plt.step(bs, radix, where="post", label="radix sort: ⌈b/20⌉·(2n + 2²⁰) pasos")
plt.axhline(info, color="r", ls="--", label="cota de comparaciones ⌈log₂ n!⌉")
plt.axvline(64, color="gray", ls=":", label="w = 64 bits")
plt.xlabel("b (bits por clave)"); plt.ylabel("pasos / comparaciones"); plt.title("Ej. 7: n = 2²⁰")
plt.grid(alpha=.3); plt.legend(fontsize=8); plt.tight_layout()
plt.savefig(OUT + "ej7_radix.png", dpi=140); plt.close()

# ---------- Fig 5 (ej. 8): brecha ----------
ns = np.logspace(1, 7, 60)
brecha = [math.lgamma(k + 1) / math.log(2) - (k * math.log2(k) - 2 * k) for k in ns]
fig, ax = plt.subplots(1, 2, figsize=(11, 4))
ax[0].loglog(ns, [k * math.log2(k) - 2 * k for k in ns], label="n log₂ n − 2n (afirmación)")
ax[0].loglog(ns, [math.lgamma(k + 1) / math.log(2) for k in ns], "--", label="log₂ n! (cota mínima)")
ax[0].set_xlabel("n"); ax[0].set_ylabel("comparaciones"); ax[0].legend(); ax[0].grid(alpha=.3, which="both")
ax[1].semilogx(ns, [b / k for b, k in zip(brecha, ns)], label="(log₂ n! − (n log₂ n − 2n)) / n")
ax[1].axhline(2 - 1 / math.log(2), color="r", ls=":", label="límite 2 − log₂ e ≈ 0,557")
ax[1].set_xlabel("n"); ax[1].set_ylim(0, 1); ax[1].legend(); ax[1].grid(alpha=.3)
plt.suptitle("Ej. 8: la afirmación queda siempre por debajo de la cota", fontsize=11)
plt.tight_layout(); plt.savefig(OUT + "ej8_brecha.png", dpi=140); plt.close()
print("ok")
