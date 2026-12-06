# Ejercicio 10 — Tareas unitarias con plazos en $m$ máquinas

**Tema 2 · Diseño y Análisis de Algoritmos · MatCom 2026**
Temas: tareas unitarias con plazos y penalizaciones, matroides y el goloso, emparejamiento bipartito como flujo, Max-Flow Min-Cut, Hopcroft-Karp · Dificultad: ★★★

---

## Enunciado

> Hay $n$ tareas de duración 1, la tarea $i$ con plazo $d_i$ y penalización $w_i$, y ahora hay $m$ máquinas iguales.
> (a) Modela la factibilidad de un conjunto como un emparejamiento bipartito entre tareas y turnos $(\text{máquina}, \text{instante})$.
> (b) Generaliza el lema del conteo de una máquina: demuestra que $S$ es factible si y solo si $N_t(S) \le m\,t$ para todo $t$. Para la dirección difícil, usa Max-Flow Min-Cut sobre la red de (a).
> (c) Demuestra que los conjuntos factibles forman un matroide.
> (d) Da el algoritmo que minimiza la penalización total y su costo, con dos oráculos: el conteo de (b) y Hopcroft-Karp sobre la red de (a). Da el costo de cada uno por consulta y en total. ¿Cuál conviene?

---

## 1. Marco teórico y modelo

Este ejercicio cierra el tema juntando casi todo: el problema de tareas con plazos (matroides y goloso), la reducción a emparejamiento (flujos) y el teorema que conecta flujos con cortes. La pregunta es qué cambia al pasar de una máquina a $m$.

### 1.1 Tareas unitarias con plazos en una máquina

Con tareas que duran 1, plazos $d_i$ y penalizaciones $w_i$, minimizar la penalización total es lo mismo que elegir el conjunto de tareas a tiempo de **mayor peso**: esas van primero y las demás pagan. Un conjunto se puede atender a tiempo si y solo si se cumple el **lema del conteo**,

$$
N_t(S) = |\{i \in S : d_i \le t\}| \le t \quad \text{para todo } t ,
$$

porque en $t$ instantes caben a lo sumo $t$ tareas. Esos conjuntos forman un matroide, y el goloso "de mayor a menor penalización, agregar si sigue cabiendo" es óptimo. Con $m$ máquinas, la intuición dice que en $t$ instantes caben $m\,t$ tareas; el ejercicio lo demuestra.

### 1.2 El goloso necesita un oráculo

El goloso de Rado-Edmonds pregunta $n$ veces "¿este conjunto sigue siendo independiente?". El algoritmo que responde se llama **oráculo de independencia**, y el costo total es el ordenamiento más $n$ veces el costo del oráculo. Por eso (d) compara dos oráculos.

### 1.3 Emparejamiento bipartito como flujo

Asignar tareas a huecos de tiempo es un **emparejamiento bipartito**: cada tarea con un hueco permitido, y cada hueco con a lo sumo una tarea. Se resuelve como flujo máximo en una red con $s \to$ tareas $\to$ huecos $\to t$, todo con capacidad 1. Por la **integralidad**, si las capacidades son enteras hay un flujo máximo entero, que se lee como emparejamiento. Es la misma red que en el ejercicio 5.

### 1.4 Max-Flow Min-Cut: el corte como certificado

Un **corte** separa los vértices en un lado con $s$ y otro con $t$; su capacidad es la suma de las aristas que cruzan de un lado al otro. El teorema **Max-Flow Min-Cut** dice que el flujo máximo es igual al corte de menor capacidad. Para demostrar que el flujo es **grande**, basta ver que **todo** corte es grande: si cualquier forma de separar $s$ de $t$ cuesta al menos $|S|$, el flujo vale $|S|$. Es la técnica de la dirección difícil de (b). Y al revés, un corte pequeño es un **certificado** de que algo no cabe, que cualquiera puede comprobar.

### 1.5 Hopcroft-Karp

Es Dinic aplicado a una red de emparejamiento bipartito: fases de caminos de aumento más cortos y disjuntos. En una red unitaria cuesta $O(E\sqrt V)$ (ejercicios 5 y 8). Es uno de los dos oráculos de (d).

### 1.6 El modelo

Cada máquina atiende una tarea por instante; el turno $(j, \tau)$ es "la máquina $j$ en el intervalo $[\tau - 1, \tau)$", que termina en el instante $\tau$. La tarea $i$ llega a tiempo si ocupa un turno con $\tau \le d_i$. Un conjunto $S$ es **factible** si se pueden asignar sus tareas a turnos distintos, cada una a tiempo. Como con una máquina, minimizar la penalización es maximizar el peso de un conjunto factible: ese conjunto va a tiempo, y las demás se ponen en cualquier turno libre y pagan.

$N_t(S)$ es el número de tareas de $S$ con plazo a lo sumo $t$.

**Plazos grandes.** Con $n$ tareas y $m$ máquinas, todo cabe en los primeros $T = \lceil n/m \rceil$ instantes. Un plazo mayor que $T$ se puede bajar a $T$ sin cambiar qué conjuntos son factibles. Así que hay $mT < n + m$ turnos.

## 2. (a) La red

- Lado izquierdo: las tareas de $S$. Lado derecho: los $mT$ turnos.
- Arista de la tarea $i$ al turno $(j, \tau)$ si $\tau \le d_i$: la tarea puede ir ahí a tiempo.
- Red de flujo: $s \to i$ con capacidad 1, $i \to (j, \tau)$ con capacidad 1, $(j, \tau) \to t$ con capacidad 1.

Un emparejamiento que cubre a todas las tareas de $S$ es exactamente una asignación a tiempo: cada tarea a un turno permitido, y cada turno a lo sumo una tarea. Por la integralidad hay un flujo máximo entero, que es un emparejamiento, así que

$$
S \text{ factible} \iff \text{el flujo máximo de la red vale } |S| .
$$

La red es **unitaria**: capacidades 1, sin antiparalelas, cada tarea con una sola arista de entrada y cada turno con una sola de salida.

![Ilustración](svgviewer-turnos-flujo.png)

## 3. (b) $S$ es factible si y solo si $N_t(S) \le m\,t$ para todo $t$

Una dirección es intuitiva: si caben, no puede haber más tareas urgentes que huecos. La otra es la interesante: si el conteo nunca falla, ¿seguro que existe una asignación concreta? Podría ocurrir que las tareas "se estorbaran" de alguna forma más sutil. Max-Flow Min-Cut dice que no.

**($\Rightarrow$)** Si hay una asignación a tiempo, las tareas con plazo a lo sumo $t$ ocupan turnos distintos con $\tau \le t$, y de esos hay $m\,t$. Así que $N_t(S) \le m\,t$.

**($\Leftarrow$)** Supongo $N_t(S) \le m\,t$ para todo $t$. El flujo máximo es a lo sumo $|S|$, porque de $s$ salen $|S|$ aristas de capacidad 1. Por Max-Flow Min-Cut basta ver que **todo corte** $(A, \bar A)$ con $s \in A$, $t \notin A$ tiene capacidad al menos $|S|$.

La estrategia es tomar un corte cualquiera y encontrar en él suficientes aristas cruzando: unas por las tareas que quedaron del lado de $t$, y otras por los turnos de la tarea más tardía del lado de $s$. Sean $T_A$ las tareas que están en $A$ y $T_B$ las que no. Cuento aristas que cruzan de $A$ a $\bar A$, todas de capacidad 1 y todas distintas:

1. Por cada tarea de $T_B$, la arista $s \to i$ cruza: $|T_B|$ aristas.
2. Si $T_A = \emptyset$, ya está: la capacidad es al menos $|T_B| = |S|$.
3. Si no, sea $D$ el mayor plazo de una tarea de $T_A$, y sea $i^*$ una tarea de $T_A$ con plazo $D$. Miro cada turno $(j, \tau)$ con $\tau \le D$, que son $m\,D$:
   - si el turno está en $A$, cruza su arista $(j, \tau) \to t$;
   - si no está en $A$, cruza la arista $i^* \to (j, \tau)$, que existe porque $\tau \le D = d_{i^*}$.

   Cada turno aporta una arista distinta: $m\,D$ aristas más.

Todas las tareas de $T_A$ tienen plazo a lo sumo $D$, así que $|T_A| \le N_D(S) \le m\,D$ por la hipótesis. Entonces

$$
c(A, \bar A) \;\ge\; |T_B| + m\,D \;\ge\; |T_B| + |T_A| \;=\; |S| .
$$

Todo corte tiene capacidad al menos $|S|$, el flujo máximo vale $|S|$, y por (a) $S$ es factible. $\square$

Con $m = 1$ es el lema del conteo de una máquina. La demostración de una máquina construía el horario directamente (por plazo creciente, la posición $p$ cumple $p \le N_d \le d$); con $m$ máquinas también se puede (por plazo creciente, repartiendo de a $m$ por instante), y el ejercicio pide el camino del corte porque es el que generaliza: el corte mínimo es el **certificado** de que un conjunto no cabe, y en la red se lee como "las $N_t$ tareas de plazo $\le t$ no caben en los $m\,t$ turnos".

## 4. (c) Los factibles forman un matroide

Gracias a (b), ya no hace falta pensar en asignaciones: un conjunto es factible si y solo si cumple unas desigualdades de conteo, y con conteos los axiomas se comprueban casi a mano.

**(I1)** El vacío cumple $N_t = 0 \le mt$. **(I2)** Quitar tareas no sube ningún $N_t$.

**(I3)** La idea: si $B$ tiene más tareas que $A$, tiene que tener más tareas "tardías" que $A$, y una tarea tardía es la más fácil de encajar porque compite por más turnos. Sean $A, B$ factibles con $|A| < |B|$. Sea $k$ el mayor instante en $\{0, \dots, T\}$ con $N_k(B) \le N_k(A)$; existe porque $N_0 = 0$ para los dos, y $k < T$ porque $N_T(B) = |B| > |A| = N_T(A)$ (todos los plazos son a lo sumo $T$). Las tareas de $B$ con plazo mayor que $k$ son $|B| - N_k(B)$, más que las $|A| - N_k(A)$ de $A$, así que alguna, $x$, no está en $A$. Al agregar $x$ a $A$:

- para $t < d_x$, $N_t$ no cambia;
- para $t \ge d_x > k$, por la elección de $k$, $N_t(A) < N_t(B)$, así que $N_t(A \cup \{x\}) = N_t(A) + 1 \le N_t(B) \le m\,t$.

$A \cup \{x\}$ cumple el conteo, y por (b) es factible. $\square$

Es la misma demostración que con una máquina, con $m\,t$ en lugar de $t$: lo único que usa del lado derecho es que es una cota que no depende del conjunto. (Visto desde (a), es un caso de un hecho más general: los conjuntos de vértices de un lado que se pueden cubrir con un emparejamiento forman un matroide.)

## 5. (d) El algoritmo y los dos oráculos

**Algoritmo.** El goloso sobre el matroide: ordenar las tareas por penalización decreciente y agregar cada una si el conjunto sigue siendo factible. Por (c) y el teorema del goloso sobre un matroide, el conjunto que devuelve tiene peso máximo, y la penalización total, la suma de las rechazadas, es mínima. Después, las aceptadas se asignan por plazo creciente, de a $m$ por instante.

```python
def cabe_conteo(S, d, m, T):
    """(b): N_t(S) <= m t para todo t. O(|S| + T)."""
    cuenta = [0] * (T + 1)
    for i in S:
        cuenta[min(d[i], T)] += 1
    acumulado = 0
    for t in range(1, T + 1):
        acumulado += cuenta[t]
        if acumulado > m * t:
            return False
    return True

def hopcroft_karp(izq, ady):
    """Emparejamiento máximo: izq son los vértices de la izquierda, ady[u] sus vecinos."""
    pareja_u, pareja_v = {u: None for u in izq}, {}
    while True:
        dist, cola = {}, []
        for u in izq:                              # BFS desde los libres
            if pareja_u[u] is None:
                dist[u] = 0
                cola.append(u)
        encontrado, i = False, 0
        while i < len(cola):
            u = cola[i]; i += 1
            for v in ady[u]:
                w = pareja_v.get(v)
                if w is None:
                    encontrado = True
                elif w not in dist:
                    dist[w] = dist[u] + 1
                    cola.append(w)
        if not encontrado:
            return sum(p is not None for p in pareja_u.values())
        def dfs(u):                                # caminos más cortos, disjuntos
            for v in ady[u]:
                w = pareja_v.get(v)
                if w is None or (dist.get(w) == dist[u] + 1 and dfs(w)):
                    pareja_u[u], pareja_v[v] = v, u
                    return True
            dist[u] = None
            return False
        for u in izq:
            if pareja_u[u] is None:
                dfs(u)

def cabe_flujo(S, d, m, T):
    """(a): el emparejamiento máximo entre S y los turnos cubre a S."""
    ady = {i: [(j, tau) for tau in range(1, min(d[i], T) + 1) for j in range(m)] for i in S}
    return hopcroft_karp(list(S), ady) == len(S)

def tareas_m(d, w, m, cabe):
    n = len(d)
    T = -(-n // m)                                  # ⌈n/m⌉
    S = []
    for i in sorted(range(n), key=lambda i: -w[i]):
        if cabe(S + [i], d, m, T):
            S.append(i)
    rechazadas = [i for i in range(n) if i not in S]
    return S, sum(w[i] for i in rechazadas)
```

**Costo con el conteo.** Cada consulta recorre $S \cup \{x\}$ y los $T \le n$ instantes: $O(n)$. Con $n$ consultas y el ordenamiento, el total es $O(n \log n + n^2) = O(n^2)$.

**Costo con Hopcroft-Karp.** La red de (a) para una consulta tiene $V = |S| + mT + 2 = O(n)$ vértices (porque $mT < n + m$ y $m \le n$ sin pérdida) y $E \le |S| + \sum_{i \in S} m\,\min(d_i, T) + mT \le |S|\cdot mT + O(n) = O(n^2)$ aristas. Hopcroft-Karp cuesta $O(E \sqrt V)$ en una red unitaria:

$$
O(n^2 \sqrt n) = O(n^{5/2}) \text{ por consulta}, \qquad O(n^{7/2}) \text{ en total.}
$$

(Construir la red ya cuesta $O(E)$ por consulta.) Se puede mejorar sin cambiar de oráculo: como $S$ era factible, su emparejamiento cubre a $S$, y al agregar $x$ basta **un** camino de aumento desde $x$, en $O(E)$; serían $O(n^3)$ en total. Pero ni así se acerca al conteo.

**¿Cuál conviene?** El conteo, por un factor $n^{3/2}$ (o $n$ con el arreglo incremental). La red tiene $m$ copias iguales de cada instante, y el emparejamiento las trata por separado; el conteo usa la estructura que la red esconde: **los turnos de un mismo instante son intercambiables**, y lo único que importa es cuántas tareas compiten por los primeros $t$ instantes. El valor de la red está en la demostración de (b), no en el cálculo.

---

## 6. Casos de prueba

1. Los dos oráculos contra una fuerza bruta que prueba todas las asignaciones de tareas a instantes.
2. El matroide, con el comprobador de los tres axiomas.
3. El goloso contra la fuerza bruta sobre los órdenes.
4. Un certificado: cuando un conjunto no cabe, el instante $t$ con $N_t > mt$.
5. Tiempos y consultas de los dos oráculos.

```python
import itertools, random, time

def cabe_bruto(S, d, m):
    """Asignar cada tarea a un instante <= su plazo, con a lo sumo m por instante."""
    S = list(S)
    T = max([min(d[i], len(d)) for i in S], default=0)
    for instantes in itertools.product(range(1, T + 1), repeat=len(S)):
        if all(instantes[k] <= d[i] for k, i in enumerate(S)) and \
           all(instantes.count(tau) <= m for tau in set(instantes)):
            return True
    return not S

def es_matroide(I):
    if frozenset() not in I or any(A - {x} not in I for A in I for x in A):
        return False
    return all(any(A | {e} in I for e in B - A) for A in I for B in I if len(A) < len(B))

rng = random.Random(10)
casos = 0
for _ in range(400):
    n, m = rng.randint(1, 6), rng.randint(1, 3)
    d = [rng.randint(1, n) for _ in range(n)]
    T = -(-n // m)
    for r in range(n + 1):
        for S in itertools.combinations(range(n), r):
            b = cabe_bruto(S, d, m)
            assert cabe_conteo(S, d, m, T) == b == cabe_flujo(S, d, m, T)
            casos += 1
print(f"1) conteo == Hopcroft-Karp == fuerza bruta en {casos} conjuntos")

matroides = 0
for _ in range(300):
    n, m = rng.randint(1, 6), rng.randint(1, 3)
    d = [rng.randint(1, n) for _ in range(n)]
    T = -(-n // m)
    I = {frozenset(S) for r in range(n + 1) for S in itertools.combinations(range(n), r)
         if cabe_conteo(S, d, m, T)}
    matroides += es_matroide(I)
print(f"2) los factibles son matroide en {matroides} de 300 instancias")

def penalizacion_bruta(d, w, m):
    n = len(d)
    mejor = sum(w)
    for r in range(n + 1):
        for S in itertools.combinations(range(n), r):
            if cabe_bruto(S, d, m):
                mejor = min(mejor, sum(w) - sum(w[i] for i in S))
    return mejor

malas = 0
for _ in range(300):
    n, m = rng.randint(1, 6), rng.randint(1, 3)
    d = [rng.randint(1, n) for _ in range(n)]
    w = [rng.randint(1, 50) for _ in range(n)]
    p1 = tareas_m(d, w, m, cabe_conteo)[1]
    p2 = tareas_m(d, w, m, cabe_flujo)[1]
    malas += not (p1 == p2 == penalizacion_bruta(d, w, m))
print(f"3) el goloso con cada oráculo no es óptimo en {malas} de 300")

# 4) el certificado: un ejemplo y el instante que lo prueba
d4, m4 = [1, 1, 1, 2, 2], 2
S4 = [0, 1, 2]
t4 = next(t for t in range(1, 4) if sum(d4[i] <= t for i in S4) > m4 * t)
print(f"4) S = {S4} con plazos {[d4[i] for i in S4]} y m = {m4}: no cabe;"
      f" N_{t4} = {sum(d4[i] <= t4 for i in S4)} > m·{t4} = {m4 * t4}")
assert not cabe_flujo(S4, d4, m4, 3)

# 5) tiempos y tamaño de la red
print(f"\n5) {'n':>5} {'m':>3} {'conteo':>9} {'Hopcroft-Karp':>14} {'aristas de la última red':>25}")
for n, m in ((50, 3), (100, 3), (200, 3), (400, 3)):
    d = [rng.randint(1, n) for _ in range(n)]
    w = [rng.randint(1, 1000) for _ in range(n)]
    t0 = time.perf_counter(); S1, p1 = tareas_m(d, w, m, cabe_conteo); t1 = time.perf_counter() - t0
    t0 = time.perf_counter(); S2, p2 = tareas_m(d, w, m, cabe_flujo); t2 = time.perf_counter() - t0
    assert p1 == p2
    T = -(-n // m)
    E = sum(m * min(d[i], T) for i in S2)
    print(f"   {n:5} {m:3} {t1:8.3f}s {t2:13.3f}s {E:25}")
```

### Salida

```text
1) conteo == Hopcroft-Karp == fuerza bruta en 8218 conjuntos
2) los factibles son matroide en 300 de 300 instancias
3) el goloso con cada oráculo no es óptimo en 0 de 300
4) S = [0, 1, 2] con plazos [1, 1, 1] y m = 2: no cabe; N_1 = 3 > m·1 = 2

5)     n   m    conteo  Hopcroft-Karp  aristas de la última red
      50   3    0.000s         0.010s                      2151
     100   3    0.001s         0.090s                      7914
     200   3    0.002s         0.723s                     34122
     400   3    0.009s        10.840s                    135309
```

Los tiempos siguen a las cuentas de la sección 5: al duplicar $n$, el conteo tarda unas cuatro veces más ($O(n^2)$ en total) y Hopcroft-Karp entre 8 y 15 veces más, del orden del factor $2^{7/2} \approx 11$ que predice $O(n^{7/2})$, porque cada consulta reconstruye y recorre una red con $\Theta(n^2)$ aristas. La última columna muestra ese tamaño: crece como $n^2$.

## 7. Conclusión

| pregunta | respuesta |
|---|---|
| (a) | tareas a la izquierda, turnos $(j, \tau)$ con $\tau \le T = \lceil n/m \rceil$ a la derecha, arista si $\tau \le d_i$; $S$ factible $\iff$ flujo máximo $= |S|$ |
| (b) | ($\Rightarrow$) contar turnos; ($\Leftarrow$) todo corte cruza $|T_B|$ aristas desde $s$ y $mD \ge |T_A|$ por los turnos con $\tau \le D$ |
| (c) | (I3) con el mayor $k$ con $N_k(B) \le N_k(A)$, como con una máquina y $mt$ en lugar de $t$ |
| (d) | goloso por penalización decreciente; conteo $O(n)$ por consulta y $O(n^2)$ total; Hopcroft-Karp $O(n^{5/2})$ por consulta y $O(n^{7/2})$ total. Conviene el conteo |

---

**Uso de IA**: implementación de algoritmos, generación de casos de prueba y correcciones de redacción.
