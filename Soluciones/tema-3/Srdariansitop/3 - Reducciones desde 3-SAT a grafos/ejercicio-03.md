# Pregunta 3: 

Demuestra 3-COLORACIÓN $\le_p$ 4-COLORACIÓN, y deduce que $k$-COLORACIÓN es NP-completo para todo $k \ge 3$. Escribe las dos direcciones.

---

**Notación.** $G = (V, E)$ con $n$ vértices y $m$ aristas. Un $k$-coloreo es una función $c : V \to \{1, \dots, k\}$ con $c(u) \ne c(v)$ para toda arista $uv$. $k$-COLORACIÓN pregunta si $G$ tiene un $k$-coloreo, con $k$ fijo.

## La reducción 3-COLORACIÓN $\le_p$ 4-COLORACIÓN

Dado $G$, se construye $G + u$: se agrega un vértice nuevo $u$ unido a **todos** los vértices de $G$. El grafo $G + u$ tiene $n + 1$ vértices y $m + n$ aristas, y se escribe en tiempo $O(n + m)$.

**Teorema 1.** Para todo $k \ge 1$, $G$ tiene un $k$-coloreo si y solo si $G + u$ tiene un $(k+1)$-coloreo. Con $k = 3$, es la reducción 3-COLORACIÓN $\le_p$ 4-COLORACIÓN.

*Demostración.*

(⇒) Sea $c$ un $k$-coloreo de $G$. Se extiende con $c(u) = k + 1$. Las aristas de $G$ siguen bien coloreadas. Las aristas nuevas $uv$ también: $c(v) \le k < k + 1 = c(u)$. Así que es un $(k+1)$-coloreo de $G + u$.

(⇐) Sea $c$ un $(k+1)$-coloreo de $G + u$. Como $u$ es vecino de todos los vértices de $G$, ninguno tiene el color $c(u)$. Los vértices de $G$ usan entonces a lo sumo los $k$ colores restantes. Renombrando esos $k$ colores como $1, \dots, k$ se obtiene un coloreo de $G$, porque renombrar con una biyección conserva "colores distintos en cada arista". $\blacksquare$

**Ejemplo.** La rueda impar: el ciclo $C_5$ tiene número cromático 3, y $C_5 + u$, la rueda de 6 vértices, tiene 4. En la figura, un grafo de 6 vértices y 8 aristas con un triángulo se colorea con 3 colores, y $G + u$, con 7 vértices y 14 aristas, se colorea con 4 pero no con 3.

## $k$-COLORACIÓN es NP-completo para todo $k \ge 3$

**Corolario 2.** Para todo $k \ge 3$, $k$-COLORACIÓN es NP-completo.

*Demostración.* Por inducción en $k$.

1. *Está en NP.* El certificado es el coloreo. Se comprueba en tiempo $O(n + m)$ que cada color está entre 1 y $k$ y que cada arista tiene colores distintos.
2. *Caso base, $k = 3$.* Es el teorema 6 del capítulo: 3-SAT $\le_p$ 3-COLORACIÓN.
3. *Paso.* Si $k$-COLORACIÓN es NP-difícil, el Teorema 1 da $k$-COLORACIÓN $\le_p (k+1)$-COLORACIÓN. Por la transitividad de $\le_p$, toda la clase NP se reduce a $(k+1)$-COLORACIÓN.

Directamente, sin inducción: 3-COLORACIÓN $\le_p$ $k$-COLORACIÓN agregando $k - 3$ vértices universales uno tras otro, que forman un clique entre ellos y están unidos a todo $G$. Para $k$ fijo, el grafo tiene $n + k - 3$ vértices, y la construcción es polinomial. $\blacksquare$

**Las dos direcciones, en palabras.**

- Si $G$ se colorea con 3 colores, $G$ más $k - 3$ universales se colorea con $k$: cada universal recibe un color nuevo.
- Si el grafo grande se colorea con $k$ colores, los $k - 3$ universales tienen colores distintos entre sí, porque forman un clique. Ningún vértice de $G$ los usa, y $G$ queda con 3 colores.

Con $k = 1$ y $k = 2$ el problema está en P, porque basta ver que no hay aristas o que el grafo es bipartito. El Teorema 1 vale igual, pero la dirección útil es la contraria: desde un problema en P no se deduce nada difícil.

**Comprobación.**

- En 400 grafos al azar para cada $k = 3, 4, 5$, la respuesta de $G$ con $k$ colores coincide con la de $G + u$ con $k + 1$, con 0 fallos.
  - Con $k = 3$, 257 son coloreables y 143 no.
  - Con $k = 4$, 335 y 65.
  - Con $k = 5$, 368 y 32.
- El número cromático cumple $\chi(G + u) = \chi(G) + 1$ en 300 grafos al azar.
- Con $k - 3$ universales apilados, para $k = 4, \dots, 7$, la respuesta de 3-COLORACIÓN se conserva en los 600 casos.

**Conclusión.** Agregar un vértice unido a todos sube el número cromático exactamente en 1: el vértice nuevo se lleva un color que nadie más puede usar. Eso da 3-COLORACIÓN $\le_p$ 4-COLORACIÓN en tiempo lineal, y repitiéndolo, 3-COLORACIÓN $\le_p$ $k$-COLORACIÓN para cada $k \ge 3$. Junto con la pertenencia a NP, $k$-COLORACIÓN es NP-completo para todo $k \ge 3$.

## Código

`extra 03/generate.py` implementa la reducción, colorea por vuelta atrás y compara las respuestas en grafos al azar para $k = 3, 4, 5$, el número cromático y el apilamiento hasta $k = 7$. La salida está en `salida.txt`. La comprobación respalda la demostración, pero no la sustituye.

**`fig1_universal.png` (la reducción).** Un grafo coloreado con 3 colores y el mismo grafo con el vértice universal $u$, de color nuevo, con sus aristas punteadas.

**`fig2_comprobacion.png` (comprobación).** Los 400 grafos de cada $k$, coloreables y no, con 0 fallos.
