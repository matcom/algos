# Pregunta 4: 

Ejecuta Christofides a mano sobre las seis ciudades del ejercicio 1: el árbol, sus vértices de grado impar, los costos de los emparejamientos perfectos posibles entre ellos, el circuito euleriano de árbol más emparejamiento que da Hierholzer desde $a$ tomando los vecinos por orden alfabético, y el recorrido después de los atajos. Compara su costo con el del ejercicio 1. Después busca otro circuito euleriano del mismo multigrafo que, con atajos, dé un recorrido distinto, y compara los dos.

---

Usamos las distancias del ejercicio 1: todas son raíces de enteros, como $ab = \sqrt{29}$ o $de = \sqrt{18}$.

## Paso 1: el árbol mínimo

Es el árbol de Prim del ejercicio 1: $ad$, $dc$, $cb$, $df$ y $fe$, con peso $w(T) = \sqrt{20} + 3 + 2 + \sqrt{17} + \sqrt5 \approx 15.831$.

## Paso 2: los impares y el emparejamiento

Los grados en $T$ son

$$a{:}1,\quad b{:}1,\quad c{:}2,\quad d{:}3,\quad e{:}1,\quad f{:}2,$$

así que los vértices de grado impar son $I = \{a, b, d, e\}$. Son cuatro, un número par, como pide el ejercicio 5. Sobre cuatro vértices hay exactamente tres emparejamientos perfectos:

| emparejamiento | costo |
|---|---|
| $ab + de$ | $\sqrt{29} + \sqrt{18} \approx 5.385 + 4.243 = 9.628$ |
| $ad + be$ | $\sqrt{20} + \sqrt{61} \approx 4.472 + 7.810 = 12.282$ |
| $ae + bd$ | $\sqrt{50} + \sqrt{13} \approx 7.071 + 3.606 = 10.677$ |

El mínimo es $M = \{ab, de\}$, con $w(M) \approx 9.628$. Comprobamos el lema 4: $w(M) \le \mathrm{OPT}/2 \approx 11.908$.

## Paso 3: el circuito euleriano

El multigrafo $T + M$ tiene las aristas $ad, dc, cb, df, fe, ab, de$. Ahora todos los grados son pares: $a{:}2$, $b{:}2$, $c{:}2$, $d{:}4$, $e{:}2$, $f{:}2$.

Aplicamos Hierholzer con pila, como en el capítulo. Desde el vértice del tope, se toma la arista no usada hacia el vecino de menor letra. Si no queda ninguna, el vértice sale de la pila y pasa al circuito.

| paso | tope | acción | pila |
|---|---|---|---|
| 1 | $a$ | vecinos libres $b, d$: avanza a $b$ | $a\,b$ |
| 2 | $b$ | vecino libre $c$: avanza | $a\,b\,c$ |
| 3 | $c$ | vecino libre $d$: avanza | $a\,b\,c\,d$ |
| 4 | $d$ | vecinos libres $a, e, f$: avanza a $a$ | $a\,b\,c\,d\,a$ |
| 5 | $a$ | sin aristas: $a$ al circuito | $a\,b\,c\,d$ |
| 6 | $d$ | vecinos libres $e, f$: avanza a $e$ | $a\,b\,c\,d\,e$ |
| 7 | $e$ | vecino libre $f$: avanza | $a\,b\,c\,d\,e\,f$ |
| 8 | $f$ | vecino libre $d$: avanza | $a\,b\,c\,d\,e\,f\,d$ |
| 9–15 | | ninguno tiene aristas libres: salen $d, f, e, d, c, b, a$ | vacía |

Los vértices salen de la pila en el orden $a, d, f, e, d, c, b, a$. Invertido, eso da el circuito

$$a\,b\,c\,d\,e\,f\,d\,a,$$

que usa las 7 aristas una vez cada una y cuesta $w(T) + w(M) \approx 25.459$. En el paso 4, el paseo se trancó en $a$ dejando sin usar el triángulo $d\,e\,f$. Ese triángulo se empalma en $d$, que es justo el empalme de la demostración de Euler.

## Paso 4: los atajos

Las primeras apariciones de $a\,b\,c\,d\,e\,f\,d\,a$ son $a, b, c, d, e, f$. El recorrido es

$$a \to b \to c \to d \to e \to f \to a,$$

$$\text{costo} = \sqrt{29} + 2 + 3 + \sqrt{18} + \sqrt5 + \sqrt{65} \approx 24.926.$$

El único atajo es $f \to a$, de costo $\sqrt{65} \approx 8.062$, que reemplaza a $f \to d \to a$, de costo $\sqrt{17} + \sqrt{20} \approx 8.595$.

## Comparación con el ejercicio 1

| algoritmo | recorrido | costo | razón contra $\mathrm{OPT} \approx 23.815$ |
|---|---|---|---|
| doble árbol (ejercicio 1) | $a\,d\,c\,b\,f\,e$ | $25.990$ | $1.091$ |
| Christofides (Hierholzer alfabético) | $a\,b\,c\,d\,e\,f$ | $24.926$ | $1.047$ |

Christofides es mejor en esta entrada. Además, su circuito antes de los atajos, $25.459$, ya cuesta menos que el recorrido del doble árbol: duplicar el árbol cuesta $w(T) \approx 15.831$ de más, y el emparejamiento solo $9.628$. La cota garantizada es $\tfrac32\,\mathrm{OPT} \approx 35.72$, muy lejos.

## Otro circuito euleriano

El multigrafo tiene exactamente **4** circuitos eulerianos desde $a$: se puede salir de $a$ por $ab$ o por $ad$, y el triángulo $d\,e\,f$ se puede recorrer en los dos sentidos. Cada uno da un recorrido distinto:

| circuito | recorrido con atajos | costo |
|---|---|---|
| $a\,b\,c\,d\,f\,e\,d\,a$ | $a\,b\,c\,d\,f\,e$ | $23.815$ |
| $a\,d\,e\,f\,d\,c\,b\,a$ | $a\,d\,e\,f\,c\,b$ | $23.993$ |
| $a\,d\,f\,e\,d\,c\,b\,a$ | $a\,d\,f\,e\,c\,b$ | $24.925$ |
| $a\,b\,c\,d\,e\,f\,d\,a$ (el de Hierholzer) | $a\,b\,c\,d\,e\,f$ | $24.926$ |

Por ejemplo, $a\,b\,c\,d\,f\,e\,d\,a$, que en $d$ toma $f$ antes que $e$, da con atajos

$$a \to b \to c \to d \to f \to e \to a, \qquad \sqrt{29} + 2 + 3 + \sqrt{17} + \sqrt5 + \sqrt{50} \approx 23.815.$$

Su atajo es $e \to a$ ($\sqrt{50} \approx 7.071$ en lugar de $e \to d \to a$, $\approx 8.715$), que ahorra más que el atajo $f \to a$ del primero. Este recorrido **es el óptimo**, el mismo que encuentra Held-Karp. Los dos circuitos cuestan lo mismo, $w(T) + w(M) \approx 25.459$, porque usan las mismas aristas. La diferencia de $1.111$ entre los recorridos sale solo de cuál atajo toca.

La garantía del teorema 5 no depende del circuito, porque todos cuestan $w(T) + w(M)$, pero el resultado real sí. Una implementación puede probar varios circuitos o varias raíces y quedarse con el mejor recorrido, sin perder la garantía.

**Conclusión.** El árbol tiene impares $a, b, d, e$, y el emparejamiento mínimo es $ab + de \approx 9.628$, frente a $12.282$ y $10.677$. Hierholzer alfabético desde $a$ da el circuito $a\,b\,c\,d\,e\,f\,d\,a$ y, con atajos, el recorrido $a\,b\,c\,d\,e\,f$, de costo $\approx 24.926$, mejor que el $25.990$ del doble árbol. El circuito $a\,b\,c\,d\,f\,e\,d\,a$ del mismo multigrafo da $a\,b\,c\,d\,f\,e$, de costo $\approx 23.815$, que es el óptimo.

## Código

`extra 04/generate.py` usa `prim`, `emparejamiento_minimo`, `atajos`, `euleriano` y `held_karp` del capítulo, más una versión de Hierholzer que elige el vecino de menor letra y registra la pila. Imprime los tres emparejamientos, la traza, los 4 circuitos eulerianos desde $a$ con sus recorridos, y lo que devuelve `christofides_pasos` del capítulo, que en esta entrada es también $a\,b\,c\,d\,e\,f$.

**`fig1_christofides.png` (Christofides a mano).** Tres paneles:

1. el árbol, los cuatro impares con borde negro y el emparejamiento $ab + de$;
2. el recorrido que sale de Hierholzer alfabético, con el atajo $f \to a$ en gris;
3. el recorrido que sale del otro circuito, con el atajo $e \to a$, que es el óptimo.
