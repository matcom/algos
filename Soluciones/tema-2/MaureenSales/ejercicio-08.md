# Ejercicio 8 — Dinic contra push-relabel FIFO, medidos con conteos

**Tema 2 · Diseño y Análisis de Algoritmos · MatCom 2026**
Temas: Dinic y el puntero de arista actual, redes unitarias y Hopcroft-Karp, push-relabel FIFO, relabel global y gap, cotas de operaciones contra lo medido · Dificultad: ★★

---

## Enunciado

> Corre Dinic y push-relabel FIFO con relabel global y gap sobre tres familias: las escaleras bipartitas, el embudo y redes en capas al azar. Cuenta fases y aristas examinadas en Dinic, y empujes y subidas de altura en push-relabel, para al menos cinco tamaños por familia. Para cada familia y cada algoritmo, di cuál de las cotas $O(E \sqrt V)$, $O(V^2 E)$ y $O(V^3)$ se aplica y qué tan cerca queda lo medido. Informa los tiempos también, y explica por qué los conteos son más fiables que los segundos para comparar con las cotas.

---

## 1. Marco teórico

Este ejercicio no pide una demostración, sino un **experimento**: correr dos algoritmos de flujo máximo y comparar lo que hacen con lo que sus cotas permiten. Para leer los números hay que saber qué cuenta cada cota.

### 1.1 Flujo máximo y red residual

Una red tiene una fuente $s$, un sumidero $t$ y una capacidad en cada arista; el flujo máximo es lo máximo que se puede mandar de $s$ a $t$ sin pasarse de las capacidades, como agua por tuberías de distinto grosor. La **red residual** dice qué se puede cambiar del flujo actual: capacidad que sobra hacia delante y flujo que se puede **deshacer** hacia atrás. Los dos algoritmos trabajan sobre ella, de maneras muy distintas.

### 1.2 Dinic: caminos más cortos por fases

Dinic avanza **por fases**. En cada una hace una búsqueda en anchura desde $s$, se queda con las aristas que avanzan exactamente un nivel (el **grafo de niveles**) y manda flujo por esos caminos más cortos hasta que no quede ninguno (un **flujo bloqueante**). El **puntero de arista actual** recuerda, en cada vértice, por qué arista iba la búsqueda, para no volver a mirar las que ya se vio que no sirven. Cada fase alarga la distancia de $s$ a $t$, así que hay a lo sumo $V - 1$ fases. Lo natural para medirlo es contar **fases** y **aristas examinadas**.

### 1.3 Redes unitarias y Hopcroft-Karp

En una **red unitaria** (capacidades 1, y cada vértice interno con una sola arista de entrada o una sola de salida), como la de un emparejamiento bipartito, por cada vértice pasa a lo sumo una unidad. Ahí una fase de Dinic cuesta $O(E)$ y hay menos de $2\sqrt V + 1$ fases: tras $\sqrt V$ fases los caminos son tan largos que queda poco por mandar, y cada fase restante manda al menos una unidad. Es la cota $O(E\sqrt V)$ de Hopcroft-Karp. El ejercicio 5 hizo esa misma cuenta desde el otro lado.

### 1.4 Push-relabel: excesos y alturas

Push-relabel no busca caminos. Empieza **inundando**: satura todas las aristas que salen de $s$, y deja **exceso** (agua de más) en los vértices. Cada vértice tiene una **altura**, y el exceso solo puede **empujarse** cuesta abajo, a un vecino exactamente un escalón más bajo. Si un vértice con exceso no puede empujar a nadie, se **sube** su altura (*relabel*). El exceso que llega a $t$ es flujo, y el que no cabe acaba volviendo a $s$. El invariante $h(u) \le h(v) + 1$ en cada arista residual es lo que garantiza que el resultado es un flujo máximo. La versión **FIFO** atiende los vértices con exceso en orden de cola. Lo natural para medirlo es contar **empujes** y **subidas**.

### 1.5 Dos heurísticas: relabel global y gap

Subir de a un escalón puede ser lentísimo cuando mucho exceso tiene que volver a $s$. El **relabel global** recalcula de golpe todas las alturas como distancias reales en la residual (a $t$, o a $s$ más $V$). La heurística del **gap** detecta una altura vacía: lo que está por encima ya no puede llegar a $t$, y se sube de una vez para que vuelva a $s$. Las dos solo suben alturas y respetan el invariante, así que heredan las cotas.

### 1.6 Cotas frente a mediciones

Una cota $O(\cdot)$ es una **garantía para toda red**, también para las peores. Que una familia concreta quede muy por debajo no la hace falsa. Para decir que una cota es **ajustada** hace falta una familia construida para alcanzarla. Y como las cotas cuentan **operaciones**, compararlas con segundos mezcla el costo de cada operación, que depende de la máquina y del lenguaje. Por eso el ejercicio pide conteos.

### 1.7 Qué cota vale dónde

| algoritmo | cota | hipótesis |
|---|---|---|
| Dinic | $O(V^2 E)$ | toda red: a lo sumo $V - 1$ fases (la distancia de $s$ a $t$ sube en cada una) y $O(VE)$ por fase |
| Dinic | $O(E\sqrt V)$ | **red unitaria**: menos de $2\sqrt V + 1$ fases, cada una en $O(E)$ |
| push-relabel genérico | $O(V^2 E)$ | toda red: menos de $2V^2$ subidas, a lo sumo $2VE$ empujes saturantes y $O(V^2 E)$ no saturantes |
| push-relabel FIFO | $O(V^3)$ | toda red: menos de $4V^3$ empujes no saturantes, más $O(VE)$ de recorrer listas |

Las dos heurísticas respetan el invariante $h(u) \le h(v) + 1$ en las aristas residuales y no bajan alturas, así que **heredan** la correctitud y las cotas de operaciones, leyendo "reetiquetado" como "cualquier subida de altura". Lo que no heredan es su propio costo: un relabel global son dos búsquedas en anchura, $O(V + E)$, y hecho cada $V$ subidas, como aquí, suma $O(VE)$.

Para cada familia:

| familia | ¿unitaria? | Dinic | FIFO |
|---|---|---|---|
| escaleras bipartitas | sí | $O(E\sqrt V)$ (y $O(V^2E)$) | $O(V^3)$ (y $O(V^2E)$) |
| embudo | no | $O(V^2E)$ | $O(V^3)$ (y $O(V^2E)$) |
| capas al azar | no | $O(V^2E)$ | $O(V^3)$ (y $O(V^2E)$) |

La red bipartita de una escalera es unitaria: capacidades 1, sin antiparalelas, cada $x$ con una sola arista de entrada y cada $y$ con una sola de salida.

## 2. Las implementaciones

La red residual guarda las aristas en pares, con la inversa de $k$ en $k \oplus 1$. Dinic es el de siempre, con el puntero de arista actual; cuenta las fases y cada arista que **mira**, en la búsqueda en anchura o en la de profundidad.

```python
import math, random, sys, time
from collections import deque
sys.setrecursionlimit(10_000)          # la búsqueda de Dinic baja un nivel por llamada

class Red:
    def __init__(self, n, aristas):
        self.n, self.ady, self.dst, self.cap = n, [[] for _ in range(n)], [], []
        for u, v, c in aristas:
            for a, b, x in ((u, v, c), (v, u, 0)):
                self.ady[a].append(len(self.dst)); self.dst.append(b); self.cap.append(x)

def dinic(R, s, t):
    n, dst, cap, ady = R.n, R.dst, R.cap, R.ady
    cuenta = {"fases": 0, "examinadas": 0}
    total = 0
    while True:
        nivel = [-1] * n
        nivel[s] = 0
        cola = deque([s])
        while cola:
            u = cola.popleft()
            for k in ady[u]:
                cuenta["examinadas"] += 1
                if cap[k] > 0 and nivel[dst[k]] < 0:
                    nivel[dst[k]] = nivel[u] + 1
                    cola.append(dst[k])
        if nivel[t] < 0:
            return total, cuenta
        cuenta["fases"] += 1
        actual = [0] * n
        def bloquear(u, f):
            if u == t:
                return f
            while actual[u] < len(ady[u]):
                k = ady[u][actual[u]]
                cuenta["examinadas"] += 1
                v = dst[k]
                if cap[k] > 0 and nivel[v] == nivel[u] + 1:
                    d = bloquear(v, min(f, cap[k]))
                    if d:
                        cap[k] -= d; cap[k ^ 1] += d
                        return d
                actual[u] += 1
            return 0
        while (f := bloquear(s, math.inf)):
            total += f
```

Push-relabel FIFO **descarga** el vértice del frente de la cola: empuja por la arista actual mientras sea admisible, avanza el puntero si no lo es, y si el puntero llega al final, sube la altura (es legal por el lema de la arista actual) y el vértice vuelve al final de la cola. El relabel global recalcula las alturas como distancias residuales a $t$, o a $s$ más $V$, cada $V$ subidas; el gap sube de golpe a $V + 1$ a todo lo que quedó por encima de una altura vacía menor que $V$.

```python
def fifo(R, s, t, global_cada=1, gap=True):
    n, dst, cap, ady = R.n, R.dst, R.cap, R.ady
    h, e, actual = [0] * n, [0] * n, [0] * n
    h[s] = n
    en_altura = [0] * (2 * n)                 # vértices distintos de s con altura k < n
    en_cola, cola = [False] * n, deque()
    cuenta = {"saturantes": 0, "no saturantes": 0, "subidas": 0, "globales": 0, "por gap": 0}

    def activar(v):
        if v != s and v != t and e[v] > 0 and not en_cola[v]:
            en_cola[v] = True
            cola.append(v)

    def empujar(u, k, d):
        cap[k] -= d; cap[k ^ 1] += d
        e[u] -= d; e[dst[k]] += d
        activar(dst[k])

    def mover(v, nueva):
        if h[v] < n: en_altura[h[v]] -= 1
        h[v] = nueva
        if nueva < n: en_altura[nueva] += 1
        actual[v] = 0

    def relabel_global():
        nueva = [None] * n
        for raiz, base in ((t, 0), (s, n)):
            nueva[raiz] = base
            q = deque([raiz])
            while q:
                v = q.popleft()
                for k in ady[v]:
                    u = dst[k]                # la arista residual es u -> v: k ^ 1
                    if cap[k ^ 1] > 0 and nueva[u] is None:
                        nueva[u] = nueva[v] + 1
                        q.append(u)
        for v in range(n):
            if v not in (s, t) and (nueva[v] or 2 * n - 1) > h[v]:
                mover(v, nueva[v] or 2 * n - 1)
        cuenta["globales"] += 1

    en_altura[0] = n - 1
    for k in ady[s]:
        if cap[k] > 0:
            e[s] += cap[k]
            empujar(s, k, cap[k])
    if global_cada:
        relabel_global()
    desde_global = 0
    while cola:
        u = cola.popleft()
        en_cola[u] = False
        while e[u] > 0:                        # descargar u
            if actual[u] == len(ady[u]):
                viejo = h[u]
                mover(u, 1 + min(h[dst[k]] for k in ady[u] if cap[k] > 0))
                cuenta["subidas"] += 1
                desde_global += 1
                if gap and viejo < n and en_altura[viejo] == 0:
                    for w in range(n):
                        if w != s and viejo < h[w] < n:
                            mover(w, n + 1)
                            cuenta["por gap"] += 1
                activar(u)                     # vuelve al final de la cola
                break
            k = ady[u][actual[u]]
            if cap[k] > 0 and h[u] == h[dst[k]] + 1:
                empujar(u, k, min(e[u], cap[k]))
                cuenta["saturantes" if cap[k] == 0 else "no saturantes"] += 1
            else:
                actual[u] += 1
        if global_cada and desde_global >= global_cada * n:
            relabel_global()
            desde_global = 0
    return e[t], cuenta
```

## 3. Las tres familias

Cada familia está elegida para poner a prueba algo distinto: las escaleras, la cota de fases en redes unitarias; el embudo, el caso en que push-relabel tiene que devolver casi todo el exceso a $s$; las capas al azar, una red "normal" sin trampas.

- **Escaleras.** Para $m = 1, \dots, k$, una escalera $x_1 y_1 \dots x_m y_m$ donde cada $x_i$ es vecino de $y_i$ y de $y_{i-1}$ (que va primero en su lista), con $x_1$ último en la lista de $s$. Es la familia donde Dinic hace $k$ fases con $V = k^2 + k + 2$, cerca de $\sqrt V$: la de Hopcroft-Karp ajustada salvo un factor 2.
- **Embudo.** Una red aleatoria de $V$ vértices y $4V$ aristas de capacidad hasta 100, con $s$ conectado a $V/4$ vértices con capacidad 100 y solo 5 aristas hacia $t$: $s$ inyecta mucho más de lo que cabe, y casi todo el exceso tiene que volver a $s$.
- **Capas al azar.** $k$ capas de $w$ vértices, $s$ unido a la primera y la última a $t$ con capacidad $10w$ (para que el cuello esté adentro), y cada par de vértices de capas consecutivas unido con probabilidad $1/2$, con capacidad al azar hasta 10.

```python
def escalera(k):
    aristas_xy, orden_s, base = [], [], 0
    for m in range(1, k + 1):
        xs = list(range(base, base + m))
        orden_s += xs[1:] + xs[:1]
        for i in range(m):
            if i > 0:
                aristas_xy.append((base + i, base + i - 1))
            aristas_xy.append((base + i, base + i))
        base += m
    L = R = base
    n = L + R + 2
    A = [(0, 1 + x, 1) for x in orden_s]
    A += [(1 + x, 1 + L + y, 1) for x, y in aristas_xy]
    A += [(1 + L + y, n - 1, 1) for y in range(R)]
    return n, A

def embudo(n, r):
    A = [(*r.sample(range(n), 2), r.randint(1, 100)) for _ in range(4 * n)]
    A = [(u, v, c) for u, v, c in A if v != 0 and u != n - 1]
    A += [(0, v, 100) for v in r.sample(range(1, n - 1), n // 4)]
    A += [(u, n - 1, r.randint(1, 100)) for u in r.sample(range(1, n - 1), 5)]
    return n, A

def capas(k, w, r):
    n = k * w + 2
    A = [(0, 1 + j, 10 * w) for j in range(w)]                   # s y t no son el cuello
    for c in range(k - 1):
        for i in range(w):
            for j in range(w):
                if r.random() < 0.5:
                    A.append((1 + c * w + i, 1 + (c + 1) * w + j, r.randint(1, 10)))
    A += [(1 + (k - 1) * w + j, n - 1, 10 * w) for j in range(w)]
    return n, A
```

---

## 4. Casos de prueba

Primero, que los dos algoritmos son correctos: contra un corte mínimo por fuerza bruta en redes chicas, y entre sí en las grandes. Después la medición. Para cada red imprimo $V$, $E$, los conteos, el cociente contra cada cota que se aplica, y el mejor de tres tiempos.

```python
def corte_bruto(n, A, s, t):
    mejor = math.inf
    for m in range(1 << n):
        if m >> s & 1 and not m >> t & 1:
            mejor = min(mejor, sum(c for u, v, c in A if m >> u & 1 and not m >> v & 1))
    return mejor

r = random.Random(14)
for _ in range(400):
    n = r.randint(2, 8)
    A = [(*r.sample(range(n), 2), r.randint(1, 10)) for _ in range(r.randint(0, 16))]
    opt = corte_bruto(n, A, 0, n - 1)
    assert dinic(Red(n, A), 0, n - 1)[0] == opt
    assert fifo(Red(n, A), 0, n - 1)[0] == opt
    assert fifo(Red(n, A), 0, n - 1, global_cada=None, gap=False)[0] == opt
print("Dinic y FIFO (con y sin heurísticas) == corte mínimo en 400 redes chicas")

def medir(f, n, A):
    mejor = math.inf
    for _ in range(3):
        R = Red(n, A)
        t0 = time.perf_counter()
        valor, c = f(R, 0, n - 1)
        mejor = min(mejor, time.perf_counter() - t0)
    return valor, c, mejor

familias = {
    "escaleras": [escalera(k) for k in (5, 10, 15, 20, 25)],
    "embudo": [embudo(n, random.Random(n)) for n in (100, 200, 400, 800, 1600)],
    "capas": [capas(k, w, random.Random(k * w)) for k, w in ((5, 8), (10, 8), (10, 16), (20, 16), (20, 32))],
}
for nombre, redes in familias.items():
    print(f"\n{nombre}")
    print(f"{'V':>5} {'E':>6} | {'fases':>5} {'2√V+1':>6} {'examin.':>8} {'/(E√V)':>7} {'/(V²E)':>8} {'tiempo':>8}"
          f" | {'empujes':>8} {'subidas':>8} {'glob.':>5} {'ops/V³':>8} {'ops/V':>6} {'tiempo':>8}")
    for n, A in redes:
        E = len(A)
        vd, cd, td = medir(dinic, n, A)
        vf, cf, tf = medir(fifo, n, A)
        assert vd == vf
        emp = cf["saturantes"] + cf["no saturantes"]
        ops = emp + cf["subidas"]
        print(f"{n:5} {E:6} | {cd['fases']:5} {2 * math.sqrt(n) + 1:6.1f} {cd['examinadas']:8}"
              f" {cd['examinadas'] / (E * math.sqrt(n)):7.2f} {cd['examinadas'] / (n * n * E):8.1e} {td:7.3f}s"
              f" | {emp:8} {cf['subidas']:8} {cf['globales']:5} {ops / n ** 3:8.1e} {ops / n:6.1f} {tf:7.3f}s")
```

### Salida

```text
Dinic y FIFO (con y sin heurísticas) == corte mínimo en 400 redes chicas

escaleras
    V      E | fases  2√V+1  examin.  /(E√V)   /(V²E)   tiempo |  empujes  subidas glob.   ops/V³  ops/V   tiempo
   32     55 |     5   12.3      923    2.97  1.6e-02   0.000s |       96       32     2  3.9e-03    4.0   0.000s
  112    210 |    10   22.2     6583    2.96  2.5e-03   0.001s |      372      112     2  3.4e-04    4.3   0.000s
  242    465 |    15   32.1    21118    2.92  7.8e-04   0.003s |      830      242     2  7.6e-05    4.4   0.001s
  422    820 |    20   42.1    48653    2.89  3.3e-04   0.006s |     1490      422     2  2.5e-05    4.5   0.002s
  652   1275 |    25   52.1    93313    2.87  1.7e-04   0.011s |     2310      652     2  1.1e-05    4.5   0.003s

embudo
    V      E | fases  2√V+1  examin.  /(E√V)   /(V²E)   tiempo |  empujes  subidas glob.   ops/V³  ops/V   tiempo
  100    421 |     4   21.0     7495    1.78  1.8e-03   0.001s |      439      211     3  6.5e-04    6.5   0.001s
  200    851 |     5   29.3    18526    1.54  5.4e-04   0.002s |     1016      493     3  1.9e-04    7.5   0.002s
  400   1695 |     4   41.0    30265    0.89  1.1e-04   0.004s |     1649      681     2  3.6e-05    5.8   0.003s
  800   3395 |     2   57.6    33611    0.35  1.5e-05   0.004s |     3362     1570     2  9.6e-06    6.2   0.008s
 1600   6798 |     4   81.0   121547    0.45  7.0e-06   0.016s |     7618     3277     3  2.7e-06    6.8   0.017s

capas
    V      E | fases  2√V+1  examin.  /(E√V)   /(V²E)   tiempo |  empujes  subidas glob.   ops/V³  ops/V   tiempo
   42    151 |     2   14.0     1781    1.82  6.7e-03   0.000s |      231       42     2  3.7e-03    6.5   0.000s
   82    300 |     3   19.1     4778    1.76  2.4e-03   0.001s |      500       82     2  1.1e-03    7.1   0.001s
  162   1216 |     3   26.5    19619    1.27  6.1e-04   0.003s |     2013      314     2  5.5e-04   14.4   0.003s
  322   2446 |     4   36.9    43791    1.00  1.7e-04   0.007s |     3289      252     1  1.1e-04   11.0   0.003s
  642   9869 |    12   51.7   476403    1.91  1.2e-04   0.065s |    15560     1554     3  6.5e-05   26.7   0.024s
```

## 5. Lectura de la tabla

**Escaleras (red unitaria).** Dinic hace exactamente $k$ fases, por debajo de $2\sqrt V + 1$ y cerca de $\sqrt V$: la cota de fases de Hopcroft-Karp se alcanza salvo un factor 2, como se sabía de esta familia. Las aristas examinadas divididas por $E\sqrt V$ se quedan clavadas cerca de 2,9 en los cinco tamaños, mientras que divididas por $V^2E$ caen 100 veces: **la cota que describe lo medido es $O(E\sqrt V)$**, y $O(V^2E)$ es holgadísima. Push-relabel FIFO no tiene una cota especial para redes unitarias en lo que usamos (se le aplica $O(V^3)$), y sus operaciones son unas 4,5 por vértice en todos los tamaños: crecen linealmente en $V$, y el cociente contra $V^3$ cae como $1/V^2$.

**Embudo.** Dinic hace entre 2 y 5 fases, lejísimos de las $V - 1$ que permite la cota, y las aristas examinadas son unas pocas veces $E$ por fase: contra $V^2E$, el cociente baja de $10^{-3}$ a $10^{-5}$. Es la familia donde push-relabel sin heurísticas sufre, porque todo el exceso que no cabe por las 5 aristas a $t$ tiene que volver a $s$ subiendo de a un escalón; con relabel global y gap queda en 6 o 7 operaciones por vértice. El relabel global pone de una vez a cada vértice a la altura a la que lo iba a llevar el vaivén.

**Capas al azar.** Es la única familia donde las fases de Dinic crecen con el tamaño (de 2 a 12), y aun así quedan muy por debajo de $V - 1$; las examinadas se quedan entre 1 y 2 veces $E\sqrt V$, aunque la red no es unitaria y esa cota no está garantizada. Push-relabel pasa de unas 6 a unas 27 operaciones por vértice: crece más rápido que lineal, pero el cociente contra $V^3$ sigue cayendo.

**Las cotas no se alcanzan, y eso no las hace falsas.** Son garantías para toda red, incluidas las que no medimos. Para afirmar que una cota es ajustada hace falta construir la familia que la alcanza, como las escaleras para las fases de Hopcroft-Karp; ninguna de estas familias está construida para alcanzar $O(V^2E)$ ni $O(V^3)$.

**Los tiempos.** En estas corridas Dinic y FIFO tardan lo mismo a grandes rasgos en el embudo, FIFO es más rápido en las escaleras y en las capas grandes, y los milisegundos siguen a los conteos. Pero ese orden puede cambiar de una corrida a otra, y no hay manera de dividir milisegundos por $V^3$ y obtener algo con sentido.

## 6. Por qué los conteos son más fiables que los segundos

1. **Son lo que la cota cuenta.** $O(E\sqrt V)$ y $O(V^3)$ son cotas sobre **operaciones** (aristas examinadas, empujes, subidas), no sobre segundos. Comparar segundos con la cota mete en el medio el costo de cada operación, que la cota esconde en la constante.
2. **Son deterministas.** Con la misma red y la misma implementación, el conteo es el mismo número en cualquier máquina y en cualquier corrida. El tiempo varía con la carga de la máquina, la caché, el recolector de basura y el intérprete; por eso se toma el mejor de tres, y aun así cambia de una corrida a otra.
3. **No dependen del lenguaje.** En Python, una búsqueda en anchura del relabel global y un empuje cuestan muy distinto que en C, y la proporción entre las operaciones de Dinic y las de push-relabel no es la misma. Un algoritmo que hace menos operaciones puede tardar más si cada una es más cara (por ejemplo, el relabel global es una BFS completa).
4. **Con tamaños chicos el tiempo lo dominan las constantes.** Para $V$ de unas centenas, los costos fijos (crear la red, llamar funciones) pesan tanto como el trabajo que la cota mide.

El tiempo sigue siendo lo que importa al final, y por eso se informa. Pero para decir "qué tan cerca queda lo medido de la cota", la unidad tiene que ser la de la cota.

## 7. Conclusión

| familia | Dinic: cota que se aplica | Dinic: medido | FIFO: cota que se aplica | FIFO: medido |
|---|---|---|---|---|
| escaleras | $O(E\sqrt V)$ | $k \approx \sqrt V$ fases; examinadas $\approx 2{,}9\,E\sqrt V$ | $O(V^3)$ | $\approx 4{,}5\,V$ operaciones |
| embudo | $O(V^2 E)$ | 2 a 5 fases; unas pocas veces $E$ por fase | $O(V^3)$ | 6 a 7 operaciones por vértice |
| capas | $O(V^2 E)$ | 2 a 12 fases, crecen con $V$ | $O(V^3)$ | 6 a 27 operaciones por vértice |

Solo la cota de fases de Dinic en redes unitarias queda cerca de lo medido, y es porque las escaleras están construidas para eso.

---

**Uso de IA**: implementación de algoritmos, generación de casos de prueba y correcciones de redacción.
