# Pregunta 5: 

**[modelar]** Para cada $k$, construye sucesiones arbitrariamente largas donde LRU falla en todos los pedidos y el cociente entre sus fallos y los de Belady se acerca a $k$. Demuéstralo y mídelo con el código del capítulo para $k = 2, 4, 8$.

---

## Modelo

Caché de capacidad $k \ge 1$, inicialmente vacía, como en la §6; LRU y Belady como en la §7. La idea viene del adversario de la §11 (Teorema 5 de Sleator y Tarjan): con $k + 1$ elementos en juego, pedir siempre el que la regla no tiene. Para LRU ese elemento es fácil de predecir: es el que se usó hace más tiempo, así que basta pedir los $k + 1$ elementos en ronda.

**La sucesión.** Para cada largo $m$, sea $\sigma_{k,m} = x_1, x_2, \dots, x_m$ con

$$x_p = ((p - 1) \bmod (k + 1)) + 1, \qquad \text{es decir,} \qquad 1, 2, \dots, k+1,\ 1, 2, \dots, k+1,\ 1, \dots$$

**Hecho básico.** Cualquier bloque de $k + 1$ posiciones consecutivas contiene cada uno de los $k + 1$ elementos exactamente una vez. En particular, cualesquiera $k$ posiciones consecutivas tienen elementos distintos, y $x_p = x_{p + k + 1}$.

## LRU falla en todos los pedidos

**Lema 1.** Con la sucesión $\sigma_{k,m}$, LRU falla en los $m$ pedidos. Además, en cada fallo con la caché llena desaloja el elemento que se pide en el pedido siguiente.

*Demostración.*
1. Si $p \le k + 1$, $x_p$ se pide por primera vez, así que es un fallo (y para $p \le k$ la caché no está llena).
2. Sea $p > k + 1$. LRU mantiene en la caché los $k$ elementos distintos usados más recientemente: cuando desaloja, saca el de último uso más antiguo, y un elemento que se pide entra y queda como el más reciente. Por el hecho básico, $x_{p-k}, \dots, x_{p-1}$ son $k$ elementos distintos, así que la caché antes del pedido $p$ es exactamente $\{x_{p-k}, \dots, x_{p-1}\}$.
3. El único elemento que falta es el que completa el bloque $x_{p-k-1}, \dots, x_{p-1}$, que es $x_{p-k-1} = x_p$. Entonces el pedido $p$ falla.
4. LRU desaloja el de último uso más antiguo, $x_{p-k}$, y por periodicidad $x_{p-k} = x_{p+1}$: el que se pide a continuación. $\square$

Así, LRU hace exactamente $m$ fallos, para todo $m$. Las sucesiones son arbitrariamente largas porque $m$ es cualquiera.

## Belady falla una vez cada k pedidos

**Lema 2.** Con la sucesión $\sigma_{k,m}$ y $m > k$, Belady falla exactamente en las posiciones $1, 2, \dots, k$ y en las posiciones $jk + 1$ con $j \ge 1$ y $jk + 1 \le m$. Por tanto

$$B(k, m) \;=\; k + \left\lfloor \frac{m - 1}{k} \right\rfloor.$$

*Demostración.* Las posiciones $1, \dots, k$ piden $k$ elementos distintos por primera vez: fallan sin desalojar y llenan la caché con $\{1, \dots, k\}$. Probamos por inducción en $j \ge 1$ la afirmación

> $(A_j)$: antes del pedido $p = jk + 1$ la caché contiene todos los elementos salvo $x_p$.

- **Base**, $j = 1$, $p = k + 1$: la caché es $\{1, \dots, k\}$ y $x_{k+1} = k + 1$. ✓
- **Paso.** Supongamos $(A_j)$ con $p = jk + 1 \le m$. El pedido $p$ falla, porque $x_p$ no está. Los $k$ candidatos a desalojar son los otros $k$ elementos, y por el hecho básico cada uno aparece **exactamente una vez** en las posiciones $p + 1, \dots, p + k$ (este bloque, junto con $p$, son $k + 1$ posiciones consecutivas). Entonces sus próximos pedidos son $p + 1, \dots, p + k$, todos distintos, y Belady desaloja el de la posición $p + k$; no hay empates (si $p + k > m$, los que no se vuelven a pedir están empatados en "nunca", pero ya no hay más fallos que contar dentro de la sucesión). Los pedidos $p + 1, \dots, p + k - 1$ piden elementos que están en la caché: son aciertos. Antes del pedido $p + k = (j+1)k + 1$, la caché tiene todos los elementos salvo el desalojado, que es $x_{p+k}$. Eso es $(A_{j+1})$.

Entonces los fallos después de los $k$ primeros están en $k + 1, 2k + 1, \dots$, que son $\lfloor (m - 1)/k \rfloor$ posiciones $\le m$. $\square$

Para $m \le k$ las dos reglas hacen $m$ fallos (todos obligatorios). Belady es óptima (§9), así que $B(k, m)$ es también el mínimo posible de fallos para $\sigma_{k,m}$; el script lo confirma con el oráculo para $m \le 18$.

## El cociente se acerca a k

**Teorema.** Para $m > k$,

$$\frac{k\,m}{m + k^2 - 1} \;\le\; \frac{\text{fallos de LRU}}{\text{fallos de Belady}} = \frac{m}{k + \lfloor (m-1)/k \rfloor} \;\le\; \frac{k\,m}{m + k^2 - k} \;\le\; k,$$

y en particular el cociente tiende a $k$ cuando $m \to \infty$.

*Demostración.* Por los Lemas 1 y 2 el cociente es $m / (k + \lfloor (m-1)/k \rfloor)$. Usamos $\frac{m-1}{k} - \frac{k-1}{k} \le \lfloor \frac{m-1}{k} \rfloor \le \frac{m-1}{k}$:
- denominador $\le k + \frac{m-1}{k} = \frac{m + k^2 - 1}{k}$, así que el cociente es $\ge \frac{km}{m + k^2 - 1}$;
- denominador $\ge k + \frac{m-k}{k} = \frac{m + k^2 - k}{k}$, así que el cociente es $\le \frac{km}{m + k^2 - k} \le k$.

Las dos cotas tienden a $k$ cuando $m \to \infty$ con $k$ fijo, así que el cociente también. $\blacksquare$

El cociente nunca pasa de $k$, en línea con el Teorema 6 de Sleator y Tarjan citado en la §11, y se acerca a $k$ tanto como se quiera alargando la sucesión. Para acercarse a menos de $\varepsilon$ de $k$ basta con $m \ge k(k^2 - 1)/\varepsilon$.

**Ejemplo a mano, $k = 3$, $m = 17$.** La sucesión es $1,2,3,4,1,2,3,4,\dots,1$. LRU falla en los 17 pedidos. Belady falla en las posiciones $1, 2, 3, 4, 7, 10, 13, 16$: son $3 + \lfloor 16/3 \rfloor = 8$ fallos. En la posición 4 (llega 4, caché $\{1,2,3\}$), los próximos pedidos son $1 \to 5$, $2 \to 6$, $3 \to 7$, y Belady desaloja el 3; los pedidos 5 y 6 aciertan, y el 7 pide el 3, que es el siguiente fallo.

## Mídelo con el código del capítulo para k = 2, 4, 8

Con `simular`, `lru` y `belady` del capítulo, sin cambios:

| $k$ | $m$ | LRU | Belady | cociente |
|---|---|---|---|---|
| 2 | 100 | 100 | 51 | 1,961 |
| 2 | 300 | 300 | 151 | 1,987 |
| 2 | 1000 | 1000 | 501 | 1,996 |
| 2 | 3000 | 3000 | 1501 | 1,999 |
| 4 | 100 | 100 | 28 | 3,571 |
| 4 | 300 | 300 | 78 | 3,846 |
| 4 | 1000 | 1000 | 253 | 3,953 |
| 4 | 3000 | 3000 | 753 | 3,984 |
| 8 | 100 | 100 | 20 | 5,000 |
| 8 | 300 | 300 | 45 | 6,667 |
| 8 | 1000 | 1000 | 132 | 7,576 |
| 8 | 3000 | 3000 | 382 | 7,853 |

En todos los casos LRU hace $m$ fallos y Belady exactamente $k + \lfloor (m-1)/k \rfloor$ (el script lo comprueba con un `assert`). Además, el script verifica las dos fórmulas en 165 combinaciones chicas de $k \le 5$ y $m$, y que Belady coincide con el óptimo del oráculo `fallos_optimos` cuando $m \le 18$.

La convergencia es más lenta cuanto mayor es $k$: el término $k$ de fallos iniciales pesa hasta que $m$ es bastante más grande que $k^2$. Con $k = 8$ y $m = 100$ el cociente es solo 5.

**Conclusión.** Con la sucesión cíclica de $k + 1$ elementos, LRU siempre tiene en la caché los $k$ últimos pedidos, a los que les falta justo el siguiente, así que falla en todos los pedidos; Belady, en cada fallo, ve que los $k$ candidatos se piden en las $k$ posiciones siguientes, desaloja el último y acierta $k - 1$ veces seguidas. El cociente $m / (k + \lfloor (m-1)/k \rfloor)$ tiende a $k$, y las mediciones para $k = 2, 4, 8$ llegan a $1{,}999$, $3{,}984$ y $7{,}853$ con $m = 3000$.

## Código

`extra 05/generate.py` copia del capítulo `proximo`, `belady`, `lru`, `simular`, `fallos` y `fallos_optimos`, construye la sucesión cíclica y mide. La salida queda en `salida.txt`.

**`fig1_traza_ciclo.png` (LRU falla en todos / Belady falla una vez cada k).** Traza de las dos reglas con $k = 3$ y $m = 17$, con el mismo dibujo que la figura 46 del capítulo: cada columna es la caché después del pedido, rojo es fallo, verde es acierto y en naranja va lo desalojado. En LRU todo es rojo y lo desalojado es siempre el pedido de la columna siguiente; en Belady los fallos aparecen cada 3 pedidos.

**`fig2_cociente_vs_m.png` (El cociente se acerca a k y la medición).** El cociente de fallos en función de $m$ (escala logarítmica) para $k = 2, 4, 8$, con la fórmula como curva y los valores medidos con `simular` como puntos. Las líneas punteadas son las asíntotas $y = k$. Respalda la demostración, pero no la sustituye.

**`fig3_por_que_belady.png` (Lema 2).** El paso inductivo para $k = 4$: en un fallo, los cuatro candidatos se piden en las cuatro posiciones siguientes, uno en cada una; Belady desaloja el de la última (flecha naranja), hay tres aciertos, y el siguiente fallo pide justo lo desalojado.
