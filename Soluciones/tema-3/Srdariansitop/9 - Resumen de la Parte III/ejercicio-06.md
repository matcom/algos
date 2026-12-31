# Pregunta 6: 

[entrada que rompe] Un compañero propone una aproximación para el TSP con distancias simétricas arbitrarias: reemplazar cada $d(u, v)$ por $d^*(u, v)$, el costo del camino más corto de $u$ a $v$, correr Christofides con $d^*$, y devolver el recorrido que sale. Dice que, como $d^*$ es métrica, la razón es $3/2$. (a) Demuestra que $d^*$ es métrica. (b) Su afirmación contradiría el teorema 1 del capítulo 22 si P ≠ NP. Encuentra el paso de su argumento que falla. Después construye una entrada de cuatro ciudades y una ejecución de Christofides con $d^*$ (un árbol mínimo, un emparejamiento mínimo y un circuito euleriano entre los que el algoritmo permite elegir cuando hay empates) cuyo recorrido, medido con $d$, cueste más que $3/2$ del óptimo. (c) Si se permite pasar más de una vez por una ciudad, y se quiere el paseo cerrado más barato que visite todas, demuestra que la propuesta sí da razón $3/2$. ¿Qué tiene que ver esto con los atajos del capítulo 22, §4? (19, 22)

---

Las distancias $d(u,v) = d(v,u) > 0$ son simétricas y positivas, pero arbitrarias. $d^*(u, v)$ es el costo del camino más corto de $u$ a $v$ en el grafo completo con pesos $d$, que se calcula con Floyd-Warshall en $O(n^3)$.

## (a) $d^*$ es métrica

**Lema A.** $d^*$ es simétrica, $d^*(u,v) = 0$ si y solo si $u = v$, y cumple la desigualdad triangular.

**Demostración.**

- *Simetría:* un camino de $u$ a $v$ recorrido al revés es un camino de $v$ a $u$ del mismo costo, porque $d$ es simétrica.
- *Cero:* el camino vacío da $d^*(u,u) = 0$. Si $u \ne v$, todo camino de $u$ a $v$ usa al menos una arista, de costo $> 0$, y hay finitos caminos simples, así que $d^*(u,v) > 0$.
- *Triangular:* concatenar un camino más corto de $x$ a $y$ con uno de $y$ a $z$ da un camino de $x$ a $z$ de costo $d^*(x,y) + d^*(y,z)$, y el más corto no cuesta más. $\square$

Además, $d^*(u, v) \le d(u, v)$, porque la arista directa es un camino. En 300 instancias al azar, el $d^*$ calculado cumplió las tres propiedades.

## (b) Dónde falla el argumento, y una entrada que lo rompe

**El argumento del compañero:** "$d^*$ es métrica, así que Christofides con $d^*$ da un recorrido de costo $\le \tfrac32 \mathrm{OPT}$".

**Lo que es cierto.** El teorema 5 del capítulo 22, aplicado a la instancia métrica $d^*$, da un recorrido $R$ con $d^*(R) \le \tfrac32\,\mathrm{OPT}^*$, donde $\mathrm{OPT}^*$ es el óptimo del TSP con $d^*$. Como $d^* \le d$ arista por arista, $\mathrm{OPT}^* \le \mathrm{OPT}_d$, y entonces $d^*(R) \le \tfrac32\,\mathrm{OPT}_d$.

**El paso que falla.** El recorrido se devuelve, y se **paga**, con $d$, no con $d^*$. Entre dos ciudades consecutivas de $R$ se paga la arista directa, $d(u,v)$, que puede ser mucho mayor que $d^*(u, v)$. La garantía acota $d^*(R)$, y $d(R) \ge d^*(R)$ puede ser arbitrariamente mayor. Si la afirmación fuera cierta, daría razón $3/2$ para el TSP general, lo que el teorema 1 del capítulo 22 excluye si P ≠ NP.

**La entrada.** Cuatro ciudades $0, 1, 2, 3$, con todas las distancias iguales a 1 salvo $d(1, 3) = 10$. Entonces $d^*(1,3) = 2$, por $1 \to 0 \to 3$, y las demás distancias de $d^*$ son iguales a las de $d$. El óptimo con $d$ es el recorrido $0, 1, 2, 3$, que evita la arista cara: $\mathrm{OPT}_d = 4$.

**Una ejecución permitida de Christofides con $d^*$.**

1. *Árbol mínimo:* la estrella con centro en 0, con aristas $\{0,1\}, \{0,2\}, \{0,3\}$ y peso 3. Es mínimo, porque todo árbol de 4 vértices tiene 3 aristas de peso $\ge 1$, y hay empates con otros árboles.
2. *Impares:* 0 tiene grado 3, y 1, 2 y 3 tienen grado 1. Los cuatro son impares.
3. *Emparejamiento mínimo:* $\{0,1\}, \{2,3\}$, de costo $1 + 1 = 2$. Está empatado con $\{0,3\}, \{1,2\}$; la tercera opción, $\{0,2\}, \{1,3\}$, cuesta 3.
4. *Circuito euleriano* del multigrafo, con la arista $\{0,1\}$ doble: $0, 1, 0, 3, 2, 0$.
5. *Atajos:* $0, 1, 3, 2$.

El recorrido cuesta $d^*(R) = 1 + 2 + 1 + 1 = 5 \le \tfrac32 \cdot 4 = 6$, como promete el teorema. Pero con $d$ cuesta

$$d(R) = d(0,1) + d(1,3) + d(3,2) + d(2,0) = 1 + 10 + 1 + 1 = 13 = \tfrac{13}{4}\,\mathrm{OPT}_d > \tfrac32\,\mathrm{OPT}_d.$$

El atajo de $1 \to 0 \to 3$ a $1 \to 3$ fue gratis con $d^*$, que es métrica, y caro con $d$, que no lo es. Con $d(1,3) = L$, la misma ejecución da $(3 + L)/4$, que no está acotada: con $L = 1000$, la razón es $1003/4$. `extra 06/generate.py` enumera las 128 ejecuciones que permiten los empates en esta entrada. Sus recorridos cuestan 4 o 13 con $d$, y 56 de ellas dan 13.

## (c) Paseos cerrados: aquí sí sale $3/2$

Ahora se busca el paseo cerrado más barato que visite todas las ciudades, pudiendo repetir ciudades y aristas. Llamamos $\mathrm{OPT}_{\text{paseo}}$ a su costo con $d$.

**Lema B.** $\mathrm{OPT}_{\text{paseo}} = \mathrm{OPT}^*$, el óptimo del TSP (recorrido sin repetir) con $d^*$.

**Demostración.**

- *$\le$:* sea $R^*$ un recorrido óptimo con $d^*$. Reemplazando cada salto $u \to v$ por un camino más corto de $u$ a $v$ con $d$, se obtiene un paseo cerrado que visita todas las ciudades y cuesta exactamente $d^*(R^*)$.
- *$\ge$:* sea $P$ un paseo cerrado óptimo con $d$. Su costo con $d^*$ no es mayor, porque $d^* \le d$. Aplicando atajos (quedarse con la primera visita a cada ciudad), la desigualdad triangular de $d^*$ (lema A) garantiza que cada atajo no aumenta el costo con $d^*$. Sale un recorrido $R$ con $d^*(R) \le d^*(P) \le d(P)$. Entonces $\mathrm{OPT}^* \le \mathrm{OPT}_{\text{paseo}}$. $\square$

**Teorema C.** Correr Christofides con $d^*$ y expandir cada salto del recorrido por su camino más corto da un paseo cerrado de costo, con $d$, a lo sumo $\tfrac32\,\mathrm{OPT}_{\text{paseo}}$.

**Demostración.** El recorrido $R$ cumple $d^*(R) \le \tfrac32\,\mathrm{OPT}^*$ por el teorema 5 del capítulo 22, porque $d^*$ es métrica. El paseo expandido visita todas las ciudades y cuesta, con $d$, exactamente $d^*(R)$, porque cada salto se paga por su camino más corto. Por el lema B, $\tfrac32\,\mathrm{OPT}^* = \tfrac32\,\mathrm{OPT}_{\text{paseo}}$. $\blacksquare$

En la entrada de (b), el recorrido $0, 1, 3, 2$ expandido es el paseo $0, 1, 0, 3, 2, 0$, que cuesta 5 con $d$ y repite la ciudad 0. En 200 instancias al azar, con $n$ de 4 a 6 y hasta 40 ejecuciones cada una, el paseo expandido nunca superó $\tfrac32\,\mathrm{OPT}_{\text{paseo}}$, y la peor razón fue 1.273.

**Qué tiene que ver con los atajos del capítulo 22, §4.** Los atajos convierten un paseo que repite ciudades en un recorrido sin aumentar el costo, **siempre que valga la desigualdad triangular**. En una instancia métrica, por tanto, recorrido y paseo cerrado tienen el mismo óptimo. $d^*$ es justamente la métrica en la que un salto directo cuesta lo mismo que el mejor rodeo: atajar en $d^*$ es lo contrario de expandir en $d$. La propuesta del compañero funciona cuando el resultado se puede entregar como paseo, pagando $d^*$ en cada salto al ir por el camino más corto. Falla cuando hay que entregar un recorrido sin repeticiones, porque entonces cada atajo se paga con $d$, donde la desigualdad triangular no vale y un atajo puede costar más que el rodeo.

**Conclusión.** (a) $d^*$ es métrica por concatenación de caminos. (b) La garantía $3/2$ acota el costo con $d^*$, pero el recorrido se paga con $d$, que puede ser mucho mayor. Con 4 ciudades a distancia 1 salvo $d(1,3) = 10$, una ejecución permitida de Christofides (estrella, emparejamiento $\{0,1\}, \{2,3\}$, circuito $0,1,0,3,2,0$) termina en $0, 1, 3, 2$, que cuesta 13 contra un óptimo de 4, y con $d(1,3) = L$ la razón es $(3 + L)/4$. (c) Para paseos cerrados con repeticiones, el óptimo es el TSP con $d^*$, y expandir el recorrido de Christofides por caminos más cortos da razón $3/2$. Es la misma razón por la que valen los atajos del capítulo 22: en una métrica, repetir ciudades no ayuda. Los experimentos respaldan las demostraciones, pero no las sustituyen.

## Código

**`fig1_christofides_dstar.png` (Christofides con $d^*$).** La instancia, con la arista cara punteada; el árbol más el emparejamiento de la ejecución elegida, con la arista $\{0,1\}$ doble; y el recorrido $0, 1, 3, 2$ que sale de los atajos, con el salto caro en rojo.
