"""Ejercicio 11 (tema 2, clase 4): Belady en O(m log k).

* `siguientes(seq)`: para cada posición t, la posición del próximo pedido de seq[t]
  (o m si no se vuelve a pedir), en O(m) con una pasada de derecha a izquierda.
* `MonticuloIndexado`: montículo de máximos con cambio de clave, con la posición de cada
  elemento guardada en un diccionario. Clave = (próximo pedido, -elemento), para
  desempatar igual que `max(sorted(cache), ...)` del capítulo.
* `belady_rapido(seq, k)`: la regla de Belady con esas dos piezas, O(m log k).
Se compara contra `simular(seq, k, belady)` del capítulo (mismos fallos y misma caché
después de cada pedido) y contra el oráculo `fallos_optimos`, y se miden los tiempos de
los dos para m = 10^3, 10^4, 10^5 en tres cargas de pedidos.
"""
import builtins
import itertools
import math
import os
import random
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter

_SALIDA = []


def print(*a, **k):                      # imprime y guarda en salida.txt
    texto = " ".join(str(x) for x in a)
    _SALIDA.append(texto)
    builtins.print(texto, flush=True)


OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: rojo = `simular` del capítulo, azul = Belady rápido, verde = acierto,
# naranja = elemento desalojado (la raíz del montículo), gris = resto.
ROJO, AZUL, VERDE, NARANJA, GRIS = "#d64545", "#2f6fdd", "#2e9e5b", "#e08a1e", "#c9d1da"


# --- código del capítulo (§6 y §7) -------------------------------------------
def fallos_optimos(seq, k):
    estados = {frozenset(): 0}
    for x in seq:
        nuevos = {}
        for c, f in estados.items():
            if x in c:
                opciones = [(c, f)]
            elif len(c) < k:
                opciones = [(c | {x}, f + 1)]
            else:
                opciones = [((c - {y}) | {x}, f + 1) for y in c]
            for c2, f2 in opciones:
                nuevos[c2] = min(f2, nuevos.get(c2, f2))
        estados = nuevos
    return min(estados.values())


def proximo(seq, t, x):
    for s in range(t + 1, len(seq)):
        if seq[s] == x:
            return s
    return math.inf


def belady(seq, t, cache, ultimo, entrada):
    return max(sorted(cache), key=lambda y: proximo(seq, t, y))


def simular(seq, k, regla):
    cache, ultimo, entrada, historia = set(), {}, {}, []
    for t, x in enumerate(seq):
        if x not in cache:
            if len(cache) == k:
                cache.remove(regla(seq, t, cache, ultimo, entrada))
            cache.add(x)
            entrada[x] = t
        ultimo[x] = t
        historia.append(frozenset(cache))
    return historia


def fallos(seq, historia):
    antes = [frozenset()] + historia[:-1]
    return sum(x not in c for x, c in zip(seq, antes))


# --- la versión rápida -----------------------------------------------------------
def siguientes(seq):
    """sig[t] = menor s > t con seq[s] == seq[t], o m si no hay. O(m)."""
    m = len(seq)
    sig, visto = [m] * m, {}
    for t in range(m - 1, -1, -1):
        sig[t] = visto.get(seq[t], m)
        visto[seq[t]] = t
    return sig


class MonticuloIndexado:
    """Montículo binario de máximos sobre elementos con clave; `pos` dice dónde está cada
    elemento en el arreglo, así que cambiar la clave de uno cuesta O(log k)."""

    def __init__(self):
        self.a = []              # lista de (clave, elemento)
        self.pos = {}            # elemento -> índice en a

    def __len__(self):
        return len(self.a)

    def __contains__(self, x):
        return x in self.pos

    def _cambiar(self, i, j):
        self.a[i], self.a[j] = self.a[j], self.a[i]
        self.pos[self.a[i][1]] = i
        self.pos[self.a[j][1]] = j

    def _subir(self, i):
        while i > 0:
            p = (i - 1) // 2
            if self.a[i][0] <= self.a[p][0]:
                break
            self._cambiar(i, p)
            i = p

    def _bajar(self, i):
        n = len(self.a)
        while True:
            h, mayor = 2 * i + 1, i
            if h < n and self.a[h][0] > self.a[mayor][0]:
                mayor = h
            if h + 1 < n and self.a[h + 1][0] > self.a[mayor][0]:
                mayor = h + 1
            if mayor == i:
                return
            self._cambiar(i, mayor)
            i = mayor

    def insertar(self, x, clave):
        self.a.append((clave, x))
        self.pos[x] = len(self.a) - 1
        self._subir(len(self.a) - 1)

    def cambiar_clave(self, x, clave):
        i = self.pos[x]
        vieja = self.a[i][0]
        self.a[i] = (clave, x)
        if clave > vieja:
            self._subir(i)
        else:
            self._bajar(i)

    def extraer_max(self):
        clave, x = self.a[0]
        self._cambiar(0, len(self.a) - 1)
        self.a.pop()
        del self.pos[x]
        if self.a:
            self._bajar(0)
        return x

    def maximo(self):
        return self.a[0][1]

    def es_valido(self):
        return (all(self.a[(i - 1) // 2][0] >= self.a[i][0] for i in range(1, len(self.a)))
                and all(self.pos[x] == i for i, (_, x) in enumerate(self.a)))


def clave(t, sig, x):
    # próximo pedido (m = nunca); en un empate (solo entre los "nunca") gana el menor
    # elemento, como max(sorted(cache), ...) del capítulo. Los elementos tienen que ser
    # números para poder negarlos.
    return (sig[t], -x)


def belady_rapido(seq, k, historia=False, comprobar=False):
    """Devuelve el número de fallos (y la caché después de cada pedido si historia)."""
    sig = siguientes(seq)
    H = MonticuloIndexado()
    nfallos, hist = 0, []
    for t, x in enumerate(seq):
        if x in H:
            H.cambiar_clave(x, clave(t, sig, x))            # acierto: su próximo pedido cambia
        else:
            nfallos += 1
            if len(H) == k:
                H.extraer_max()                              # el de próximo pedido más lejano
            H.insertar(x, clave(t, sig, x))
        if comprobar:
            assert H.es_valido()
            for y in H.pos:                                  # el invariante de la demostración
                assert H.a[H.pos[y]][0][0] == min([s for s in range(t + 1, len(seq))
                                                   if seq[s] == y] + [len(seq)])
        if historia:
            hist.append(frozenset(H.pos))
    return (nfallos, hist) if historia else nfallos


def belady_perezoso(seq, k):
    """Variante con heapq y borrado perezoso (sin cambio de clave): O(m log m)."""
    import heapq
    sig = siguientes(seq)
    vigente, h, nfallos = {}, [], 0
    for t, x in enumerate(seq):
        if x not in vigente:
            nfallos += 1
            if len(vigente) == k:
                while True:
                    c, y = heapq.heappop(h)
                    if vigente.get(y) == -c:
                        del vigente[y]
                        break
        vigente[x] = sig[t]
        heapq.heappush(h, (-sig[t], x))
    return nfallos


# --- cargas de pedidos -------------------------------------------------------------
def carga(nombre, m, rng):
    if nombre == "uniforme":                   # k = 8, 16 elementos equiprobables
        return [rng.randrange(16) for _ in range(m)], 8
    if nombre == "zipf":                       # k = 32, 2000 elementos, prob. ∝ 1/rango
        acum = list(itertools.accumulate(1 / (i + 1) for i in range(2000)))
        return rng.choices(range(2000), cum_weights=acum, k=m), 32
    if nombre == "distintos":                  # k = 4, ningún elemento se repite
        return list(range(m)), 4
    raise ValueError(nombre)


def comprobar(N=2000, semilla=0):
    rng = random.Random(semilla)
    for _ in range(N):
        k = rng.randint(1, 5)
        s = [rng.randrange(k + rng.randint(1, 4)) for _ in range(rng.randint(0, 14))]
        f, H = belady_rapido(s, k, historia=True, comprobar=True)
        assert H == simular(s, k, belady)                   # misma caché tras cada pedido
        assert f == fallos(s, H) == fallos_optimos(s, k) == belady_perezoso(s, k)
    return N


def cronometrar(f, repeticiones):
    mejor = math.inf
    for _ in range(repeticiones):
        t0 = time.perf_counter()
        r = f()
        mejor = min(mejor, time.perf_counter() - t0)
    return mejor, r


def medir():
    filas = []
    for nombre in ("uniforme", "zipf", "distintos"):
        for m in (10**3, 10**4, 10**5):
            s, k = carga(nombre, m, random.Random(m))
            rep = 3 if m <= 10**4 else 1
            t_rap, f_rap = cronometrar(lambda: belady_rapido(s, k), rep)
            t_per, f_per = cronometrar(lambda: belady_perezoso(s, k), rep)
            if nombre == "distintos" and m > 10**4:
                t_cap, f_cap = None, None                     # O(k m^2): no se corre
            else:
                t_cap, H = cronometrar(lambda: simular(s, k, belady), rep)
                f_cap = fallos(s, H)
                assert f_cap == f_rap
            assert f_per == f_rap
            filas.append((nombre, k, m, f_rap, t_cap, t_rap, t_per))
    return filas


def medir_grande():
    """Solo la versión rápida, más allá de 10^5, para ver el crecimiento."""
    filas = []
    for m in (3 * 10**5, 10**6):
        s, k = carga("zipf", m, random.Random(m))
        t, f = cronometrar(lambda: belady_rapido(s, k), 1)
        filas.append((m, t, f))
    return filas


# --- figuras ---------------------------------------------------------------------------
SEQ_EJ = [ord(c) - ord("a") for c in "abcadabcdabe"]      # la sucesión de la §7
K_EJ = 3


def fig1():
    """GIF: el montículo en cada pedido de la sucesión de la §7."""
    sig = siguientes(SEQ_EJ)
    m = len(SEQ_EJ)
    letra = lambda x: chr(x + ord("a"))
    H = MonticuloIndexado()
    estados = []
    for t, x in enumerate(SEQ_EJ):
        fuera, acierto = None, x in H
        if acierto:
            H.cambiar_clave(x, clave(t, sig, x))
        else:
            if len(H) == K_EJ:
                fuera = H.extraer_max()
            H.insertar(x, clave(t, sig, x))
        estados.append((t, x, acierto, fuera, list(H.a)))
    fig, ax = plt.subplots(figsize=(10, 4.6))

    def cuadro(q):
        t, x, acierto, fuera, a = estados[min(q, m - 1)]
        ax.clear()
        ax.axis("off")
        ax.set_xlim(-.5, m + .5)
        ax.set_ylim(-3.6, 2.4)
        for u in range(m):
            col = (VERDE if estados[u][2] else ROJO) if u <= t else "#bbb"
            ax.text(u + .5, 2.0, letra(SEQ_EJ[u]), ha="center", fontsize=13, weight="bold",
                    color=col)
            ax.text(u + .5, 1.5, str(u + 1), ha="center", fontsize=7, color="#777")
            sg = "∞" if sig[u] == m else str(sig[u] + 1)
            ax.text(u + .5, 1.1, sg, ha="center", fontsize=8, color="#555")
        ax.text(-.4, 1.1, "sig:", ha="right", fontsize=8, color="#555")
        ax.add_patch(plt.Rectangle((t + .05, .9), .9, 1.5, fill=False, ec="#333", lw=1.5))
        # el montículo como árbol (k = 3: raíz y dos hijos)
        lugares = [(m / 2, -.4), (m / 2 - 2.5, -2.4), (m / 2 + 2.5, -2.4)]
        for i in (1, 2):
            if i < len(a):
                ax.plot([lugares[0][0], lugares[i][0]], [lugares[0][1], lugares[i][1]],
                        color="#999", zorder=1)
        for i, (c, y) in enumerate(a):
            px, py = lugares[i]
            ax.add_patch(plt.Circle((px, py), .75, color=NARANJA if i == 0 else AZUL,
                                    zorder=2))
            prox = "∞" if c[0] == m else str(c[0] + 1)
            ax.text(px, py, f"{letra(y)}\n{prox}", ha="center", va="center", color="white",
                    fontsize=10, weight="bold", zorder=3)
        txt = (f"pedido {t+1}: {letra(x)} " +
               ("acierto → cambia su clave" if acierto else
                "fallo" + (f" → sale la raíz {letra(fuera)}" if fuera is not None else "")))
        ax.set_title(txt + "   (en cada nodo: elemento y su próximo pedido; raíz naranja = "
                           "próximo desalojo)", fontsize=10)
        fig.tight_layout()

    anim = FuncAnimation(fig, cuadro, frames=list(range(m)) + [m - 1] * 2, interval=1100)
    anim.save(os.path.join(OUT, "fig1_monticulo_paso_a_paso.gif"), writer=PillowWriter(fps=.9))
    plt.close(fig)


def fig2(filas, grandes):
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.4), sharey=True)
    for ax, nombre in zip(axs, ("uniforme", "zipf", "distintos")):
        fs = [f for f in filas if f[0] == nombre]
        k = fs[0][1]
        ms = [f[2] for f in fs]
        cap = [(f[2], f[4]) for f in fs if f[4] is not None]
        ax.loglog([c[0] for c in cap], [c[1] for c in cap], "o-", color=ROJO,
                  label="`simular` + `belady` (capítulo)")
        ax.loglog(ms, [f[5] for f in fs], "s-", color=AZUL, label="montículo indexado")
        ax.loglog(ms, [f[6] for f in fs], "^--", color=VERDE, label="heapq perezoso")
        if nombre == "zipf":
            ax.loglog([ms[-1]] + [g[0] for g in grandes], [fs[-1][5]] + [g[1] for g in grandes],
                      "s:", color=AZUL)
        ax.set_title(f"{nombre} (k = {k})", fontsize=10)
        ax.set_xlabel("m (pedidos)")
        ax.grid(alpha=.3, which="both")
    axs[0].set_ylabel("segundos")
    axs[0].legend(fontsize=8)
    fig.suptitle("Tiempos de las dos implementaciones (en 'distintos' el capítulo no se corre "
                 "con m = 10⁵: es O(k m²))", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_tiempos.png"), dpi=130)
    plt.close(fig)


def fig3(filas):
    fig, ax = plt.subplots(figsize=(8, 4))
    etiquetas, vals = [], []
    for nombre, k, m, f, tc, tr, tp in filas:
        if tc is not None:
            etiquetas.append(f"{nombre}\nm={m:.0e}".replace("e+0", "e"))
            vals.append(tc / tr)
    ax.bar(range(len(vals)), vals, color=AZUL)
    for i, v in enumerate(vals):
        ax.text(i, v * 1.1, f"{v:.1f}×" if v < 10 else f"{v:.0f}×", ha="center", fontsize=8)
    ax.set_yscale("log")
    ax.set_xticks(range(len(vals)))
    ax.set_xticklabels(etiquetas, fontsize=7)
    ax.set_ylabel("tiempo del capítulo / tiempo rápido")
    ax.set_title("Cuántas veces más rápido es el montículo indexado", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_aceleracion.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    print("sucesión de la §7 (abcadabcdabe, k = 3): rápido", belady_rapido(SEQ_EJ, K_EJ),
          "fallos; capítulo", fallos(SEQ_EJ, simular(SEQ_EJ, K_EJ, belady)))
    print("siguientes:", [s + 1 if s < len(SEQ_EJ) else "∞" for s in siguientes(SEQ_EJ)])
    print("instancias al azar comprobadas (misma caché que el capítulo tras cada pedido, "
          "fallos = óptimo, montículo válido, claves = próximo pedido):", comprobar())
    filas = medir()
    print("carga       k        m   fallos  capítulo(s)  rápido(s)  perezoso(s)  aceleración")
    for nombre, k, m, f, tc, tr, tp in filas:
        tcs = "     —     " if tc is None else f"{tc:11.4f}"
        ac = "—" if tc is None else (f"{tc / tr:.1f}x" if tc / tr < 10 else f"{tc / tr:.0f}x")
        print(f"{nombre:10} {k:2} {m:8} {f:8} {tcs} {tr:10.4f} {tp:12.4f}  {ac}")
    grandes = medir_grande()
    print("solo el rápido, carga zipf:")
    for m, t, f in grandes:
        print(f"  m = {m:8}: {t:.3f} s, {f} fallos")
    fig1(); fig2(filas, grandes); fig3(filas)
    with open(os.path.join(OUT, "salida.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(_SALIDA) + "\n")
