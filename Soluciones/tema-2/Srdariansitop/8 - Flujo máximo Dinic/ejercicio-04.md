# Pregunta 4: 

**[demostración]** En Edmonds-Karp, una arista es **crítica** en un aumento si da el mínimo y queda saturada. Demuestra que la distancia de $s$ a cada vértice nunca baja, que entre dos veces en que $(u, v)$ es crítica la distancia de $s$ a $u$ sube en al menos 2, y concluye que hay $O(VE)$ aumentos.

---

## Convenciones

Usamos la notación del capítulo. $G_f$ es la red residual del flujo $f$, y $\ell_f(v)$ es la distancia de $s$ a $v$ en $G_f$ contando aristas, con $\ell_f(v) = \infty$ si $v$ no es alcanzable (§7). Edmonds-Karp es el `ford_fulkerson` del capítulo con su BFS: en cada aumento toma un camino de $s$ a $t$ en $G_f$ con el **menor número de aristas** y manda por él el mínimo de sus capacidades residuales.

Las aristas residuales son las $2E$ posiciones de los arreglos del capítulo: la posición $e$ es una arista $(u, v)$ con capacidad residual `cap[e]`, y su gemela $e \oplus 1$ es $(v, u)$. Una posición solo gana capacidad cuando se empuja por su gemela. Que $(u, v)$ sea **crítica** en un aumento quiere decir que está en el camino, que su capacidad residual es el mínimo $x$ que se manda, y que después del aumento queda en 0, o sea que sale de la residual.

Si $f$ es el flujo antes de un aumento y $f'$ el de después, escribimos $\ell = \ell_f$ y $\ell' = \ell_{f'}$.

## La distancia de $s$ a cada vértice nunca baja

**Lema 1 (desigualdad del BFS).** Para todo flujo $f$ y toda arista $(x, y)$ de $G_f$, $\ell_f(y) \le \ell_f(x) + 1$.

*Demostración.* Si $\ell_f(x) = \infty$ no hay nada que probar. Si no, un camino de $s$ a $x$ con $\ell_f(x)$ aristas seguido de $(x, y)$ es un camino de $s$ a $y$ con $\ell_f(x) + 1$ aristas, y la distancia es el mínimo sobre todos los caminos. $\square$

**Lema 2.** Si $P$ es el camino de un aumento de Edmonds-Karp, toda arista $(u, v)$ de $P$ cumple $\ell(v) = \ell(u) + 1$.

*Demostración.* Sea $P = (s = v_0, v_1, \dots, v_k = t)$ con $k = \ell(t)$, porque es un camino más corto. Por el Lema 1, $\ell(v_i) \le i$ para todo $i$ (inducción: $\ell(v_0) = 0$ y cada paso suma a lo sumo 1). Además $\ell(v_i) \ge \ell(t) - (k - i) = i$, porque desde $v_i$ quedan $k - i$ aristas hasta $t$, y si $\ell(v_i)$ fuera menor que $i$ habría un camino de $s$ a $t$ con menos de $k$ aristas. Entonces $\ell(v_i) = i$ y cada arista de $P$ sube exactamente un nivel. $\square$

**Teorema 1.** Para todo vértice $v$ y todo aumento, $\ell'(v) \ge \ell(v)$ (con la convención $\infty \ge \infty$).

*Demostración.*

1. *Qué aristas tiene $G_{f'}$.* El aumento manda $x > 0$ por $P$. Una arista de $G_{f'}$ o ya estaba en $G_f$, o es nueva. Solo puede ser nueva la gemela $(v, u)$ de una arista $(u, v)$ de $P$, porque las capacidades fuera de $P$ y de sus gemelas no cambian y las de $P$ solo bajan.
2. *Todas cumplen la desigualdad del BFS respecto de $\ell$.* Si $(x, y) \in G_{f'}$ ya estaba en $G_f$, el Lema 1 da $\ell(y) \le \ell(x) + 1$. Si es nueva, es $(v, u)$ con $(u, v) \in P$, y por el Lema 2, $\ell(u) = \ell(v) - 1 \le \ell(v) + 1$.
3. *Conclusión.* Sea $v$ con $\ell'(v) = k < \infty$, y sea $s = w_0, w_1, \dots, w_k = v$ un camino en $G_{f'}$. Por el paso 2 y una inducción, $\ell(w_i) \le i$: vale para $i = 0$, y si $\ell(w_{i-1}) \le i - 1$ (en particular es finito), $\ell(w_i) \le \ell(w_{i-1}) + 1 \le i$. Entonces $\ell(v) \le k = \ell'(v)$. Si $\ell'(v) = \infty$, la desigualdad vale trivialmente. $\blacksquare$

El caso $\ell(v) = \infty$ está incluido: el paso 3 muestra que si $v$ es alcanzable después del aumento, ya lo era antes. Un vértice que deja de ser alcanzable no vuelve.

En la red del capítulo (la de la §1), las distancias antes de cada uno de los 4 aumentos son, en el orden $s, a, b, c, d, t$:

| | $\ell(s)$ | $\ell(a)$ | $\ell(b)$ | $\ell(c)$ | $\ell(d)$ | $\ell(t)$ | camino | manda | críticas |
|---|---|---|---|---|---|---|---|---|---|
| aumento 1 | 0 | 1 | 1 | 2 | 2 | 3 | $s\,a\,c\,t$ | 3 | $s \to a$, $a \to c$ |
| aumento 2 | 0 | 2 | 1 | 2 | 3 | 3 | $s\,b\,c\,t$ | 1 | $c \to t$ |
| aumento 3 | 0 | 2 | 1 | 2 | 3 | 4 | $s\,b\,a\,d\,t$ | 2 | $b \to a$ |
| aumento 4 | 0 | 3 | 1 | 2 | 4 | 5 | $s\,b\,c\,a\,d\,t$ | 3 | $c \to a$ (inversa) |
| final | 0 | $\infty$ | 1 | 2 | $\infty$ | $\infty$ | | | |

Ninguna columna baja.

## Entre dos veces críticas, la distancia de $s$ a $u$ sube en al menos 2

**Teorema 2.** Sea $(u, v)$ una arista residual (una posición) que es crítica en el aumento $i$, con distancias $\ell$, y otra vez crítica en un aumento posterior $j > i$, con distancias $\ell'''$. Entonces $\ell'''(u) \ge \ell(u) + 2$.

*Demostración.*

1. En el aumento $i$, $(u, v)$ está en el camino, así que por el Lema 2, $\ell(v) = \ell(u) + 1$.
2. Por ser crítica, después del aumento $i$ su capacidad residual es 0 y $(u, v)$ no está en la residual.
3. En el aumento $j$ está en el camino, así que en algún aumento $m$ con $i < m < j$ recuperó capacidad. La única operación que le da capacidad a una posición es empujar por su gemela: el camino del aumento $m$ usa $(v, u)$. Sean $\ell''$ las distancias antes del aumento $m$. Por el Lema 2 aplicado a ese aumento, $\ell''(u) = \ell''(v) + 1$.
4. Por el Teorema 1, aplicado a cada aumento entre $i$ y $m$, $\ell''(v) \ge \ell(v)$. Entonces
   $$\ell''(u) = \ell''(v) + 1 \ge \ell(v) + 1 = \ell(u) + 2.$$
5. Por el Teorema 1 otra vez, entre $m$ y $j$, $\ell'''(u) \ge \ell''(u) \ge \ell(u) + 2$. $\blacksquare$

El argumento no usa que $(u, v)$ sea una arista original: vale igual para las inversas, que también pueden ser críticas (en el aumento 4 de la tabla lo es $c \to a$, la gemela de $a \to c$).

**Ejemplo.** En las redes al azar del script ninguna arista residual fue crítica dos veces, así que construimos una red, con todas las capacidades 1, donde sí pasa. Tiene los vértices $s, u, v, a, t$ y tres cadenas $b_1 b_2 b_3$, $c_1 c_2 c_3$, $e_1 \dots e_5$, con las aristas $s\,u$, $s\,a$, $s\,c_1$, $u\,v$, $v\,t$, $a\,v$, $u\,b_1 b_2 b_3\,t$, $c_1 c_2 c_3\,u$ y $v\,e_1 \dots e_5\,t$ ($V = 16$, $E = 19$). Edmonds-Karp hace tres aumentos:

| aumento | camino | $\ell(u)$ | $\ell(v)$ | qué le pasa a $u \to v$ |
|---|---|---|---|---|
| 1 | $s\,u\,v\,t$ | 1 | 2 | crítica (todas las capacidades son 1) |
| 2 | $s\,a\,v\,u\,b_1 b_2 b_3\,t$ | 3 | 2 | se usa la inversa $v \to u$: revive |
| 3 | $s\,c_1 c_2 c_3\,u\,v\,e_1 \dots e_5\,t$ | 4 | 5 | crítica otra vez |

En el aumento 2 se cumple $\ell''(u) = \ell''(v) + 1 = 3 \ge \ell(u) + 2$, y en el 3, $\ell'''(u) = 4$: sube 3, al menos 2 como dice el teorema.

## Hay $O(VE)$ aumentos

**Teorema 3.** Edmonds-Karp hace a lo sumo $2E\left(\left\lfloor \frac{V-2}{2} \right\rfloor + 1\right) \le VE$ aumentos, y por lo tanto corre en $O(VE^2)$.

*Demostración.*

1. *Cada aumento tiene al menos una arista crítica:* la que da el mínimo $x$ queda con capacidad $x - x = 0$.
2. *Una posición es crítica pocas veces.* Si $(u, v)$ es crítica en un aumento, $u$ está en un camino más corto de $s$ a $t$ y $u \ne t$, así que $0 \le \ell(u) \le \ell(t) - 1 \le V - 2$, porque un camino más corto no repite vértices y tiene a lo sumo $V - 1$ aristas. Si es crítica en los aumentos $i_1 < i_2 < \dots < i_r$, con valores $x_1, x_2, \dots, x_r$ de $\ell(u)$, el Teorema 2 da $x_{q+1} \ge x_q + 2$, luego $V - 2 \ge x_r \ge x_1 + 2(r - 1) \ge 2(r - 1)$ y $r \le \lfloor (V-2)/2 \rfloor + 1$.
3. *Conteo.* Hay $2E$ posiciones. Sumando el paso 2 sobre todas, hay a lo sumo $2E(\lfloor (V-2)/2 \rfloor + 1)$ pares (aumento, arista crítica), y por el paso 1 cada aumento aporta al menos un par. Como $\lfloor (V-2)/2 \rfloor + 1 \le V/2$, son a lo sumo $VE$ aumentos.
4. *Tiempo.* Cada aumento es una BFS más el recorrido del camino, $O(V + E)$, que es $O(E)$ si todo vértice está conectado a $s$ (los demás no cambian nada). En total, $O(VE \cdot E) = O(VE^2)$. $\blacksquare$

Es la misma cota que la §11 saca del invariante del Lema 3, contada de otra manera: allí se agrupan los aumentos por la distancia de $s$ a $t$ (a lo sumo $E$ por cada uno de los $V - 1$ valores), y aquí se reparten entre las aristas que saturan.

**Comprobación.** El script corre Edmonds-Karp sobre 1 992 redes al azar y en capas (las mismas familias del capítulo, con hasta 14 vértices), y en cada aumento comprueba con `assert` que ninguna distancia baja, que entre dos veces críticas $\ell(u)$ sube en al menos 2 y que los aumentos no pasan de $VE$. Todo pasa. El mayor cociente aumentos$/(VE)$ es 0.25, y ninguna arista fue crítica más de una vez en esas redes: la cota es holgada en redes típicas, y hace falta construir redes a propósito, como la de arriba, para ver el salto.

**Conclusión.** La distancia de $s$ a cada vértice nunca baja porque las únicas aristas que aparecen en la residual retroceden un nivel. Para que una arista saturada vuelva a ser crítica hay que usar su inversa, lo que empuja la distancia de su cola dos niveles más lejos. Como esa distancia no pasa de $V - 2$, cada una de las $2E$ aristas residuales es crítica a lo sumo $V/2$ veces, y hay a lo sumo $VE$ aumentos.

## Código

`extra 04/generate.py` implementa Edmonds-Karp con la BFS del capítulo y guarda, antes de cada aumento, las distancias y las aristas críticas. La salida está en `salida.txt`.

**`fig1_distancias_no_bajan.png` (la distancia nunca baja).** Las distancias $\ell(v)$ de los seis vértices de la red del capítulo antes de cada aumento y al final; $\infty$ se dibuja arriba, en la línea punteada. Ninguna curva baja, como dice el Teorema 1.

**`fig2_esquema_salto_2.png` (el salto de 2).** Los tres momentos de la demostración del Teorema 2: $(u, v)$ crítica, con $\ell(v) = \ell(u) + 1$; más tarde se usa la inversa $(v, u)$ (en verde), con $\ell''(u) = \ell''(v) + 1 \ge \ell(u) + 2$; y $(u, v)$ crítica otra vez, con $\ell'''(u) \ge \ell(u) + 2$.

**`fig3_linea_de_tiempo_criticas.png` (el ejemplo construido).** Para la red construida, una fila por arista residual y un punto rojo en cada aumento en que es crítica, con el valor de $\ell(u)$ de su cola. La fila $u \to v$ tiene dos puntos, con $\ell(u) = 1$ y $\ell(u) = 4$, y entre ellos la inversa $v \to u$ aparece en el aumento 2.

**`fig4_comprobacion.png` (comprobación experimental).** A la izquierda, los aumentos de cada una de las 1 992 redes contra $V \cdot E$: todos los puntos quedan muy por debajo de la recta. A la derecha, para cada $V$, el máximo de veces que una misma arista fue crítica (siempre 1) contra la cota $\lfloor (V-2)/2 \rfloor + 1$. Respalda la demostración, pero no la sustituye.
