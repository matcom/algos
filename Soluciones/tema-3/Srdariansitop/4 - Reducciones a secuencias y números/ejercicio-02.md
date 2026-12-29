# Pregunta 2: 

Cambia la reducción de la §6 para que use dos vértices por vértice, $v_0 - v_1$, y la arista $u_1 - v_0$ por cada arco $u \to v$. Encuentra un grafo dirigido sin ciclo hamiltoniano cuyo grafo construido sí lo tenga. Di en qué paso de la demostración del teorema 3 se usa el vértice del medio.

---

**Notación.** $D = (V, A)$ es un digrafo. La reducción de la §6, $H_3(D)$, cambia cada $v$ por $v_0 - v_1 - v_2$ y cada arco $u \to v$ por la arista $u_2 - v_0$. La variante del ejercicio, $H_2(D)$, cambia cada $v$ por $v_0 - v_1$ y cada arco $u \to v$ por la arista $u_1 - v_0$. En las dos, $v_0$ es la "entrada" de $v$ y el último vértice es la "salida".

## La dirección (⇒) sigue valiendo

Si $D$ tiene un ciclo hamiltoniano $w_1 \to w_2 \to \cdots \to w_n \to w_1$, entonces

$$w_{1,0} - w_{1,1} - w_{2,0} - w_{2,1} - \cdots - w_{n,0} - w_{n,1} - w_{1,0}$$

es un ciclo hamiltoniano de $H_2(D)$. Cada arista $w_{i,1} - w_{i+1,0}$ existe porque $w_i \to w_{i+1}$ es un arco. Así que la variante solo puede equivocarse diciendo "sí" de más. El script lo confirma: en ningún digrafo chico hay ciclo dirigido sin que haya ciclo en $H_2(D)$.

## Un contraejemplo

Sea $D$ el digrafo con vértices $a, b, c$ y arcos $a \to b$, $b \to a$, $a \to c$ y $c \to a$: dos ciclos de largo 2 que comparten $a$.

**$D$ no tiene ciclo hamiltoniano.** Un ciclo por los tres vértices tendría que pasar de $b$ a $c$ o de $c$ a $b$, y no hay arcos entre $b$ y $c$.

**$H_2(D)$ sí lo tiene.** Sus aristas son $a_0 - a_1$, $b_0 - b_1$, $c_0 - c_1$ (los pares) y, por los arcos, $a_1 - b_0$, $b_1 - a_0$, $a_1 - c_0$ y $c_1 - a_0$. El ciclo

$$a_0 - c_1 - c_0 - a_1 - b_0 - b_1 - a_0$$

pasa por los 6 vértices, y todas sus aristas existen. **No usa la arista $a_0 - a_1$**: entra y sale de $a_0$ por dos arcos que **llegan** a $a$ ($c \to a$ y $b \to a$), y entra y sale de $a_1$ por dos arcos que **salen** de $a$ ($a \to c$ y $a \to b$). Leído como recorrido de $D$, el ciclo atraviesa $c$ y $b$ hacia atrás, y no corresponde a ningún ciclo dirigido.

Es el contraejemplo más chico: con 2 vértices no hay ninguno. Con 3 vértices es el de menos arcos, y hay 3 en total, uno por cada elección del vértice compartido. Con 4 vértices hay 384 de 4 096 digrafos. Con tres vértices por vértice, $H_3(D)$ no tiene ciclo, como debe ser.

## Dónde se usa el vértice del medio

En la demostración del teorema 3, la dirección (⇐) toma un ciclo hamiltoniano de $H_3(D)$ y lo lee como un ciclo dirigido de $D$. El paso clave es:

> **Cada terna $v_0, v_1, v_2$ se recorre seguida.** El vértice del medio $v_1$ tiene grado 2, con vecinos $v_0$ y $v_2$ y nada más. Un ciclo hamiltoniano pasa por $v_1$ usando dos aristas, así que usa las dos: $v_0 - v_1 - v_2$.

De ahí sale el resto:

1. $v_0$ ya usa una arista del ciclo ($v_0 - v_1$), y la otra tiene que ser de un arco, $u_2 - v_0$ con $u \to v$: el ciclo **llega** a $v$ por un arco que entra a $v$.
2. Lo mismo con $v_2$: el ciclo **sale** de $v$ por un arco $v \to w$.
3. Las ternas se recorren en un orden en el que cada una se une a la siguiente con una arista $u_2 - w_0$, es decir, con un arco $u \to w$. Recorrido en el sentido en que las ternas van de $v_0$ a $v_2$, el ciclo es un ciclo hamiltoniano dirigido de $D$.

Con dos vértices por vértice no hay ningún vértice de grado 2 que fuerce la arista $v_0 - v_1$. $v_0$ tiene como vecinos a $v_1$ y a las salidas de todos sus predecesores, y $v_1$ tiene a $v_0$ y a las entradas de todos sus sucesores. Un ciclo puede saltarse $v_0 - v_1$ y usar dos arcos de entrada en $v_0$ y dos de salida en $v_1$, como hace con $a$ en el contraejemplo. **Falla el paso "cada terna se recorre seguida"**, y con él la lectura del sentido: los arcos que se usan ya no alternan entre "entra a $v$" y "sale de $v$".

**Comprobación.** Se probaron todos los digrafos con 2, 3 y 4 vértices: 4, 64 y 4 096.

- Con tres vértices por vértice, la respuesta coincide en todos.
- Con dos vértices por vértice difiere en 0, 3 y 384, siempre con un "sí" de más.

**Conclusión.** Con dos vértices por vértice, la dirección (⇒) sigue valiendo, pero la (⇐) no. El digrafo $a \rightleftarrows b$, $a \rightleftarrows c$ no tiene ciclo hamiltoniano, y su grafo construido tiene el ciclo $a_0 - c_1 - c_0 - a_1 - b_0 - b_1 - a_0$, que nunca usa $a_0 - a_1$. En el teorema 3, el vértice del medio, de grado 2, obliga a recorrer cada terna $v_0, v_1, v_2$ seguida, y eso fuerza a entrar a cada vértice por un arco de entrada y a salir por uno de salida.

## Código

`extra 02/generate.py` construye las dos variantes y recorre todos los digrafos con 2, 3 y 4 vértices. Decide el ciclo dirigido por permutaciones y el no dirigido con una programación dinámica sobre subconjuntos. Compara las respuestas y reconstruye el ciclo del contraejemplo más chico. La salida está en `salida.txt`. La comprobación respalda el razonamiento, pero no lo sustituye.

**`fig1_contraejemplo.png` (un contraejemplo).** El digrafo $a \rightleftarrows b$, $a \rightleftarrows c$ y su grafo con dos vértices por vértice, con el ciclo hamiltoniano en rojo. La arista $a_0 - a_1$, en azul claro, queda fuera.

**`fig2_conteo.png` (dónde se usa el vértice del medio).** Respuestas distintas por número de vértices: ninguna con tres vértices por vértice, y 3 y 384 con dos.
