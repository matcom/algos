# Pregunta 3: 

[demostración] Un kernel para vertex cover con parámetro $k$. (a) Demuestra que un vértice de grado mayor que $k$ está en todo cover de tamaño a lo sumo $k$. (b) Se aplica (a) una y otra vez: mientras haya un vértice de grado mayor que el parámetro actual, se mete en el cover, se borra y el parámetro baja en 1. Al final se borran los vértices aislados. Demuestra que si en el grafo que queda, con parámetro $k'$, hay más de $k'^2$ aristas, la respuesta es no. (c) Concluye un algoritmo en $O(n + m + 2^k k^2)$.

---

## Modelo

**Convenciones.** $G = (V, E)$ es un grafo simple con $n$ vértices y $m$ aristas. Un **cover** es un $C \subseteq V$ que toca todas las aristas. $N(v)$ son los vecinos de $v$ y $\deg_G(v) = |N(v)|$. La pregunta es la de la §7: ¿tiene $G$ un cover de tamaño a lo sumo $k$?

## (a) Un vértice de grado mayor que $k$ está en todo cover de tamaño a lo sumo $k$

**Idea.** Si se deja fuera a $v$, hay que cubrir sus aristas desde el otro extremo, y eso pide meter a todos sus vecinos.

**Lema 1.** Si $\deg_G(v) > k$ y $C$ es un cover de $G$ con $|C| \le k$, entonces $v \in C$.

**Demostración.**

1. Supongamos que $v \notin C$.
2. Para cada $u \in N(v)$, la arista $uv$ está cubierta por $C$, y como $v \notin C$, tiene que ser $u \in C$. Luego $N(v) \subseteq C$.
3. Entonces $|C| \ge |N(v)| = \deg_G(v) > k$, lo que contradice $|C| \le k$. $\square$

## (b) Con más de $k'^2$ aristas, la respuesta es no

**El proceso.** Se empieza con $G_0 = G$ y $k_0 = k$. Mientras haya un $v$ con $\deg_{G_t}(v) > k_t$:

- si $k_t = 0$, se responde **no**: $v$ tiene alguna arista, y ningún cover de tamaño 0 la cubre;
- si no, se mete $v$ en el cover, $G_{t+1} = G_t - v$ y $k_{t+1} = k_t - 1$.

Cuando ya no hay tal vértice, se borran los vértices aislados. Lo que queda es $G'$, con parámetro $k' \ge 0$.

**Lema 2 (el proceso no cambia la respuesta).** En todo momento, $G$ tiene un cover de tamaño $\le k$ si y solo si $G_t$ tiene un cover de tamaño $\le k_t$. Lo mismo vale entre $G_t$ y $G'$ con $k'$.

**Demostración.** Por inducción sobre $t$. Para $t = 0$ es trivial. Supongamos que vale para $t$ y que se aplica un paso con $\deg_{G_t}(v) > k_t \ge 1$.

1. *($\Rightarrow$)* Sea $C$ un cover de $G_t$ con $|C| \le k_t$. Por el lema 1, $v \in C$. Cada arista de $G_t - v$ es una arista de $G_t$ que no toca a $v$, y la cubre un vértice de $C$ distinto de $v$. Luego $C \setminus \{v\}$ cubre $G_t - v$ y tiene tamaño $\le k_t - 1 = k_{t+1}$.
2. *($\Leftarrow$)* Sea $C'$ un cover de $G_t - v$ con $|C'| \le k_t - 1$. Las aristas de $G_t$ que tocan a $v$ las cubre $v$, y las demás están en $G_t - v$ y las cubre $C'$. Luego $C' \cup \{v\}$ cubre $G_t$ y tiene tamaño $\le k_t$.
3. *Aislados.* Un vértice aislado no cubre ninguna arista. Si se quita de un cover, lo que queda sigue siendo un cover. Por eso $G_t$ y $G_t$ sin sus aislados tienen los mismos covers, salvo por esos vértices, y la respuesta es la misma.
4. *Parada con $k_t = 0$.* Si hay un $v$ con $\deg_{G_t}(v) > 0$, $G_t$ tiene una arista y no admite un cover de tamaño 0. Por la hipótesis de inducción, la respuesta para $G$ es no, que es lo que se responde. $\square$

**Lema 3.** Si $G'$ tiene más de $k'^2$ aristas, no tiene un cover de tamaño $\le k'$. Por el lema 2, la respuesta para $(G, k)$ es no.

**Demostración.**

1. El proceso se detuvo porque ningún vértice de $G'$ tiene grado mayor que $k'$. Borrar aislados no cambia los grados de los demás, así que $\deg_{G'}(u) \le k'$ para todo $u$.
2. Sea $C$ un cover de $G'$ con $|C| \le k'$. Cada arista tiene al menos un extremo en $C$, así que, contando cada arista desde un extremo que esté en $C$,

   $$m' \le \sum_{u \in C} \deg_{G'}(u) \le |C| \cdot k' \le k'^2.$$

3. Por contrarrecíproco, si $m' > k'^2$, no hay cover de tamaño $\le k'$. $\square$

**El tamaño del kernel.** Si la respuesta no se decidió, entonces $m' \le k'^2$. Como $G'$ no tiene aislados, cada vértice toca alguna arista y $n' \le 2m' \le 2k'^2$. El grafo que queda tiene un tamaño que depende solo de $k$, no de $n$: es un **kernel**.

**Ejemplo.** $G$ es una estrella de centro $a$ con 5 hojas, más un ciclo de 6 vértices disjunto. El cover mínimo tiene 4 vértices: $a$ y 3 vértices alternos del ciclo.

- Con $k = 4$: $\deg(a) = 5 > 4$, así que $a$ entra y $k' = 3$. Las hojas quedan aisladas y se borran. En el ciclo todos tienen grado $2 \le 3$, y el proceso se detiene. $G'$ es el ciclo, con $6 \le 9 = k'^2$ aristas, y `cover_k`$(G', 3)$ responde sí.
- Con $k = 3$: $a$ entra ($5 > 3$) y $k' = 2$. El ciclo tiene grado $2 \le 2$ y se detiene. Quedan $6 > 4 = k'^2$ aristas, así que la respuesta es **no** sin ramificar.

## (c) Un algoritmo en $O(n + m + 2^k k^2)$

**Algoritmo.**

```
kernel_y_ramificar(G, k):
    calcular grado(v) y repartir los vértices en cubetas por grado      O(n + m)
    gmax ← grado máximo
    repetir:
        bajar gmax mientras la cubeta gmax esté vacía
        si gmax ≤ k: salir
        si k = 0: devolver NO
        sacar un v de la cubeta gmax; borrarlo; k ← k − 1
        para cada vecino vivo u de v: mover u de la cubeta grado(u) a grado(u) − 1
    E' ← aristas con los dos extremos vivos       (los aislados desaparecen solos)
    si |E'| > k²: devolver NO
    devolver cover_k(E', k)                       (la de la §7)
```

**Teorema A.** `kernel_y_ramificar` responde correctamente en tiempo $O(n + m + 2^k k^2)$.

**Demostración.**

1. *Correctitud.* Las respuestas "no" del bucle y de la prueba $|E'| > k'^2$ son correctas por los lemas 2 y 3. Si se llega a `cover_k`, el teorema 4 del capítulo dice que decide bien si $G'$ tiene un cover de tamaño $\le k'$, y por el lema 2 esa es la respuesta para $(G, k)$. El vértice que se saca es uno de grado máximo: si su grado no pasa de $k$, ninguno pasa, y la condición de parada es la del proceso de (b).
2. *El bucle cuesta $O(n + m)$.* Los grados solo bajan, así que el grado máximo nunca sube, y el puntero `gmax` baja en total a lo sumo $n$ veces. Cada vértice se borra una sola vez, y borrarlo cuesta $O(1 + \deg(v))$ movimientos de cubeta. Sumado, $O(n + m)$.
3. *El filtro de $E'$ cuesta $O(m)$*, y la prueba $|E'| > k'^2$, $O(1)$.
4. *La ramificación cuesta $O(2^{k'} k'^2)$.* Si se llega aquí, $m' \le k'^2$. Por el teorema 4 del capítulo, `cover_k` visita a lo sumo $2^{k'+1} - 1$ nodos, y en cada uno filtra la lista de aristas una vez por hijo, en $O(m') = O(k'^2)$.
5. Como $k' \le k$, el total es $O(n + m) + O(2^{k'} k'^2) = O(n + m + 2^k k^2)$. $\blacksquare$

**Por qué importa.** El teorema 4 del capítulo, aplicado directo a $G$, paga el costo de cada nodo sobre todas las aristas, y el factor exponencial queda multiplicado por $m$. Con el kernel, la parte exponencial trabaja sobre un grafo de $O(k^2)$ aristas, y $n$ y $m$ solo aparecen sumando: el problema es FPT con un kernel de tamaño cuadrático.

## Comprobación con código

`extra 03/generate.py` implementa el kernel con cubetas, `cover_k` de la §7 y la fuerza bruta. Sobre 3000 grafos al azar ($n \le 9$, $k \le 4$):

- en los 1445 covers de tamaño $\le k$ de grafos con algún vértice de grado $> k$, ese vértice siempre está en el cover (lema 1);
- kernel + `cover_k` coincide con la fuerza bruta en los 3000 casos;
- 1268 instancias se rechazan por parámetro agotado y 41 por tener más de $k'^2$ aristas;
- los 1673 kernels con respuesta sí cumplen $m' \le k'^2$ y $n' \le 2k'^2$.

La medición usa $n = 3000$ vértices, $k/2$ estrellas de 40 hojas y un emparejamiento de $k - k/2 + 1$ aristas, así que el cover mínimo tiene $k + 1$ vértices y la respuesta para $k$ es no. `cover_k` sola recorre el árbol completo de $2^{k+1} - 1$ nodos: 31, 127, 511, 2047, 8191 y 32 767 para $k = 4, 6, \dots, 14$. El kernel mete los $k/2$ centros, deja $k' = k/2$ y un emparejamiento de $k' + 1$ aristas, y `cover_k` sobre él visita 7, 15, 31, 63, 127 y 255 nodos. Los tiempos de esta corrida están en `salida.txt`. La comprobación respalda las demostraciones, pero no las sustituye.

**Conclusión.** Un vértice de grado mayor que el presupuesto está obligado a entrar en el cover. Cuando ya no quedan vértices así, cada vértice del cover cubre a lo sumo $k'$ aristas, y si hay más de $k'^2$ la respuesta es no. Lo que queda tiene $O(k^2)$ aristas y vértices, y la ramificación de la §7 lo resuelve en $O(2^k k^2)$, después de un preprocesado lineal.

## Código

**`fig1_kernel_ejemplo.png` (el ejemplo de (b)).** A la izquierda, el grafo: una estrella de 5 hojas y un ciclo de 6. En el centro, con $k = 4$: $a$ entra por la regla (a) (en rojo), las hojas quedan aisladas y se borran (en gris), y el kernel es el ciclo (en azul), con $6 \le 9$ aristas. A la derecha, con $k = 3$: el mismo kernel, pero con $6 > 4$ aristas, y la respuesta es no.

**`fig2_aristas_kernel.png` (el lema 3).** Para cada grafo al azar que sobrevive al bucle de la regla (a), sus aristas $m'$ frente a su parámetro $k'$, con la parábola $m' = k'^2$. Los verdes (respuesta sí) quedan siempre sobre o por debajo de la curva. Los naranjas por encima son los que la prueba rechaza sin ramificar.

**`fig3_medicion.png` (el algoritmo de (c)).** Tiempo de `cover_k` sola frente a kernel + `cover_k`, en escala logarítmica, sobre el grafo de $n = 3000$ de la medición. La primera crece como $2^k$ por $m$. La segunda queda casi plana: la domina el preprocesado lineal, porque el árbol trabaja sobre un grafo de $k/2 + 1$ aristas.
