# Pregunta 5: 

Un **conjunto dominante** de $G$ es un $D \subseteq V$ tal que todo vértice está en $D$ o tiene un vecino en $D$. Demuestra que DOMINANTE ("¿hay uno de tamaño a lo sumo $k$?") es NP-completo reduciendo desde vertex cover. Pista: agrega un vértice por arista. Cuidado con los vértices que en $G$ no tienen aristas.

---

**Notación.** $G = (V, E)$ con $n$ vértices y $m$ aristas, $I \subseteq V$ son sus vértices aislados y $N[v]$ es $v$ junto con sus vecinos. $D$ es dominante si $\bigcup_{d \in D} N[d] = V$.

## DOMINANTE está en NP

El certificado es $D$. Se comprueba $|D| \le k$, y se marcan $N[d]$ para cada $d \in D$, en tiempo $O(n + m)$.

## La reducción

Dada $(G, k)$, se construye $G'$:

1. Se **quitan** los vértices aislados de $G$.
2. Por cada arista $uv$ se agrega un vértice nuevo $w_{uv}$, unido a $u$ y a $v$. Las aristas de $G$ se conservan.

Se pide un dominante de tamaño a lo sumo $k$, el mismo $k$. $G'$ tiene $n - |I| + m$ vértices y $3m$ aristas, y se construye en tiempo lineal.

**Teorema.** $G$ tiene un vertex cover de tamaño $\le k$ si y solo si $G'$ tiene un dominante de tamaño $\le k$.

*Demostración.*

(⇒) Sea $C$ un vertex cover de $G$ con $|C| \le k$. Los aislados no cubren ninguna arista, así que se pueden sacar de $C$ y queda $C \subseteq V \setminus I$. $C$ domina $G'$:

- Un $w_{uv}$ tiene vecinos $u$ y $v$, y $C$ contiene a uno de ellos porque cubre $uv$.
- Un vértice $v$ de $G'$ que viene de $G$ no es aislado, así que tiene una arista $vx$. $C$ contiene a $v$ o a $x$, y $x$ es vecino de $v$.

(⇐) Sea $D$ un dominante de $G'$ con $|D| \le k$.

1. *Se saca $D$ de los vértices nuevos.* Cada $w_{uv} \in D$ se cambia por $u$. Esto no agranda $D$, y el resultado sigue dominando: $N[w_{uv}] = \{w_{uv}, u, v\}$, y $N[u]$ contiene a $w_{uv}$, a $u$ y a $v$, porque $uv$ es arista. Queda un dominante $D' \subseteq V \setminus I$ con $|D'| \le k$.
2. *$D'$ es un vertex cover de $G$.* Para cada arista $uv$, el vértice $w_{uv}$ está dominado por $D'$. Como $w_{uv} \notin D'$, algún vecino suyo, $u$ o $v$, está en $D'$, y la arista está cubierta.

Como la reducción es polinomial y VERTEX-COVER es NP-completo (corolario 2), DOMINANTE es NP-completo. $\blacksquare$

## Por qué hace falta cada pieza

**Los vértices $w_{uv}$.** Sin ellos, un dominante solo tiene que tocar **vértices**, y un vertex cover tiene que tocar **aristas**. En un triángulo basta un vértice para dominar, pero hacen falta 2 para cubrir. Con los $w_{uv}$, cada arista tiene un vértice propio que solo se domina desde sus extremos o desde sí mismo, y el dominante mínimo vuelve a ser 2.

**Los vértices aislados.** Un vértice aislado $v$ no tiene vecinos, así que $N[v] = \{v\}$ y todo dominante tiene que contenerlo. En cambio, ningún vertex cover lo necesita. Si no se quitaran y se pidiera el mismo $k$, la dirección (⇒) fallaría: con un solo vértice y ninguna arista, el vertex cover mínimo es 0 y el dominante mínimo es 1. Hay dos arreglos equivalentes:

- quitar los aislados, que es lo que se hizo arriba;
- dejarlos y pedir un dominante de tamaño $\le k + |I|$, porque cada aislado está en todo dominante y no ayuda a dominar a nadie más.

**Ejemplo.** Un grafo de 6 vértices con aristas $01, 12, 20, 23, 34$, y el vértice 5 aislado. El vertex cover mínimo es $\{0, 1, 3\}$. $G'$ tiene 10 vértices y 15 aristas, y su dominante mínimo es también $\{0, 1, 3\}$. Si no se quita el 5, el dominante mínimo es $\{0, 1, 3, 5\}$, con 4 vértices.

**Comprobación.** Se generaron 300 grafos al azar con 1 a 7 vértices. 207 tienen algún vértice aislado, y hay 1 495 pares $(G, k)$, de los cuales 1 108 son "sí".

- Quitando los aislados, el vertex cover mínimo de $G$ y el dominante mínimo de $G'$ coinciden en todos los grafos.
- Sin quitarlos y con el mismo $k$, difieren en los 207 grafos con aislados.
- Con $k + |I|$, vuelven a coincidir en todos.
- El cambio de $w_{uv}$ por $u$ siempre da un vertex cover de tamaño a lo sumo $|D|$.

**Conclusión.** Un vértice nuevo por arista, unido a sus dos extremos, obliga a que el dominante toque cada arista, y un dominante que usa un $w_{uv}$ puede cambiarlo por $u$ sin crecer. Así, los dominantes de $G'$ sin vértices nuevos son exactamente los vertex covers de $G$. Los vértices aislados se quitan, porque un dominante los necesita y un vertex cover no. La reducción es lineal y DOMINANTE es NP-completo.

## Código

`extra 05/generate.py` construye $G'$ con y sin los aislados y calcula por fuerza bruta el vertex cover mínimo y el dominante mínimo. También comprueba la transformación de la dirección (⇐) y los ejemplos. La salida está en `salida.txt`. La comprobación respalda la demostración, pero no la sustituye.

**`fig1_construccion.png` (la reducción).** El grafo del ejemplo con un cuadrado naranja $w_{uv}$ por arista, el vertex cover mínimo en verde, que es también el dominante mínimo, y el vértice aislado en rojo.

**`fig2_aislados.png` (por qué hace falta cada pieza).** Cuántos de los 300 grafos tienen el vertex cover mínimo distinto del dominante mínimo con cada variante: 0 si se quitan los aislados, 207 si no se quitan, y 0 con $k + |I|$.
