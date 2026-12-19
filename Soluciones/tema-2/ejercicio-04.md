# Ejercicio-04: intervalos sin solapes, matroides y programación dinámica 

 Enunciado:Hay $n$ intervalos $[s_i, f_i)$, y llamamos
   independiente a un conjunto de intervalos que no se solapan dos a dos. (a) Demuestra
   que es un sistema de independencia y que no es un matroide. (b) El ejercicio 6 del
   capítulo 9 demuestra que tomar el que termina primero da la mayor cantidad de
   intervalos. ¿Por qué eso no contradice el Teorema 2 del capítulo 10? (c) Ahora cada
   intervalo tiene un peso $w_i \ge 0$. Da una instancia donde el goloso por peso
   falla y otra donde falla el que termina primero. (d) Resuelve el caso con pesos con
   una programación dinámica: di el estado, la recurrencia, demuestra el principio de
   optimalidad para ese estado como en el capítulo 11, §4, y da el costo.

El código está en ejercicio-04.py.

**Convención.** Los intervalos son semiabiertos y no vacíos ($s_i < f_i$). Dos intervalos
se **solapan** si $s_i < f_j$ y $s_j < f_i$. Entonces $[0,3)$ y $[3,6)$ **no** se solapan:
uno puede empezar justo donde termina el otro.

## 1. La idea

El ejercicio junta tres capítulos sobre un mismo problema, y la idea es ver qué
herramienta le sirve a cada versión:

- **Sin pesos** (solo contar intervalos), el goloso por el que termina primero funciona
  (capítulo 9), aunque los intervalos **no** forman un matroide. Por eso el Teorema 1
  del capítulo 10 no es el que lo explica.
- **Con pesos**, ningún goloso simple funciona. Al no ser matroide, el Teorema 2 del
  capítulo 10 dice que hay pesos que rompen el goloso, y se pueden construir.
- Entonces hay que pensar el estado. Si se ordenan los intervalos por su final, la
  decisión sobre el último intervalo $j$ parte el problema en dos: o no se toma $j$ y se
  sigue con los $j - 1$ primeros, o se toma $j$ y lo único que queda del pasado es el
  prefijo de intervalos que terminan antes de que $j$ empiece. Esa frontera es el estado,
  como en el capítulo 11, y sale una recurrencia de una línea.

## 2. (a) Es un sistema de independencia y no es un matroide 

Sea $E = \{1, \dots, n\}$ el conjunto de intervalos y $\mathcal I$ la familia de
subconjuntos sin solapes.

**Es un sistema de independencia.**

- **(I1)** $\emptyset \in \mathcal I$: no hay ningún par que se solape.
- **(I2) Herencia.** Si $B \in \mathcal I$ y $A \subseteq B$, todo par de $A$ es un par
  de $B$, que no se solapa. Entonces $A \in \mathcal I$.

**No es un matroide.** Basta un ejemplo donde falle (I3). Tomamos
$$A = \{[0, 10)\}, \qquad B = \{[1, 2),\ [3, 4)\}.$$
Los dos son independientes ($B$ tiene un solo par, y $[1,2)$ termina antes de que empiece
$[3,4)$) y $|A| = 1 < 2 = |B|$. Pero $B \setminus A = B$, y los dos intervalos de $B$
están dentro de $[0, 10)$, así que se solapan con el de $A$. Ningún $e \in B \setminus A$
cumple $A \cup \{e\} \in \mathcal I$. Eso es exactamente la falla de (I3). $\square$

Es el mismo tipo de falla que el del diamante del capítulo 10, §3: un independiente
**grande** hecho de piezas chicas que no se pueden pasar a otro independiente más
chico. Un intervalo largo "tapa" muchos cortos. `violacion_I3` del programa lo encuentra
por fuerza bruta, y las propiedades (I1) e (I2) se comprueban en 200 instancias
aleatorias de 6 intervalos.

## 3. (b) Por qué no contradice el Teorema 2 

Parece que sí: los intervalos no son un matroide, el Teorema 2 dice que el goloso falla,
y sin embargo el que termina primero es óptimo. La salida es leer bien qué dice el
teorema, que tiene tres cuantificadores.

**Teorema 2 (capítulo 10, §6).** Si $(E, \mathcal I)$ no es un matroide, **existe** una
función de peso $w \ge 0$ para la que **el goloso por peso** no es óptimo.

Hay tres cosas que el teorema no dice.

1. **No dice "para todo peso".** Dice que existe uno, y la demostración lo construye a
   partir del par $(A, B)$ que rompe (I3): $w = a + 2$ en $A$, $a + 1$ en $B \setminus A$
   y 0 en el resto. En nuestro ejemplo, $a = 1$, y los pesos son $3, 2, 2$. El conteo
   de intervalos es otro peso: $w \equiv 1$. El teorema no lo toca.
2. **Habla del goloso del capítulo 10**, que recorre los elementos **de mayor a menor
   peso** y pregunta al oráculo. Con $w \equiv 1$ todos empatan y el orden queda a
   criterio de quien implemente. El goloso del ejercicio 6 del capítulo 9 es otro
   algoritmo: ordena por **final**, que no es el peso del problema (el objetivo es contar).
3. **Es una afirmación sobre ese algoritmo**, no sobre el problema. El teorema no
   dice que no haya algún orden que funcione para cierto peso. Dice que ordenar por peso
   no basta para todo $w$.

Lo comprobamos con el programa sobre el ejemplo de (a):

| algoritmo                                              | resultado | óptimo |
|--------------------------------------------------------|----------:|-------:|
| goloso por peso, con los pesos $3, 2, 2$ del Teorema 2 | 3         | 4      |
| con peso 1, ordenando por final                        | 2         | 2      |
| con peso 1, tomando primero el largo (orden de la entrada) | 1     | 2      |

La primera fila es el teorema: el goloso toma $[0,10)$ con peso 3, rechaza los otros dos,
y pierde contra $B$ que pesa 4. La tercera fila muestra que con $w \equiv 1$ el goloso
**por peso** puede fallar también (por los empates). Lo que hace funcionar el ejercicio 6
no es la ausencia de falla de (I3), sino **el orden**: ordenar por final es lo que
permite el intercambio, y ese orden no sale del objetivo (contar), sino de la estructura de los intervalos.

Entonces no hay contradicción: el Teorema 2 es consistente con que el conteo se resuelva
con un goloso de orden especial. Lo que **sí** nos dice es que, al agregar pesos, hay
que esperar problemas, y eso es lo que pasa en (c).

## 4. (c) Dos instancias donde falla cada goloso 

**El goloso por peso falla.** Es el del Teorema 2 con los pesos de la §3:
$$[0, 10) \text{ con } w = 3, \qquad [1, 2) \text{ con } w = 2, \qquad [3, 4) \text{ con } w = 2.$$
El goloso toma el de peso 3, rechaza los otros dos y devuelve 3. El óptimo toma los dos
cortos y pesa $2 + 2 = 4$.

**El que termina primero falla.**
$$[0, 2) \text{ con } w = 1, \qquad [1, 10) \text{ con } w = 10.$$
Los dos se solapan. El que termina primero es $[0, 2)$, que pesa 1, y descarta el otro.
El óptimo es $[1, 10)$, que pesa 10. Para este goloso el peso no existe, y basta un
intervalo muy valioso que termina tarde para que pierda. Es lo que el ejercicio 6 del
capítulo 9 no cubría: ahí todos pesan igual.

Las dos instancias las confirma el programa: goloso por peso 3 contra óptimo 4, y goloso
por final 1 contra óptimo 10. Y no son casos raros. En 500 instancias aleatorias con
hasta 10 intervalos y pesos entre 1 y 9, el goloso por peso fue peor que el óptimo en 71 y
el de final en 259.

## 5. (d) La programación dinámica

### 5.1 El estado y la recurrencia 

Ordenamos los intervalos por final no decreciente, $f_1 \le f_2 \le \dots \le f_n$, y
los numeramos $1, \dots, n$ en ese orden. Para cada $j$ definimos
$$p(j) = \max\{\, i < j : f_i \le s_j \,\} \quad (\text{y } p(j) = 0 \text{ si no hay}).$$
Es el último intervalo, en ese orden, que cabe antes de $j$.

El **estado** es
$$\mathrm{OPT}(j) = \text{el peso máximo de un conjunto independiente formado por intervalos de } \{1, \dots, j\}.$$
La recurrencia es
$$\mathrm{OPT}(0) = 0, \qquad \mathrm{OPT}(j) = \max\big(\mathrm{OPT}(j-1),\ \ w_j + \mathrm{OPT}(p(j))\big).$$
La respuesta es $\mathrm{OPT}(n)$. Se reconstruye hacia atrás: en $j$, si
$w_j + \mathrm{OPT}(p(j)) > \mathrm{OPT}(j-1)$ se toma $j$ y se salta a $p(j)$, y si no se
pasa a $j - 1$.

**Cómo se le ocurre a uno.** Es la pregunta del capítulo 11, §1: ¿qué le tiene que
contar la parte ya resuelta al resto? Si decidimos sobre el último intervalo $j$, el
pasado solo importa por lo que **deja libre**. Si no tomamos $j$, no hay restricción, y
el pasado son los $j - 1$ primeros. Si tomamos $j$, el pasado válido son los intervalos
que no se solapan con $j$, y gracias al orden por final, esos forman un **prefijo**:
los $p(j)$ primeros. Si el estado fuera "el conjunto que ya elegimos" habría $2^n$
estados. Con el orden por final, la frontera es un solo número.

### 5.2 La demostración

Sigue la forma del capítulo 11, §4: un lema sobre la estructura y después el teorema,
con cota superior y alcanzabilidad.

**Lema (la frontera).** Sea $j \in \{1, \dots, n\}$.

- (a) Para $i < j$: $i$ no se solapa con $j$ si y solo si $i \le p(j)$.
- (b) Si $S$ es independiente dentro de $\{1, \dots, j\}$ y $j \in S$, entonces
  $S \setminus \{j\}$ es independiente dentro de $\{1, \dots, p(j)\}$.
- (c) Si $S'$ es independiente dentro de $\{1, \dots, p(j)\}$, entonces $S' \cup \{j\}$ es
  independiente.

*Demostración.* (a) Si $i \le p(j)$, entonces $f_i \le f_{p(j)} \le s_j$ por el orden y
por la definición de $p(j)$, así que $i$ termina antes de que $j$ empiece y no se
solapan. Si $p(j) < i < j$, por la maximalidad de $p(j)$ se tiene $f_i > s_j$. Además
$s_i < f_i \le f_j$ por el orden. Entonces $s_j < f_i$ y $s_i < f_j$, que es solaparse.

(b) Por (I2), $S \setminus \{j\}$ es independiente, y todos sus elementos son menores
que $j$ y no se solapan con $j$, porque $S$ es independiente. Por (a), cada uno es
$\le p(j)$.

(c) Los elementos de $S'$ no se solapan entre sí, y por (a) ninguno se solapa con $j$.
$\square$

**Teorema (principio de optimalidad).** Para todo $j$, el valor $\mathrm{OPT}(j)$ de la
recurrencia es el peso máximo de un independiente dentro de $\{1, \dots, j\}$.

*Demostración.* Por inducción sobre $j$. Para $j = 0$ el único conjunto es el vacío y
pesa 0. Supongamos el enunciado para todo valor menor que $j$. Sea $S$ un independiente
de peso máximo dentro de $\{1, \dots, j\}$.

*Cota superior: $w(S) \le$ lo que dice la recurrencia.* Hay dos casos.

- Si $j \notin S$, entonces $S$ es independiente dentro de $\{1, \dots, j-1\}$, y
  $w(S) \le \mathrm{OPT}(j-1)$ por hipótesis de inducción.
- Si $j \in S$, por el lema (b) $S \setminus \{j\}$ es independiente dentro de
  $\{1, \dots, p(j)\}$, y como $p(j) < j$, por hipótesis de inducción
  $w(S) = w_j + w(S \setminus \{j\}) \le w_j + \mathrm{OPT}(p(j))$.

En los dos casos $w(S) \le \max(\mathrm{OPT}(j-1),\ w_j + \mathrm{OPT}(p(j)))$.

*Alcanzabilidad: la recurrencia se logra con un conjunto de verdad.*

- Sea $S_1$ un independiente óptimo dentro de $\{1, \dots, j-1\}$, que pesa
  $\mathrm{OPT}(j-1)$ por hipótesis. También es un independiente dentro de
  $\{1, \dots, j\}$.
- Sea $S_2$ un independiente óptimo dentro de $\{1, \dots, p(j)\}$, que pesa
  $\mathrm{OPT}(p(j))$. Por el lema (c), $S_2 \cup \{j\}$ es independiente, y pesa
  $w_j + \mathrm{OPT}(p(j))$.

Hay entonces conjuntos factibles que alcanzan cada uno de los dos términos, y el mayor de
los dos es lo que dice la recurrencia. Por la cota superior, no hay uno mejor. $\square$

El paso que se salta fácil es el lema (a), la mitad "solo si": que los incompatibles con
$j$ sean **todo** el segmento $p(j) < i < j$ y que no haya intervalos compatibles
escondidos ahí. Es el que usa que se ordenó por **final** y no por inicio. Con otro orden,
los compatibles con $j$ no forman un prefijo y el estado "un solo número" es falso.
(Fíjate además que en la demostración no se usó $w \ge 0$; sirve para pesos de cualquier
signo, y un intervalo con peso negativo simplemente no se toma.)

**Por qué el goloso de final sí funciona sin pesos.** Con $w \equiv 1$ la DP da
$\mathrm{OPT}(j) = \max(\mathrm{OPT}(j-1),\ 1 + \mathrm{OPT}(p(j)))$, y el programa
comprueba en 500 instancias que coincide con el goloso del capítulo 9 y con la fuerza
bruta.

### 5.3 El costo

**Tiempo.**

- Ordenar por final: $O(n \log n)$.
- Calcular $p(j)$ para todo $j$: como los finales ya están ordenados, $p(j)$ es el
  número de los primeros $j - 1$ finales que son $\le s_j$, y eso es una búsqueda
  binaria (`bisect_right`): $O(\log n)$ por intervalo, $O(n \log n)$ en total.
- Llenar la tabla: $n$ entradas, cada una con un `max` de dos términos que cuesta $O(1)$.
  Total $O(n)$.
- Reconstruir: cada paso baja $j$ al menos en 1, así que a lo sumo $n$ pasos: $O(n)$.

El total es $O(n \log n)$, dominado por el ordenamiento y las búsquedas. Una vez
ordenado, lo demás es $O(n)$. El estado tiene $n + 1$ valores y cada uno se
calcula en $O(1)$, sin la tabla de $2^n$ del enfoque ingenuo.

**Espacio.** Se guardan el arreglo ordenado, los finales, $p$ y $\mathrm{OPT}$, todos de
longitud $O(n)$, y la lista de elegidos, a lo sumo $n$. Total $O(n)$. El recorrido es
**iterativo**: la versión recursiva de $\mathrm{OPT}$ llega a profundidad $n$ en un
caso como el de intervalos encadenados, y en Python se corta en 1 000 (el mismo aviso del
capítulo 11, §4).

**Medición.** `dp_pesos` con intervalos aleatorios:

| $n$        | segundos |
|-----------:|---------:|
| $10^4$     | 0,01     |
| $10^5$     | 0,14     |
| $10^6$     | 2,11     |

Crece un poco más rápido que lineal, que es lo que se espera de $n \log n$ (con un
factor grande por ser Python y por el ordenamiento de tuplas).


## Resumen 
- Los conjuntos de intervalos sin solapes cumplen (I1) e (I2), pero no (I3):
  $A = \{[0,10)\}$ y $B = \{[1,2), [3,4)\}$.
- El Teorema 2 dice que **existe** un peso que rompe el goloso **por peso**. El conteo
  ($w \equiv 1$) y el orden por final no son eso, y no hay contradicción: lo que
  funciona en el ejercicio 6 del capítulo 9 es un orden elegido por la estructura de los
  intervalos, no por el peso del objetivo.
- Con pesos fallan los dos golosos: el de peso en $\{[0,10)_3, [1,2)_2, [3,4)_2\}$
  (3 contra 4) y el de final en $\{[0,2)_1, [1,10)_{10}\}$ (1 contra 10).
- Ordenados por final, con $p(j)$ el último que cabe antes de $j$:
  $\mathrm{OPT}(j) = \max(\mathrm{OPT}(j-1),\ w_j + \mathrm{OPT}(p(j)))$.
- La optimalidad sale del lema de la frontera (los compatibles con $j$ son el prefijo
  $\{1, \dots, p(j)\}$) más cota superior y alcanzabilidad.
- Costo: $O(n \log n)$ en tiempo (orden y búsquedas, lo demás $O(n)$) y $O(n)$ en espacio.


