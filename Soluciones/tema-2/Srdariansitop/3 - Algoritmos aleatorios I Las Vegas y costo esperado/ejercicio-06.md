# Pregunta 6: 

Con el pivote en la posición del medio del subarreglo (A[len(A) // 2]) y la partición del código de la sección 2, que conserva el orden relativo, construye para cada n una permutación de {0, ..., n-1} con la que quicksort hace n(n-1)/2 comparaciones. Comprueba tu construcción con código para n hasta 1 000.

---

## Modelo

Es el `quicksort` de la §2 con la regla `pivote = lambda A: A[len(A) // 2]`. Un subarreglo de $m \ge 2$ elementos cuesta $m - 1$ comparaciones. Los menores, los iguales y los mayores se forman con listas por comprensión, que **conservan el orden relativo** en que estaban en $A$. Las entradas son permutaciones de $\{0, \dots, n-1\}$, así que no hay repetidos y los iguales son solo el pivote.

Por la §4, dos elementos se comparan a lo sumo una vez, así que $n(n-1)/2$ es el máximo posible, y se alcanza si y solo si se comparan **todos** los pares.

---

## Idea

Para que se comparen todos los pares, ningún pivote puede separar a dos elementos, es decir, cada pivote tiene que ser el mínimo o el máximo de su subarreglo. Así cada partición quita un solo elemento, y los costos son $(n-1) + (n-2) + \dots + 1$, como con el primer pivote sobre una lista ordenada (§2).

Para que el pivote del medio sea siempre el mínimo, se construye la entrada **de atrás hacia adelante**. Si $B$ es mala para $n - 1$ elementos, se le suma 1 a cada valor (así nadie vale 0) y se mete el 0 justo en la posición del medio, $\lfloor n/2 \rfloor$. La primera partición elige ese 0, que es el mínimo, y como conserva el orden, le pasa a la recursión exactamente $B + 1$, que se comporta como $B$.

---

## Construye para cada n una permutación

**Construcción.** $A_0 = [\,]$, y para $n \ge 1$:
$$A_n = \text{insertar } 0 \text{ en la posición } \lfloor n/2 \rfloor \text{ de } (A_{n-1} + 1),$$
donde $A_{n-1} + 1$ suma 1 a cada elemento. Como $A_{n-1} + 1$ tiene $n - 1$ elementos y $\lfloor n/2 \rfloor \le n - 1$, la posición existe, y después de la inserción el 0 queda exactamente en el índice $\lfloor n/2 \rfloor$. Por inducción, $A_n$ es una permutación de $\{0, \dots, n-1\}$: $A_{n-1} + 1$ es una permutación de $\{1, \dots, n-1\}$, y se le agrega el 0.

Los primeros valores son:

| $n$ | $A_n$ |
|---|---|
| 1 | [0] |
| 2 | [1, 0] |
| 3 | [2, 0, 1] |
| 4 | [3, 1, 0, 2] |
| 5 | [4, 2, 0, 1, 3] |
| 6 | [5, 3, 1, 0, 2, 4] |
| 9 | [8, 6, 4, 2, 0, 1, 3, 5, 7] |
| 10 | [9, 7, 5, 3, 1, 0, 2, 4, 6, 8] |

**Forma cerrada.** $A_n$ es la lista de los valores de $\{0, \dots, n-1\}$ con la paridad de $n - 1$, en orden **decreciente**, seguida de los de la otra paridad, en orden **creciente**:
$$A_n = (n-1,\ n-3,\ n-5,\ \dots)\ \Vert\ (\dots,\ n-6,\ n-4,\ n-2).$$

*Prueba.* Por inducción en $n$. Con $n = 1$ es $[0]$. Supongamos que vale para $A_{n-1}$: los valores con la paridad de $n - 2$ bajando ($D$, con $\lceil (n-1)/2 \rceil$ elementos) y los demás subiendo ($C$). Al sumar 1 cambian las paridades: $D + 1$ son los valores de $\{1, \dots, n-1\}$ con la paridad de $n - 1$, bajando, y $C + 1$ los de la paridad de $n$, subiendo. Hay que meter el 0 en la posición $\lfloor n/2 \rfloor$.
- Si $n$ es impar, $|D| = \frac{n-1}{2} = \lfloor n/2 \rfloor$, así que el 0 queda justo al final de $D + 1$. Como $n - 1$ es par, el 0 tiene la paridad de $n - 1$, y alarga la parte que baja.
- Si $n$ es par, $|D| = \frac n2 = \lfloor n/2 \rfloor$, así que el 0 queda al principio de $C + 1$. Como $n$ es par, el 0 tiene la paridad de $n$, y alarga la parte que sube.

En los dos casos el resultado tiene la forma enunciada para $n$. $\square$

Con la forma cerrada, $A_n$ se escribe en $O(n)$ sin recursión. El script comprueba que las dos formas coinciden para $n \le 300$.

---

## Quicksort hace n(n-1)/2 comparaciones con A_n

**Lema 1.** El número de comparaciones del código solo depende del orden relativo de la entrada: si $B'$ se obtiene de $B$ aplicando una función estrictamente creciente a cada elemento, quicksort hace las mismas comparaciones con $B$ y con $B'$.

*Prueba.* Por inducción en la longitud. El código solo usa la longitud, la posición del pivote (que no depende de los valores) y los resultados de $<$, $==$ y $>$, que una función estrictamente creciente no cambia. Entonces las dos corridas eligen el pivote en la misma posición, cuestan lo mismo en esa partición y producen subarreglos que se corresponden por la misma función, a los que se aplica la hipótesis inductiva. $\square$

**Teorema.** Para todo $n \ge 0$, quicksort con pivote `A[len(A) // 2]` hace exactamente $n(n-1)/2$ comparaciones sobre $A_n$, y cada pivote es el mínimo de su subarreglo.

**Demostración.** Por inducción en $n$. Con $n \le 1$ no hay comparaciones, y $n(n-1)/2 = 0$. Sea $n \ge 2$.
1. El pivote es $A_n[\lfloor n/2 \rfloor] = 0$, el mínimo, y la partición cuesta $n - 1$.
2. `menores` es vacío, `iguales` es $[0]$, y `mayores` contiene los otros $n - 1$ elementos en el mismo orden que en $A_n$. Quitar el 0 que se insertó deshace la construcción: `mayores` es $A_{n-1} + 1$.
3. La llamada sobre `menores` no compara nada. Por el Lema 1 (con $x \mapsto x + 1$) y la hipótesis inductiva, la llamada sobre $A_{n-1} + 1$ hace $(n-1)(n-2)/2$ comparaciones, y todos sus pivotes son el mínimo de su subarreglo.
4. En total, $(n - 1) + \frac{(n-1)(n-2)}{2} = \frac{(n-1)\,n}{2}$. $\blacksquare$

**Ejemplo.** Con $A_5 = [4, 2, 0, 1, 3]$, los pivotes del medio son 0 (en $[4,2,0,1,3]$), 1 (en $[4,2,1,3]$), 2 (en $[4,2,3]$) y 3 (en $[4,3]$), que cuestan $4 + 3 + 2 + 1 = 10 = \binom52$.

---

## Comprueba tu construcción con código para n hasta 1 000

El script corre el código de la §2 con el pivote del medio sobre $A_n$, construida con la forma cerrada, para **todos** los $n$ de 0 a 1000. Comprueba que $A_n$ es una permutación, que la salida está ordenada y que las comparaciones son exactamente $n(n-1)/2$. Con $n = 10, 100, 1000$ registra además todos los pivotes y comprueba que cada uno es el mínimo de su subarreglo:

| $n$ | con $A_n$ | $n(n-1)/2$ | al azar (media de 50) | $2(n+1)H_n - 4n$ | ordenada |
|---|---|---|---|---|---|
| 10 | 45 | 45 | 24,7 | 24,4 | 19 |
| 100 | 4950 | 4950 | 650,7 | 647,9 | 480 |
| 1000 | 499 500 | 499 500 | 10 977,7 | 10 985,9 | 7987 |

Sobre una permutación al azar, el pivote del medio se comporta como el del capítulo (la media cae sobre la fórmula de la §5, por la misma razón que en la §7). Sobre la lista ordenada es casi óptimo. Pero sobre $A_n$, que es solo una lista que baja y después sube, es cuadrático.

**¿Cuántas entradas malas hay?** Por fuerza bruta sobre todas las permutaciones, para $n = 1, \dots, 9$ hay exactamente $2^{n-1}$ que hacen $n(n-1)/2$ comparaciones (256 de 362 880 con $n = 9$). Se puede demostrar: una entrada es peor caso si y solo si cada pivote es un extremo de su subarreglo, y en cada partición con $m \ge 2$ elementos ese extremo puede ser el mínimo o el máximo. Dada la entrada mala de $m - 1$ elementos que recibe la recursión y esa elección, la de $m$ elementos queda determinada (el extremo va en la posición $\lfloor m/2 \rfloor$). Eso da una biyección entre las entradas malas de $m$ elementos y los pares (elección mínimo/máximo, entrada mala de $m - 1$), así que la cuenta se duplica en cada paso. $A_n$ es la que elige siempre el mínimo.

**Conclusión.** Con la regla "el del medio", la permutación $A_n$, que tiene los valores de la paridad de $n - 1$ bajando y después los otros subiendo (por ejemplo, $[9, 7, 5, 3, 1, 0, 2, 4, 6, 8]$), hace que cada pivote sea el mínimo de su subarreglo. Como la partición conserva el orden, la recursión recibe otra vez una entrada de la misma forma, y el costo es $n(n-1)/2$. El código lo confirma para todo $n \le 1000$. Es lo que anuncia la §2: quien conoce una regla fija de pivote puede fabricar la entrada mala.

## Código

`extra 06/generate.py` implementa el quicksort de la §2 con pivote `A[len(A) // 2]`, la construcción recursiva y la forma cerrada de $A_n$. Comprueba las comparaciones para todo $n \le 1000$, que los pivotes sean el mínimo, la comparación con otras entradas y el conteo de peores casos por fuerza bruta. La salida queda en `salida.txt`.

**`fig1_construccion.png` (Construye para cada n una permutación).** $A_1$ a $A_9$, una fila cada una. En rojo, el 0 insertado en la posición $\lfloor n/2 \rfloor$. Leyendo de abajo hacia arriba, quitar la casilla roja y restar 1 da la fila de arriba: es lo que hace la primera partición.

**`fig2_traza.gif` (Quicksort hace n(n-1)/2 comparaciones, animación).** Quicksort sobre $A_{10}$, una partición por fotograma. Las barras azules son el subarreglo actual, la roja es el pivote del medio (siempre el mínimo) y las verdes son los elementos ya en su lugar. El contador llega a 45.

**`fig3_comparaciones.png` (Comprueba con código para n hasta 1000).** Comparaciones en escala logarítmica para $n$ hasta 1000: $A_n$ (rojo) sobre la curva $n(n-1)/2$, junto a permutaciones al azar y al arreglo ordenado. Respalda el teorema, pero no lo sustituye.

**`fig4_cuantas_malas.png` (¿Cuántas entradas malas hay?).** Para $n \le 9$, el número de permutaciones que alcanzan el peor caso (fuerza bruta) coincide con $2^{n-1}$, frente a las $n!$ permutaciones.
