# Pregunta 4: 

**[demostración]** Sea $(E, \mathcal I)$ un matroide. Llama $\mathcal I^*$ a la familia de los $X \subseteq E$ tales que $E \setminus X$ contiene una base. Demuestra que $(E, \mathcal I^*)$ es un matroide, el **dual**. ¿Qué son las bases del dual de un matroide gráfico de un grafo conexo?

---

## Modelo y hechos previos

$(E, \mathcal I)$ es un matroide y $\mathcal B$ es su familia de bases. Del ejercicio 3 se usan dos hechos:

- **(H1)** Todas las bases tienen el mismo tamaño $r$, el rango.
- **(H2)** Para todo $Y \subseteq E$, todos los independientes maximales contenidos en $Y$ tienen el mismo tamaño.

Y dos consecuencias inmediatas:

- **(H3)** Todo independiente está contenido en una base: se le agregan elementos mientras se pueda. Por eso, un conjunto es independiente si y solo si está contenido en alguna base.
- **(H4)** Un independiente de tamaño $r$ es una base. Si se le pudiera agregar un elemento, por (H3) estaría contenido en una base de tamaño al menos $r + 1$, lo que contradice (H1).

La familia del enunciado es

$$\mathcal I^* = \{\, X \subseteq E : \text{existe } B \in \mathcal B \text{ con } B \subseteq E \setminus X \,\}.$$

## El dual es un matroide

**Teorema.** $(E, \mathcal I^*)$ es un matroide.

**Demostración.**

**(I1)** Existe al menos una base: se agranda $\emptyset$ mientras se pueda. Esa base está contenida en $E = E \setminus \emptyset$, así que $\emptyset \in \mathcal I^*$.

**(I2)** Si $X \subseteq Y$ e $Y \in \mathcal I^*$, hay una base $B \subseteq E \setminus Y \subseteq E \setminus X$, así que $X \in \mathcal I^*$.

**(I3)** Sean $A, B \in \mathcal I^*$ con $|A| < |B|$. Hay que encontrar $e \in B \setminus A$ tal que $E \setminus (A \cup \{e\})$ contenga una base.

1. Como $B \in \mathcal I^*$, hay una base $B_0$ con $B_0 \cap B = \emptyset$.
2. El conjunto $B_0 \setminus A$ es independiente (por herencia) y está contenido en $E \setminus A$. Se agranda con elementos de $E \setminus A$ mientras siga siendo independiente, y se obtiene un independiente maximal $B''$ en $E \setminus A$ con $B_0 \setminus A \subseteq B''$.
3. **$B''$ es una base.** Como $A \in \mathcal I^*$, hay una base $B_A \subseteq E \setminus A$. Una base es maximal en todo $E$, así que también es maximal dentro de $E \setminus A$. Por (H2), $|B''| = |B_A| = r$, y por (H4), $B''$ es una base. Además $B'' \subseteq E \setminus A$.
4. **Caso a: algún $e \in B \setminus A$ no está en $B''$.** Entonces $B'' \subseteq E \setminus (A \cup \{e\})$, así que $A \cup \{e\} \in \mathcal I^*$, que es lo que buscábamos.
5. **Caso b: $B \setminus A \subseteq B''$. Es imposible.** En ese caso $B''$ contiene a $B_0 \setminus A$ y a $B \setminus A$, que son disjuntos porque $B_0 \cap B = \emptyset$. Entonces
   $$r = |B''| \;\ge\; |B_0 \setminus A| + |B \setminus A| \;=\; r - |B_0 \cap A| + |B \setminus A|.$$
   Como $B_0$ no corta a $B$, se tiene $B_0 \cap A \subseteq A \setminus B$, así que $|B_0 \cap A| \le |A \setminus B|$, y resulta $|B \setminus A| \le |A \setminus B|$. Pero $|B \setminus A| = |B| - |A \cap B| > |A| - |A \cap B| = |A \setminus B|$, porque $|B| > |A|$. Es una contradicción.

Siempre se está en el caso a, y (I3) vale. $\blacksquare$

**Dónde se usan las hipótesis.** El paso 3 necesita (H2), es decir, que $(E, \mathcal I)$ sea un matroide. El paso 5 cuenta usando que todas las bases miden $r$. El script comprueba que la hipótesis no es decorativa: de los 99 sistemas de independencia sobre 4 elementos que no son matroides, en los 99 la familia $\mathcal I^*$ (con "base" entendida como independiente maximal) deja de ser un matroide.

**Más propiedades.**

- **Las bases del dual son los complementos de las bases:** $\mathcal B^* = \{E \setminus B : B \in \mathcal B\}$. Si $B$ es una base, $E \setminus B \in \mathcal I^*$. Si $Y \supsetneq E \setminus B$, entonces $E \setminus Y \subsetneq B$ tiene menos de $r$ elementos y no contiene ninguna base, así que $Y \notin \mathcal I^*$ y $E \setminus B$ es maximal. Al revés, si $X \in \mathcal I^*$ es maximal y $B \subseteq E \setminus X$ es una base, entonces $X \subseteq E \setminus B \in \mathcal I^*$, y por maximalidad $X = E \setminus B$.
- **El rango del dual es $r^* = |E| - r$.**
- **El dual del dual es el original.** $X \in (\mathcal I^*)^*$ si y solo si $E \setminus X$ contiene una base del dual $E \setminus B$, si y solo si $X \subseteq B$ para alguna base $B$, si y solo si $X \in \mathcal I$, por (H3).

## Las bases del dual de un matroide gráfico de un grafo conexo

Sea $G = (V, E)$ conexo, con $n$ vértices y $m$ aristas. En su matroide gráfico, las bases son los **árboles generadores** (§7), de $n - 1$ aristas. Por lo anterior:

- **Las bases del dual son los complementos de los árboles generadores** (a veces llamados *coárboles*). Cada una tiene $m - n + 1$ aristas, que es el número de ciclos independientes del grafo.
- **Los independientes del dual** son los conjuntos de aristas $X$ tales que $E \setminus X$ contiene un árbol generador, es decir, **los conjuntos que se pueden quitar sin desconectar el grafo**: $(V, E \setminus X)$ contiene un árbol generador si y solo si es conexo.
- Así, una base del dual es un conjunto **maximal** de aristas que se puede quitar sin desconectar el grafo. Lo que queda es justamente un árbol.
- **Los conjuntos dependientes minimales del dual** (sus *circuitos*) son los conjuntos minimales de aristas cuya eliminación desconecta el grafo: los **cortes minimales**. En el matroide gráfico, los circuitos son los ciclos. Al dualizar, los ciclos y los cortes intercambian sus papeles.

**Ejemplo: el diamante.** Tiene $n = 4$ y $m = 5$, y 8 árboles generadores de 3 aristas. Las bases del dual son sus 8 complementos, de $5 - 4 + 1 = 2$ aristas cada uno: todos los pares de aristas **salvo** $\{ab, bc\}$ y $\{cd, da\}$. Esos dos pares son justamente los que, al quitarlos, aíslan el vértice $b$ o el vértice $d$. Son los dos cortes de tamaño 2.

**Comentario sobre grafos planos.** El diamante es plano, con tres caras: $F_1 = abc$, $F_2 = acd$ y la exterior $F_0$. Su grafo dual plano tiene un vértice por cara y una arista por cada arista del diamante, que une las dos caras a sus lados. El script comprueba que, en este ejemplo, los complementos de los árboles generadores del diamante son exactamente los árboles generadores del dual plano. Es decir, el dual del matroide gráfico del diamante es el matroide gráfico de su dual plano. Aquí solo lo comprobamos en este ejemplo.

**Conclusión.** Si una base $B_0$ evita a $B$, se agranda $B_0 \setminus A$ hasta una base dentro de $E \setminus A$. Esa base no puede contener todo $B \setminus A$ porque mediría más que $r$, y cualquier $e \in B \setminus A$ que quede afuera sirve para el intercambio. Las bases del dual son los complementos de las bases. En el matroide gráfico de un grafo conexo, son los complementos de los árboles generadores: los conjuntos maximales de aristas que se pueden quitar sin desconectar el grafo.

## Código

`extra 04/generate.py` calcula el dual de una familia por fuerza bruta y comprueba con `assert`, en los 68 matroides sobre 4 elementos y en 300 matroides gráficos de grafos conexos al azar (con aristas paralelas):

- que $\mathcal I^*$ es un matroide;
- que sus bases son los complementos de las bases;
- que $r^* = |E| - r$;
- que $(\mathcal I^*)^* = \mathcal I$;
- y, en los gráficos, que $X \in \mathcal I^*$ si y solo si $G - X$ es conexo.

También compara el diamante con su dual plano. La salida queda en `salida.txt`.

**`fig1_arboles_y_complementos.png` (las bases del dual de un matroide gráfico).** Los 8 árboles generadores del diamante en azul, cada uno con su complemento en rojo, que es una base del dual.

**`fig2_dual_plano.png` (comentario sobre grafos planos).** El diamante y su dual plano en verde, con un vértice por cara. El complemento rojo del árbol azul corresponde, arista por arista, al árbol del dual dibujado en verde grueso.

**`fig3_comprobaciones.png` (comprobación).** La tabla de comprobaciones hechas por el script y sus resultados. Respalda la demostración, pero no la sustituye.
