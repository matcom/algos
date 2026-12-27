# Ejercicio 4: selección de intervalos con pesos

> 4. **[demostración]** (capítulos 9, 10 y 11) Hay $n$ intervalos $[s_i, f_i)$, y llamamos
>    independiente a un conjunto de intervalos que no se solapan dos a dos. (a) Demuestra
>    que es un sistema de independencia y que no es un matroide. (b) El ejercicio 6 del
>    capítulo 9 demuestra que tomar el que termina primero da la mayor cantidad de
>    intervalos. ¿Por qué eso no contradice el Teorema 2 del capítulo 10? (c) Ahora cada
>    intervalo tiene un peso $w_i \ge 0$. Da una instancia donde el goloso por peso
>    falla y otra donde falla el que termina primero. (d) Resuelve el caso con pesos con
>    una programación dinámica: di el estado, la recurrencia, demuestra el principio de
>    optimalidad para ese estado como en el capítulo 11, §4, y da el costo.

**Código:** [`ejercicio-04.py`](ejercicio-04.py). Comprueba los dos ejemplos de
(c) y compara la programación dinámica con la enumeración de todos los
subconjuntos en 450 casos de hasta ocho intervalos.

**Resultado.** La familia de conjuntos compatibles puede violar el axioma de
aumento. Con pesos, ambos golosos pueden fallar. El peso máximo se calcula
en $O(n\log n)$ tiempo y $O(n)$ espacio.

**Intuición.** Si fijamos el último intervalo de la solución, solo nos quedan
por considerar los que terminan a tiempo para dejarle sitio. Ordenados por
fin, esos intervalos forman un prefijo.

## (a) El axioma de aumento

El vacío es independiente (I1). Al quitar intervalos de un conjunto
independiente, cada par que queda ya era compatible (I2). Tenemos un sistema
de independencia.

Tomemos $A=\{[0,2)\}$ y $B=\{[0,1),[1,2)\}$. Los dos intervalos de $B$ son
compatibles porque el primero excluye el extremo $1$. Aunque $|A|<|B|$,
ningún elemento de $B$ se puede agregar a $A$: ambos se solapan con
$[0,2)$. Falla (I3), así que en general el sistema no es un matroide.

## (b) Qué garantiza cada teorema

El Teorema 2 del capítulo 10 asegura que **existe** una asignación de pesos
no negativos para la cual el goloso por peso decreciente falla. Maximizar la
cantidad corresponde a la asignación particular $w_i=1$ para todo $i$.
Todos empatan en peso y el capítulo 9 da un desempate óptimo para ese caso:
elegir primero el que termina antes.

## (c) Dos contraejemplos

- **Por peso decreciente.** En (a), demos peso $3$ al intervalo largo y $2$
  a cada corto. El goloso toma el largo y se queda con $3$. Si lo descartamos
  podemos tomar los dos cortos, que suman $4$, el óptimo. Aquí elegir por fin
  sí obtiene $4$: empieza por $[0,1)$ y todavía cabe $[1,2)$.
- **Por fin creciente.** Demos peso $1$ a $[0,1)$ y $5$ a $[0,2)$. Solo cabe
  uno. El primero en terminar vale $1$, mientras que el goloso por peso
  obtiene el óptimo, $5$.

## (d) Decidir si tomamos el último

Numeramos los intervalos de $1$ a $n$ por fin no decreciente. Suponemos
$s_i<f_i$. Sea $D(i)$ el peso máximo de un conjunto independiente entre
los primeros $i$ intervalos. Definimos

$$
p(i)=\max\bigl(\{0\}\cup\{j<i:f_j\le s_i\}\bigr).
$$

Para $j<i$, el intervalo $j$ no puede empezar después de que termine $i$,
pues $s_j<f_j\le f_i$. Por tanto, es compatible con $i$ exactamente cuando
$f_j\le s_i$. Esto incluye la igualdad y explica por qué los compatibles
anteriores son precisamente los primeros $p(i)$.

Consideremos una solución óptima del prefijo de tamaño $i$.

- Si omite $i$, debe ser óptima para los primeros $i-1$. Una solución mejor
  de ese prefijo también mejoraría la que escogimos.
- Si incluye $i$, al quitarlo queda una solución del prefijo de tamaño
  $p(i)$. Si hubiera otra de mayor peso en ese prefijo, podríamos sustituir
  la que quedó y volver a añadir $i$ sin crear solapamientos. Mejoraríamos
  el óptimo, una contradicción.

Este es el principio de optimalidad para el estado elegido. Ambas opciones
son realizables: podemos conservar un óptimo del primer prefijo o añadir $i$
a uno del segundo. De ahí que

$$
D(0)=0,\qquad D(i)=\max\{D(i-1),\,w_i+D(p(i))\}.
$$

Llenamos la tabla en orden creciente y devolvemos $D(n)$. Ordenar cuesta
$O(n\log n)$. En cada paso, `bisect_right` cuenta por búsqueda binaria
cuántos fines anteriores son menores o iguales que $s_i$ en $O(\log n)$
tiempo. Las dos consultas a la tabla y el máximo cuestan $O(1)$. En total
usamos $O(n\log n)$ tiempo y $O(n)$ espacio para los intervalos ordenados,
los fines y la tabla.
