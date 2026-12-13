## (a) Modelar el problema como un emparejamiento bipartito

Sea $S\subseteq\{1,\dots,n\}$ el conjunto de tareas que queremos atender a tiempo.

Como tenemos $n$ tareas unitarias y $m\geq 1$ máquinas, podemos recortar los plazos a $n$:

$$
d_i\leftarrow\min(d_i,n).
$$

Esto es válido porque todas las tareas podrían ejecutarse secuencialmente en una sola máquina y terminar antes o en el instante $n$.

Suponemos que los plazos son enteros positivos, como en el modelo del ejercicio. Si fueran reales, podemos sustituirlos por sus partes enteras, pues los tiempos de finalización de tareas unitarias pueden tomarse enteros.

### Construcción del grafo bipartito

Definimos los turnos como los pares:

$$
(q,t),\qquad q=1,\dots,m,\quad t=1,\dots,n,
$$

donde $q$ identifica la máquina y $t$ el instante de finalización de la tarea.

Construimos un grafo bipartito con:

* **Lado izquierdo:** las tareas pertenecientes a $S$.
* **Lado derecho:** los $mn$ turnos $(q,t)$.
* **Arista** entre la tarea $i$ y el turno $(q,t)$ si y solo si:

$$
t\leq d_i.
$$

Por tanto, una tarea puede ocupar cualquier turno cuyo instante de finalización no supere su plazo.

### Equivalencia entre emparejamiento y planificación factible

Demostraremos que $S$ es factible si y solo si existe un emparejamiento que cubre todas sus tareas.

* Si existe un horario factible, cada tarea ocupa una máquina y termina en algún instante entero $t\leq d_i$. Podemos asignarle el turno correspondiente $(q,t)$. Como una máquina no puede ejecutar dos tareas simultáneamente y cada tarea ocupa un único turno, obtenemos un emparejamiento que cubre todas las tareas de $S$.
* Recíprocamente, si existe un emparejamiento que cubre todas las tareas, cada tarea queda asignada a un turno distinto. Ejecutamos la tarea asignada a $(q,t)$ durante el intervalo $[t-1,t]$ en la máquina $q$. Como los turnos de una misma máquina son distintos, no hay solapamientos, y como $t\leq d_i$, todas las tareas terminan a tiempo.

Por tanto:

$$
\boxed{
S\text{ es factible}
\iff
\text{existe un emparejamiento que cubre }S.
}
$$

Equivalentemente, podemos representar el problema mediante una red de flujo con fuente $s$ y sumidero $\tau$:

$$
s\longrightarrow i
\quad\text{con capacidad }1,
$$

$$
i\longrightarrow(q,t)
\quad\text{si }t\leq d_i,
$$

$$
(q,t)\longrightarrow\tau
\quad\text{con capacidad }1.
$$

Las aristas entre tareas y turnos pueden tener capacidad $1$. Existe un flujo de valor $|S|$ si y solo si todas las tareas de $S$ pueden asignarse a turnos distintos y, por tanto, programarse a tiempo.

---

## (b) Generalización del Lema 3

Para cada conjunto $X\subseteq\{1,\dots,n\}$, definimos:

$$
N_t(X)=|\{i\in X:d_i\leq t\}|,
\qquad t=1,\dots,n.
$$

También definimos $N_0(X)=0$, suponiendo que los plazos son positivos.

### Afirmación

El conjunto $S$ es factible si y solo si:

$$
\boxed{
N_t(S)\leq mt
\qquad\forall t=1,\dots,n.
}
$$

### Necesidad

Supongamos que existe un horario factible para $S$.

Todas las tareas cuyo plazo es menor o igual que $t$ deben terminar como máximo en el instante $t$.

En las primeras $t$ unidades de tiempo disponemos de exactamente $mt$ turnos:

$$
(q,1),(q,2),\dots,(q,t),
\qquad q=1,\dots,m.
$$

Como cada tarea ocupa un turno distinto, no podemos programar más de $mt$ tareas en esos turnos.

Por tanto:

$$
\boxed{N_t(S)\leq mt}.
$$

La condición es necesaria.

### Suficiencia mediante Max-Flow Min-Cut

Supongamos ahora que:

$$
N_t(S)\leq mt
\qquad\forall t=1,\dots,n.
$$

Utilizamos la red de flujo construida en el apartado (a), pero asignamos capacidad:

$$
|S|+1
$$

a las aristas entre tareas y turnos.

Esto no modifica el flujo máximo, porque las aristas que salen de la fuente y las que llegan al sumidero tienen capacidad $1$. Por tanto, ninguna unidad de flujo adicional puede atravesar una tarea o un turno.

Queremos demostrar que el corte mínimo tiene capacidad al menos $|S|$.

Consideremos un corte $(A,B)$ de la red, donde $s\in A$ y $\tau\in B$.

Definimos:

* $S_A$: tareas de $S$ situadas en el lado de la fuente.
* $S_B=S\setminus S_A$: tareas situadas en el lado del sumidero.
* $Y$: conjunto de turnos situados en el lado de la fuente.

Como existe un corte trivial de capacidad $|S|$, ningún corte mínimo puede cortar una arista tarea-turno de capacidad $|S|+1$.

Por tanto, para cada tarea de $S_A$, todos sus turnos compatibles deben pertenecer a $Y$.

Si $S_A=\varnothing$, entonces:

$$
|S_B|=|S|,
$$

y el corte ya tiene capacidad al menos $|S|$.

Supongamos entonces que $S_A\neq\varnothing$ y definamos:

$$
D=\max_{i\in S_A}d_i.
$$

La tarea de $S_A$ con plazo $D$ está conectada con todos los turnos:

$$
(q,t),\qquad q=1,\dots,m,\quad t=1,\dots,D.
$$

Como no podemos cortar ninguna de esas aristas, todos esos turnos deben pertenecer a $Y$.

Por tanto:

$$
|Y|\geq mD.
$$

Además, todas las tareas de $S_A$ tienen plazo menor o igual que $D$. Luego:

$$
|S_A|\leq N_D(S).
$$

Aplicando la hipótesis:

$$
N_D(S)\leq mD.
$$

Combinando las desigualdades:

$$
\boxed{|S_A|\leq mD\leq |Y|}.
$$

Ahora, la capacidad del corte es:

$$
c(A,B)=|S_B|+|Y|,
$$

porque se cortan las aristas $s\to i$ para las tareas de $S_B$ y las aristas $(q,t)\to\tau$ correspondientes a los turnos de $Y$.

Por tanto:

$$
\begin{aligned}
c(A,B)
&=|S_B|+|Y|\\
&\geq |S_B|+|S_A|\\
&=|S|.
\end{aligned}
$$

Así, todo corte tiene capacidad al menos $|S|$.

Por otro lado, el corte que deja únicamente a $s$ en el lado de la fuente tiene capacidad exactamente $|S|$.

En consecuencia:

$$
\boxed{\text{Flujo máximo}=\text{Corte mínimo}=|S|}.
$$

Por Max-Flow Min-Cut, existe un flujo que cubre todas las tareas. Como las capacidades son enteras, existe un flujo máximo integral, que corresponde a un emparejamiento.

Por tanto, $S$ es factible.

Queda demostrada la equivalencia:

$$
\boxed{
S\text{ es factible}
\iff
N_t(S)\leq mt
\quad\forall t=1,\dots,n.
}
$$

---

## (c) Los conjuntos factibles forman un matroide

Sea:

$$
\mathcal{I}=
\left\{
S\subseteq\{1,\dots,n\}:
N_t(S)\leq mt
\quad\forall t=1,\dots,n
\right\}.
$$

Por el apartado (b), $\mathcal{I}$ es exactamente la familia de conjuntos factibles.

Comprobamos los axiomas de independencia:

1. **Conjunto vacío**

Claramente:

$$
\varnothing\in\mathcal{I},
$$

porque:

$$
N_t(\varnothing)=0\leq mt.
$$

2. **Herencia**

Si $S\in\mathcal{I}$ y $T\subseteq S$, entonces:

$$
N_t(T)\leq N_t(S)\leq mt.
$$

Por tanto:

$$
T\in\mathcal{I}.
$$

Se cumple la propiedad de herencia.

3. **Intercambio**

Sean $A,B\in\mathcal{I}$ tales que:

$$
|A|<|B|.
$$

Necesitamos demostrar que existe algún elemento $x\in B\setminus A$ tal que:

$$
A\cup\{x\}\in\mathcal{I}.
$$

Definimos:

$$
k=\max\left\{
t\in\{0,1,\dots,n\}:
N_t(B)\leq N_t(A)
\right\}.
$$

Este conjunto no está vacío porque:

$$
N_0(B)=N_0(A)=0.
$$

Además, $k<n$, ya que todos los plazos son menores o iguales que $n$, por lo que:

$$
N_n(B)=|B|>|A|=N_n(A).
$$

Por la maximalidad de $k$, para todo $t>k$ se cumple:

$$
N_t(B)>N_t(A).
$$

Ahora observemos que:

$$
|B|-N_k(B)>|A|-N_k(A),
$$

porque $|B|>|A|$ y $N_k(B)\leq N_k(A)$.

Pero $|X|-N_k(X)$ representa el número de elementos de $X$ cuyo plazo es mayor que $k$.

Por tanto, $B$ contiene más elementos con plazo mayor que $k$ que $A$.

En consecuencia, necesariamente existe:

$$
x\in B\setminus A
\quad\text{tal que}\quad d_x>k.
$$

Demostraremos que agregar $x$ a $A$ mantiene la independencia.

Distinguimos dos casos:

* **Si $t\leq k$:**

Como $d_x>k\geq t$, la tarea $x$ no se cuenta en $N_t$.

Por tanto:

$$
N_t(A\cup\{x\})=N_t(A)\leq mt.
$$

* **Si $t>k$:**

Por la maximalidad de $k$:

$$
N_t(B)>N_t(A).
$$

Como son cantidades enteras:

$$
N_t(A)+1\leq N_t(B).
$$

Además, como $B\in\mathcal{I}$:

$$
N_t(B)\leq mt.
$$

Por tanto:

$$
N_t(A\cup\{x\})
\leq N_t(A)+1
\leq N_t(B)
\leq mt.
$$

En ambos casos se cumplen todas las restricciones.

Así:

$$
A\cup\{x\}\in\mathcal{I}.
$$

Hemos demostrado el axioma de intercambio.

Por tanto:

$$
\boxed{\mathcal{I}\text{ es un matroide}.}
$$

---

## (d) Algoritmo para minimizar la penalización total

Por el apartado (c), los conjuntos de tareas que pueden atenderse a tiempo forman un matroide.

Suponemos que las penalizaciones $w_i$ son no negativas.

Aplicando el teorema de Rado-Edmonds, el algoritmo goloso que ordena las tareas por peso decreciente y agrega una tarea siempre que se mantenga la independencia encuentra un conjunto factible de peso máximo.

La penalización total es:

$$
P(A)=\sum_{i\notin A}w_i.
$$

Como:

$$
P(A)=\sum_{i=1}^{n}w_i-\sum_{i\in A}w_i,
$$

minimizar la penalización total equivale a maximizar el peso de las tareas atendidas a tiempo.

### Algoritmo

1. Ordenar las tareas por penalización decreciente:

$$
w_1\geq w_2\geq\cdots\geq w_n.
$$

2. Inicializar:

$$
A=\varnothing.
$$

3. Recorrer las tareas en ese orden. Para cada tarea $i$:
   * Si $A\cup\{i\}$ satisface:

$$
N_t(A\cup\{i\})\leq mt
\qquad\forall t=1,\dots,n,
$$

entonces:

$$
A\leftarrow A\cup\{i\}.
$$

   * En caso contrario, rechazar la tarea.

4. Las tareas seleccionadas se ejecutan a tiempo y las rechazadas pagan su penalización.

### Construcción del horario

Una vez obtenido el conjunto óptimo $A$, ordenamos sus tareas por plazo creciente:

$$
d_{(1)}\leq d_{(2)}\leq\cdots\leq d_{(|A|)}.
$$

Asignamos la tarea que ocupa la posición $j$ al instante:

$$
t_j=\left\lceil\frac{j}{m}\right\rceil
$$

y a la máquina:

$$
q_j=((j-1)\bmod m)+1.
$$

Debemos comprobar que todas terminan a tiempo.

Sea $r=d_{(j)}$. Como al menos $j$ tareas tienen plazo menor o igual que $r$:

$$
j\leq N_r(A).
$$

Por la factibilidad de $A$:

$$
N_r(A)\leq mr.
$$

Por tanto:

$$
j\leq mr,
$$

y entonces:

$$
\boxed{
\left\lceil\frac{j}{m}\right\rceil\leq r=d_{(j)}.
}
$$

Así, cada tarea termina a tiempo.

Además, la asignación cíclica de máquinas garantiza que en cada instante se ejecutan como máximo $m$ tareas, una en cada máquina.

Por tanto, hemos construido explícitamente un horario factible para el conjunto óptimo.

### Complejidad utilizando el oráculo de conteo

Para comprobar si un conjunto $S$ es factible, podemos calcular los valores $N_t(S)$ mediante un arreglo de frecuencias:

1. Inicializar un arreglo de $n$ posiciones.
2. Recorrer las tareas de $S$ e incrementar la posición correspondiente a su plazo.
3. Calcular las sumas acumuladas para obtener todos los $N_t(S)$.
4. Comprobar si $N_t(S)\leq mt$ para todo $t$.

Cada consulta cuesta:

$$
O(n+|S|)=O(n).
$$

El algoritmo goloso realiza como máximo $n$ consultas, por lo que:

$$
O(n)\cdot n=O(n^2).
$$

Además:

* Ordenar por penalización: $O(n\log n)$.
* Ordenar el conjunto seleccionado por plazo: $O(n\log n)$.
* Construir el horario: $O(n)$.

Por tanto:

$$
\boxed{
T(n)=O(n^2+n\log n)=O(n^2).
}
$$

### Complejidad utilizando Hopcroft-Karp

También podríamos utilizar el emparejamiento bipartito del apartado (a) como oráculo de factibilidad.

Para una consulta con $k\leq n$ tareas, el grafo tiene:

$$
V=O(k+mn)=O(mn)
$$

vértices.

El número de aristas entre tareas y turnos está acotado por:

$$
\begin{aligned}
E
&=\sum_{i\in S}md_i\\
&\leq kmn\\
&=O(mn^2).
\end{aligned}
$$

Hopcroft-Karp tiene una complejidad de:

$$
O(E\sqrt{V}).
$$

Sustituyendo:

$$
\boxed{
O(mn^2\sqrt{mn})
}
$$

por consulta.

Como realizamos hasta $n$ consultas:

$$
\boxed{
O(mn^3\sqrt{mn})
}
$$

en total.

### ¿Qué oráculo conviene utilizar?

Claramente conviene el oráculo de conteo.

| Método | Costo por consulta | Costo total |
| :--- | :--- | :--- |
| Conteo de plazos | $O(n)$ | $O(n^2)$ |
| Hopcroft-Karp | $O(mn^2\sqrt{mn})$ | $O(mn^3\sqrt{mn})$ |

La razón es que la caracterización del apartado (b) permite comprobar la factibilidad directamente mediante las desigualdades:

$$
N_t(S)\leq mt.
$$

No necesitamos construir un grafo ni calcular un emparejamiento para cada consulta.

Hopcroft-Karp únicamente sería interesante si necesitáramos obtener explícitamente un emparejamiento como parte de la solución. En este problema, podemos construir el horario directamente ordenando las tareas por plazo.

Por tanto, el algoritmo recomendado utiliza el matroide, el criterio goloso y el oráculo de conteo, con complejidad total:

$$
\boxed{O(n^2)\text{ tiempo y }O(n)\text{ memoria}.}
$$