# Pregunta 2: 

**[entrada que rompe]** Los emparejamientos del diamante no son un matroide, y el diamante tiene 5 aristas. Encuentra el grafo con menos aristas cuyos emparejamientos no forman un matroide, y demuestra que con menos aristas que el tuyo siempre lo forman.

---

## Modelo

Un grafo $G$ con conjunto de aristas $E$; $\mathcal I$ es la familia de los **emparejamientos**, los conjuntos de aristas sin dos aristas con un extremo común (§2). Ya es un sistema de independencia: $\emptyset$ es un emparejamiento, y quitar aristas no crea extremos compartidos (§3). La pregunta es por (I3).

## El grafo con menos aristas: el camino de tres aristas

**El grafo.** El camino $P_4$: vértices $a, b, c, d$ y aristas $ab$, $bc$, $cd$. Tiene **3 aristas**.

Sus emparejamientos son $\emptyset$, $\{ab\}$, $\{bc\}$, $\{cd\}$ y $\{ab, cd\}$.

**(I3) falla.** Sean $A = \{bc\}$ y $B = \{ab, cd\}$, los dos emparejamientos, con $|A| = 1 < 2 = |B|$. Los elementos de $B \setminus A$ son $ab$, que comparte el vértice $b$ con $bc$, y $cd$, que comparte $c$. Ni $A \cup \{ab\}$ ni $A \cup \{cd\}$ es un emparejamiento. Es el mismo defecto del diamante (la diagonal contra dos aristas opuestas), con las dos aristas que sobran del diamante quitadas: el diamante tiene un $P_4$ adentro, $b\text{–}a\text{–}c\text{–}d$ con la diagonal en el medio, y eso es todo lo que hacía falta.

**El goloso falla.** Con pesos $w(ab) = 2$, $w(bc) = 3$, $w(cd) = 2$, el goloso toma $bc$ y ya no puede agregar nada: pesa 3. El óptimo $\{ab, cd\}$ pesa 4. Es la construcción del Teorema 2 con $A = \{bc\}$: $a + 2 = 3$ en $A$ y $a + 1 = 2$ en $B \setminus A$.

## Con menos aristas siempre forman un matroide

**Teorema.** Si $G$ tiene a lo sumo 2 aristas (con lazos y aristas paralelas permitidos), sus emparejamientos forman un matroide.

**Demostración.** (I1) y (I2) valen siempre. Para (I3), sean $A, B$ emparejamientos con $|A| < |B|$. Como $|B| \le |E| \le 2$, hay dos casos.

1. **$|B| = 1$.** Entonces $A = \emptyset$, y el único elemento $e$ de $B$ cumple $A \cup \{e\} = B \in \mathcal I$.
2. **$|B| = 2$.** Entonces $B$ tiene todas las aristas, $B = E$, y $A \subseteq B$ con $|A| \le 1$. Tomamos cualquier $e \in B \setminus A$, que existe porque $|A| < |B|$. Como $A \cup \{e\} \subseteq B$, es un emparejamiento por herencia (I2).

En los dos casos hay un $e \in B \setminus A$ con $A \cup \{e\} \in \mathcal I$. $\blacksquare$

El caso 2 es el corazón: con dos aristas, un emparejamiento grande ya es el grafo entero, y todo lo demás está contenido en él. Con tres aristas puede pasar que $A$ tenga una arista que **no** está en $B$, como $bc$ en el $P_4$, y es esa arista la que bloquea.

**El camino de tres aristas es el único con 3 aristas.** Salvo isomorfismo y sin vértices aislados, hay 5 grafos simples de 3 aristas: la estrella $K_{1,3}$, el triángulo, el camino $P_4$, un camino de dos aristas más una arista suelta, y tres aristas disjuntas. El script comprueba que solo el $P_4$ falla. De hecho, el script recorre todos los multigrafos de 3 aristas (con lazos y paralelas, 23 clases de isomorfismo) y el $P_4$ es el único que falla. También confirma el teorema: los multigrafos con 0, 1 y 2 aristas (1, 2 y 7 clases) forman todos un matroide.

## Comentario: qué grafos dan un matroide

El ejemplo dice más de lo que pide el enunciado.

**Proposición.** Los emparejamientos de un grafo simple $G$ forman un matroide si y solo si $G$ no contiene un camino de 3 aristas (como subgrafo), es decir, si y solo si cada componente conexa de $G$ es una estrella o un triángulo.

*Demostración.*
- Si $G$ contiene un camino $x\text{–}y\text{–}z\text{–}u$ con aristas $xy$, $yz$ y $zu$, se toman $A = \{yz\}$ y $B = \{xy, zu\}$. Las aristas que $G$ tenga además no cambian nada: $A \cup \{xy\}$ y $A \cup \{zu\}$ siguen teniendo un vértice repetido. (I3) falla.
- Si no lo contiene, sea $K$ una componente con alguna arista. Si $K$ tiene un ciclo, el ciclo es un triángulo, porque un ciclo de 4 o más vértices contiene un camino de 3 aristas. Además $K$ no tiene más aristas ni vértices: una arista $xv$ con $x$ en el triángulo $xyz$ y $v$ fuera daría el camino $v\text{–}x\text{–}y\text{–}z$. Si $K$ no tiene ciclos es un árbol, y como no tiene caminos de 3 aristas, su diámetro es a lo sumo 2: es una estrella. En una estrella o en un triángulo, dos aristas cualesquiera comparten un vértice, así que un emparejamiento toma **a lo sumo una arista de cada componente**. Esa es exactamente la condición de un matroide de partición (§4) con una clase por componente y cupo 1. $\square$

El script verifica la proposición en los 1099 grafos simples con a lo sumo 5 vértices y en 3000 grafos al azar de 6 vértices. Con ella el ejercicio queda cerrado: un grafo que falla tiene un camino de 3 aristas, así que tiene al menos 3 aristas, y con exactamente 3 tiene que ser ese camino.

**Conclusión.** El grafo con menos aristas cuyos emparejamientos no forman un matroide es el camino de 3 aristas $a\text{–}b\text{–}c\text{–}d$: la arista del medio no se puede extender con ninguna de las dos de los extremos, que forman un emparejamiento más grande. Con a lo sumo 2 aristas, un emparejamiento más grande que otro contiene todas las aristas, y la herencia da el intercambio.

## Código

`extra 02/generate.py` usa `goloso`, `optimo`, `es_emparejamiento`, `familia` y `es_matroide` del capítulo. Enumera los multigrafos con a lo sumo 3 aristas, los agrupa por isomorfismo con una forma canónica (la menor lista de aristas bajo permutaciones de vértices) y comprueba (I3) en cada clase. También verifica la proposición del comentario. La salida queda en `salida.txt`.

**`fig1_camino_de_tres.png` (El grafo con menos aristas).** El camino de 3 aristas con $A = \{bc\}$ en rojo y $B = \{ab, cd\}$ en azul. Cada arista de $B$ toca un extremo de la de $A$.

**`fig2_grafos_de_tres_aristas.png` (unicidad con 3 aristas).** Los 5 grafos simples de 3 aristas sin vértices aislados. En verde los que forman un matroide y en rojo el único que no, el camino $P_4$.

**`fig3_goloso_falla.png` (consecuencia).** El goloso sobre el $P_4$ con pesos 2, 3, 2: toma la arista del medio (peso 3) y se bloquea, mientras que el óptimo, $ab + cd$, pesa 4.
