# Ejercicio 6. Tareas con plazos y duraciones cualesquiera

> **Enunciado.** [cambio de hipótesis] (capítulos 9 y 10) En las tareas con plazos del capítulo 10, §8, todas duran 1. Ahora la tarea $i$ dura $t_i \ge 1$ y tiene plazo $d_i$, y un conjunto es factible si sus tareas se pueden hacer una tras otra terminando cada una a tiempo. (a) Con el teorema del retraso máximo del capítulo 9, da un oráculo de costo $O(n \log n)$ que decida si un conjunto es factible. (b) Demuestra que los conjuntos factibles ya no forman un matroide, con una instancia de tres tareas. (c) Construye con el Teorema 2 del capítulo 10 los pesos que hacen fallar al goloso en tu instancia, y comprueba que falla. (d) Si todas las tareas duran lo mismo, $t_i = t$, ¿se recupera el matroide? Demuéstralo o da un contraejemplo.

## Respuesta

- **(a)** Ordenar por plazo y comprobar que cada suma parcial de duraciones no pasa del plazo de su tarea. Cuesta $O(n \log n)$.
- **(b)** Tareas $1: (t=3, d=3)$, $2: (1, 1)$, $3: (1, 2)$. Con $A = \{1\}$ y $B = \{2, 3\}$ falla el intercambio.
- **(c)** Pesos $w_1 = 3$, $w_2 = w_3 = 2$. El goloso saca $3$ y el óptimo es $4$.
- **(d)** Sí, se recupera el matroide.

### Justificación

**(a)** El teorema del retraso máximo (capítulo 9) dice que el orden por plazo creciente minimiza el retraso máximo $\max_i \max(0, \text{fin}_i - d_i)$ entre todos los órdenes. Un conjunto $S$ es factible si y solo si algún orden tiene retraso $0$, y como el mínimo es $0$ en ese caso, si y solo si el orden por plazo tiene retraso $0$. El oráculo ordena $S$ por plazo, $O(n\log n)$, y recorre acumulando las duraciones, $O(n)$: acepta si cada suma parcial es a lo sumo el plazo de su tarea.

**(b)** Tareas $1: t_1 = 3, d_1 = 3$; $2: t_2 = 1, d_2 = 1$; $3: t_3 = 1, d_3 = 2$. Los conjuntos $A = \{1\}$ y $B = \{2, 3\}$ son factibles ($A$ termina en $3$; $B$ termina las tareas en $1$ y $2$), y $|A| < |B|$. Pero ni $A \cup \{2\}$ ni $A \cup \{3\}$ son factibles: en el orden por plazo, la tarea $2$ (o la $3$) va antes y la tarea $1$ termina en $4 > 3$. No hay elemento de $B \setminus A$ que se pueda agregar a $A$, así que falla (I3). (Los factibles siguen siendo un sistema de independencia: al quitar una tarea las demás solo terminan antes.)

**(c)** Los pesos del Teorema 2: los elementos de $A$ pesan más que los de $B \setminus A$. Tomamos $w_1 = 3$ y $w_2 = w_3 = 2$. El goloso toma la tarea $1$ ($w = 3$). Después prueba la $2$ y la $3$ y ambas son infactibles. Su resultado es $\{1\}$ con peso $3$. El conjunto $B = \{2, 3\}$ es factible y pesa $4 > 3$.

**(d)** Con $t_i = t$ para todas, el $k$-ésimo en el orden por plazo termina en $k t$, y es a tiempo si y solo si $k t \le d_i$, es decir $k \le \lfloor d_i / t \rfloor$. Entonces un conjunto es factible si y solo si lo es el mismo conjunto con tareas de duración $1$ y plazos $d_i' = \lfloor d_i/t \rfloor$. Los factibles de tareas unitarias con plazos forman un matroide (capítulo 10, §8, Lema 4), y la reducción no cambia la familia de conjuntos. Por tanto, **se recupera el matroide**. El contraejemplo de (b) no aplica: ahí las duraciones eran $3, 1, 1$.
