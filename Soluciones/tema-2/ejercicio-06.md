# Ejercicio-06: tareas con duraciones, el matroide que se rompe 

 Enunciado: En las tareas con plazos del capítulo 10,
   §8, todas duran 1. Ahora la tarea $i$ dura $t_i \ge 1$ y tiene plazo $d_i$, y un
   conjunto es factible si sus tareas se pueden hacer una tras otra terminando cada una
   a tiempo. (a) Con el teorema del retraso máximo del capítulo 9, da un oráculo de
   costo $O(n \log n)$ que decida si un conjunto es factible. (b) Demuestra que los
   conjuntos factibles ya no forman un matroide, con una instancia de tres tareas.
   (c) Construye con el Teorema 2 del capítulo 10 los pesos que hacen fallar al goloso
   en tu instancia, y comprueba que falla. (d) Si todas las tareas duran lo mismo,
   $t_i = t$, ¿se recupera el matroide? Demuéstralo o da un contraejemplo.

El código está en ejercicio-06.py. 

Las tareas se atienden una tras otra desde el instante 0, sin huecos (un
hueco nunca ayuda, porque solo atrasa lo que viene después). La tarea que termina en
$f_i$ llega a tiempo si $f_i \le d_i$. Un conjunto $S$ es factible si existe un
orden de sus tareas donde todas llegan a tiempo, y $\mathcal I$ es la familia de los
conjuntos factibles.

## 1. La idea 

En el capítulo 10, las tareas unitarias con plazos son un matroide (Lema 4), y por
eso el goloso por penalización es óptimo. El ejercicio cambia **una** hipótesis, la
duración, y pregunta qué sobrevive:

- **El oráculo sobrevive.** Para saber si un conjunto es factible no hace falta probar
  órdenes: el teorema del capítulo 9 dice que el plazo más cercano minimiza el retraso
  máximo, y factible es lo mismo que retraso máximo 0.
- **El matroide no sobrevive.** El intercambio (I3) falla con tres tareas: una larga con
  un plazo ajustado contra dos cortas que juntas cuestan menos que ella. Es el mismo
  tipo de falla que el de los intervalos del ejercicio 4: un independiente más chico en
  **cantidad** pero más pesado en **carga**.
- **Entonces el Teorema 2 da pesos que rompen el goloso**, y se construyen a mano.
- **Si todas duran lo mismo, el matroide vuelve.** Con $t_i = t$ la $k$-ésima tarea
  termina en $kt$, y eso es lo mismo que tareas unitarias con plazo $\lfloor d_i/t \rfloor$.
  El problema se reduce al del capítulo 10, §8.

## 2. (a) El oráculo 

**Algoritmo.** Para decidir si $S$ es factible: ordenar $S$ por plazo creciente, atender en
ese orden acumulando las duraciones y responder "no" si alguna tarea termina después de su
plazo.

```python
def factible(S, t, d):
    fin = 0
    for i in sorted(S, key=lambda i: d[i]):
        fin += t[i]
        if fin > d[i]:
            return False
    return True
```

**Teorema.** $S$ es factible si y solo si el orden por plazo creciente deja a todas sus
tareas a tiempo.

*Demostración.* Si el orden por plazo creciente deja a todas a tiempo, $S$ es factible
por definición. Al revés, supongamos que $S$ es factible y sea $O$ un orden donde todas
llegan a tiempo. El retraso de la tarea $i$ es $\ell_i = \max(0, f_i - d_i)$, así que en
$O$ todos los retrasos son 0 y $L(O) = 0$. Miramos $S$ como una instancia del capítulo 9,
§2, con solo las tareas de $S$. Por el teorema del capítulo 9 ("el plazo más cercano
minimiza el retraso máximo"), el orden por plazo creciente $E$ cumple $L(E) \le L(O) = 0$.
Como $L \ge 0$, $L(E) = 0$, es decir $\ell_i = 0$ y por lo tanto $f_i \le d_i$ para toda
tarea de $S$. $\square$

Con empates en el plazo cualquier desempate sirve: por el Lema 1 del capítulo 9, todos
los órdenes sin huecos ni inversiones tienen el mismo retraso máximo. El programa lo prueba
desempatando al azar.

**El paso que se salta.** El teorema del capítulo 9 es sobre una instancia con **todas**
sus tareas obligatorias. Aquí lo aplicamos a $S$ sola, ignorando las tareas fuera de $S$,
y eso es legítimo porque la factibilidad de $S$ no depende de las demás.

**Una forma equivalente.** Sea $C(T) = \sum_{i \in S,\ d_i \le T} t_i$ la carga de las
tareas con plazo a lo sumo $T$. $S$ es factible si y solo si $C(T) \le T$ para todo $T$. Es
el análogo de $N_t(A) \le t$ del capítulo 10 (Lema 3): con duraciones 1, la carga es el
número de tareas. (Si el orden por plazo deja a todas a tiempo, la carga con plazo $\le d_k$
es el instante en que termina la última tarea con ese plazo, que es $\le d_k$. Al revés,
la tarea $k$ del orden termina en una suma de duraciones de tareas con plazo $\le d_k$.)

El programa compara los tres criterios en 1 500 instancias de hasta 6 tareas: el oráculo
de ordenar, la fuerza bruta sobre todos los órdenes, y la condición de carga, siempre dan
lo mismo.

**Costo.** Ordenar $|S| \le n$ tareas es $O(n \log n)$ y el recorrido es $O(n)$:
$O(n \log n)$ de tiempo, $O(n)$ de espacio por la copia ordenada.

## 3. (b) Ya no es un matroide

Primero vemos que **sigue siendo un sistema de independencia**, para que el goloso tenga
sentido.

- **(I1)** $\emptyset$ es factible: no hay tareas.
- **(I2) Herencia.** Si $B$ es factible y se saca una tarea del orden, cada una de las
  que quedan termina en una suma de duraciones que es a lo sumo la de antes, así que
  también llega a tiempo. Entonces todo subconjunto de $B$ es factible.

**La instancia.** Tres tareas:

| tarea | duración $t_i$ | plazo $d_i$ |
|------:|---------------:|------------:|
| 1     | 3              | 3           |
| 2     | 1              | 1           |
| 3     | 1              | 2           |

Con el oráculo de (a):

| conjunto | orden por plazo | terminan en | ¿factible? |
|----------|-----------------|-------------|------------|
| $\{1\}$  | 1               | 3           | sí ($3 \le 3$) |
| $\{2\}$  | 2               | 1           | sí         |
| $\{3\}$  | 3               | 1           | sí         |
| $\{2, 3\}$ | 2, 3          | 1, 2        | sí ($1 \le 1$ y $2 \le 2$) |
| $\{1, 2\}$ | 2, 1          | 1, 4        | no ($4 > 3$) |
| $\{1, 3\}$ | 3, 1          | 1, 4        | no ($4 > 3$) |
| $\{1, 2, 3\}$ | 2, 3, 1    | 1, 2, 5     | no         |

**(I3) falla.** Sean $A = \{1\}$ y $B = \{2, 3\}$. Los dos son factibles y
$|A| = 1 < 2 = |B|$. Pero $B \setminus A = \{2, 3\}$ y ni $A \cup \{2\}$ ni
$A \cup \{3\}$ son factibles. No hay ningún elemento de $B$ que se pueda agregar a $A$.
$\square$

**Dónde se rompe la demostración del capítulo 10.** En el Lema 4 del capítulo 10, la
tarea $x$ que se agrega "sube $N_t$ en 1 para todo $t \ge d_x$", y se compara con $B$
contando tareas: $|B| - N_k(B) > |A| - N_k(A)$ hace que a $B$ le sobre alguna tarea de
plazo mayor que $k$. Con duraciones, agregar $x$ sube la carga $C(t)$ en $t_x$, y lo que
importa es la **carga**, no la cantidad. Aquí $B$ tiene más tareas que $A$, pero $A$ tiene
más carga (3 contra 2). Contar tareas ya no compara lo que hay que comparar.

Lo mismo se ve con un plazo común: si todos los plazos valen $D$, los factibles son los
conjuntos con $\sum t_i \le D$, que es la restricción de una mochila. Una mochila no es un
matroide.

Con tareas al azar (hasta 6, duraciones entre 1 y 4), (I1) e (I2) se cumplen en las 500
instancias y (I3) falla en 37 de ellas.

## 4. (c) Los pesos del Teorema 2 {#ejercicio-06-teorema-2}

La demostración del Teorema 2 (capítulo 10, §6) parte de un par $(A, B)$ que rompe (I3),
con $a = |A|$, y define
$$w(e) = \begin{cases} a + 2 & e \in A, \\ a + 1 & e \in B \setminus A, \\ 0 & \text{en otro caso.}\end{cases}$$
Con $A = \{1\}$ y $B = \{2, 3\}$, $a = 1$ y los pesos son
$$w_1 = 3, \qquad w_2 = 2, \qquad w_3 = 2.$$

**El goloso falla.** El goloso recorre de mayor a menor peso. Toma la tarea 1 (peso 3, y
$\{1\}$ es factible). Después prueba la 2: $\{1, 2\}$ no es factible, la rechaza. Prueba
la 3: $\{1, 3\}$ no es factible, la rechaza. Devuelve $\{1\}$ con peso 3. Pero $\{2, 3\}$
es factible y pesa $2 + 2 = 4$. Es el cálculo de la demostración del teorema:
$w(B) - a(a + 2) = 4 - 3 = 1 \ge c + 1$ con $c = |A \cap B| = 0$.

Dicho con penalizaciones, que es el lenguaje del capítulo 10: el goloso deja sin hacer las
tareas 2 y 3, y paga $2 + 2 = 4$. El horario óptimo hace 2 y 3 a tiempo, deja la 1 para el
final y paga 3.

El programa lo comprueba, con el óptimo calculado sobre todos los subconjuntos: el goloso
da 3 y el óptimo es 4. Con duraciones y pesos al azar (hasta 7 tareas), el goloso no es
óptimo en 6 de 500 instancias: falla poco con datos al azar, pero falla.

## 5. (d) Duraciones iguales 

**Sí se recupera el matroide.**

**Teorema.** Si $t_i = t$ para todo $i$, los conjuntos factibles son los independientes de
un matroide (posiblemente con algún lazo).

*Demostración.* **Paso 1: reducción a tareas unitarias.** Sea $S$ un conjunto con $k$
tareas, y $i_1, \dots, i_k$ el orden por plazo creciente. Como todas duran $t$, la tarea
$m$-ésima termina en $m\,t$. Por el teorema de (a), $S$ es factible si y solo si
$m\,t \le d_{i_m}$ para todo $m$. Como $m$ es entero,
$$m\,t \le d \iff m \le d/t \iff m \le \lfloor d/t \rfloor.$$
Con $d'_i = \lfloor d_i / t \rfloor$, $S$ es factible si y solo si $m \le d'_{i_m}$ para
todo $m$. Esta es la condición de tareas **unitarias** con plazos $d'_i$ (el orden por
$d$ también es no decreciente en $d'$, porque el piso es monótono). Entonces la familia
de factibles coincide con la del capítulo 10, §8, con plazos $d'_i$.

**Paso 2: ajustar a lo que pide el capítulo 10.** Ese capítulo supone plazos en
$\{1, \dots, n\}$. Una tarea con $d'_i \ge n$ se puede bajar a $n$ sin cambiar nada,
porque con $n$ tareas unitarias todo termina a más tardar en $n$. Una tarea con $d'_i = 0$
no puede estar en ningún conjunto factible, ni siquiera sola ($1 \le 0$ es falso): es un
**lazo**. Sea $E'$ el conjunto de las tareas con $d'_i \ge 1$.

**Paso 3: matroide.** Por el Lema 4 del capítulo 10, los factibles sobre $E'$ son los
independientes de un matroide. Agregar los lazos al conjunto base no cambia (I1) a (I3):
ningún independiente los contiene, así que los $A, B$ de (I3) están dentro de $E'$ y el
$x \in B \setminus A$ que da el Lema 4 también. 

**Consecuencias.**

- Por el Teorema 1 del capítulo 10 el goloso es óptimo para todo peso $w \ge 0$. Con
  duraciones iguales, el goloso de (c) deja de fallar.
- El oráculo se puede cambiar por el contador $N_u(S) \le u$ con $u$ de 1 a $n$, que
  cuesta $O(n)$ por consulta (el `cabe` del capítulo 10), y el ejercicio 11 de ese capítulo
  lo baja más con un union-find.

**El contraste.** Basta una sola tarea un poco más larga para perderlo todo. Con
duraciones $(3, 2, 2)$ y plazos $(3, 2, 4)$, $A = \{1\}$ es factible, $B = \{2, 3\}$ es
factible (terminan en 2 y 4), y $A \cup \{2\}$ y $A \cup \{3\}$ no lo son ($1$ termina
en 5 después de $2$, y $3$ termina en 5 después de $1$). (I3) falla otra vez. La
condición "casi iguales" no alcanza: la reducción a unitarias necesita que todas midan
exactamente lo mismo.

El programa comprueba, en 400 instancias con $t_i = t$ ($t$ entre 1 y 5, hasta 7 tareas):
(I3) se cumple siempre y revisando todos los subconjuntos, factible coincide con
el contador unitario con $d' = \lfloor d/t \rfloor$; y el goloso es óptimo en las 400.

## 6. Complejidad temporal y espacial 
| qué | tiempo | espacio |
|-----|--------|---------|
| oráculo `factible` (a) | $O(n \log n)$ | $O(n)$ |
| goloso con ese oráculo | $O(n \log n + n \cdot n \log n) = O(n^2 \log n)$ | $O(n)$ |
| goloso con $t_i = t$ y contador | $O(n \log n + n \cdot n) = O(n^2)$ | $O(n)$ |

**El oráculo.** Una consulta ordena como mucho $n$ tareas y las recorre una vez. Es
$O(n \log n)$ de tiempo. El espacio es $O(n)$ por la copia ordenada ($O(1)$ extra si se
ordena en el lugar).

**El goloso.** Ordenar por peso cuesta $O(n \log n)$ y hay una consulta por tarea, cada
una con un conjunto de a lo sumo $n$ tareas, así que el total es $O(n^2 \log n)$. La pila
de tareas elegidas y las copias ordenadas son $O(n)$. En el caso de (d), el contador
cuesta $O(n)$ por consulta y el total baja a $O(n^2)$.

Lo medimos. El oráculo con todas las tareas factibles (el peor caso, porque recorre
todas):

| $n$ | segundos |
|----:|---------:|
| $10^4$ | 0,002 |
| $10^5$ | 0,032 |
| $10^6$ | 0,784 |

Y el goloso, que duplica $n$ y cuadruplica el tiempo, como pide $O(n^2 \log n)$:

| $n$ | 100 | 200 | 400 | 800 |
|----:|----:|----:|----:|----:|
| segundos | 0,000 | 0,002 | 0,008 | 0,035 |

**Lo que no se puede esperar.** Con duraciones distintas el goloso no es óptimo (c), y
no hay un matroide que lo arregle (b). Que el problema contenga la mochila (con un plazo
común, factible es $\sum t_i \le D$ y maximizar peso es la mochila) avisa de que no
esperemos un algoritmo goloso ni un oráculo mágico. Como en el ejercicio 4, hay que
pensar un estado y hacer programación dinámica, y ese estado tiene que contar el tiempo
usado.


## Resume

- Un conjunto es factible si y solo si el orden por plazo creciente lo deja a tiempo.
  Sale del teorema del capítulo 9 porque factible equivale a retraso máximo 0. Cuesta
  $O(n \log n)$ de tiempo y $O(n)$ de espacio.
- Los factibles son un sistema de independencia pero no un matroide: con duraciones
  $(3, 1, 1)$ y plazos $(3, 1, 2)$, $A = \{1\}$ y $B = \{2, 3\}$ rompen (I3). Contar tareas
  ya no compara cargas.
- Los pesos $(3, 2, 2)$ del Teorema 2 hacen que el goloso devuelva peso 3 contra un óptimo
  de 4.
- Con $t_i = t$, $d'_i = \lfloor d_i / t \rfloor$ lleva el problema a tareas unitarias
  (capítulo 10, §8), que sí es un matroide (los plazos 0 son lazos). Entonces el goloso
  es óptimo. Pero con duraciones $(3, 2, 2)$ ya falla otra vez.
- El goloso cuesta $O(n^2 \log n)$ con el oráculo de (a), y $O(n^2)$ con duraciones
  iguales y el contador.

