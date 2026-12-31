# Pregunta 4: 

**Demostración.** Demuestra que si en algún momento $h(u) \ge V$, entonces $u$ no tiene camino residual a $t$. ¿Qué quiere decir esto sobre el exceso de $u$?

---

## Lo que se usa

- El **invariante** de la §3: $h(t) = 0$ y $h(x) \le h(y) + 1$ para toda arista residual $(x, y)$. Sumado a lo largo de un camino residual de $k$ aristas de $x$ a $y$: $h(x) \le h(y) + k$.
- El **lema del camino de vuelta** de la §4: todo vértice con exceso tiene un camino residual a $s$.
- Que el genérico termina (§6 a §8) y que al terminar el preflujo es un flujo máximo (§4).

## Si $h(u) \ge V$, no hay camino residual de $u$ a $t$

**Lema.** En cualquier momento del genérico, si un vértice $u \ne s$ tiene camino residual a $t$, entonces $h(u) \le V - 2$. En particular, si $h(u) \ge V$, no hay camino residual de $u$ a $t$.

*Demostración.*

1. Supongamos que hay un camino residual de $u$ a $t$, y tomemos uno **simple**, $u = w_0, w_1, \dots, w_k = t$ (quitar ciclos de un camino deja otro camino con los mismos extremos).
2. Sus $k + 1$ vértices son distintos, así que $k + 1 \le V$, y $k \le V - 1$.
3. Por el invariante sumado sobre el camino, $h(u) \le h(t) + k = k \le V - 1$.
4. Si $u \ne s$, el camino no puede pasar por $s$: si pasara, el tramo de $s$ a $t$ sería un camino residual de $s$ a $t$, que da $V = h(s) \le 0 + (V - 1)$, absurdo. Entonces sus vértices están en $V \setminus \{s\}$, son a lo sumo $V - 1$, y $k \le V - 2$. Queda $h(u) \le V - 2$.
5. El mismo argumento con $u = s$ (paso 3) da $V \le V - 1$, absurdo: **nunca hay camino residual de $s$ a $t$**, que es la última línea de la demostración de la §4 (y lo que la §5 muestra que se rompe si $h(s) < V$).
6. Contrarrecíproco: si $h(u) \ge V$ (y de hecho basta $h(u) \ge V - 1$), no hay camino residual de $u$ a $t$. $\blacksquare$

La demostración es la de la última línea de la §4 aplicada a $u$ en lugar de $s$: la altura es una cota inferior de la distancia residual a $t$, y un camino simple no puede medir más de $V - 1$ aristas.

## ¿Qué quiere decir esto sobre el exceso de $u$?

Llamemos $N$ al conjunto de vértices, distintos de $s$, que en un momento dado no tienen camino residual a $t$. El lema dice que todo vértice con $h \ge V - 1$ está en $N$.

**Lema.** Un empuje que sale de un vértice de $N$ termina en otro vértice de $N$ o en $s$. Nunca entrega exceso a un vértice que llega a $t$, ni a $t$.

*Demostración.* El empuje va por una arista residual $(u, v)$. Si $v = t$ o $v$ llegara a $t$, la arista $(u, v)$ seguida de ese camino sería un camino residual de $u$ a $t$, y $u$ no estaría en $N$. $\square$

**Consecuencias para el exceso de $u$ cuando $h(u) \ge V$:**

1. **$u$ no puede mandarlo hacia $t$.** Cada empuje de $u$ lo lleva a un vértice sin camino a $t$, o a $s$ (segundo lema). Y esto no cambia más adelante: la altura de $u$ no baja nunca, y mientras $h(u) \ge V - 1$ el primer lema le prohíbe tener camino a $t$. Desde que $u$ alcanza la altura $V$, **ningún camino residual de $u$ a $t$ vuelve a aparecer**.
2. **El camino que sí tiene es hacia $s$.** Por el lema del camino de vuelta, mientras $u$ tenga exceso hay un camino residual de $u$ a $s$. El algoritmo termina sin activos (§4; termina por las §6 a §8), así que $u$ se queda sin exceso, y todo lo que tenía salió por empujes a vértices sin camino a $t$, o a $s$. Es el exceso que el preflujo inicial mandó de más y que no cabe hacia $t$ desde $u$. Lo habitual es que termine en $s$, como en el ejemplo de abajo. Que las unidades no se pueden seguir una a una lo muestra la precisión de más abajo: un vértice de $N$ de altura baja puede volver a llegar a $t$.
3. **Por eso puede subir sin miedo.** El algoritmo no "sabe" que el exceso de $u$ es sobrante: lo descubre subiendo $u$ por encima de $h(s) = V$, momento en que $u$ puede empujar hacia $s$ por la inversa de una arista de $s$ o por una cadena de vértices que también subieron. Las heurísticas de la §11 adelantan justo esto: el relabel global pone de una vez $h(u) = V + d_s(u)$ a los vértices sin camino a $t$, y el gap los sube por encima de $V$ en cuanto se ve que no pueden bajar a $t$.

**Una precisión.** El conjunto $N$ en general **no** es monótono: un vértice de altura baja que no llega a $t$ puede volver a llegar si un vecino que sí llega le empuja exceso, porque entonces aparece la inversa. En las redes al azar del script pasó 412 veces, y en todas el vértice nunca había pasado de $V - 2$, como exige el primer lema. Lo que sí es definitivo es superar $V - 2$.

**Ejemplo.** En la red de la §2 ($V = 5$), el script sigue el exceso que está en $N$. En el paso 6, $b$ satura $b \to t$ y, con $b \to c$ ya saturada, queda sin camino a $t$ con 1 unidad; esa unidad pasa por $a$ y $b$ (que suben hasta 5 y 6) y vuelve a $s$ en el paso 16. En el paso 18, $c$ manda 2 unidades a $t$ por $c \to t$ y se queda con 2 sin salida; sube a 6, las pasa a $a$, que sube a 6 y las devuelve a $s$ en el paso 22. El flujo final vale 3, y las 3 unidades restantes de las 6 que salieron de $s$ volvieron a $s$.

**Comprobación.** En 6 000 redes al azar de 3 a 8 vértices (48 728 estados del genérico), el script comprueba con `assert` en cada estado que nunca hay camino residual de $s$ a $t$, que ningún vértice con $h \ge V - 1$ llega a $t$, y que ningún empuje sale de $N$ hacia un vértice que llega a $t$. La mayor altura vista de un vértice que llega a $t$ es $1, 2, 3$ para $V = 3, 4, 5$ (igual a $V - 2$) y $3, 3, 4$ para $V = 6, 7, 8$, por debajo de $V - 2$.

**Conclusión.** La altura es una cota inferior de la distancia residual a $t$, y esa distancia, si existe, es a lo sumo $V - 2$ para un vértice distinto de $s$. Si $h(u) \ge V$, $u$ no tiene camino residual a $t$, y como su altura no baja, no lo tendrá nunca más. Su exceso no puede contribuir al flujo: el algoritmo lo devuelve a $s$, que es adonde lleva el camino de vuelta de la §4.

## Código

`extra 04/generate.py` usa el `generico` del capítulo sin cambios y, sobre cada estado del `diario`, calcula con una búsqueda en anchura hacia atrás qué vértices llegan a $t$. La salida está en `salida.txt`.

**`fig1_altura_vs_llega_a_t.png` (comprobación experimental).** Para las redes al azar con $V = 7$, cuántas veces se vio un vértice a cada altura, separado en los que llegan a $t$ (verde) y los que no (rojo), en escala logarítmica. Las barras verdes se acaban antes de la línea naranja, $V - 1$. Respalda la demostración, pero no la sustituye.

**`fig2_mayor_altura_que_llega.png` (la cota $V - 2$).** Para cada $V$, la mayor altura vista de un vértice que llega a $t$, contra $V - 2$ y contra el umbral $V$ del enunciado.

**`fig3_exceso_en_N.png` (el ejemplo).** En la red de la §2, a lo largo de las 22 operaciones del genérico: el exceso que está en vértices sin camino a $t$ (rojo), lo recibido por $t$ (azul) y lo devuelto a $s$ (morado). Cada vez que el rojo sube, termina bajando y el morado sube lo mismo.
