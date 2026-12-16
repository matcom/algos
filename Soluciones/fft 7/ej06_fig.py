import json, math, random
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from lib_fft import *

res = json.load(open("ej06_resultados.json"))
# datos con las semillas exactas de la conferencia (e par, k=6)
print("Rejilla de la conferencia (semilla 10*e+6), base 10^6, factores al azar:")
for e in range(4, 15, 2):
    N = 2 ** e
    random.seed(10 * e + 6)
    a = [random.randrange(10 ** 6) for _ in range(N // 2)]
    b = [random.randrange(10 ** 6) for _ in range(N // 2)]
    aprox, bueno = con_floats(a, b), exacto(a, b)
    malos = sum(round(x) != y for x, y in zip(aprox, bueno))
    print(f"   N=2^{e:<2}: coeficientes mal = {malos}")

plt.figure(figsize=(7, 4.3))
estilos = {"azar uniforme [0,B)": ("o-", "azar uniforme en [0, B)  (la figura de la §10)"),
           "todo B-1": ("s-", "todos los coeficientes = B−1"),
           "B-1 menos ruido en {0,1}": ("^--", "B−1 menos ruido en {0,1}"),
           "bits {0, B-1} al azar": ("d:", "bits al azar en {0, B−1}")}
for nombre, (est, etiqueta) in estilos.items():
    filas = res[nombre]
    plt.plot([f[0] for f in filas], [f[1] for f in filas], est, label=etiqueta)
plt.axhline(0.5, color="red", lw=1)
plt.text(70, 0.55, "0.5: por encima, el redondeo ya no es de fiar", color="red", fontsize=8)
plt.xscale("log", base=2); plt.yscale("log")
plt.xlabel("N (cada factor tiene N/2 coeficientes)"); plt.ylabel("error máximo antes de redondear")
plt.title("Ej. 6: base 10⁶, entradas peores que las al azar")
plt.grid(True, which="both", alpha=.3); plt.legend(fontsize=8)
plt.tight_layout(); plt.savefig("img/ej06_entradas.png", dpi=140)
print("ok")
