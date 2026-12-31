# Ejercicio 7. El goloso por peso para conjuntos independientes en árboles

> **[entrada que rompe]** (capítulos 10 y 11) Para el conjunto independiente de peso
> máximo en un árbol se propone el goloso "toma el vértice de mayor peso, borra a sus
> vecinos y repite". (a) En un camino de tres vértices, encuentra los conjuntos $A$ y
> $B$ donde falla (I3), construye los pesos del Teorema 2 del capítulo 10, y compara
> lo que da el goloso con lo que da la recurrencia del capítulo 11, §3. (b) Construye
> una familia de árboles donde el goloso obtiene una fracción del óptimo tan chica como
> se quiera. (c) Las estrellas no atraparon el error plantado del capítulo 11, §5.
> ¿Atrapan a este goloso? ¿Por qué la respuesta es distinta?

## Resumen

En un camino de tres vértices, el centro impide el intercambio con el conjunto
de los dos extremos. Los pesos del Teorema 2 dan $3$ al goloso y $4$ al óptimo.
En una estrella con $k$ hojas, extender estos pesos reduce la razón a $3/(2k)$.
La variante de programación dinámica del capítulo 11 conserva en una estrella
las dos alternativas que hace falta comparar, mientras que el goloso puede
descartar todas las hojas al elegir el centro.

[Capítulo 10. Matroides](../../../Lectures/2026/10-matroides/notas.md) ·
[Capítulo 11. Programación dinámica](../../../Lectures/2026/11-dp-arboles-subconjuntos/notas.md)

## 1. Intercambio y pesos en un camino de tres vértices

Sean $u-v-z$ los vértices del camino. Los conjuntos independientes cumplen (I1)
e (I2), porque el vacío es independiente y quitar vértices conserva la
independencia. Tomemos $A=\{v\}$ y $B=\{u,z\}$. Los dos son independientes y
$|A|<|B|$. Ambos vértices de $B\setminus A$ son vecinos de $v$, así que agregar
cualquiera de ellos a $A$ rompe la independencia. Falla (I3).

La construcción del Teorema 2 del capítulo 10, §6, da a $v$ peso $|A|+2=3$ y a
cada extremo peso $|A|+1=2$. Examinar los vértices en orden decreciente de peso y
aceptar cuando se conserva la independencia hace las mismas elecciones que
borrar los vecinos de cada vértice aceptado. Aquí $v$ es el único vértice de peso
máximo. El goloso lo toma, borra $u$ y $z$, y termina con peso $3$.

Enraicemos en $v$. La recurrencia del capítulo 11, §3, distingue el mejor peso
$\operatorname{tom}(x)$ que incluye a $x$ y el mejor peso $\operatorname{no}(x)$
que lo excluye en su subárbol:

$$\operatorname{tom}(x)=w(x)+\sum_{c\text{ hijo de }x}\operatorname{no}(c),
\qquad \operatorname{no}(x)=\sum_{c\text{ hijo de }x}
\max\{\operatorname{tom}(c),\operatorname{no}(c)\}.$$

| vértice | $\operatorname{tom}$ | $\operatorname{no}$ |
|---|---:|---:|
| $u$ | 2 | 0 |
| $z$ | 2 | 0 |
| $v$ | $3+0+0=3$ | $2+2=4$ |

El óptimo excluye el centro y toma ambos extremos, con peso $4$.

## 2. Una familia con razón arbitrariamente pequeña

Para $k\ge2$, tomemos la estrella con un centro de peso $3$ y $k$ hojas de
peso $2$. El goloso toma solo el centro y obtiene $3$. Excluir el centro permite
tomar todas las hojas, que pesan $2k>3$, así que el óptimo vale $2k$. La razón es

$$\frac{w(\text{goloso})}{w(\text{óptimo})}=\frac{3}{2k}\longrightarrow 0.$$

Para cualquier $\varepsilon>0$ basta elegir un entero
$k>\max\{1,3/(2\varepsilon)\}$ para que la razón sea menor que $\varepsilon$.

## 3. Qué detectan las estrellas

La variante de §5 calcula $\operatorname{no}(x)=\sum_c\operatorname{tom}(c)$,
forzando a tomar cada hijo cuando se excluye a su padre. En una estrella enraizada
en el centro, cada hijo es una hoja de peso no negativo. Tomar una hoja pesa al
menos tanto como excluirla y no afecta a las demás. Así, al excluir el centro,
forzar cada hoja da el mismo valor que dejarla elegir. La variante todavía
compara el peso del centro con el peso de todas las hojas. En un árbol más
profundo, a veces conviene excluir padre e hijo para tomar vértices más abajo.

El goloso decide con el peso de un solo vértice. En la estrella de la sección 2,
cada hoja pesa menos que el centro, pero juntas pesan más. Las estrellas sí
detectan este fallo porque tomar el centro elimina de inmediato la alternativa
de tomar las hojas.

No toda estrella lo atrapa. Si el goloso empieza por una hoja, borra el centro y toma
todas las hojas. Eso es óptimo, porque esa hoja sola ya pesa al menos lo que el
centro. Falla exactamente cuando empieza por el centro y las hojas juntas pesan más
que él. Por eso una batería de estrellas necesita pesos donde el centro sea el más
pesado, pero menos que la suma de las hojas. Con pesos iguales y al menos dos hojas,
el resultado depende del desempate.

La variante solo se equivoca cuando hay que excluir a un vértice y a su hijo, algo que
una estrella nunca necesita. El goloso se equivoca al comparar un vértice con cada
vecino por separado y no con la suma de todos, y para eso basta una estrella.

## 4. Verificación numérica

El cuaderno [`ejercicio-07.ipynb`](ejercicio-07.ipynb) compara la recurrencia con
la enumeración de subconjuntos en el camino de tres vértices y en 1 360 estrellas
pequeñas con pesos variados. También contrasta la variante de §5 en esas estrellas
y en el camino de pesos $(5,1,1,5)$ de la conferencia, donde obtiene $6$ frente
al óptimo $10$. Python 3 y `matplotlib` permiten reproducir los cálculos y la figura.

![Figura 1](ejercicio-07.png)

*Figura 1. Peso obtenido y fracción del óptimo al aumentar el número de hojas.*

## 5. Conclusiones

La razón de aproximación del goloso puede acercarse a cero incluso en árboles
de altura uno. En la recurrencia, separar los casos de incluir y excluir el
centro conserva la alternativa de sumar los pesos de todas las hojas.
