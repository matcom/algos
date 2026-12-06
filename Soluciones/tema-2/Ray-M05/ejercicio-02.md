# Ejercicio 2. Dos golosos para el árbol binario de búsqueda óptimo

> **Enunciado.** [entrada que rompe] (capítulos 9 y 12) Para el árbol binario de búsqueda óptimo del capítulo 12, §2, se proponen dos golosos que eligen la raíz y siguen por recursión en cada lado: (i) la clave más buscada; (ii) la clave que deja más liviano el más pesado de sus dos subárboles. (a) Para cada regla, encuentra frecuencias distintas entre sí, y sin empates en la regla (ii), donde no da el óptimo, y calcula los dos costos con la recurrencia de la §2. (b) Intenta para la regla (i) un argumento de intercambio como el del capítulo 9, §5: intercambiar en un árbol óptimo la raíz con la clave más buscada. ¿Qué paso no se puede escribir?

## Respuesta

- **(a)** Regla (i): frecuencias $(2, 3, 4)$ dan costo $16$ con el goloso y $15$ óptimo. Regla (ii): frecuencias $(4, 2, 5)$ dan $20$ con el goloso y $19$ óptimo.
- **(b)** El paso que no se puede escribir es el de dejar la clave más buscada en la raíz sin que el costo suba: la operación que conserva el orden es la rotación, y la rotación hunde subárboles enteros, cuyo peso no se compara con $f_m$.

### Justificación

Con claves $1, \dots, n$, frecuencias $f_1, \dots, f_n$ y $w(i,j) = f_{i+1} + \dots + f_j$, la recurrencia de la §2 es $c(i,i) = 0$ y

$$
c(i,j) = w(i,j) + \min_{i<k\le j}\,[\,c(i,k-1) + c(k,j)\,].
$$

El costo de un árbol es $\sum_k f_k \cdot (\text{profundidad}_k + 1)$.

**Regla (i), $f = (2, 3, 4)$.** Los valores de la tabla son $c(0,1)=2$, $c(1,2)=3$, $c(2,3)=4$, $c(0,2) = 5 + \min(3, 2) = 7$, $c(1,3) = 7 + \min(4, 3) = 10$. Para el total, $w(0,3) = 9$ y

$$
c(0,3) = 9 + \min\{\underbrace{0 + 10}_{k=1},\ \underbrace{2 + 4}_{k=2},\ \underbrace{7 + 0}_{k=3}\} = 9 + 6 = 15,
$$

con raíz óptima $k=2$. El goloso toma la clave $3$ (la más buscada), que es el caso $k=3$: $9 + 7 = 16$. En el subárbol $\{1, 2\}$ la regla toma la clave $2$, y eso coincide con $c(0,2)=7$, así que $16$ es exactamente el costo del árbol del goloso.

**Regla (ii), $f = (4, 2, 5)$.** Para cada raíz, el peso del subárbol más pesado es $\max(0, 7) = 7$ para la clave $1$, $\max(4, 5) = 5$ para la clave $2$ y $\max(6, 0) = 6$ para la clave $3$. El mínimo es único y es la clave $2$, el caso $k = 2$. Las tablas son $c(0,1)=4$, $c(1,2)=2$, $c(2,3)=5$, $c(0,2) = 6 + \min(2, 4) = 8$, $c(1,3) = 7 + \min(5, 2) = 9$, y con $w(0,3) = 11$:

$$
c(0,3) = 11 + \min\{\underbrace{0 + 9}_{k=1},\ \underbrace{4 + 5}_{k=2},\ \underbrace{8 + 0}_{k=3}\} = 11 + 8 = 19 .
$$

El goloso, con $k=2$, cuesta $11 + 9 = 20$. Los subproblemas son de una sola clave, donde no hay empates. El óptimo tiene raíz $3$.

**(b)** Sea $T$ un árbol óptimo con raíz $r$ y sea $m$ la clave más buscada, $m \ne r$. Hay que construir un árbol con raíz $m$ que no cueste más. En el capítulo 9 se intercambian dos tareas adyacentes y solo cambian esas dos. Aquí no se pueden intercambiar $r$ y $m$ de lugar, porque el árbol dejaría de respetar el orden de las claves. Lo único que conserva el orden y sube $m$ es una rotación, y cada rotación de $m$ sobre su padre $p$ cambia el costo en

$$
+\,f_p + w(\text{otro subárbol de } p) - f_m - w(\text{subárbol exterior de } m),
$$

porque $p$ y todo lo que cuelga de él baja un nivel, y $m$ y lo suyo sube uno. El paso que habría que escribir es que esa suma no es positiva, y solo se sabe $f_m \ge f_p$, que compara una clave con otra clave y no con un subárbol. Con $f = (2, 3, 4)$, el óptimo tiene raíz $2$ y $m = 3$ es su hijo. La rotación baja la clave $2$ y la clave $1$ (que cuelga de ella) y sube solo la clave $3$: el costo cambia en $(3 + 2) - 4 = +1$, de $15$ a $16$. La rotación no mejora el árbol, y por eso no hay argumento de intercambio.
