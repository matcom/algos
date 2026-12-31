# Pregunta 2: 

**[traza]** Un grafo bipartito tiene las listas $x_0{:}\ y_2, y_3, y_4$; $x_1{:}\ y_1, y_2, y_3$; $x_2{:}\ y_2$; $x_3{:}\ y_1$; $x_4{:}\ y_2$. Ejecuta Hopcroft-Karp (Dinic sobre la red de la §12) con los $x$ en ese orden: fases, distancias y emparejamiento. Con $S$ el lado de la fuente del corte de la residual final, demuestra que $(X \setminus S) \cup (Y \cap S)$ toca todas las aristas y tiene el tamaño del emparejamiento, y concluye que este es máximo sin enumerar nada.

---

## Convenciones

$X = \{x_0, \dots, x_4\}$ e $Y = \{y_1, y_2, y_3, y_4\}$, los $y$ que aparecen en las listas. (Si además hubiera un $y_0$ aislado, no cambiaría nada: no le entra ninguna arista, así que nunca es alcanzable desde $s$, no queda en $S$ y no entra en $C$.)

La red es la de la §12, construida con `red_bipartita` del capítulo: $s \to x_i$ para $x_0, \dots, x_4$ en ese orden, después las aristas $x \to y$ en el orden de las listas, y por último $y \to t$. Todas tienen capacidad 1. Con `red` de la §2, las listas de adyacencia quedan así (con $^*$ las gemelas, que empiezan con residual 0):

| vértice | lista | vértice | lista |
|---|---|---|---|
| $s$ | $x_0, x_1, x_2, x_3, x_4$ | $y_1$ | $x_1^*, x_3^*, t$ |
| $x_0$ | $s^*, y_2, y_3, y_4$ | $y_2$ | $x_0^*, x_1^*, x_2^*, x_4^*, t$ |
| $x_1$ | $s^*, y_1, y_2, y_3$ | $y_3$ | $x_0^*, x_1^*, t$ |
| $x_2$ | $s^*, y_2$ | $y_4$ | $x_0^*, t$ |
| $x_3$ | $s^*, y_1$ | $t$ | $y_1^*, y_2^*, y_3^*, y_4^*$ |
| $x_4$ | $s^*, y_2$ | | |

Por la §12, el emparejamiento $M$ son las aristas $x \to y$ con flujo 1, y $|M| = |f|$. En la residual, una arista $x\,y$ de $M$ aparece al revés, $y \to x$, y una que no está en $M$ aparece tal cual. Así, un camino de aumento alterna aristas fuera de $M$ (de $X$ a $Y$) y aristas de $M$ (de $Y$ a $X$).

## Las fases: distancias y emparejamiento

**Fase 1.** Todos los vértices están libres.

$$\ell(s) = 0,\quad \ell(x_i) = 1,\quad \ell(y_j) = 2,\quad \ell(t) = 3.$$

| búsqueda | recorrido | resultado |
|---|---|---|
| 1 | $s \to x_0 \to y_2 \to t$ | aumenta: entra $x_0 y_2$ |
| 2 | $sx_0$ está llena y el puntero de $s$ avanza; $s \to x_1 \to y_1 \to t$ | aumenta: entra $x_1 y_1$ |
| 3 | $s \to x_2 \to y_2$: en $y_2$, $x_0^*$ no sube de nivel y $y_2 t$ está llena, así que vuelve; $s \to x_3 \to y_1$: $y_1 t$ está llena, vuelve; $s \to x_4 \to y_2$: vuelve | 0, fin de la fase |

$M = \{x_0 y_2,\ x_1 y_1\}$, $|M| = 2$.

**Fase 2.** Los libres son $x_2, x_3, x_4$, en el nivel 1. Desde ellos se llega a $y_1$ y $y_2$, en el nivel 2. Por las aristas de $M$ al revés se llega a $x_1$ (por $y_1 \to x_1$) y a $x_0$ (por $y_2 \to x_0$), en el nivel 3, y de ahí a $y_3$ y $y_4$, en el nivel 4:

$$\ell(x_2) = \ell(x_3) = \ell(x_4) = 1,\quad \ell(y_1) = \ell(y_2) = 2,\quad \ell(x_0) = \ell(x_1) = 3,\quad \ell(y_3) = \ell(y_4) = 4,\quad \ell(t) = 5.$$

| búsqueda | recorrido | resultado |
|---|---|---|
| 1 | $s \to x_2 \to y_2 \to x_0$ (por la inversa) $\to y_3 \to t$; en $x_0$, $y_2$ ya está llena y se salta | aumenta: sale $x_0 y_2$, entran $x_2 y_2$ y $x_0 y_3$ |
| 2 | $s \to x_3 \to y_1 \to x_1 \to y_3$, pero $y_3 t$ ya está llena: vuelve hasta $s$; $s \to x_4 \to y_2$: en $y_2$ no queda ninguna arista de nivel con residual, vuelve | 0, fin de la fase |

$M = \{x_0 y_3,\ x_1 y_1,\ x_2 y_2\}$, $|M| = 3$. La distancia pasó de 3 a 5.

**Fase 3.** Los libres son $x_3$ y $x_4$:

$$\ell(x_3) = \ell(x_4) = 1,\ \ \ell(y_1) = \ell(y_2) = 2,\ \ \ell(x_1) = \ell(x_2) = 3,\ \ \ell(y_3) = 4,\ \ \ell(x_0) = 5,\ \ \ell(y_4) = 6,\ \ \ell(t) = 7.$$

| búsqueda | recorrido | resultado |
|---|---|---|
| 1 | $s \to x_3 \to y_1 \to x_1 \to y_3 \to x_0 \to y_4 \to t$ | aumenta: salen $x_1 y_1$ y $x_0 y_3$, entran $x_3 y_1$, $x_1 y_3$ y $x_0 y_4$ |
| 2 | $s \to x_4 \to y_2 \to x_2$: la única arista de $x_2$ es $x_2 y_2$, que ya está en $M$; vuelve hasta $s$ | 0, fin de la fase |

$M = \{x_0 y_4,\ x_1 y_3,\ x_2 y_2,\ x_3 y_1\}$, $|M| = 4$. La distancia pasó de 5 a 7. El camino de aumento usa 5 aristas del grafo bipartito: tres que entran en $M$ y, recorridas al revés, las dos que salen, $x_1 y_1$ y $x_0 y_3$.

**Fin.** En la BFS siguiente solo $x_4$ está libre. Desde $x_4$ se llega a $y_2$, desde $y_2$ a $x_2$ (por su arista de $M$ al revés), y desde $x_2$ no se sigue, porque su única arista ya está en $M$. $t$ no es alcanzable, así que Dinic termina.

| fase | distancia | caminos de aumento | $\lvert M \rvert$ |
|---|---|---|---|
| 1 | 3 | $s\,x_0\,y_2\,t$, $s\,x_1\,y_1\,t$ | 2 |
| 2 | 5 | $s\,x_2\,y_2\,x_0\,y_3\,t$ | 3 |
| 3 | 7 | $s\,x_3\,y_1\,x_1\,y_3\,x_0\,y_4\,t$ | 4 |

## El corte de la residual final y el cubrimiento

De la última BFS,

$$S = \{s,\ x_4,\ y_2,\ x_2\},\qquad C = (X \setminus S) \cup (Y \cap S) = \{x_0, x_1, x_3\} \cup \{y_2\}.$$

Se comprueba a mano que $C$ toca todas las aristas: las de $x_0$, $x_1$ y $x_3$ por su extremo izquierdo, y las de $x_2$ y $x_4$ (que son $x_2 y_2$ y $x_4 y_2$) por $y_2$. Además $|C| = 4 = |M|$. Las aristas del corte son $s x_0$, $s x_1$, $s x_3$ y $y_2 t$: la capacidad es 4.

Esto no es casualidad. Lo demostramos en general para el $S$ que deja Dinic (o cualquier algoritmo que termina con un flujo máximo entero) en la red de la §12.

**Lema A.** No hay ninguna arista $x\,y$ del grafo con $x \in S$ e $y \notin S$.

**Demostración.** Sea $x\,y$ una arista con $x \in S$. Hay dos casos.

1. *Flujo 0 en $x \to y$.* Su residual es $1 - 0 = 1$, así que $x \to y$ está en $G_f$ e $y$ es alcanzable: $y \in S$.
2. *Flujo 1 en $x \to y$.* Sale 1 de $x$. Por conservación entra 1, y la única arista que entra en $x$ es $s \to x$, así que $f(s, x) = 1$ y su residual es 0. Las aristas de $G_f$ que entran en $x$ son entonces solo las inversas $y' \to x$ de aristas $x \to y'$ con flujo 1, y como de $x$ sale 1 en total, la única es $y \to x$. Como $x \ne s$ y $x \in S$, hay un camino de $s$ a $x$ en $G_f$, y su última arista entra en $x$: es $y \to x$. Luego $y \in S$. $\square$

**Lema B.** $C$ toca todas las aristas, y $|C| = |M|$.

**Demostración.**

1. *Toca todas las aristas.* Sea $x\,y$ una arista. Si $x \notin S$, entonces $x \in X \setminus S \subseteq C$. Si $x \in S$, por el Lema A $y \in S$, y entonces $y \in Y \cap S \subseteq C$.
2. *Tamaño.* Como Dinic terminó, $t \notin S$, y $(S, T)$ es un corte. Sus aristas de $S$ a $T$ son de tres clases: $s \to x$ con $x \notin S$, que son $|X \setminus S|$; $x \to y$ con $x \in S$, $y \notin S$, que no hay por el Lema A; e $y \to t$ con $y \in S$, que son $|Y \cap S|$. Todas tienen capacidad 1, así que $c(S, T) = |X \setminus S| + |Y \cap S| = |C|$ (las dos partes de $C$ son disjuntas porque una está en $X$ y la otra en $Y$).
3. Por la demostración de (2) ⇒ (3) del teorema de la §6, el corte de los alcanzables en la residual de un flujo sin camino de aumento cumple $c(S, T) = |f|$, y por la §12, $|f| = |M|$. Luego $|C| = |M|$. $\square$

**Teorema.** $M$ es un emparejamiento máximo.

**Demostración.** Sea $M'$ un emparejamiento cualquiera. Por el Lema B, cada arista de $M'$ tiene al menos un extremo en $C$; elijamos uno para cada arista. Dos aristas distintas de $M'$ no comparten extremos, así que los vértices elegidos son distintos. Entonces $|M'| \le |C| = |M|$. $\blacksquare$

No hizo falta enumerar ningún emparejamiento: $C$ es un **certificado**, un cubrimiento de las aristas del mismo tamaño que $M$, y cualquiera puede comprobar en tiempo lineal que toca todas las aristas y que $|C| = |M|$. Es el teorema de König (en un grafo bipartito, el emparejamiento máximo y el cubrimiento mínimo por vértices tienen el mismo tamaño), obtenido como caso particular del teorema de la §6.

Como control, el script enumera los subconjuntos de aristas y los de vértices. El emparejamiento máximo vale 4, y hay cuatro cubrimientos de tamaño 4, entre ellos el nuestro. La demostración no usa esta enumeración.

**Conclusión.** Hopcroft-Karp hace tres fases, de distancias 3, 5 y 7, y deja $M = \{x_0 y_4, x_1 y_3, x_2 y_2, x_3 y_1\}$. La residual final da $S = \{s, x_2, x_4, y_2\}$ y $C = \{x_0, x_1, x_3, y_2\}$, que toca todas las aristas y tiene tamaño 4 = $|M|$. Como un emparejamiento no puede tener más aristas que vértices tiene un cubrimiento, $M$ es máximo.

## Código

`extra 02/generate.py` construye la red con `red_bipartita` y corre `dinic` del capítulo, con `empujar` instrumentado para anotar cada búsqueda. Imprime las listas, los niveles de cada fase, cada búsqueda y el emparejamiento después de cada fase. Al final lee $S$, arma $C$, comprueba que toca todas las aristas y que $|C| = |M|$, y como control enumera emparejamientos y cubrimientos. La salida está en `salida.txt`.

**`fig1_grafo.png` (el grafo).** El grafo bipartito del enunciado.

**`fig2_fases.gif` (las fases, animación).** Un fotograma al empezar cada fase, con el nivel $\ell$ de cada vértice, y otro por cada camino de aumento. En verde, el emparejamiento y las aristas que entran por el camino; en rojo punteado, las aristas de $M$ que el camino recorre al revés y que salen del emparejamiento.

**`fig3_fases.png` (resumen de las fases).** El emparejamiento al terminar cada fase, con los niveles con que empezó: 2, 3 y 4 aristas, con distancias 3, 5 y 7.

**`fig4_cubrimiento.png` (el certificado).** El emparejamiento final, con los vértices de $S$ en azul y los de $C$ con aro naranja. Cada arista toca un aro, y cada arista de $M$ toca exactamente uno.
