# Pregunta 3: 

**[demostración]** Demuestra que en un matroide todas las bases tienen el mismo tamaño. Después demuestra que, para todo $X \subseteq E$, todos los independientes maximales contenidos en $X$ tienen el mismo tamaño.

---

## Modelo

$(E, \mathcal I)$ es un matroide: cumple (I1), (I2) y (I3) de la §3. Una **base** es un independiente maximal, al que no se le puede agregar ningún elemento sin perder la independencia. Para $X \subseteq E$, un **independiente maximal en $X$** es un $A \in \mathcal I$ con $A \subseteq X$ tal que $A \cup \{e\} \notin \mathcal I$ para todo $e \in X \setminus A$. Las bases son el caso $X = E$.

Existen: como $E$ es finito y $\emptyset \in \mathcal I$, agregando elementos de $X$ mientras se pueda se llega a un independiente maximal en $X$.

## Todas las bases tienen el mismo tamaño

**Teorema 1.** Si $B_1$ y $B_2$ son bases de un matroide, entonces $|B_1| = |B_2|$.

**Demostración.** Supongamos, por contradicción, que no; sin pérdida de generalidad, $|B_1| < |B_2|$. Los dos son independientes, así que por (I3) existe $e \in B_2 \setminus B_1$ con $B_1 \cup \{e\} \in \mathcal I$. Como $e \notin B_1$, el conjunto $B_1 \cup \{e\}$ es independiente y estrictamente más grande que $B_1$, lo que contradice que $B_1$ sea maximal. $\blacksquare$

Ese tamaño común es el **rango** del matroide, $r(E)$.

## Todos los independientes maximales en X tienen el mismo tamaño

**Lema 2 (restricción).** Para $X \subseteq E$, sea $\mathcal I|_X = \{A \in \mathcal I : A \subseteq X\}$. Entonces $(X, \mathcal I|_X)$ es un matroide, y sus bases son exactamente los independientes maximales en $X$.

*Demostración.*
- (I1): $\emptyset \in \mathcal I$ y $\emptyset \subseteq X$.
- (I2): si $B \in \mathcal I|_X$ y $A \subseteq B$, entonces $A \in \mathcal I$ por (I2) de $\mathcal I$, y $A \subseteq B \subseteq X$.
- (I3): si $A, B \in \mathcal I|_X$ con $|A| < |B|$, por (I3) de $\mathcal I$ hay $e \in B \setminus A$ con $A \cup \{e\} \in \mathcal I$. Como $e \in B \subseteq X$ y $A \subseteq X$, $A \cup \{e\} \subseteq X$, así que $A \cup \{e\} \in \mathcal I|_X$.
- Bases: un $A \in \mathcal I|_X$ es maximal en $\mathcal I|_X$ si y solo si no hay $e \in X \setminus A$ con $A \cup \{e\} \in \mathcal I|_X$, es decir, con $A \cup \{e\} \in \mathcal I$. Eso es la definición de independiente maximal en $X$. $\square$

**Teorema 3.** Para todo $X \subseteq E$, todos los independientes maximales contenidos en $X$ tienen el mismo tamaño.

**Demostración.** Por el Lema 2, son las bases del matroide $(X, \mathcal I|_X)$, y por el Teorema 1 aplicado a ese matroide, todas tienen el mismo tamaño. $\blacksquare$

Ese tamaño es el **rango de $X$**, $r(X)$. Con $X = \emptyset$ el único maximal es $\emptyset$ y $r(\emptyset) = 0$.

**Ejemplo.** En el matroide gráfico, un independiente maximal dentro de un conjunto de aristas $X$ es un bosque generador maximal del subgrafo $(V, X)$. Por la cuenta de la §4, tiene $n - c(X)$ aristas, donde $c(X)$ es el número de componentes de $(V, X)$, y eso no depende de cuál se elija. En el grafo de seis vértices de la §4 (figura 1), con $X$ igual a las cinco aristas entre $\{0, 1, 3, 4\}$ más la arista $25$, el subgrafo tiene 2 componentes con aristas, $\{0,1,3,4\}$ y $\{2,5\}$, y ningún vértice aislado. El script encuentra 8 bosques maximales en $X$, y todos tienen $6 - 2 = 4$ aristas.

## Comentario: la propiedad caracteriza a los matroides

El Teorema 3 tiene recíproco, y eso muestra que no se le puede pedir menos.

**Proposición.** Si $(E, \mathcal I)$ es un sistema de independencia en el que, para todo $X \subseteq E$, los independientes maximales en $X$ tienen todos el mismo tamaño, entonces cumple (I3).

*Demostración.* Sean $A, B \in \mathcal I$ con $|A| < |B|$, y sea $X = A \cup B$. Agrandando $A$ con elementos de $X$ mientras se pueda se llega a un independiente maximal $A'$ en $X$ con $A \subseteq A'$. También $B$ está contenido en algún maximal $B'$ en $X$, y por la hipótesis $|A'| = |B'| \ge |B| > |A|$. Entonces $A' \ne A$, y como $A' \subseteq X$, hay un $e \in A' \setminus A \subseteq B \setminus A$. Por herencia, $A \cup \{e\} \subseteq A'$ es independiente. $\square$

Hace falta pedirlo **para todo $X$**, y no solo para $X = E$: de los 99 sistemas de independencia sobre 4 elementos que no son matroides, en 27 todas las bases miden lo mismo. El ejemplo más claro de que sin (I3) las bases pueden tener tamaños distintos son los emparejamientos del camino de tres aristas (ejercicio 2): $\{bc\}$ y $\{ab, cd\}$ son emparejamientos maximales, de tamaños 1 y 2.

**Conclusión.** Si dos bases tuvieran tamaños distintos, (I3) agrandaría la más chica con un elemento de la otra, y no sería maximal. Para un $X$ cualquiera, los independientes dentro de $X$ forman a su vez un matroide, cuyas bases son los independientes maximales en $X$, así que también miden todos lo mismo. Al revés, si esto vale para todo $X$, el sistema es un matroide.

## Código

`extra 03/generate.py` usa la enumeración de la §6 del capítulo de los 167 sistemas de independencia sobre $\{0, 1, 2, 3\}$ y `es_matroide`. Para cada sistema y cada uno de los 16 subconjuntos $X$, calcula los independientes maximales en $X$ y mira si tienen todos el mismo tamaño. Resultado: en los 68 matroides se cumple para todo $X$, en los 99 que no lo son falla para algún $X$, y en 27 de esos 99 las bases miden todas lo mismo. La salida queda en `salida.txt`.

**`fig1_maximales_en_X.png` (ejemplo del Teorema 3).** El grafo de la §4 con el conjunto $X$ (aristas punteadas) y dos de sus 8 bosques maximales dentro de $X$, en azul y en naranja, los dos de 4 aristas.

**`fig2_sin_intercambio.png` (comentario).** Los emparejamientos del camino de tres aristas: un emparejamiento maximal de tamaño 1 y otro de tamaño 2. Sin (I3), el Teorema 1 es falso.

**`fig3_todos_los_sistemas.png` (comprobación del teorema y de su recíproco).** Los 167 sistemas sobre 4 elementos, según sean matroides o no y según cumplan o no la propiedad. Las dos columnas rojas (matroide con tamaños distintos, y no matroide con tamaños iguales en todo $X$) están vacías. Respalda las demostraciones, pero no las sustituye.
