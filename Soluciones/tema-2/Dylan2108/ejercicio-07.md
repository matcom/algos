# Ejercicio 7: conjunto independiente de peso máximo en un árbol

> 7. **[entrada que rompe]** (capítulos 10 y 11) Para el conjunto independiente de peso
>    máximo en un árbol se propone el goloso "toma el vértice de mayor peso, borra a sus
>    vecinos y repite". (a) En un camino de tres vértices, encuentra los conjuntos $A$ y
>    $B$ donde falla (I3), construye los pesos del Teorema 2 del capítulo 10, y compara
>    lo que da el goloso con lo que da la recurrencia del capítulo 11, §3. (b) Construye
>    una familia de árboles donde el goloso obtiene una fracción del óptimo tan chica como
>    se quiera. (c) Las estrellas no atraparon el error plantado del capítulo 11, §5.
>    ¿Atrapan a este goloso? ¿Por qué la respuesta es distinta?

**Código:** [`ejercicio-07.py`](ejercicio-07.py). Compara el goloso con la
recurrencia en estrellas de tamaño creciente.

**Resultado.** En el camino de tres vértices el goloso obtiene 3 y el óptimo es 4.
Con $k\ge 2$ hojas, la fracción que obtiene el goloso baja a $3/(2k)$.

**Intuición.** Basta que el centro pese más que cada hoja por separado para que
el goloso lo elija. Pero todas las hojas pueden entrar juntas.

## (a) El camino de tres vértices

En el camino $u-v-w$ tomemos $A=\{v\}$ y $B=\{u,w\}$. Ambos son independientes
y $|A|<|B|$. Cada elemento de $B\setminus A$ es vecino de $v$, así que ninguno
se puede agregar a $A$. Falla el intercambio (I3).

Con $a=|A|=1$, el Teorema 2 del capítulo 10 asigna peso $a+2=3$ a $v$ y
$a+1=2$ a cada extremo. El goloso toma $v$, borra ambos extremos y termina con 3.

Enraicemos el camino en $v$. En la recurrencia del capítulo 11, §3, cada hoja
tiene valores $(\text{tom},\text{no})=(2,0)$. Al tomar la raíz hay que excluir
a sus hijos. Al excluirla podemos elegir la mejor opción de cada hijo por
separado, pues no hay aristas entre sus subárboles. Así,

$$
\text{tom}(v)=3+0+0=3,\qquad
\text{no}(v)=\max(2,0)+\max(2,0)=4.
$$

El máximo de los dos casos lo alcanza $B$.

## (b) Una familia sin garantía constante

Agreguemos hojas de peso 2 al mismo centro de peso 3. Con $k\ge 2$ hojas,
el goloso sigue tomando solo el centro. La recurrencia compara 3 con $2k$,
el peso de todas las hojas, y gana $2k$.

| Hojas | Goloso | Óptimo | Goloso/óptimo |
|---:|---:|---:|---:|
| 2 | 3 | 4 | 0.7500 |
| 10 | 3 | 20 | 0.1500 |
| 100 | 3 | 200 | 0.0150 |
| 1000 | 3 | 2000 | 0.0015 |

Para cualquier $\varepsilon>0$ basta elegir un entero
$k>\max\{1,3/(2\varepsilon)\}$ para obtener $3/(2k)<\varepsilon$.
Como todas las hojas aportan lo mismo, el programa calcula cada suma con una
multiplicación y usa tiempo y espacio constantes si los valores caben en una palabra.

## (c) ¿Qué detecta la estrella?

Sí, las estrellas del inciso (b) atrapan al goloso. El error del capítulo 11,
§5, consiste en **obligar a tomar a todos los hijos** cuando se excluye al
padre. En una estrella enraizada en el centro, cada hijo es una hoja de peso
positivo. Tomarla siempre conviene si el centro queda fuera, pues no tiene
descendientes que perder. Por eso incluso la variante errónea compara el
peso del centro con la suma de los pesos de las hojas. El goloso descarta
todas las hojas antes de comparar esa suma con el peso del centro.
