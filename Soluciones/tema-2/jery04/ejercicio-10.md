# Ejercicio 10: Tareas con plazos en $m$ máquinas

> **Enunciado:** Hay $n$ tareas de duración 1, la tarea $i$ con plazo $d_i$ y penalización $w_i$, y $m$ máquinas iguales. (a) Modela la factibilidad como un emparejamiento bipartito entre tareas y turnos (máquina, instante). (b) Demuestra que $S$ es factible si y solo si $N_t(S) \le mt$ para todo $t$, usando Max-Flow Min-Cut para la dirección difícil. (c) Demuestra que los conjuntos factibles forman un matroide. (d) Da el algoritmo que minimiza la penalización total y su costo con dos oráculos: el conteo de (b) y Hopcroft-Karp. ¿Cuál conviene?


## 1. Enunciado preciso del problema

**Qué es la entrada.** $n$ tareas unitarias con plazo entero $d_i \ge 1$ y penalización $w_i \ge 0$; $m$ máquinas; se empieza en el instante 0.

**Qué es la salida.** Un horario que minimice la suma de las penalizaciones de las tareas que terminan tarde.

$S$ es **factible** si todas sus tareas pueden terminar a tiempo. $N_t(S)$ es el número de tareas de $S$ con plazo a lo sumo $t$.

**Reducción de plazos.** Sea $D = \lceil n/m \rceil$. Puedo cambiar $d_i$ por $\min(d_i, D)$ sin alterar la factibilidad: para $t < D$ los conteos $N_t$ no cambian, y para $t \ge D$ la condición se cumple sola porque $mt \ge n$.

## 2. Observación clave

Como en el capítulo 10, minimizar lo que se paga es maximizar el peso de un conjunto factible: esas tareas van primero y las demás después. Solo hay que saber si los conjuntos factibles forman un matroide y cómo consultarlos rápido.

## 3. Procedimiento

### (a) El modelo

El turno $(q, \tau)$ es la máquina $q$ durante $[\tau, \tau+1]$, con $q \in \{1..m\}$ y $\tau \in \{0..D-1\}$. La tarea $i$ se une al turno $(q,\tau)$ si $\tau + 1 \le d_i$.

Un horario a tiempo asigna a cada tarea de $S$ un turno permitido distinto, y viceversa. Entonces $S$ es factible si y solo si hay un emparejamiento que satura a $S$.

La red es: $s \to i$ para $i \in S$ (capacidad 1), $i \to (q,\tau)$ para cada turno permitido, y $(q,\tau) \to t$ (capacidad 1).

### (b) $S$ es factible $\iff N_t(S) \le mt$ para todo $t$

**Necesidad.** Las tareas con plazo a lo sumo $t$ deben ocupar turnos distintos con $\tau < t$, y hay $mt$.

**Suficiencia.** Basta probar que el flujo máximo vale $|S|$. A los arcos $i \to (q,\tau)$ les pongo capacidad $\infty$; no cambia el flujo máximo, porque a cada tarea le entra a lo sumo 1.

Tomo un corte $(U, \bar U)$ de capacidad finita, con $s \in U$, y sea $X$ el conjunto de tareas que están en $U$. Ningún arco infinito cruza, así que todos los turnos vecinos de $X$, $\Gamma(X)$, están en $U$. El corte paga al menos los arcos $s \to i$ de $S \setminus X$ y los arcos a $t$ de $\Gamma(X)$:

$$c(U, \bar U) \ge |S| - |X| + |\Gamma(X)|.$$

Si $X = \emptyset$, el corte vale al menos $|S|$. Si no, sea $t^* = \max_{i \in X} d_i$. Los turnos permitidos para esa tarea son todos los de $\tau < t^*$, y contienen a los de las demás, así que $|\Gamma(X)| = mt^*$. Además todas las tareas de $X$ tienen plazo a lo sumo $t^*$:

$$|X| \le N_{t^*}(S) \le mt^* = |\Gamma(X)|.$$

Luego todo corte vale al menos $|S|$, y $\{s\}$ contra el resto vale exactamente $|S|$. Por Max-Flow Min-Cut el flujo máximo es $|S|$, y por integralidad existe un emparejamiento que satura a $S$. $\square$

**El horario en la práctica.** Se ordena $S$ por plazo y la tarea en la posición $p$ (desde 0) va a la máquina $p \bmod m$ en el instante $\lfloor p/m \rfloor$. Si $d$ es su plazo, hay al menos $p+1$ tareas con plazo $\le d$, así que $p + 1 \le md$ y por tanto $\lfloor p/m \rfloor + 1 \le d$.

### (c) Es un matroide

(I1) y (I2) son inmediatos: quitar tareas no sube ningún $N_t$.

(I3): sean $A, B$ factibles con $|A| < |B|$, con plazos ya recortados a $D$. Sea $k$ el mayor $t \in \{0..D\}$ con $N_t(B) \le N_t(A)$. Existe porque $N_0 = 0$, y $k < D$ porque $N_D(B) = |B| > |A| = N_D(A)$.

Las tareas de $B$ con plazo mayor que $k$ son $|B| - N_k(B) > |A| - N_k(A)$, así que alguna, $x$, no está en $A$. Agrego $x$ a $A$:

- para $t < d_x$ (en particular todo $t \le k$) los conteos no cambian, y eran $\le mt$;
- para $t \ge d_x > k$: $N_t(A \cup \{x\}) = N_t(A) + 1 \le N_t(B) \le mt$.

Entonces $A \cup \{x\}$ es factible. $\square$

### (d) El algoritmo

```text
ordenar las tareas por penalización decreciente
A ← ∅
para cada tarea i:
    si A ∪ {i} es factible: A ← A ∪ {i}
programar A con la regla de (b); el resto, después, en cualquier máquina
```

Es óptimo por el Teorema 1 del capítulo 10. Los dos oráculos responden exactamente la pertenencia a la familia, así que ambos aceptan las mismas tareas.

| oráculo | por consulta | total ($n$ consultas + ordenar) |
|---|---|---|
| conteo | $O(n)$ | $O(n^2)$ |
| Hopcroft-Karp | $O(E\sqrt V) = O(n^{2,5})$ | $O(n^{3,5})$ |

Para Hopcroft-Karp, con $m \le n$, hay $V = |S| + mD + 2 = O(n)$ vértices y $E = O(|S| \cdot mD) = O(n^2)$ aristas. (Si $m \ge n$, todo conjunto es factible y no hay nada que consultar.)

Se podría mantener el emparejamiento entre consultas y buscar un solo camino de aumento por tarea, en $O(E)$, con total $O(n^3)$. Sigue siendo peor que contar.

## 4. Comprobación experimental

Comparo ambos oráculos con fuerza bruta en 600 instancias pequeñas y mido el tiempo con $m = 4$.

```python
import math, random, sys, time
from collections import deque
sys.setrecursionlimit(20000)

def por_conteo(S, d, m):
    """N_t(S) <= m*t para todo t."""
    D = math.ceil(len(d) / m)
    cuenta = [0] * (D + 1)
    for i in S:
        cuenta[min(d[i], D)] += 1
    acumulado = 0
    for t in range(1, D + 1):
        acumulado += cuenta[t]
        if acumulado > m * t:
            return False
    return True

def por_hk(S, d, m):
    """Hopcroft-Karp entre las tareas de S y los turnos (máquina, instante)."""
    D = math.ceil(len(d) / m)
    ady = [range(m * min(d[i], D)) for i in S]     # turno = instante*m + máquina
    L, tam = len(S), 0
    turno, tarea = [-1] * L, [-1] * (m * D)
    while True:
        dist = [-1] * L
        cola = deque(u for u in range(L) if turno[u] < 0)
        for u in cola:
            dist[u] = 0
        hay = False
        while cola:                                # BFS: niveles
            u = cola.popleft()
            for v in ady[u]:
                w = tarea[v]
                if w < 0:
                    hay = True
                elif dist[w] < 0:
                    dist[w] = dist[u] + 1
                    cola.append(w)
        if not hay:
            return tam == L
        it = [0] * L

        def buscar(u):
            while it[u] < len(ady[u]):
                v = ady[u][it[u]]
                it[u] += 1
                w = tarea[v]
                if w < 0 or (dist[w] == dist[u] + 1 and buscar(w)):
                    turno[u], tarea[v] = v, u
                    return True
            dist[u] = -2
            return False

        for u in range(L):
            if turno[u] < 0 and buscar(u):
                tam += 1

def goloso(d, w, m, oraculo):
    A = []
    for i in sorted(range(len(d)), key=lambda i: -w[i]):
        if oraculo(A + [i], d, m):
            A.append(i)
    return A

def horario(A, d, m):
    """Por plazo creciente: la tarea en la posición p va a (p mod m, p // m)."""
    return {i: (p % m, p // m)
            for p, i in enumerate(sorted(A, key=lambda i: d[i]))}

def fuerza_bruta(d, w, m):
    """Menor penalización probando todas las asignaciones de turnos."""
    n, D = len(d), math.ceil(len(d) / m)
    memo = {}
    def mejor(i, usados):                          # usados[t]: máquinas ocupadas en t
        if i == n:
            return 0
        if (i, usados) not in memo:
            r = w[i] + mejor(i + 1, usados)        # la tarea i llega tarde
            for t in range(min(d[i], D)):
                if usados[t] < m:
                    nuevo = usados[:t] + (usados[t] + 1,) + usados[t + 1:]
                    r = min(r, mejor(i + 1, nuevo))
            memo[i, usados] = r
        return memo[i, usados]
    return mejor(0, (0,) * D)

rng = random.Random(10)
for _ in range(600):
    n, m = rng.randint(1, 8), rng.randint(1, 3)
    d = [rng.randint(1, n) for _ in range(n)]
    w = [rng.randint(1, 50) for _ in range(n)]
    opt = fuerza_bruta(d, w, m)
    for orac in (por_conteo, por_hk):
        A = goloso(d, w, m, orac)
        assert sum(w) - sum(w[i] for i in A) == opt
        assert all(t < d[i] for i, (_, t) in horario(A, d, m).items())
print("600 instancias: ambos oráculos dan el óptimo")

for n in (100, 200, 400, 800):
    rng, m = random.Random(n), 4
    d = [rng.randint(1, math.ceil(n / m)) for _ in range(n)]
    w = [rng.randint(1, 1000) for _ in range(n)]
    res = []
    for orac in (por_conteo, por_hk):
        t0 = time.perf_counter()
        A = goloso(d, w, m, orac)
        res.append((time.perf_counter() - t0, sorted(A)))
    assert res[0][1] == res[1][1]
    print(n, len(res[0][1]), f"conteo {1000*res[0][0]:.1f} ms, HK {1000*res[1][0]:.0f} ms,"
          f" cociente {res[1][0]/res[0][0]:.0f}")
```

Las 600 instancias dieron el óptimo con los dos oráculos. Tiempos (CPython 3.12):

| $n$ | aceptadas | conteo | Hopcroft-Karp | cociente |
|---|---|---|---|---|
| 100 | 100 | 0,7 ms | 78 ms | 116 |
| 200 | 191 | 2,2 ms | 771 ms | 344 |
| 400 | 386 | 9,8 ms | 7,5 s | 764 |
| 800 | 789 | 38,8 ms | 81 s | 2080 |

Al duplicar $n$, el conteo se multiplica por unas 4 veces (cuadrático) y Hopcroft-Karp por unas 10, algo menos que el $2^{3,5} \approx 11$ de la cota.

## Interpretación

Conviene el conteo: es más rápido por varios órdenes de magnitud y son diez líneas. El emparejamiento sirve para **demostrar** que el conteo es correcto, y sería necesario si la condición dejara de ser tan regular, por ejemplo si cada tarea solo pudiera correr en algunas máquinas. En ese caso $N_t \le mt$ ya no basta, mientras que la red se adapta quitando arcos.
