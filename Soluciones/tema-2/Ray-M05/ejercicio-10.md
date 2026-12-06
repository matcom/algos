# Ejercicio 10. Tareas unitarias en $m$ máquinas idénticas

> **Enunciado.** [modelar] ★ (capítulos 10 y 13) Hay $n$ tareas de duración 1, la tarea $i$ con plazo $d_i$ y penalización $w_i$, y ahora hay $m$ máquinas iguales. (a) Modela la factibilidad de un conjunto como un emparejamiento bipartito entre tareas y turnos (máquina, instante). (b) Generaliza el Lema 3 del capítulo 10: demuestra que $S$ es factible si y solo si $N_t(S) \le m\,t$ para todo $t$. Para la dirección difícil, usa Max-Flow Min-Cut del capítulo 13 sobre la red de (a). (c) Demuestra que los conjuntos factibles forman un matroide. (d) Da el algoritmo que minimiza la penalización total y su costo, con dos oráculos: el conteo de (b) y Hopcroft-Karp sobre la red de (a). Da el costo de cada uno por consulta y en total. ¿Cuál conviene?

Aquí $N_t(S)$ es el número de tareas de $S$ con plazo a lo sumo $t$, y los plazos son enteros $d_i \ge 1$. Una tarea es "a tiempo" si termina en un instante $u \le d_i$.

## Respuesta

- **(a)** Tareas contra turnos $(j, u)$, con $j \le m$ la máquina y $u$ el instante en que termina. La tarea $i$ se conecta con los turnos $(j, u)$ con $u \le d_i$. $S$ es factible si y solo si hay un emparejamiento que cubre todas las tareas de $S$.
- **(b)** $S$ es factible si y solo si $N_t(S) \le m t$ para todo $t$.
- **(c)** Los conjuntos factibles son los independientes de un matroide.
- **(d)** Goloso por penalización decreciente. Con el conteo, $O(n)$ por consulta y $O(n^2)$ en total (más $O(n\log n)$ de ordenar). Con Hopcroft-Karp, $O(n^{2.5})$ por consulta y $O(n^{3.5})$ en total. Conviene el conteo.

### Justificación

**(a)** Un plan para $S$ asigna a cada tarea una máquina y un instante de término $u \ge 1$ entero, sin que dos tareas compartan turno $(j, u)$, y es a tiempo si $u \le d_i$. Entonces el grafo bipartito $G$ tiene a las tareas de un lado, los turnos $(j, u)$ del otro, y la arista $i - (j, u)$ cuando $u \le d_i$. Un plan a tiempo para $S$ es un emparejamiento que cubre $S$, y viceversa. Basta tomar los instantes $u \le T = \max_i d_i$. La red de flujo es $s \to i$ de capacidad $1$, $i \to (j, u)$ de capacidad $1$ por cada arista de $G$, y $(j, u) \to t$ de capacidad $1$. $S$ es factible si y solo si el flujo máximo de la red restringida a $S$ vale $|S|$.

**(b)** *($\Rightarrow$)* Las tareas de $S$ con plazo a lo sumo $t$ usan turnos distintos con $u \le t$, y hay exactamente $m t$ turnos así. Entonces $N_t(S) \le m t$.

*($\Leftarrow$)* Supongamos $N_t(S) \le mt$ para todo $t$ y que el flujo máximo es menor que $|S|$. Cambiamos las capacidades de $i \to (j,u)$ por $\infty$, lo que no cambia el flujo máximo (las demás aristas ya limitan a $1$). Por Max-Flow Min-Cut hay un corte $(A, B)$ con $s \in A$, $t \in B$ y capacidad menor que $|S|$. Sea $X$ el conjunto de tareas de $S$ en $A$. Cuenta el corte:

- las aristas $s \to i$ con $i \in S \setminus X$ cuestan $|S| - |X|$;
- cada turno vecino de una tarea de $X$ tiene que estar en $A$ (si no, una arista $\infty$ cruzaría el corte), y cada turno en $A$ paga $1$ por su arista a $t$.

Sea $\Gamma(X)$ el conjunto de turnos vecinos de $X$ y $t_0 = \max_{i \in X} d_i$. Como cada $i \in X$ se conecta con todos los turnos con $u \le d_i$, $\Gamma(X)$ es el conjunto de turnos con $u \le t_0$, y tiene $m t_0$ elementos. La capacidad del corte es al menos $|S| - |X| + m t_0 < |S|$, es decir, $m t_0 < |X|$. Pero todas las tareas de $X$ tienen plazo a lo sumo $t_0$, así que $|X| \le N_{t_0}(S) \le m t_0$. Contradicción. Entonces el flujo máximo es $|S|$ y $S$ es factible.

**(c)** *(I1)* El vacío es factible. *(I2)* Si $S' \subseteq S$, entonces $N_t(S') \le N_t(S) \le mt$. *(I3)* Sean $A$, $B$ factibles con $|A| < |B|$. Sea $t_0$ el mayor $t \ge 0$ con $N_t(B) \le N_t(A)$ ($t = 0$ cumple, y para $t$ grande $N_t$ es $|\cdot|$, así que $t_0$ es finito). Para todo $s > t_0$ se cumple $N_s(B) > N_s(A)$. En particular, $N_{t_0+1}(B) > N_{t_0+1}(A)$ y $N_{t_0}(B) \le N_{t_0}(A)$, así que $B$ tiene más tareas con plazo exactamente $t_0 + 1$ que $A$, y existe $e \in B \setminus A$ con $d_e = t_0 + 1$. Veamos que $A \cup \{e\}$ es factible, con el conteo de (b):

- para $s \le t_0$, $N_s$ no cambia, porque $d_e > s$;
- para $s \ge t_0 + 1$, $N_s(A \cup \{e\}) = N_s(A) + 1 \le N_s(B) \le m s$, porque $N_s(A) < N_s(B)$ son enteros.

Por lo tanto vale (I3), y es un matroide.

**(d)** *Algoritmo.* Ordenar las tareas por penalización decreciente. Recorrerlas y agregar la tarea $i$ al conjunto $S$ si $S \cup \{i\}$ es factible (consultando el oráculo). Por (c) y el Teorema 1 del capítulo 10, el goloso encuentra un conjunto factible $S^*$ de peso máximo, es decir, de penalización evitada máxima. Las tareas fuera de $S^*$ se hacen tarde y pagan su penalización, así que la penalización total es $\sum_i w_i - w(S^*)$, la mínima. El plan de $S^*$ sale en $O(n)$: en orden de plazo, la tarea número $k$ va a la máquina $((k-1) \bmod m) + 1$ en el instante $\lceil k/m \rceil$, que es a lo sumo su plazo porque $k \le N_{d}(S^*) \le m d$.

*Oráculo por conteo.* Se mantienen los márgenes $\sigma_t = m t - N_t(S)$ para $t = 1, \dots, n$ (un plazo mayor que $n$ se trata como $n$, porque $|S| \le n$ y $m t \ge t$). Agregar $i$ es posible si y solo si $\sigma_t \ge 1$ para todo $t \ge d_i$, y agregarla resta $1$ a esos márgenes. Cada consulta cuesta $O(n)$ y el total es $O(n^2)$, más $O(n \log n)$ de ordenar. Con un árbol de segmentos (suma en rango, mínimo en rango) la consulta baja a $O(\log n)$ y el total a $O(n \log n)$.

*Oráculo por Hopcroft-Karp.* La red de (a) se puede restringir a los turnos con $u \le \lceil n/m \rceil$: si $S$ es factible, el orden por plazo con la tarea $k$ en el instante $\lceil k/m\rceil$ lo prueba, como arriba. Entonces tiene $V = O(n + m)$ vértices y $E = O(n(n + m))$ aristas. Una consulta corre Hopcroft-Karp desde cero en $O(E\sqrt{V}) = O(n^2\sqrt{n})$ cuando $m \le n$, y las $n$ consultas cuestan $O(n^{3.5})$. Con un solo camino de aumento por consulta, a partir del emparejamiento anterior, cada consulta sería $O(E) = O(n^2)$ y el total $O(n^3)$.

*Cuál conviene.* El conteo, por mucho: $O(n^2)$ (o $O(n\log n)$) contra $O(n^{3.5})$ (o $O(n^3)$). Los dos oráculos responden la misma pregunta, y el conteo la responde sin construir ningún emparejamiento. El plan se reconstruye al final en $O(n)$.
