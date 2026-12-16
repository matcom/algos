# Ejercicio 7: Un goloso para el conjunto independiente en árboles

> **Enunciado:** Para el conjunto independiente de peso máximo en un árbol se propone el goloso "toma el vértice de mayor peso, borra a sus vecinos y repite". (a) En un camino de tres vértices, encuentra $A$ y $B$ donde falla (I3), construye los pesos del Teorema 2 y compara con la recurrencia. (b) Construye una familia de árboles donde el goloso obtiene una fracción del óptimo tan chica como se quiera. (c) Las estrellas no atraparon el error plantado del capítulo 11. ¿Atrapan a este goloso? ¿Por qué la respuesta es distinta?


## 1. Enunciado preciso del problema

**Qué es la entrada.** Un árbol con pesos positivos en los vértices.

**Qué es la salida.** Un conjunto de vértices sin dos vecinos, de peso máximo.

La referencia exacta es la programación dinámica del capítulo 11, §3:

$$\text{tom}(v) = w(v) + \sum_{c} \text{no}(c), \qquad \text{no}(v) = \sum_{c} \max\bigl(\text{tom}(c), \text{no}(c)\bigr).$$

## 2. Observación clave

El goloso compara el peso de un vértice con el de **cada** vecino por separado. Lo que tendría que comparar es con la **suma** de lo que deja de poder tomar.

## 3. Procedimiento

### (a) El camino $a - b - c$

Los conjuntos independientes forman un sistema de independencia. Sean $A = \{b\}$ y $B = \{a, c\}$. Se tiene $|A| < |B|$, pero $b$ es vecino de $a$ y de $c$, así que ni $A \cup \{a\}$ ni $A \cup \{c\}$ son independientes. Falla (I3).

Pesos del Teorema 2, con $|A| = 1$: $w(b) = 3$, $w(a) = w(c) = 2$.

**Goloso:** toma $b$, borra $a$ y $c$. Peso 3.

**Recurrencia**, con raíz en $b$: en las hojas $\text{tom} = 2$ y $\text{no} = 0$;

$$\text{tom}(b) = 3 + 0 + 0 = 3, \qquad \text{no}(b) = 2 + 2 = 4.$$

El óptimo es $\max(3, 4) = 4$, con $\{a, c\}$.

### (b) Una familia con fracción arbitrariamente chica

Tomo la estrella $E_k$: un centro de peso 2 y $k \ge 3$ hojas de peso 1.

El goloso toma el centro, que es el más pesado, y borra todas las hojas: obtiene 2. El óptimo son las hojas, con peso $k$. Entonces

$$\frac{\text{goloso}}{\text{óptimo}} = \frac{2}{k} \xrightarrow[k \to \infty]{} 0.$$

Para una fracción menor que $\varepsilon$ basta $k > 2/\varepsilon$. No hay ningún factor de aproximación constante.

### (c) Las estrellas sí atrapan al goloso

Repetí las baterías del capítulo 11 (100 árboles de hasta 10 vértices cada una), comparando el goloso con la programación dinámica. Los empates de peso se rompen por el índice menor, y en las estrellas el centro es el vértice 0.

| forma | pesos unitarios | pesos al azar (1 a 9) |
|---|---|---|
| al azar | 26 | 25 |
| camino | 0 | 16 |
| estrella | 86 | 27 |
| altura 2 | 23 | 27 |

(La tabla cuenta fallos de 100.)

El número de fallos en las estrellas con pesos unitarios depende del desempate: con todos los pesos iguales, el goloso se equivoca cuando empieza por el centro. Con los pesos de (b) falla sin que haga falta ningún empate.

**Por qué el resultado es distinto.** En una estrella solo hay dos candidatos a óptimo: el centro solo, o todas las hojas.

- El error plantado del capítulo 11 calcula $\text{tom}(\text{centro}) = w(\text{centro})$ y $\text{no}(\text{centro}) = \sum \text{tom}(\text{hoja})$. Son justamente los dos candidatos, y toma el mayor. En una estrella una hoja no tiene hijos, así que prohibir que el hijo quede libre no cambia nada.
- El goloso nunca calcula la suma de las hojas. Decide comparando el centro con una hoja a la vez, y basta $\max_h w(h) < w(\text{centro}) < \sum_h w(h)$ para que se equivoque.

## Interpretación

Cada variante tiene sus propias entradas que la delatan. La estrella no sirve para el error de la recurrencia, porque ese error necesita profundidad (dejar fuera un vértice y también su hijo). Contra el goloso es la mejor prueba posible, porque su error está en no sumar. Una batería de pruebas hay que diseñarla mirando qué hipótesis podría violar el algoritmo concreto.
