# Ejercicio 7. Goloso para conjunto independiente de peso máximo en un árbol

> **Enunciado.** [entrada que rompe] (capítulos 10 y 11) Para el conjunto independiente de peso máximo en un árbol se propone el goloso "toma el vértice de mayor peso, borra a sus vecinos y repite". (a) En un camino de tres vértices, encuentra los conjuntos $A$ y $B$ donde falla (I3), construye los pesos del Teorema 2 del capítulo 10, y compara lo que da el goloso con lo que da la recurrencia del capítulo 11, §3. (b) Construye una familia de árboles donde el goloso obtenga una fracción del óptimo tan chica como se quiera. (c) Las estrellas no atraparon el error plantado del capítulo 11, §5. ¿Atrapan a este goloso? ¿Por qué la respuesta es distinta?

## Respuesta

- **(a)** En el camino $u - v - w$, $A = \{v\}$ y $B = \{u, w\}$. Con pesos $w_v = 3$, $w_u = w_w = 2$, el goloso da $3$ y la recurrencia da $4$.
- **(b)** Una estrella con centro de peso $2$ y $k$ hojas de peso $1$: el goloso da $2$, el óptimo $k$, y $2/k \to 0$.
- **(c)** Sí, las estrellas lo atrapan: el error está en la primera decisión, y una estrella tiene solo esa decisión.

### Justificación

**(a)** Los conjuntos independientes del camino forman un sistema de independencia. $A = \{v\}$ y $B = \{u, w\}$ son independientes y $|A| < |B|$, pero $u$ y $w$ son vecinos de $v$, así que $A \cup \{u\}$ y $A \cup \{w\}$ no son independientes: falla (I3). Los pesos del Teorema 2 dan más peso a los elementos de $A$ y menos a los de $B \setminus A$: $w_v = 3$, $w_u = w_w = 2$.

El goloso toma $v$ (el de mayor peso), borra $u$ y $w$ y termina con peso $3$. La recurrencia del §3, con raíz $v$ e hijos $u$ y $w$ (hojas, con $\mathrm{tom} = 2$ y $\mathrm{no} = 0$):

$$
\mathrm{tom}(v) = 3 + 0 + 0 = 3, \qquad \mathrm{no}(v) = \max(2, 0) + \max(2, 0) = 4,
$$

y la respuesta es $\max(3, 4) = 4$, con el conjunto $\{u, w\}$. El goloso falla: $3 < 4$.

**(b)** Para $k \ge 3$ sea la estrella con centro $c$ de peso $2$ y $k$ hojas de peso $1$. El mayor peso es el de $c$, único, así que el goloso lo toma y borra todas las hojas: peso $2$. El conjunto de todas las hojas es independiente y pesa $k$. La fracción es $2/k$, y para cualquier $\varepsilon > 0$ basta $k > 2/\varepsilon$.

**(c)** Las estrellas atrapan a este goloso: ya con $k = 3$ el goloso da $2$ y el óptimo es $3$. El error plantado del §5 sustituye $\mathrm{no}(v) = \sum \max(\mathrm{tom}(c), \mathrm{no}(c))$ por $\sum \mathrm{tom}(c)$, es decir, obliga a los hijos a estar dentro cuando $v$ está fuera. En una estrella los hijos son hojas, con $\mathrm{no} = 0 \le \mathrm{tom}$, así que $\max(\mathrm{tom}, \mathrm{no}) = \mathrm{tom}$ y la variante coincide con la recurrencia correcta. El error solo aparece cuando un hijo es mejor excluido que incluido, y eso exige nietos. El goloso es distinto: su error es la decisión de la primera elección, que compara un vértice con la suma de sus vecinos. Esa decisión es exactamente la única que hay en una estrella.
