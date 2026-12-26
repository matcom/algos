# Pregunta 4: 

Enumera con código los $5!$ órdenes de las aristas del ciclo de 5 vértices y corre la contracción con cada uno. ¿Con qué probabilidad devuelve un corte mínimo? ¿Con qué probabilidad devuelve el corte formado por dos aristas dadas? Demuestra las dos respuestas para el ciclo de $n$ vértices y compáralas con la cota de §10. ¿Se puede mejorar la cota del teorema, tal como está enunciado?

---

## La enumeración en $C_5$

`karger` del capítulo baraja las aristas y las recorre en ese orden, saltando lazos, hasta que quedan dos grupos (§9). Para recorrer los $5! = 120$ órdenes, el script le pasa la lista ya ordenada y anula `random.shuffle` mientras dura la enumeración, sin tocar la función.

- Los **120 órdenes devuelven un corte mínimo**: probabilidad 1.
- Cada uno de los $\binom{5}{2} = 10$ pares de aristas sale en **12 órdenes**: probabilidad $12/120 = 1/10$.
- En los 120 órdenes, lo devuelto son exactamente **las dos últimas aristas del orden**, y las contraídas son las tres primeras.

El script repite la enumeración para $n = 3, \dots, 8$ (hasta $8! = 40\,320$ órdenes) con el mismo resultado: probabilidad 1 de un corte mínimo, y $2/(n(n-1))$ exacta para cada par (en $C_8$, cada uno de los 28 pares sale en 1 440 órdenes).

## Las dos respuestas para $C_n$

**Lema.** Contraer una arista de un ciclo de $i \ge 3$ aristas (como multigrafo, con $i$ vértices) deja un ciclo de $i - 1$ aristas y $i - 1$ vértices, sin lazos.

*Demostración.* Si la arista contraída es $\{u, v\}$, los vecinos de $u$ y $v$ en el ciclo son $u'$ y $v'$, distintos entre sí si $i \ge 3$ (si $i = 3$, $u' = v'$ es el tercer vértice, y quedan dos aristas paralelas entre el grupo $\{u,v\}$ y él: un ciclo de 2 aristas). El grupo $\{u, v\}$ queda unido a $u'$ y a $v'$, y el resto del ciclo no cambia. Ninguna otra arista une $u$ con $v$, así que no aparece ningún lazo. $\square$

**Teorema.** Sobre $C_n$ ($n \ge 3$), la contracción contrae exactamente las primeras $n - 2$ aristas del orden y devuelve las dos últimas. Por lo tanto:

1. devuelve un corte mínimo con **probabilidad 1**;
2. devuelve el corte formado por dos aristas dadas $\{e, f\}$ con probabilidad **exactamente $2/(n(n-1))$**.

*Demostración.*

1. Por el lema, mientras quedan $i \ge 3$ grupos, el multigrafo es un ciclo sin lazos: la siguiente arista del orden **nunca** es un lazo y se contrae. Empezando con $n$ grupos, las primeras $n - 2$ aristas del orden se contraen, y quedan 2 grupos unidos por las 2 aristas que no se recorrieron, las dos últimas del orden.
2. El corte devuelto tiene 2 aristas, y $\lambda(C_n) = 2$ (ejercicio 3), así que siempre es mínimo.
3. Devuelve $\{e, f\}$ si y solo si $e$ y $f$ son las dos últimas aristas del orden, que es uniforme entre los $n!$. Esos órdenes son $2 \cdot (n-2)!$ (el orden de $e$ y $f$ entre ellas, por el de las demás), y
   $$\frac{2\,(n - 2)!}{n!} = \frac{2}{n(n-1)}. \qquad\blacksquare$$

Con $n = 5$: $2 \cdot 3!/5! = 12/120 = 1/10$, los 12 órdenes de la enumeración.

## Comparación con la cota de la §10

El teorema de la §10 dice que un corte mínimo **fijado** sale con probabilidad al menos $2/(n(n-1))$. En el ciclo, cada corte mínimo fijado sale con probabilidad **exactamente** $2/(n(n-1))$: la cota se alcanza con igualdad, para todo $n \ge 3$. Que la probabilidad de "algún corte mínimo" sea 1 no contradice nada: la cota habla de un corte fijado, y el ciclo tiene $\binom{n}{2}$ cortes mínimos que se reparten la probabilidad 1 en partes iguales (es el caso de igualdad del ejercicio 3).

En una simulación con `karger` al azar sobre $C_9$, el corte $\{01, 45\}$ salió 542 veces en 20 000 corridas, 0.0271, contra $2/72 \approx 0.0278$.

## ¿Se puede mejorar la cota del teorema?

**No, tal como está enunciado.** El teorema afirma, para todo multigrafo conexo de $n$ vértices y todo corte mínimo $C$, que $\Pr[\text{devuelve } C] \ge 2/(n(n-1))$. Si se reemplazara por cualquier $g(n) > 2/(n(n-1))$ para algún $n \ge 3$, el ciclo $C_n$ con cualquiera de sus cortes mínimos sería un contraejemplo, porque su probabilidad es exactamente $2/(n(n-1))$. La cota es la mejor posible como función de $n$ sola.

Lo que sí se puede mejorar es la cota para **familias** de grafos o para otros enunciados: en las dos cliques de la §10 lo medido es hasta 74 veces la cota, y la probabilidad de devolver **algún** corte mínimo puede ser mucho mayor que la de uno fijado (en el ciclo es 1). Pero no la cota del teorema, que habla de un corte fijado en un grafo cualquiera.

**Conclusión.** En el ciclo, contraer una arista deja un ciclo más corto, así que la contracción se come las primeras $n - 2$ aristas del orden y devuelve las dos últimas. Siempre devuelve un corte mínimo, y devuelve un par fijado con probabilidad exactamente $2(n-2)!/n! = 2/(n(n-1))$, que es la cota de la §10. Como el ciclo la alcanza para todo $n$, la cota no se puede mejorar tal como está enunciada.

## Código

`extra 04/generate.py` usa `karger` del capítulo sin cambios, con la baraja fijada en cada uno de los $n!$ órdenes, y cuenta con fracciones exactas. La salida está en `salida.txt`.

**`fig1_exacto_vs_cota.png` (exacto contra la cota).** La probabilidad exacta, por enumeración, de que salga un par fijado en $C_n$ para $n = 3, \dots, 8$, sobre la curva $2/(n(n-1))$: los puntos caen encima.

**`fig2_una_corrida.png` (por qué).** Una corrida en $C_5$ con el orden $12, 34, 40, 01, 23$: cada contracción (gris; en azul la siguiente) deja un ciclo más corto, y al final quedan las dos últimas aristas del orden, $01$ y $23$ (naranja), que son el corte.
