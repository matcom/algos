import sys; sys.path.insert(0, '.')
exec(open('ex1.py').read().split("cuenta = [0]\nnodos = []")[0])
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
cuenta=[0]; nodos=[]
traza(a_digitos(1234), a_digitos(5678), cuenta, nodos=nodos)
hijos = {i: [] for i in range(len(nodos))}
for i, nd in enumerate(nodos):
    if nd['padre'] is not None: hijos[nd['padre']].append(i)
pos = {}; nxt = [0]
def colocar(i):
    if not hijos[i]:
        pos[i] = (nxt[0], -nodos[i]['prof']); nxt[0] += 1
    else:
        for h in hijos[i]: colocar(h)
        xs = [pos[h][0] for h in hijos[i]]
        pos[i] = (sum(xs)/len(xs), -nodos[i]['prof'])
colocar(0)
fig, ax = plt.subplots(figsize=(13, 5.2))
for i, nd in enumerate(nodos):
    for h in hijos[i]:
        ax.plot([pos[i][0], pos[h][0]], [pos[i][1]-0.12, pos[h][1]+0.12], color="#999", lw=1, zorder=1)
for i, nd in enumerate(nodos):
    p = nodos[nd['padre']]['n'] if nd['padre'] is not None else None
    grande = p is not None and nd['n'] > p/2
    color = "#f4a261" if grande else ("#a8dadc" if nd['n']==1 else "#e9ecef")
    x, y = pos[i]
    ax.text(x, y, f"n={nd['n']}\n{nd['x']}×{nd['y']}", ha="center", va="center", fontsize=7.5,
            bbox=dict(boxstyle="round,pad=0.25", fc=color, ec="#555", lw=0.8), zorder=2)
ax.set_xlim(-0.8, nxt[0]-0.2); ax.set_ylim(-3.6, 0.6); ax.axis("off")
ax.set_title("Ej. 1 — árbol de llamadas de Karatsuba para 1234 × 5678: 25 llamadas, 17 multiplicaciones de un dígito\n"
             "naranja: llamada de tamaño mayor que la mitad del padre (el tercer producto (a+b)(c+d) por el acarreo, o la mitad de arriba si n es impar); celeste: hojas (n=1)", fontsize=9.5)
plt.tight_layout(); plt.savefig("../img/ej1_arbol.png", dpi=140); print("ok")
