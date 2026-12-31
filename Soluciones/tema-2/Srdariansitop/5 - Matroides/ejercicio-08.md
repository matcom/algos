# Pregunta 8: 

**[modelar]** Una **ramificación** de un grafo dirigido es un conjunto de arcos sin ciclos (ignorando la dirección) donde a cada vértice entra a lo sumo un arco. Escribe las ramificaciones como intersección de dos matroides. Da un grafo dirigido con pocos arcos donde no forman un matroide, y pesos donde el goloso no da la ramificación de peso máximo.

---

## Modelo

$D = (V, E)$ es un grafo dirigido; un arco $u \to v$ tiene **cola** $u$ y **cabeza** $v$. Se permiten arcos antiparalelos ($u \to v$ y $v \to u$ a la vez), pero no arcos repetidos. Una ramificación es un $X \subseteq E$ que cumple dos condiciones:

1. **sin ciclos ignorando la dirección**: si se olvida la dirección de los arcos de $X$, queda un bosque;
2. **a cada vértice entra a lo sumo un arco**: no hay dos arcos de $X$ con la misma cabeza.

## Las ramificaciones como intersección de dos matroides

- **$M_1$, el matroide gráfico del grafo sin dirección.** A cada arco $u \to v$ se le asocia la arista $\{u, v\}$, y $\mathcal I_1$ es la familia de los $X$ cuyas aristas forman un bosque. Es el matroide gráfico (§4) del multigrafo que se obtiene olvidando las direcciones. Dos arcos antiparalelos dan dos aristas paralelas, que juntas forman un ciclo de largo 2, y el matroide gráfico ya las trata bien.
- **$M_2$, el matroide de partición por la cabeza.** Las clases son $E_v = \{\text{arcos con cabeza } v\}$, una por vértice, que parten $E$ porque cada arco tiene exactamente una cabeza. El cupo de cada clase es 1. $\mathcal I_2$ es la familia de los $X$ con $|X \cap E_v| \le 1$ para todo $v$ (§4).

La condición 1 es exactamente $X \in \mathcal I_1$, y la 2 es exactamente $X \in \mathcal I_2$, así que

$$\{\text{ramificaciones de } D\} = \mathcal I_1 \cap \mathcal I_2.$$

Es la misma construcción que la §11 usa para el camino hamiltoniano, pero sin la tercera restricción, la partición por la cola.

## Un grafo dirigido con pocos arcos donde no forman un matroide

**El grafo.** Tres vértices $u, v, x$ y tres arcos: $u \to v$, $x \to v$ y $v \to u$.

Sus ramificaciones son $\emptyset$, $\{u \to v\}$, $\{x \to v\}$, $\{v \to u\}$ y $\{x \to v, v \to u\}$.

**(I3) falla.** Sean $A = \{u \to v\}$ y $B = \{x \to v, v \to u\}$, con $|A| = 1 < 2 = |B|$:

- $A \cup \{x \to v\}$ tiene dos arcos que entran a $v$: viola $M_2$;
- $A \cup \{v \to u\}$ tiene las aristas $\{u, v\}$ y $\{v, u\}$, un ciclo de largo 2 sin dirección: viola $M_1$.

Cada elemento de $B$ choca con $A$ en un matroide **distinto**: el primero por la cabeza y el segundo por el ciclo. Cada familia por separado es un matroide (el script lo confirma para este grafo); lo que falla es la intersección.

**Es el menor posible.**
- **Con a lo sumo 2 arcos** las ramificaciones siempre forman un matroide, por el mismo argumento del ejercicio 2: si $|A| < |B|$, o bien $A = \emptyset$, o bien $|B| = 2$, $B = E$, y cualquier $e \in B \setminus A$ sirve por herencia.
- **Con 3 arcos**, el único caso posible es $|A| = 1$ y $|B| = 2$ con el arco $a$ de $A$ fuera de $B$; si $|B| = 3$, entonces $B = E \supseteq A$ y la herencia basta. Cada uno de los dos arcos de $B$ tiene que chocar con $a$ solo. Hay dos maneras de chocar: tener la misma cabeza que $a$, o formar con $a$ un ciclo sin dirección, que con dos arcos solo pasa si son antiparalelos. Los dos arcos de $B$ no pueden tener ambos la cabeza de $a$, porque $B$ no sería una ramificación. Así que uno de ellos es el antiparalelo de $a$, y el otro entra a la cabeza de $a$: es exactamente el grafo de arriba.

El script confirma por fuerza bruta que, hasta 4 vértices, el menor número de arcos donde falla es 3. **Sin arcos antiparalelos** el argumento anterior muestra que hacen falta al menos 4, y el script encuentra uno con 4: el ciclo dirigido $0 \to 1 \to 2 \to 0$ más el arco $3 \to 0$, con $A = \{1 \to 2, 2 \to 0\}$ y $B = \{0 \to 1, 1 \to 2, 3 \to 0\}$. Ahí $0 \to 1$ cerraría el triángulo y $3 \to 0$ entraría a 0, donde ya entra $2 \to 0$.

## Pesos donde el goloso no da la ramificación de peso máximo

En el grafo de tres arcos, con $w(u \to v) = 3$ y $w(x \to v) = w(v \to u) = 2$:

- el goloso examina primero $u \to v$ (peso 3) y lo toma;
- $x \to v$ se rechaza porque entra a $v$;
- $v \to u$ se rechaza porque cierra un ciclo con $u \to v$.

El goloso pesa 3, y la ramificación $\{x \to v, v \to u\}$ pesa 4. Es la construcción del Teorema 2 con $A = \{u \to v\}$: $a + 2 = 3$ en $A$, $a + 1 = 2$ en $B \setminus A$ y $a = 1$.

**Comentario.** Como las ramificaciones son la intersección de **dos** matroides, el ejercicio 10 garantiza que el goloso obtiene al menos la mitad del óptimo. En 1388 grafos dirigidos al azar de 2 a 4 vértices con pesos al azar, el goloso falló en 62 y la peor razón fue 0,606. La ramificación de peso máximo tiene algoritmos exactos de tiempo polinomial que no son golosos (el de Chu–Liu y Edmonds), que este capítulo no desarrolla.

**Conclusión.** Una ramificación es un bosque del grafo sin dirección (matroide gráfico) que además toma a lo sumo un arco por cabeza (matroide de partición con cupo 1). Esa intersección no es un matroide ya con tres arcos, $u \to v$, $x \to v$ y $v \to u$: el arco $u \to v$ bloquea a uno por la cabeza y al otro por el ciclo. Con pesos 3, 2, 2 el goloso toma $u \to v$ y obtiene 3, contra un óptimo de 4.

## Código

`extra 08/generate.py` usa `goloso`, `optimo`, `es_bosque`, `familia` y `es_matroide` del capítulo. Recorre todos los grafos dirigidos de hasta 4 vértices por número de arcos, y busca el primero donde las ramificaciones no son un matroide, con y sin arcos antiparalelos. También mide el goloso contra la fuerza bruta en grafos dirigidos al azar. La salida queda en `salida.txt`.

**`fig1_tres_arcos.png` (Un grafo dirigido con pocos arcos).** El grafo de tres arcos con $A = \{u \to v\}$ en azul y $B = \{x \to v, v \to u\}$ en naranja.

**`fig2_goloso_falla.png` (Pesos donde el goloso falla).** A la izquierda, el goloso toma el arco de peso 3 y se bloquea. A la derecha, la ramificación óptima de peso 4.

**`fig3_experimento.png` (comentario).** El histograma de la razón goloso/óptimo en 1388 grafos dirigidos al azar, en escala logarítmica: la mayoría en 1, algunos fallos, y ninguno por debajo de $1/2$. Respalda el comentario, pero no lo sustituye.
