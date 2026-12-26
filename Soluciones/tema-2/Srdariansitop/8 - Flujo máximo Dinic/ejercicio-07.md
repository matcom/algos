# Pregunta 7: 

**[modelar]** Con cotas inferiores, cada arista pide $\lambda(u, v) \le f(u, v) \le c(u, v)$. Agrega una arista $t \to s$ de capacidad infinita y reduce la existencia de un flujo factible, con conservación en todos los vértices, a un flujo máximo en otra red. Demuestra las dos direcciones.

---

## Modelo

La red $G = (V, E)$ tiene en cada arista una cota inferior $\lambda(u, v)$ y una capacidad $c(u, v)$, enteras, con $0 \le \lambda(u, v)$. Un **flujo factible** es un $f$ con $\lambda(u, v) \le f(u, v) \le c(u, v)$ en cada arista y conservación en los vértices distintos de $s$ y $t$. Si alguna arista tiene $\lambda > c$, no hay flujo factible y no hace falta seguir; de aquí en adelante $\lambda \le c$.

**La arista $t \to s$.** Agregamos $t \to s$ con $\lambda(t, s) = 0$ y $c(t, s) = \infty$, y llamamos $G^\circ$ a la red resultante. Un flujo factible de $G$ con valor $|f|$ es lo mismo que un flujo de $G^\circ$ con conservación **en todos los vértices** (una *circulación*): lo que sale neto de $s$ y llega neto a $t$ vuelve por $t \to s$, con $f(t, s) = |f|$. Al revés, de una circulación se borra $t \to s$ y queda un flujo factible de $G$ de valor $f(t, s)$. Así que basta decidir si $G^\circ$ tiene una circulación que respete las cotas.

**Desplazar por la cota inferior.** Escribimos $f = \lambda + g$, con $0 \le g \le c - \lambda$. Para cada vértice $v$ sea

$$e(v) = \sum_{(x, v) \in E} \lambda(x, v) - \sum_{(v, y) \in E} \lambda(v, y),$$

lo que las cotas inferiores obligan a meter en $v$ menos lo que obligan a sacar. La conservación de $f$ en $v$ dice
$$\Bigl(\sum_{\text{entra}} g - \sum_{\text{sale}} g\Bigr) + e(v) = 0,$$
o sea, $g$ tiene que sacar de $v$ exactamente $e(v)$ unidades netas si $e(v) > 0$, y meter $-e(v)$ si $e(v) < 0$. Cada $\lambda(u, v)$ suma en $e(v)$ y resta en $e(u)$, así que $\sum_v e(v) = 0$. Llamamos $D = \sum_{e(v) > 0} e(v) = \sum_{e(v) < 0} (-e(v))$.

## La reducción a un flujo máximo

La **red auxiliar** $H$ tiene los vértices de $G$ más una superfuente $S$ y un supersumidero $T$, y las aristas:

- cada arista $(u, v)$ de $G^\circ$ con capacidad $c(u, v) - \lambda(u, v)$ (la $t \to s$ con capacidad $\infty$);
- $S \to v$ con capacidad $e(v)$ para cada $v$ con $e(v) > 0$;
- $v \to T$ con capacidad $-e(v)$ para cada $v$ con $e(v) < 0$.

El corte $(\{S\}, \text{resto})$ tiene capacidad $D$, así que por el Lema 2 todo flujo de $S$ a $T$ en $H$ vale a lo sumo $D$.

**Teorema.** $G$ tiene un flujo factible si y solo si el flujo máximo de $S$ a $T$ en $H$ vale $D$. Además, si lo vale y $g$ es un flujo máximo entero de $H$, entonces $f = \lambda + g$ (sobre las aristas de $G$) es un flujo factible entero.

*Demostración.* Para un flujo $g$ de $H$ y un vértice $v$ de $G$, la conservación de $g$ en $v$ dice

$$\underbrace{\sum_{\text{entra en } G^\circ} g - \sum_{\text{sale en } G^\circ} g}_{\Delta_g(v)} + g(S, v) - g(v, T) = 0, \qquad (\ast)$$

donde $g(S, v) = 0$ si no existe la arista $S \to v$, y lo mismo con $T$.

*($\Leftarrow$) De un flujo de valor $D$ a un flujo factible.*

1. Sea $g$ un flujo de $S$ a $T$ en $H$ de valor $D$. Como $|g| = D = c(\{S\}, \text{resto})$, por el Lema 1 $g$ satura todas las aristas que salen de $S$: $g(S, v) = e(v)$ si $e(v) > 0$. Lo mismo con el corte $(\text{todo menos } T, \{T\})$, que también tiene capacidad $D$: $g(v, T) = -e(v)$ si $e(v) < 0$.
2. Definimos $f = \lambda + g$ en cada arista de $G^\circ$. Como $0 \le g \le c - \lambda$, se cumple $\lambda \le f \le c$.
3. Conservación de $f$ en cada $v$: $\Delta_f(v) = e(v) + \Delta_g(v) = e(v) - g(S, v) + g(v, T)$ por $(\ast)$. Si $e(v) > 0$, esto es $e(v) - e(v) + 0 = 0$. Si $e(v) < 0$, es $e(v) - 0 + (-e(v)) = 0$. Si $e(v) = 0$, no hay aristas a $S$ ni a $T$ y queda 0.
4. Entonces $f$ es una circulación de $G^\circ$ que respeta las cotas, y quitando $t \to s$ es un flujo factible de $G$. Si $g$ es entero (la integralidad de la §4 lo garantiza para el flujo que encuentra Dinic), $f$ también lo es.

*($\Rightarrow$) De un flujo factible a un flujo de valor $D$.*

1. Sea $f$ un flujo factible de $G$, extendido a una circulación de $G^\circ$ con $f(t, s) = |f|$.
2. Definimos $g = f - \lambda$ en las aristas de $G^\circ$, $g(S, v) = e(v)$ si $e(v) > 0$, y $g(v, T) = -e(v)$ si $e(v) < 0$. Las capacidades se cumplen: $0 \le f - \lambda \le c - \lambda$, y las aristas de $S$ y $T$ van llenas.
3. Conservación de $g$ en cada $v$ de $G$: $\Delta_g(v) = \Delta_f(v) - e(v) = -e(v)$, porque $f$ conserva en todos los vértices. Sumando $g(S, v) - g(v, T)$, que vale $e(v)$ en los tres casos ($e(v) > 0$, $< 0$ o $= 0$), $(\ast)$ da 0.
4. El valor de $g$ es lo que sale de $S$, $\sum_{e(v) > 0} e(v) = D$. Como ningún flujo pasa de $D$, es máximo. $\blacksquare$

**El algoritmo.** Construir $H$ ($O(V + E)$), correr Dinic de $S$ a $T$ ($O((V+2)^2 (E + V + 1))$), comparar con $D$ y devolver $f = \lambda + g$. Si el flujo máximo es menor que $D$, el corte de la residual final (los alcanzables desde $S$, §6) es un certificado de que no hay flujo factible.

**Ejemplo factible.** La red tiene $s \to a\ [1, 3]$, $s \to b\ [0, 2]$, $a \to b\ [2, 4]$, $a \to t\ [0, 2]$ y $b \to t\ [1, 3]$. Los excesos son $e(s) = -1$, $e(a) = 1 - 2 = -1$, $e(b) = 2 - 1 = +1$ y $e(t) = +1$, con $D = 2$. En $H$, las aristas de $G$ tienen capacidades $2, 2, 2, 2, 2$, la $t \to s$ capacidad $\infty$, y se agregan $S \to b$ y $S \to t$ con 1, y $s \to T$ y $a \to T$ con 1. Dinic encuentra un flujo de valor $2 = D$, y $f = \lambda + g$ es

| $sa$ | $sb$ | $ab$ | $at$ | $bt$ |
|---|---|---|---|---|
| $2 \in [1, 3]$ | $0 \in [0, 2]$ | $2 \in [2, 4]$ | $0 \in [0, 2]$ | $2 \in [1, 3]$ |

En $a$ entran 2 y salen 2; en $b$ entran 2 y salen 2. Es factible, de valor 2.

**Ejemplo no factible.** Con $s \to a\ [0, 2]$, $a \to b\ [3, 4]$, $a \to t\ [0, 1]$ y $b \to t\ [0, 2]$, la arista $a \to b$ obliga a mandar al menos 3, pero a $a$ le entran a lo sumo 2 y de $b$ salen a lo sumo 2. Los excesos son $e(a) = -3$ y $e(b) = +3$, con $D = 3$, y el flujo máximo de $H$ vale 2. El lado de $S$ del corte de la residual final es $\{S, b\}$, que deja cruzando solo $b \to t$, de capacidad $2 - 0 = 2 < 3$: lo que $b$ está obligado a recibir no tiene por dónde salir.

**Comprobación.** El script genera 800 redes al azar de 3 a 5 vértices con hasta 7 aristas, capacidades de 1 a 4 y cotas inferiores al azar. En cada una compara la reducción con una fuerza bruta que enumera todos los flujos enteros entre $\lambda$ y $c$ (si hay un flujo factible real, por el teorema hay uno entero, así que la enumeración entera basta). Hay 458 factibles y 342 no factibles, y la reducción coincide con la fuerza bruta en las 800. En las factibles, el $f = \lambda + g$ que devuelve cumple las cotas y la conservación.

**Conclusión.** Con la arista $t \to s$ de capacidad infinita, un flujo factible es una circulación. Restar las cotas inferiores deja capacidades $c - \lambda$ y desequilibrios $e(v)$ en los vértices, que una superfuente y un supersumidero compensan. Hay flujo factible exactamente cuando el flujo máximo de $S$ a $T$ satura todas las aristas de $S$, es decir, vale $D$, y entonces $f = \lambda + g$ es la solución.

## Código

`extra 07/generate.py` construye la red auxiliar, corre el `dinic` del capítulo y reconstruye $f = \lambda + g$. La salida está en `salida.txt`.

**`fig1_construccion.png` (la reducción).** A la izquierda, la red de ejemplo con sus cotas $[\lambda, c]$, la arista $t \to s$ (morada) y el exceso $e(v)$ de cada vértice. A la derecha, la red auxiliar: capacidades $c - \lambda$, la superfuente $S$ (verde) unida a los vértices con $e(v) > 0$ y los vértices con $e(v) < 0$ unidos al supersumidero $T$ (rojo).

**`fig2_factible_y_no_factible.png` (los dos ejemplos).** A la izquierda, el flujo factible que sale de la reducción, con el valor de cada arista dentro de su intervalo. A la derecha, la red sin flujo factible, donde el flujo máximo de $S$ a $T$ vale 2 y $D = 3$.

**`fig3_comprobacion.png` (comprobación experimental).** En cuántas de las 800 redes las dos respuestas (reducción y fuerza bruta) dicen factible, en cuántas dicen no factible y en cuántas discrepan (ninguna). Respalda la demostración, pero no la sustituye.
