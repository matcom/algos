```markdown
## (a) Oráculo de factibilidad en $O(n\log n)$

Para determinar si un conjunto de tareas $S$ es factible, utilizamos el teorema del capítulo 9: el algoritmo EDF (*Earliest Deadline First*), que ordena las tareas por plazo creciente, minimiza el retraso máximo.

Por tanto, un conjunto $S$ es factible si y solo si el algoritmo EDF consigue ejecutar todas sus tareas a tiempo.

El siguiente algoritmo comprueba la factibilidad:

```text
factible(S):
    ordenar S por d_i creciente
    C = 0

    para cada tarea i en ese orden:
        C = C + t_i
        si C > d_i:
            return False

    return True

```

La variable $C$ representa el tiempo de finalización de la tarea actual.

### Correctitud

Si el algoritmo termina todas las tareas a tiempo, entonces el orden EDF constituye un horario factible.

Por otro lado, supongamos que EDF encuentra una tarea cuyo tiempo de finalización supera su plazo:

$$C_i>d_i.$$

Esto significa que el retraso máximo es positivo:

$$L_{\max}=\max_i(C_i-d_i)>0.$$

Como EDF minimiza el retraso máximo entre todos los posibles órdenes de ejecución, ningún otro orden puede conseguir un retraso máximo menor o igual que cero. Por tanto, no existe un horario que complete todas las tareas a tiempo.

Así, el algoritmo devuelve `True` si y solo si el conjunto es factible.

### Complejidad

* Ordenar las tareas por plazo: $O(|S|\log |S|)$.
* Recorrerlas y comprobar sus tiempos de finalización: $O(|S|)$.

Por tanto:

$$O(|S|\log |S|)\leq O(n\log n).$$

El oráculo de factibilidad tiene complejidad:

$$\boxed{O(n\log n)}.$$

---

## (b) Los conjuntos factibles no forman un matroide

Consideremos tres tareas con los siguientes tiempos de procesamiento y plazos:

$$\begin{array}{c|ccc}
i & 1 & 2 & 3\\
\hline
t_i & 1 & 1 & 3\\
d_i & 2 & 3 & 3
\end{array}$$

Definimos los conjuntos:

$$A=\{3\},\qquad B=\{1,2\}.$$

Comprobamos que ambos son factibles:

* $A$ es factible porque la tarea 3 dura 3 unidades y termina exactamente en su plazo:

$$C_3=3\leq d_3=3.$$

* $B$ es factible ejecutando primero la tarea 1 y después la tarea 2:

$$C_1=1\leq 2,$$

$$C_2=2\leq 3.$$

Por tanto:

$$A,B\in\mathcal{I}.$$

Además:

$$|A|=1<2=|B|.$$

Ahora comprobamos si podemos agregar algún elemento de $B\setminus A$ a $A$.

**Primera posibilidad: agregar la tarea 1.**

El conjunto sería:

$$A\cup\{1\}=\{1,3\}.$$

El tiempo total de procesamiento es:

$$t_1+t_3=1+3=4.$$

Ambas tareas tienen plazos menores o iguales que 3. Sin embargo, la última tarea siempre terminará como mínimo en el tiempo 4, por lo que no podrá cumplir su plazo.

Así, el conjunto no es factible.

**Segunda posibilidad: agregar la tarea 2.**

El conjunto sería:

$$A\cup\{2\}=\{2,3\}.$$

De nuevo, el tiempo total de procesamiento es:

$$t_2+t_3=1+3=4.$$

Ambas tareas tienen plazo 3, por lo que tampoco es posible ejecutarlas a tiempo.

Así:

$$A\cup\{1\}\notin\mathcal{I},$$

$$A\cup\{2\}\notin\mathcal{I}.$$

No existe ningún elemento $x\in B\setminus A$ que podamos agregar a $A$ manteniendo la factibilidad.

Por tanto, se viola el axioma de intercambio:

$$\boxed{\mathcal{I}\text{ no es un matroide}.}$$

La propiedad de herencia sí se cumple, porque cualquier subconjunto de un conjunto factible también es factible. Sin embargo, esto no es suficiente para que el sistema sea un matroide.

---

## (c) Construcción de pesos que hacen fallar al algoritmo goloso

Aplicamos la construcción del Teorema 2 del capítulo 10.

En el apartado anterior tenemos:

$$A=\{3\},\qquad B=\{1,2\},$$

con:

$$a=|A|=1.$$

Definimos la función de pesos de la siguiente manera:

$$w_i=
\begin{cases}
a+2=3, & i\in A,\\
a+1=2, & i\in B\setminus A.
\end{cases}$$

Por tanto:

$$w_1=2,\qquad w_2=2,\qquad w_3=3.$$

El algoritmo goloso ordena las tareas por peso decreciente:

$$3,\ 1,\ 2$$

o, si resuelve el empate en el otro orden:

$$3,\ 2,\ 1.$$

En cualquier caso, el comportamiento es el mismo:

1. Primero selecciona la tarea 3, que tiene peso 3 y es factible.
2. Intenta agregar la tarea 1, pero el conjunto $\{1,3\}$ no es factible, por lo que la rechaza.
3. Intenta agregar la tarea 2, pero el conjunto $\{2,3\}$ tampoco es factible, por lo que la rechaza.

Así, el algoritmo goloso obtiene:

$$W_{\text{goloso}}=w_3=\boxed{3}.$$

Sin embargo, el conjunto:

$$B=\{1,2\}$$

es factible y tiene peso total:

$$W(B)=w_1+w_2=2+2=\boxed{4}.$$

Además, en esta instancia las únicas parejas factibles son $\{1,2\}$: las parejas que contienen la tarea 3 no son factibles. Por tanto, $B$ es efectivamente el conjunto óptimo.

Concluimos que:

$$\boxed{W_{\text{goloso}}=3<4=W_{\text{óptimo}}}.$$

Por tanto, el algoritmo goloso que selecciona las tareas por peso decreciente no garantiza una solución óptima para este sistema de independencia.

---

## (d) Si todas las tareas tienen la misma duración, se recupera un matroide

Supongamos que todas las tareas tienen la misma duración positiva $t$:

$$t_i=t\qquad\forall i.$$

Definimos para cada tarea:

$$\boxed{q_i=\left\lfloor\frac{d_i}{t}\right\rfloor}.$$

La idea es transformar el problema en uno equivalente de planificación de tareas unitarias con plazos enteros.

### Equivalencia con tareas unitarias

Como todas las tareas duran lo mismo y están disponibles desde el tiempo cero, podemos suponer que no existen tiempos ociosos: cualquier tiempo ocioso puede eliminarse adelantando las tareas posteriores, sin perjudicar ningún plazo.

Por tanto, si una tarea $i$ ocupa la posición $k$ en el orden de ejecución, su tiempo de finalización es:

$$C_i=kt.$$

Para que termine a tiempo necesitamos:

$$kt\leq d_i.$$

Dividiendo entre $t$:

$$k\leq\frac{d_i}{t}.$$

Como $k$ es un entero:

$$\boxed{k\leq\left\lfloor\frac{d_i}{t}\right\rfloor=q_i}.$$

Esto significa que una tarea $i$ puede ocupar cualquiera de las primeras $q_i$ posiciones.

Por tanto, un conjunto de tareas es factible con duraciones iguales a $t$ si y solo si puede programarse como un conjunto de tareas unitarias con plazos enteros $q_i$.

Veamos ambas direcciones:

* Si existe un horario factible con duraciones $t$, eliminamos los posibles tiempos ociosos. La tarea que ocupa la posición $k$ termina en $kt$, y como cumple su plazo, satisface $k\leq q_i$. Esto proporciona un horario factible para tareas unitarias con plazos $q_i$.
* Recíprocamente, si existe un horario factible para las tareas unitarias con plazos $q_i$, sustituimos cada posición $k$ por un intervalo de duración $t$. La tarea situada en esa posición termina en $kt$. Como $k\leq q_i$, tenemos:

$$kt\leq q_i t\leq d_i.$$

Por tanto, también cumple su plazo en el problema original.

### Caracterización mediante restricciones

Para las tareas unitarias con plazos enteros $q_i$, un conjunto $S$ es factible si y solo si, para todo entero $r\geq 0$:

$$\boxed{
\left|\{i\in S:q_i\leq r\}\right|\leq r
}.$$

La condición es necesaria porque todas las tareas cuyo plazo es como máximo $r$ deben ocupar posiciones entre la 1 y la $r$, por lo que no puede haber más de $r$ tareas de ese tipo.

También es suficiente: si estas desigualdades se cumplen, ordenamos las tareas por $q_i$ creciente. Si $q_{(k)}$ es el plazo de la tarea en la posición $k$, necesariamente:

$$q_{(k)}\geq k.$$

De lo contrario, habría al menos $k$ tareas con plazo menor o igual que $q_{(k)}$, violando la restricción correspondiente a $r=q_{(k)}$.

Así, cada tarea termina en una posición que no supera su plazo y el conjunto es factible.

### Demostración de que se trata de un matroide

Sea:

$$E_r=\{i:q_i\leq r\}.$$

La familia de conjuntos factibles queda definida por:

$$\mathcal{I}=
\left\{
S\subseteq E:
|S\cap E_r|\leq r
\text{ para todo }r\geq 0
\right\}.$$

Comprobamos los axiomas de matroide:

1. **Conjunto vacío:** claramente, $\varnothing\in\mathcal{I}$, porque no contiene tareas.
2. **Herencia:** si $A\in\mathcal{I}$ y $A'\subseteq A$, entonces:

$$|A'\cap E_r|\leq |A\cap E_r|\leq r.$$

Por tanto, $A'\in\mathcal{I}$.

3. **Intercambio:** sean $A,B\in\mathcal{I}$ tales que:

$$|A|<|B|.$$

Supongamos, por contradicción, que no existe ningún elemento $x\in B\setminus A$ que podamos agregar a $A$ manteniendo la independencia.

Entonces, para cada $x\in B\setminus A$, existe algún entero $r_x$ tal que:

$$|A\cap E_{r_x}|=r_x$$

y

$$x\in E_{r_x}.$$

Es decir, agregar cualquiera de esos elementos violaría una restricción que ya está completamente ocupada.

Tomemos:

$$R=\max_{x\in B\setminus A}r_x.$$

Como los conjuntos $E_r$ están anidados, tenemos:

$$E_{r_x}\subseteq E_R$$

para todos los elementos $x\in B\setminus A$.

Por tanto:

$$B\setminus A\subseteq E_R.$$

Además, como $R$ corresponde a alguno de los valores $r_x$, se cumple:

$$|A\cap E_R|=R.$$

Por otro lado, como $B$ es independiente:

$$|B\cap E_R|\leq R.$$

Por tanto:

$$|B\setminus A|
\leq |(A\setminus B)\cap E_R|
\leq |A\setminus B|.$$

Esto implica:

$$|B|-|A|\leq 0,$$

lo cual contradice nuestra suposición de que:

$$|A|<|B|.$$

Así que necesariamente existe algún elemento $x\in B\setminus A$ tal que:

$$A\cup\{x\}\in\mathcal{I}.$$

Se cumple el axioma de intercambio.

Por tanto, hemos demostrado que:

$$\boxed{\mathcal{I}\text{ es un matroide}.}$$

Este matroide es precisamente el matroide de planificación de tareas unitarias con plazos, utilizando los plazos transformados:

$$q_i=\left\lfloor\frac{d_i}{t}\right\rfloor.$$

En consecuencia, cuando todas las tareas tienen la misma duración, los conjuntos factibles vuelven a formar un matroide. Esto permite aplicar el algoritmo goloso por peso decreciente para encontrar una solución de peso máximo.
