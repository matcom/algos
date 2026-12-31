# Ejercicio 10. Tareas unitarias con plazos en máquinas iguales

> **[modelar] ★** (capítulos 10 y 13) Hay $n$ tareas de duración 1, la tarea $i$ con
> plazo $d_i$ y penalización $w_i$, y ahora hay $m$ máquinas iguales. (a) Modela la
> factibilidad de un conjunto como un emparejamiento bipartito entre tareas y turnos
> $(\text{máquina}, \text{instante})$. (b) Generaliza el Lema 3 del capítulo 10:
> demuestra que $S$ es factible si y solo si $N_t(S) \le m\,t$ para todo $t$. Para la
> dirección difícil, usa Max-Flow Min-Cut del capítulo 13 sobre la red de (a).
> (c) Demuestra que los conjuntos factibles forman un matroide. (d) Da el algoritmo
> que minimiza la penalización total y su costo, con dos oráculos: el conteo de (b) y
> Hopcroft-Karp sobre la red de (a). Da el costo de cada uno por consulta y en
> total. ¿Cuál conviene?

## Resumen

Una tarea que termine en el instante $t$ ocupa un turno $[t-1,t)$ en una máquina.
Los vecindarios de las tareas en el grafo de turnos son prefijos anidados. Por
flujo máximo–corte mínimo, las restricciones $N_t(S)\le mt$ alcanzan para cubrir
todas las tareas de $S$. Estas restricciones permiten probar el intercambio y
aplicar el goloso por penalización. Con el oráculo de conteo, el costo total es
$O(n^2)$. Con Hopcroft–Karp sobre la red explícita reducida, es $O(n^{7/2})$ en
el peor caso.

[Capítulo 10. Matroides y tareas unitarias](../../../Lectures/2026/10-matroides/notas.md) ·
[Capítulo 13. Flujo máximo y emparejamiento bipartito](../../../Lectures/2026/13-dinic/notas.md)

## 1. Grafo de tareas y turnos

Cada tarea se une con todos los turnos que terminan a más tardar en su plazo.
Primero acotamos cuántos turnos hacen falta, para que la red sea finita y pequeña.

Usamos el modelo del capítulo 10, §8, con plazos enteros positivos, penalizaciones
no negativas y máquinas disponibles desde el instante $0$. Quitar los huecos de
cada máquina conserva su orden y permite usar turnos enteros sin atrasar tareas.
Un conjunto vacío siempre cabe. Para $n\ge1$ y $m\ge1$, basta usar $b=\min(m,n)$ máquinas, pues en
cualquier instante corren a lo sumo $n$ tareas. Definimos $H=\lceil n/b\rceil$ y
$\hat d_i=\min(d_i,H)$. Hay $bH\ge n$ turnos hasta $H$. Si un horario factible de
$S$ termina alguna tarea después de $H$, se la puede mover a un turno libre de
los primeros $H$ sin violar su plazo. Quedan suficientes turnos libres para
mover todas esas tareas. Así, el recorte conserva la factibilidad.

Ponemos las tareas de $S$ a la izquierda y los turnos $(a,t)$ a la derecha, con
$1\le a\le b$ y $1\le t\le H$. La arista $i-(a,t)$ existe si $t\le\hat d_i$.
Cada horario a tiempo da un emparejamiento que cubre $S$, porque cada trabajo usa
un turno distinto que termina antes de su plazo o justo en él. Un emparejamiento
que cubra $S$ da ese horario al asignar los turnos emparejados. Como en el capítulo
13, §12, orientamos las aristas de izquierda a derecha, añadimos una fuente $s$
con aristas a las tareas y un sumidero $z$ con aristas desde los turnos. Todas
las capacidades valen $1$.

## 2. Criterio de factibilidad por cortes

La necesidad en el modelo original se obtiene contando turnos. Las $N_t(S)$
tareas con plazo a lo sumo $t$ necesitan caber en $mt$ turnos. Para probar la
suficiencia, es equivalente comprobar las desigualdades de la red reducida,
$\hat N_t(S)\le bt$ para $0\le t\le H$, donde $\hat N_t$ usa los plazos recortados.
Para $m\le n$ se tiene $b=m$, los conteos coinciden para $t<H$, y en $t=H$ basta
$|S|\le n\le bH$. Para $m>n$, tanto los límites originales como los reducidos se
cumplen para todo instante positivo, pues hay al menos $n$ turnos por instante en
ambos modelos. En $t=0$ los conteos son cero.

Sea $q=|S|$. En un corte de la red, llamemos $X\subseteq S$ a las tareas del lado
de $s$ e $Y$ a los turnos del lado de $s$. Sean $\Gamma(X)$ los turnos vecinos de
$X$. La fuente aporta $q-|X|$ al corte y los turnos de $Y$ aportan $|Y|$.
Además, para cada turno de $\Gamma(X)\setminus Y$ cruza al menos una arista desde
$X$. La capacidad del corte es al menos

$$q-|X|+|Y|+|\Gamma(X)\setminus Y|\ \ge\ q-|X|+|\Gamma(X)|.$$

Si $X\ne\varnothing$, tomamos $t=\max_{i\in X}\hat d_i$. La tarea que alcanza ese
plazo es vecina de todos los turnos hasta $t$ y ninguna tarea de $X$ alcanza un
turno posterior. Luego $|\Gamma(X)|=bt\ge\hat N_t(S)\ge |X|$. Si $X$ es vacío,
la desigualdad $|\Gamma(X)|\ge|X|$ es inmediata. Todo corte tiene capacidad al
menos $q$. El corte que deja solo a $s$ de su lado tiene capacidad exactamente
$q$. Por flujo máximo–corte mínimo (capítulo 13, §6) e integralidad (§4), hay un
flujo entero de valor $q$, que induce un emparejamiento que cubre todas las
tareas de $S$.

Con $m=1$ el criterio queda $N_t(S)\le t$, que es exactamente el Lema 3 del capítulo
10, §8.

## 3. Intercambio

El vacío satisface el criterio y quitar tareas solo puede bajar los conteos, así
que se cumplen (I1) e (I2). Sean $A,B$ factibles con $|A|<|B|$. Como en el Lema 4
del capítulo 10, §8, sea $k$ el mayor instante de $0,\ldots,H$ donde
$\hat N_k(B)\le\hat N_k(A)$. Existe por $t=0$ y es menor que $H$, porque en $H$
los conteos son las cardinalidades. Hay más tareas de plazo mayor que $k$ en
$B$ que en $A$, así que existe $i\in B\setminus A$ de plazo mayor que $k$.

Para $t\le k$, agregar $i$ a $A$ deja el conteo igual. Para $t>k$, la elección de
$k$ dice que $\hat N_t(A)+1\le\hat N_t(B)\le bt$. Por tanto, $A\cup\{i\}$
satisface todas las desigualdades. Esto demuestra (I3) y completa el matroide.

## 4. Algoritmo de penalización mínima y dos oráculos

Procesamos las tareas por penalización decreciente y aceptamos cada una si
conserva la factibilidad. Por el teorema del goloso sobre un matroide (capítulo
10, §5), obtenemos un conjunto factible $A$ de peso máximo. En cualquier horario,
el conjunto de tareas a tiempo es factible y la penalización es el peso total
menos el de ese conjunto. Para materializar el horario de $A$, ordenamos sus
tareas por plazo y ponemos la de posición $j$ en el instante $\lceil j/b\rceil$,
usando máquinas distintas dentro de cada instante. En esa posición,
$j\le\hat N_{\hat d_i}(A)\le b\hat d_i$, de modo que termina a tiempo. Las
demás se pueden poner después. Se incurre en la penalización mínima.

**Oráculo de conteo.** Para una consulta $S$ de tamaño $q$, se llena un histograma
de plazos recortados y se recorre su suma prefija, comprobando el límite $bt$.
Esto toma $O(q+H)$ tiempo y $O(H)$ espacio. Hay a lo sumo $n$ consultas y
$H\le n$. Incluyendo el ordenamiento y la construcción del horario, el tiempo
total es $O(n^2)$.

**Oráculo de emparejamiento.** La red de una consulta tiene
$V_S=q+bH+2$ vértices y $E_S=q+bH+\sum_{i\in S}b\hat d_i$ aristas, contando
fuente y sumidero. Construirla cuesta $O(V_S+E_S)$. Hopcroft–Karp (la ejecución
de Dinic en la red unitaria de §12) comprueba si el máximo es $q$ en
$O(E_S\sqrt{V_S})$. Como $bH<n+b\le 2n$, resulta $V_S=O(n)$ y
$E_S=O(n(q+1))$. El costo por consulta es $O(n(q+1)\sqrt n)$ y el total es
$O(n^{7/2})$, incluido el ordenamiento. En este modelo conviene el conteo. Usa
directamente los vecindarios anidados, cuesta menos por consulta y permite
construir el horario sin almacenar la red explícita.

El costo $O(n^{7/2})$ supone recalcular el emparejamiento desde cero en cada
consulta. El goloso agrega una tarea por vez, así que se puede conservar el
emparejamiento anterior y buscar un solo camino de aumento por consulta. Cada
búsqueda cuesta $O(V_S+E_S)=O(n^2)$ y el total baja a $O(n^3)$. El conteo sigue
siendo mejor.

## 5. Verificación numérica

El cuaderno [`ejercicio-10.ipynb`](ejercicio-10.ipynb) compara los oráculos con
enumeración de asignaciones en 20 480 consultas de 1 280 instancias pequeñas y
contrasta el goloso con todos los subconjuntos factibles. En el ejemplo de la
figura, hay dos máquinas y seis
tareas, con plazos $(1,1,1,2,2,4)$ y pesos $(8,6,5,7,4,3)$. Las tareas
$1,2,4,5,6$ se hacen a tiempo. Se paga solo la penalización $5$ de la tarea $3$.
Python 3 y `matplotlib` permiten reproducir los resultados y la figura.

![Figura 1](ejercicio-10.png)

*Figura 1. A la izquierda, demanda acumulada de turnos con los plazos recortados
y capacidad hasta cada instante. A la derecha, asignación a tiempo de las tareas
aceptadas por el goloso.*
