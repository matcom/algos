# Pregunta 6: 

Dos cambios de hipótesis. (a) 2-COLORACIÓN está en P. Intenta repetir la §6 con dos colores y di qué pieza de la construcción no existe. (b) El teorema de König dice que en un grafo bipartito el menor vertex cover tiene el tamaño del mayor emparejamiento. Úsalo con el capítulo 13, §12 para decidir conjunto independiente en bipartitos en tiempo polinomial. ¿Por qué no contradice el corolario 2? Señala qué parte del grafo de la §2 no puede estar en un grafo bipartito.

---

## (a) Dos colores: la pieza que no existe

**Repetir la §6.** Con dos colores, las piezas de la construcción quedan así:

- *Paleta.* Queda una arista $T$–$F$. No hay tercer color, así que no hay $B$.
- *Variables.* Una arista $x$–$\lnot x$ por variable. Sin $B$, los literales ya no pueden tomar un tercer color, y la arista obliga a $x$ y $\lnot x$ a ser distintos. La elección y la coherencia se pueden representar.
- *El O.* Es un triángulo $p, q, r$, y un triángulo no se colorea con dos colores. No hay O.
- *La cláusula.* Hace falta un grafo que se pueda colorear si y solo si alguno de $a, b, c$ es $T$. **Esa pieza no existe, con ningún tamaño**, y eso es lo que se demuestra a continuación.

**Lema 1.** Sea $H$ un gadget: un grafo que contiene la paleta $T$–$F$, los vértices $a, b, c$ y vértices internos. Sea $S_H \subseteq \{T, F\}^3$ el conjunto de valores de $(a, b, c)$ para los que $H$ tiene un 2-coloreo con esos valores. Entonces $S_H$ es vacío o tiene $1, 2, 4$ u $8$ elementos.

*Demostración.* Se identifica $F$ con $0$ y $T$ con $1$ en $\mathbb{Z}_2$. Un 2-coloreo es una asignación $x_v \in \mathbb{Z}_2$ que cumple las ecuaciones lineales:

- $x_u + x_v = 1$ por cada arista $uv$;
- $x_T = 1$ y $x_F = 0$.

El conjunto de soluciones de un sistema lineal sobre $\mathbb{Z}_2$ es vacío o un subespacio afín: una solución más el núcleo. $S_H$ es su proyección sobre las coordenadas $(a, b, c)$. La imagen de un subespacio afín por una función lineal es un subespacio afín de $\mathbb{Z}_2^3$, y tiene $2^d$ elementos con $d \in \{0, 1, 2, 3\}$. $\square$

**Teorema 2.** No existe ningún gadget de cláusula para 2 colores: ningún $H$ cumple $S_H = \{T, F\}^3 \setminus \{FFF\}$.

*Demostración.* Ese conjunto tiene 7 elementos, y 7 no es potencia de 2. Por el Lema 1, ningún $S_H$ tiene 7 elementos. $\blacksquare$

En palabras: con dos colores, cada arista solo puede decir "distintos", y los colores de una componente conexa quedan fijados por un solo vértice. Así solo se expresan restricciones de paridad, como "$a = b$" o "$a + b + c$ es impar". El "o" no es una de ellas. La construcción se rompe en la cláusula, y no por falta de ingenio: la pieza no existe. Eso es coherente con que 2-COLORACIÓN esté en P, porque si la pieza existiera, la §8 daría 3-SAT $\le_p$ 2-COLORACIÓN y entonces P = NP.

**Comprobación.**

- Se enumeraron **todos** los gadgets con 0, 1 y 2 vértices internos: 512, 16 384 y 1 048 576. Se agregaron 30 000 al azar con 3 internos.
  - Las aristas posibles son todas las que tienen un extremo interno y las que unen $a, b, c$ entre sí o con $T$ y $F$.
  - Los tamaños de $S_H$ que aparecen son solo 0, 1, 2, 4 y 8. En detalle, 1 055 888, 30 273, 7 887, 1 306 y 118 gadgets.
  - Todos los $S_H$ son afines, y ninguno es el "o".
- Se probaron 20 000 gadgets al azar con 4 a 7 internos. Tampoco hay ninguno no afín ni ninguno igual al "o".

## (b) Conjunto independiente en bipartitos

**El algoritmo.** Sean $\alpha(G)$ el mayor independiente, $\tau(G)$ el menor vertex cover y $\nu(G)$ el mayor emparejamiento.

1. *En cualquier grafo,* $S$ es independiente si y solo si $V \setminus S$ es un vertex cover. Una arista con los dos extremos en $S$ es justo una arista que $V \setminus S$ no cubre. Por eso $\alpha(G) = n - \tau(G)$.
2. *En un bipartito,* König da $\tau(G) = \nu(G)$.
3. Entonces $\alpha(G) = n - \nu(G)$, y "¿hay un independiente de tamaño $\ge k$?" se responde con "¿es $n - \nu(G) \ge k$?".

El emparejamiento máximo en un bipartito se calcula en tiempo polinomial con el capítulo 13, §12. Así que CONJUNTO-INDEPENDIENTE restringido a bipartitos está en P.

En 300 bipartitos al azar con 2 a 12 vértices, $\alpha(G) = n - \nu(G)$ siempre, con $\alpha$ por fuerza bruta y $\nu$ por caminos de aumento. En un grafo que no es bipartito la fórmula falla: en el triángulo, $\alpha = 1$ pero $n - \nu = 3 - 1 = 2$.

**Por qué no contradice el corolario 2.** El corolario 2 dice que CONJUNTO-INDEPENDIENTE es NP-completo en grafos **generales**. La reducción de la §2 lleva fórmulas a grafos de una forma particular, y la dificultad solo se hereda en esa forma. Que el problema sea fácil en otra clase de grafos, en la que la reducción nunca cae, no dice nada sobre los grafos que sí produce. Habría contradicción, es decir, P = NP, si la reducción produjera grafos bipartitos. No los produce.

**La pieza que no puede estar en un bipartito: los triángulos de las cláusulas.** Un grafo es bipartito si y solo si no tiene ciclos impares, y cada cláusula de tres literales aporta un triángulo, que es un ciclo de largo 3. Los 100 grafos de la §2 construidos a partir de fórmulas al azar tienen todos un ciclo impar. Y el triángulo es justo la pieza que obliga a elegir **una** aparición por cláusula. Sin él, una cláusula podría aportar dos vértices y otra ninguno, como advierte la §2.

**Conclusión.** (a) Con dos colores, la paleta y los gadgets de variable se pueden armar, pero el gadget de cláusula no existe. Los conjuntos de entradas que un grafo puede aceptar con 2 colores son subespacios afines de $\mathbb{Z}_2^3$, con $2^d$ elementos, y el "o" tiene 7. (b) En bipartitos, König da $\alpha = n - \nu$, y el emparejamiento máximo resuelve conjunto independiente en tiempo polinomial. No contradice el corolario 2, porque los grafos de la reducción tienen un triángulo por cláusula y nunca son bipartitos.

## Código

`extra 06/generate.py` calcula $S_H$ para todos los gadgets de 2 colores con hasta 2 vértices internos y para muestras al azar más grandes, y comprueba que son afines. Para (b), compara $\alpha$ con $n - \nu$ en bipartitos al azar y busca ciclos impares en los grafos de la §2. La salida está en `salida.txt`. La comprobación respalda las demostraciones, pero no las sustituye.

**`fig1_dos_colores.png` (a).** Cuántos gadgets tienen cada tamaño de $S_H$, en escala logarítmica. Solo aparecen 0, 1, 2, 4 y 8, nunca 7.

**`fig2_konig.png` (b).** El mayor independiente por fuerza bruta contra $n - \nu(G)$ en los 300 bipartitos. Todos los puntos están en la diagonal, y el tamaño del punto indica cuántos grafos caen en él.
