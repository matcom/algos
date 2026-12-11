"""
Ejercicio 02: dos golosos para el árbol binario de búsqueda óptimo.
Conferencias 9 (golosos, §5 intercambio) y 12 (DP, §2 ABB óptimo).

Problema: n claves ordenadas 1 < 2 < ... < n con frecuencias f_1, ..., f_n.
Buscar la clave k a profundidad p cuesta p + 1 comparaciones. Se quiere el ABB
que minimiza  sum_k f_k (p_k + 1).

Recurrencia de la conferencia 12 (c(i, j) = costo óptimo con las claves i+1..j):
    c(i, i) = 0,    c(i, j) = w(i, j) + min_{i < k <= j} ( c(i, k-1) + c(k, j) ).

Reglas golosas que eligen la raíz y siguen por recursión en cada lado:
    (i)  la clave más buscada;
    (ii) la clave que deja más liviano el más pesado de sus dos subárboles,
         es decir, la que minimiza max(w(izquierdo), w(derecho)).

Contenido:
    - DP (oráculo) y enumeración de todos los árboles (segundo oráculo).
    - Los dos golosos, con el costo calculado por la recurrencia sin el mínimo.
    - (a) contraejemplos mínimos, y experimentos con instancias al azar.
    - (b) el intento de intercambio para la regla (i): qué paso no se puede escribir.
    - Figuras y animación (requiere matplotlib y pillow; si no están, se omiten).

Ejecución: python3 ejercicio-02.py
Documentación asociada: ejercicio-02.md
Un árbol es None (vacío) o una tupla (clave, izquierdo, derecho).
"""

import os
import random
from fractions import Fraction


# ---------------------------------------------------------------------------
# Oráculos: DP de la conferencia 12 y enumeración de todos los árboles
# ---------------------------------------------------------------------------

def sumas_prefijo(f):
    pre = [0]
    for x in f:
        pre.append(pre[-1] + x)          # w(i, j) = pre[j] - pre[i]
    return pre


def abb_optimo(f):
    """c[i][j] = costo mínimo con las claves i+1..j; K[i][j] = la mayor raíz óptima."""
    n = len(f)
    pre = sumas_prefijo(f)
    c = [[0] * (n + 1) for _ in range(n + 1)]
    K = [[0] * (n + 1) for _ in range(n + 1)]
    for d in range(1, n + 1):
        for i in range(n - d + 1):
            j = i + d
            mejor = None
            for k in range(i + 1, j + 1):
                v = c[i][k - 1] + c[k][j]
                if mejor is None or v <= mejor:      # <= : se queda con la mayor raíz
                    mejor, K[i][j] = v, k
            c[i][j] = mejor + pre[j] - pre[i]
    return c, K


def arbol_de_tabla(K, i, j):
    """Reconstruye el árbol óptimo a partir de la tabla de raíces."""
    if i == j:
        return None
    k = K[i][j]
    return (k, arbol_de_tabla(K, i, k - 1), arbol_de_tabla(K, k, j))


def arboles(i, j):
    """Todos los árboles con las claves i+1..j (Catalan(j - i) en total)."""
    if i == j:
        yield None
        return
    for k in range(i + 1, j + 1):
        for izq in arboles(i, k - 1):
            for der in arboles(k, j):
                yield (k, izq, der)


def costo(arbol, f, nivel=1):
    """Costo por definición: sum f_k · (profundidad + 1)."""
    if arbol is None:
        return 0
    k, izq, der = arbol
    return f[k - 1] * nivel + costo(izq, f, nivel + 1) + costo(der, f, nivel + 1)


def peso(arbol, f):
    """Suma de las frecuencias de las claves del árbol."""
    if arbol is None:
        return 0
    k, izq, der = arbol
    return f[k - 1] + peso(izq, f) + peso(der, f)


def en_orden(arbol):
    if arbol is None:
        return []
    k, izq, der = arbol
    return en_orden(izq) + [k] + en_orden(der)


def texto(arbol):
    """Notación compacta: raíz(izq, der), '.' para el árbol vacío."""
    if arbol is None:
        return "."
    k, izq, der = arbol
    if izq is None and der is None:
        return str(k)
    return f"{k}({texto(izq)},{texto(der)})"


# ---------------------------------------------------------------------------
# Los dos golosos
# ---------------------------------------------------------------------------

class Empate(Exception):
    """La regla no decide: hay dos claves igual de buenas."""


def elegir_raiz(f, pre, i, j, regla, estricto=True):
    """Raíz que elige la regla para el intervalo i+1..j."""
    claves = range(i + 1, j + 1)
    if regla == 1:       # (i) la más buscada: se minimiza -f_k
        puntaje = {k: -f[k - 1] for k in claves}
    else:                # (ii) la que minimiza el máximo de los dos pesos
        puntaje = {k: max(pre[k - 1] - pre[i], pre[j] - pre[k]) for k in claves}
    mejor = min(puntaje.values())
    candidatas = [k for k in claves if puntaje[k] == mejor]
    if estricto and len(candidatas) > 1:
        raise Empate((i, j, candidatas))
    return candidatas[0]


def goloso(f, regla, estricto=True):
    """Árbol que construye la regla (1 o 2), recursivamente en cada lado."""
    pre = sumas_prefijo(f)

    def rec(i, j):
        if i == j:
            return None
        k = elegir_raiz(f, pre, i, j, regla, estricto)
        return (k, rec(i, k - 1), rec(k, j))
    return rec(0, len(f))


def costo_recurrencia(f, regla, estricto=True):
    """
    Costo del goloso con la recurrencia de la conferencia 12, §2 pero SIN el
    mínimo: c_g(i, j) = w(i, j) + c_g(i, k-1) + c_g(k, j), con k la raíz de la regla.
    """
    pre = sumas_prefijo(f)

    def rec(i, j):
        if i == j:
            return 0
        k = elegir_raiz(f, pre, i, j, regla, estricto)
        return pre[j] - pre[i] + rec(i, k - 1) + rec(k, j)
    return rec(0, len(f))


def goloso_ii_rapido(f):
    """
    Regla (ii) en O(n log n) para frecuencias positivas. Para el intervalo i+1..j,
    w(i, k-1) crece con k y w(k, j) decrece, así que max(w_izq, w_der) baja y luego
    sube: el mínimo está en el primer k con w(i, k-1) >= w(k, j) o en el anterior.
    Ese k se halla por búsqueda binaria sobre las sumas de prefijo.
    """
    pre = sumas_prefijo(f)

    def rec(i, j):
        if i == j:
            return None
        lo, hi = i + 1, j                 # primer k con pre[k-1] + pre[k] >= pre[i] + pre[j]
        while lo < hi:
            mid = (lo + hi) // 2
            if pre[mid - 1] + pre[mid] >= pre[i] + pre[j]:
                hi = mid
            else:
                lo = mid + 1
        k = lo
        if k > i + 1 and (max(pre[k - 2] - pre[i], pre[j] - pre[k - 1])
                          < max(pre[k - 1] - pre[i], pre[j] - pre[k])):
            k -= 1
        return (k, rec(i, k - 1), rec(k, j))
    return rec(0, len(f))


def hay_empate(f, regla):
    try:
        goloso(f, regla, estricto=True)
        return False
    except Empate:
        return True


# ---------------------------------------------------------------------------
# Rotación (apartado b)
# ---------------------------------------------------------------------------

def rotar_izquierda(arbol):
    """(r, L, (m, M, R')) -> (m, (r, L, M), R'). Sube el hijo derecho de la raíz."""
    r, L, der = arbol
    m, M, Rp = der
    return (m, (r, L, M), Rp)


def delta_rotacion(arbol, f):
    """Variación del costo al rotar: (f_r + w(L)) - (f_m + w(R'))."""
    r, L, (m, M, Rp) = arbol
    return f[r - 1] + peso(L, f) - f[m - 1] - peso(Rp, f)


# ---------------------------------------------------------------------------
# Programa principal
# ---------------------------------------------------------------------------

def main():
    # ------------------------------------------------------------------
    print("=== Oráculos: DP contra enumeración de todos los árboles ===")
    rng = random.Random(12)
    instancias = 0
    for n in range(1, 8):
        for _ in range(20):
            f = [rng.randint(0, 9) for _ in range(n)]
            c, K = abb_optimo(f)
            assert c[0][n] == min(costo(a, f) for a in arboles(0, n))
            assert costo(arbol_de_tabla(K, 0, n), f) == c[0][n]
            instancias += 1
    print("árboles con 7 claves:", sum(1 for _ in arboles(0, 7)), "(Catalan(7) = 429)")
    print("instancias en que la DP coincide con la enumeración:", instancias)

    # ------------------------------------------------------------------
    print("\n=== (a) Regla (i): la clave más buscada ===")
    f1 = [2, 3, 4]
    c, K = abb_optimo(f1)
    g1 = goloso(f1, 1)
    o1 = arbol_de_tabla(K, 0, 3)
    print("f =", f1, " (distintas entre sí)")
    print(f"goloso (i): raíz 3 -> árbol {texto(g1)}  costo {costo_recurrencia(f1, 1)}")
    print(f"óptimo:     raíz 2 -> árbol {texto(o1)}  costo {c[0][3]}")
    assert costo(g1, f1) == costo_recurrencia(f1, 1) == 16
    assert c[0][3] == costo(o1, f1) == 15
    assert texto(g1) == "3(2(1,.),.)" and texto(o1) == "2(1,3)"
    print("todos los árboles con 3 claves y sus costos:")
    for a in sorted(arboles(0, 3), key=lambda a: costo(a, f1)):
        print(f"   {texto(a):<14} costo {costo(a, f1)}")

    # ------------------------------------------------------------------
    print("\n=== (a) Regla (ii): equilibrar los pesos ===")
    f2 = [4, 2, 5]
    c2, K2 = abb_optimo(f2)
    pre = sumas_prefijo(f2)
    print("f =", f2, " (distintas entre sí)")
    print(" k | w(izq) | w(der) | máximo")
    for k in (1, 2, 3):
        wi, wd = pre[k - 1] - pre[0], pre[3] - pre[k]
        print(f" {k} |   {wi}    |   {wd}    |   {max(wi, wd)}")
    assert not hay_empate(f2, 2)                  # el mínimo del máximo es único
    g2 = goloso(f2, 2)
    o2 = arbol_de_tabla(K2, 0, 3)
    print(f"goloso (ii): raíz 2 -> árbol {texto(g2)}  costo {costo_recurrencia(f2, 2)}")
    print(f"óptimo:      raíz 3 -> árbol {texto(o2)}  costo {c2[0][3]}")
    assert costo(g2, f2) == costo_recurrencia(f2, 2) == 20
    assert c2[0][3] == costo(o2, f2) == 19
    assert texto(g2) == "2(1,3)" and texto(o2) == "3(1(.,2),.)"

    # ------------------------------------------------------------------
    print("\n=== Experimento: instancias al azar (frecuencias distintas, sin empates) ===")
    print(" n | (i) falla | (ii) falla | peor cociente (i) | peor cociente (ii)")
    rng = random.Random(2)
    N = 3000
    for n in range(3, 9):
        fallos = {1: 0, 2: 0}
        total = {1: 0, 2: 0}
        peor = {1: Fraction(1), 2: Fraction(1)}
        for _ in range(N):
            f = rng.sample(range(1, 60), n)
            opt = abb_optimo(f)[0][0][n]
            for regla in (1, 2):
                if hay_empate(f, regla):
                    continue
                total[regla] += 1
                g = costo_recurrencia(f, regla)
                assert g >= opt                       # ningún goloso baja del óptimo
                fallos[regla] += g > opt
                peor[regla] = max(peor[regla], Fraction(g, opt))
        print(f" {n} |  {100 * fallos[1] / total[1]:5.1f} %  |  "
              f"{100 * fallos[2] / total[2]:5.1f} %   |      {float(peor[1]):.3f}       |"
              f"       {float(peor[2]):.3f}")

    print("\nRegla (i) puede ser mucho peor: f_k = 1000 + k (distintas, creciente)")
    print("  n | goloso (i) | óptimo | cociente")
    for n in (7, 15, 31, 63):
        f = [1000 + k for k in range(1, n + 1)]
        g = costo_recurrencia(f, 1)
        o = abb_optimo(f)[0][0][n]
        print(f" {n:>3} | {g:>10} | {o:>6} | {g / o:.2f}")
        assert g == sum(f[k - 1] * (n - k + 1) for k in range(1, n + 1))   # es un camino
    # el goloso (ii) en la misma familia queda casi equilibrado
    n = 63
    f = [1000 + k for k in range(1, n + 1)]
    print("  regla (ii) con n = 63:",
          round(costo_recurrencia(f, 2) / abb_optimo(f)[0][0][n], 4), "veces el óptimo")


    # La versión con búsqueda binaria coincide con la definición (sin empates)
    rng = random.Random(21)
    verificadas = 0
    for _ in range(3000):
        n = rng.randint(1, 12)
        f = rng.sample(range(1, 80), n)
        if hay_empate(f, 2):
            continue
        assert goloso_ii_rapido(f) == goloso(f, 2)
        verificadas += 1
    print("goloso (ii) con búsqueda binaria == definición en", verificadas, "instancias")

    # ------------------------------------------------------------------
    print("\n=== (b) Intento de intercambio para la regla (i) ===")
    # (1) Si se pudieran intercambiar las ETIQUETAS de la raíz r y la más buscada m,
    #     el costo cambiaría en (f_r - f_m) · p_m <= 0, justo el cálculo del cap. 9.
    f = f1
    o = o1                                    # 2(1,3): raíz 2, la más buscada es 3
    r, m, p_m = 2, 3, 1                       # m está a profundidad 1
    delta_etiquetas = (f[r - 1] - f[m - 1]) * p_m
    ilegal = (m, (1, None, None), (r, None, None))     # 3(1,2): etiquetas cambiadas
    print("árbol tras cambiar etiquetas:", texto(ilegal))
    print("   recorrido en orden:", en_orden(ilegal), "-> NO es un ABB")
    print("   su costo sería", costo(ilegal, f), "< óptimo", c[0][3],
          f"(variación {delta_etiquetas})")
    assert delta_etiquetas == -1 and costo(ilegal, f) == c[0][3] + delta_etiquetas == 14
    assert en_orden(ilegal) != sorted(en_orden(ilegal))      # viola el orden de claves
    # Ningún ABB de 3 claves baja de 15: ese costo 14 no existe.
    assert min(costo(a, f) for a in arboles(0, 3)) == 15

    # (2) La operación legal que sube m a la raíz es la rotación, y mueve subárboles.
    rotado = rotar_izquierda(o)
    print("rotación a la izquierda:", texto(o), "->", texto(rotado),
          " costo", costo(rotado, f))
    assert rotado == g1 and costo(rotado, f) == 16
    d = delta_rotacion(o, f)
    print(f"   variación = (f_r + w(L)) - (f_m + w(R')) = (3 + 2) - (4 + 0) = {d}")
    assert d == costo(rotado, f) - costo(o, f) == 1

    # La fórmula vale para cualquier árbol con hijo derecho (se comprueba entera).
    rng = random.Random(5)
    comprobados = 0
    for _ in range(300):
        n = rng.randint(2, 7)
        f = [rng.randint(1, 20) for _ in range(n)]
        a = rng.choice(list(arboles(0, n)))
        if a[2] is None:
            continue
        assert costo(rotar_izquierda(a), f) - costo(a, f) == delta_rotacion(a, f)
        assert en_orden(rotar_izquierda(a)) == en_orden(a) == list(range(1, n + 1))
        comprobados += 1
    print("fórmula de la rotación comprobada en", comprobados, "árboles al azar")

    # (3) La afirmación que el intercambio necesitaría es falsa.
    print("\n¿Existe siempre un ABB óptimo con la clave más buscada en la raíz?")
    rng = random.Random(8)
    sin_optimo_con_m = 0
    muestra = None
    T = 400
    for _ in range(T):
        n = rng.randint(3, 7)
        f = rng.sample(range(1, 40), n)
        m = f.index(max(f)) + 1
        todos = list(arboles(0, n))
        mejor = min(costo(a, f) for a in todos)
        if not any(costo(a, f) == mejor and a[0] == m for a in todos):
            sin_optimo_con_m += 1
            muestra = muestra or f
    print(f"   en {sin_optimo_con_m} de {T} instancias al azar (3 a 7 claves) "
          f"ningún óptimo tiene la raíz en la clave más buscada; ejemplo: f = {muestra}")
    assert sin_optimo_con_m > 0

    # ------------------------------------------------------------------
    generar_figuras()


# ---------------------------------------------------------------------------
# Figuras y animación (opcionales)
# ---------------------------------------------------------------------------

def generar_figuras():
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from PIL import Image
    except ImportError:
        print("\n(matplotlib/pillow no disponibles: se omiten figuras y animación)")
        return
    carpeta = os.path.dirname(os.path.abspath(__file__))
    AZUL, NARANJA, ROJO, GRIS, VERDE = "#2b6cb0", "#dd6b20", "#c53030", "#a0aec0", "#2f855a"

    def posiciones(arbol):
        """x = posición en el recorrido en orden, y = -nivel; devuelve dict clave -> (x, y)."""
        pos, contador = {}, [0]

        def rec2(a, nivel):
            if a is None:
                return
            k, izq, der = a
            rec2(izq, nivel + 1)
            contador[0] += 1
            pos[k] = (contador[0], -nivel)
            rec2(der, nivel + 1)
        rec2(arbol, 0)
        return pos

    def dibujar(ax, arbol, f, titulo, color=AZUL, etiquetas=None, malas=(), tenues=(),
                resaltar=None, n=None):
        pos = posiciones(arbol)
        etiquetas = etiquetas or {}
        aristas = []

        def recoger(a):
            if a is None:
                return
            k, izq, der = a
            for h in (izq, der):
                if h is not None:
                    aristas.append((k, h[0]))
                recoger(h)
        recoger(arbol)
        for u, v in aristas:
            (x1, y1), (x2, y2) = pos[u], pos[v]
            mala = (u, v) in malas
            ax.plot([x1, x2], [y1, y2], color=ROJO if mala else GRIS,
                    lw=2.4 if mala else 1.6, zorder=1,
                    ls="--" if mala else "-")
        for k, (x, y) in pos.items():
            tenue = k in tenues
            fc = "white" if tenue else (NARANJA if k == resaltar else color)
            ec = GRIS if tenue else "black"
            ax.scatter([x], [y], s=900, color=fc, edgecolor=ec, zorder=2, lw=1.2)
            ax.text(x, y, str(etiquetas.get(k, k)), ha="center", va="center",
                    color=GRIS if tenue else "white", fontsize=12, fontweight="bold",
                    zorder=3)
            ax.text(x, y - 0.38, f"f={f[k - 1] if k not in etiquetas else f[etiquetas[k] - 1]}",
                    ha="center", va="top", fontsize=8.5, color="#2d3748", zorder=3,
                    bbox=dict(fc="white", ec="none", pad=0.6, alpha=0.85))
        ax.set_title(titulo, fontsize=11)
        ax.set_xlim(0.3, (n or len(pos)) + 0.7)
        niveles = min(y for _, y in pos.values()) if pos else 0
        ax.set_ylim(niveles - 0.8, 0.6)
        ax.axis("off")

    # --- Figura 1: regla (i) -------------------------------------------------
    f = [2, 3, 4]
    c, K = abb_optimo(f)
    fig, axs = plt.subplots(1, 2, figsize=(8, 3.3))
    dibujar(axs[0], goloso(f, 1), f, "Goloso (i): raíz = clave 3 (la más buscada)\ncosto = 16",
            ROJO, resaltar=3)
    dibujar(axs[1], arbol_de_tabla(K, 0, 3), f, "Óptimo: raíz = clave 2\ncosto = 15", VERDE)
    fig.suptitle("Regla (i) con f = (2, 3, 4)", fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(os.path.join(carpeta, "ejercicio-02-fig1.png"), dpi=140)
    plt.close(fig)

    # --- Figura 2: regla (ii) ------------------------------------------------
    f = [4, 2, 5]
    c, K = abb_optimo(f)
    fig, axs = plt.subplots(1, 2, figsize=(8, 3.3))
    dibujar(axs[0], goloso(f, 2), f,
            "Goloso (ii): raíz = clave 2 (máximo 5, el menor)\ncosto = 20", ROJO)
    dibujar(axs[1], arbol_de_tabla(K, 0, 3), f, "Óptimo: raíz = clave 3\ncosto = 19", VERDE)
    fig.suptitle("Regla (ii) con f = (4, 2, 5)", fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(os.path.join(carpeta, "ejercicio-02-fig2.png"), dpi=140)
    plt.close(fig)

    # --- Figura 3: el intercambio que no se puede escribir -----------------------
    f = [2, 3, 4]
    opt = (2, (1, None, None), (3, None, None))
    ilegal = (2, (1, None, None), (3, None, None))        # misma forma, etiquetas cambiadas
    fig, axs = plt.subplots(1, 3, figsize=(12, 3.5))
    dibujar(axs[0], opt, f, "Árbol óptimo T\ncosto = 15", VERDE, n=3)
    dibujar(axs[1], ilegal, f,
            "Cambiar las etiquetas de la raíz y de la clave 3\n"
            "recorrido en orden = 1, 3, 2: NO es un ABB\n"
            "(costo 14, inalcanzable)",
            ROJO, etiquetas={2: 3, 3: 2}, malas={(2, 3)}, n=3)
    dibujar(axs[2], rotar_izquierda(opt), f,
            "Rotación (lo único legal): la clave 3 sube\ncosto = 16 = 15 + (3 + 2) - (4 + 0)",
            AZUL, n=3, resaltar=3)
    fig.suptitle("Intento de intercambio para la regla (i) con f = (2, 3, 4)",
                 fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(os.path.join(carpeta, "ejercicio-02-fig3.png"), dpi=140)
    plt.close(fig)

    # --- Animación: la regla (i) construyendo un árbol cuando f crece despacio ---------
    f = [10, 11, 12, 13, 14, 15, 16]
    n = len(f)
    c, K = abb_optimo(f)
    final = goloso(f, 1)
    opt = arbol_de_tabla(K, 0, n)
    pasos = []                                   # (i, j, k) en el orden de la recursión

    def rec(i, j):
        if i == j:
            return
        k = elegir_raiz(f, sumas_prefijo(f), i, j, 1)
        pasos.append((i, j, k))
        rec(i, k - 1)
        rec(k, j)
    rec(0, n)
    fotogramas = []
    todas = set(range(1, n + 1))
    elegidas = set()
    for t, (i, j, k) in enumerate(pasos, 1):
        elegidas.add(k)
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7, 5.4),
                                       gridspec_kw={"height_ratios": [3, 1.4]})
        dibujar(ax1, final, f, f"Paso {t}: intervalo {{{i + 1}..{j}}}, la clave más buscada es {k} "
                f"(f = {f[k - 1]})", AZUL, tenues=todas - elegidas, resaltar=k, n=n)
        barras = [GRIS] * n
        for x in range(i, j):
            barras[x] = "#90cdf4"
        barras[k - 1] = NARANJA
        ax2.bar(range(1, n + 1), f, color=barras, edgecolor="black")
        ax2.set_ylim(0, 19)
        ax2.set_xticks(range(1, n + 1))
        ax2.set_xlabel("clave")
        ax2.set_ylabel("frecuencia")
        fig.tight_layout()
        fig.canvas.draw()
        fotogramas.append(Image.fromarray(
            __import__("numpy").asarray(fig.canvas.buffer_rgba())[:, :, :3]).copy())
        plt.close(fig)
    fig, axs = plt.subplots(1, 2, figsize=(7, 5.4))
    dibujar(axs[0], final, f, f"Goloso (i): un camino\ncosto = {costo(final, f)}", ROJO, n=n)
    dibujar(axs[1], opt, f, f"Óptimo: casi equilibrado\ncosto = {costo(opt, f)}", VERDE, n=n)
    fig.tight_layout()
    fig.canvas.draw()
    ultimo = Image.fromarray(__import__("numpy").asarray(fig.canvas.buffer_rgba())[:, :, :3]).copy()
    plt.close(fig)
    ancho = max(im.width for im in fotogramas + [ultimo])
    alto = max(im.height for im in fotogramas + [ultimo])

    def lienzo(im):
        fondo = Image.new("RGB", (ancho, alto), "white")
        fondo.paste(im, (0, 0))
        return fondo
    marcos = [lienzo(im) for im in fotogramas] + [lienzo(ultimo)] * 2
    marcos[0].save(os.path.join(carpeta, "ejercicio-02-animacion.gif"), save_all=True,
                   append_images=marcos[1:], duration=1300, loop=0)
    assert costo(final, f) == 336 and costo(opt, f) == 221
    print("\nFiguras generadas: ejercicio-02-fig1.png, fig2.png, fig3.png, "
          "ejercicio-02-animacion.gif")


if __name__ == "__main__":
    main()
