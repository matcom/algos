# Pregunta 2: 

[demostración] Demuestra que la cota fraccionaria de un hijo nunca supera la de su padre. Demuestra también que si en un nodo la solución fraccionaria del goloso no parte ningún objeto, ese nodo no necesita abrirse: su cota es el valor de una solución 0-1 que se puede leer directamente.

---

## Modelo

**Convenciones.** Como en la §3, los objetos ya están ordenados por densidad,

$$\frac{v_0}{p_0} \ge \frac{v_1}{p_1} \ge \cdots \ge \frac{v_{n-1}}{p_{n-1}}, \qquad p_j > 0,$$

y un nodo del árbol es una terna $(i, \text{cap}, g)$: los objetos $0, \dots, i-1$ ya están decididos, queda la capacidad $\text{cap}$ y lo ganado es $g$. Sus hijos son "tomar $i$", $(i+1, \text{cap} - p_i, g + v_i)$, que existe solo si $p_i \le \text{cap}$, y "no tomar $i$", $(i+1, \text{cap}, g)$.

Para $i \le n$ y $\text{cap} \ge 0$, sea $F(i, \text{cap})$ el óptimo de la mochila fraccionaria con los objetos $i, \dots, n-1$:

$$F(i, \text{cap}) = \max \Bigl\{ \sum_{j \ge i} v_j x_j \;:\; \sum_{j \ge i} p_j x_j \le \text{cap},\ x_j \in [0, 1] \Bigr\},$$

con $F(n, \text{cap}) = 0$. La cota del nodo es $c = g + \text{cota}(i, \text{cap})$. Los objetos $i, \dots, n-1$ siguen ordenados por densidad, así que el **lema 2** del capítulo (el goloso con un objeto partido es óptimo para la mochila fraccionaria ordenada) da

$$\text{cota}(i, \text{cap}) = F(i, \text{cap}). \tag{1}$$

En una hoja ($i = n$) el código toma $c = g$, que coincide con $g + F(n, \text{cap})$.

## La cota de un hijo nunca supera la de su padre

**Idea.** La cota de un hijo es el valor de una solución fraccionaria del padre con $x_i$ fijado en 1 o en 0. Fijar una variable solo puede empeorar el óptimo, nunca mejorarlo.

**Teorema A.** Si $(i, \text{cap}, g)$ es un nodo interno con cota $c$ y $c'$ es la cota de cualquiera de sus hijos, entonces $c' \le c$.

**Demostración.** Por (1), $c = g + F(i, \text{cap})$. Hay dos hijos posibles.

1. *Hijo "tomar $i$"* (existe solo si $p_i \le \text{cap}$). Su cota es $c' = g + v_i + F(i+1, \text{cap} - p_i)$, por (1), o $c' = g + v_i$ si $i + 1 = n$, lo que equivale a tomar $F(n, \cdot) = 0$. Sea $y$ una solución óptima del problema fraccionario $(i+1, \text{cap} - p_i)$, que existe porque se maximiza una función lineal sobre un conjunto compacto y no vacío ($y = 0$ es factible). Defino $x_i = 1$ y $x_j = y_j$ para $j > i$. Entonces

   $$\sum_{j \ge i} p_j x_j = p_i + \sum_{j > i} p_j y_j \le p_i + (\text{cap} - p_i) = \text{cap},$$

   y $x_j \in [0, 1]$, así que $x$ es factible para $(i, \text{cap})$. Su valor es $v_i + F(i+1, \text{cap} - p_i)$, de modo que $v_i + F(i+1, \text{cap} - p_i) \le F(i, \text{cap})$. Sumando $g$, $c' \le c$.

2. *Hijo "no tomar $i$"*. Su cota es $c' = g + F(i+1, \text{cap})$. Sea $y$ óptima para $(i+1, \text{cap})$. Con $x_i = 0$ y $x_j = y_j$ para $j > i$, $x$ es factible para $(i, \text{cap})$, con el mismo peso que $y$ y el mismo valor $F(i+1, \text{cap})$. Luego $F(i+1, \text{cap}) \le F(i, \text{cap})$ y $c' \le c$.

En los dos casos $c' \le c$. $\blacksquare$

**Dónde se usa el orden.** El único paso que usa la hipótesis de orden es (1): la demostración compara óptimos fraccionarios, y el código calcula el goloso. Sin ordenar, la cota de la §5 ya no es $F$, y la monotonía falla. Con pesos $(5, 5, 1)$, valores $(2, 1, 8)$ y $W = 5$, el nodo "no tomar $o_1$" tiene cota 1, porque el goloso sin ordenar mete $o_2$, que llena la mochila, y se detiene. Su hijo "no tomar $o_2$" tiene cota 8, porque ahora entra $o_3$. Es el mismo ejemplo con el que la §5 muestra la respuesta equivocada.

**Consecuencia.** A lo largo de cualquier camino de la raíz a una hoja la cota no crece, y $\text{mejor}$ nunca baja. Si un nodo cumple $c \le \text{mejor}$, también lo cumplirían todos sus descendientes. En el ejercicio 1, el camino del óptimo tiene las cotas $39, 39, 39, 39, 38.6, 38$.

## Si el goloso no parte ningún objeto, el nodo no se abre

**Qué significa "no partir".** El goloso de $\text{cota}(i, \text{cap})$ mete enteros los objetos $i, i+1, \dots$ mientras caben, y se detiene en el primero que no cabe, $j$, del que toma la fracción $\text{cap}_j / p_j$, donde $\text{cap}_j$ es lo que queda en ese momento. Como $\text{cap}_j < p_j$, esa fracción está en $[0, 1)$. El goloso **no parte ningún objeto** si:

- (a) caben todos, es decir, $\sum_{j \ge i} p_j \le \text{cap}$, o
- (b) se detiene en un $j$ con $\text{cap}_j = 0$, y la fracción es 0.

En ambos casos, sea $S$ el conjunto de objetos que el goloso metió enteros ($S = \{i, \dots, n-1\}$ en (a), y $S = \{i, \dots, j-1\}$ en (b)). Sea $D$ el conjunto de objetos tomados en el camino de la raíz al nodo, con $\sum_{D} p = W - \text{cap}$ y $\sum_{D} v = g$.

**Teorema B.** Si en el nodo $(i, \text{cap}, g)$ el goloso no parte ningún objeto, entonces:

1. $D \cup S$ es una solución 0-1 factible de valor exactamente $c$, y
2. ninguna solución 0-1 del subárbol del nodo vale más que $c$.

Por tanto basta hacer $\text{mejor} \leftarrow \max(\text{mejor}, c)$ (y guardar $D \cup S$) y cerrar el nodo sin abrir a sus hijos. La respuesta del algoritmo no cambia.

**Demostración.**

1. *Factibilidad y valor.* $D$ y $S$ son disjuntos, porque $S \subseteq \{i, \dots, n-1\}$ y $D \subseteq \{0, \dots, i-1\}$. El goloso solo mete un objeto si cabe en lo que queda, así que $\sum_S p \le \text{cap}$, y

   $$\sum_{D \cup S} p = (W - \text{cap}) + \sum_S p \le W.$$

   En los dos casos el término fraccionario del goloso vale 0: en (a) no hay objeto partido, y en (b) es $v_j \cdot 0 / p_j = 0$. Luego $\text{cota}(i, \text{cap}) = \sum_S v$, y el valor de $D \cup S$ es $g + \sum_S v = c$.
2. *Nada mejor en el subárbol.* Una hoja del subárbol corresponde a una solución $D \cup T$ con $T \subseteq \{i, \dots, n-1\}$ y $\sum_T p \le \text{cap}$. El vector indicador de $T$ es factible en el problema fraccionario $(i, \text{cap})$ (es el lema 1 del capítulo: el óptimo fraccionario acota al 0-1), así que $\sum_T v \le F(i, \text{cap}) = \text{cota}(i, \text{cap})$, por (1). El valor de la hoja es $g + \sum_T v \le c$.
3. *El algoritmo sigue siendo correcto.* Como en el teorema 3 del capítulo, basta ver que ningún nodo que se deja sin abrir esconde una solución mejor que el $\text{mejor}$ final. Un nodo cerrado por esta regla deja $\text{mejor} \ge c$, y por el punto 2 su subárbol no contiene nada que supere a $c$. Los nodos que se podan por $c \le \text{mejor}$ siguen igual que antes. Luego el $\text{mejor}$ final sigue siendo el óptimo. $\blacksquare$

**Casos borde.** Si $\text{cap} = 0$, el goloso se detiene en el primer objeto con fracción 0, $S = \varnothing$ y $c = g$: el nodo se cierra con su propio valor. Si $i = n$ (hoja), $S = \varnothing$ y $c = g$, que es lo que el código ya hace. La hipótesis $p_j > 0$ se usa en (b): con capacidad 0 no cabe ningún objeto posterior al $j$, así que leer $S$ no deja nada fuera.

**En el código.** La regla cabe en una línea, justo antes de la prueba de poda: si el goloso no partió nada, se hace $\text{mejor} = \max(\text{mejor}, c)$. Entonces $c \le \text{mejor}$ y el nodo se poda solo.

**Ejemplo.** Con pesos $(3, 4, 5)$, valores $(9, 8, 5)$ y $W = 7$, que ya están ordenados (densidades 3, 2 y 1), el goloso de la raíz mete $o_1$ (queda 4) y $o_2$ (queda 0), y se detiene en $o_3$ con fracción 0. La cota es $17$, y $\{o_1, o_2\}$ vale 17. Con la regla, `mochila_bb` termina en la raíz (1 nodo). Sin ella, visita 5.

## Comprobación con código

`extra 02/generate.py` recorre sin poda el árbol completo de 2000 instancias al azar ($n \le 10$) y compara la cota de cada hijo con la de su padre:

- con los objetos ordenados por densidad, ninguna de las 435 982 aristas tiene un hijo con cota mayor que la del padre;
- sin ordenar (la cota de la §5), 22 817 de las 423 314 aristas, en 1392 instancias, tienen un hijo con cota mayor.

Con la regla de cierre, las 2000 respuestas coinciden con la fuerza bruta, ninguna instancia visita más nodos que sin la regla, y el total de nodos baja de 21 228 a 18 048, con 2535 nodos cerrados por la regla. La comprobación respalda las demostraciones, pero no las sustituye.

**Conclusión.** Con los objetos ordenados por densidad, la cota de un hijo es el óptimo fraccionario del padre con $x_i$ fijado, y por eso nunca lo supera. Sin el orden la propiedad se pierde. Cuando el goloso no parte ningún objeto, su solución es entera y alcanza la cota, que ya es el mejor valor del subárbol: se anota y el nodo se cierra.

## Código

**`fig1_cota_hijo_padre.png` (la cota de un hijo nunca supera la de su padre).** Cada punto es una arista padre → hijo de los árboles completos de las 2000 instancias. A la izquierda, con los objetos ordenados, todos quedan sobre o por debajo de la diagonal gris. A la derecha, sin ordenar, los puntos negros son los hijos que superan a su padre.

**`fig2_regla_cierre.png` (si el goloso no parte ningún objeto).** Promedio de nodos visitados por `mochila_bb` con y sin la regla de cierre, sobre 200 instancias al azar para cada $n$ entre 4 y 20. La regla ahorra entre un 11 % y un 20 % de los nodos, según el $n$.
