# Pregunta 8: 

**[modelar]** Implementa la envolvente de rectas de la §11 para $D(i) = \min_{j < i} (D(j) + b_j\, a_i)$, con $D(0) = 0$, las $b_j$ decrecientes y las $a_i$ crecientes. Pruébala contra la DP cuadrática y explica por qué cada recta que sale de la pila no vuelve a ser mínima en ninguna consulta futura.

---

## Modelo

La recurrencia es

$$D(0) = 0, \qquad D(i) = \min_{0 \le j < i} \bigl( D(j) + b_j\, a_i \bigr) \quad (i = 1, \dots, n),$$

con $b_0 > b_1 > \dots > b_{n-1}$ y $a_1 \le a_2 \le \dots \le a_n$. Como en la §11, cada $j$ es una recta

$$L_j(x) = b_j\, x + D(j),$$

y $D(i)$ es el mínimo en $x = a_i$ de las rectas $L_0, \dots, L_{i-1}$. La recta $L_j$ solo se conoce cuando ya se calculó $D(j)$, y entra justo antes de la consulta $i = j + 1$. Las rectas llegan entonces en orden de pendiente decreciente y las consultas en orden creciente de $x$. Evaluada tal cual, la DP hace $\sum_i i = n(n+1)/2$ evaluaciones.

## Implementación

Se guardan las rectas útiles en una cola doble $Q$, en orden de llegada (pendientes decrecientes). La §11 habla de una pila: las rectas entran y se descartan por atrás, como en una pila, y la única diferencia es que las consultas crecientes también descartan por delante, en lugar de mover un puntero.

```python
def inutil(l1, l2, l3):
    """Con pendientes b1 > b2 > b3: l2 sobra si la intersección de l1 y l3
    no está a la derecha de la de l1 y l2."""
    (b1, c1), (b2, c2), (b3, c3) = l1, l2, l3
    return (c3 - c1) * (b1 - b2) <= (c2 - c1) * (b1 - b3)

def envolvente(a, b):                         # a[1..n], b[0..n-1]
    n = len(a) - 1
    D = [0] * (n + 1)
    Q = deque()                               # rectas (pendiente, ordenada)
    for i in range(1, n + 1):
        nueva = (b[i - 1], D[i - 1])          # la recta de j = i - 1
        if Q and Q[-1][0] == nueva[0]:        # pendientes iguales: queda la más baja
            if Q[-1][1] <= nueva[1]:
                nueva = None
            else:
                Q.pop()
        if nueva is not None:
            while len(Q) >= 2 and inutil(Q[-2], Q[-1], nueva):
                Q.pop()                       # sale por atrás
            Q.append(nueva)
        x = a[i]
        while len(Q) >= 2 and Q[1][0] * x + Q[1][1] <= Q[0][0] * x + Q[0][1]:
            Q.popleft()                       # sale por delante
        D[i] = Q[0][0] * x + Q[0][1]
    return D
```

La prueba de `inutil` compara $x_{13} = \frac{c_3 - c_1}{b_1 - b_3}$ con $x_{12} = \frac{c_2 - c_1}{b_1 - b_2}$, las abscisas donde $l_3$ y $l_2$ cortan a $l_1$, multiplicando en cruz por los denominadores, que son positivos. Así todo es aritmética entera y no hay errores de redondeo. El caso de pendientes iguales no hace falta si las $b_j$ son estrictamente decrecientes, pero lo tratamos para poder probar también con empates.

**Ejemplo a mano.** $a = (1, 2, 4, 5)$ y $b = (5, 3, 2, 0)$.

| $i$ | entra | sale por atrás | sale por delante | consulta $x = a_i$ | $D(i)$ | cola después |
|---|---|---|---|---|---|---|
| 1 | $L_0 = 5x$ | | | $L_0(1) = 5$ | 5 | $L_0$ |
| 2 | $L_1 = 3x + 5$ | | | $L_0(2) = 10 < L_1(2) = 11$ | 10 | $L_0, L_1$ |
| 3 | $L_2 = 2x + 10$ | | $L_0$: $L_1(4) = 17 \le L_0(4) = 20$ | $L_1(4) = 17 < L_2(4) = 18$ | 17 | $L_1, L_2$ |
| 4 | $L_3 = 17$ | $L_2$: $x_{13} = 4 \le x_{12} = 5$ | $L_1$: $L_3(5) = 17 \le L_1(5) = 20$ | $L_3(5) = 17$ | 17 | $L_3$ |

Al entrar $L_2$ en $i = 3$, la prueba con $L_0, L_1, L_2$ da $x_{02} = 10/3$ y $x_{01} = 5/2$: como $10/3 > 5/2$, $L_1$ se queda. La DP cuadrática da los mismos valores: por ejemplo, $D(4) = \min(25, 20, 20, 17) = 17$.

## Pruebas contra la DP cuadrática

- En 4000 instancias al azar con $n$ entre 1 y 25 y valores entre $-50$ y $50$ (también negativos), la mitad con pendientes estrictamente decrecientes y la otra mitad con empates permitidos, la envolvente da exactamente la misma tabla $D$ que la DP cuadrática en las 4000.
- En esas mismas instancias el script hace 406 660 comprobaciones del tipo "una recta que ya salió, en una consulta posterior a su salida". En ninguna esa recta es estrictamente menor que el mínimo de las rectas que quedan guardadas. Es lo que se demuestra abajo.
- Operaciones, con valores hasta $10^6$:

| $n$ | entradas | salidas por atrás | salidas por delante | consultas | total | DP cuadrática |
|---|---|---|---|---|---|---|
| 10 | 10 | 2 | 7 | 10 | 29 | 55 |
| 100 | 100 | 3 | 96 | 100 | 299 | 5 050 |
| 1 000 | 1 000 | 4 | 995 | 1 000 | 2 999 | 500 500 |
| 10 000 | 10 000 | 9 | 9 990 | 10 000 | 29 999 | 50 005 000 |
| 100 000 | 100 000 | 267 | 99 732 | 100 000 | 299 999 | 5 000 050 000 |

Cada recta entra una vez y sale a lo sumo una vez, y cada consulta termina con una comparación que falla: el total es a lo sumo $3n$. En estas instancias es exactamente $3n - 1$, porque todas las rectas salvo una acaban saliendo. Como en el análisis agregado del capítulo 4, una consulta puede sacar muchas rectas, pero entre todas no sacan más de $n$.

## Por qué una recta que sale no vuelve a ser mínima

Sea $x^*$ la última consulta hecha ($x^* = -\infty$ al principio), $A$ el conjunto de rectas que ya llegaron y $Q$ las guardadas. Hay que ver que descartar rectas nunca cambia la respuesta de una consulta futura:

**Invariante.** Para todo $x \ge x^*$, $\min_{l \in Q} l(x) = \min_{l \in A} l(x)$.

Al principio $Q = A = \varnothing$. Una recta que entra se agrega a $Q$ y a $A$ a la vez, así que el invariante se conserva. Hay que verlo para las tres maneras de descartar una recta, y para cada una se muestra que lo que se descarta queda, en todo $x$ que todavía importa, por encima de una recta que sigue guardada.

**Lema 1 (salida por atrás).** Sean $l_1, l_2, l_3$ con pendientes $b_1 > b_2 > b_3$ y $x_{13} \le x_{12}$. Entonces $l_2(x) \ge \min(l_1(x), l_3(x))$ para **todo** $x$.

*Demostración.* Supongamos que en algún $x$ se cumple $l_2(x) < l_1(x)$ y $l_2(x) < l_3(x)$.

1. $l_2 - l_1$ tiene pendiente $b_2 - b_1 < 0$ y se anula en $x_{12}$, así que $l_2(x) < l_1(x)$ obliga a $x > x_{12}$.
2. $l_3 - l_1$ tiene pendiente negativa y se anula en $x_{13} \le x_{12}$, así que en $x_{12}$ vale $l_3(x_{12}) \le l_1(x_{12}) = l_2(x_{12})$.
3. Sea $g = l_2 - l_3$, con pendiente $b_2 - b_3 > 0$. Por el punto 2, $g(x_{12}) \ge 0$, y como $g$ crece y $x > x_{12}$, $g(x) \ge 0$, es decir, $l_2(x) \ge l_3(x)$. Contradicción. $\square$

Así que al sacar $l_2$ por atrás, el mínimo de $Q$ no cambia en ningún $x$, ni en las consultas futuras ni en ninguna otra. Además, las rectas que lleguen después no ayudan a $l_2$: solo agregan candidatos y el mínimo solo puede bajar. Una recta descartada por atrás nunca es estrictamente menor que el mínimo de las guardadas.

**Lema 2 (salida por delante).** Sean $l_0$ la primera recta de la cola y $l_1$ la segunda, con $b_1 < b_0$, y sea $x$ la consulta actual, con $l_1(x) \le l_0(x)$. Entonces $l_1(x') \le l_0(x')$ para todo $x' \ge x$.

*Demostración.* $l_1(x') - l_0(x') = \bigl(l_1(x) - l_0(x)\bigr) + (b_1 - b_0)(x' - x)$. El primer término es $\le 0$ por hipótesis, y el segundo es $\le 0$ porque $b_1 < b_0$ y $x' \ge x$. $\square$

Como las consultas no decrecen, todas las futuras están en $x' \ge x$, y en ellas $l_1$ es al menos tan buena como $l_0$. Aquí es donde se usa que las $a_i$ crecen: con una consulta futura más a la izquierda, $l_0$ podría volver a ganar.

**Pendientes iguales.** Si la nueva recta tiene la misma pendiente que la última de la cola, la de ordenada mayor queda por encima de la otra en todo $x$, y descartarla no cambia ningún mínimo.

**Cierre del invariante.** En los tres casos, la recta descartada $l$ tiene, en todo $x \ge x^*$ (todo $x$, en el Lema 1), una recta guardada $l'$ con $l'(x) \le l(x)$. Si más tarde $l'$ también sale, se aplica el mismo argumento a $l'$, con otra recta guardada debajo de ella. La cadena termina porque $Q$ nunca queda vacía después de una entrada (las salidas exigen al menos dos rectas). Por inducción sobre el número de operaciones, el invariante vale siempre: **una recta que sale no vuelve a ser estrictamente menor que las que quedan en ninguna consulta futura**, y descartarla no cambia ninguna respuesta.

**La consulta toma la primera.** Falta ver que, después de las salidas por delante, la primera recta de $Q$ da el mínimo de $Q$ en $x$. Después de cada inserción, ningún trío consecutivo es inútil, así que las intersecciones de rectas consecutivas crecen: $x_{01} < x_{12} < \dots$. Para $x < x_{q,q+1}$ vale $l_q(x) < l_{q+1}(x)$, porque $l_{q+1}$ tiene menor pendiente y la corta en $x_{q,q+1}$. Las salidas por delante terminan cuando $l_1(x) > l_0(x)$, es decir, $x < x_{01}$, y entonces $x < x_{01} < x_{12} < \cdots$ da $l_0(x) < l_1(x) < l_2(x) < \cdots$: la primera es la mínima. Junto con el invariante, $D(i) = \min_{l \in A} l(a_i)$, que es la recurrencia.

**Costo.** Cada recta entra a lo sumo una vez y sale a lo sumo una vez, y cada consulta, además de las salidas, hace una comparación que falla. Con $n$ rectas y $n$ consultas son $O(n)$ operaciones en total, en lugar de $n(n+1)/2$.

**Conclusión.** La envolvente guarda solo las rectas que todavía pueden ser mínimas. Una recta sale por atrás si queda por encima del mínimo de sus dos vecinas en todo $x$ (Lema 1), y sale por delante si la siguiente, de menor pendiente, ya es tan buena en la consulta actual, y lo seguirá siendo en todas las futuras porque las consultas crecen (Lema 2). Ninguna de las dos vuelve a ser estrictamente mínima, y el total de operaciones es $O(n)$.

## Código

`extra 08/generate.py` implementa `envolvente` y la DP cuadrática, las compara en 4000 instancias, comprueba lo que demuestran los Lemas 1 y 2 y cuenta las operaciones. La salida está en `salida.txt`.

**`fig1_rectas_ejemplo.png` (el problema).** Las cuatro rectas del ejemplo y su envolvente inferior en verde, con los puntos $(a_i, D(i))$. Cada consulta es el mínimo en $x = a_i$ de las rectas que ya existen: en $i = 3$ todavía no está $L_3$.

**`fig2_traza_cola.gif` (animación de la implementación).** Un evento por fotograma sobre el ejemplo. En azul las rectas guardadas, en gris las que ya salieron, en rojo la que sale por atrás y en naranja la que sale por delante, y el punto verde es el valor de la consulta. A la derecha, la explicación del evento y el estado de la cola.

**`fig3_por_que_no_vuelve.png` (las dos salidas).** A la izquierda, el Lema 1 con $L_1, L_2, L_3$ del ejemplo: $x_{13} = 4 \le x_{12} = 5$, y $L_2$ (en rojo) queda por encima del mínimo de $L_1$ y $L_3$ en todo $x$. A la derecha, el Lema 2 con $L_0$ y $L_1$: en la consulta $x = 4$ ya gana $L_1$, y en la zona sombreada de las consultas futuras la ventaja solo crece.

**`fig4_operaciones.png` (costo).** Las operaciones de la envolvente (entradas, salidas y consultas) contra las evaluaciones de la DP cuadrática, para $n$ de 10 a $10^5$, en escala logarítmica. La envolvente sigue la recta $3n$. Respalda el análisis, pero no lo sustituye.
