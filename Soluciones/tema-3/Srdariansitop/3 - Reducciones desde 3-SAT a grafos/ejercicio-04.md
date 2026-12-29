# Pregunta 4: 

En **hitting set** se da un universo $U$, una familia de subconjuntos $A_1, \dots, A_t$ y un $k$, y se pregunta si hay $H \subseteq U$ con $|H| \le k$ que corte a todos los $A_i$. Demuestra SET-COVER $\le_p$ HITTING-SET y HITTING-SET $\le_p$ SET-COVER. Después, escribe VERTEX-COVER como un caso particular de hitting set y di qué tamaño tienen sus conjuntos.

---

**Notación.**

- Una instancia de SET-COVER es $(U, \{S_1, \dots, S_r\}, k)$. Pregunta si hay $k$ conjuntos (o menos) cuya unión es $U$.
- Una instancia de HITTING-SET es $(U', \{A_1, \dots, A_t\}, k)$. Pregunta si hay $H \subseteq U'$ con $|H| \le k$ y $H \cap A_i \ne \varnothing$ para todo $i$.

Los dos están en NP: el certificado es la lista de conjuntos elegidos, o el conjunto $H$, y se comprueba en tiempo polinomial.

**La idea.** Una instancia de cualquiera de los dos es una matriz de incidencia $M$, con una fila por elemento y una columna por conjunto, y $M_{e,i} = 1$ si $e \in S_i$.

- *Set cover* elige pocas **columnas** que tengan un 1 en cada fila.
- *Hitting set* elige pocas **filas** que tengan un 1 en cada columna.

Así que un problema es el otro sobre la matriz transpuesta, y las dos reducciones son transponer.

## SET-COVER $\le_p$ HITTING-SET

Dada $(U, \{S_1, \dots, S_r\}, k)$, se construye la instancia de hitting set con

- universo $U' = \{1, \dots, r\}$, los índices de los conjuntos;
- un conjunto $A_e = \{i : e \in S_i\}$ por cada $e \in U$, con los conjuntos que contienen a $e$;
- el mismo $k$.

La construcción toma tiempo proporcional al tamaño de la matriz, $O(|U| \cdot r)$.

**Teorema 1.** Hay $k$ conjuntos que cubren $U$ si y solo si hay $H \subseteq \{1, \dots, r\}$ con $|H| \le k$ que corta todos los $A_e$.

*Demostración.* Se toma $H$ como el conjunto de índices elegidos, y se muestra que, para cualquier $H$, $H$ corta todos los $A_e$ si y solo si $\bigcup_{i \in H} S_i = U$.

- $H$ corta $A_e$ si y solo si hay un $i \in H$ con $i \in A_e$, es decir, con $e \in S_i$.
- Eso pasa si y solo si $e \in \bigcup_{i \in H} S_i$.

Lo primero vale para todo $e$ si y solo si lo segundo vale para todo $e$. El tamaño es el mismo, $|H|$. $\blacksquare$

**Los casos borde.**

- Si un elemento $e$ no está en ningún $S_i$, entonces $A_e = \varnothing$. Ningún $H$ lo corta, y no hay cubrimiento: las dos respuestas son "no".
- Si un conjunto $S_i$ está vacío, el índice $i$ no está en ningún $A_e$. Elegirlo no sirve en ninguno de los dos problemas.

## HITTING-SET $\le_p$ SET-COVER

Dada $(U', \{A_1, \dots, A_t\}, k)$, se construye la instancia de set cover con

- universo $\{1, \dots, t\}$, los índices de los $A_i$;
- un conjunto $S_u = \{i : u \in A_i\}$ por cada $u \in U'$, con los $A_i$ que corta $u$;
- el mismo $k$.

**Teorema 2.** Hay $H$ con $|H| \le k$ que corta todos los $A_i$ si y solo si hay $k$ conjuntos $S_u$ que cubren $\{1, \dots, t\}$.

*Demostración.* Se toman los conjuntos $\{S_u : u \in H\}$. El índice $i$ queda cubierto si y solo si hay un $u \in H$ con $i \in S_u$, es decir, con $u \in A_i$, es decir, si y solo si $H$ corta $A_i$. Vale para todo $i$ a la vez, y la cantidad de conjuntos es $|H|$. Si $A_i = \varnothing$, el índice $i$ no está en ningún $S_u$, y las dos respuestas son "no". $\blacksquare$

Componer las dos reducciones transpone dos veces, y devuelve la instancia original. Los dos problemas son el mismo con los papeles de elemento y conjunto cambiados. Como SET-COVER es NP-completo (§5), también lo es HITTING-SET.

**Ejemplo.** Sean $U = \{e_1, \dots, e_5\}$ y los conjuntos $S_1 = \{e_1, e_2, e_3\}$, $S_2 = \{e_2, e_4\}$, $S_3 = \{e_3, e_4, e_5\}$ y $S_4 = \{e_1, e_5\}$. El cubrimiento mínimo tiene 2 conjuntos: $S_1$ y $S_3$. La instancia de hitting set tiene universo $\{1, 2, 3, 4\}$ y los conjuntos

$$A_{e_1} = \{1, 4\},\ A_{e_2} = \{1, 2\},\ A_{e_3} = \{1, 3\},\ A_{e_4} = \{2, 3\},\ A_{e_5} = \{3, 4\}.$$

$H = \{1, 3\}$ los corta a todos, y el mínimo también es 2.

## VERTEX-COVER como hitting set

Dado un grafo $G = (V, E)$ y un $k$, se toma

- el universo $U' = V$;
- un conjunto $A_{uv} = \{u, v\}$ por cada arista $uv$;
- el mismo $k$.

Un $H \subseteq V$ corta $\{u, v\}$ si y solo si contiene a $u$ o a $v$, es decir, si y solo si cubre la arista $uv$. Así que los hitting sets de esta instancia son exactamente los vertex covers de $G$.

**Los conjuntos tienen tamaño exactamente 2.** VERTEX-COVER es HITTING-SET restringido a conjuntos de dos elementos. Con conjuntos de un elemento el problema es trivial, porque hay que tomar todos esos elementos. Con conjuntos de tamaño a lo sumo 2 ya es NP-completo.

Transponiendo con el Teorema 2, VERTEX-COVER es set cover con un conjunto por vértice, sus aristas incidentes, y con universo $E$. Es la reducción del Teorema 3 del capítulo, en la que cada arista está en exactamente 2 conjuntos.

**Comprobación.**

| Reducción | Instancias | Pares (instancia, $k$) | Sí / no | Fallos |
|---|---|---|---|---|
| SC → HS | 300 (143 con algún elemento en ningún conjunto) | 1 538 | 698 / 840 | 0 |
| HS → SC | 300 (141 con algún $A_i$ vacío) | 1 465 | 660 / 805 | 0 |
| VC como HS | 200 grafos al azar | 1 039 | 681 / 358 | 0 |

- En las dos primeras reducciones, los tamaños mínimos también coinciden.
- Ida y vuelta, SC → HS → SC devuelve la misma instancia en las 200 pruebas.

**Conclusión.** Set cover y hitting set son el mismo problema leído sobre la matriz de incidencia y su transpuesta: los conjuntos de uno son los elementos del otro. Cada reducción conserva el $k$ y toma tiempo lineal en el tamaño de la matriz. VERTEX-COVER es hitting set con todos los conjuntos de tamaño 2, uno por arista.

## Código

`extra 04/generate.py` implementa las dos transposiciones y la escritura de vertex cover como hitting set. Las compara con fuerza bruta para cada $k$ en instancias al azar, con casos borde incluidos, y comprueba la ida y vuelta. La salida está en `salida.txt`. La comprobación respalda las demostraciones, pero no las sustituye.

**`fig1_transpuesta.png` (las dos reducciones).** La matriz del ejemplo y su transpuesta. En verde están $S_1$ y $S_3$ a la izquierda, y los elementos 1 y 3 a la derecha.

**`fig2_comprobacion.png` (VERTEX-COVER como hitting set).** Los pares $(\text{instancia}, k)$ de las tres comprobaciones, sí y no, con 0 fallos.
