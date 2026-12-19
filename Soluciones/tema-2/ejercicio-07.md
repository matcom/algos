# Ejercicio-07: el goloso "mayor peso, borra a los vecinos" en un árbol 

Enunciado : Para el conjunto independiente de peso
   máximo en un árbol se propone el goloso "toma el vértice de mayor peso, borra a sus
   vecinos y repite". (a) En un camino de tres vértices, encuentra los conjuntos $A$ y
   $B$ donde falla (I3), construye los pesos del Teorema 2 del capítulo 10, y compara
   lo que da el goloso con lo que da la recurrencia del capítulo 11, §3. (b) Construye
   una familia de árboles donde el goloso obtiene una fracción del óptimo tan chica como
   se quiera. (c) Las estrellas no atraparon el error plantado del capítulo 11, §5.
   ¿Atrapan a este goloso? ¿Por qué la respuesta es distinta?

El código está en ejercicio-07.py.

El árbol tiene $n$ vértices numerados de modo que el padre de $v$ es menor
que $v$ (el vértice 0 es la raíz), y cada vértice tiene un peso $w(v) > 0$. Un conjunto
de vértices es independiente si no tiene dos vecinos. $T_v$ es el subárbol que cuelga
de $v$.

## 1. Idea

El problema se puede ver de dos maneras, y el ejercicio las pone una contra la otra:

- **Como un sistema de independencia.** Los conjuntos independientes del árbol cumplen
  (I1) e (I2), y el goloso "mayor peso primero, y me quedo con él si sigue siendo
  independiente" es el goloso de siempre sobre ese sistema. Si el sistema no es un
  matroide, el Teorema 2 dice que hay pesos que lo rompen, y vamos a construirlos.
- **Como una recurrencia.** Cada subárbol le cuenta a su padre **dos** números, el mejor
  conjunto con la raíz del subárbol y el mejor sin ella, y con eso se resuelve en $O(n)$.

La diferencia es lo que decide cada uno. El goloso se compromete con el vértice más
pesado sin mirar lo que bloquea. La recurrencia pesa los dos casos en cada vértice. Un
vértice con muchos vecinos bloquea muchos de golpe, y por eso la falla más simple es una
estrella: un centro un poco más pesado que cada hoja pero mucho más liviano que todas
las hojas juntas.

## 2. El goloso es el goloso por peso 

Antes de nada hay que ver que "toma el de mayor peso, borra a sus vecinos y repite" es el
goloso por peso con el oráculo de independencia. Desempatamos los pesos iguales por el
índice, igual en los dos.

**Lema.** El algoritmo del enunciado y el que recorre los vértices de mayor a menor peso
(desempate por índice), tomando a $v$ si no tiene ningún vecino ya tomado, devuelven el
mismo conjunto.

*Demostración.* Por inducción sobre el número de pasos. En cada paso del enunciado se
toma, entre los vértices que **quedan**, el primero en el orden de peso. Un vértice
queda si no fue tomado ni borrado, y se borra solo cuando es vecino de uno tomado. Un
vértice que el segundo algoritmo rechaza es uno con un vecino ya tomado, que es
exactamente un vértice borrado. Y uno que el segundo algoritmo acepta no tiene ningún
vecino tomado, es decir, no fue borrado. Entonces los dos toman, en el mismo orden, los
mismos vértices. 

El programa lo comprueba: `goloso` (el recorrido ordenado) y `goloso_ingenuo` (el
enunciado al pie de la letra, buscando el máximo cada vez) devuelven el mismo conjunto en
1 000 árboles aleatorios. Siempre es un conjunto independiente, y nunca pesa más que el
óptimo.

## 3. La recurrencia: lo que se compara 

Sean $\text{tom}(v)$ el peso del mejor conjunto independiente de $T_v$ que contiene a
$v$, y $\text{no}(v)$ el del mejor que no lo contiene. Si $v$ está, ningún hijo puede
estar, pero lo que hay debajo de cada hijo sí. Si $v$ no está, cada hijo elige lo que le
convenga:
$$\text{tom}(v) = w(v) + \sum_{c \text{ hijo de } v} \text{no}(c), \qquad \text{no}(v) = \sum_{c \text{ hijo de } v} \max\big(\text{tom}(c), \text{no}(c)\big).$$
En una hoja, $\text{tom} = w(v)$ y $\text{no} = 0$. La respuesta es
$\max(\text{tom}(0), \text{no}(0))$.

**Correctitud.** Se apoya en un lema sobre la estructura.

**Lema (la frontera).** Sea $v$ con hijos $c_1, \dots, c_k$. (a) Si $S$ es independiente
en $T_v$, cada $S \cap T_{c_i}$ es independiente en $T_{c_i}$. (b) Si $S_i$ es
independiente en $T_{c_i}$ para cada $i$, la unión $S_1 \cup \dots \cup S_k$ es
independiente en $T_v$, y lo sigue siendo al agregar $v$ siempre que ningún $c_i$ esté en
su $S_i$.

*Demostración.* (a) Un subconjunto de un independiente es independiente, y las aristas de
$T_{c_i}$ son aristas de $T_v$. (b) Toda arista de $T_v$ está dentro de un $T_{c_i}$ o es
una arista $v c_i$. No hay aristas entre subárboles de hijos distintos, porque cerrarían
un ciclo con $v$. La unión solo podría violar la independencia en una arista $v c_i$, y
eso exige que $v$ y $c_i$ estén los dos. $\square$

**Teorema.** Para todo $v$, $\text{tom}(v)$ y $\text{no}(v)$ son los pesos de los mejores
conjuntos independientes de $T_v$ con $v$ y sin $v$.

*Demostración.* Por inducción sobre la altura de $T_v$. En una hoja, el único conjunto
con $v$ es $\{v\}$ y el único sin $v$ es el vacío. Supongamos el enunciado para los hijos.

*no(v), cota superior.* Sea $S$ el mejor independiente de $T_v$ sin $v$. Por el lema (a),
$S \cap T_{c_i}$ es independiente, y contiene o no contiene a $c_i$: en el primer
caso pesa a lo sumo $\text{tom}(c_i)$ y en el segundo a lo sumo $\text{no}(c_i)$, por
hipótesis de inducción. En los dos casos, a lo sumo $\max(\text{tom}(c_i), \text{no}(c_i))$.
Como $v \notin S$, $S$ es la unión disjunta de esos pedazos y pesa a lo sumo la suma.
*Alcanzabilidad:* en cada $T_{c_i}$ se toma el mejor conjunto, con o sin $c_i$, el que
pese más. Por el lema (b) la unión es independiente, no contiene a $v$ y pesa la suma.

*tom(v).* Igual, con dos cambios. Como $v \in S$, ningún $c_i$ está en $S$, así que cada
pedazo pesa a lo sumo $\text{no}(c_i)$. Para alcanzar la cota se agrega $v$ a la unión de
los mejores conjuntos sin $c_i$, cosa que el lema (b) permite. $\square$

El paso que se salta es el de "contiene o no contiene a $c_i$" en la fórmula de
$\text{no}(v)$: cuando $v$ no está, el hijo queda libre. Lo vamos a necesitar en (c).

**Costo.** Cada vértice aparece una vez como hijo, así que las dos sumas recorren
$n - 1$ términos en total: $O(n)$ de tiempo, con la reconstrucción incluida, y $O(n)$ de
espacio. Todo algoritmo tiene que mirar todos los pesos (cambiar el de un vértice no
mirado puede cambiar la respuesta), así que $O(n)$ es lo mejor posible. La versión
recursiva se pasa del límite de recursión de Python (1 000) con un camino largo, así
que la implementación es iterativa: como el padre es menor que el hijo, recorrer los
vértices de mayor a menor calcula cada hijo antes que su padre.

## 4. (a) El camino de tres vértices

Sea el camino $0 - 1 - 2$. Sus conjuntos independientes son
$$\emptyset,\ \{0\},\ \{1\},\ \{2\},\ \{0, 2\}.$$
(I1) y (I2) se cumplen: el vacío es independiente, y un subconjunto de un independiente
también lo es.

**(I3) falla.** Sean $A = \{1\}$ y $B = \{0, 2\}$. Los dos son independientes y
$|A| = 1 < 2 = |B|$. Pero $B \setminus A = \{0, 2\}$, y tanto $A \cup \{0\} = \{0, 1\}$
como $A \cup \{2\} = \{1, 2\}$ tienen dos vecinos. Ningún elemento de $B$ se puede agregar
a $A$. $\square$

**Los pesos del Teorema 2.** La construcción pone $a + 2$ en $A$, $a + 1$ en
$B \setminus A$ y 0 en el resto, con $a = |A| = 1$. Acá no sobra ningún vértice:
$$w(1) = 3, \qquad w(0) = w(2) = 2.$$

**El goloso.** Toma el vértice 1 (peso 3, el mayor) y borra a sus vecinos 0 y 2. No queda
nada. Devuelve $\{1\}$ con peso **3**.

**La recurrencia.** Con raíz en 0:

| vértice | peso | tom | no |
|--------:|-----:|----:|---:|
| 2 | 2 | $2$ | $0$ |
| 1 | 3 | $3 + \text{no}(2) = 3$ | $\max(\text{tom}(2), \text{no}(2)) = 2$ |
| 0 | 2 | $2 + \text{no}(1) = 4$ | $\max(\text{tom}(1), \text{no}(1)) = 3$ |

La respuesta es $\max(4, 3) = 4$, y la reconstrucción da $\{0, 2\}$ (la raíz entra porque
$\text{tom}(0) > \text{no}(0)$; el 1 no, porque su padre entró; el 2 entra porque su padre,
el 1, no entró y $\text{tom}(2) > \text{no}(2)$). Es exactamente $B$, que pesa
$2 + 2 = 4$. El programa imprime los mismos números.

**Comparación.** El goloso da 3 y la recurrencia da 4. Es la falla de (I3) hecha número:
el goloso toma el vértice del medio, que es lo que $A$ tiene, y no puede cambiarlo por los
dos extremos que forman $B$.

## 5. (b) Una familia de árboles con fracción tan chica como se quiera

Es la misma idea del camino de tres vértices, que es una estrella con dos hojas, con más
hojas.

**Teorema.** Para todo $\rho > 0$ hay un árbol donde el goloso obtiene menos de $\rho$ veces
el óptimo.

*Demostración.* Sea $h \ge 1$ un entero y $k > 2/\rho$. Sea $E_k$ la estrella con un
centro de peso $h + 1$ y $k$ hojas de peso $h$. El centro es el único de mayor peso (no hay
empates que resolver), así que el goloso lo toma primero y borra a todas las hojas: queda
con $h + 1$. Pero las $k$ hojas forman un conjunto independiente de peso $k\,h$, así que
$\text{óptimo} \ge k\,h$. Entonces
$$\frac{\text{goloso}}{\text{óptimo}} \le \frac{h + 1}{k\,h} \le \frac{2}{k} < \rho. \qquad\square$$

En una estrella los únicos independientes son los subconjuntos de las hojas o el centro
solo, así que el óptimo es exactamente $\max(h + 1,\ k\,h)$, y la fracción es
$\frac{h+1}{k\,h}$ cuando $k \ge 2$. El programa lo mide con dos variantes:

| centro | hoja | $k$ | goloso | óptimo | fracción |
|-------:|-----:|----:|-------:|-------:|---------:|
| 2    | 1    | 2    | 2    | 2        | 1,0000 |
| 2    | 1    | 5    | 2    | 5        | 0,4000 |
| 2    | 1    | 10   | 2    | 10       | 0,2000 |
| 2    | 1    | 100  | 2    | 100      | 0,0200 |
| 2    | 1    | 1000 | 2    | 1000     | 0,0020 |
| 1001 | 1000 | 2    | 1001 | 2000     | 0,5005 |
| 1001 | 1000 | 10   | 1001 | 10000    | 0,1001 |
| 1001 | 1000 | 1000 | 1001 | 1000000  | 0,0010 |

La segunda variante muestra que el problema no es que el centro pese mucho: aunque sea
apenas 0,1 % más pesado que cada hoja, el goloso se queda con una milésima del óptimo
cuando hay mil hojas. Lo que cuenta es **cuánto bloquea** el vértice que elige.

## 6. (c) ¿Atrapan las estrellas a este goloso? 

**Sí, y mucho.** En la variante rota de la recurrencia (que calcula
$\text{no}(v) = \sum_c \text{tom}(c)$, o sea que si no toma $v$ toma a todos sus hijos),
las estrellas no producían ningún fallo. Con el goloso es al revés. Corremos las mismas
ocho baterías (cuatro formas de árbol por dos clases de pesos, 100 árboles de hasta 10
vértices cada una), con el desempate por el índice menor:

| árbol | pesos | goloso | variante rota |
|-------|-------|-------:|-------------:|
| al azar | todos 1 | 26 | 9 |
| al azar | de 1 a 9 | 25 | 28 |
| camino | todos 1 | 0 | 0 |
| camino | de 1 a 9 | 16 | 19 |
| **estrella** | todos 1 | **86** | **0** |
| **estrella** | de 1 a 9 | **27** | **0** |
| altura 2 | todos 1 | 23 | 15 |
| altura 2 | de 1 a 9 | 27 | 30 |

Los números son fallos de cada 100. La fila de las estrellas es la que distingue: 86 y 27
fallos para el goloso, 0 y 0 para la variante rota.

### Cuándo falla exactamente en una estrella 

**Teorema.** En una estrella con centro de peso $w_0$ y hojas de pesos $w_1, \dots, w_k$,
el goloso falla si y solo si toma primero el centro y $\sum_i w_i > w_0$.

*Demostración.* El óptimo es $\max(w_0, \sum_i w_i)$, porque los independientes son el
centro solo o un subconjunto de las hojas, y los pesos son positivos. Si el goloso toma
primero una hoja, borra al centro y después toma todas las demás hojas (no tienen vecinos
entre sí): obtiene $\sum_i w_i$. Y como tomó una hoja antes que el centro, esa hoja pesa
al menos $w_0$, así que $\sum_i w_i \ge w_0$ y obtuvo el óptimo. Si toma primero el
centro, borra a todas las hojas y obtiene $w_0$, que es el óptimo si y solo si
$w_0 \ge \sum_i w_i$. $\square$

El programa comprueba el "si y solo si" en 2 000 estrellas aleatorias.

### Por qué la respuesta es distinta

Las dos fallas son de naturaleza distinta, y por eso las ven árboles distintos.

**La variante rota** falla porque su $\text{no}(v)$ no contempla el caso "el hijo $c$
tampoco está". En la demostración, la cota superior de $\text{no}(v)$ dice que
$S \cap T_{c_i}$ contiene o no contiene a $c_i$, y la variante solo cuenta el primer
caso. Para que eso haga daño hace falta que el óptimo **deje fuera a un vértice y a su
hijo a la vez** para tomar algo más abajo. En una estrella no existe "más abajo": las
hojas no tienen hijos, y las dos únicas opciones razonables son el centro o todas las
hojas, que la variante compara bien. Un camino con pesos $5, 1, 1, 5$ ya lo necesita (el
óptimo son los dos extremos, 10, y la variante da 6), y por eso lo atrapa, pero la
estrella no.

**El goloso** falla porque se compromete con un vértice y borra a todos sus vecinos, y no
mira cuánto bloquea. El daño es proporcional al grado del vértice elegido, y la estrella
tiene el vértice de mayor grado posible. Para que el goloso falle no hace falta
profundidad: basta que haya un vértice más pesado que cada vecino, pero más liviano que
todos juntos, y eso lo da una estrella. Y el caso del camino de tres vértices de (a) es
una estrella con dos hojas.

**Los pesos iguales y los desempates.** Con todos los pesos 1, el goloso falla en 86 de las
100 estrellas, pero eso es mérito del desempate: con el índice menor primero toma el
centro (que es el vértice 0). Si se desempata al revés, con el índice mayor primero, el
goloso toma hojas, y en estas baterías no falla nunca con pesos iguales: 0 fallos en las
cuatro formas de árbol. Con pesos iguales el goloso no es malo, es **frágil**: depende
de una regla de desempate que el enunciado no fija. Con pesos distintos ya no hay
desempate que arregle nada: la estrella con centro de peso $h + 1$ y hojas de peso $h$
(la familia de (b)) falla con cualquier regla, porque el centro es el único de mayor
peso.

## 7. Complejidad temporal y espacial 

| algoritmo | tiempo | espacio |
|-----------|--------|---------|
| goloso del enunciado, buscando el máximo cada vez | $O(n^2)$ | $O(n)$ |
| goloso ordenado, marcando vecinos | $O(n \log n)$ | $O(n)$ |
| recurrencia (tom y no) con reconstrucción | $O(n)$ | $O(n)$ |

**El goloso al pie de la letra** busca el máximo entre los vértices que quedan en cada
paso, $O(n)$ por paso y hasta $n$ pasos: $O(n^2)$.

**El goloso ordenado** (el del Lema de la §2) ordena los vértices por peso, $O(n \log n)$,
y los recorre una vez. Cada vértice tomado marca a sus vecinos como borrados, y la suma de
los grados es $2(n - 1)$, así que todo el marcado cuesta $O(n)$. El espacio es $O(n)$:
las listas de vecinos, el arreglo de borrados y el orden.

**La recurrencia** es $O(n)$ por lo que vimos en la §3.

El goloso cuesta más que la recurrencia y además no es correcto: no tiene ninguna
ventaja. Lo medimos con árboles aleatorios
(el padre de $i$ sale entre los cuatro vértices anteriores):

| $n$ | goloso (s) | recurrencia (s) |
|----:|-----------:|----------------:|
| $10^4$ | 0,01 | 0,01 |
| $10^5$ | 0,09 | 0,08 |
| $10^6$ | 1,48 | 1,15 |

Los dos crecen casi lineal, y a $n = 10^6$ el goloso queda algo atrás por el ordenamiento
(los segundos cambian un poco de una corrida a otra). La recurrencia además resuelve sin
problema un camino de 3 000 vértices (que haría saltar la recursión), con valor 1 500.


## Resumen

- El goloso "mayor peso, borra a los vecinos" es el goloso por peso sobre los conjuntos
  independientes del árbol. Ese sistema no es un matroide: en el camino $0 - 1 - 2$,
  $A = \{1\}$ y $B = \{0, 2\}$ rompen (I3).
- Con los pesos del Teorema 2, $(2, 3, 2)$, el goloso da 3 y la recurrencia de los dos
  valores por vértice da 4.
- Una estrella con un centro de peso $h + 1$ y $k$ hojas de peso $h$ hace que el goloso
  obtenga a lo sumo $2/k$ del óptimo: tan chica como se quiera.
- Las estrellas sí atrapan al goloso (86 y 27 fallos de cada 100, y en general falla
  exactamente cuando toma primero el centro y las hojas suman más), y no atrapaban a la
  variante rota de la recurrencia (0 fallos). La variante rota necesita que el óptimo
  deje fuera a un vértice y a su hijo, y eso exige profundidad; el goloso solo necesita
  un vértice que bloquee mucho.
- Costo: el goloso es $O(n \log n)$ de tiempo y $O(n)$ de espacio, y la recurrencia $O(n)$
  y $O(n)$, que es lo mejor posible.