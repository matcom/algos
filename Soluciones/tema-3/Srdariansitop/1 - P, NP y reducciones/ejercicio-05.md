# Pregunta 5: 

Un compañero quiere demostrar que el problema de 2-coloración es NP-completo, y escribe una reducción de 2-coloración a SAT. Supón, como demuestra el capítulo 17, que SAT es NP-completo, y que su reducción es correcta. ¿Qué demostró y qué no? Después, escribe una reducción de 2-coloración a CLIQUE que funcione y que no use ninguna propiedad de los cliques, y explica qué dice su existencia sobre las reducciones "hacia" un problema difícil.

---

**Los problemas.** 2-COLORACIÓN: dado $G$, ¿se pueden colorear sus vértices con dos colores sin que ninguna arista una dos del mismo color? CLIQUE: dado $(G, k)$, ¿tiene $G$ un clique de tamaño $\ge k$? Una reducción $A \le_p B$ es una $f$ polinomial con $x \in A \iff f(x) \in B$ (capítulo 16, §5).

## Qué demostró el compañero, y qué no

**La reducción.** Una variable $x_v$ por vértice ($x_v$ verdadera es el color 1), y por cada arista $uv$ las cláusulas $(x_u \lor x_v)$ y $(\lnot x_u \lor \lnot x_v)$, que juntas dicen $x_u \ne x_v$. Una asignación que satisface la fórmula es exactamente una 2-coloración. Por ejemplo, el triángulo da 6 cláusulas, y la fórmula no es satisfacible.

**Qué demostró: 2-COLORACIÓN $\in$ NP.** El Lema 1 del capítulo vale también con NP: si $A \le_p B$ y $B \in$ NP, entonces $A \in$ NP. El verificador de $A$ recibe $x$ y un certificado $y$, calcula $f(x)$ y corre sobre $(f(x), y)$ el verificador de $B$. Su costo es polinomial porque $|f(x)| \le p(|x|)$, y el certificado de $f(x)$ mide un polinomio de $|f(x)|$, que es un polinomio de $|x|$. Como SAT $\in$ NP, la reducción prueba que 2-COLORACIÓN está en NP. Eso ya se sabía sin reducción: la coloración misma es un certificado de $n$ bits, y se comprueba en $O(n + m)$.

**Qué no demostró: que 2-COLORACIÓN sea NP-dura.** La reducción va en la dirección equivocada. $A \le_p B$ dice que $A$ **no es más difícil** que $B$: con un algoritmo para $B$ se resuelve $A$. Para que $A$ sea NP-dura hay que reducir **a** $A$ un problema que ya se sabe NP-duro, SAT $\le_p$ 2-COLORACIÓN, que es lo que pide el Lema 3 y lo que la §7 ("La receta") llama reducir el problema conocido al nuevo. Que SAT sea NP-completo no aporta nada en esta dirección: cualquier problema de NP se reduce a SAT (eso es justamente lo que dice que SAT sea NP-duro), así que reducir a SAT nunca distingue un problema difícil de uno fácil.

**Además, no puede demostrarlo sin probar P = NP.** 2-COLORACIÓN está en P: una BFS desde cada vértice sin color le da color 0, a sus vecinos 1, a los vecinos de estos 0, y así; si una arista une dos vértices del mismo color hay un ciclo impar y el grafo no es 2-coloreable. Cuesta $O(n + m)$. Por el Teorema 2, si 2-COLORACIÓN fuera NP-completa, entonces P = NP.

## Una reducción de 2-coloración a CLIQUE

$$f(G) = \begin{cases} (K_1,\ 1) & \text{si la BFS 2-colorea } G, \\ (K_1,\ 2) & \text{si encuentra una arista en conflicto,} \end{cases}$$

con $K_1$ el grafo de un solo vértice.

**Teorema.** $f$ se calcula en $O(n + m)$, y $G$ es 2-coloreable si y solo si $f(G) \in$ CLIQUE. Así que 2-COLORACIÓN $\le_p$ CLIQUE.

*Demostración.*

1. *$(K_1, 1)$ es "sí":* el único vértice es un clique de tamaño 1. *$(K_1, 2)$ es "no":* un grafo de un vértice no tiene 2 vértices.
2. *Correctitud de la BFS.* Si termina sin conflicto, cada arista une vértices de colores distintos, y la coloración es válida. Si encuentra una arista $uw$ con los dos extremos del mismo color, $u$ y $w$ están en el mismo árbol de BFS a distancias de la misma paridad desde la raíz $s$. Los caminos del árbol de $s$ a $u$ y a $w$, más la arista $uw$, forman un camino cerrado de longitud impar, que contiene un ciclo impar. Un ciclo impar no se 2-colorea: los colores tendrían que alternar a lo largo del ciclo, y con un largo impar el primero y el último vértice, que son vecinos, quedarían iguales.
3. *(⇒)* Si $G$ es 2-coloreable, no tiene ciclos impares, la BFS no encuentra conflicto (paso 2), y $f(G) = (K_1, 1)$, que es "sí" (paso 1).
4. *(⇐)* Si $f(G)$ es "sí", es $(K_1, 1)$ (paso 1), así que la BFS terminó sin conflicto y su coloración es válida (paso 2).
5. *Costo.* La BFS visita cada vértice y mira cada arista dos veces: $O(n + m)$. Escribir la salida cuesta $O(1)$. $\blacksquare$

La reducción no usa **ninguna** propiedad de los cliques. Solo necesita una instancia "sí" y una "no" de CLIQUE, fijas, y resuelve 2-coloración por su cuenta. La misma construcción funciona con cualquier problema destino que tenga al menos una instancia "sí" y una "no".

## Qué dicen las reducciones "hacia" un problema difícil

**Proposición.** Si $A \in$ P y $B$ tiene una instancia "sí" $y_1$ y una "no" $y_0$, entonces $A \le_p B$.

*Demostración.* $f(x)$ corre el algoritmo polinomial de $A$ y devuelve $y_1$ si acepta y $y_0$ si rechaza. Es polinomial, porque $y_0$ y $y_1$ son constantes, y $x \in A \iff f(x) = y_1 \iff f(x) \in B$. $\blacksquare$

Así que una reducción $A \le_p B$ con $B$ difícil **no dice nada** sobre la dificultad de $A$: todo problema fácil se reduce a cualquier problema difícil. Lo único que da es una **cota superior**: $A$ no es más difícil que $B$, y si $B$ está en NP (o en P), $A$ también. Las cotas inferiores (que $A$ es difícil) solo salen de reducciones **desde** un problema difícil: si $B$ es NP-duro y $B \le_p A$, entonces $A$ es NP-duro (Lema 3, cuando además $A \in$ NP). Es la Proposición 8 del capítulo vista desde el otro lado: si P = NP, todo problema no trivial sería NP-completo, justamente porque todo se reduciría a todo de esta forma.

**Comprobación.** En los 33 868 grafos etiquetados con $n \le 6$, de los cuales 5 605 son 2-coloreables, el script compara la 2-coloración por fuerza bruta con SAT por fuerza bruta sobre la reducción del compañero, y con CLIQUE por fuerza bruta sobre $f$: ninguna de las dos reducciones falla. En 21 grafos con $n$ hasta 10 000, los pasos de $f$ son a lo sumo 2.150 veces $n + m$.

**Conclusión.** El compañero demostró que 2-coloración está en NP, y no que sea NP-dura: reducir **a** SAT da una cota superior, y para NP-dureza hace falta reducir SAT **a** 2-coloración. Eso no puede hacerlo sin probar P = NP, porque 2-coloración se resuelve en $O(n + m)$ con BFS. La reducción a CLIQUE que resuelve el problema con BFS y devuelve $(K_1, 1)$ o $(K_1, 2)$ es correcta y lineal, y no usa nada de los cliques: muestra que todo problema de P se reduce a cualquier problema no trivial, así que una reducción "hacia" un problema difícil nunca prueba que el origen sea difícil.

## Código

`extra 05/generate.py` implementa la reducción del compañero a SAT, la reducción por BFS a CLIQUE y las fuerzas brutas de 2-coloración, SAT y CLIQUE, y cuenta los pasos de la BFS. La salida está en `salida.txt`. La comprobación respalda las demostraciones, pero no las sustituye.

**`fig1_reduccion_trivial.png` (la reducción a CLIQUE).** $C_6$, que la BFS 2-colorea y $f$ manda a $(K_1, 1)$, y $C_5$, donde la BFS encuentra el conflicto en la arista $23$ (en rojo) y $f$ lo manda a $(K_1, 2)$.

**`fig2_costo.png` (la reducción a CLIQUE, costo).** Los pasos de $f$ contra $n + m$ en escala logarítmica, por debajo de la recta $3(n + m)$.
