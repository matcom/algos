# Pregunta 7: 

**Modelar.** Al terminar, ¿cómo obtienes un corte mínimo de la red residual? Demuestra que su capacidad es igual al flujo. Después demuestra que se puede leer **antes** de terminar, en cuanto ningún activo tiene camino residual a $t$. ¿Para qué sirve eso si solo se quiere el valor del flujo?

---

## Notación

$f$ es el preflujo del momento, $e(v)$ el exceso, y un **corte** es una partición $(S, T)$ con $s \in S$ y $t \in T$; su capacidad es $c(S, T) = \sum_{u \in S,\, v \in T} c(u, v)$. Usamos dos hechos de cualquier preflujo:

- **Flujo neto por un corte.** Sumando los excesos de los vértices de $T$, el flujo entre vértices de $T$ se cancela y queda
  $$\sum_{v \in T} e(v) = \sum_{u \in S,\, v \in T} f(u, v) - \sum_{v \in T,\, u \in S} f(v, u). \tag{1}$$
- **Aristas no residuales.** Si no hay ninguna arista residual de $S$ a $T$, entonces $f(u, v) = c(u, v)$ en cada arista de $S$ a $T$ (si no, $(u, v)$ sería residual) y $f(v, u) = 0$ en cada arista de $T$ a $S$ (si no, su inversa $(u, v)$ sería residual). En ese caso, (1) da
  $$\sum_{v \in T} e(v) = c(S, T). \tag{2}$$

## Al terminar: el corte de la red residual

**Cómo se obtiene.** Al terminar, se toma $S$ = los vértices alcanzables desde $s$ en la red residual (una búsqueda en anchura desde $s$ por aristas de capacidad residual positiva), y $T$ = el resto.

**Teorema 1.** Al terminar el algoritmo, $(S, T)$ es un corte, y su capacidad es igual al valor del flujo. Por lo tanto es un corte mínimo.

*Demostración.*

1. *Es un corte.* $s \in S$ por definición. Y $t \notin S$: por la última línea de la demostración de la §4, no hay camino residual de $s$ a $t$.
2. *No hay aristas residuales de $S$ a $T$.* Si $(u, v)$ fuera residual con $u \in S$, entonces $v$ sería alcanzable desde $s$, y estaría en $S$.
3. *Capacidad.* Al terminar no hay activos: todo vértice distinto de $s$ y $t$ tiene exceso 0. Por (2), $c(S, T) = \sum_{v \in T} e(v) = e(t)$, que es el valor del flujo.
4. *Es mínimo.* Todo flujo vale a lo sumo la capacidad de cualquier corte (capítulo 13). El nuestro vale $c(S, T)$, así que ningún corte tiene menos capacidad. $\blacksquare$

Con la misma demostración, cambiando el paso 2, sirve también el otro corte natural: $T'$ = los vértices que **llegan** a $t$ en la residual y $S' = V \setminus T'$. No hay aristas residuales de $S'$ a $T'$, porque si $(u, v)$ lo fuera y $v$ llegara a $t$, también llegaría $u$. En general $S \subseteq S'$, y los dos son mínimos.

## Antes de terminar

**Teorema 2.** Supongamos que en algún momento del genérico ningún vértice activo tiene camino residual a $t$. Sea $T'$ el conjunto de vértices que llegan a $t$ en la residual de ese momento, y $S' = V \setminus T'$. Entonces:

1. $(S', T')$ es un corte, y $c(S', T') = e(t)$ en ese momento;
2. $(S', T')$ es un corte mínimo, y el valor del flujo máximo es el $e(t)$ de ese momento.

*Demostración.*

1. *Es un corte.* $t \in T'$. Y $s \in S'$: no hay camino residual de $s$ a $t$, ni siquiera con un preflujo. El argumento de la última línea de la §4 solo usa el invariante: un camino simple de $s$ a $t$ daría $V = h(s) \le h(t) + (V - 1) = V - 1$.
2. *No hay aristas residuales de $S'$ a $T'$*, por el mismo argumento de arriba: la definición de $T'$ es cerrada hacia atrás.
3. *Los vértices de $T'$ no tienen exceso, salvo $t$.* Un $v \in T'$, $v \ne t$, con exceso sería un activo que llega a $t$, y no hay ninguno por hipótesis. Por (2), $c(S', T') = \sum_{v \in T'} e(v) = e(t)$.
4. *Es mínimo.* Sea $F$ el valor del flujo máximo. Por un lado, $F \le c(S', T') = e(t)$, por el capítulo 13. Por otro, $t$ nunca empuja (no es activo nunca), así que $e(t)$ no baja durante la ejecución; al terminar, el algoritmo entrega un flujo de valor $e_{\text{final}}(t) = F$ (§4). Entonces $e(t) \le F$. Juntando, $F = e(t) = c(S', T')$. $\blacksquare$

Sobre el paso 4: desde ese momento, **nada más llega a $t$**. Todo el trabajo que queda es devolver a $s$ el exceso que no cabe.

**¿Cómo se sabe que se llegó a ese momento?** Con las alturas: por el ejercicio 4, un vértice con $h \ge V$ no llega a $t$. Si todos los activos tienen $h \ge V$, la condición se cumple. Con un relabel global las alturas de los que llegan a $t$ son distancias exactas, menores que $V$, así que tras uno la condición es exactamente "todos los activos tienen $h \ge V$". En mayor etiqueta basta mirar la cubeta más alta con activos por debajo de $V$.

**Ejemplo.** En la red de la §2, el genérico hace 22 operaciones, con flujo 3. En el paso 18 el único activo es $c$, con exceso 2, y acaba de saturar $c \to t$; $a$ y $b$ tampoco llegan a $t$ ($a \to c$, $b \to c$ y $b \to t$ están llenas). Entonces $T' = \{t\}$, $S' = \{s, a, b, c\}$, y el corte cruza $c \to t$ (2) y $b \to t$ (1): capacidad 3, que ya es $e(t)$. Las 4 operaciones restantes solo devuelven las 2 unidades de $c$ a $s$. Al terminar, los alcanzables desde $s$ son también $\{s, a, b, c\}$.

## ¿Para qué sirve si solo se quiere el valor del flujo?

Para **parar antes**. Si solo interesa el valor (o el corte mínimo, que es lo que piden muchas aplicaciones, como la selección de proyectos del capítulo 13), en cuanto ningún activo llega a $t$ ya se tiene: es $e(t)$. Lo que falta, devolver el exceso a $s$, no cambia ni el valor ni el corte; solo convierte el preflujo en un flujo. Y esa parte puede ser la mayoría del trabajo: es el vaivén de la §11.

Así trabajan las implementaciones prácticas: en una **primera fase** solo descargan activos por debajo de $V$, y terminan cuando no queda ninguno, con el valor y el corte mínimo. Si además hace falta el flujo, una **segunda fase** devuelve el exceso a $s$. Esta segunda fase se puede hacer sin push-relabel, por ejemplo descomponiendo el preflujo y deshaciendo caminos y ciclos, y suele ser mucho más barata que seguir empujando.

**Cuánto se ahorra.** El script busca en el diario del genérico el primer estado en que ningún activo llega a $t$ y mide qué fracción de las operaciones viene después.

| familia | redes | mediana | media | exactamente 0 | al menos la mitad |
|---|---|---|---|---|---|
| al azar ($V = 3$ a $8$) | 956 | 0.71 | 0.57 | 307 | 594 |
| en capas | 48 | 0.08 | 0.43 | 24 | 21 |
| embudo ($V = 10$ a $30$) | 30 | 0.07 | 0.28 | 10 | 8 |

La distribución es muy desigual. En las redes donde ningún exceso tiene que volver a $s$, el corte solo se puede leer al final, y no se ahorra nada (la columna "exactamente 0"). En las demás se ahorra mucho: en un embudo con $V = 20$, el valor 375 ya está en el paso 137 de 781, y el **82 %** de las operaciones solo devuelve exceso a $s$. En 404 de las redes al azar el corte se lee ya en el paso 0, porque al saturar las aristas de $s$ ningún activo llega a $t$ (en 121 de ellas el flujo es positivo y llega todo por aristas $s \to t$).

**Comprobación.** En 1 578 redes (al azar, en capas y embudos), el script comprueba con `assert` que, al terminar, los dos cortes (alcanzables desde $s$, y los que no llegan a $t$) tienen capacidad igual al flujo, y que coinciden con el corte mínimo por fuerza bruta cuando $V \le 12$. En el primer estado en que ningún activo llega a $t$, comprueba que los vértices de $T'$ distintos de $t$ tienen exceso 0, que $e(t)$ ya es el valor final y que la capacidad del corte $(S', T')$ es ese valor.

**Conclusión.** Al terminar, los vértices alcanzables desde $s$ en la residual forman el lado $S$ de un corte mínimo: no salen aristas residuales, así que todas las que cruzan están saturadas y las de vuelta vacías, y la capacidad es el flujo. El mismo argumento, con $T'$ = los que llegan a $t$, funciona antes de terminar, en cuanto ningún activo llega a $t$: los de $T'$ no tienen exceso salvo $t$, y la capacidad del corte es $e(t)$, que ya no puede crecer. Si solo se quiere el valor, el algoritmo puede parar ahí y ahorrarse devolver el exceso a $s$.

## Código

`extra 07/generate.py` usa el `generico` del capítulo sin cambios y lee los cortes de la residual guardada en el `diario`, con búsquedas en anchura desde $s$ y hacia atrás desde $t$. La salida está en `salida.txt`.

**`fig1_corte_temprano.png` (el ejemplo).** La red de la §2 en el paso 18, con alturas y excesos: $S' = \{s, a, b, c\}$ en azul, $t$ en naranja, y las dos aristas del corte en rojo, saturadas, con capacidad total $3 = e(t)$.

**`fig2_trabajo_sobrante.png` (comprobación experimental).** Para cada familia, un histograma de la fracción de operaciones que vienen después del momento en que se puede leer el corte, en escala logarítmica. Se ve la distribución desigual: muchas redes en 0, muchas en 1, y el resto repartido. Respalda la demostración, pero no la sustituye.

**`fig3_valor_antes_de_terminar.png` (una corrida).** El embudo con $V = 20$: $e(t)$ (verde) llega a 375 en el paso 137 (línea morada) y no se mueve más, mientras lo devuelto a $s$ (gris) sube solo al final.
