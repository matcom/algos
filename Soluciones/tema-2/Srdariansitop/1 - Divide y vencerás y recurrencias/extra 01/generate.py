"""Ejercicio 1 (tema 2, clase 1): Karatsuba de la §3 sobre 1234 × 5678.

Reproduce el código del capítulo (partir rellena con ceros el factor más corto),
registra el árbol de llamadas y genera las figuras de la solución.
"""
import os
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import FancyBboxPatch

OUT = os.path.dirname(os.path.abspath(__file__))

# Paleta: azul = llamada normal, naranja = llamada más grande que la mitad de su
# padre, verde = hoja (una multiplicación de un dígito), gris = texto secundario.
AZUL, NARANJA, VERDE, GRIS, ROJO = "#2f6fdd", "#e08a1e", "#2e9e5b", "#7b8794", "#d64545"
FONDO_AZUL, FONDO_NARANJA, FONDO_VERDE = "#eaf1fc", "#fdf0dc", "#e6f5ec"


# ----------------------------------------------------------------------------
# Código del capítulo (§2 y §3), sin cambios de comportamiento
# ----------------------------------------------------------------------------
def a_digitos(x):
    return [int(c) for c in reversed(str(x))]          # 1234 -> [4, 3, 2, 1]


def a_entero(d):
    return int("".join(map(str, reversed(d))))


def recortar(r):
    while len(r) > 1 and r[-1] == 0:
        r.pop()
    return r


def sumar(x, y):
    r, acarreo = [], 0
    for i in range(max(len(x), len(y))):
        s = (x[i] if i < len(x) else 0) + (y[i] if i < len(y) else 0) + acarreo
        r.append(s % 10)
        acarreo = s // 10
    return r + [acarreo] if acarreo else r


def restar(x, y):                                       # supone x >= y
    r, prestado = [], 0
    for i in range(len(x)):
        s = x[i] - (y[i] if i < len(y) else 0) - prestado
        prestado = 1 if s < 0 else 0
        r.append(s + 10 * prestado)
    return recortar(r)


def desplazar(x, k):
    return [0] * k + x


def escolar(x, y, cuenta):
    r = [0] * (len(x) + len(y))
    for i, xi in enumerate(x):
        acarreo = 0
        for j, yj in enumerate(y):
            cuenta[0] += 1
            s = r[i + j] + xi * yj + acarreo
            r[i + j], acarreo = s % 10, s // 10
        r[i + len(y)] += acarreo
    return recortar(r)


def partir(x, y):
    n = max(len(x), len(y))
    x, y = x + [0] * (n - len(x)), y + [0] * (n - len(y))
    m = n // 2
    return n, m, x[m:], x[:m], y[m:], y[:m]


def texto(d):
    """Lista de dígitos -> cadena tal como la ve la llamada (con ceros a la izquierda)."""
    return "".join(map(str, reversed(d)))


# ----------------------------------------------------------------------------
# Karatsuba instrumentado: mismo algoritmo, pero guarda cada llamada en `nodos`
# ----------------------------------------------------------------------------
def karatsuba_arbol(x, y, cuenta, nodos, padre=None, rol="raíz", prof=0):
    n = max(len(x), len(y))
    yo = len(nodos)
    nodos.append(dict(x=texto(x), y=texto(y), n=n, padre=padre, rol=rol, prof=prof,
                      hijos=[], antes=cuenta[0]))
    if padre is not None:
        nodos[padre]["hijos"].append(yo)
    if n <= 1:
        r = escolar(x, y, cuenta)
    else:
        n, m, a, b, c, d = partir(x, y)
        nodos[yo].update(m=m, a=texto(a), b=texto(b), c=texto(c), d=texto(d),
                         xr=texto(x + [0] * (n - len(x))), yr=texto(y + [0] * (n - len(y))))
        ac = karatsuba_arbol(a, c, cuenta, nodos, yo, "ac", prof + 1)
        bd = karatsuba_arbol(b, d, cuenta, nodos, yo, "bd", prof + 1)
        s = karatsuba_arbol(sumar(a, b), sumar(c, d), cuenta, nodos, yo, "(a+b)(c+d)", prof + 1)
        medio = restar(restar(s, ac), bd)
        r = recortar(sumar(sumar(desplazar(ac, 2 * m), desplazar(medio, m)), bd))
        nodos[yo].update(ac=a_entero(ac), bd=a_entero(bd), s=a_entero(s),
                         medio=a_entero(medio))
    nodos[yo]["res"] = a_entero(r)
    nodos[yo]["mults"] = cuenta[0] - nodos[yo]["antes"]
    return r


def grande(nodos, i):
    """¿La llamada i es más grande que la mitad de su padre?"""
    p = nodos[i]["padre"]
    return p is not None and nodos[i]["n"] > nodos[p]["n"] / 2


def construir(p, q):
    nodos, cuenta = [], [0]
    r = karatsuba_arbol(a_digitos(p), a_digitos(q), cuenta, nodos)
    assert a_entero(r) == p * q
    return nodos, cuenta[0]


NODOS, MULTS = construir(1234, 5678)


# ----------------------------------------------------------------------------
# Disposición del árbol: hojas en ranuras consecutivas, padres centrados
# ----------------------------------------------------------------------------
def disponer(nodos):
    pos, ranura = {}, [0]

    def visitar(i):
        h = nodos[i]["hijos"]
        if not h:
            pos[i] = (ranura[0], -nodos[i]["prof"])
            ranura[0] += 1
        else:
            for j in h:
                visitar(j)
            pos[i] = (sum(pos[j][0] for j in h) / len(h), -nodos[i]["prof"])
    visitar(0)
    return pos


POS = disponer(NODOS)


def dibujar_arbol(ax, hasta=None, actual=None):
    """Dibuja el árbol; si `hasta` se da, solo las llamadas 0..hasta (orden de visita)."""
    visibles = range(len(NODOS)) if hasta is None else range(hasta + 1)
    for i in visibles:
        p = NODOS[i]["padre"]
        if p is None:
            continue
        (x0, y0), (x1, y1) = POS[p], POS[i]
        col = NARANJA if grande(NODOS, i) else GRIS
        ax.plot([x0, x1], [y0 - 0.17, y1 + 0.17], color=col, lw=2.2 if col == NARANJA else 1.2,
                zorder=1)
        etq = {"ac": "ac", "bd": "bd", "(a+b)(c+d)": "(a+b)(c+d)"}[NODOS[i]["rol"]]
        ax.text((x0 + x1) / 2 + 0.05, (y0 + y1) / 2, etq, fontsize=7, color=GRIS,
                ha="left", va="center", zorder=2,
                bbox=dict(fc="white", ec="none", pad=0.4, alpha=0.85))
    for i in visibles:
        nd, (x, y) = NODOS[i], POS[i]
        hoja = not nd["hijos"]
        if grande(NODOS, i):
            fc, ec = FONDO_NARANJA, NARANJA
        elif hoja:
            fc, ec = FONDO_VERDE, VERDE
        else:
            fc, ec = FONDO_AZUL, AZUL
        lw = 3.2 if i == actual else 1.4
        if i == actual:
            ec = ROJO
        w = 0.46 + 0.09 * max(len(nd["x"]) + len(nd["y"]), 2)
        ax.add_patch(FancyBboxPatch((x - w / 2, y - 0.17), w, 0.34,
                                    boxstyle="round,pad=0.02,rounding_size=0.06",
                                    fc=fc, ec=ec, lw=lw, zorder=3))
        ax.text(x, y + 0.045, f"{nd['x']} × {nd['y']}", ha="center", va="center",
                fontsize=8.5, fontweight="bold", zorder=4)
        ax.text(x, y - 0.085, f"n = {nd['n']}", ha="center", va="center", fontsize=7,
                color="#333", zorder=4)
    xs = [POS[i][0] for i in POS]
    ax.set_xlim(min(xs) - 1.9, max(xs) + 0.8)
    ax.set_ylim(-3.55, 0.45)
    ax.axis("off")


def leyenda(ax, y=-3.42):
    items = [(FONDO_AZUL, AZUL, "llamada interna"),
             (FONDO_NARANJA, NARANJA, "más grande que la mitad de su padre"),
             (FONDO_VERDE, VERDE, "hoja: 1 multiplicación de un dígito")]
    x = 0.0
    for fc, ec, t in items:
        ax.add_patch(FancyBboxPatch((x, y - 0.06), 0.45, 0.14, boxstyle="round,pad=0.01",
                                    fc=fc, ec=ec, lw=1.4))
        ax.text(x + 0.6, y + 0.01, t, va="center", fontsize=9)
        x += 0.75 + 0.115 * len(t)


# ----------------------------------------------------------------------------
# Figuras
# ----------------------------------------------------------------------------
def fig1():
    fig, ax = plt.subplots(figsize=(17, 7.2))
    dibujar_arbol(ax)
    leyenda(ax)
    for nivel in range(4):
        cant = sum(1 for nd in NODOS if nd["prof"] == nivel)
        tam = sum(nd["n"] for nd in NODOS if nd["prof"] == nivel)
        ax.text(min(POS[i][0] for i in POS) - 1.85, -nivel, f"nivel {nivel}\n{cant} llamadas\n"
                f"Σn = {tam}", fontsize=8, color=GRIS, va="center", ha="left")
    ax.set_title(f"Árbol de llamadas de Karatsuba (§3) para 1234 × 5678: "
                 f"{len(NODOS)} llamadas, {MULTS} hojas = {MULTS} multiplicaciones de un dígito",
                 fontsize=13)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_arbol_de_llamadas.png"), dpi=130)
    plt.close(fig)


def panel_llamada(ax, i, titulo):
    nd = NODOS[i]
    ax.axis("off")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.text(5, 9.4, titulo, ha="center", fontsize=12, fontweight="bold")
    lineas = [
        (f"llamada: {nd['x']} × {nd['y']}     n = max(|x|, |y|) = {nd['n']}", "black"),
        (f"relleno a n dígitos:  x = {nd['xr']},  y = {nd['yr']}", AZUL),
        (f"m = ⌊n/2⌋ = {nd['m']}:  a = {nd['a']}, b = {nd['b']},  c = {nd['c']}, d = {nd['d']}",
         "black"),
        (f"a + b = {int(nd['a'])} + {int(nd['b'])} = {int(nd['a']) + int(nd['b'])},    "
         f"c + d = {int(nd['c'])} + {int(nd['d'])} = {int(nd['c']) + int(nd['d'])}", NARANJA),
        (f"ac = {nd['ac']},  bd = {nd['bd']},  (a+b)(c+d) = {nd['s']}", "black"),
        (f"medio = {nd['s']} − {nd['ac']} − {nd['bd']} = {nd['medio']}", "black"),
        (f"resultado = {nd['ac']}·10^{2 * nd['m']} + {nd['medio']}·10^{nd['m']} + {nd['bd']}"
         f" = {nd['res']}", VERDE),
    ]
    for k, (t, c) in enumerate(lineas):
        ax.text(0.3, 8.2 - 1.15 * k, t, fontsize=10.5, color=c, family="DejaVu Sans Mono")
    tam = [NODOS[j]["n"] for j in nd["hijos"]]
    ax.text(0.3, 0.2, f"tamaños de los hijos: {tam}   (la mitad del padre es {nd['n'] / 2:g})",
            fontsize=10.5, color=NARANJA if max(tam) > nd["n"] / 2 else GRIS)


def fig2():
    raiz = 0
    s_raiz = NODOS[0]["hijos"][2]                        # 46 × 134
    fig, axs = plt.subplots(1, 2, figsize=(16, 5.6))
    panel_llamada(axs[0], raiz, "Raíz: 1234 × 5678")
    panel_llamada(axs[1], s_raiz, "Tercer hijo de la raíz: 46 × 134")
    fig.suptitle("Partir y combinar: el acarreo de c + d = 134 y el relleno 046 agrandan la "
                 "llamada", fontsize=13)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig2_partir_y_combinar.png"), dpi=130)
    plt.close(fig)


def fig3():
    fig, ax = plt.subplots(figsize=(17, 7.2))

    def cuadro(t):
        ax.clear()
        if t < len(NODOS):
            dibujar_arbol(ax, hasta=t, actual=t)
            nd = NODOS[t]
            hechas = sum(1 for j in range(t + 1) if not NODOS[j]["hijos"])
            extra = "  ← más grande que la mitad de su padre" if grande(NODOS, t) else ""
            ax.set_title(f"Paso {t + 1}/{len(NODOS)}: llamada {nd['rol']} = {nd['x']} × {nd['y']}"
                         f" (n = {nd['n']}){extra}\nmultiplicaciones de un dígito hasta ahora: "
                         f"{hechas}", fontsize=12)
        else:
            dibujar_arbol(ax)
            ax.set_title(f"Fin: 1234 × 5678 = {NODOS[0]['res']}, con {MULTS} multiplicaciones de "
                         f"un dígito (la escolar haría 16)", fontsize=12)
        leyenda(ax)

    anim = FuncAnimation(fig, cuadro, frames=len(NODOS) + 2, interval=900)
    anim.save(os.path.join(OUT, "fig3_traza_karatsuba.gif"), writer=PillowWriter(fps=1.2),
              dpi=70)
    plt.close(fig)


def fig4():
    niveles = range(4)
    llam = [sum(1 for nd in NODOS if nd["prof"] == k) for k in niveles]
    hojas = [sum(1 for nd in NODOS if nd["prof"] == k and not nd["hijos"]) for k in niveles]
    ideal = [3 ** k if k <= 2 else 0 for k in niveles]      # con mitades exactas, n = 4 -> 2 -> 1
    fig, axs = plt.subplots(1, 2, figsize=(14, 5))
    w = 0.27
    axs[0].bar([k - w for k in niveles], ideal, w, color=GRIS, label="3^i (mitades exactas)")
    axs[0].bar(list(niveles), llam, w, color=AZUL, label="llamadas reales")
    axs[0].bar([k + w for k in niveles], hojas, w, color=VERDE, label="hojas (mult. de un dígito)")
    for k in niveles:
        axs[0].text(k, llam[k] + 0.2, str(llam[k]), ha="center", color=AZUL)
        axs[0].text(k + w, hojas[k] + 0.2, str(hojas[k]), ha="center", color=VERDE)
    axs[0].set_xticks(list(niveles))
    axs[0].set_xticklabels([f"nivel {k}" for k in niveles])
    axs[0].set_title("Llamadas por nivel: con mitades exactas el árbol\nacabaría en el nivel 2 "
                     "con 9 hojas")
    axs[0].legend()
    nombres = ["Karatsuba ideal\n3^log₂4", "escolar\nn²", "Karatsuba real\n(este árbol)"]
    vals = [9, 16, MULTS]
    barras = axs[1].bar(nombres, vals, color=[GRIS, AZUL, NARANJA])
    for b, v in zip(barras, vals):
        axs[1].text(b.get_x() + b.get_width() / 2, v + 0.3, str(v), ha="center", fontsize=12)
    axs[1].set_title("Multiplicaciones de un dígito para n = 4")
    axs[1].set_ylim(0, 20)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig4_conteo_por_nivel.png"), dpi=130)
    plt.close(fig)


def estadisticas(muestras=20000, semilla=0):
    rng = random.Random(semilla)
    conteos, con_grande = {}, 0
    for _ in range(muestras):
        p, q = rng.randrange(1000, 10000), rng.randrange(1000, 10000)
        nodos, m = construir(p, q)
        conteos[m] = conteos.get(m, 0) + 1
        con_grande += any(grande(nodos, i) for i in range(len(nodos)))
    return conteos, con_grande, muestras


def fig5(conteos, con_grande, muestras):
    fig, ax = plt.subplots(figsize=(10, 5))
    ks = sorted(conteos)
    ax.bar(ks, [conteos[k] / muestras for k in ks], color=AZUL)
    ax.axvline(16, color=GRIS, ls="--", lw=2, label="escolar: 16")
    ax.axvline(MULTS, color=NARANJA, lw=2.5, label=f"1234 × 5678: {MULTS}")
    ax.set_xlabel("multiplicaciones de un dígito")
    ax.set_ylabel("fracción de pares")
    ax.set_xticks(ks)
    ax.set_title(f"{muestras} pares al azar de 4 dígitos: en {con_grande / muestras:.1%} hay alguna\n"
                 f"llamada más grande que la mitad de su padre", fontsize=12)
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig5_pares_al_azar.png"), dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    print(f"1234 × 5678 = {NODOS[0]['res']}  (Python: {1234 * 5678})")
    print(f"llamadas: {len(NODOS)}, hojas = multiplicaciones de un dígito: {MULTS}, "
          f"internas: {len(NODOS) - MULTS}")
    for k in range(4):
        sel = [nd for nd in NODOS if nd["prof"] == k]
        print(f"  nivel {k}: {len(sel)} llamadas, tamaños {[nd['n'] for nd in sel]}, "
              f"hojas {sum(1 for nd in sel if not nd['hijos'])}")
    print("llamadas internas (orden de visita):")
    for nd in NODOS:
        if nd["hijos"]:
            print(f"  {nd['x']} × {nd['y']}: n={nd['n']} m={nd['m']} relleno {nd['xr']},{nd['yr']} "
                  f"a={nd['a']} b={nd['b']} c={nd['c']} d={nd['d']} ac={nd['ac']} bd={nd['bd']} "
                  f"s={nd['s']} medio={nd['medio']} -> {nd['res']}")
    print("llamadas más grandes que la mitad de su padre:")
    for i, nd in enumerate(NODOS):
        if grande(NODOS, i):
            p = NODOS[nd["padre"]]
            print(f"  {nd['x']} × {nd['y']} (n = {nd['n']}) hijo {nd['rol']} de "
                  f"{p['x']} × {p['y']} (n = {p['n']}, mitad {p['n'] / 2:g})")
    conteos, con_grande, muestras = estadisticas()
    print(f"{muestras} pares al azar de 4 dígitos: conteos {dict(sorted(conteos.items()))}")
    print(f"  con alguna llamada > mitad del padre: {con_grande} ({con_grande / muestras:.1%})")
    print(f"  mínimo {min(conteos)}, máximo {max(conteos)}, "
          f"todos impares: {all(k % 2 == 1 for k in conteos)}")
    fig1()
    fig2()
    fig3()
    fig4()
    fig5(conteos, con_grande, muestras)
    print("figuras generadas en", OUT)
