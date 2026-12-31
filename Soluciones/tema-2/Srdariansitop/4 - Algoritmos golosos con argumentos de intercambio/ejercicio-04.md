# Pregunta 4: 

**[traza]** Con una caché de 3 y la sucesión $1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5$, simula a mano Belady y LRU. Cuenta los fallos de cada uno y señala el primer pedido donde desalojan elementos distintos.

---

## Convenciones

Las de las §6 y §7. La caché tiene $k = 3$ lugares y empieza vacía. Los pedidos se numeran de 1 a 12:

| Pedido | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Elemento | 1 | 2 | 3 | 4 | 1 | 2 | 5 | 1 | 2 | 3 | 4 | 5 |

En un fallo con la caché llena:
- **Belady** desaloja el elemento cuyo **próximo pedido está más lejos** ("nunca" cuenta como el más lejano). Si hay empate, la función `belady` del capítulo, `max(sorted(cache), key=...)`, se queda con el primero de los empatados en orden creciente, es decir, el menor.
- **LRU** desaloja el elemento cuyo **último uso** es el más antiguo.

Los tres primeros pedidos llenan la caché sin desalojar en las dos reglas.

## Simula a mano Belady

| Pedido | Elemento | ¿Fallo? | Candidatos y su próximo pedido | Desaloja | Caché después |
|---|---|---|---|---|---|
| 1 | 1 | sí | — | — | {1} |
| 2 | 2 | sí | — | — | {1, 2} |
| 3 | 3 | sí | — | — | {1, 2, 3} |
| 4 | 4 | sí | 1 → 5, 2 → 6, **3 → 10** | **3** | {1, 2, 4} |
| 5 | 1 | no | | | {1, 2, 4} |
| 6 | 2 | no | | | {1, 2, 4} |
| 7 | 5 | sí | 1 → 8, 2 → 9, **4 → 11** | **4** | {1, 2, 5} |
| 8 | 1 | no | | | {1, 2, 5} |
| 9 | 2 | no | | | {1, 2, 5} |
| 10 | 3 | sí | **1 → nunca**, 2 → nunca, 5 → 12 | **1** | {2, 3, 5} |
| 11 | 4 | sí | **2 → nunca**, 3 → nunca, 5 → 12 | **2** | {3, 4, 5} |
| 12 | 5 | no | | | {3, 4, 5} |

**Belady: 7 fallos** (pedidos 1, 2, 3, 4, 7, 10 y 11).

En los pedidos 10 y 11 hay empate entre dos elementos que no se vuelven a pedir; el desempate del código toma el menor. Desempatar al revés cambia qué se desaloja, pero no el número de fallos: el script lo comprueba (7 también), y el teorema de la §9 vale con cualquier desempate, porque la demostración solo usa que el próximo pedido de $f$ no viene antes que el de $e$.

## Simula a mano LRU

| Pedido | Elemento | ¿Fallo? | Candidatos y su último uso | Desaloja | Caché después |
|---|---|---|---|---|---|
| 1 | 1 | sí | — | — | {1} |
| 2 | 2 | sí | — | — | {1, 2} |
| 3 | 3 | sí | — | — | {1, 2, 3} |
| 4 | 4 | sí | **1 → 1**, 2 → 2, 3 → 3 | **1** | {2, 3, 4} |
| 5 | 1 | sí | **2 → 2**, 3 → 3, 4 → 4 | **2** | {1, 3, 4} |
| 6 | 2 | sí | 1 → 5, **3 → 3**, 4 → 4 | **3** | {1, 2, 4} |
| 7 | 5 | sí | 1 → 5, 2 → 6, **4 → 4** | **4** | {1, 2, 5} |
| 8 | 1 | no | | | {1, 2, 5} |
| 9 | 2 | no | | | {1, 2, 5} |
| 10 | 3 | sí | 1 → 8, 2 → 9, **5 → 7** | **5** | {1, 2, 3} |
| 11 | 4 | sí | **1 → 8**, 2 → 9, 3 → 10 | **1** | {2, 3, 4} |
| 12 | 5 | sí | **2 → 9**, 3 → 10, 4 → 11 | **2** | {3, 4, 5} |

**LRU: 10 fallos** (todos menos los pedidos 8 y 9).

## Cuenta los fallos de cada uno

| Regla | Fallos |
|---|---|
| Belady | 7 |
| LRU | 10 |
| Óptimo (oráculo `fallos_optimos` de la §6) | 7 |

Belady alcanza el óptimo, como garantiza el teorema de la §9. Cinco de sus fallos son inevitables en cualquier regla: son los primeros pedidos de los cinco elementos distintos.

## El primer pedido donde desalojan elementos distintos

Es el **pedido 4**, que pide el elemento 4 con la caché llena de $\{1, 2, 3\}$. Es el primer desalojo de las dos reglas, y ya difieren:

- **LRU desaloja 1**, el que lleva más tiempo sin usarse (último uso en el pedido 1).
- **Belady desaloja 3**, porque mirando adelante 1 se pide en el pedido 5, 2 en el 6 y 3 recién en el 10.

La decisión de LRU es la peor posible: desaloja justo el elemento que se pide a continuación. Y se repite en el pedido 5, donde LRU falla, desaloja el 2 y el pedido 6 pide el 2. Así LRU falla en los pedidos 4 a 7 seguidos, mientras que Belady acierta en los pedidos 5 y 6. Es el comportamiento de "pedir siempre lo que acaba de salir" que el ejercicio 5 lleva al extremo.

**Conclusión.** Belady hace 7 fallos y LRU 10, y el óptimo es 7. Las dos reglas difieren ya en el primer desalojo, en el pedido 4: LRU saca el 1 (usado hace más tiempo, pero pedido justo después) y Belady saca el 3 (el que se pide más tarde, en el pedido 10).

## Código

`extra 04/generate.py` usa sin cambios `proximo`, `belady`, `lru`, `fallos` y `fallos_optimos` del capítulo; a `simular` solo se le agrega un registro de lo desalojado para poder imprimir las tablas. La salida, con los próximos pedidos y los últimos usos de cada candidato, queda en `salida.txt` y coincide con las tablas de arriba.

**`fig1_traza_belady_lru.png` (las dos trazas).** Arriba Belady y abajo LRU, al estilo de la figura 46 del capítulo. Cada columna es la caché después del pedido de arriba (rojo si fue fallo, verde si acierto), con el elemento pedido sombreado en azul, y en naranja, debajo, lo que se desalojó. El recuadro discontinuo marca el pedido 4, el primero con desalojos distintos.

**`fig2_traza_paso_a_paso.gif` (animación paso a paso).** Las dos trazas se llenan columna a columna, a la vez, con los fallos acumulados de cada regla en el título.

**`fig3_fallos_acumulados.png` (Cuenta los fallos).** Los fallos acumulados de las dos reglas a lo largo de la sucesión. Coinciden hasta el pedido 4; LRU se separa en los pedidos 5 y 6 y termina con 10, frente a los 7 de Belady, que es el óptimo según el oráculo.
