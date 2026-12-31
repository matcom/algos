# Pregunta 2: 

**[entrada que rompe]** Sin pesos, una regla golosa conocida es: mientras queden vértices, toma una hoja, agrégala al conjunto y borra la hoja y su vecino. Con pesos, la misma regla (con cualquier forma de elegir la hoja) puede equivocarse. Da el árbol más pequeño con pesos donde se equivoca para **toda** elección de hojas, y demuestra que no hay uno más pequeño.

---

## Modelo

Árbol $T$ con pesos positivos $w(v)$. La **regla de las hojas**: mientras queden vértices, se elige una **hoja** del bosque que queda, se agrega al conjunto y se borran la hoja y su vecino (si tiene). Una hoja es un vértice de grado a lo sumo 1 en lo que queda. Los vértices que quedan aislados al borrar también cuentan como hojas; si no, la regla no podría terminar. Lo que se obtiene siempre es un conjunto independiente, porque al tomar una hoja se borra su único vecino.

La regla "se equivoca para **toda** elección de hojas" si ninguna de las ejecuciones posibles termina con un conjunto de peso máximo.

## El árbol más pequeño donde se equivoca para toda elección

**El árbol.** El camino de 3 vértices $a - b - c$ con pesos $w(a) = 1$, $w(b) = 3$, $w(c) = 1$.

- Las únicas hojas son $a$ y $c$; el vértice del medio, $b$, tiene grado 2 y no se puede elegir.
- Si se elige $a$, se borran $a$ y $b$, queda $c$ aislado, y se toma. Resultado: $\{a, c\}$, de peso 2.
- Si se elige $c$, por simetría el resultado es el mismo, $\{a, c\}$, de peso 2.
- El óptimo es $\{b\}$, de peso 3.

Toda ejecución termina en $\{a, c\}$, de peso $2 < 3$. En general, en el camino de 3 vértices la regla siempre termina en $\{a, c\}$, así que se equivoca para toda elección **exactamente** cuando $w(b) > w(a) + w(c)$. El script lo comprueba para todos los pesos de 1 a 8 (512 combinaciones).

## No hay uno más pequeño

Un árbol con menos de 3 vértices tiene 1 o 2.

- **Con 1 vértice** $u$, la única ejecución toma $u$, que es el único conjunto independiente no vacío. Acierta.
- **Con 2 vértices** $u - v$, los dos son hojas. Si se elige $u$, se borran $u$ y $v$ y el resultado es $\{u\}$; si se elige $v$, el resultado es $\{v\}$. Los conjuntos independientes no vacíos son justamente $\{u\}$ y $\{v\}$, así que el óptimo es el más pesado de los dos, y **la elección de ese vértice** da el óptimo.

En los dos casos hay una elección que acierta, así que ningún árbol con menos de 3 vértices sirve. Como el único árbol con 3 vértices es el camino, el ejemplo de arriba es, salvo los pesos, el único de tamaño mínimo.

**Comprobación exhaustiva.** El script recorre todos los árboles de hasta 5 vértices (todos los vectores de padres con $\text{padre}(i) < i$, que cubren todas las formas) con todos los pesos de 1 a 4, y todas las elecciones posibles de hojas. Ninguna instancia con 1 o 2 vértices falla para toda elección. Con 3 vértices fallan para toda elección 8 instancias, que son las que cumplen $w(\text{medio}) > w(\text{extremos})$. El primer ejemplo que encuentra es $w = (3, 1, 1)$ con raíz 0 como vértice del medio, el mismo caso con otra numeración.

**Comentario: qué tan seguido falla.** En árboles al azar con pesos de 1 a 9, alguna elección falla en la mayoría de los árboles a partir de 4 vértices (entre 59 % y 75 %, según el tamaño). Que **todas** fallen es menos común: entre 0,5 % y 13,5 % según el tamaño, sin una tendencia clara. La DP de §3 no depende de ninguna elección.

**Conclusión.** El árbol más pequeño es el camino de 3 vértices con el del medio más pesado que los dos extremos juntos, por ejemplo con pesos 1, 3, 1: la regla nunca puede tomar el vértice del medio, porque no es hoja, y siempre termina en los extremos, de peso 2 contra 3. Con 1 o 2 vértices todos son hojas, y elegir el más pesado da el óptimo.

## Código

`extra 02/generate.py` usa `fuerza_bruta` del capítulo. `resultados_de_la_regla` calcula, con memoización sobre el conjunto de vértices vivos, todos los pesos que puede obtener la regla para cualquier secuencia de elecciones. `buscar_minimo` recorre todos los árboles de hasta 5 vértices con pesos de 1 a 4. La salida queda en `salida.txt`.

**`fig1_camino_de_tres.png` (El árbol más pequeño).** Las dos ejecuciones posibles en el camino con pesos 1, 3, 1, las dos con peso 2, y el óptimo $\{b\}$, de peso 3.

**`fig2_menos_de_tres.png` (No hay uno más pequeño).** Con 2 vértices hay dos elecciones, una por vértice, y una de ellas toma el más pesado. Con 1 vértice solo hay una elección, y es correcta.

**`fig3_experimento.png` (comentario).** Porcentaje de árboles al azar donde falla toda elección y donde falla alguna, por número de vértices, con 400 árboles por tamaño. Respalda el comentario, pero no lo sustituye.
