# Pregunta 3: 

Demuestra que $\le_p$ es transitiva. Señala en tu demostración el paso equivalente al que el lema 1 marca como el que todos se saltan.

---

**Definición (capítulo 16, §5).** $A \le_p B$ si hay una función $f$, calculada por un algoritmo que con la entrada $x$ termina en a lo sumo $p(|x|)$ pasos para un polinomio $p$, tal que para todo $x$: $x \in A \iff f(x) \in B$.

**Dos convenciones.**

- *Las cotas se pueden tomar crecientes.* Si un algoritmo corre en a lo sumo $p(|x|)$ pasos con $p$ polinomio, también corre en a lo sumo $\hat p(|x|)$ con $\hat p(t) = c\,(t + 1)^d$, para $c$ y $d$ suficientemente grandes; $\hat p$ es un polinomio no decreciente en $t \ge 0$. De aquí en adelante, todas las cotas son de esa forma.
- *La salida se escribe.* Un algoritmo escribe a lo sumo una celda de su salida por paso (en una máquina de Turing, una casilla; en el modelo de palabras, una palabra de $O(\log)$ bits, que no cambia nada polinomial).

## La transitividad

**Teorema.** Si $A \le_p B$ y $B \le_p C$, entonces $A \le_p C$.

*Demostración.* Sea $f$ la reducción de $A$ a $B$, calculada en a lo sumo $p(|x|)$ pasos, y $g$ la de $B$ a $C$, calculada en a lo sumo $q(|y|)$ pasos, con $p$ y $q$ polinomios no decrecientes. Sea $h = g \circ f$: con la entrada $x$, calcular $y = f(x)$ y después $g(y)$.

1. *Conserva la respuesta.* Para todo $x$: $x \in A \iff f(x) \in B \iff g(f(x)) \in C$. La primera equivalencia es la de $f$, y la segunda es la de $g$ aplicada a $y = f(x)$, que vale porque la de $g$ vale para **toda** cadena $y$, sea o no una salida de $f$.
2. *Calcular $f(x)$ cuesta a lo sumo $p(|x|)$ pasos.*
3. *Calcular $g(f(x))$ cuesta a lo sumo $q(|f(x)|)$ pasos.* La cota de $g$ está en función del tamaño de **su** entrada, que es $f(x)$, y no $x$.
4. **El paso que todos se saltan: $|f(x)| \le p(|x|)$.** El algoritmo de $f$ escribe a lo sumo una celda de la salida por paso, y da a lo sumo $p(|x|)$ pasos, así que $f(x)$ tiene a lo sumo $p(|x|)$ símbolos. Sin esto, el paso 3 no dice nada en términos de $|x|$.
5. *Monotonía.* Como $q$ es no decreciente y $|f(x)| \le p(|x|)$, $q(|f(x)|) \le q(p(|x|))$.
6. *Total.* $h$ hace a lo sumo $p(|x|) + q(p(|x|))$ pasos (más copiar $f(x)$ como entrada de $g$, otros $O(p(|x|))$). Una suma y una composición de polinomios son un polinomio, de grado $\deg p \cdot \deg q$ a lo sumo. Así que $h$ se calcula en tiempo polinomial, y con el paso 1, $A \le_p C$. $\blacksquare$

**El paso equivalente al del Lema 1.** El Lema 1 (si $A \le_p B$ y $B \in P$, entonces $A \in P$) marca como el paso que todos se saltan que el algoritmo de $B$ cuesta un polinomio en $|f(x)|$, no en $|x|$, y que hay que acotar $|f(x)|$: una máquina de $p(|x|)$ pasos escribe a lo sumo $p(|x|)$ casillas. En la transitividad, el papel del algoritmo de $B$ lo juega $g$, y el paso equivalente es el 4: acotar $|f(x)| \le p(|x|)$ para poder traducir la cota $q(|f(x)|)$ de $g$ a una cota en $|x|$. El paso 5, la monotonía de $q$, se salta con la misma facilidad: con una cota que no fuera monótona, $|f(x)| \le p(|x|)$ no permitiría concluir $q(|f(x)|) \le q(p(|x|))$.

## Un ejemplo, y dónde se rompe

**La composición del Teorema 4 y el ejercicio 2.** El Teorema 4 reduce CONJUNTO-INDEPENDIENTE a CLIQUE con $f(G, k) = (\bar G, k)$, y el ejercicio 2 reduce CLIQUE a VERTEX-COVER con $g(G, k) = (\bar G, n - k)$. Su composición es $g(f(G, k)) = (\bar{\bar G}, n - k) = (G, n - k)$: exactamente la reducción del Teorema 6. El script lo comprueba en todos los grafos con $n \le 5$ y todo $k$ de $-1$ a $n + 2$: las 9 805 instancias compuestas son iguales a las del Teorema 6, y ninguna cambia la respuesta. Con la matriz de adyacencia ($|x| = n^2$ bits más $k$), $f$ hace $2n^2$ pasos (lee y escribe cada casilla), $|f(x)|$ es a lo sumo 0.531 veces esos pasos, $g$ hace a lo sumo 2 pasos por bit de $f(x)$, y la composición a lo sumo $4|x|$.

**Por qué la cuenta pide un número fijo de reducciones.** Sea $d(x) = xx$, la duplicación: se calcula en tiempo lineal. Componer $d$ consigo misma $j$ veces da una salida de largo $|x| \cdot 2^j$. Para $j$ fijo, $2^j$ es una constante y la composición es polinomial: es el teorema aplicado $j - 1$ veces. Pero si $j$ crece con la entrada, por ejemplo $j = |x|$, el largo es $|x| \cdot 2^{|x|}$, exponencial. Con $|x| = 8$: $j = 3$ da 64 símbolos, $j = 8$ da 2 048 y $j = 20$ da 8 388 608. Cada eslabón es lineal, pero en el tamaño de **su** entrada, que se duplica en cada paso. Es el mismo paso 4: la cota $p$ se aplica a $|f(x)|$, que puede crecer, y la transitividad solo da polinomios si se compone una cantidad de veces que no depende de $x$.

**Conclusión.** Si $f$ reduce $A$ a $B$ en tiempo $p$ y $g$ reduce $B$ a $C$ en tiempo $q$, entonces $g \circ f$ reduce $A$ a $C$ en tiempo $p(|x|) + q(p(|x|))$, polinomial. El paso que se salta, el mismo que marca el Lema 1, es acotar el tamaño de la salida intermedia, $|f(x)| \le p(|x|)$, para poder expresar el costo de $g$ en función de $|x|$ (junto con tomar $q$ monótona). La composición de las reducciones del Teorema 4 y del ejercicio 2 es la del Teorema 6.

## Código

`extra 03/generate.py` compone las dos reducciones por complemento, comprueba en todos los grafos con $n \le 5$ que el resultado es la reducción del Teorema 6, cuenta pasos y bits con la matriz de adyacencia, y calcula el largo de las duplicaciones compuestas. La salida está en `salida.txt`. La comprobación respalda la demostración, pero no la sustituye.

**`fig1_costo_de_la_composicion.png` (el paso 4).** Contra $|x|$, los pasos de $f$ sobre $x$, los bits de $f(x)$ (por debajo de los pasos de $f$) y los pasos de $g$ sobre $f(x)$: la salida intermedia no es más larga que el tiempo de $f$, y $g$ se paga sobre ella.

**`fig2_cadenas_largas.png` (dónde se rompe).** El largo de $d^{(j)}(x)$, con $|x| = 8$, contra el número $j$ de duplicaciones compuestas, en escala logarítmica, junto a un polinomio en $j$: para $j$ fijo es una constante por $|x|$, y si $j$ crece con $|x|$ es exponencial.
