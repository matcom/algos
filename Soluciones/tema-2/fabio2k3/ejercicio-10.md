# Ejercicio 10 Solución

Sean n tareas donde cada tarea i tiene duración 1, plazo d_i >= 1 y penalización w_i >= 0.

Disponemos de m máquinas idénticas que pueden ejecutar una tarea por instante. Una tarea se considera completada a tiempo si termina antes o en su plazo.

Sea S ⊆ {1, ..., n} el conjunto de tareas que decidimos realizar. Queremos minimizar la penalización total de las tareas no realizadas: min ∑ w_i , i no pertenece a S

## Inciso a

Construimos un grafo bipartito G = (L,R,E) donde:

- L = S es el conjunto de tareas
- R = {(k,t): 1 <= k <= m, 1 <= t <= D} es el conjunto de turnos, siendo D = max (d_i) con i que pertenece a S
- Existe una arista entre la tarea i y el turno (k,t) <=> t <= d_i

Asignar la tarea i al turno (k,t) significa ejecutarla en la máquina k durante el instante t, y termina en t <= d_i, o sea a tiempo. Cada tarea debe asignarse a un único turno y cada turno puede ejecutar como máximo una tarea.

Por lo tanto: S es factible <=> existe un emparejamiento que cubra todas las tareas de S, es decir un emparejamiento de cardinalidad |S|

## Inciso B

Definimos: N_t(S) = |{i ∈ S: d_i <= t}|

N_t(S) es el número de tareas de S cuyo plazo es como máximo t

Lema => S es factible si y solo si:  N_t(S) <= m*t para todo t >= 1

Probemos cada lado del si y solo si (<=>)

(=>) Necesidad:
---------------

Si S es factible las N_t(S) tareas con plazo como máximo t deben ejecutarse en los instantes 1, ..., t

Como existen m máquinas y t instantes, hay únicamente m*t turnos disponibles, y cada turno ejecuta a lo sumo una tarea, por ende: N_t(S) <= m*t

(<=) Suficiencia: (usando Max-Flow Min-Cut)
------------------------------------------

Suponemos que N_t(S) <= m*t para todo t. Construimos la siguiente red de flujo:

1. Un nodo fuente s
2. un nodo por cada tarea i ∈ S
3. Un nodo por cada turno (k,t) con 1 <= k <= m, 1 <= t <= D, donde D = max d_i
4. Un nodo sumidero z

Aristas y capacidades:
1. s -> i, capacidad 1 para cada tarea
2. i -> (k,t), capacidad infinita si t <= d_i
3. (k,t) -> z, capacidad 1

El flujo máximo es a lo sumo |S|, porque el corte {s} tiene capacidad |S|. Vamos a demostrar que todo corte (A, B) con s ∈ A y z ∈ B tiene capacidad al menos |S|.

Sea un corte de capacidad finita. Sea X ⊆ S el conjunto de tareas situado en el lado de la fuente (A). Como las aristas i -> (k,t) tienen capacidad infinita, todo turno vecino de alguna tarea de X tiene que estar también en A, si no el corte sería infinito.

Si X es vacío, el corte contiene las |S| aristas s -> i, y su capacidad es |S|.

Si X no es vacío, sea d* = max (d_i) con i ∈ X. La tarea con plazo d* es vecina de todos los turnos (k,t) con t <= d*, que son m*d*, y todos están en A. Entonces el corte contiene:
- las aristas s -> i con i ∈ S \ X: |S \ X| aristas de capacidad 1
- las aristas (k,t) -> z de esos m*d* turnos que están en A: al menos m*d*

capacidad del corte >= |S \ X| + m*d*

Todas las tareas de X tienen plazo <= d*, entonces X ⊆ {i ∈ S: d_i <= d*}, y por hipótesis con t = d*:

|X| <= N_d*(S) <= m*d*

Así todo corte finito tiene capacidad al menos: |S \ X| + |X| = |S|

Por el teorema de Max-Flow Min-Cut, el flujo máximo es al menos |S|, y por lo anterior es exactamente |S|. Como las capacidades son enteras, por integralidad existe un flujo entero de valor |S|: de cada tarea sale exactamente 1 unidad hacia un solo turno, y a cada turno entra a lo sumo 1. Eso es un emparejamiento que cubre todas las tareas de S, y por (a) S es factible.

## Inciso C
Sea I la familia de conjuntos de tareas factibles. Por (b), S ∈ I <=> N_t(S) <= m*t para todo t.

Verifiquemos los axiomas de matroide:

1. Conjunto vacío

∅ ∈ I porque N_t(∅) = 0 <= m*t para todo t.

2. Herencia

Si A ∈ I y B ⊆ A entonces N_t(B) <= N_t(A) <= m*t para todo t, por lo tanto B ∈ I.

3. Intercambio

Sean A, B ∈ I con |A| < |B|. Tenemos que encontrar x ∈ B \ A tal que A ∪ {x} ∈ I.

Sea T el mayor plazo entre las tareas de A y B, así que N_T(A) = |A| y N_T(B) = |B|. Sea k el mayor instante en {0, 1, ..., T} tal que N_k(B) <= N_k(A). Existe porque N_0(B) = N_0(A) = 0. Además k < T, porque N_T(B) = |B| > |A| = N_T(A).

Por la elección de k, para todo t > k se cumple N_t(B) > N_t(A).

Las tareas de B con plazo mayor que k son |B| - N_k(B), y las de A con plazo mayor que k son |A| - N_k(A). Como N_k(B) <= N_k(A) y |B| > |A|, tenemos |B| - N_k(B) > |A| - N_k(A). Las tareas de B con plazo mayor que k que están en A son a lo sumo las |A| - N_k(A) de A con plazo mayor que k, que son menos que las de B. Por lo tanto hay alguna tarea x ∈ B con plazo d_x > k que no está en A.

Agregar x a A deja N_t igual para t < d_x, y lo sube en 1 para todo t >= d_x. Veamos que se mantiene N_t(A ∪ {x}) <= m*t para todo t:
- Si t <= k: como d_x > k, N_t no cambia, y N_t(A) <= m*t.
- Si t > k: N_t(A ∪ {x}) <= N_t(A) + 1 <= N_t(B) <= m*t, porque N_t(A) < N_t(B) y son enteros, así que N_t(A) + 1 <= N_t(B).

Por (b), A ∪ {x} ∈ I.

Se cumplen todos los axiomas => (E,I) es un matroide

## Inciso D

Como los conjuntos factibles forman un matroide, podemos utilizar el algoritmo goloso de matroide. Como las penalizaciones son no negativas, minimizar la penalización de las tareas rechazadas es lo mismo que maximizar el peso del conjunto realizado, porque ∑ w_i total es constante:

min ∑ w_i (i ∉ S) = ∑ w_i total - max w(S)

Algoritmo
----------

ordenamos las tareas por penalización decreciente: w_1 >= w_2 >= ... >= w_n

Inicializamos S = ∅, para cada tarea i, en ese orden:
- Si S U {i} es factible, la añadimos a S.
- En caso contrario, la rechazamos.

Al terminar, S es un conjunto factible de peso máximo (Rado-Edmonds), por lo tanto las tareas rechazadas tienen penalización total mínima.

El ordenamiento inicial cuesta O(n log n). Hacemos n consultas de factibilidad. Sin pérdida de generalidad m <= n, porque con m >= n máquinas todas las tareas caben en el instante 1.

Oráculo 1: el conteo de (b)
---------------------------

Sean d_(1) <= d_(2) <= ... <= d_(q) los plazos del conjunto S U {i}, ordenados. La condición N_t <= m*t para todo t equivale a:

j <= m * d_(j)  para todo j = 1, ..., q

(=>) con t = d_(j): N_t >= j, entonces j <= m*d_(j). (<=) dado t, si j = N_t entonces d_(j) <= t y N_t = j <= m*d_(j) <= m*t.

Costo por consulta: si ordenamos de nuevo los plazos, O(q log q) con q <= n. Si mantenemos los plazos de S en un arreglo ordenado, insertar d_i cuesta O(q) y comprobar la condición O(q), o sea O(n) por consulta.

Costo total: n consultas => O(n^2 log n) re-ordenando, u O(n^2) con el arreglo ordenado (más el O(n log n) inicial).

Oráculo 2: Hopcroft-Karp sobre la red de (a)
--------------------------------------------

Para que la red sea de tamaño polinomial en n, recortamos los plazos a D = ⌈n/m⌉: reemplazamos d_i por min(d_i, D). Esto no cambia la factibilidad, porque por (b) para t >= D se cumple N_t(S) <= n <= m*t siempre, y para t < D los conteos no cambian.

Con eso el grafo tiene:
- V = q + m*D <= n + (n + m) = O(n + m) = O(n) vértices
- E <= q * m*D <= n * (n + m) = O(n^2) aristas

Hopcroft-Karp cuesta O(E √V) = O(n^2 * √n) = O(n^(5/2)) por consulta, y el conjunto es factible si el emparejamiento máximo cubre las q tareas.

Costo total: n consultas => O(n^(7/2)).

¿Cuál conviene?
---------------

Conviene el oráculo del conteo: O(n^2) (o O(n^2 log n)) en total, frente a O(n^(7/2)) con Hopcroft-Karp, además de ser mucho más simple. Hopcroft-Karp solo valdría la pena si la estructura de turnos no permitiera el conteo de (b), por ejemplo si cada tarea solo pudiera correr en un subconjunto de máquinas, porque entonces ya no hay una fórmula y el emparejamiento es lo que queda.
 