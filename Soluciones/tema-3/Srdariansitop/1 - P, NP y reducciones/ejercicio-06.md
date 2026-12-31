# Pregunta 6: 

Demuestra CICLO-HAMILTONIANO $\le_p$ CAMINO-HAMILTONIANO, donde el segundo pregunta si hay un camino que pasa una vez por cada vértice, entre dos vértices cualesquiera. Cuidado con la dirección "⇐": un camino hamiltoniano del grafo construido tiene que darte un ciclo del original.

---

**Los problemas.** CICLO-HAMILTONIANO: ¿tiene $G$ un ciclo que pasa exactamente una vez por cada vértice? En un grafo simple un ciclo tiene al menos 3 vértices, así que con $n < 3$ la respuesta es "no". CAMINO-HAMILTONIANO: ¿tiene $G$ un camino que pasa exactamente una vez por cada vértice, entre dos vértices cualesquiera? $G = (V, E)$ con $V = \{0, \dots, n - 1\}$.

## La construcción

La identidad no sirve: un ciclo hamiltoniano da un camino (se borra una arista), pero un camino no da un ciclo. Por ejemplo, un camino de 3 vértices tiene un camino hamiltoniano y no tiene ciclo. Hay que obligar al camino a cerrar. Para eso se fija un vértice, el $0$, y se le hace una copia que tiene que quedar en el otro extremo del camino:

- $0'$, un vértice nuevo con los mismos vecinos que $0$: $u0' \in E'$ si y solo si $u0 \in E$. No hay arista $00'$.
- $s$, una hoja colgada de $0$, y $t$, una hoja colgada de $0'$.

$$f(G) = G' = \big(V \cup \{0', s, t\},\ E \cup \{u0' : u0 \in E\} \cup \{0s,\ 0't\}\big)$$

si $n \ge 3$. Si $n < 3$, $f(G)$ es una instancia "no" fija: dos vértices sin aristas.

**Costo.** $G'$ tiene $n + 3$ vértices y $m + \deg(0) + 2$ aristas, y se escribe en $O(n + m)$.

## La equivalencia

**Teorema.** Para todo $G$: $G$ tiene un ciclo hamiltoniano si y solo si $f(G)$ tiene un camino hamiltoniano. Así que CICLO-HAMILTONIANO $\le_p$ CAMINO-HAMILTONIANO.

*Demostración.* Si $n < 3$, las dos respuestas son "no". Sea $n \ge 3$.

(⇒) Sea $0, w_2, \dots, w_n, 0$ un ciclo hamiltoniano de $G$; se puede empezar en $0$ porque el ciclo pasa por todos los vértices.

1. $w_n$ es vecino de $0$ (la última arista del ciclo), así que $w_n 0' \in E'$.
2. Entonces $s, 0, w_2, \dots, w_n, 0', t$ es un camino de $G'$: usa $s0$, las aristas del ciclo menos $w_n 0$, $w_n 0'$ y $0't$.
3. Pasa una vez por cada uno de los $n + 3$ vértices: es hamiltoniano.

(⇐) Sea $P$ un camino hamiltoniano de $G'$.

1. *$s$ y $t$ son los extremos.* $s$ tiene grado 1. Un vértice interior de un camino tiene dos vecinos en el camino, así que $s$ es un extremo, y lo mismo $t$. Como $s \ne t$, son los dos extremos. Orientamos $P$ de $s$ a $t$.
2. *El segundo vértice es $0$ y el penúltimo es $0'$:* son los únicos vecinos de $s$ y de $t$.
3. Así que $P = s, 0, u_2, \dots, u_k, 0', t$, y $0, u_2, \dots, u_k$ recorre exactamente los $n$ vértices de $G$, cada uno una vez: $k = n$.
4. $0, u_2, \dots, u_n$ es un camino de $G$: sus aristas están en $E'$ entre vértices de $V$, y las únicas aristas de $E'$ entre vértices de $V$ son las de $E$.
5. *Se cierra:* $u_n 0' \in E'$, así que, por construcción, $u_n 0 \in E$. Además $u_n \ne 0$, porque el camino no repite vértices, y $n \ge 3$.
6. Entonces $0, u_2, \dots, u_n, 0$ es un ciclo hamiltoniano de $G$. $\blacksquare$

**Dónde está el cuidado.** La dirección (⇐) funciona porque $s$ y $t$ **obligan** a que los extremos del camino sean $0$ y su copia, y la copia tiene exactamente los vecinos de $0$. Sin las hojas, nada obligaría al camino a empezar y terminar en $0$ y $0'$. La identidad $f(G) = G$ falla en todos los grafos que tienen un camino hamiltoniano pero no un ciclo.

**Ejemplo.** $G$ con $n = 5$ y las aristas $01, 12, 23, 34, 04, 13$ tiene el ciclo $0, 1, 2, 3, 4, 0$. En $f(G)$, $0'$ es vecino de 1 y 4, y el camino es $s, 0, 1, 2, 3, 4, 0', t$. Leído al revés, el camino da el ciclo: se quitan $s$, $0'$ y $t$, y se cierra $4 \to 0$ porque 4 es vecino de $0'$.

**Comprobación.** En **todos** los grafos etiquetados con $n \le 6$ (33 868 grafos), una DP sobre subconjuntos decide los dos problemas. La DP coincide con la fuerza bruta por permutaciones en todos los grafos con $n \le 5$, y $G$ y $f(G)$ dan la misma respuesta en los 33 868. En cambio, la identidad falla en 13 290 grafos con $n = 6$ y en 444 con $n \le 5$. Además, con $n \le 5$ se convirtieron en ciclo, siguiendo los pasos de (⇐), los 794 caminos hamiltonianos de los grafos construidos, y todos dieron un ciclo hamiltoniano del original.

**Conclusión.** Copiando un vértice $0$ en $0'$, con los mismos vecinos, y colgando una hoja de cada uno, un ciclo hamiltoniano de $G$ se convierte en un camino de $s$ a $t$. Recíprocamente, todo camino hamiltoniano del grafo nuevo tiene que ir de $s$ a $t$ pasando por $0$ y por $0'$, y al quitar las piezas agregadas queda un camino de $G$ que se cierra en $0$. La construcción es lineal, así que CICLO-HAMILTONIANO $\le_p$ CAMINO-HAMILTONIANO.

## Código

`extra 06/generate.py` implementa $f$, la decisión de los dos problemas por DP sobre subconjuntos y por fuerza bruta, y la conversión de camino en ciclo de la dirección (⇐). La salida está en `salida.txt`. La comprobación respalda la demostración, pero no la sustituye.

**`fig1_construccion.png` (la construcción y el ejemplo).** A la izquierda, $G$ con el ciclo en naranja. A la derecha, $f(G)$ con los vértices nuevos $0'$, $s$ y $t$ en azul, y el camino hamiltoniano en naranja.

**`fig2_comprobacion.png` (dónde está el cuidado).** Para cada $n \le 6$: cuántos grafos hay, cuántos tienen un ciclo hamiltoniano y en cuántos falla la identidad (rojo). $f$ no falla en ninguno.
