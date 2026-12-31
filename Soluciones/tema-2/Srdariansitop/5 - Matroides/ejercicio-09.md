# Pregunta 9: 

**[demostración]** Sea un grafo bipartito con lados $L$ y $R$. Llama independiente a un $X \subseteq L$ si hay un emparejamiento que cubre todos los vértices de $X$. Demuestra que es un matroide, el **transversal**. Pista: dados dos emparejamientos, mira las componentes de su diferencia simétrica.

---

## Modelo

$H$ es un grafo bipartito con lados $L$ y $R$ y aristas $F$, cada una de la forma $lr$ con $l \in L$ y $r \in R$. Un emparejamiento es un conjunto de aristas sin extremos comunes. Un emparejamiento $M$ **cubre** un vértice si alguna arista de $M$ lo toca. La familia es

$$\mathcal I = \{\, X \subseteq L : \text{hay un emparejamiento que cubre todos los vértices de } X \,\}.$$

Los elementos del matroide son los **vértices de $L$**, no las aristas.

**Emparejamientos justos.** Si $M$ cubre $X$, quedándose con la arista de $M$ en cada $x \in X$ se obtiene un emparejamiento $M' \subseteq M$ que cubre $X$ y no toca otros vértices de $L$. Es decir, sus vértices en $L$ son exactamente $X$ y $|M'| = |X|$. Se le llama **emparejamiento justo** para $X$. Todo $X \in \mathcal I$ tiene uno.

## Es un matroide

**Teorema.** $(L, \mathcal I)$ es un matroide.

**Demostración.**

**(I1)** El emparejamiento vacío cubre $\emptyset$.

**(I2)** Si $M$ cubre $Y$ y $X \subseteq Y$, el mismo $M$ cubre $X$.

**(I3)** Sean $X, Y \in \mathcal I$ con $|X| < |Y|$, y sean $M_X$ y $M_Y$ emparejamientos justos para $X$ e $Y$, con $|M_X| = |X| < |Y| = |M_Y|$. Sea $D = M_X \,\triangle\, M_Y$, la diferencia simétrica: las aristas que están en exactamente uno de los dos.

1. **Forma de las componentes.** Cada vértice toca a lo sumo una arista de $M_X$ y a lo sumo una de $M_Y$, así que en $D$ tiene grado a lo sumo 2. Un grafo con grados a lo sumo 2 se descompone en caminos y ciclos. Además, en cada vértice de grado 2 se encuentran una arista de $M_X$ y una de $M_Y$, así que las aristas **alternan** a lo largo de cada camino y cada ciclo. Un ciclo alternante tiene tantas aristas de $M_X$ como de $M_Y$.
2. **Hay un camino con más aristas de $M_Y$.** Las aristas comunes no están en $D$, así que $|M_Y \cap D| - |M_X \cap D| = |M_Y| - |M_X| > 0$. Como la diferencia se reparte entre las componentes y en los ciclos es 0, hay una componente $P$, un camino, con más aristas de $M_Y$ que de $M_X$. Por alternancia, $P$ empieza y termina con aristas de $M_Y$, y tiene una más de $M_Y$ que de $M_X$.
3. **Sus extremos.** $P$ tiene un número impar de aristas y cada arista cambia de lado, así que un extremo $l$ está en $L$ y el otro, $r$, en $R$.
4. **$l \in Y \setminus X$.** La arista de $P$ en $l$ es de $M_Y$, así que $l$ es un vértice de $M_Y$ en $L$, es decir, $l \in Y$. Si fuera $l \in X$, tendría una arista $f \in M_X$. Si $f \in D$, $l$ tendría grado 2 en $D$ y no sería un extremo. Si $f \notin D$, entonces $f \in M_X \cap M_Y$ es la arista de $M_Y$ en $l$, que no puede ser también la arista de $P$ en $l$ (esa está en $D$): $l$ tendría dos aristas de $M_Y$. Las dos opciones son imposibles, así que $l \notin X$.
5. **El nuevo emparejamiento.** Sea $M' = M_X \,\triangle\, P$: se quitan de $M_X$ las aristas de $P$ que son de $M_X$ y se agregan las de $M_Y$. $M'$ es un emparejamiento:
   - en un vértice interior de $P$, se cambia una arista de $M_X$ por una de $M_Y$;
   - en los extremos $l$ y $r$ se agrega una arista, y antes no tenían ninguna de $M_X$. Para $l$ es el paso 4, y para $r$ vale el mismo argumento;
   - los demás vértices no cambian.

   Sus vértices en $L$ son los de $M_X$ más $l$, es decir, $X \cup \{l\}$.

Entonces $M'$ cubre $X \cup \{l\}$, con $l \in Y \setminus X$, y $X \cup \{l\} \in \mathcal I$. $\blacksquare$

**Ejemplo (figuras 1 y 2).** Con $M_X = \{l_1r_1, l_2r_2, l_4r_4, l_5r_5\}$ y $M_Y = \{l_1r_2, l_2r_3, l_3r_1, l_4r_5, l_5r_4\}$, la diferencia simétrica tiene dos componentes:

- el ciclo $l_4\, r_4\, l_5\, r_5$, con 2 aristas de cada emparejamiento;
- el camino $l_3\, r_1\, l_1\, r_2\, l_2\, r_3$, con 3 aristas de $M_Y$ y 2 de $M_X$.

Alternar sobre el camino da $\{l_1r_2, l_2r_3, l_3r_1, l_4r_4, l_5r_5\}$, que cubre $X \cup \{l_3\}$.

**Consecuencia.** Por el Teorema 1, si cada vértice de $L$ tiene un peso, el goloso encuentra el conjunto de vértices emparejables de peso máximo: los recorre por peso decreciente y se queda con cada uno si el conjunto sigue siendo cubrible. Es el problema de asignar tareas (en $L$, con su valor) a trabajadores (en $R$) para maximizar el valor de las tareas asignadas. El oráculo es "¿hay un emparejamiento que cubra este conjunto?", que se puede responder con un algoritmo de emparejamiento máximo.

**Comentario.** Aquí la familia es de **vértices**, no de aristas. En la §10 los emparejamientos, como conjuntos de aristas, necesitan dos matroides. Mirando solo qué vértices de un lado quedan cubiertos, basta con uno.

**Conclusión.** Dados un emparejamiento justo para $X$ y otro más grande para $Y$, su diferencia simétrica se parte en caminos y ciclos alternantes. Como $M_Y$ tiene más aristas, algún camino tiene una arista más de $M_Y$, y alternar sobre él da un emparejamiento que cubre $X$ y además el extremo del camino en $L$, que está en $Y \setminus X$. Ese es el intercambio, y los vértices emparejables de $L$ forman un matroide, el transversal.

## Código

`extra 09/generate.py` usa `goloso`, `optimo`, `familia` y `es_matroide` del capítulo. El oráculo busca por fuerza bruta un emparejamiento justo para $X$. `intercambio` implementa los pasos 1 a 5: arma $M_X \triangle M_Y$, busca la componente con más aristas de $M_Y$ y alterna sobre ella.

Se comprueba con `assert`:
- que en 400 bipartitos al azar, con hasta 5 vértices por lado, la familia es un matroide;
- que en los 15550 pares $X, Y$ con $|X| < |Y|$ de esos grafos, el intercambio devuelve un $l \in Y \setminus X$ y un emparejamiento que cubre exactamente $X \cup \{l\}$;
- que con pesos en $L$ el goloso da el óptimo en 300 instancias.

La salida queda en `salida.txt`.

**`fig1_dos_emparejamientos.png` (el ejemplo).** El grafo del ejemplo con $M_X$ en azul (cubre $X = \{l_1, l_2, l_4, l_5\}$) y $M_Y$ en naranja (cubre $Y = \{l_1, \dots, l_5\}$).

**`fig2_diferencia_simetrica.png` (pasos 1 a 5).** A la izquierda, $M_X \triangle M_Y$: el ciclo de $l_4, l_5$ en trazo fino y el camino con una arista más de $M_Y$ en trazo grueso. A la derecha, el emparejamiento que resulta de alternar sobre el camino (verde), que gana el vértice $l_3$ (morado).

**`fig3_comprobaciones.png` (comprobación).** La tabla de comprobaciones del script. Respalda la demostración, pero no la sustituye.
