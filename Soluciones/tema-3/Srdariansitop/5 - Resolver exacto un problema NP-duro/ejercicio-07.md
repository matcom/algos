# Pregunta 7: 

[implementar y medir] `mochila_bb` decide los objetos en orden de densidad. Escribe una versión que los decida en el orden de entrada pero calcule la cota bien, sobre los objetos que faltan ordenados por densidad. Demuestra que sigue siendo exacta, y mide los nodos de las dos versiones en las instancias de la §4. Explica la diferencia.

---

## La versión en orden de entrada

**Modelo.** Como en la §2, un nodo $(i, \text{cap}, g)$ ya decidió los objetos $0, \dots, i-1$, ahora **en el orden de entrada**. Le queda la capacidad $\text{cap}$ y lleva ganado $g$. Los objetos que faltan son $R_i = \{i, \dots, n-1\}$, y no están ordenados por densidad. La cota que pide el enunciado es

$$c = g + F(R_i, \text{cap}), \qquad F(R, \text{cap}) = \max\Bigl\{\textstyle\sum_{j \in R} v_j x_j : \sum_{j \in R} p_j x_j \le \text{cap},\ x_j \in [0,1]\Bigr\},$$

el óptimo de la mochila fraccionaria sobre los objetos que faltan. Se calcula con el goloso de la §3 aplicado a $R_i$ **ordenado por densidad**.

```
mochila_bb_entrada(p, v, W):
    para cada i: sufijo[i] ← los índices i..n−1 ordenados por v/p decreciente     (una vez)
    cota(i, cap): goloso fraccionario recorriendo sufijo[i]
    rama(i, cap, g): como en la §2 (mejor ← max(mejor, g); poda si c ≤ mejor;
                     primero "tomar i" si cabe, después "no tomar i")
```

Lo único que cambia respecto al código del capítulo es el recorrido de la cota: `sufijo[i]` en lugar de $i, i+1, \dots$ en el orden del arreglo. Si se ordena cada sufijo una vez al principio, cuesta $O(n^2 \log n)$ de preprocesado y $O(n^2)$ de memoria, y cada nodo sigue costando $O(n)$.

## Sigue siendo exacta

**Lema 1.** En todo nodo, $c$ es mayor o igual que el valor de cualquier forma 0-1 de completarlo.

**Demostración.** Sea $T \subseteq R_i$ con $\sum_T p \le \text{cap}$, una forma de completar el nodo, que vale $g + \sum_T v$. El indicador de $T$ es una solución fraccionaria factible sobre $R_i$ (lema 1 del capítulo), así que $\sum_T v \le F(R_i, \text{cap})$. Los objetos de `sufijo[i]` están ordenados por densidad, así que el lema 2 del capítulo dice que el goloso calcula exactamente $F(R_i, \text{cap})$. Luego $g + \sum_T v \le c$. $\square$

**Teorema 2.** `mochila_bb_entrada` devuelve el valor óptimo.

**Demostración.** Es la del teorema 3 del capítulo. El único paso que dependía del orden ahora lo cubre el lema 1.

1. Cada valor que guarda `mejor` es lo ganado en un nodo, es decir, el valor de una solución factible, porque la rama "tomar" solo se crea si el objeto cabe. Luego el resultado no supera el óptimo.
2. Sea $S^*$ una solución óptima y considera su camino en el árbol: en el nivel $i$ toma la rama "tomar $i$" si $i \in S^*$ y "no tomar" si no. Ese camino existe en el árbol, porque cada objeto de $S^*$ cabe en lo que queda, ya que $S^*$ es factible. Si la búsqueda llega a la hoja de $S^*$, `mejor` alcanza el óptimo.
3. Si no llega, algún nodo del camino se podó con $c \le \text{mejor}$ en ese momento. Por el lema 1, $c$ es al menos el valor de completar ese nodo con $S^* \cap R_i$, que es el óptimo. Luego `mejor` ya era al menos el óptimo, y nunca baja. $\blacksquare$

El orden en que se **deciden** los objetos no interviene en la demostración. Lo que importa es que la cota sea una cota superior demostrada. El orden de decisión solo cambia la forma del árbol, y con ella el número de nodos.

## Medición en las instancias de la §4

Las instancias son las de la §4: `random.Random(2)`, $n \in \{10, 15, 20, 25, 30\}$, 20 instancias por $n$, pesos y valores enteros entre 1 y 100, y $W = \lfloor \sum p / 2 \rfloor$. La columna "capítulo, peor" reproduce exactamente la de la §4.

| $n$ | capítulo, peor | entrada, peor | capítulo, media | entrada, media |
|---|---|---|---|---|
| 10 | 40 | 181 | 26.2 | 78.9 |
| 15 | 174 | 508 | 44.9 | 199.8 |
| 20 | 187 | 1565 | 67.0 | 569.1 |
| 25 | 243 | 2816 | 70.2 | 1228.8 |
| 30 | 146 | 6035 | 78.1 | 2436.4 |

Las dos versiones dan el mismo óptimo en las 100 instancias, y `mochila_bb_entrada` coincide con la DP del capítulo en las 2000 instancias de prueba de la §2. En la instancia de 6 objetos de la figura del capítulo, el orden de densidad visita 14 nodos y el orden de entrada 17. Con $n = 30$, la media pasa de 78 a 2436 nodos, unas 31 veces más.

## Por qué la diferencia

La cota es la misma en los dos casos: el óptimo fraccionario de los objetos que faltan. Lo que cambia es **qué se decide primero**, y eso afecta a los dos lados de la prueba de poda, $c \le \text{mejor}$.

**1. `mejor` sube más rápido con el orden de densidad.** El primer descenso del árbol toma cada objeto que cabe. En orden de densidad, ese descenso es el goloso, cuya solución está muy cerca del óptimo. En orden de entrada, toma lo que va llegando. Al primer retroceso, `mejor` vale en promedio entre 0.983 y 0.999 del óptimo en el orden de densidad, y entre 0.686 y 0.728 en el orden de entrada. Con un `mejor` bajo, $c \le \text{mejor}$ casi nunca se cumple al principio.

**2. La cota del hijo "no tomar" baja con el orden de densidad y muchas veces no baja con el orden de entrada.**

**Observación.** Sea $x$ la solución del goloso fraccionario en el nodo. Si $x_i = 0$, el hijo "no tomar $i$" tiene la misma cota que el padre.

*Demostración.* El goloso recorre los objetos ordenados por densidad y se detiene en el primero que no cabe. Si $x_i = 0$, el objeto $i$ está después del punto de parada, o es el objeto partido con fracción 0. En ambos casos, quitar $i$ de la lista no cambia lo que el goloso mete antes de parar ni la fracción que toma. Luego $F(R_{i+1}, \text{cap}) = F(R_i, \text{cap})$, y como $g$ no cambia, la cota del hijo es igual a la del padre. $\square$

En orden de densidad, el objeto que se decide es el más denso de los que faltan, el primero del goloso. Solo tiene $x_i = 0$ si $\text{cap} = 0$. Por eso casi nunca (entre 0 % y 1 % de los hijos "no tomar") la cota del hijo iguala a la del padre, y en cuanto se excluye un objeto la cota cae. Con el orden de entrada, el objeto decidido suele ser uno de baja densidad que el goloso no usa. Entre el 30 % y el 43 % de los hijos "no tomar" tienen exactamente la cota del padre, y esos nodos solo se podan si `mejor` ha subido desde que se abrió el padre.

En el orden de densidad, cada decisión es la que más mueve la cota, así que la búsqueda encuentra pronto una solución casi óptima y la cota se separa de ella enseguida en las ramas malas. En el orden de entrada, las primeras decisiones son sobre objetos que la cota ni mira, y el árbol se ramifica sin aprender nada.

**Conclusión.** Decidir en el orden de entrada con la cota bien calculada sigue siendo exacto, porque la exactitud solo pide que la cota sea el óptimo fraccionario de los objetos que faltan. Pero en las instancias de la §4 visita muchos más nodos: hasta 6035 en el peor caso con $n = 30$, frente a 146. Las causas son que el primer descenso deja un `mejor` lejos del óptimo y que excluir un objeto poco denso no baja la cota.

## Código

**`fig1_nodos.png` (medición).** A la izquierda, los nodos visitados (peor y media de 20 instancias) por cada versión, en escala logarítmica, junto a $2^{n+1} - 1$. A la derecha, instancia por instancia: nodos con el orden de densidad frente a nodos con el orden de entrada. Casi todos los puntos quedan muy por encima de la diagonal.

**`fig2_primer_descenso.png` (por qué la diferencia).** Para una instancia de $n = 20$ generada como en la §4, la cota y lo ganado a lo largo del primer descenso, hasta el primer retroceso. En el orden de densidad (azul), la cota queda pegada al óptimo y lo ganado lo alcanza. En el orden de entrada (rojo), la cota baja poco a poco y lo ganado se queda lejos del óptimo.
