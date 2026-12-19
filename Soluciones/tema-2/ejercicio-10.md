# Ejercicio-10


## Enunciado

**Modelar:** Hay $n$ tareas de duración 1, la tarea $i$ con plazo $d_i$ y
penalización $w_i$, y ahora hay $m$ máquinas iguales. (a) Modela la factibilidad de
un conjunto como un emparejamiento bipartito entre tareas y turnos
$(\text{máquina},\ \text{instante})$. (b) Generaliza el lema de una máquina:
demuestra que $S$ es factible si y solo si $N_t(S) \le m\,t$ para todo $t$. Para la
dirección difícil, usa Max-Flow Min-Cut sobre la red de (a). (c) Demuestra que los
conjuntos factibles forman un matroide. (d) Da el algoritmo que minimiza la
penalización total y su costo, con dos oráculos: el conteo de (b) y Hopcroft-Karp
sobre la red de (a). Da el costo de cada uno por consulta y en total. ¿Cuál conviene?

El código está en `ejercicio-10.py`. 

Un plazo mayor que $n$ se baja a $n$: con $n$
tareas unitarias, aun con una sola máquina, todo termina a más tardar en $n$.

## Idea del ejercicio

Con una máquina, un conjunto $A$ se puede atender entero a tiempo si y solo si
$N_t(A) \le t$ para todo $t$, donde $N_t(A)$ es el número de tareas de $A$ con plazo
a lo sumo $t$. Esos conjuntos son los independientes de un matroide, y el goloso que
recorre las tareas de mayor a menor penalización y agrega cada una si el conjunto
sigue siendo factible minimiza lo que se paga: minimizar la penalización es maximizar
el peso de un conjunto que llega a tiempo.

Con $m$ máquinas el cupo de cada instante pasa de $1$ a $m$. La pregunta es si
el criterio, el matroide y el goloso sobreviven. La respuesta es que sí, y las
cuatro partes lo dicen en orden: primero un modelo (emparejamiento), después el
criterio (con Max-Flow Min-Cut en la dirección que no es obvia), después (I3), y al
final el algoritmo con dos oráculos, uno barato y uno caro.

## (a) El modelo

Un turno es un par $(k, \tau)$: la máquina $k \in \{1, \dots, m\}$ en el instante
$\tau \in \{1, \dots, n\}$. Hay $mn$ turnos. La tarea $i$ puede ocupar el turno
$(k, \tau)$ si y solo si $\tau \le d_i$, y cada turno atiende a lo sumo una tarea.

**Grafo bipartito.** Lado izquierdo: las tareas de $S$. Lado derecho: los $mn$ turnos.
Arista entre $i$ y $(k, \tau)$ si $\tau \le d_i$. $S$ es **factible** si existe un
emparejamiento que cubre todas las tareas de $S$: cada una recibe un turno distinto
antes de su plazo.

**Red.** Para decidirlo con flujo, se agrega una fuente $s$ y un sumidero $t$:

- $s \to i$ con capacidad $1$, para cada $i \in S$;
- $i \to (k, \tau)$ con capacidad $1$, si $\tau \le d_i$;
- $(k, \tau) \to t$ con capacidad $1$.

Es una red **unitaria**: capacidades $1$, sin antiparalelas, cada tarea tiene una sola
arista de entrada y cada turno una sola de salida. Un flujo entero de valor $|S|$ es
un emparejamiento que cubre $S$, y al revés: por la integralidad, el flujo máximo es
entero, y vale $|S|$ si y solo si $S$ es factible.

## (b) $S$ es factible si y solo si $N_t(S) \le m t$ para todo $t$

$N_t(S)$ sigue siendo el número de tareas de $S$ con plazo a lo sumo $t$.

**Si $S$ es factible, entonces $N_t(S) \le mt$.** Las tareas con plazo $\le t$ solo
tienen aristas a turnos con instante $\le t$, y hay $mt$ de esos. En un emparejamiento
que las cubre, ocupan turnos distintos, así que son a lo sumo $mt$.

**Si $N_t(S) \le mt$ para todo $t$, entonces $S$ es factible.** Esta es la dirección
que pide Max-Flow Min-Cut. Sea $G$ la red de (a). El corte $(\{s\}, V \setminus \{s\})$
tiene capacidad $|S|$, así que el flujo máximo es $\le |S|$. Basta ver que todo corte
tiene capacidad $\ge |S|$: entonces el mínimo es $|S|$, el flujo máximo es $|S|$, y
$S$ es factible.

Sea $(A, B)$ un corte, $s \in A$, $t \in B$. Sea $X$ el conjunto de tareas de $S$ que
quedaron en $A$. Si hay una arista $i \to r$ con $i \in X$ y el turno $r$ en $B$,
pasamos $r$ a $A$. El corte pierde al menos esa arista (capacidad $-1$) y gana
$r \to t$ (capacidad $+1$); no aumenta. Repitiendo, todos los vecinos de $X$ quedan
en $A$.

Ahora no cruzan aristas de tarea a turno, y
$$c(A, B) \ge |S \setminus X| + |\text{turnos en } A| \ge |S| - |X| + |N(X)|,$$
donde $N(X)$ son los turnos adyacentes a alguna tarea de $X$. Si $X = \emptyset$,
esto es $\ge |S|$. Si $X \ne \emptyset$, sea $d^* = \max_{i \in X} d_i$. Un turno
$(k, \tau)$ es vecino de $X$ si y solo si $\tau \le d^*$, así que $|N(X)| = m d^*$.
Todas las de $X$ tienen plazo $\le d^*$, luego $|X| \le N_{d^*}(S) \le m d^* = |N(X)|$.
En los dos casos, $c(A, B) \ge |S|$.

El paso que se salta: no basta con que las aristas de $A$ a $B$ de la fuente estén
contadas; al mover los turnos vecinos hacia $A$ uno **no encarece** el corte, y
recién entonces $|N(X)|$ aparece en la cuenta. Max-Flow Min-Cut da la igualdad, no
un emparejamiento suelto: el flujo máximo coincide con ese corte de $|S|$.

## (c) Los conjuntos factibles forman un matroide

Sea $E = \{1, \dots, n\}$ y $\mathcal I = \{ S \subseteq E : N_t(S) \le mt\ \forall t \}$.
Por (b), son exactamente los factibles.

**(I1).** $\emptyset$ tiene $N_t = 0 \le mt$.

**(I2).** Si $B \in \mathcal I$ y $A \subseteq B$, entonces $N_t(A) \le N_t(B) \le mt$.

**(I3).** Sean $A, B \in \mathcal I$ con $|A| < |B|$. Hay que encontrar
$x \in B \setminus A$ tal que $A \cup \{x\} \in \mathcal I$.

Sea $k$ el mayor instante en $\{0, \dots, n\}$ con $N_k(B) \le N_k(A)$. Existe porque
$N_0 = 0$ para los dos, y $k < n$ porque $N_n(B) = |B| > |A| = N_n(A)$. Las tareas de
$B$ con plazo mayor que $k$ son $|B| - N_k(B)$, más que las $|A| - N_k(A)$ de $A$,
así que alguna, $x$, no está en $A$. Al agregar $x$ a $A$, el conteo $N_t$ no cambia
para $t < d_x$ y **sube en 1 para todo $t \ge d_x$**.

- Si $t \le k$, entonces $d_x > k$ y $N_t$ no cambia: sigue $\le mt$.
- Si $t > k$, entonces $N_t(A) < N_t(B)$ por la elección de $k$, y
  $N_t(A \cup \{x\}) = N_t(A) + 1 \le N_t(B) \le mt$.

El mismo intercambio de una máquina, con $t$ cambiado por $mt$. El $m$ entra solo
como el cupo; no toca la forma del argumento.

## (d) El algoritmo, los oráculos, el costo

Minimizar la penalización total es maximizar el peso de un factible: las que el
goloso acepta se atienden a tiempo (en cualquier orden que respete los plazos; basta
plazo creciente) y las demás pagan $w_i$. Como $\mathcal I$ es un matroide, el goloso
que recorre $E$ de mayor a menor $w$ y agrega $e$ si $S \cup \{e\} \in \mathcal I$
devuelve un independiente de peso máximo, para toda $w \ge 0$.

La correctitud del goloso es la de siempre sobre un matroide. Si $g_1, \dots, g_k$
son los que tomó, en ese orden, y $O = \{o_1, \dots, o_r\}$ es otro independiente
ordenado por peso decreciente, se demuestra $r \le k$ y $w(g_i) \ge w(o_i)$ para cada
$i \le r$. El primer índice donde fallara da, por (I3), un elemento $e$ que se podía
agregar al prefijo del goloso; por (I2) también se podía agregar **antes**, cuando el
goloso lo tuvo delante, y el oráculo habría dicho que sí. El paso fácil de saltarse
es ese: (I3) lo agrega al final del prefijo, y es la herencia la que lo baja al
momento en que se examinó.

Queda el oráculo, que tiene que responder **exactamente** la pertenencia a
$\mathcal I$. Hay dos.

### Oráculo de conteo

`cabe_conteo`: un arreglo de $n + 1$ casillas, se pone $+1$ en el plazo de cada
tarea de $S$, se recorre el acumulado y se compara contra $mt$.

- Por consulta: $\Theta(n)$.
- El goloso consulta una vez por elemento, más $O(n \log n)$ al ordenar:
  $O(n^2)$ en total.
- Memoria extra: $\Theta(n)$.

### Oráculo de Hopcroft-Karp

Dinic sobre la red de (a). En esa red,
$$V = |S| + mn + 2 = O(mn), \qquad E = O\Bigl(\sum_{i \in S} m d_i\Bigr) + O(mn) = O(m n |S|) = O(m n^2).$$
Es unitaria, así que Dinic —Hopcroft-Karp en el emparejamiento bipartito— cuesta
$O(E \sqrt V)$ por consulta.

- Por consulta: $O(m n^2 \sqrt{mn})$.
- El goloso, $n$ consultas: $O(m n^3 \sqrt{mn})$.
- Memoria extra: $\Theta(V + E) = O(m n^2)$.

### ¿Cuál conviene?

El de conteo, y no es cerca. Una consulta de Hopcroft-Karp construye hasta $\Theta(m n^2)$
aristas para responder lo que un acumulado de $n$ enteros ya sabe. Hopcroft-Karp sirve
si uno quiere el emparejamiento escrito (qué máquina, qué instante). Para el goloso no
hace falta: una vez elegido $S$, ordenar por plazo creciente y dar a la $p$-ésima
(con $p$ desde $0$) el instante $1 + \lfloor p/m \rfloor$ y la máquina $p \bmod m$
es un horario factible, el mismo argumento de (b) en la dirección fácil:
$$p + 1 \le N_d(S) \le m d \implies 1 + \lfloor p/m \rfloor \le d.$$

En `ejercicio-10.py` los dos oráculos coinciden en $80$ conjuntos y el goloso
coincide con la fuerza bruta en $200$ instancias chicas. Sobre una instancia al azar
de $n = 80$, $m = 2$, el conteo tardó $0{,}0003\,\mathrm{s}$ y Hopcroft-Karp
$0{,}15\,\mathrm{s}$ (razón $\approx 450$).
