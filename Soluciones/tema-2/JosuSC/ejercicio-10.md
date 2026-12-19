# Ejercicio 10: Tareas unitarias con plazos en $m$ máquinas ★

> **Enunciado.** **[modelar] ★** (capítulos 10 y 13) Hay $n$ tareas de duración 1, la tarea $i$ con plazo $d_i$ y penalización $w_i$, y ahora hay $m$ máquinas iguales. (a) Modela la factibilidad de un conjunto como un emparejamiento bipartito entre tareas y turnos $(\text{máquina}, \text{instante})$. (b) Generaliza el Lema 3 del capítulo 10: demuestra que $S$ es factible si y solo si $N_t(S) \le m\,t$ para todo $t$. Para la dirección difícil, usa Max-Flow Min-Cut del capítulo 13 sobre la red de (a). (c) Demuestra que los conjuntos factibles forman un matroide. (d) Da el algoritmo que minimiza la penalización total y su costo, con dos oráculos: el conteo de (b) y Hopcroft-Karp sobre la red de (a). Da el costo de cada uno por consulta y en total. ¿Cuál conviene?

## 1. El problema

Hay $m$ máquinas iguales que empiezan en el instante 0. Cada tarea dura 1, así que el tiempo se parte en **turnos**: el turno $(\mu, \tau)$ es la máquina $\mu \in \{1, \dots, m\}$ durante $[\tau - 1, \tau)$, y una tarea en ese turno termina en $\tau$. La tarea $i$ llega a tiempo si termina a más tardar en $d_i$, es decir, si ocupa un turno con $\tau \le d_i$. Un conjunto $S$ es **factible** si sus tareas se pueden repartir en turnos distintos, cada una a tiempo. Como en el capítulo 10, §8, con $N_t(S) = |\{ i \in S : d_i \le t \}|$, y minimizar la penalización es maximizar el peso de un conjunto factible: las factibles se hacen a tiempo y las demás después, en cualquier orden, pagando $w_i$.

**Un tope para los plazos.** Con $n$ tareas y $m$ máquinas, todas caben en los instantes $1, \dots, \lceil n/m \rceil$; un plazo mayor se puede bajar a $\lceil n/m \rceil$ sin cambiar qué conjuntos son factibles (el horario de la parte (d) termina toda tarea a más tardar en $\lceil |S|/m \rceil$). Escribimos $T = \max_i d_i \le \lceil n/m \rceil$.

## 2. (a) El modelo como emparejamiento

**El grafo.** Para un conjunto $S$, el grafo bipartito $G_S$ tiene a la izquierda las tareas de $S$, a la derecha los $mT$ turnos, y una arista entre la tarea $i$ y el turno $(\mu, \tau)$ si y solo si $\tau \le d_i$. Cada tarea es vecina de **todos** los turnos de los instantes $1, \dots, d_i$, en todas las máquinas: $m\,d_i$ vecinos.

**La equivalencia.** Un horario de $S$ con todas a tiempo asigna a cada tarea un turno permitido, y a turnos distintos tareas distintas: es un emparejamiento de $G_S$ que **cubre** a $S$. Y al revés, un emparejamiento que cubre a $S$ es un horario: cada tarea en su turno, ninguna máquina con dos tareas en el mismo instante. Entonces
$$S \text{ factible} \iff G_S \text{ tiene un emparejamiento de tamaño } |S|.$$

**La red.** Como en el capítulo 13, §12: fuente $s$ con una arista $s \to i$ a cada tarea, una arista $i \to (\mu, \tau)$ por cada arista del grafo, y $(\mu, \tau) \to t$ desde cada turno, **todas de capacidad 1**. Por la integralidad del capítulo 13, §4,
$$S \text{ factible} \iff \text{el flujo máximo vale } |S|.$$
La red es **unitaria** en el sentido del capítulo 13, §12 (capacidades 1, sin antiparalelas, cada tarea con una sola entrada y cada turno con una sola salida), así que Dinic sobre ella es Hopcroft-Karp, en $O(E\sqrt V)$.

Como las máquinas son iguales, los $m$ turnos de un instante se podrían fundir en un vértice con capacidad $m$ hacia $t$; la red sería más chica pero dejaría de ser unitaria. El enunciado pide los turnos, y la red unitaria es la que usa (d).

![La red tareas-turnos](Ilustraciones/ejercicio-10-red.png)

## 3. (b) $S$ es factible si y solo si $N_t(S) \le m\,t$ para todo $t$

**($\Rightarrow$), la fácil.** Si $S$ es factible, las $N_t(S)$ tareas con plazo a lo sumo $t$ ocupan turnos distintos con instante a lo sumo $t$, y de esos hay $m\,t$. $\square$

**($\Leftarrow$), con Max-Flow Min-Cut.** Supongamos $N_t(S) \le m\,t$ para todo $t$. Las aristas que salen de $s$ suman $|S|$, así que el flujo máximo vale a lo sumo $|S|$. Por el teorema del capítulo 13, §6, el flujo máximo es la capacidad del corte mínimo: basta demostrar que **todo** corte tiene capacidad al menos $|S|$.

Sea $(X, Y)$ un corte, con $s \in X$ y $t \in Y$. Llamemos $S_X$, $S_Y$ a las tareas de cada lado y $Q_X$, $Q_Y$ a los turnos de cada lado. Las aristas que van de $X$ a $Y$ son de tres clases, todas de capacidad 1:
$$c(X, Y) = \underbrace{|S_Y|}_{s \to i,\ i \in S_Y} \;+\; \underbrace{e(S_X, Q_Y)}_{i \to q,\ i \in S_X,\ q \in Q_Y} \;+\; \underbrace{|Q_X|}_{q \to t,\ q \in Q_X}.$$

Si $S_X = \emptyset$, ya $c(X, Y) \ge |S_Y| = |S|$. Si no, sea $t^* = \max_{i \in S_X} d_i$ e $i^*$ una tarea de $S_X$ con ese plazo. **El paso que hace el trabajo:** $i^*$ es vecina de los $m\,t^*$ turnos con instante a lo sumo $t^*$, y cada uno de ellos o está en $Q_X$ (y cuenta en $|Q_X|$) o está en $Q_Y$ (y entonces la arista $i^* \to q$ cruza el corte y cuenta en $e(S_X, Q_Y)$). Así que
$$e(S_X, Q_Y) + |Q_X| \ge m\,t^*.$$
Todas las tareas de $S_X$ tienen plazo a lo sumo $t^*$, así que, por la hipótesis,
$$|S_X| \le N_{t^*}(S) \le m\,t^*.$$
Juntando,
$$c(X, Y) \ge |S_Y| + m\,t^* \ge |S_Y| + |S_X| = |S|.$$
Todo corte tiene capacidad al menos $|S|$, el flujo máximo vale $|S|$, y por integralidad hay un flujo entero de ese valor: cada tarea recibe un turno permitido, distinto de los demás. $S$ es factible. $\square$

Con $m = 1$ es exactamente el Lema 3 del capítulo 10, demostrado ahora con flujos en vez de con el orden por plazo.

**El corte que certifica la infactibilidad.** Si la condición falla, $N_t(S) > m\,t$ para algún $t$, el corte
$$X = \{s\} \cup \{\, i \in S : d_i \le t \,\} \cup \{\, (\mu, \tau) : \tau \le t \,\}$$
no deja escapar ninguna arista del medio (una tarea con plazo $\le t$ solo es vecina de turnos con instante $\le t$, que están en $X$), y su capacidad es $(|S| - N_t(S)) + m\,t < |S|$. Es el certificado de Max-Flow Min-Cut: el flujo no puede llegar a $|S|$. La prueba verifica en redes chicas que el corte mínimo, calculado por fuerza bruta, vale exactamente
$$\min\Big(|S|,\ \min_t\big(|S| - N_t(S) + m\,t\big)\Big),$$
que es el tamaño del mayor subconjunto de $S$ que se puede atender a tiempo.

**Por qué alcanzan $T$ desigualdades.** Esto es el teorema de Hall ($S$ se cubre si y solo si $|N(Z)| \ge |Z|$ para todo $Z \subseteq S$) en un grafo donde los vecindarios están **anidados**: el de la tarea $i$ es el prefijo de los instantes $1, \dots, d_i$. Para un $Z$ con plazo máximo $t$, $|N(Z)| = m\,t$, y el peor $Z$ con ese máximo es el más grande, $\{ i : d_i \le t \}$. De las $2^{|S|}$ desigualdades de Hall solo quedan $T$, y la demostración por cortes las encuentra sola: el $i^*$ de plazo máximo es el que manda.

## 4. (c) Los factibles forman un matroide

**(I1) e (I2).** $N_t(\emptyset) = 0$, y quitar tareas no sube ningún $N_t$: por (b), un subconjunto de un factible es factible.

**(I3).** Es la demostración del Lema 4 del capítulo 10, palabra por palabra, con $m\,t$ en lugar de $t$. Sean $A$ y $B$ factibles con $|A| < |B|$. Sea $k$ el mayor instante en $\{0, 1, \dots, T\}$ con $N_k(B) \le N_k(A)$; existe porque $N_0(A) = N_0(B) = 0$, y $k < T$ porque $N_T(B) = |B| > |A| = N_T(A)$. Las tareas de $B$ con plazo mayor que $k$ son
$$|B| - N_k(B) \;\ge\; |B| - N_k(A) \;>\; |A| - N_k(A),$$
más que las de $A$ con plazo mayor que $k$, así que alguna, $x$, no está en $A$. Al agregarla, $N_t$ no cambia para $t < d_x$, y para $t \ge d_x > k$ sube en 1, pero ahí $N_t(A) < N_t(B)$ por la elección de $k$:
$$N_t(A \cup \{x\}) = N_t(A) + 1 \le N_t(B) \le m\,t.$$
Por (b), $A \cup \{x\}$ es factible. $\square$

La cota $m\,t$ solo aparece en la última desigualdad; todo lo demás es conteo y no mira cuánto cabe por instante. Por eso el resultado del capítulo 10 se generaliza sin esfuerzo. Otra demostración: los factibles son los conjuntos de tareas que un emparejamiento de $G$ puede cubrir, que es el **matroide transversal** del ejercicio 9 del capítulo 10.

## 5. (d) El algoritmo, con dos oráculos

```
tareas(d, w, m):
    bajar cada plazo a min(d_i, techo(n/m))
    S ← ∅
    para cada tarea x por penalización decreciente:     # el goloso del capítulo 10, §1
        si S ∪ {x} es factible (oráculo): S ← S ∪ {x}
    horario: ordenar S por plazo; la j-ésima (j = 0, 1, ...) va a la máquina j mod m
             en el instante ⌊j/m⌋ + 1; las tareas que no están en S van después
    penalización = suma de w_i fuera de S
```

**Correctitud.** Por (c) los factibles son un matroide y los pesos son no negativos; el Teorema 1 del capítulo 10 dice que el goloso da un factible de peso máximo, y eso es minimizar la penalización. El horario deja a tiempo a todas las de $S$: la tarea en la posición $j$ del orden por plazo, con plazo $d$, tiene delante solo tareas con plazo $\le d$, así que $j + 1 \le N_d(S) \le m\,d$, y su instante es $\lfloor j/m \rfloor + 1 = \lceil (j+1)/m \rceil \le d$. Cada turno $(j \bmod m, \lfloor j/m \rfloor + 1)$ es distinto. La prueba compara la penalización con la fuerza bruta en 400 instancias y verifica cada horario.

Con el ejemplo del capítulo 10, §8 (plazos $4, 2, 2, 1, 3, 2$ y penalizaciones $90, 70, 50, 40, 30, 20$): con una máquina paga 60, como en el capítulo; con dos máquinas caben todas y no paga nada.

![El horario en m máquinas](Ilustraciones/ejercicio-10-horario.png)

**Los costos.** Ordenar cuesta $O(n \log n)$ y hay $n$ consultas, cada una sobre un conjunto de a lo sumo $n$ tareas, con $T \le \lceil n/m \rceil$.

*Oráculo 1: el conteo de (b).* Contar cuántas tareas de $S \cup \{x\}$ tienen cada plazo y recorrer las sumas acumuladas comparando con $m\,t$ (como `cabe` en el capítulo 10, §8, con $m\,t$):
$$O(|S| + T) = O(n) \text{ por consulta}, \qquad O(n^2) \text{ en total}.$$

*Oráculo 2: Hopcroft-Karp sobre la red de (a)*, construida de nuevo para $S \cup \{x\}$. La red tiene $V = |S| + 1 + mT + 2$ vértices, y como $mT \le m\lceil n/m \rceil < n + m$, $V = O(n + m)$. Cada tarea tiene $m\,d_i \le mT < n + m$ aristas hacia los turnos, así que $E = O(n(n + m))$. Por el teorema del capítulo 13, §12,
$$O(E\sqrt V) = O\big(n\,(n + m)^{3/2}\big) \text{ por consulta}, \qquad O\big(n^2 (n + m)^{3/2}\big) \text{ en total},$$
que es $O(n^{3{,}5})$ cuando $m \le n$ (si $m \ge n$ todo cabe en el instante 1 y el problema es trivial).

**Medido** (`prueba_ejercicio_10.py`, $m = 3$, plazos al azar en $1..\lceil n/m \rceil$; los dos oráculos eligen siempre las mismas tareas; los tiempos son de una corrida y cambian un poco de una a otra):

| $n$ | elegidas | red final: $V$ | red final: $E$ | conteo (ms, total) | Hopcroft-Karp (ms, total) | cociente |
|---|---|---|---|---|---|---|
| 20 | 19 | 42 | 280 | 0,05 | 3,8 | 83 |
| 40 | 39 | 83 | 984 | 0,09 | 23,2 | 245 |
| 80 | 72 | 155 | 3 030 | 0,28 | 214,5 | 760 |
| 160 | 157 | 321 | 13 732 | 1,28 | 1 695,9 | 1 325 |

En la última duplicación el conteo se multiplica por 4,6 (cuadrático; en tiempos de décimas de milisegundo el sobrecosto fijo pesa) y Hopcroft-Karp por 7,9, y el cociente entre los dos crece sin parar.

**¿Cuál conviene?** **El conteo**, por mucho: $O(n)$ contra $O(n^{2{,}5})$ por consulta, sin construir ninguna red, y es la misma comprobación de una línea del capítulo 10. Lo que lo hace posible es (b): Hall en un grafo con vecindarios anidados se reduce a $T$ desigualdades. Hopcroft-Karp no aprovecha esa estructura, y por eso es el oráculo **general**: sigue sirviendo si las máquinas tienen disponibilidades distintas, si cada tarea solo puede ir en algunas máquinas o si hay instantes de liberación, casos donde los vecindarios dejan de estar anidados, (b) deja de valer y el matroide transversal sigue ahí.

Dos mejoras que no cambian la conclusión. Con Hopcroft-Karp no hace falta empezar de cero: si se guarda el emparejamiento de $S$, por el Lema 6 del capítulo 13 $S \cup \{x\}$ es factible si y solo si hay **un** camino de aumento, y basta una búsqueda de $O(E)$ por consulta, $O(n^2(n+m))$ en total. Y el conteo se puede hacer incremental: guardando la holgura $m\,t - N_t(S)$ de cada $t$, la consulta es "¿la mínima holgura en $[d_x, T]$ es al menos 1?", que un árbol de segmentos responde, junto con la actualización, en $O(\log T)$: $O(n \log n)$ en total, lo mismo que ordenar. O, como en el ejercicio 11 del capítulo 10, colocar cada tarea aceptada en el último instante con cupo libre que no pase su plazo (cupo $m$ por instante), buscando ese instante con un union-find; la prueba comprueba en 5 000 instancias que esa colocación acepta exactamente las mismas tareas que el goloso con el conteo.

## 6. Comprobación con código

`pruebas/prueba_ejercicio_10.py` (biblioteca estándar, 3 s):

| Comprobación | Resultado |
|---|---|
| (a)+(b) factible por fuerza bruta = flujo máximo $= \lvert S\rvert$ = conteo $N_t \le mt$ | iguales en 6 106 subconjuntos ($m = 1, 2, 3$) |
| (b) corte mínimo por fuerza bruta | $= \min(\lvert S\rvert , \min_t (\lvert S\rvert  - N_t + mt))$ en 150 redes |
| (b) el corte certificado cuando la condición falla | capacidad $\lvert S\rvert  - N_t + mt < \lvert S\rvert$ |
| (c) matroide | en 1 500 instancias |
| (d) goloso con conteo = goloso con Hopcroft-Karp | mismas tareas en 400 instancias |
| (d) "último instante libre" con cupo $m$ | acepta lo mismo que el goloso en 5 000 instancias |
| (d) penalización | igual a la fuerza bruta; horarios válidos |
| (d) capítulo 10, §8 | 60 con $m = 1$, 0 con $m = 2$ |
| (d) tiempos | la tabla de arriba |

## 7. Resumen

| Pregunta | Respuesta |
|---|---|
| (a) | Tareas a la izquierda, turnos $(\mu, \tau)$ a la derecha, arista si $\tau \le d_i$. $S$ factible $\iff$ hay un emparejamiento que cubre $S$ $\iff$ flujo máximo $\lvert S\rvert$ en la red unitaria $s \to$ tareas $\to$ turnos $\to t$. |
| (b) | ($\Rightarrow$) contando turnos. ($\Leftarrow$) todo corte tiene capacidad $\ge \lvert S\rvert$: la tarea $i^*$ de plazo máximo en $S_X$ obliga a pagar sus $m\,t^*$ turnos, y $\lvert S_X\rvert  \le N_{t^*} \le m\,t^*$. Si falla en $t$, el corte de los plazos y turnos $\le t$ lo certifica. |
| (c) | (I3) con la demostración del Lema 4 del capítulo 10 cambiando $t$ por $m\,t$ (o: matroide transversal). |
| (d) | Goloso por penalización decreciente + oráculo + horario por plazo en $m$ máquinas. Conteo: $O(n)$ por consulta, $O(n^2)$ total. Hopcroft-Karp: $O(n(n+m)^{3/2})$ por consulta, $O(n^2(n+m)^{3/2})$ total. Conviene el conteo; Hopcroft-Karp es el general, para cuando los vecindarios no están anidados. |
