## (a) Es un sistema de independencia, pero no un matroide

Sea $E$ un conjunto finito de intervalos y sea $\mathcal{I}\subseteq 2^E$ la familia de subconjuntos de intervalos que no se solapan dos a dos.

Para demostrar que $(E,\mathcal{I})$ es un sistema de independencia, comprobamos los dos axiomas:

1. $\varnothing\in\mathcal{I}$, porque el conjunto vacío no contiene intervalos que se solapen.
2. Si $A\in\mathcal{I}$ y $A'\subseteq A$, entonces $A'$ tampoco contiene dos intervalos que se solapen, por lo que $A'\in\mathcal{I}$.

Por tanto, $(E,\mathcal{I})$ es un sistema de independencia.

Sin embargo, no es un matroide, porque falla el axioma de intercambio.

Consideremos los siguientes conjuntos:

$$
A=\{[0,10)\},
$$

$$
B=\{[0,4),[5,9)\}.
$$

Ambos son independientes: $A$ contiene un solo intervalo y los dos intervalos de $B$ no se solapan, pues el primero termina exactamente donde comienza el segundo.

Además:

$$
|A|=1<2=|B|.
$$

Sin embargo, para cada $b\in B\setminus A$, el intervalo $b$ se solapa con $[0,10)$. Por tanto:

$$
A\cup\{b\}\notin\mathcal{I}.
$$

No existe ningún elemento de $B\setminus A$ que podamos agregar a $A$ manteniendo la independencia.

Así, no se cumple el axioma de intercambio y concluimos que:

$$
\boxed{(E,\mathcal{I})\text{ no es un matroide}.}
$$

De hecho, si tomamos como conjunto base únicamente esos tres intervalos, $A$ y $B$ son ambos conjuntos independientes maximales, pero tienen tamaños diferentes. Esto también evidencia que el sistema no es un matroide.

---

## (b) Por qué no contradice el Teorema 2 del capítulo 10

El Teorema 2, correspondiente al resultado de Rado–Edmonds, establece que si un sistema de independencia no es un matroide, entonces existe alguna función de pesos para la cual el algoritmo goloso que ordena los elementos por peso decreciente y agrega cada elemento si mantiene la independencia no obtiene una solución óptima.

Es importante observar que el teorema no afirma que todas las reglas golosas fallen para cualquier función de peso. Afirma que no existe una garantía de optimalidad para todas las funciones de peso cuando el sistema no es un matroide.

La regla «tomar siempre el intervalo que termina primero» no es el algoritmo goloso ponderado, porque utiliza el tiempo de finalización y no los pesos de los intervalos.

Esta regla está diseñada específicamente para resolver el problema de maximizar la cantidad de intervalos compatibles, suponiendo que todos tienen el mismo peso.

De hecho, cuando todos los pesos son iguales, el algoritmo de terminar primero puede interpretarse como un desempate particular entre elementos de igual peso. Ese desempate aprovecha la estructura de los intervalos y permite obtener una solución óptima para el problema de cardinalidad.

Sin embargo, otro desempate podría producir un resultado incorrecto. Por ejemplo, si todos los intervalos tienen peso 1 y se elige primero $[0,10)$, se obtiene una solución de tamaño 1, aunque existen dos intervalos compatibles $[0,4)$ y $[5,9)$.

Por tanto, no existe contradicción: el teorema garantiza que hay funciones de peso para las cuales el goloso ponderado falla, pero no impide que una regla golosa específica sea óptima para un objetivo particular.

Como veremos en el apartado (c), ambas reglas pueden fallar cuando se consideran pesos arbitrarios.

---

## (c) Instancias donde fallan los dos algoritmos golosos

### Falla el goloso por peso

Consideremos los siguientes intervalos:

$$
I_1=[0,10),\qquad w_1=6,
$$

$$
I_2=[0,5),\qquad w_2=4,
$$

$$
I_3=[5,10),\qquad w_3=5.
$$

El algoritmo goloso por peso ordena los intervalos de mayor a menor peso:

$$
I_1,\ I_3,\ I_2.
$$

Primero selecciona $I_1$, porque tiene el mayor peso, 6.

Después no puede seleccionar ni $I_2$ ni $I_3$, porque ambos se solapan con $I_1$.

Por tanto, obtiene un peso total de:

$$
W_{\text{goloso}}=6.
$$

Sin embargo, los intervalos $I_2$ e $I_3$ son compatibles entre sí, ya que:

$$
[0,5)\cap[5,10)=\varnothing.
$$

Su peso total es:

$$
W_{\text{óptimo}}=4+5=9.
$$

Como:

$$
\boxed{6<9},
$$

el algoritmo goloso por peso no obtiene una solución óptima.

### Falla el goloso «termina primero»

Consideremos ahora los siguientes intervalos:

$$
A=[0,2),\qquad w_A=1,
$$

$$
B=[1,3),\qquad w_B=100,
$$

$$
C=[3,5),\qquad w_C=1.
$$

El algoritmo que selecciona primero el intervalo que termina antes ordena los intervalos de la siguiente manera:

$$
A,\ B,\ C.
$$

Primero selecciona $A$, que termina en 2.

Después descarta $B$, porque se solapa con $A$.

Finalmente selecciona $C$, que es compatible con $A$.

Por tanto, obtiene un peso total de:

$$
W_{\text{goloso}}=1+1=2.
$$

Sin embargo, los intervalos $B$ y $C$ son compatibles, porque:

$$
[1,3)\cap[3,5)=\varnothing.
$$

Su peso total es:

$$
W_{\text{óptimo}}=100+1=101.
$$

Como:

$$
\boxed{2<101},
$$

el algoritmo que selecciona el intervalo que termina primero tampoco garantiza una solución óptima cuando los intervalos tienen pesos.

---

## (d) Programación dinámica para intervalos con pesos

Queremos encontrar un conjunto de intervalos que no se solapen entre sí y cuyo peso total sea máximo.

### Ordenación de los intervalos

Primero ordenamos los intervalos por tiempo de finalización creciente:

$$
f_1\leq f_2\leq\cdots\leq f_n.
$$

Para cada intervalo $j$, definimos:

$$
p(j)=\max\{i<j:f_i\leq s_j\},
$$

y tomamos $p(j)=0$ si no existe ningún intervalo anterior compatible con $j$.

Es decir, $p(j)$ representa el índice del último intervalo anterior que termina antes o exactamente cuando comienza el intervalo $j$.

Debido a que los intervalos están ordenados por tiempo de finalización, los intervalos anteriores compatibles con $j$ forman un prefijo:

$$
1,2,\ldots,p(j).
$$

### Definición del estado

Definimos:

$$
D[j]=\text{peso máximo de un conjunto independiente utilizando únicamente los intervalos }1,\ldots,j.
$$

El caso base es:

$$
D[0]=0.
$$

### Recurrencia

Para calcular $D[j]$, tenemos dos posibilidades:

1. No seleccionar el intervalo $j$. En ese caso, el mejor peso posible es $D[j-1]$.
2. Seleccionar el intervalo $j$. En ese caso, no podemos seleccionar ningún intervalo que se solape con él. Por tanto, solo podemos utilizar los intervalos anteriores hasta $p(j)$. El peso obtenido será:

$$
w_j+D[p(j)].
$$

Tomando la mejor de ambas posibilidades:

$$
\boxed{
D[j]=\max\left(D[j-1],\ w_j+D[p(j)]\right)
}
$$

La respuesta final es:

$$
\boxed{D[n]}.
$$

### Principio de optimalidad

Demostraremos que la recurrencia obtiene el peso máximo posible para los primeros $j$ intervalos.

Sea $O_j$ un conjunto independiente óptimo para los intervalos $1,\ldots,j$.

Distinguimos dos casos:

**Caso 1: el intervalo $j$ no pertenece a $O_j$.**

En este caso:

$$
O_j\subseteq\{1,\ldots,j-1\}.
$$

Por tanto, $O_j$ es una solución formada únicamente por los primeros $j-1$ intervalos.

Si existiera una solución para los primeros $j-1$ intervalos con un peso mayor, también sería una solución válida para los primeros $j$ intervalos, contradiciendo la optimalidad de $O_j$.

Por tanto, $O_j$ es óptimo para los primeros $j-1$ intervalos y su peso es:

$$
D[j-1].
$$

**Caso 2: el intervalo $j$ pertenece a $O_j$.**

Como los intervalos de $O_j$ no se solapan, ningún intervalo de $O_j\setminus\{j\}$ puede solaparse con $j$.

Debido a que los intervalos están ordenados por tiempo de finalización, todos los intervalos anteriores compatibles con $j$ son exactamente:

$$
1,\ldots,p(j).
$$

Por tanto:

$$
O_j\setminus\{j\}\subseteq\{1,\ldots,p(j)\}.
$$

Si existiera una solución $X$, formada por los primeros $p(j)$ intervalos, con un peso mayor que $O_j\setminus\{j\}$, podríamos agregarle el intervalo $j$.

Como todos los intervalos de $X$ terminan antes o exactamente cuando comienza $j$, el conjunto:

$$
X\cup\{j\}
$$

sería independiente y tendría un peso mayor que $O_j$.

Esto contradice que $O_j$ sea óptimo.

Por tanto, $O_j\setminus\{j\}$ es una solución óptima para los primeros $p(j)$ intervalos, y su peso es:

$$
D[p(j)].
$$

Al agregar el peso del intervalo $j$, obtenemos:

$$
w_j+D[p(j)].
$$

### Conclusión del principio de optimalidad

Los dos casos anteriores muestran que cualquier solución óptima para los primeros $j$ intervalos se obtiene mediante una de estas dos posibilidades:

* No seleccionar $j$, obteniendo $D[j-1]$.
* Seleccionar $j$, obteniendo $w_j+D[p(j)]$.

Por tanto, la mejor solución es:

$$
\boxed{
D[j]=\max\left(D[j-1],w_j+D[p(j)]\right)
}.
$$

Esto demuestra la corrección de la recurrencia.

### Complejidad

Analizamos el costo de cada paso:

* Ordenar los intervalos por finalización: $O(n\log n)$.
* Calcular todos los valores $p(j)$: $O(n\log n)$, utilizando búsqueda binaria sobre los tiempos de finalización de los intervalos anteriores.
* Llenar la tabla $D$: $O(n)$, porque cada estado requiere una cantidad constante de operaciones.
* Memoria: $O(n)$, para almacenar los valores de $p(j)$ y $D[j]$.

Es importante señalar que no podemos garantizar $O(n)$ para calcular todos los $p(j)$ mediante dos punteros únicamente por haber ordenado los intervalos por finalización: los tiempos de inicio $s_j$ no tienen por qué estar ordenados. Por eso utilizamos búsqueda binaria para cada intervalo.

El costo total es:

$$
\boxed{O(n\log n)\text{ tiempo}}
$$

y

$$
\boxed{O(n)\text{ memoria}}.
$$

Si también queremos reconstruir el conjunto de intervalos óptimo, podemos recorrer la tabla $D$ hacia atrás, comprobando en cada estado si se seleccionó el intervalo correspondiente. Esto no modifica las cotas asintóticas.

### Conclusión general

El sistema de intervalos no es un matroide, por lo que el goloso por peso no garantiza optimalidad. La regla de terminar primero funciona para maximizar la cantidad de intervalos, pero falla para maximizar el peso total. Para resolver la versión ponderada utilizamos programación dinámica, obteniendo una solución óptima en $O(n\log n)$ tiempo.