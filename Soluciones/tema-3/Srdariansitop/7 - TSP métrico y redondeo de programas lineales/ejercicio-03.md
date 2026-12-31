# Pregunta 3: 

Construye una familia de entradas métricas, una para cada $n$, en las que el doble árbol, para algún árbol mínimo y algún orden de visita de los hijos, devuelve un recorrido cuya razón contra el óptimo tiende a 2. Demuestra cuánto vale el óptimo. (Pista: el capítulo 19, §7 ya tenía una métrica con distancias 1 y 2.)

---

## La familia

Fijemos $n \ge 5$ y $L = n - 1$. Las ciudades son un **centro** $c$ y las **hojas** $1, 2, \dots, L$. Sea $H$ el grafo con las aristas $\{c, i\}$ para cada hoja $i$, más las aristas $\{i, i+1\}$ para $i = 1, \dots, L-1$. Es una rueda sin la arista $\{L, 1\}$. Las distancias son

$$d(u, v) = \begin{cases} 1 & \{u, v\} \in H, \\ 2 & \text{si no, con } u \ne v, \end{cases}$$

y $d(u, u) = 0$. Es la métrica de distancias 1 y 2 del capítulo 19, §7.

**Es métrica.** Es simétrica y positiva entre ciudades distintas. Para la desigualdad triangular con tres ciudades distintas, $d(x, z) \le 2 \le d(x, y) + d(y, z)$, porque cada sumando vale al menos 1. Si dos de las tres coinciden, la desigualdad es inmediata.

## Un árbol mínimo y un orden de visita

**La estrella es un árbol mínimo.** La estrella $T$, formada por las aristas $\{c, i\}$, pesa $n - 1$. Todo árbol generador tiene $n - 1$ aristas de peso al menos 1, así que pesa al menos $n - 1$, y $T$ es mínimo. Prim, en la versión del capítulo, devuelve precisamente esta estrella, porque desde $c$ todas las hojas quedan a distancia 1 y los empates no cambian al padre.

**El orden de los hijos.** Con raíz $c$, el preorden es $c$ seguido de las hojas en el orden en que se visitan los hijos. Elegimos primero las hojas pares en orden creciente y después las impares en orden creciente:

$$2, 4, 6, \dots, \quad 1, 3, 5, \dots$$

**Lema A.** Si $L \ge 4$, dos hojas consecutivas en ese orden nunca son vecinas en el camino $1 - 2 - \dots - L$.

**Demostración.** Dentro de cada grupo, dos consecutivas difieren en 2. En la unión de los dos grupos se pasa de la mayor hoja par $p$ a la hoja 1, que difieren en $p - 1$. Como $L \ge 4$, hay una hoja par $p \ge 4$, así que $p - 1 \ge 3$. Ningún par de hojas consecutivas difiere en 1, que es la única forma de ser vecinas en el camino. $\square$

## Lo que cuesta el recorrido

El recorrido del doble árbol es $c, \ell_1, \ell_2, \dots, \ell_L$ y vuelve a $c$. Sus tramos son:

- $c \to \ell_1$ y $\ell_L \to c$, de costo 1 cada uno, porque son aristas de la estrella;
- los $L - 1$ tramos entre hojas consecutivas, de costo 2 cada uno, por el lema A.

$$\mathrm{costo} = 2 + 2(L - 1) = 2L = 2n - 2.$$

## El óptimo vale $n$

**Teorema B.** $\mathrm{OPT} = n$.

**Demostración.** Todo recorrido tiene $n$ tramos, cada uno de costo al menos 1, así que $\mathrm{OPT} \ge n$. El recorrido $c, 1, 2, \dots, L, c$ usa solo aristas de $H$, que son $\{c, 1\}$, $\{1,2\}, \dots, \{L-1, L\}$ y $\{L, c\}$, y cuesta exactamente $n$. $\blacksquare$

## La razón tiende a 2

$$\frac{2n - 2}{n} = 2 - \frac{2}{n} \xrightarrow[n \to \infty]{} 2.$$

Como el teorema 3 garantiza razón a lo sumo 2, la cota del doble árbol es **ajustada**: ninguna demostración puede mejorarla para el algoritmo tal como está enunciado, con un árbol mínimo cualquiera y un orden de hijos cualquiera.

**Dónde se pierde.** La cota $2w(T) = 2n - 2$ se alcanza exactamente, porque ningún atajo ahorra nada. Saltar del centro entre dos hojas no vecinas cuesta 2, igual que ir por el centro, $1 + 1$. A la vez, $w(T) = n - 1$ está casi en el óptimo $n$. Las dos desigualdades de la demostración, $\mathrm{costo} \le 2w(T)$ y $w(T) \le \mathrm{OPT}$, quedan casi con igualdad al mismo tiempo.

**El orden importa.** Sobre la misma entrada, el doble árbol del capítulo, que visita los hijos en orden de índice $1, 2, \dots, L$, recorre el camino de $H$ y da el óptimo $n$. El enunciado pide la razón "para algún árbol mínimo y algún orden de visita": el algoritmo no controla los empates, y un mal orden lleva la razón hasta 2.

## Comprobación con código

`extra 03/generate.py` construye la entrada y verifica que es métrica (para $n \le 30$). Comprueba que la estrella pesa $n - 1$, igual que el árbol de Prim. Calcula el recorrido con el orden "pares, luego impares", y el óptimo con `held_karp` para $n \le 13$.

| $n$ | doble árbol (orden malo) | óptimo | razón | doble árbol del capítulo |
|---|---|---|---|---|
| 5 | 8 | 5 | 1.600 | 5 |
| 9 | 16 | 9 | 1.778 | 9 |
| 13 | 24 | 13 | 1.846 | 13 |
| 50 | 98 | 50 | 1.960 | 50 |
| 200 | 398 | 200 | 1.990 | 200 |

Hasta $n = 13$, el óptimo es el que da `held_karp`. Para $n$ mayor, es el del teorema B.

**Conclusión.** La rueda sin una arista, con distancias 1 y 2, es métrica. La estrella es un árbol mínimo, y visitando las hojas en el orden "pares, luego impares", ningún atajo ahorra nada: el doble árbol paga $2n - 2$ contra un óptimo de $n$, así que la razón $2 - 2/n$ tiende a 2. El código respalda la demostración, pero no la sustituye.

## Código

**`fig1_familia.png` (la familia).** A la izquierda, la entrada con $n = 9$: las aristas de distancia 1 en verde, y el recorrido del doble árbol, de costo 16, en rojo. A la derecha, la razón contra $n$, en escala logarítmica, para el orden malo y para el doble árbol del capítulo, junto a la cota 2.
