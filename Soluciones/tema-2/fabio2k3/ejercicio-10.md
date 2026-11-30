# Ejercicio 10 Solución

Sean n tareas donde cada tarea i tiene duración 1, plazo d_i y penalización w_i.

Dis ponemos de m máquinas idénticas que pueden ejecutar una tarea por instante. Una tarea se considera completada a tiempo si termina antes o en su plazo.

Sea S ⊆ {1, ..., n} el conjunto de tareas que decidimos realizar. Queremos minimizar la penalización total de las tareas no realizadas: min ∑ w_i , i no pertenece a S

## Inciso a

Construimos un grafo bipartito G = (L,R,E) donde:

- L = S es el conjunto de tareas
- R = {(k,t): 1 <= k <= m, 1 <= t <= D} es el conjunto de turnos, siendo D = max (d_i) con i que pertenece a S
- Existe una arista entre la tarea i y el turno (k, t) <=> t <= d_i

Una tarea puede asignarse a cualquier máquina y cualquier instatne anterior a su plazo. Cada tarea debe asignarse a un único turno y cada turno puede ejecutar como máximo una tarea.

Por lo tanto: S es factible <=> existe un emparejamiento que cubra todas las tareas de S, es decir un emparejamiento de cardinalidad |S|

# Inciso B

Definimos: N_t(S) = |{i ∈ S: d_i <= t}|

N_t(S) es el número de tareas de S cuyo plazo es como máximo t

Lema => S es factible si y solo si:  N_t(S) <= m*t para todo t >= 1

Probemos cada lado del si y solo si (<=>)

(=>) Necesidad:
---------------

Si S es factible las N_t(S) tareas con plazo como máximo t deben ejecutarse antes o en el instatne t

Como existen m  máquinas y t instatnes, hay únicamente m*t turnos disponibles, por ende: N_t(S) <= m*t

(<=) Suficiencia: (usando Max-Flow Min-Cut)
------------------------------------------

Construimos la siguiente red de flujo:

1. Un nodo fuente s
2. un nodo por cada tarea i ∈ S
3.  Un nodo por cada (k,t) con 1 <= k <= m, 1 <= t <= D, donde D = max d_i 
4. Un nodo sumidero z

Aristas y capacidades:
1. s -> i, capacidad 1 para tarea 
2. i -> (k,t), capacidad infinita si t <= d_i
3. (k,t) -> z, capacidad 1

un flujo de valor |S| corresponde exactamente a una asignación de todas las tareas a turno válidos

Consideremos un corte finito cualquiera
Sea X ⊆ S el conjunto de tareas situado en el lado de la fuente, para que el corte sea finito, debe incluir en ese lado todos los turnos a los que se conecta alguna tarea de X

Si d* = max (d_i) entonces los turnos vecinos de X son todos los turnos de los instatnes 1, ..., d* por lo que su número es md*

El corte tiene capacidad al menos: |S \ X| + md*

por hipótesis para t = d*: N_d*(S) <= md*

como X ⊆ {i ∈ S: d_i <= d*}, se tiene que: |X| <= N_d*(S) <= md*

Así todo corte finito tiene capacidad al menos: |S \ X| + |X| = |S|

Por lo tanto, por el teorema de Max-Flow Min-Cut, el flujo máximo es al menos |S|. Como la capacidad total de las aristas que salen de la funete es |S|, el flujo máximo es exactamente |S| por ende, existe un emparejamiento que asigna cada tarea a un turno válido y S es factiblw

## Inciso C 
Sea I la familia de conjuntos de tareas factibles

Verifiquemos los axiomas de matroide:

1. Conjuto vacío

∅ ∈ I porque no ejecutar tareas es factible.

2. Herencia 
Si A ∈ I y B ⊆ A entonces B ∈ I. Solo basta con eliminar la asiganción de A las tareas que no pertenecen a B, los turnos restantes siguen siendo válidos

3. Intercambio
Sean A,B ∈ I, con |A| < |B|, por (a) cada conjunto factible admite un emparejamiento que cubre todas sus tareas.

Consideremos los emparejamientos de A y B en el grafo bipartito tarea-turno, mediante el argumento de caminos alternantes de emparejamiento, como B contien más tareas que A, entonces existe alguna tarea b ∈ B\A que puede incorporarse a A mediante una reasignación de turnos, manteniendo todas las tareas de A emparejadas.

por lo tanto A U {b} ∈ I

se cumplen todos los axiomas => (E,I) es un matroide

## Inciso D

Como los conjuntos factibles forman un matroide, podemos utilizar el algoritmo goloso de matroide:

Algoritmo
----------

ordenamos las tareas por penalización decreciente: w_1 >= w_2 >= ... >= w_n

Inicializamos S = ∅, para cada tarea i, en ese orden:
- Si S U {i} es factible, la añadimos a S.
- En caso contrario, la rechazamos.

Al terminar, S es un conjunto factible de peso máximo, por lo tanto las tareas reachadas tienen penalización total mínima: min ∑ w_i

Conteo del apartado(b):
para comprobar si S U {i} es factible tenemos que calcular N_t(S U {i}) <= mt
, para todo t

podemos ordenar los plazos del conjunto y comprobar las condiciones correspondientes. Si hay q tareas, ordenar cuestra O(qlogq) y verificar O(q)

Por lo tatno el costo de una consulta es O(qlogq)

Como realizamos n consultas y q <= n, el costo total es de: O(n^2 logn)

Hpcroft-Karp sobre la red de (a): 
construimos el grafo bipartito entre las tareas y los turnos disponibles y ejecutamos Hopcroft-Karp, el conjunto es factible si el emparejamiento máximo tiene tamaño q.

Por Hopcroft-Karp tiene costo: O(E √(V)), donde V es el número de vértices y E el número de aristas del grafo bipartito. 

En este caso, para q tareas y D isntatnes: V = q + mD y E = m*(∑ d_i)

así que el costo de una consulta es O(E √(V)) y el costo total de n consultas, en el peor caso posible es: O(n*E_max*√(V_max))