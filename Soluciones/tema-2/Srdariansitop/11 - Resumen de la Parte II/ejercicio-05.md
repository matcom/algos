# Pregunta 5: 

**[demostración]** (capítulos 10 y 13) Sea $M$ el emparejamiento que tiene Dinic sobre la red bipartita del capítulo 13, §12, después de algunas fases, y $M^*$ uno máximo. (a) Demuestra que después de la primera fase $M$ es maximal: ninguna arista del grafo tiene sus dos extremos libres. ¿Qué fracción de $|M^*|$ garantiza eso? Compáralo con lo que garantiza el goloso del capítulo 10, §10, y su ejercicio 10. (b) Sea $j$ el número de aristas de $M$ en un camino de aumento más corto. Demuestra que $|M| \ge \frac{j}{j+1} |M^*|$, con los Lemas 5 y 6 y la descomposición en caminos de la §12. (c) Usa el Lema 3 del capítulo 13 y la paridad de las distancias en la red bipartita para decir qué fracción de $|M^*|$ garantiza Dinic si se detiene después de $p$ fases.

---

**Modelo (capítulo 13, §12).** El grafo bipartito tiene lados $L$ y $R$ y aristas $E$. La red agrega una fuente $s$ con un arco $s \to x$ a cada $x \in L$, un sumidero $t$ con un arco $y \to t$ desde cada $y \in R$, y orienta cada arista $xy$ como $x \to y$; todas las capacidades son 1. Un flujo entero $f$ y un emparejamiento $M$ se corresponden: $xy \in M$ si y solo si $f(x \to y) = 1$, y entonces $f(s \to x) = f(y \to t) = 1$. Por conservación, $x \in L$ está emparejado si y solo si $f(s \to x) = 1$, porque es el único arco que entra a $x$, e $y \in R$ si y solo si $f(y \to t) = 1$. Además $|f| = |M|$. Una **fase** es una BFS en la residual más un flujo bloqueante del grafo de niveles: un flujo donde todo camino de $s$ a $t$ del grafo de niveles tiene un arco saturado.

**Los arcos de la residual $G_f$.** Para un $M$ dado, los arcos con capacidad residual 1 son:

- $s \to x$ si $x$ está libre, y $x \to s$ si está emparejado;
- $x \to y$ si $xy \in E \setminus M$, e $y \to x$ si $xy \in M$;
- $y \to t$ si $y$ está libre, y $t \to y$ si está emparejado.

## (a) Después de la primera fase, $M$ es maximal

**Lema 1.** Si $E \ne \varnothing$, después de la primera fase ninguna arista de $E$ tiene sus dos extremos libres.

*Demostración.*

1. *El grafo de niveles de la primera fase.* El flujo empieza en 0 y la residual es la red. La BFS pone a $s$ en el nivel 0, a todo $x \in L$ en el nivel 1, a todo $y \in R$ con alguna arista en el nivel 2 y a $t$ en el nivel 3. El grafo de niveles contiene todos los arcos que suben un nivel: cada $s \to x$, cada $x \to y$ con $xy \in E$, y cada $y \to t$ con $y$ en el nivel 2.
2. *Supongamos que $xy \in E$ tiene los dos extremos libres* al final de la fase. Por el modelo, $f(s \to x) = 0$ y $f(y \to t) = 0$. Como lo que sale de $x$ es lo que entra, también $f(x \to y) = 0$.
3. *Contradicción.* El camino $s \to x \to y \to t$ está en el grafo de niveles (paso 1), y ninguno de sus tres arcos está saturado (paso 2). Eso contradice que el flujo de la fase es bloqueante. $\square$

**Sigue siendo maximal en las fases siguientes.** En el grafo de niveles los arcos suben exactamente un nivel, así que nunca usan $x \to s$ ni $t \to y$, que bajan al nivel de $s$ o salen de $t$. Entonces ninguna fase baja el flujo de un $s \to x$ ni de un $y \to t$: los vértices emparejados siguen emparejados, y si toda arista tenía un extremo emparejado, lo sigue teniendo. El script lo comprueba en cada fase.

**Lema 2 (lo que garantiza un emparejamiento maximal).** Si $M$ es maximal, $|M| \ge \frac12 |M^*|$.

*Demostración.* Sea $V(M)$ el conjunto de vértices emparejados por $M$, con $|V(M)| = 2|M|$. Como $M$ es maximal, toda arista de $M^*$ tiene un extremo en $V(M)$. Las aristas de $M^*$ no comparten extremos, así que ese extremo es distinto para cada una, y $|M^*| \le |V(M)| = 2|M|$. $\square$

**La garantía es exactamente $\frac12$.** En el camino $x_1 y_1,\ x_2 y_1,\ x_2 y_2$, si $s$ prueba primero $x_2$ y $x_2$ prueba primero $y_1$, la fase manda una unidad por $s \to x_2 \to y_1 \to t$ y se detiene: el camino por $x_1$ tiene $y_1 \to t$ saturado y el camino por $y_2$ tiene $s \to x_2$ saturado. Queda $M = \{x_2 y_1\}$, con $|M| = 1$ y $|M^*| = 2$.

**Comparación con el goloso del capítulo 10.** En la §10 el emparejamiento bipartito es la intersección de dos matroides, y el ejercicio 10 de ese capítulo demuestra que el goloso por peso obtiene al menos la mitad del peso óptimo. Con todos los pesos iguales, el goloso arma un emparejamiento maximal (agrega toda arista cuyos extremos estén libres), así que su garantía es la del Lema 2, $\frac12$, y es ajustada en el mismo camino si mira primero $x_2 y_1$. La primera fase de Dinic garantiza lo mismo, $\frac12$, en tiempo $O(E)$ (el costo de una fase, §11). Las diferencias son que el goloso sirve también con pesos, que Dinic no mira, y que Dinic mejora con cada fase, como muestran (b) y (c).

## (b) $|M| \ge \frac{j}{j+1} |M^*|$

Un **camino de aumento** para $M$ va de un $x \in L$ libre a un $y \in R$ libre alternando aristas fuera de $M$ y dentro de $M$, empezando y terminando con una fuera de $M$. Sea $j$ el número de aristas de $M$ en uno de largo mínimo. (Si no hay ninguno, $M$ es máximo y no hay nada que probar.)

**Teorema 1.** $|M| \ge \frac{j}{j+1} |M^*|$.

*Demostración.*

1. *Lo que falta es un flujo de la residual.* Sea $f$ el flujo de $M$. El flujo máximo de la red vale $|M^*|$: el de $M^*$ vale eso, y por la integralidad (capítulo 13, §4) hay un flujo máximo entero, que es un emparejamiento y no supera $|M^*|$. Por el **Lema 6**, el flujo máximo de $G_f$ vale $k = |M^*| - |M|$.
2. *La residual es unitaria.* Por el **Lema 5**, $G_f$ es una red unitaria. Por la descomposición de la §12, un flujo máximo entero de $G_f$ se descompone en $k$ caminos de $s$ a $t$, simples, que **no comparten vértices internos**.
3. *Cada camino es un camino de aumento con al menos $j$ aristas de $M$.* Sea $P$ uno de esos caminos. Al ser simple, no vuelve a $s$ ni sale de $t$, así que no usa $x \to s$ ni $t \to y$. Por la lista de arcos de $G_f$, $P$ es
   $$s \to x_0 \to y_0 \to x_1 \to y_1 \to \dots \to x_i \to y_i \to t,$$
   con $x_0$ libre, $y_i$ libre, cada $x_a \to y_a$ una arista fuera de $M$ y cada $y_{a-1} \to x_a$ un arco hacia atrás de una arista $x_a y_{a-1} \in M$. Sin $s$ ni $t$, es un camino de aumento con $i$ aristas de $M$. Por la definición de $j$, $i \ge j$.
4. *Las aristas de $M$ de caminos distintos son distintas.* Los extremos de una arista de $M$ que usa $P$ son vértices internos de $P$, y dos caminos no comparten vértices internos.
5. *Contar.* Los $k$ caminos usan, entre todos, al menos $kj$ aristas distintas de $M$, así que $kj \le |M|$, es decir, $(|M^*| - |M|)\,j \le |M|$. Despejando, $j\,|M^*| \le (j+1)\,|M|$. $\blacksquare$

**La distancia y $j$.** Por el paso 3, un camino de $s$ a $t$ de $G_f$ con $i$ aristas de $M$ tiene $2i + 3$ arcos ($i + 1$ hacia adelante entre $L$ y $R$, $i$ hacia atrás, más el primero y el último). Entonces la distancia de $s$ a $t$ en $G_f$ es $d = 2j + 3$.

## (c) Después de $p$ fases

**Paridad.** Todos los arcos de $G_f$ (los de la lista del modelo) van entre $\{s\} \cup R$ y $L \cup \{t\}$, así que todo camino cambia de clase en cada arco. Como $s$ y $t$ están en clases distintas, **todo camino de $s$ a $t$ en la residual tiene largo impar**, en cualquier momento del algoritmo.

**Teorema 2.** Si Dinic se detiene después de $p$ fases, $|M| \ge \frac{p}{p+1} |M^*|$.

*Demostración.*

1. *La distancia después de $p$ fases es al menos $2p + 3$*, o $t$ es inalcanzable. Por inducción sobre $p$. Para $p = 0$, todo camino tiene al menos 3 arcos ($s \to x \to y \to t$). Si después de $p - 1$ fases la distancia es al menos $2p + 1$, la fase $p$ trabaja con una distancia $d \ge 2p + 1$. Por el **Lema 3**, al terminar la fase todo camino de $s$ a $t$ tiene al menos $d + 1$ arcos, y por la paridad, al menos $d + 2 \ge 2p + 3$.
2. *Traducido a $j$.* Si $t$ es inalcanzable, $M$ es máximo. Si no, $2j + 3 = d \ge 2p + 3$, así que $j \ge p$.
3. *La cota.* La función $j \mapsto \frac{j}{j+1}$ crece, y por el Teorema 1, $|M| \ge \frac{j}{j+1}|M^*| \ge \frac{p}{p+1} |M^*|$. $\blacksquare$

Para $p = 1$ da $\frac12$, lo mismo que (a). Sin la paridad, el Lema 3 solo daría que la distancia sube 1 por fase, $2j + 3 \ge p + 3$, es decir $j \ge \lceil p/2 \rceil$: la mitad de las fases se perderían en la cuenta.

**Consecuencia.** Como cada fase cuesta $O(E)$, detener Dinic después de $p = \lceil 1/\varepsilon \rceil - 1$ fases da un emparejamiento con $|M| \ge (1 - \varepsilon)|M^*|$ en tiempo $O(E/\varepsilon)$.

**Medido.** En 2 948 grafos bipartitos al azar (de 2 a 12 vértices por lado) con las listas de adyacencia en orden al azar, $M$ es maximal después de todas las fases, todas las distancias son impares, la primera fase usa siempre distancia 3, la segunda al menos 5 y la tercera al menos 7, y no hay ninguna violación de las cotas de (b) y (c). El menor $|M|/|M^*|$ medido es 0.500 después de una fase (la cota $\frac12$ se alcanza), 0.778 después de dos (cota $\frac23$) y 1.000 después de tres (cota $\frac34$).

**Conclusión.** La primera fase de Dinic deja un emparejamiento maximal, y por eso $|M| \ge \frac12|M^*|$, ajustado, igual que el goloso del capítulo 10 con pesos iguales. Si el camino de aumento más corto tiene $j$ aristas de $M$, la descomposición de la residual en caminos disjuntos da $|M| \ge \frac{j}{j+1}|M^*|$. Como la distancia sube en cada fase y es impar, sube al menos 2 por fase, y después de $p$ fases $|M| \ge \frac{p}{p+1}|M^*|$.

## Código

`extra 05/generate.py` implementa Dinic con BFS y flujo bloqueante con punteros sobre la red bipartita, con las listas de adyacencia en un orden elegido. Después de cada fase anota $|M|$, si es maximal y la distancia en la residual. La salida está en `salida.txt`. La prueba experimental respalda las demostraciones, pero no las sustituye.

**`fig1_primera_fase_ajustada.png` (a).** El camino de tres aristas: a la izquierda, el emparejamiento $\{x_2 y_1\}$ que deja la primera fase cuando $s$ prueba primero $x_2$ (azul), con los dos arcos saturados que hacen bloqueante al flujo; a la derecha, el máximo $\{x_1 y_1, x_2 y_2\}$ (verde).

**`fig2_fraccion_por_fase.png` (b y c).** $|M|/|M^*|$ después de cada fase en los grafos al azar (puntos azules), el mínimo medido por fase (naranja) y la cota $p/(p+1)$ (rojo).
