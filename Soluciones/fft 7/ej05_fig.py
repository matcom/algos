import json
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
d = json.load(open("ej05_1_2_3_4_5_6_7_8.json"))
ks = [r["k"] for r in d]
fig, ax = plt.subplots(1, 2, figsize=(10, 4))
ax[0].semilogy(ks, [r["err"] for r in d], "o-")
for r in d:
    if r["producto_mal"]:
        ax[0].plot(r["k"], r["err"], "o", color="red")
ax[0].axhline(0.5, color="red", lw=1)
ax[0].text(1, 0.8, "0.5", color="red")
ax[0].set_xlabel("k (base 10ᵏ)"); ax[0].set_ylabel("error máximo antes de redondear")
ax[0].set_title("Error de numpy.fft, 10⁶ dígitos (rojo: producto mal)")
ax[0].grid(True, which="both", alpha=.3)
ax[1].semilogy(ks, [r["cmax"] for r in d], "s-", label="mayor coeficiente del producto")
ax[1].semilogy(ks, [r["C1"] for r in d], "^-", label="C(1) = suma de coeficientes")
ax[1].axhline(2 ** 53, color="gray", ls="--"); ax[1].text(1, 2 ** 53 * 1.5, "2⁵³", color="gray")
ax[1].set_xlabel("k"); ax[1].set_title("Magnitudes frente a 2⁵³"); ax[1].legend(fontsize=8)
ax[1].grid(True, which="both", alpha=.3)
plt.tight_layout(); plt.savefig("img/ej05_error.png", dpi=140); print("ok")
