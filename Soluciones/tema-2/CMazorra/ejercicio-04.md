# Ejercicio 4. Selección de intervalos con y sin pesos

> **[demostración]** (capítulos 9, 10 y 11) Hay $n$ intervalos $[s_i, f_i)$, y llamamos
> independiente a un conjunto de intervalos que no se solapan dos a dos. (a) Demuestra
> que es un sistema de independencia y que no es un matroide. (b) El ejercicio 6 del
> capítulo 9 demuestra que tomar el que termina primero da la mayor cantidad de
> intervalos. ¿Por qué eso no contradice el Teorema 2 del capítulo 10? (c) Ahora cada
> intervalo tiene un peso $w_i \ge 0$. Da una instancia donde el goloso por peso
> falla y otra donde falla el que termina primero. (d) Resuelve el caso con pesos con
> una programación dinámica: di el estado, la recurrencia, demuestra el principio de
> optimalidad para ese estado como en el capítulo 11, §4, y da el costo.

## Resumen

Los conjuntos de intervalos compatibles son hereditarios, pero pueden fallar el
intercambio. El criterio de terminar primero maximiza la cantidad de intervalos.
Con pesos, tanto ese criterio como el de mayor peso pueden fallar. Un estado por
prefijo ordenado por final permite maximizar el peso en $O(n\log n)$ tiempo.

[Capítulo 9. Algoritmos golosos](../../../Lectures/2026/09-golosos/notas.md) ·
[Capítulo 10. Matroides](../../../Lectures/2026/10-matroides/notas.md) ·
[Capítulo 11. Programación dinámica](../../../Lectures/2026/11-dp-arboles-subconjuntos/notas.md)

## 1. Independencia, intercambio y cardinalidad

Según los axiomas del capítulo 10, §3, el vacío cumple (I1) y quitar intervalos
mantiene la compatibilidad, lo que da (I2). Para (I3), tomemos
$A=\{[1,3)\}$ y $B=\{[0,2),[2,4)\}$. Los dos intervalos de $B$ se tocan solo en
el extremo $2$, excluido del primero, así que $B$ es independiente. Aunque
$|A|<|B|$, ambos intervalos de $B$ se solapan con $[1,3)$. Ninguno se puede
agregar a $A$, por lo que falla (I3). Algunas colecciones sí forman un matroide, por
ejemplo si ningún par se solapa. La afirmación es que no lo es en general, y para eso
basta un contraejemplo.

El Teorema 2 del capítulo 10 afirma que **existe** una asignación de pesos para la
cual falla el algoritmo que examina los elementos por peso decreciente y agrega
cada uno si conserva la independencia. El ejercicio 6 del capítulo 9 maximiza
cardinalidad, equivalente a dar peso $1$ a todos, usando un criterio concreto
para ordenar los intervalos. El intercambio de ese ejercicio reemplaza el
primer intervalo de una solución óptima por uno que termina a más tardar, y deja
sitio para los restantes.

No hay contradicción porque el teorema habla de otro algoritmo, el que ordena por
peso, y solo dice que falla para algunos pesos. Terminar primero ordena por final y
resuelve un único caso, el de pesos iguales. Con el par $A$, $B$ anterior, la
construcción del teorema da peso $3$ a $[1,3)$ y $2$ a los otros dos, que es la
primera instancia de la sección 2.

## 2. Dos reglas que fallan con pesos

| regla | intervalos y pesos | elección golosa | óptimo |
|---|---|---|---|
| mayor peso primero | $[0,2)$ pesa $2$, $[1,3)$ pesa $3$, $[2,4)$ pesa $2$ | $\{[1,3)\}$, peso $3$ | $\{[0,2),[2,4)\}$, peso $4$ |
| menor final primero | $[0,2)$ pesa $1$, $[1,3)$ pesa $5$ | $\{[0,2)\}$, peso $1$ | $\{[1,3)\}$, peso $5$ |

En la primera instancia, el único intervalo de mayor peso excluye ambos intervalos
compatibles entre sí. En la segunda, los finales son distintos y solo cabe elegir
un intervalo. Los dos ejemplos determinan la primera elección sin empates.

## 3. Estado, frontera y recurrencia

Ordenamos los intervalos no vacíos por final no decreciente y los numeramos desde
$1$. Sea $D[j]$ el peso máximo entre los primeros $j$ intervalos, con $D[0]=0$.
Para cada $j$ calculamos

$$p(j)=\max\bigl(\{i<j : f_i\le s_j\}\cup\{0\}\bigr).$$

Si un intervalo no vacío anterior a $j$ es compatible con $j$, tiene que terminar
a más tardar en $s_j$. La otra posibilidad, empezar en $f_j$ o después, implicaría
que termina después de $f_j$ y no sería anterior en el orden. Recíprocamente, todo
intervalo del prefijo hasta $p(j)$ termina a más tardar en $s_j$ y es compatible
con $j$. Por tanto, al tomar $j$, la frontera en el sentido del capítulo 11, §1, es
el índice $p(j)$: basta saber hasta qué prefijo se puede elegir.

La recurrencia es

$$D[j]=\max\{D[j-1],\,w_j+D[p(j)]\}.$$

Demostramos por inducción sobre $j$, como en el capítulo 11, §4, que $D[j]$ así
calculado es el peso máximo entre los primeros $j$ intervalos. Para $j=0$ solo está el
conjunto vacío.

*Cota superior.* Sea $S$ un conjunto independiente entre los primeros $j$. Si
$j\notin S$, pesa a lo sumo $D[j-1]$. Si $j\in S$, los demás son compatibles con $j$ y
están entre los primeros $p(j)$. Por herencia, $S\setminus\{j\}$ es independiente y
pesa a lo sumo $D[p(j)]$, así que $S$ pesa a lo sumo $w_j+D[p(j)]$.

*Alcanzabilidad.* Un óptimo de los primeros $j-1$ es válido para $j$ y pesa $D[j-1]$.
Un óptimo de los primeros $p(j)$ sigue siendo independiente al agregar $j$, porque
todos terminan a más tardar en $s_j$, y el resultado pesa $w_j+D[p(j)]$. $\square$

Guardar la decisión de cada estado permite reconstruir los intervalos saltando a $j-1$
o a $p(j)$. El ordenamiento toma $O(n\log n)$, las búsquedas binarias de los
predecesores toman $O(n\log n)$ en total, y llenar y recorrer la tabla toma $O(n)$. El
espacio es $O(n)$. Si la entrada admite intervalos vacíos $[s_i,s_i)$, se agregan por
separado. Son compatibles con todos y sus pesos son no negativos.

## 4. Verificación numérica

El cuaderno [`ejercicio-04.ipynb`](ejercicio-04.ipynb) comprueba las elecciones
golosas de la tabla. Compara la programación dinámica con un oráculo que enumera
subconjuntos en 1 287 instancias, incluidos intervalos que comparten finales, que
se tocan o que son vacíos. También verifica la cardinalidad del goloso por menor
final con pesos unitarios. Python 3 y `matplotlib` permiten reproducir los
resultados y la figura.

![Figura 1](ejercicio-04.png)

*Figura 1. En cada instancia, se comparan los intervalos elegidos por la regla
golosa y por la solución óptima.*

## 5. Conclusiones

El primer final disponible es un criterio suficiente para maximizar cardinalidad.
Con pesos, la recurrencia compara conservar el óptimo anterior con tomar el
intervalo actual y combinarlo con el mejor prefijo compatible.
