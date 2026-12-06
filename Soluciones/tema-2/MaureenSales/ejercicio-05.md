# Ejercicio 5 — Lo que garantiza Dinic si se detiene antes en un emparejamiento

**Tema 2 · Diseño y Análisis de Algoritmos · MatCom 2026**
Temas: emparejamiento bipartito como flujo, redes unitarias, grafo de niveles, la distancia sube en cada fase, descomposición en caminos, goloso sobre la intersección de dos matroides · Dificultad: ★★★

---

## Enunciado

> Sea $M$ el emparejamiento que tiene Dinic sobre la red bipartita después de algunas fases, y $M^*$ uno máximo.
> (a) Demuestra que después de la primera fase $M$ es maximal: ninguna arista del grafo tiene sus dos extremos libres. ¿Qué fracción de $|M^*|$ garantiza eso? Compáralo con lo que garantiza el goloso sobre la intersección de dos matroides de partición.
> (b) Sea $j$ el número de aristas de $M$ en un camino de aumento más corto. Demuestra que $|M| \ge \frac{j}{j+1} |M^*|$, con el lema de la red residual unitaria, el del flujo que falta y la descomposición en caminos.
> (c) Usa que la distancia de $s$ a $t$ sube en cada fase y la paridad de las distancias en la red bipartita para decir qué fracción de $|M^*|$ garantiza Dinic si se detiene después de $p$ fases.

---

## 1. Marco teórico y planteamiento

La pregunta del ejercicio es práctica: si se corta Dinic antes de que termine, ¿cuánto emparejamiento se tiene ya? Para responderla hacen falta emparejamientos, caminos de aumento, flujos y las fases de Dinic. Uso un ejemplo pequeño en todo el marco: $X = \{x_1, x_2\}$, $Y = \{y_1, y_2\}$ y las aristas $x_1y_1$, $x_2y_1$, $x_2y_2$.

### 1.1 Maximal no es máximo

Un **emparejamiento** es un conjunto de aristas sin extremos comunes: parejas de baile en las que nadie baila con dos a la vez. Un vértice que no está en ninguna arista de $M$ está **libre**. Hay dos palabras que se confunden:

| | definición | en el ejemplo |
|---|---|---|
| **maximal** | no se le puede añadir ninguna arista | $\{x_2y_1\}$: las otras dos aristas chocan con ella |
| **máximo** | tiene el mayor tamaño posible | $\{x_1y_1, x_2y_2\}$, tamaño 2 |

$\{x_2y_1\}$ es maximal y no es máximo: una mala primera elección bloquea, como el intervalo largo del ejercicio 4.

### 1.2 Caminos de aumento

Un **camino de aumento** alterna aristas fuera y dentro de $M$ y empieza y termina en vértices libres. En el ejemplo, con $M = \{x_2y_1\}$:

$$
x_1 \xrightarrow{\notin M} y_1 \xrightarrow{\in M} x_2 \xrightarrow{\notin M} y_2 .
$$

Intercambiar las aristas del camino (las de fuera entran y las de dentro salen) agranda $M$ en uno, porque hay una más fuera que dentro: $\{x_2y_1\} \to \{x_1y_1, x_2y_2\}$. El **teorema de Berge** dice que $M$ es máximo si y solo si no tiene caminos de aumento. Un camino de aumento con $j$ aristas **de $M$** tiene $2j + 1$ aristas; ese $j$ es el protagonista de (b).

### 1.3 Flujos, residual y "lo que falta"

En una red con fuente $s$, sumidero $t$ y capacidades, la **residual** $G_f$ de un flujo $f$ dice qué se puede cambiar todavía: una arista hacia delante si queda capacidad, y una arista **inversa** si ya pasa flujo, que significa "esto se puede deshacer". Un camino de $s$ a $t$ en la residual permite mandar una unidad más. Si $f^*$ es máximo, el flujo máximo de la residual es exactamente $|f^*| - |f|$: la residual guarda todo lo que falta por mejorar.

### 1.4 Dinic: fases y distancias que suben

Dinic trabaja por **fases**. En cada una calcula con BFS la distancia de cada vértice a $s$ en la residual, se queda con las aristas que avanzan exactamente un nivel (el **grafo de niveles**, que contiene todos los caminos más cortos) y manda flujo por ellos hasta agotarlos. Como cada fase cierra todos los caminos de la longitud mínima, la siguiente distancia es mayor: es como cerrar todas las rutas cortas de una ciudad, que obliga a dar más vuelta.

### 1.5 Emparejamientos como intersección de dos matroides

Un **matroide de partición** reparte los elementos en grupos y acepta los conjuntos que toman como mucho uno por grupo. Un emparejamiento bipartito toma como mucho una arista por cada $x$ (un matroide de partición) **y** como mucho una por cada $y$ (otro): es la **intersección de dos matroides**. No es un matroide (el ejemplo rompe (I3)), así que, por lo visto en el ejercicio 4, el goloso no es óptimo; sobre la intersección de dos matroides garantiza la mitad. Es la comparación que pide (a).

### 1.6 La red y las herramientas

El grafo bipartito tiene lados $X$ e $Y$. La red agrega una fuente $s$ con una arista a cada $x \in X$, una arista de cada $y \in Y$ al sumidero $t$, y orienta las aristas del grafo de $X$ a $Y$, todas con capacidad 1. Un flujo entero de valor $k$ es un emparejamiento de tamaño $k$: sus aristas $X \to Y$ con flujo 1.

Es una **red unitaria**: capacidades 1, sin antiparalelas, y cada vértice interno tiene una sola arista de entrada ($x$) o una sola de salida ($y$). Uso cuatro resultados:

- **La distancia sube.** Si $d$ es la distancia de $s$ a $t$ al empezar una fase, al terminarla todo camino de $s$ a $t$ en la residual tiene al menos $d + 1$ aristas.
- **La residual es unitaria.** La residual de un flujo entero en una red unitaria es unitaria.
- **Lo que falta.** Si $f^*$ es máximo, el flujo máximo de la residual $G_f$ vale $|f^*| - |f|$.
- **Descomposición.** Un flujo entero de valor $k$ en una red unitaria se descompone en $k$ caminos de $s$ a $t$ **sin vértices internos comunes**.

**Cómo es un camino en la residual.** Con un emparejamiento $M$, la residual tiene:

| arista | en la residual |
|---|---|
| $s \to x$ | si $x$ está libre |
| $x \to y$ | si $(x, y) \notin M$ |
| $y \to x$ | si $(x, y) \in M$ (la inversa) |
| $y \to t$ | si $y$ está libre |

Un camino simple de $s$ a $t$ sale de $s$ a un $x_0$ libre, alterna $x \to y$ por aristas fuera de $M$ e $y \to x$ por aristas de $M$, y entra a $t$ desde un $y_k$ libre:

$$
s,\; x_0,\; y_0,\; x_1,\; y_1,\; \dots,\; x_k,\; y_k,\; t \qquad (2k + 3 \text{ aristas},\; k \text{ de ellas de } M).
$$

Es exactamente un **camino de aumento** de $M$ en el grafo, con $2k + 1$ aristas, más las dos de los extremos. En el ejemplo de 1.1, con $M = \{x_2y_1\}$, es $s \to x_1 \to y_1 \to x_2 \to y_2 \to t$: cinco aristas y $k = 1$. De aquí sale todo el ejercicio: **las distancias de $s$ a $t$ son impares**, y un camino de largo $2k + 3$ usa $k$ aristas de $M$.

![Ilustración](svgviewer-dinic-bipartito.png)

## 2. (a) Después de la primera fase, $M$ es maximal

La idea es traducir "maximal" al lenguaje de la red: una arista con los dos extremos libres sería un camino $s, x, y, t$ de 3 aristas en la residual, y la primera fase de Dinic los agota todos.

**Demostración.** Si el grafo no tiene aristas, $M = \emptyset$ es maximal y no hay nada que probar. Si tiene, la distancia de $s$ a $t$ al empezar la primera fase es $d = 3$ (el camino $s, x, y, t$ con cualquier arista $(x, y)$). Por el lema de la distancia, al terminar la fase todo camino de $s$ a $t$ en la residual tiene al menos 4 aristas, y por la paridad, al menos 5.

Supón que alguna arista $(x, y)$ tiene sus dos extremos libres después de la fase. Entonces $s \to x$ (porque $x$ está libre), $x \to y$ (porque $(x, y) \notin M$) e $y \to t$ (porque $y$ está libre) están en la residual, y forman un camino de 3 aristas. Contradicción. $\square$

**Qué fracción garantiza.** Un emparejamiento maximal tiene al menos la mitad del máximo: cada arista de $M^*$ tiene un extremo cubierto por $M$ (si no, se podría agregar), y cada arista de $M$ cubre dos extremos, que tocan a lo sumo dos aristas de $M^*$ (que es un emparejamiento). Así que

$$
|M^*| \le 2\,|M| \qquad\Longrightarrow\qquad |M| \ge \tfrac12\,|M^*| .
$$

**Comparación con el goloso.** Los emparejamientos bipartitos son la intersección de dos matroides de partición (cupo 1 por vértice de cada lado). Sin (I3), el goloso puede fallar, y sobre la intersección de dos matroides garantiza **la mitad** del peso óptimo para todo $w \ge 0$. Con pesos iguales, el goloso agrega aristas mientras pueda, y lo que devuelve es un emparejamiento maximal: la misma garantía $1/2$, y por la misma razón. La primera fase de Dinic **es** un goloso de emparejamiento maximal (la búsqueda con puntero manda una unidad por cada camino $s, x, y, t$ que encuentra libre), y no garantiza más que él. La diferencia aparece en las fases siguientes, que el goloso no tiene: deshacen decisiones por las aristas inversas.

La garantía $1/2$ es ajustada: en el camino $x_1, y_1, x_2, y_2$ (aristas $x_1y_1$, $x_2y_1$, $x_2y_2$), si la fase toma $x_2y_1$, queda maximal con tamaño 1 y el máximo es 2.

## 3. (b) $|M| \ge \frac{j}{j+1}\,|M^*|$

**La intuición.** Lo que le falta a $M$ para ser máximo se puede repartir en caminos de aumento que no se pisan. Si cada uno es largo, cada uno "consume" muchas aristas de $M$, y como no pueden compartirlas, $M$ tiene que ser grande. Con $j = 3$, por ejemplo, cada unidad que falta usa 3 aristas de $M$ distintas, así que falta como mucho $|M|/3$: se tiene al menos el $75\,\%$ del máximo.

Sea $f$ el flujo de $M$, $f^*$ el de $M^*$, y $j$ el número de aristas de $M$ en un camino de aumento más corto. Por la sección 1, un camino de aumento con $j$ aristas de $M$ es un camino de $s$ a $t$ en la residual con $2j + 3$ aristas, así que la distancia de $s$ a $t$ en $G_f$ es exactamente $2j + 3$. (Si no hay camino de aumento, $M$ es máximo y no hay nada que probar.)

**Demostración.**

1. Por el lema de lo que falta, el flujo máximo de $G_f$ vale $|M^*| - |M|$.
2. Por el lema de la residual unitaria, $G_f$ es unitaria; por la descomposición, ese flujo se descompone en $|M^*| - |M|$ caminos de $s$ a $t$ en $G_f$, **sin vértices internos comunes**.
3. Cada uno es un camino simple de $s$ a $t$ en $G_f$, así que tiene la forma de la sección 1, con $k$ aristas de $M$ y $2k + 3 \ge 2j + 3$ aristas: **usa al menos $j$ aristas de $M$**, recorridas al revés ($y_i \to x_{i+1}$).
4. Los dos extremos de una arista de $M$ que usa un camino son vértices internos de ese camino. Como los caminos no comparten vértices internos, **no comparten aristas de $M$**.

Contando las aristas de $M$ que usan los caminos:

$$
j\,\big(|M^*| - |M|\big) \;\le\; |M|
\qquad\Longrightarrow\qquad
|M| \;\ge\; \frac{j}{j+1}\,|M^*| . \qquad\square
$$

El paso que la descomposición necesita es que los caminos no compartan vértices internos, y eso lo da la red **unitaria**: por cada vértice interno pasa a lo sumo una unidad. Sin esa condición (por ejemplo, con capacidades mayores en $s \to x$), dos caminos podrían usar la misma arista de $M$ y la cuenta del punto 4 se cae.

**Es ajustada.** Una escalera $x_1 y_1 x_2 y_2 \dots x_m y_m$ con la primera fase emparejando cada $x_i$ con $y_{i-1}$ deja $|M| = m - 1$, $|M^*| = m$, y un único camino de aumento que recorre la escalera entera, con $j = m - 1$ aristas de $M$: $|M| = \frac{j}{j+1}|M^*|$ con igualdad. Es la de la ilustración con $m = 3$.

## 4. (c) Después de $p$ fases

Ahora se juntan las piezas: (b) dice que basta con que los caminos de aumento sean largos, y las fases de Dinic se encargan de alargarlos. Solo falta contar cuánto crecen por fase.

**Paridad.** Por la sección 1, toda distancia de $s$ a $t$ en la residual de un emparejamiento es impar, de la forma $2k + 3$.

**Las distancias suben de a dos.** Si una distancia impar tiene que crecer, no puede pasar de 3 a 4: salta a 5, después a 7, y así. Formalmente, sea $d_i$ la distancia al empezar la fase $i$. La primera es $d_1 = 3$. Por el lema de la distancia, $d_{i+1} \ge d_i + 1$, y como las dos son impares, $d_{i+1} \ge d_i + 2$. Por inducción, $d_i \ge 2i + 1$, y al terminar la fase $p$ la distancia es al menos $2p + 3$ (si Dinic no terminó antes).

**La fracción.** Distancia al menos $2p + 3$ quiere decir que todo camino de aumento tiene al menos $p$ aristas de $M$: $j \ge p$. Por (b), y como $j/(j+1)$ crece con $j$,

$$
\boxed{\;|M| \;\ge\; \frac{p}{p+1}\,|M^*| \quad\text{después de } p \text{ fases}\;}
$$

Con $p = 1$ es el $1/2$ de (a). Con $p = 9$ fases se tiene el 90 % del máximo, y con $p = \lceil 1/\varepsilon \rceil$ fases, un $(1 - \varepsilon)$ del máximo, en $O(E/\varepsilon)$, porque cada fase de una red unitaria cuesta $O(E)$. Es la misma cuenta de la cota de $O(\sqrt V)$ fases de Hopcroft-Karp, vista al revés: allí se usa que con distancia grande queda poco por mandar; aquí, cuánto es ese poco.

Sin la paridad, el lema de la distancia solo daría $d \ge p + 3$ y $j \ge \lceil p/2 \rceil$: la mitad de las fases desperdiciadas en la cuenta.

---

## 5. Casos de prueba

Dinic con el puntero de arista actual, guardando el emparejamiento al terminar cada fase. En grafos bipartitos al azar compruebo, fase por fase:

1. que después de la primera fase $M$ es maximal;
2. que la distancia es impar y sube al menos 2 por fase;
3. que $|M| \ge \frac{j}{j+1}|M^*|$ con $j$ calculado por BFS, y que $|M| \ge \frac{p}{p+1}|M^*|$;
4. y que las cotas son ajustadas en las escaleras.

```python
import random
from collections import deque

INF = float("inf")

def red(n, aristas):
    """Aristas e y e^1 = su inversa. Devuelve listas de adyacencia, destino y capacidad."""
    ady, hacia, cap = [[] for _ in range(n)], [], []
    for u, v, c in aristas:
        ady[u].append(len(hacia)); hacia.append(v); cap.append(c)
        ady[v].append(len(hacia)); hacia.append(u); cap.append(0)
    return ady, hacia, cap

def niveles(ady, hacia, cap, s):
    nivel = [-1] * len(ady)
    nivel[s] = 0
    cola = deque([s])
    while cola:
        u = cola.popleft()
        for e in ady[u]:
            if cap[e] > 0 and nivel[hacia[e]] < 0:
                nivel[hacia[e]] = nivel[u] + 1
                cola.append(hacia[e])
    return nivel

def empujar(u, x, t, ady, hacia, cap, nivel, it):
    if u == t:
        return x
    while it[u] < len(ady[u]):
        e = ady[u][it[u]]
        v = hacia[e]
        if cap[e] > 0 and nivel[v] == nivel[u] + 1:
            y = empujar(v, min(x, cap[e]), t, ady, hacia, cap, nivel, it)
            if y > 0:
                cap[e] -= y
                cap[e ^ 1] += y
                return y
        it[u] += 1
    return 0

def dinic_por_fases(L, R, aristas_xy, orden_s=None):
    """Emparejamiento (como conjunto de pares) y distancia al empezar cada fase."""
    n, s, t = L + R + 2, 0, L + R + 1
    A = [(s, 1 + x, 1) for x in (orden_s or range(L))]
    primera = len(A)
    A += [(1 + x, 1 + L + y, 1) for x, y in aristas_xy]
    A += [(1 + L + y, t, 1) for y in range(R)]
    ady, hacia, cap = red(n, A)
    fases = []
    while True:
        nivel = niveles(ady, hacia, cap, s)
        if nivel[t] < 0:
            return fases
        it = [0] * n
        while empujar(s, INF, t, ady, hacia, cap, nivel, it) > 0:
            pass
        M = {aristas_xy[k] for k in range(len(aristas_xy)) if cap[2 * (primera + k)] == 0}
        fases.append((nivel[t], M))
```

Los oráculos: maximalidad, el máximo por fuerza bruta en grafos chicos (y el de la última fase en los grandes), y $j$ por BFS sobre caminos alternantes.

```python
import itertools

def es_emparejamiento(M):
    xs, ys = [x for x, _ in M], [y for _, y in M]
    return len(xs) == len(set(xs)) and len(ys) == len(set(ys))

def es_maximal(M, aristas_xy):
    xs, ys = {x for x, _ in M}, {y for _, y in M}
    return all(x in xs or y in ys for x, y in aristas_xy)

def maximo_bruto(aristas_xy):
    for k in range(len(aristas_xy), -1, -1):
        if any(es_emparejamiento(C) for C in itertools.combinations(aristas_xy, k)):
            return k

def j_mas_corto(M, L, R, aristas_xy):
    """Aristas de M en un camino de aumento más corto (None si M es máximo)."""
    pareja_y = {y: x for x, y in M}
    libres_x = [x for x in range(L) if x not in {a for a, _ in M}]
    vecinos = {x: [y for a, y in aristas_xy if a == x] for x in range(L)}
    dist = {x: 0 for x in libres_x}              # dist[x] = aristas de M usadas para llegar a x
    cola = deque(libres_x)
    while cola:
        x = cola.popleft()
        for y in vecinos[x]:
            if (x, y) in M:
                continue
            if y not in pareja_y:
                return dist[x]                   # BFS: el primero que se encuentra es el más corto
            x2 = pareja_y[y]
            if x2 not in dist:
                dist[x2] = dist[x] + 1
                cola.append(x2)
    return None

def bipartito_al_azar(rng, L, R, p):
    return [(x, y) for x in range(L) for y in range(R) if rng.random() < p]

rng = random.Random(5)
grafos = fases_vistas = 0
peor_b, peor_c = INF, INF
for _ in range(400):
    L, R = rng.randint(1, 6), rng.randint(1, 6)
    E = bipartito_al_azar(rng, L, R, rng.choice([0.3, 0.5]))
    rng.shuffle(E)
    if not E:
        continue
    fases = dinic_por_fases(L, R, E)
    opt = maximo_bruto(E)
    assert len(fases[-1][1]) == opt
    assert es_maximal(fases[0][1], E)                                   # (a)
    ds = [d for d, _ in fases]
    assert ds[0] == 3 and all(d % 2 == 1 for d in ds)                   # paridad
    assert all(b >= a + 2 for a, b in zip(ds, ds[1:]))                  # suben de a 2
    for p, (_, M) in enumerate(fases, start=1):
        j = j_mas_corto(M, L, R, E)
        if j is not None:
            assert len(M) * (j + 1) >= j * opt                          # (b)
            peor_b = min(peor_b, len(M) * (j + 1) / (j * opt))
        assert len(M) * (p + 1) >= p * opt                              # (c)
        peor_c = min(peor_c, len(M) * (p + 1) / (p * opt))
        fases_vistas += 1
    grafos += 1
print(f"{grafos} grafos bipartitos chicos, {fases_vistas} fases: maximal tras la primera,")
print(f"  distancias impares que suben de a 2, y las cotas (b) y (c) en cada fase")
print(f"  menor |M| / cota: (b) {peor_b:.3f}   (c) {peor_c:.3f}   (1.000 = se alcanza)")

# grafos más grandes: el máximo es el de la última fase
print(f"\n{'L=R':>5} {'fases':>6} {'distancias':>22} {'|M| tras cada fase / |M*|':>40}")
for n in (30, 100, 300):
    E = bipartito_al_azar(rng, n, n, 3 / n)
    fases = dinic_por_fases(n, n, E)
    opt = len(fases[-1][1])
    for p, (_, M) in enumerate(fases, start=1):
        assert len(M) * (p + 1) >= p * opt
    print(f"{n:5} {len(fases):6} {str([d for d, _ in fases]):>22} "
          f"{' '.join(f'{len(M) / opt:.3f}' for _, M in fases):>40}")
```

Las escaleras: la de tamaño $m$, con la primera fase emparejando $x_i$ con $y_{i-1}$, deja $|M| = m - 1$ y $j = m - 1$, y alcanza la cota de (b) con igualdad.

```python
def escalera(m):
    aristas, orden_s = [], list(range(1, m)) + [0]        # x_1 al final de la lista de s
    for i in range(m):
        if i > 0:
            aristas.append((i, i - 1))                      # primero y_{i-1}
        aristas.append((i, i))
    return m, m, aristas, orden_s

print(f"\n{'m':>3} {'|M| tras fase 1':>16} {'j':>3} {'j/(j+1)·|M*|':>13} {'fases':>6}")
for m in (2, 3, 5, 10):
    L, R, E, orden = escalera(m)
    fases = dinic_por_fases(L, R, E, orden)
    M1 = fases[0][1]
    j = j_mas_corto(M1, L, R, E)
    print(f"{m:3} {len(M1):16} {j:3} {j / (j + 1) * m:13.2f} {len(fases):6}")
    assert len(M1) == m - 1 == j
```

### Salida

```text
375 grafos bipartitos chicos, 419 fases: maximal tras la primera,
  distancias impares que suben de a 2, y las cotas (b) y (c) en cada fase
  menor |M| / cota: (b) 1.000   (c) 1.000   (1.000 = se alcanza)

  L=R  fases             distancias                |M| tras cada fase / |M*|
   30      3             [3, 5, 11]                        0.828 0.966 1.000
  100      4          [3, 5, 9, 11]                  0.868 0.978 0.989 1.000
  300     12 [3, 5, 7, 9, 11, 13, 15, 17, 19, 21, 31, 47] 0.848 0.929 0.947 0.961 0.968 0.975 0.979 0.982 0.986 0.993 0.996 1.000

  m  |M| tras fase 1   j  j/(j+1)·|M*|  fases
  2                1   1          1.00      2
  3                2   2          2.00      2
  5                4   4          4.00      2
 10                9   9          9.00      2
```

**Lectura.** En los grafos chicos, las dos cotas se cumplen en todas las fases, y el menor cociente $|M|/\text{cota}$ es 1: hay fases donde se alcanzan con igualdad. En los grafos grandes al azar las distancias son siempre impares y suben al menos de a 2 (con $L = R = 300$, de a 2 durante diez fases y después de golpe a 31 y 47), y la fracción después de la primera fase, entre 0,83 y 0,87, ya está muy por encima de $1/2$. La cota de (c) es una garantía para toda entrada; lo típico es mucho mejor. Las escaleras muestran que la de (b) es ajustada: $|M| = j$ y $|M^*| = j + 1$.

## 6. Conclusión

| después de | Dinic garantiza | por qué |
|---|---|---|
| 1 fase | $\frac12|M^*|$, $M$ maximal | distancia $\ge 5$: no queda camino $s, x, y, t$ |
| una fase con camino de aumento más corto de $j$ aristas de $M$ | $\frac{j}{j+1}|M^*|$ | lo que falta se descompone en caminos disjuntos con $\ge j$ aristas de $M$ cada uno |
| $p$ fases | $\frac{p}{p+1}|M^*|$ | distancias impares que suben de a 2: $j \ge p$ |
| goloso sobre dos matroides | $\frac12$ | lo mismo que la primera fase, y no tiene más fases |

---

**Uso de IA**: implementación de algoritmos, generación de casos de prueba y correcciones de redacción.
