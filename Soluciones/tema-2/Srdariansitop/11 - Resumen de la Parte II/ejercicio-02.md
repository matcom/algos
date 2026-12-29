# Pregunta 2: 

**[entrada que rompe]** (capítulos 9 y 12) Para el árbol binario de búsqueda óptimo del capítulo 12, §2, se proponen dos golosos que eligen la raíz y siguen por recursión en cada lado: (i) la clave más buscada; (ii) la clave que deja más liviano el más pesado de sus dos subárboles. (a) Para cada regla, encuentra frecuencias distintas entre sí, y sin empates en la regla (ii), donde no da el óptimo, y calcula los dos costos con la recurrencia de la §2. (b) Intenta para la regla (i) un argumento de intercambio como el del capítulo 9, §5: intercambiar en un árbol óptimo la raíz con la clave más buscada. ¿Qué paso no se puede escribir?

---

**Convenciones (capítulo 12, §2).** Las claves son $1, \dots, n$ en orden, y la clave $k$ se busca $f_k$ veces. Una clave a profundidad $d$ (la raíz tiene profundidad 0) cuesta $d + 1$ comparaciones, y el costo de un árbol es $\sum_k f_k (d_k + 1)$. Con $w(i, j) = f_{i+1} + \dots + f_j$, el costo mínimo de las claves $i+1, \dots, j$ es

$$c[i][i] = 0, \qquad c[i][j] = \min_{i < k \le j} \bigl(c[i][k-1] + c[k][j]\bigr) + w(i, j).$$

Las dos reglas eligen la raíz de las claves $i+1..j$ y siguen por recursión en $i+1..k-1$ y en $k+1..j$. La regla (ii) toma el $k$ que minimiza $\max\bigl(w(i, k-1),\ w(k, j)\bigr)$.

## (a) Instancias donde cada regla no da el óptimo

El script busca, por número de claves y luego por la mayor frecuencia, la instancia más chica con frecuencias distintas donde cada regla pierde (en la regla (ii), sin empates en ningún nivel de la recursión). Con dos claves ninguna regla puede fallar: el costo es $f_{\text{raíz}} + 2 f_{\text{otra}}$, que es mínimo con la más buscada arriba. Eso elige la regla (i), y también la (ii): la raíz 1 deja un subárbol de peso $f_2$ y la raíz 2 uno de peso $f_1$, así que la (ii) pone arriba la de mayor frecuencia. La búsqueda lo confirma, y las dos instancias mínimas tienen tres claves.

**Regla (i): $f = (2, 3, 4)$.** La más buscada es la clave 3, que va a la raíz; en las claves $1, 2$ la más buscada es la 2, y la 1 cuelga de ella. El árbol es un camino $3 \to 2 \to 1$:

$$\text{costo} = 4 \cdot 1 + 3 \cdot 2 + 2 \cdot 3 = 16.$$

La recurrencia: $c[0][1] = 2$, $c[1][2] = 3$, $c[2][3] = 4$; $c[0][2] = \min(0 + 3,\ 2 + 0) + 5 = 7$; $c[1][3] = \min(0 + 4,\ 3 + 0) + 7 = 10$; y

$$c[0][3] = \min\bigl(\underbrace{0 + 10}_{k=1},\ \underbrace{2 + 4}_{k=2},\ \underbrace{7 + 0}_{k=3}\bigr) + 9 = 15,$$

con la clave 2 en la raíz y las otras dos como hijos: $3 \cdot 1 + (2 + 4) \cdot 2 = 15 < 16$.

**Regla (ii): $f = (4, 2, 5)$.** Los subárboles más pesados según la raíz son: raíz 1, $\max(0, 7) = 7$; raíz 2, $\max(4, 5) = 5$; raíz 3, $\max(6, 0) = 6$. No hay empate, y la regla pone la clave 2 arriba; abajo quedan subproblemas de una clave, donde no hay elección. El árbol es el equilibrado:

$$\text{costo} = 2 \cdot 1 + (4 + 5) \cdot 2 = 20.$$

La recurrencia: $c[0][1] = 4$, $c[1][2] = 2$, $c[2][3] = 5$; $c[0][2] = \min(0 + 2,\ 4 + 0) + 6 = 8$; $c[1][3] = \min(0 + 5,\ 2 + 0) + 7 = 9$; y

$$c[0][3] = \min\bigl(\underbrace{0 + 9}_{k=1},\ \underbrace{4 + 5}_{k=2},\ \underbrace{8 + 0}_{k=3}\bigr) + 11 = 19,$$

con la clave 3 en la raíz, la 1 como hijo izquierdo y la 2 debajo de la 1: $5 \cdot 1 + 4 \cdot 2 + 2 \cdot 3 = 19 < 20$. La regla (ii) equilibra los pesos, pero la clave más pesada (5) queda a profundidad 1 por no dejar un lado vacío. Es lo que la §2 advierte: una clave muy buscada conviene subirla aunque el árbol quede cojo.

Los dos óptimos coinciden con la enumeración de los 5 árboles de tres claves. En 2 000 instancias al azar (de 3 a 8 claves, frecuencias distintas en $1..99$), la regla (i) no da el óptimo en 1 153 y la regla (ii) en 558: no son casos raros.

## (b) El intercambio para la regla (i)

**El argumento que se querría copiar.** En la §5 del capítulo 9 se toma un orden óptimo con una inversión entre vecinas, se cambian las dos tareas y se comprueba que (1) el resultado sigue siendo un orden válido, (2) las demás tareas terminan en el mismo instante, y (3) las dos que cambian no suben el retraso máximo. Copiado aquí: sea $T$ óptimo con raíz $r$ y sea $m \ne r$ la clave más buscada, $f_m > f_r$; "intercambiar $r$ con $m$" y ver que el costo no sube.

**Paso 1, el intercambio literal, no da un árbol de búsqueda.** Cambiar las etiquetas de $r$ y $m$ deja la misma forma, y en esa forma la clave en cada nodo la fija el orden: el recorrido simétrico de un ABB tiene que ser $1, 2, \dots, n$. Con $f = (2, 3, 4)$, el óptimo tiene raíz 2 e hijos 1 y 3; cambiar 2 y 3 da raíz 3 con hijos 1 y 2, cuyo recorrido simétrico es $1, 3, 2$. Ese "árbol" costaría $4 + 2 \cdot 2 + 3 \cdot 2 = 14$, menos que el óptimo 15: la cuenta del intercambio sí sale, pero el objeto no es un árbol de búsqueda. En el capítulo 9 cualquier permutación es un orden válido, y aquí no: solo hay una manera de colgar un conjunto de claves de una forma dada.

**Paso 2, la manera válida de subir $m$ es rotar, y la rotación mueve subárboles enteros.** Si $m$ es hijo derecho de $p$, la rotación que lo sube deja un ABB, pero cambia la profundidad de más claves:

- suben un nivel $m$ y su subárbol derecho $D_m$;
- bajan un nivel $p$ y su subárbol izquierdo $I_p$;
- el subárbol izquierdo de $m$ queda igual.

El cambio de costo es

$$\Delta = \bigl(f_p + w(I_p)\bigr) - \bigl(f_m + w(D_m)\bigr).$$

Para que el argumento cierre haría falta $\Delta \le 0$, y la hipótesis $f_m \ge f_p$ no lo da: compara $m$ con $p$, pero lo que baja es $p$ **junto con todo $I_p$**. En el ejemplo, $p = 2$ es la raíz, $I_p = \{1\}$ y $D_m = \varnothing$, y $\Delta = (3 + 2) - (4 + 0) = +1$: la rotación da el camino $3 \to 2 \to 1$ de costo 16. Si $m$ está más abajo hacen falta varias rotaciones, y cada una tiene un $\Delta$ de signo libre.

**El paso que no se puede escribir** es el (2) del capítulo 9: "las demás claves no cambian de costo". Allí el intercambio de dos vecinas solo mueve a esas dos, porque las tareas fuera de la pareja terminan en el mismo instante. En un ABB no hay ningún intercambio válido que mueva solo $r$ y $m$: subir $m$ obliga a bajar a las claves que el orden pone entre $m$ y el resto, y su peso puede superar lo que se gana con $f_m$. La instancia $(2, 3, 4)$ lo prueba: si ese paso valiera, la regla (i) sería óptima, y no lo es. Por eso la §2 resuelve el problema con programación dinámica y no con un goloso.

**Conclusión.** La regla (i) pierde con $f = (2, 3, 4)$, 16 contra 15, y la regla (ii) con $f = (4, 2, 5)$, 20 contra 19; con dos claves ninguna puede fallar. El intercambio de la raíz con la clave más buscada no deja un árbol de búsqueda, y la rotación que sí lo deja baja subárboles enteros, así que no se puede escribir el paso "lo demás no cambia de costo".

## Código

`extra 02/generate.py` implementa la recurrencia de la §2, las dos reglas y la enumeración de todos los árboles, busca las instancias mínimas y hace la rotación de (b). La salida está en `salida.txt`.

**`fig1_golosos_contra_optimo.png` (a).** Arriba, el camino que arma la regla (i) con $f = (2, 3, 4)$ (costo 16) junto al óptimo de la recurrencia (15). Abajo, el árbol equilibrado de la regla (ii) con $f = (4, 2, 5)$ (20) junto al óptimo cojo (19). Cada clave está en la columna de su número, así que el recorrido simétrico se lee de izquierda a derecha.

**`fig2_la_rotacion.png` (b).** A la izquierda, el óptimo de la instancia de la regla (i). A la derecha, el resultado de rotar la clave más buscada a la raíz: sube la clave 3 (verde) y bajan la 2 y su subárbol izquierdo (rojo), y el costo pasa de 15 a 16.
