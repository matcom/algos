# Ejercicio 10: tareas con plazos en varias máquinas

> 10. **[modelar] ★** (capítulos 10 y 13) Hay $n$ tareas de duración 1, la tarea $i$ con
>     plazo $d_i$ y penalización $w_i$, y ahora hay $m$ máquinas iguales. (a) Modela la
>     factibilidad de un conjunto como un emparejamiento bipartito entre tareas y turnos
>     $(\text{máquina}, \text{instante})$. (b) Generaliza el Lema 3 del capítulo 10:
>     demuestra que $S$ es factible si y solo si $N_t(S) \le m\,t$ para todo $t$. Para la
>     dirección difícil, usa Max-Flow Min-Cut del capítulo 13 sobre la red de (a).
>     (c) Demuestra que los conjuntos factibles forman un matroide. (d) Da el algoritmo
>     que minimiza la penalización total y su costo, con dos oráculos: el conteo de (b) y
>     Hopcroft-Karp sobre la red de (a). Da el costo de cada uno por consulta y en
>     total. ¿Cuál conviene?

**Código:** [`ejercicio-10.py`](ejercicio-10.py). Compara los dos oráculos y
contrasta la penalización del goloso con la de enumerar todos los órdenes.
En caminos largos, la DFS recursiva de Hopcroft-Karp (`aumentar`) puede alcanzar
el límite de recursión de Python. En esos casos conviene usar una pila explícita.

**Resultado.** El goloso por penalización decreciente sigue siendo óptimo.
Con el oráculo de conteo cuesta $O(n^2)$ en total.

**Intuición.** Si una tarea puede terminar en el instante $t$, también puede
ocupar cualquiera de los turnos anteriores. Por eso, entre varias tareas basta
mirar la de mayor plazo para saber qué turnos aparecen en la unión de sus vecinos.

## (a) De tareas a turnos

Como en el capítulo 10, los plazos son enteros positivos y $w_i\ge 0$.
Hay $m\ge 1$ máquinas disponibles desde el instante 0. Para consultar un
conjunto $S$ de $k$ tareas, usemos $\delta_i=\min(d_i,k)$. Podemos quitar
los tiempos ociosos de cada máquina sin retrasar ninguna tarea. Así todas
terminan a más tardar en $k\le n$, aun si algún plazo es enorme.

A la izquierda ponemos las tareas de $S$ y a la derecha los turnos $(a,t)$,
con $1\le a\le m$ y $1\le t\le k$. El turno ocupa la máquina $a$ desde
$t-1$ hasta $t$. Unimos $i$ con todos los turnos de $t\le\delta_i$.
Un horario a tiempo, una vez compactado, asigna turnos distintos a las tareas.
Recíprocamente, un emparejamiento que cubra $S$ da el horario al ejecutar
cada tarea en su turno asignado.

Orientamos las aristas de tareas a turnos, agregamos una fuente con arcos a
cada tarea y un sumidero al que apunta cada turno. Todos los arcos tienen
capacidad 1. Un flujo entero de valor $k$ equivale a cubrir $S$: cada tarea
envía su unidad a un turno y ningún turno recibe dos.

## (b) El criterio de los plazos

Sea $N_t(S)=|\{i\in S:d_i\le t\}|$. Si $S$ es factible, esas tareas
ocupan turnos distintos entre los $mt$ que terminan hasta $t$. Luego
$N_t(S)\le mt$. Para $t\ge k$ la desigualdad es automática, incluso si
usamos los plazos recortados, y para $t<k$ el recorte no cambia el conteo.

Supongamos ahora que se cumplen todas las desigualdades. Tomemos **un corte
cualquiera** y llamemos $X$ al conjunto de tareas del lado de la fuente.
Los arcos de la fuente a las demás tareas aportan $k-|X|$. Si $X$ es vacío,
ya tenemos $k$. En otro caso, sea $r=\max_{i\in X}\delta_i$ y elijamos
una tarea $j\in X$ que alcanza ese máximo.

Cada uno de los $mr$ turnos vecinos de $j$ aporta al menos una unidad al corte:

- Si queda del lado de la fuente, cruza su arco al sumidero.
- Si queda del lado del sumidero, cruza el arco de $j$ al turno.

Son arcos distintos entre sí y de los contados al salir de la fuente.
Como todas las tareas de $X$ tienen plazo recortado a lo sumo $r$,

$$
|X|\le |\{i\in S:\delta_i\le r\}|\le mr.
$$

Por tanto el corte tiene capacidad al menos $k-|X|+mr\ge k$. El corte que
deja sola a la fuente tiene capacidad $k$. Por Max-Flow Min-Cut el flujo
máximo vale $k$ y, por integralidad de las capacidades, hay uno entero.
Por (a), $S$ es factible.

## (c) El matroide

El vacío es factible (I1) y al quitar tareas ningún conteo aumenta (I2).
Para el aumento (I3), sean $A,B$ factibles con $|A|<|B|$. Usemos los plazos
originales y sea $h$ el último instante con $N_h(A)=mh$. Existe porque
$N_0(A)=0$ y para $t\ge n$ se tiene $N_t(A)\le |A|<n\le mt$.

Como $N_h(B)\le mh=N_h(A)$, en $B$ hay estrictamente más tareas de plazo
mayor que $h$ que en $A$. Alguna de ellas, $x$, pertenece a $B\setminus A$.
Al agregarla a $A$, hasta $h$ nada cambia. Para todo $t>h$ había al menos
una unidad de holgura, pues los conteos son enteros y $h$ era el último
instante de igualdad. El aumento de a lo sumo 1 cabe en esa holgura.
Por (b), $A\cup\{x\}$ sigue siendo factible.

## (d) Penalización mínima y costo de los oráculos

Partimos de $S=\varnothing$. Recorremos las tareas por $w_i$ decreciente,
con empates arbitrarios, y aceptamos $i$ si el oráculo declara factible
$S\cup\{i\}$. Por (c) y el teorema del goloso del capítulo 10, el conjunto
final maximiza el peso que se salva. En cualquier horario las tareas a tiempo
forman un conjunto factible, así que nadie puede pagar menos que
$\sum_i w_i-\sum_{i\in S} w_i$.

Para alcanzar esa cota, ordenamos $S$ por plazo creciente y asignamos la
tarea de posición $p$ (desde 1) al siguiente turno, llenando las máquinas
de cada instante antes de pasar al próximo. Si su plazo es $d$, entonces
$p\le N_d(S)\le md$, luego termina en $\lceil p/m\rceil\le d$. Completamos
con las rechazadas en cualquier orden. Ninguna puede llegar a tiempo, pues
entonces habría cabido también cuando se consultó su incorporación.

Hacemos $n$ consultas, cada una desde cero. Para una consulta de tamaño $k$:

- **Conteo.** Acumulamos las frecuencias de los plazos recortados en un
  arreglo de tamaño $k+1$. Las sumas parciales dan todos los conteos de (b)
  en $O(k)$ tiempo, incluido construir el arreglo.
- **Hopcroft-Karp.** En el grafo bipartito hay $V=k+mk$ vértices y
  $E=m\sum_{i\in S}\delta_i\le mk^2$ aristas. Inicializar cuesta $O(V+E)$
  a lo sumo. El emparejamiento cuesta $O(E\sqrt V)$ (capítulo 13, §12);
  para $k\ge1$, $E\ge mk$, así que esta cota absorbe la inicialización.

| Oráculo | Por consulta, $k\le n$ | Total, incluida la ordenación |
|---|---:|---:|
| Conteo | $O(k)$ | $O(n^2)$ |
| Hopcroft-Karp | $O(mk^2\sqrt{mk})$ | $O(mn^3\sqrt{mn})$ |

Las ordenaciones cuestan $O(n\log n)$. Conviene el conteo: aprovecha que
los vecinos de cada tarea forman un prefijo de los turnos y su costo no
crece con el número de máquinas.

**Comprobación.** Con dos máquinas y pares $(d_i,w_i)$ iguales a
$(1,8),(1,5),(1,3),(10^6,2)$, solo caben dos de las tres primeras tareas
en el primer instante. El goloso rechaza la de peso 3 y paga 3.
En 200 casos aleatorios de hasta siete tareas, ambos oráculos coincidieron
y el goloso alcanzó el mínimo de la enumeración. Basta enumerar órdenes
sin huecos porque adelantar una tarea a un turno libre nunca aumenta el pago.
