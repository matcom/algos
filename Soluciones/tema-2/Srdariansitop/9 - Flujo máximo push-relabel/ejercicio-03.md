# Pregunta 3: 

**Demostración.** El lema de la §6 da $h(u) \le 2V - 1$. Demuestra que, en el genérico sin heurísticas, ningún vértice llega a $2V - 1$. (Separa los caminos de $u$ a $s$ que pasan por $t$ de los que no.)

---

## Lo que se usa

Del capítulo usamos tres cosas, todas del genérico sin heurísticas:

- el **invariante** de la §3: $h(s) = V$, $h(t) = 0$ y $h(x) \le h(y) + 1$ para toda arista residual $(x, y)$. Sumando a lo largo de un camino residual $x = w_0, w_1, \dots, w_k = y$, queda $h(x) \le h(y) + k$;
- que **solo un reetiquetado cambia una altura**, y solo se reetiqueta un vértice activo (§2);
- el **lema del camino de vuelta** de la §4: si $u$ es activo, hay un camino residual de $u$ a $s$, que se puede tomar simple.

## Ningún vértice llega a $2V - 1$

**Teorema.** En el genérico sin heurísticas, en todo momento $h(u) \le 2V - 2$ para todo vértice $u$. En particular, ninguno llega a $2V - 1$.

*Demostración.*

1. *$s$ y $t$.* Sus alturas son siempre $V$ y $0$, y las dos son menores que $2V - 1$ (porque $V \ge 2$).
2. *Cuándo cambia $h(u)$.* Para $u \ne s, t$, la altura empieza en 0 y solo cambia al reetiquetar $u$. Entre dos reetiquetados no cambia. Basta, entonces, acotar $h(u)$ justo después de cada reetiquetado.
3. *Justo después de reetiquetar $u$.* Reetiquetar no cambia excesos, así que $u$ sigue activo, y el invariante vale (§3). Por el lema del camino de vuelta hay un camino residual **simple** $P$ de $u$ a $s$. Separamos dos casos, según si $P$ pasa por $t$.
4. *Caso 1: $P$ pasa por $t$.* Sea $Q$ el tramo de $P$ que va de $u$ a $t$. Como $P$ es simple y termina en $s$, el vértice $s$ aparece en $P$ solo al final, después de $t$, así que **$Q$ no toca $s$**. Sus vértices son distintos y están en $V \setminus \{s\}$: son a lo sumo $V - 1$, y $Q$ tiene a lo sumo $V - 2$ aristas. Por el invariante sumado sobre $Q$,
   $$h(u) \le h(t) + (V - 2) = V - 2.$$
5. *Caso 2: $P$ no pasa por $t$.* Sus vértices son distintos y están en $V \setminus \{t\}$: son a lo sumo $V - 1$, y $P$ tiene a lo sumo $V - 2$ aristas. Por el invariante,
   $$h(u) \le h(s) + (V - 2) = 2V - 2.$$
6. En los dos casos, $h(u) \le \max(V - 2,\, 2V - 2) = 2V - 2 < 2V - 1$. $\blacksquare$

La demostración del lema de la §6 cuenta $V - 1$ aristas para un camino simple de $u$ a $s$, porque en el peor caso usa todos los vértices. La mejora sale de notar que ese peor caso no puede pasar: si el camino usa $t$, lo que importa es el tramo hasta $t$, que mide desde $h(t) = 0$ y no desde $h(s) = V$; y si no lo usa, le falta un vértice.

**Consecuencias.** Cada vértice se reetiqueta a lo sumo $2V - 2$ veces, y los reetiquetados son a lo sumo $(2V - 2)(V - 2)$ en total, un poco menos que en el corolario de la §6. Además el caso 1 dice algo útil: **un activo que todavía llega a $t$ está por debajo de $V - 1$**. Es la otra cara del ejercicio 4.

## La cota $2V - 2$ se alcanza

No se puede mejorar más. Sea $k = V - 2$ y la cadena $s \to x_1$ con capacidad $k$, $x_i \to x_{i+1}$ con capacidad $k - i$ para $i = 1, \dots, k - 1$, y $t$ sin aristas. Nada llega a $t$, así que todo el exceso tiene que volver a $s$, y el último vértice de la cadena lo devuelve por el camino residual $x_k\, x_{k-1} \dots x_1\, s$, de $k = V - 2$ aristas. El script corre el genérico sobre esta cadena para $V = 3, \dots, 12$, y en todos los casos la mayor altura es exactamente $2V - 2$: con $V = 8$, $x_i$ termina a altura $V + i$, y $x_6$ llega a $14 = 2V - 2$ (figura 3). Que la cota se alcanza lo comprobamos solo para esos valores de $V$; la demostración del teorema vale para todos.

En las redes al azar la cota también se alcanza para $V = 3, 4, 5$ (alturas 4, 6 y 8), pero no para $V = 6, 7, 8$ (9, 10 y 12): hace falta una red con un camino de vuelta tan largo como la cadena.

## Por qué "sin heurísticas"

Con las heurísticas de la §11 la demostración no se aplica tal cual, porque hay otras operaciones que suben alturas:

- El **gap** sube vértices a $V + 1$, que es a lo sumo $2V - 2$ si $V \ge 3$, así que no rompe la cota.
- El **relabel global** del código de la §10 pone a $2V - 1$ los vértices que no llegan ni a $t$ ni a $s$ (`mover(v, nueva[v] or 2 * n - 1)`). Por ejemplo, un vértice interno sin aristas queda a altura $2V - 1$ en el primer relabel global. Esos vértices no tienen exceso, por el lema del camino de vuelta, así que no afectan a la correctitud ni a las cuentas de operaciones, pero sí alcanzan $2V - 1$.

**Comprobación.** El script corre el genérico sobre 6 000 redes al azar de 3 a 8 vértices. Después de cada operación, para cada activo $u$ calcula en la residual la distancia $d_t(u)$ a $t$ y la distancia $d'(u)$ a $s$ sin pasar por $t$, y comprueba con `assert` los dos casos: si $u$ llega a $t$, $h(u) \le d_t(u) \le V - 2$ (15 880 veces); si no, $d'(u)$ existe y $h(u) \le V + d'(u) \le 2V - 2$ (44 982 veces). Ninguna altura pasa de $2V - 2$ en ninguna red.

**Conclusión.** Un vértice solo sube al reetiquetarse, y en ese momento es activo y tiene un camino residual simple a $s$. Si el camino pasa por $t$, el tramo hasta $t$ no toca $s$ y da $h(u) \le V - 2$; si no pasa por $t$, le falta ese vértice y da $h(u) \le V + (V - 2)$. Ninguna altura llega a $2V - 1$, y la cadena con capacidades decrecientes muestra que $2V - 2$ sí se alcanza.

## Código

`extra 03/generate.py` usa el `generico` del capítulo sin cambios, y sobre su `diario` calcula las distancias residuales con búsquedas en anchura hacia atrás. La salida está en `salida.txt`.

**`fig1_dos_casos.png` (la demostración).** Los dos casos: a la izquierda, el camino de vuelta pasa por $t$ y el tramo de $u$ a $t$ (verde) no toca $s$; a la derecha, no pasa por $t$ (morado), y $t$ queda fuera. En los dos, el camino tiene a lo sumo $V - 1$ vértices y $V - 2$ aristas.

**`fig2_alturas_maximas.png` (comprobación experimental).** Para cada $V$, la mayor altura vista en las redes al azar (azul) y en la cadena decreciente (verde), contra $2V - 2$ (naranja) y $2V - 1$ (rojo). Ninguna barra toca la línea roja, y las verdes tocan la naranja. Respalda la demostración, pero no la sustituye.

**`fig3_cadena.png` (la cota se alcanza).** Las alturas de $x_1, \dots, x_6$ en la cadena con $V = 8$, operación por operación: cada $x_i$ sube hasta $V + i$, y $x_6$ llega a $14 = 2V - 2$, una unidad por debajo de $2V - 1$.
